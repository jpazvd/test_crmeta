"""One module per source. Each has parse(payload, ...) and fetch(config).

parse() is pure, so the tests feed it a recorded payload. fetch() is the only
part that touches the network.
"""
from . import oecd, uis, unicef, unsd, who, world_bank

#: Source id in sources.toml -> the function that returns its rows.
FETCHERS = {
    "oecd": oecd.fetch,
    "uis": uis.fetch,
    "unicef": unicef.fetch,
    "unsd": unsd.fetch,
    "who": who.fetch,
    "world_bank": world_bank.fetch,
}
