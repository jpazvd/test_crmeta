"""One module per source. Each has parse(payload, ...) and fetch(config).

parse() is pure, so the tests feed it a recorded payload. fetch() is the only
part that touches the network.
"""
from . import (au, bis, dev_banks, fao, gavi, m49, oecd, static, uis, unctad, unicef, unsd,
               who, world_bank, wmr)

#: Source id in sources.toml -> the function that returns its rows. A source
#: whose table has a `file` instead of a `url` is a hand-kept list and is read
#: by "static".
FETCHERS = {
    "aiib": dev_banks.fetch_aiib,
    "au": au.fetch,
    "bis": bis.fetch,
    "cdb": dev_banks.fetch_cdb,
    "ebrd": dev_banks.fetch_ebrd,
    "fao": fao.fetch,
    "gavi": gavi.fetch,
    "gavi_partners": gavi.fetch_partners,
    "idb": dev_banks.fetch_idb,
    "isdb": dev_banks.fetch_isdb,
    "static": static.fetch,
    "m49": m49.fetch,
    "ndb": dev_banks.fetch_ndb,
    "oecd": oecd.fetch,
    "uis": uis.fetch,
    "unctad": unctad.fetch,
    "unicef": unicef.fetch,
    "unsd": unsd.fetch,
    "wbg": dev_banks.fetch_wbg,
    "who": who.fetch,
    "who_associates": who.fetch_associates,
    "who_members": who.fetch_members,
    "wmr": wmr.fetch,
    "world_bank": world_bank.fetch,
}
