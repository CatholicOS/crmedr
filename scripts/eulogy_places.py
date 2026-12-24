#!/usr/bin/env python3
"""The places a eulogy prints, as Wikidata items (evidence for who its subject is).

data/places.json lists, per eulogy, the Latin phrases of its places with their role (death,
burial, ...); data/gazetteer.json resolves each phrase to an item. Only the entry's own
`wikidata` counts: the `sites` of a possible-sites marker are not the eulogy's place.
"""
import json
from pathlib import Path

from gazetteer_text import item_entry


def eulogy_places(places_doc, gazetteer):
    """{mrid: [{"role", "la", "qid", "label"}]} in places_doc order, one per (role, item); a place printed
    only in the Italian has "it" for "la" and is resolved by the gazetteer's places_it.

    `places_doc` and `gazetteer` are the whole documents ({"places": ...}). A phrase with no
    gazetteer entry, or an entry with no `wikidata`, is left out."""
    gaz, gaz_it = gazetteer["places"], gazetteer.get("places_it", {})
    out = {}
    for mrid, rows in places_doc["places"].items():
        seen, found = {}, []  # (role, qid) -> its row in found
        for row in rows:
            entry = item_entry(gaz, gaz_it, row, mrid)
            qid = entry.get("wikidata") if entry else None
            if not qid:
                continue
            printed = {"la": row["la"]} if "la" in row else {"it": row["it"]}
            if (row["role"], qid) in seen:
                kept = seen[(row["role"], qid)]
                if "la" in printed and "la" not in kept:  # the Latin printing, in its Latin row's place
                    found.remove(kept)
                    del kept["it"]
                    kept["la"] = printed["la"]
                    found.append(kept)
                continue
            seen[(row["role"], qid)] = {"role": row["role"], **printed, "qid": qid, "label": entry.get("label")}
            found.append(seen[(row["role"], qid)])
        out[mrid] = found
    return out


def load(repo_root):
    """eulogy_places of data/places.json and data/gazetteer.json under `repo_root`."""
    read = lambda name: json.loads(Path(repo_root).joinpath("data", name).read_text(encoding="utf-8"))  # noqa: E731
    return eulogy_places(read("places.json"), read("gazetteer.json"))
