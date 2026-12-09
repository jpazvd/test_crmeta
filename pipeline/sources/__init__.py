"""One module per source. Each has parse(payload, ...) and fetch(config).

parse() is pure, so the tests feed it a recorded payload. fetch() is the only
part that touches the network.
"""
from . import au, bis, fao, m49, oecd, static, uis, unctad, unicef, unsd, who, world_bank

#: Source id in sources.toml -> the function that returns its rows. A source
#: whose table has a `file` instead of a `url` is a hand-kept list and is read
#: by "static".
FETCHERS = {
    "au": au.fetch,
    "bis": bis.fetch,
    "fao": fao.fetch,
    "static": static.fetch,
    "m49": m49.fetch,
    "oecd": oecd.fetch,
    "uis": uis.fetch,
    "unctad": unctad.fetch,
    "unicef": unicef.fetch,
    "unsd": unsd.fetch,
    "who": who.fetch,
    "world_bank": world_bank.fetch,
}
