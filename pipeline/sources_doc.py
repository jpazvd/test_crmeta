"""docs/SOURCES.md and the README's table of sources, written from sources.toml.

    python -m pipeline sources-doc            write them (and the fact sheets' blocks)
    python -m pipeline sources-doc --check    exit 1 if one is not what sources.toml gives

Neither is edited by hand, so neither can drift from the file the run reads:
the offline tests compare them.
"""
from __future__ import annotations

from .run import CONTACT, M49, NOT_STATED, contact, ways_count

#: Where the page is kept, from the repository root.
PAGE = "docs/SOURCES.md"
#: The README, and the name of its block that lists the sources.
README = "README.md"
README_TABLE = "sources table"


def _way(c) -> str:
    """How a source is contacted, in a few words, for the README."""
    return {"API": f"API ({c.format})", "HTML": "HTML", "static": "static (kept by hand)",
            "other": f"other ({c.format})"}.get(c.by, c.by)


def readme_table(config: dict) -> str:
    """The README's table of sources: one row per source, by agency, from `about`."""
    from .catalogue import about
    rows = sorted(((about(settings)["name"] or settings.get("agency", ""), source, settings)
                   for source, settings in config.items() if source != M49),
                  key=lambda r: (r[0].lower(), r[1]))
    lines = ["_Written from the `about` records in [`sources.toml`](sources.toml) by "
             "`python -m pipeline sources-doc`; do not edit between the markers._", "",
             "| agency | source | contacted by | groupings |", "| --- | --- | --- | --- |"]
    lines += [f"| {name} | [{source}](docs/sources/{source}.md) | {_way(contact(settings))} "
              f"| {about(settings)['groupings'] or 'not given'} |" for name, source, settings in rows]
    return "\n".join(lines)


def _address(url: str) -> str:
    if "{" in url:
        return f"`{url}` (the run fills in the part in braces)"
    return f"<{url}>"


def _addresses(addresses: dict[str, str]) -> str:
    return "<br>".join(f"`{key}`: {_address(url)}" for key, url in addresses.items()) or "none"


def _name(source: str, settings: dict) -> str:
    """The source, linked to its fact sheet."""
    name = f"[{source}](sources/{source}.md)"
    return name if settings.get("enabled") else f"{name} (not enabled)"


def page(config: dict) -> str:
    """The page, for these tables of sources.toml."""
    contacts = {source: contact(settings) for source, settings in sorted(config.items())}
    order = list(CONTACT) + ([NOT_STATED] if any(c.by == NOT_STATED for c in contacts.values())
                             else [])
    ways = {way: sum(1 for c in contacts.values() if c.by == way) for way in order}
    groupings = sum(1 for source in contacts if source != M49)
    lines = [
        "# How each source is contacted",
        "",
        f"Written from [`sources.toml`](../sources.toml) by `python -m pipeline sources-doc`. "
        "Do not edit this page by hand: change `sources.toml` and run the command again. The "
        "offline tests fail when the page and `sources.toml` disagree.",
        "",
        f"`sources.toml` has {len(contacts)} tables: {groupings} sources of groupings"
        + (" and the UN M49 country list, which stamps every row with its M49 code"
           if M49 in contacts else "")
        + f". By way of contact: {ways_count(ways)}. Every address is public and needs no key.",
        "",
        "The summary of each daily run has a shorter version of this table, for the sources "
        "that run read, with each source's main address (`url`) only. Each source's name "
        "links to its fact sheet, in [`sources/`](sources/): what the agency publishes, what "
        "this table carries, how it is read and checked, and how to check it by hand.",
        "",
        "## The four ways",
        "",
        "| contacted by | what it means | sources |",
        "| --- | --- | ---: |",
    ]
    lines += [f"| {way} | {CONTACT.get(way, 'the table in sources.toml does not say.')} "
              f"| {ways[way]} |" for way in order]
    lines += [
        "",
        "An API is used wherever the agency has one that gives the same information. A web "
        "page or a file is read only when the agency publishes the list no other way. A list "
        "is kept by hand only when a program cannot read it at all: a table in a report, or "
        "a site that answers a program with a browser check instead of the page.",
        "",
        "A source that cannot be read, or whose answer fails a check, is held: its published "
        "rows stay as they were and an issue is opened. That holds for every way of contact.",
        "",
        "**The addresses.** `url` is the main one. A source may read more than one address, "
        "and each is listed under the key `sources.toml` gives it. `m49_url` is the UN M49 "
        "country list (an API of the UN Statistics Division): a source that names countries, "
        "or codes them another way, reads it to match each country to its ISO code. For a "
        "list kept by hand, `url` is the page it was copied from; the run does not contact it.",
    ]
    for way in order:
        sources = [s for s, c in contacts.items() if c.by == way]
        if not sources:
            continue
        lines += ["", f"## {way}", ""]
        if way == "static":
            lines += ["| source | agency | country id | file | its notes | copied from |",
                      "| --- | --- | --- | --- | --- | --- |"]
            for source in sources:
                settings, c = config[source], contacts[source]
                lines.append(
                    f"| {_name(source, settings)} | {settings.get('agency', '')} "
                    f"| {settings.get('country_id', '')} | [`{c.file}`](../{c.file}) "
                    f"| [`{c.notes}`](../{c.notes}) "
                    f"| {'<br>'.join(map(_address, c.addresses.values())) or 'not given'} |")
        else:
            lines += ["| source | agency | country id | format | addresses |",
                      "| --- | --- | --- | --- | --- |"]
            for source in sources:
                settings, c = config[source], contacts[source]
                lines.append(
                    f"| {_name(source, settings)} | {settings.get('agency', '')} "
                    f"| {settings.get('country_id', '')} | {c.format} "
                    f"| {_addresses(c.addresses)} |")
    return "\n".join(lines) + "\n"
