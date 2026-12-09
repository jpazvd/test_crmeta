"""Holds as GitHub issues: one opened when a hold starts, closed on recovery.

Uses the gh command line tool, which the Actions runner provides and which
reads its token from GH_TOKEN. `gh` is passed in so the tests can replace it.
"""
from __future__ import annotations

import json
import subprocess

LABEL = "source-alert"


def title(source: str) -> str:
    return f"Source held: {source}"


def _gh(*args: str) -> str:
    done = subprocess.run(["gh", *args], check=True, capture_output=True, text=True)
    return done.stdout


def sync(report: dict, alerts: dict, gh=_gh) -> list[str]:
    """Open an issue for each new hold and close the issue of each recovery."""
    actions = []
    if not report.get("new_holds") and not report.get("recovered"):
        return actions
    gh("label", "create", LABEL, "--force", "--color", "D93F0B",
       "--description", "A source is held; its last good data is still published")
    listed = json.loads(gh("issue", "list", "--state", "open", "--label", LABEL,
                           "--json", "number,title", "--limit", "200") or "[]")
    numbers = {issue["title"]: str(issue["number"]) for issue in listed}

    for source in report.get("new_holds", []):
        if title(source) in numbers:
            continue
        entry = alerts.get(source, {})
        reasons = "\n".join(f"- {r}" for r in entry.get("reasons", [])) or "- (no reason recorded)"
        body = (
            f"The daily run of {report['date']} could not accept new data for `{source}`.\n\n"
            f"{reasons}\n\n"
            f"**Nothing was removed.** The {entry.get('published_rows', 0)} rows published for this "
            "source are the ones from its last good run, and they stay published until the source "
            "passes its checks again. This issue closes by itself when it does.\n\n"
            "If the change is real, run the workflow by hand and name this source in `accept`."
        )
        gh("issue", "create", "--title", title(source), "--label", LABEL, "--body", body)
        actions.append(f"opened: {source}")

    for source in report.get("recovered", []):
        number = numbers.get(title(source))
        if number:
            gh("issue", "close", number, "--comment",
               f"`{source}` passed its checks again on {report['date']}.")
            actions.append(f"closed: {source}")
    return actions
