"""python -m pipeline run | check | build-db | alerts | sources-doc | status"""
from __future__ import annotations

import argparse
import datetime
import json
import sys
from pathlib import Path

from . import alerts as alerts_module
from . import run as run_module
from . import catalogue, codebook, fact_sheets, sources_doc, sqlite_build, status, store
from .sources import FETCHERS

ROOT = Path(__file__).resolve().parent.parent


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="pipeline", description=__doc__)
    parser.add_argument("--data", type=Path, default=ROOT / "data", help="the data directory")
    commands = parser.add_subparsers(dest="command", required=True)

    run = commands.add_parser("run", help="fetch every enabled source and write what changed")
    run.add_argument("--config", type=Path, default=ROOT / "sources.toml")
    run.add_argument("--only", default="", help="source ids to run, space separated")
    run.add_argument("--accept", default="",
                     help="source ids whose shrink or lost groupings are accepted for this run")
    run.add_argument("--report", type=Path, help="write the run report here as JSON")
    run.add_argument("--summary", type=Path, help="append the Markdown summary to this file")
    run.add_argument("--github-output", type=Path, help="append step outputs to this file")

    commands.add_parser("check", help="verify what is committed under data/")

    build = commands.add_parser("build-db", help="build the SQLite file from the committed CSV")
    build.add_argument("target", type=Path)

    alert = commands.add_parser("alerts", help="open and close GitHub issues for a run report")
    alert.add_argument("report", type=Path)

    doc = commands.add_parser("sources-doc",
                              help=f"write {sources_doc.PAGE} and the fact sheets in "
                                   f"{fact_sheets.SHEETS}/ from sources.toml")
    doc.add_argument("--config", type=Path, default=ROOT / "sources.toml")
    doc.add_argument("--page", type=Path, default=ROOT / sources_doc.PAGE)
    doc.add_argument("--root", type=Path, default=ROOT,
                     help="the repository the fact sheets are in")
    doc.add_argument("--snapshot", action="store_true",
                     help="also recount each sheet's snapshot from the published data (--data)")
    doc.add_argument("--check", action="store_true",
                     help="write nothing; exit 1 if the page or a fact sheet is not what "
                          "sources.toml gives, or a sheet is missing or unwritten")

    card = commands.add_parser("status", help=f"write the README's status card ({status.JSON}, "
                                              f"{status.SVG}) from the published data")
    card.add_argument("--out", type=Path, required=True, help="the directory to write them in")
    card.add_argument("--release", default="", help="the tag of the latest data release")

    args = parser.parse_args(argv)

    if args.command == "run":
        today = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
        report = run_module.run(
            run_module.load_config(args.config), args.data, FETCHERS, today,
            accept=tuple(args.accept.split()), only=tuple(args.only.split()),
            log=lambda line: print(line, file=sys.stderr, flush=True))
        text = run_module.summary(report)
        print(text)
        if args.report:
            args.report.parent.mkdir(parents=True, exist_ok=True)
            payload = {**report.to_dict(), "commit_message": run_module.commit_message(report)}
            args.report.write_bytes(store.dumps_json(payload))
        if args.summary:
            args.summary.parent.mkdir(parents=True, exist_ok=True)
            with args.summary.open("a", encoding="utf-8") as handle:
                handle.write(text)
        if args.github_output:
            with args.github_output.open("a", encoding="utf-8") as handle:
                handle.write(f"data_changed={str(report.data_changed).lower()}\n")
                handle.write(f"exit_code={report.exit_code}\n")
        return report.exit_code

    if args.command == "check":
        problems = run_module.check(args.data)
        for problem in problems:
            print(f"FAIL {problem}")
        print("data check: " + ("FAILED" if problems else "ok"))
        return 1 if problems else 0

    if args.command == "build-db":
        count = sqlite_build.build(args.data, args.target)
        print(f"{args.target}: {count} rows")
        return 0

    if args.command == "alerts":
        report = json.loads(args.report.read_text(encoding="utf-8"))
        current = store.read_json(args.data / run_module.ALERTS, {})
        for action in alerts_module.sync(report, current):
            print(action)
        return 0

    if args.command == "sources-doc":
        config = run_module.load_config(args.config)
        text = sources_doc.page(config)
        current = args.page.read_text(encoding="utf-8") if args.page.is_file() else None
        readme = args.root / sources_doc.README
        table = sources_doc.readme_table(config)
        readme_text = readme.read_text(encoding="utf-8") if readme.is_file() else None
        if args.check:
            print(f"{args.page.name}: " + ("ok" if current == text else
                                           "differs from sources.toml; run "
                                           "python -m pipeline sources-doc"))
            readme_ok = readme_text is not None and \
                fact_sheets.block(readme_text, sources_doc.README_TABLE) == table
            print(f"{sources_doc.README}: " + ("ok" if readme_ok else
                                              "its table of sources is not what sources.toml "
                                              "gives; run python -m pipeline sources-doc"))
            problems = catalogue.problems(config) + codebook.problems(config)
            for problem in problems:
                print(f"sources.toml: {problem}")
            sheets = fact_sheets.problems(config, args.root)
            for problem in sheets:
                print(problem)
            print(f"{fact_sheets.SHEETS}: " + (f"{len(sheets)} problems" if sheets else "ok"))
            return 0 if current == text and readme_ok and not problems and not sheets else 1
        args.page.parent.mkdir(parents=True, exist_ok=True)
        args.page.write_bytes(text.encode("utf-8"))
        print(f"{args.page.name}: " + ("unchanged" if current == text else "written"))
        if readme_text is not None and fact_sheets.block(readme_text, sources_doc.README_TABLE):
            updated = fact_sheets.replace_block(readme_text, sources_doc.README_TABLE, table)
            if updated != readme_text:
                readme.write_bytes(updated.encode("utf-8"))
            print(f"{sources_doc.README}: " + ("unchanged" if updated == readme_text
                                              else "table of sources written"))
        written = 0
        for path, sheet in fact_sheets.sheets(config, args.root,
                                              args.data if args.snapshot else None).items():
            before = path.read_text(encoding="utf-8") if path.is_file() else None
            if before != sheet:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(sheet.encode("utf-8"))
                written += 1
        print(f"{fact_sheets.SHEETS}: {written} written")
        return 0

    if args.command == "status":
        now = datetime.datetime.now(datetime.timezone.utc)
        card_status = status.status(args.data, now, args.release)
        status.write(args.out, card_status)
        print(f"{args.out / status.SVG}: {status.verdict(card_status)}")
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())
