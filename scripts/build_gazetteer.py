#!/usr/bin/env python3
"""Resolve each place designation in data/places.json to a Wikidata item.

Each distinct `la` is resolved once to a Wikidata QID, a modern label and the
place's actual modern country. A place is `auto` only when exactly one
candidate passes every rule of the evidence bar; every other place goes to the
review change-set (crmedr-changeset/v1, op `resolve_place`) for
martyrology-frontend, and comes back through `apply` as `reviewed` or
`unresolved`; `decide-jev` writes Jev's item picks at a threshold as `jev`
(docs/superpowers/specs/2026-10-22-gazetteer-round-2-design.md). Places awaiting
review have no key in data/gazetteer.json.
See docs/superpowers/specs/2026-10-01-gazetteer-design.md.

  data/gazetteer.json          {la: {wikidata, label, country, status, ...}}
  data/gazetteer_review.json   the review change-set
  docs/gazetteer-report.md     progress, text_says, country preview
  data/places_variants_curated.json  a place's printed names ({QID: [names]}), checked by `check`

Usage:
  python3 build_gazetteer.py propose [repo_root]              (network)
  python3 build_gazetteer.py verify-suggestions [repo_root]   (network)
  python3 build_gazetteer.py apply <exported.json> [repo_root]
  python3 build_gazetteer.py check [repo_root]
  python3 build_gazetteer.py decide-jev --threshold X [repo_root]   Jev's picks at >= X, as `jev`
  python3 build_gazetteer.py search-more [repo_root]          (network) more candidates for places without one
  python3 build_gazetteer.py prune [repo_root]   drop non-place candidates from the queue
  python3 build_gazetteer.py refresh-countries [repo_root]   (network) re-read the queued candidates'
                                         countries from Wikidata, past the cache; nothing else changes
  python3 build_gazetteer.py split [--force] [repo_root]      (network) one card per eulogy for each phrase
                                         in data/gazetteer_scoped.json (a decided one only with --force)

A phrase in data/gazetteer_scoped.json names different places in different eulogies: it is resolved
per eulogy, keyed "<phrase>@<eulogy ID>" (gazetteer_text.place_key; readers use gazetteer_text.lookup).

Standard library only. Reads no private sources.
"""

import datetime
import json
import math
import os
import re
import sys
from pathlib import Path

from gazetteer_text import ISO_CODES, SCOPE, convention, fold, latin_nominatives, parse_italian, phrase_of, place_key
from gazetteer_jev import NONE_REASON
from wikidata import Wikidata, WikidataError

# auto: the evidence bar; reviewed: a curator; jev: Jev's pick at the decide-jev threshold.
STATUSES = ["auto", "reviewed", "jev", "unresolved"]
DECIDED_BY_HAND = ("reviewed", "jev")  # the statuses that may hold country null or countries
ENTRY_KEYS = ["wikidata", "label", "country", "countries", "sites", "status", "text_says", "note"]
QID = re.compile(r"^Q[1-9]\d*$")
SCHEMA = "crmedr-changeset/v1"
MAX_CANDIDATES = 10
CONFIDENCES = {"high", "medium", "low"}
# Places that pass the evidence bar but are known to be wrong, because both the
# Italian and Wikidata point to another place than the Latin names. They always
# go to review, with the reason shown in the op.
FORCE_REVIEW = {
    # mr:0303-winwaloeus: Cornubia Armoricae is Cornouaille in Brittany
    # (Landevennec, FR); the Italian prints "Nella Cornovaglia in Inghilterra".
    "In Cornúbia Armóricæ": "the Latin names Cornouaille in Brittany (Armorica), "
                            "not Cornwall; the Italian says Inghilterra",
}
# A place must lie this close to a stated region (a non-country item with
# coordinates and that Italian name). Measured on the first run: right places lie
# within 400 km of their region's point; wrong namesakes 700 km or more away.
MAX_REGION_KM = 500
PUBLISHED_KEYS = ["wikidata", "label", "description", "country", "countries", "la", "p9314", "coords", "types"]


def place_index(places, scoped=()):
    """The places by gazetteer key: a phrase in data/gazetteer_scoped.json once per eulogy, any other once."""
    index = {}
    for mr_id, items in places.items():
        for it in items:
            if "la" not in it:
                continue  # printed only in the Italian: resolved by hand in places_it
            slot = index.setdefault(place_key(it["la"], mr_id, scoped), {"it": set(), "occurrences": set()})
            if "it" in it:
                slot["it"].add(it["it"])
            slot["occurrences"].add(mr_id)
    return {la: {"it": sorted(v["it"]), "occurrences": sorted(v["occurrences"])}
            for la, v in index.items()}


def km(a, b):
    lat1, lon1, lat2, lon2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


def published(candidate, evidence):
    out = {k: candidate[k] for k in PUBLISHED_KEYS}
    out["evidence"] = evidence
    return out


# Items a name search returns that are never a place, though they have coordinates: {QID: what it is}.
NOT_PLACES = {"Q1472152": "the airship Italia (its coordinates are where it was lost)"}


def plausible(published_candidate, suggested=None):
    """Worth offering for review: a place type, or at least a location. A name
    search also returns films, songs, people, surnames and schools named after
    a city; none of those is ever the answer. The suggestion is always kept —
    some real places (Roman provinces, historical kingdoms) have neither — unless
    it is one of NOT_PLACES."""
    if published_candidate["wikidata"] in NOT_PLACES:
        return False
    return ("type" in published_candidate["evidence"] or bool(published_candidate.get("coords"))
            or published_candidate["wikidata"] == suggested)


def prune_queue(review):
    """Drop implausible candidates from every queued op; return how many."""
    dropped = 0
    for op in review["operations"]:
        suggested = (op.get("suggested") or {}).get("wikidata")
        kept = [c for c in op.get("candidates", []) if plausible(c, suggested)]
        dropped += len(op.get("candidates", [])) - len(kept)
        op["candidates"] = kept
    return dropped


def derive_text_says(its, country, countries=()):
    """The explicit modern-country claims of a place's Italian phrases that name
    another country than the one the place lies in (or than each of the several it lies in), one
    per phrase and claim; none for a place in no country."""
    lies_in = {country} if country else set(countries)
    if not lies_in:
        return []
    return [{"country": claim, "it": it} for it in its for claim in parse_italian(it)["claims"]
            if claim not in lies_in]


def auto_entry(candidate):
    return {"wikidata": candidate["wikidata"], "label": candidate["label"],
            "country": candidate["country"], "status": "auto"}


def _checks(c, parsed, noms, claims, region_sets, region_points):
    it_ok = bool(parsed) and all(any(fold(h) in c["names_it"] for h in p["heads"]) for p in parsed)
    # P9314 counts only when its slug is a form of the Latin head (u for v).
    u_noms = {n.replace("v", "u") for n in noms}
    la_ok = any(fold(x) in noms for x in c["la"]) or \
        any(t.replace("v", "u") in u_noms for t in c.get("p9314_names", []))
    country_problems = []
    if c["country"] is not None and c["country"] not in ISO_CODES:
        country_problems.append(f"{c['country']} is not an ISO 3166-1 alpha-2 code")
    elif c["country"] is None:
        country_problems.append("the item has no single current country (" + ", ".join(c["countries"]) + ")")
    else:
        for claim in sorted(claims):
            if claim != c["country"]:
                country_problems.append(f"the Italian says {claim}, the item is in {c['country']}")
        if parsed and not claims and not region_sets and not c.get("iso_self") and c["country"] != "IT":
            # The CEI edition names no region or country for places in Italy.
            country_problems.append("the Italian names no region or country (in the CEI edition: "
                                    f"Italy); the item is in {c['country']}")
        for region, isos in region_sets.items():
            if c["country"] not in isos:
                country_problems.append(f"region '{region}' is not in {c['country']}")
    region_problems = []
    for region, points in region_points.items():
        if not points:
            continue
        if not c.get("coords"):
            region_problems.append(f"region: the item has no coordinates to check against '{region}'")
            continue
        d = min(km(c["coords"], p) for p in points)
        if d > MAX_REGION_KM:
            region_problems.append(f"region: the item is {d:.0f} km from '{region}'")
    ok = {"it": it_ok, "la": la_ok, "country": not country_problems and not region_problems,
          "type": c["place_type"]}
    return ok, ["country: " + p for p in country_problems] + region_problems


def _score(la, parsed, claims, candidates, region_countries, region_coords):
    """(candidate, ok, problems, evidence, rank) per candidate, best first."""
    regions = list(dict.fromkeys(r for p in parsed for r in p["regions"]))
    region_sets = {r: region_countries(r) for r in regions} if candidates else {}
    region_points = {r: region_coords(r) for r in regions} if candidates else {}
    noms = latin_nominatives(la)
    scored = []
    for rank, c in enumerate(candidates):
        ok, problems = _checks(c, parsed, noms, {x["country"] for x in claims}, region_sets, region_points)
        evidence = [k for k in ("it", "la", "country", "type") if ok[k]] + (["p9314"] if c["p9314"] else [])
        scored.append((c, ok, problems, evidence, rank))
    scored.sort(key=lambda s: (-sum(s[1].values()), s[4]))
    return scored


def candidate_evidence(la, item, candidate, region_countries, region_coords=lambda region: []):
    la = phrase_of(la)
    """The evidence evaluate() would give this one candidate for this place."""
    parsed = [parse_italian(it) for it in item["it"]]
    claims = [{"country": iso, "it": it} for it, p in zip(item["it"], parsed) for iso in p["claims"]]
    [scored] = _score(la, parsed, claims, [candidate], region_countries, region_coords)
    return scored[3]


def evaluate(la, item, candidates, region_countries, region_coords=lambda region: []):
    la = phrase_of(la)
    parsed = [parse_italian(it) for it in item["it"]]
    claims = [{"country": iso, "it": it} for it, p in zip(item["it"], parsed) for iso in p["claims"]]
    scored = _score(la, parsed, claims, candidates, region_countries, region_coords)
    passing = [s for s in scored if all(s[1].values())]
    failed = []
    if not parsed:
        failed.append("no Italian phrase")
    if not candidates:
        failed.append("no candidates found")
    if len(passing) > 1:
        failed.append(f"{len(passing)} candidates pass every rule")
    elif not passing and scored:
        named = [s for s in scored if s[1]["it"]]
        if parsed and not named:
            failed.append("no item has the Italian name of every variant")
        else:
            best = named[0] if named else scored[0]
            if not best[1]["la"]:
                failed.append("latin: no Latin label, alias or P9314 matches")
            failed += best[2]
            if not best[1]["type"]:
                failed.append("type: the item is not a place")
    return {"auto": passing[0][0] if len(passing) == 1 else None,
            # Diagnosed against every candidate above; only plausible ones are offered.
            "candidates": [c for c in (published(s[0], s[3]) for s in scored) if plausible(c)][:MAX_CANDIDATES],
            "failed": failed, "claims": claims}


def validate_variants(variants, gazetteer):
    """The errors of data/places_variants_curated.json ({QID: [names]}): each QID is a place the
    gazetteer decided, its names a list of at least two distinct non-empty names (a place printed
    "X seu Y")."""
    errors, decided = [], {e.get("wikidata") for e in gazetteer.values()}
    for qid, names in variants.items():
        if qid.startswith("$"):
            continue
        where = f"places_variants_curated {qid!r}"
        if not QID.match(qid) or qid not in decided:
            errors.append(f"{where}: not the QID of a place in data/gazetteer.json")
        if not isinstance(names, list) or len(names) < 2 or not all(isinstance(n, str) and n.strip() for n in names):
            errors.append(f"{where}: expected a list of two or more names")
        elif len({fold(n) for n in names}) != len(names):
            errors.append(f"{where}: a name is listed twice")
    return errors


def validate(gazetteer, index, review_ops=()):
    errors = []
    for la, e in gazetteer.items():
        where = f"gazetteer {la!r}"
        if la not in index:
            errors.append(f"{where}: not a place in data/places.json (remove or re-key it)")
            continue
        if set(e) - set(ENTRY_KEYS):
            errors.append(f"{where}: unknown keys {sorted(set(e) - set(ENTRY_KEYS))}")
        status = e.get("status")
        if status not in STATUSES:
            errors.append(f"{where}: status {status!r} not in {STATUSES}")
            continue
        if "sites" in e:
            errors += [f"{where}: {p}" for p in _sites_problems(e)]
        if status == "unresolved":
            if e.get("wikidata") is not None:
                errors.append(f"{where}: unresolved needs wikidata null")
            if not e.get("note"):
                errors.append(f"{where}: unresolved needs a note")
            if "label" in e or "country" in e or "text_says" in e:
                errors.append(f"{where}: unresolved has no label, country or text_says")
            continue
        if not isinstance(e.get("wikidata"), str) or not QID.match(e["wikidata"]):
            errors.append(f"{where}: wikidata {e.get('wikidata')!r} is not a QID")
        if not e.get("label"):
            errors.append(f"{where}: missing label")
        if "countries" in e:
            problems = _countries_problems(e)
            errors += [f"{where}: {p}" for p in problems]
            if problems:
                continue  # text_says cannot be derived from a malformed list
        elif status in DECIDED_BY_HAND and "country" in e and e["country"] is None:
            pass  # decided as in no single country (a macro-area such as the Orient)
        elif e.get("country") not in ISO_CODES:
            errors.append(f"{where}: country {e.get('country')!r} is not an ISO 3166-1 alpha-2 code")
        elif convention(e["country"]) != e["country"]:
            errors.append(f"{where}: country {e['country']} must be {convention(e['country'])} "
                          "(COUNTRY_CONVENTIONS in scripts/gazetteer_text.py)")
        expected = derive_text_says(index[la]["it"], e.get("country"), e.get("countries") or ())
        if e.get("text_says", []) != expected:
            errors.append(f"{where}: text_says {e.get('text_says', [])!r} is not the one derived from "
                          f"the Italian phrases and country {e.get('country')}: {expected!r}")
    for op in review_ops:
        if op.get("id") not in index:
            # An extractor fix can change a phrase while a card for the old one is still queued.
            errors.append(f"review {op.get('id')!r}: not a place in data/places.json (re-key or drop the card)")
        # A redecide card re-opens a decided place (a finer item found later): the entry stays live until it is decided.
        if op.get("redecide") is True:
            if op.get("id") not in gazetteer:
                errors.append(f"review {op.get('id')!r}: redecide is for a decided place, and this one is not")
        elif op.get("id") in gazetteer:
            errors.append(f"gazetteer {op['id']!r}: decided but also queued in data/gazetteer_review.json")
        for c in op.get("candidates", []):
            if set(c) != set(PUBLISHED_KEYS) | {"evidence"}:
                errors.append(f"review {op.get('id')!r}: candidate {c.get('wikidata')} has keys {sorted(c)}, "
                              f"not the published ones (PUBLISHED_KEYS and evidence)")
    return errors


def _sites_problems(e):
    """A place whose site is disputed (Emmaus, Salem): its item stands for the place, and `sites`
    lists the items of its proposed sites (curated from its Wikidata "said to be the same as",
    P460), which the frontend's map shows as possible sites. Reviewed only: a person chose them."""
    sites = e["sites"]
    if e.get("status") != "reviewed":
        return ["sites needs status reviewed"]
    if not isinstance(sites, list) or len(sites) < 2:
        return [f"sites {sites!r} is not a list of two or more items"]
    if not all(isinstance(q, str) and QID.match(q) for q in sites):
        return [f"sites {sites!r}: every site is a QID"]
    if len(set(sites)) != len(sites):
        return [f"sites {sites!r} lists an item twice"]
    if e.get("wikidata") in sites:
        return [f"sites {sites!r} lists the place itself"]
    return []


def _countries_problems(e):
    """A place in several countries (Frisia: NL and DE): reviewed, country null, and two or more
    distinct ISO codes, each as COUNTRY_CONVENTIONS writes it."""
    countries = e["countries"]
    if e.get("status") not in DECIDED_BY_HAND or "country" not in e or e["country"] is not None:
        return ["countries needs status reviewed or jev, and country null"]
    if not isinstance(countries, list) or len(countries) < 2 or not all(isinstance(c, str) for c in countries):
        return [f"countries {countries!r} is not a list of two or more codes (one country goes in country)"]
    if len(set(countries)) != len(countries):
        return [f"countries {countries!r} lists a code twice"]
    bad = [c for c in countries if c not in ISO_CODES or convention(c) != c]
    return [f"countries: {c!r} is not an ISO 3166-1 alpha-2 code as COUNTRY_CONVENTIONS writes it"
            for c in bad]


def italian_only(places):
    """The places printed only in the Italian ({it: [eulogies]}): curated items with no la."""
    out = {}
    for mr_id, items in places.items():
        for it in items:
            if "la" not in it:
                out.setdefault(it["it"], []).append(mr_id)
    return out


def validate_places_it(places_it, places):
    """places_it resolves each place printed only in the Italian (key: the Italian as printed, or
    `phrase@eulogy` for one eulogy), by hand: status reviewed or unresolved, and no other key."""
    errors, printed = [], italian_only(places)
    for key, e in places_it.items():
        where = f"gazetteer places_it {key!r}"
        phrase, scoped, mr_id = key.partition(SCOPE)  # "phrase@" (no eulogy) is scoped to none
        if phrase not in printed or (scoped and mr_id not in printed[phrase]):
            errors.append(f"{where}: not a place printed only in the Italian in data/places.json")
            continue
        if not isinstance(e, dict):
            errors.append(f"{where}: an entry is an object, not {e!r}")
            continue
        if e.get("status") not in ("reviewed", "unresolved"):
            errors.append(f"{where}: status must be reviewed or unresolved (places_it is decided by hand)")
            continue
        # The entry rules of the Latin places (QID, label, country or countries, text_says, unresolved),
        # with the Italian phrase as the place's only printed Italian.
        errors += [m.replace(f"gazetteer {key!r}", where, 1)
                   for m in validate({key: e}, {key: {"it": [phrase], "occurrences": printed[phrase]}})]
    for phrase, ids in sorted(printed.items()):
        for mr_id in ids:
            if f"{phrase}{SCOPE}{mr_id}" not in places_it and phrase not in places_it:
                errors.append(f"{mr_id}: the place {phrase!r}, printed only in the Italian, has no entry "
                              f"in places_it")
    return errors


def render_json(gazetteer, places_it=None):
    out = {
        "$comment": "Each place designation of data/places.json (key: the Latin as printed) resolved "
                    "to a Wikidata item, its label and the place's actual modern country (ISO 3166-1 "
                    "alpha-2; null for a reviewed place in no single country, such as the Orient, with `countries` "
                    "listing them when it lies in several, such as Frisia). status: auto (passed the evidence bar), reviewed (decided by a person), "
                    "unresolved (no suitable item). text_says: the modern country a printed Italian "
                    "phrase names wrongly. sites: for a place whose site is disputed (Emmaus), the "
                    "items of its proposed sites, shown on the map as possible sites. note: a curator's explanation "
                    "for an unresolved place or a reviewed edit. Places awaiting review are absent. places_it: "
                    "the places printed only in the Italian (curated items with no la; key: the Italian as "
                    "printed), resolved by hand. Generated by "
                    "scripts/build_gazetteer.py; see docs/canonicalization-report.md (Gazetteer). "
                    "Draft pending committee review.",
        "statuses": STATUSES,
        "places": {la: {k: e[k] for k in ENTRY_KEYS if k in e} for la, e in sorted(gazetteer.items())},
    }
    if places_it:
        out["places_it"] = {k: {f: e[f] for f in ENTRY_KEYS if f in e} for k, e in sorted(places_it.items())}
    return json.dumps(out, ensure_ascii=False, indent=2) + "\n"


def gather_candidates(item, client):
    seen = {}
    for it in item["it"]:
        for head in parse_italian(it)["heads"]:
            for c in client.candidates(head):
                seen.setdefault(c["wikidata"], c)
    return list(seen.values())


def make_op(la, item, result, old):
    op = {"op": "resolve_place", "id": la, "la": phrase_of(la), "it": item["it"],
          "occurrences": item["occurrences"], "claims": result["claims"],
          "failed": result["failed"], "candidates": result["candidates"]}
    for key in ("suggested", "reasoning", "confidence"):
        if old and key in old:
            op[key] = old[key]
    # text_says is derived when the place is decided; a suggestion carries none.
    if op.get("suggested") and "text_says" in op["suggested"]:
        op["suggested"] = {k: v for k, v in op["suggested"].items() if k != "text_says"}
    # The suggestion may be pruned from a fresh search as implausible; carry it over.
    suggested = (op.get("suggested") or {}).get("wikidata")
    if suggested and all(c["wikidata"] != suggested for c in op["candidates"]):
        kept = next((c for c in old.get("candidates", []) if c["wikidata"] == suggested), None)
        if kept:
            op["candidates"] = op["candidates"] + [kept]
    op["decision"] = None
    op["edited"] = None
    return op


def new_changeset(operations):
    return {"schema": SCHEMA, "generated_by": "scripts/build_gazetteer.py",
            "generated_at": datetime.date.today().isoformat(),
            "base": {"edition": "martyrologium_romanum_2004", "registry": "data/places.json"},
            "operations": operations}


def _sort_ops(ops):
    return sorted(ops, key=lambda op: (-len(op.get("occurrences", [])), op["id"]))


def propose(gazetteer, review, index, client, force_review=FORCE_REVIEW):
    ops = {op["id"]: op for op in review["operations"]}
    not_processed = []
    for la in sorted(index):
        if la in gazetteer:
            continue
        try:
            result = evaluate(la, index[la], gather_candidates(index[la], client), client.region_countries,
                              getattr(client, "region_coords", lambda region: []))
        except WikidataError as e:
            not_processed.append((la, str(e)))
            continue
        if la in force_review:
            result["auto"] = None
            result["failed"].append("forced review: " + force_review[la])
        suggested = (ops.get(la, {}).get("suggested") or {}).get("wikidata")
        if result["auto"] and suggested and suggested != result["auto"]["wikidata"]:
            result["failed"].append(f"the suggestion ({suggested}) disagrees with the item that passes "
                                    f"every rule ({result['auto']['wikidata']})")
            result["auto"] = None
        if result["auto"]:
            gazetteer[la] = auto_entry(result["auto"])
            ops.pop(la, None)
        else:
            ops[la] = make_op(la, index[la], result, ops.get(la))
    review["operations"] = _sort_ops(ops.values())
    review["generated_at"] = datetime.date.today().isoformat()
    return not_processed


_QUALIFIERS = re.compile(r"\s+(?:di|del|della|dei|degli|in)\s", re.IGNORECASE)


def _more_queries(item):
    """(text, language) pairs: each Italian head of the item without its qualifier (Italian heads only;
    the Latin nominatives are added by search_more)."""
    queries = []

    def add(text, language):
        if text and (text, language) not in queries:
            queries.append((text, language))

    for it in item["it"]:
        for head in parse_italian(it)["heads"]:
            m = _QUALIFIERS.search(head + " ")
            add((head[:m.start()] if m else head).strip(), "it")
    return queries


def search_more(review, index, client):
    """Search again for the places Jev found no candidate for; returns the number of cards that gained
    candidates. On a card that already had candidates (Jev rejected them all), `failed` and `claims` are
    kept and the new candidates are appended, so it may exceed MAX_CANDIDATES. The raised WikidataError cards are left
    unchanged and listed in search_more.not_processed."""
    changed, not_processed = 0, []
    for op in review["operations"]:
        jev = op.get("jev") or {}
        searched = jev.get("kind") == "place" and (
            not op.get("candidates") or (jev.get("decision") == "reject" and jev.get("reason") == NONE_REASON))
        if not searched or op.get("op") != "resolve_place" or op["id"] not in index:
            continue
        key, la = op["id"], op["la"]  # the gazetteer key (per eulogy for a scoped phrase), the printed phrase
        queries = _more_queries(index[key])
        for nominative in sorted(latin_nominatives(la)):
            queries += [(nominative, "la"), (nominative, "it")]
        known = {c["wikidata"] for c in op.get("candidates", [])}
        raw = {}
        try:
            for text, language in dict.fromkeys(queries):
                for c in client.candidates(text, language=language):
                    if c["wikidata"] not in known:
                        raw.setdefault(c["wikidata"], c)
            result = evaluate(key, index[key], list(raw.values()), client.region_countries,
                              getattr(client, "region_coords", lambda region: [])) if raw else None
        except WikidataError as e:
            not_processed.append((key, str(e)))
            continue
        if not result:
            continue
        new = [c for c in result["candidates"] if c["wikidata"] not in known]
        if not new:
            continue
        if not op.get("candidates"):
            op["failed"], op["claims"] = result["failed"], result["claims"]
        op["candidates"] = op.get("candidates", []) + new
        op.pop("jev", None)
        changed += 1
    search_more.not_processed = not_processed
    return changed


def refresh_countries(review, client):
    """Re-read the country and countries of every queued card's candidates (client.items: enriched
    summaries by QID), as Wikidata and the country rules give them now. Nothing else on a card changes:
    not Jev's answer, the suggestion, the decision. Returns the number of candidates that changed; a
    candidate Wikidata no longer has is left as it was."""
    qids = [c["wikidata"] for op in review["operations"] for c in op.get("candidates", [])]
    fresh = client.items(qids)
    changed = 0
    for op in review["operations"]:
        for c in op.get("candidates", []):
            f = fresh.get(c["wikidata"])
            if f and (c.get("country"), c.get("countries")) != (f["country"], f["countries"]):
                c["country"], c["countries"] = f["country"], f["countries"]
                changed += 1
    return changed


def _cell(s):
    return str(s).replace("|", "\\|")


def render_report(gazetteer, index, review_ops, not_processed=()):
    counts = {s: sum(1 for e in gazetteer.values() if e["status"] == s) for s in STATUSES}
    text_says = [(la, e["country"], ts["country"]) for la, e in sorted(gazetteer.items())
                 for ts in e.get("text_says", [])]
    lines = [
        "# Gazetteer report",
        "",
        "Generated by `scripts/build_gazetteer.py`. It holds place designations, IDs and "
        "Wikidata QIDs only.",
        "",
        "## Progress",
        "",
        f"{len(index)} distinct places; {len(gazetteer)} decided; {len(review_ops)} awaiting review"
        + (f"; {len(not_processed)} not processed (network)" if not_processed else "") + ".",
        "",
        "| Status | Places |",
        "| --- | --- |",
        *[f"| {s} | {counts[s]} |" for s in STATUSES],
        "",
        "## Awaiting review",
        "",
        "In `data/gazetteer_review.json`, most frequent first.",
        "",
        "| Place | Occurrences | Why not auto |",
        "| --- | --- | --- |",
        *[f"| {_cell(op['id'])} | {len(op.get('occurrences', []))} | {_cell('; '.join(op.get('failed', [])))} |"
          for op in review_ops],
        "",
        "## The text names another country (text_says)",
        "",
        "| Place | Country | The text says |",
        "| --- | --- | --- |",
        *([f"| {_cell(la)} | {c} | {t} |" for la, c, t in text_says] or ["| | | |"]),
    ]
    if not_processed:
        lines += ["", "## Not processed (network)", "",
                  *[f"- {_cell(la)}: {_cell(err)}" for la, err in not_processed]]
    return "\n".join(lines) + "\n"


def _read_json(path, default):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else default


def load_state(repo_root):
    data = repo_root / "data"
    places = json.loads((data / "places.json").read_text(encoding="utf-8"))["places"]
    gazetteer = _read_json(data / "gazetteer.json", {"places": {}})["places"]
    review = _read_json(data / "gazetteer_review.json", new_changeset([]))
    return gazetteer, review, place_index(places, read_scoped(repo_root))


SCOPED = "data/gazetteer_scoped.json"


def read_scoped(repo_root):
    """The phrases resolved per eulogy ({phrase: why}; "$" keys are comments)."""
    doc = _read_json(Path(repo_root) / SCOPED, {})
    return {k: v for k, v in doc.items() if not k.startswith("$")}


def validate_scoped(scoped, places):
    """Each phrase resolved per eulogy is printed, and says why."""
    printed = {it["la"] for items in places.values() for it in items if "la" in it}
    errors = [f"{SCOPED}: {la!r} is not a place in data/places.json" for la in sorted(set(scoped) - printed)]
    errors += [f"{SCOPED}: {la!r} needs a reason" for la, why in sorted(scoped.items())
               if not isinstance(why, str) or not why.strip()]
    return errors


def split(gazetteer, review, index, client, scoped, force=False):
    """Replace each phrase resolved per eulogy, decided or queued as one place, by one card per
    eulogy (searched and evaluated as `propose` does). A decided phrase is refused unless `force`,
    which drops its entry. Returns (cards added, phrases refused, not processed)."""
    ops = {op["id"]: op for op in review["operations"]}
    added, refused, not_processed = 0, [], []
    for la in sorted(scoped):
        if la in gazetteer and not force:
            refused.append(la)
            continue
        gazetteer.pop(la, None)
        ops.pop(la, None)
        for key in sorted(k for k in index if phrase_of(k) == la and k != la):
            if key in gazetteer or key in ops:
                continue
            try:
                result = evaluate(key, index[key], gather_candidates(index[key], client), client.region_countries,
                                  getattr(client, "region_coords", lambda region: []))
            except WikidataError as e:
                not_processed.append((key, str(e)))
                continue
            ops[key] = make_op(key, index[key], result, None)
            added += 1
    review["operations"] = _sort_ops(ops.values())
    return added, refused, not_processed


def write_state(repo_root, gazetteer, review, index, not_processed=()):
    errors = validate(gazetteer, index, review["operations"])
    if errors:
        sys.exit("invalid gazetteer:\n" + "\n".join(errors))
    data = repo_root / "data"
    places_it = _read_json(data / "gazetteer.json", {}).get("places_it")  # decided by hand: kept as it is
    # Written whole and then moved into place: an interrupted write leaves the old file, with its places_it.
    tmp = data / "gazetteer.json.tmp"
    tmp.write_text(render_json(gazetteer, places_it), encoding="utf-8")
    os.replace(tmp, data / "gazetteer.json")
    (data / "gazetteer_review.json").write_text(
        json.dumps(review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (repo_root / "docs" / "gazetteer-report.md").write_text(
        render_report(gazetteer, index, review["operations"], not_processed), encoding="utf-8")


def _resolve(op, client, its):
    """The entry for one decided op, or an error message."""
    la, decision = op["id"], op["decision"]
    suggested, edited = op.get("suggested") or {}, op.get("edited") or {}
    if decision == "reject":
        reason = (edited.get("reason") or "").strip()
        if not reason:
            return None, f"{la!r}: reject needs a reason (edited.reason)"
        return {"wikidata": None, "status": "unresolved", "note": reason}, None
    if decision not in ("accept", "edit"):
        return None, f"{la!r}: unknown decision {decision!r}"
    candidates = op.get("candidates", [])
    qid = (edited.get("wikidata") if decision == "edit" else None) or suggested.get("wikidata") \
        or (candidates[0]["wikidata"] if candidates else None)
    if not qid or not QID.match(qid):
        return None, f"{la!r}: no item chosen"
    chosen = next((c for c in candidates if c["wikidata"] == qid), None) or client.candidate(qid)
    if chosen is None:
        return None, f"{la!r}: no such item {qid}"
    from_suggestion = suggested.get("wikidata") == qid
    edit = edited if decision == "edit" else {}
    if edit.get("countries") is not None:
        countries = list(dict.fromkeys(convention(c) for c in edit["countries"]))
        if edit.get("country") or edit.get("no_country"):
            return None, f"{la!r}: edited.countries goes without edited.country and edited.no_country"
        if len(countries) < 2:
            return None, f"{la!r}: edited.countries needs two or more codes (one country goes in edited.country)"
        entry = {"wikidata": qid, "label": chosen["label"], "country": None, "countries": countries,
                 "status": "reviewed"}
        text_says = derive_text_says(its, None, countries)
        if text_says:
            entry["text_says"] = text_says
        if edit.get("reason"):
            entry["note"] = edit["reason"]
        return entry, None
    # A suggestion in no single country (the Orient) is accepted as such, not with the candidate's own P17.
    if edit.get("no_country") or (decision == "accept" and from_suggestion and suggested.get("no_country") is True):
        if edit.get("country"):
            return None, f"{la!r}: edited.no_country and edited.country are both set"
        return {"wikidata": qid, "label": chosen["label"], "country": None, "status": "reviewed",
                **({"note": edit["reason"]} if edit.get("reason") else {})}, None
    # As the review card shows it: the candidate's one ISO code when its P17 also names a state
    # without one (Babylon: Ancient Rome and IQ).
    iso = list(dict.fromkeys(c for c in chosen.get("countries") or [] if c in ISO_CODES))
    country = edit.get("country") or (suggested.get("country") if from_suggestion else None) \
        or chosen.get("country") or (iso[0] if len(iso) == 1 else None)
    if not country:
        return None, f"{la!r}: {qid} needs a country (no single current P17; use edit, or edited.no_country)"
    country = convention(country)
    # Derived from the place's Italian and the final country, never taken from the decision.
    text_says = derive_text_says(its, country)
    entry = {"wikidata": qid, "label": chosen["label"], "country": country, "status": "reviewed"}
    if text_says:
        entry["text_says"] = text_says
    if edit.get("reason"):
        entry["note"] = edit["reason"]
    return entry, None


def _jev_edit(op):
    """The edit Jev's pick stands for (wikidata, and country or countries), or None: the pick must be
    one of the card's candidates, and have a country: Jev's, else the suggestion's country or
    countries when it suggests that item, else the candidate's own countries (one distinct code is a
    country, two or more are countries)."""
    jev = op.get("jev") or {}
    q = jev.get("wikidata")
    cand = next((c for c in op.get("candidates") or [] if c["wikidata"] == q), None)
    if jev.get("decision") not in ("accept", "edit") or cand is None:
        return None
    if jev.get("country") in ISO_CODES:  # a withdrawn code (Sark's CQ) falls through
        return {"wikidata": q, "country": jev["country"]}
    suggested = op.get("suggested") or {}
    if suggested.get("wikidata") == q and (suggested.get("country") or suggested.get("countries")):
        key = "country" if suggested.get("country") else "countries"
        return {"wikidata": q, key: suggested[key]}
    countries = list(dict.fromkeys(c for c in cand.get("countries") or [] if c in ISO_CODES))
    if not countries:
        return None
    return {"wikidata": q, "country": countries[0]} if len(countries) == 1 else {"wikidata": q, "countries": countries}


def decide_jev(gazetteer, review, index, client, threshold):
    """Write Jev's item picks at probability >= threshold as `jev` entries and take their cards off the
    queue: only cards the curator has not decided (no decision, or a Jev pre-fill), never a reject. A
    pick whose entry does not validate (a withdrawn country code, say) stays queued for the curator,
    listed under `invalid`; nothing invalid is written."""
    decided, invalid, skipped = {}, [], 0
    for op in review["operations"]:
        jev = op.get("jev") or {}
        mine = op.get("decision") is None or op.get("prefilled") == "jev"
        edit = _jev_edit(op) if mine and jev.get("probability", 0) >= threshold else None
        if edit is None or op["id"] not in index:
            skipped += 1
            continue
        entry, error = _resolve(dict(op, decision="edit", edited=edit), client, index[op["id"]]["it"])
        entry = dict(entry, status="jev") if entry else None
        if error or validate({op["id"]: entry}, index):
            invalid.append(op["id"])
        else:
            decided[op["id"]] = entry
    gazetteer.update(decided)
    review["operations"] = [op for op in review["operations"] if op["id"] not in decided]
    return {"decided": len(decided), "skipped": skipped, "invalid": invalid}


def apply_decisions(gazetteer, review, exported, index, client):
    if exported.get("schema") != SCHEMA:
        raise ValueError(f"not a {SCHEMA} document")
    decided, errors = {}, []
    # Only the queue, never the export, can re-open a decided place.
    redecide = {op["id"] for op in review["operations"] if op.get("redecide") is True}
    for op in exported.get("operations", []):
        if op.get("op") != "resolve_place" or op.get("decision") is None:
            continue
        la = op["id"]
        if la not in index:
            errors.append(f"{la!r}: not a place in data/places.json")
            continue
        if la in gazetteer and la not in redecide:
            errors.append(f"{la!r}: already decided in data/gazetteer.json")
            continue
        entry, error = _resolve(op, client, index[la]["it"])
        if error:
            errors.append(error)
        else:
            decided[la] = entry
    if not errors:
        trial = dict(gazetteer, **decided)
        errors = validate({la: trial[la] for la in decided}, index)
    if errors:
        raise ValueError("no decision applied:\n" + "\n".join(errors))
    gazetteer.update(decided)
    review["operations"] = [op for op in review["operations"] if op["id"] not in decided]
    return len(decided)


def verify_suggestions(review, index, client):
    errors, warnings = [], []
    for op in review["operations"]:
        s = op.get("suggested")
        if not s:
            continue
        la = op["id"]
        if op.get("confidence") not in CONFIDENCES:
            errors.append(f"{la!r}: confidence {op.get('confidence')!r} not in {sorted(CONFIDENCES)}")
        qid = s.get("wikidata")
        item = None
        if not isinstance(qid, str) or not QID.match(qid):
            errors.append(f"{la!r}: suggested wikidata {qid!r} is not a QID")
        else:
            candidates = op.setdefault("candidates", [])
            pos = next((i for i, c in enumerate(candidates) if c["wikidata"] == qid), None)
            item = candidates[pos] if pos is not None else None
            # A suggestion not found by the search, or added before its evidence was
            # computed, is evaluated like any searched candidate.
            if item is None or not item["evidence"]:
                raw = client.candidate(qid)
                if raw is None:
                    if item is None:
                        errors.append(f"{la!r}: no such item {qid}")
                else:
                    evidence = (candidate_evidence(la, index[la], raw, client.region_countries,
                                                   getattr(client, "region_coords", lambda region: []))
                                if la in index else [])
                    item = published(raw, evidence)
                    if pos is None:
                        candidates.append(item)
                    else:
                        candidates[pos] = item
        if "no_country" in s:  # a suggestion in no single country (the Orient, Western Oceania)
            if s["no_country"] is not True or "country" in s or "countries" in s:
                errors.append(f"{la!r}: suggested no_country must be true, without a country or countries")
        elif "countries" in s:  # a suggestion in several countries (Jerusalem: IL, PS)
            cs = s["countries"]
            if "country" in s or not isinstance(cs, list) or len(cs) < 2 \
                    or not all(isinstance(c, str) for c in cs) or len(set(cs)) != len(cs) \
                    or any(c not in ISO_CODES for c in cs):
                errors.append(f"{la!r}: suggested countries {cs!r} is not a list of two or more distinct "
                              "ISO codes, without a country")
        elif s.get("country") not in ISO_CODES:
            errors.append(f"{la!r}: suggested country {s.get('country')!r} is not an ISO code")
        elif item and item.get("country") and item["country"] != s["country"]:
            warnings.append(f"{la!r}: suggested country {s['country']} differs from the item's country "
                            f"{item['country']}; check the reasoning")
    return errors, warnings


def main(argv):
    if not argv or argv[0] not in {"propose", "verify-suggestions", "apply", "check", "prune", "search-more", "split",
                                   "decide-jev", "refresh-countries"}:
        sys.exit(__doc__)
    cmd, rest = argv[0], argv[1:]
    threshold = None
    if cmd == "decide-jev":
        if "--threshold" not in rest or rest.index("--threshold") + 1 >= len(rest):
            sys.exit(__doc__)
        at = rest.index("--threshold")
        try:
            threshold = float(rest[at + 1])
        except ValueError:
            sys.exit(__doc__)
        rest = rest[:at] + rest[at + 2:]
    force = "--force" in rest
    rest = [a for a in rest if a != "--force"]
    exported = None
    if cmd == "apply":
        if not rest:
            sys.exit(__doc__)
        exported, rest = Path(rest[0]), rest[1:]
    repo_root = Path(rest[0]) if rest else Path(__file__).resolve().parent.parent
    gazetteer, review, index = load_state(repo_root)
    client = Wikidata(repo_root / ".cache" / "wikidata", refresh=cmd == "refresh-countries")
    if cmd == "refresh-countries":
        changed = refresh_countries(review, client)
        write_state(repo_root, gazetteer, review, index)
        print(f"{changed} candidate countries refreshed; {len(review['operations'])} queued")
        return 0
    if cmd == "prune":
        dropped = prune_queue(review)
        write_state(repo_root, gazetteer, review, index)
        print(f"{dropped} non-place candidates dropped; {len(review['operations'])} queued")
        return 0
    if cmd == "decide-jev":
        counts = decide_jev(gazetteer, review, index, client, threshold)
        write_state(repo_root, gazetteer, review, index)
        for la in counts["invalid"]:
            print(f"left queued (the entry does not validate): {la!r}")
        print(f"{counts['decided']} decided by Jev at >= {threshold}; {len(review['operations'])} queued")
        return 0
    if cmd == "check":
        variants = _read_json(repo_root / "data" / "places_variants_curated.json", {})
        places = json.loads((repo_root / "data" / "places.json").read_text(encoding="utf-8"))["places"]
        errors = (validate(gazetteer, index, review["operations"]) + validate_variants(variants, gazetteer)
                  + validate_scoped(read_scoped(repo_root), places)
                  + validate_places_it(_read_json(repo_root / "data" / "gazetteer.json", {}).get("places_it", {}),
                                       places))
        print("\n".join(errors) or f"ok: {len(gazetteer)} places decided, {len(review['operations'])} queued")
        return 1 if errors else 0
    if cmd == "split":
        added, refused, not_processed = split(gazetteer, review, index, client, read_scoped(repo_root), force)
        write_state(repo_root, gazetteer, review, index, not_processed)
        for la in refused:
            print(f"refused: {la!r} is decided in data/gazetteer.json (--force drops it)")
        print(f"{added} per-eulogy cards added; {len(review['operations'])} queued; "
              f"{len(not_processed)} not processed")
        return 1 if refused or not_processed else 0
    if cmd == "propose":
        not_processed = propose(gazetteer, review, index, client)
        write_state(repo_root, gazetteer, review, index, not_processed)
        auto = sum(1 for e in gazetteer.values() if e["status"] == "auto")
        print(f"{len(index)} places; {auto} auto; {len(review['operations'])} awaiting review; "
              f"{len(not_processed)} not processed")
        return 1 if not_processed else 0
    if cmd == "search-more":
        n = search_more(review, index, client)
        not_processed = search_more.not_processed
        write_state(repo_root, gazetteer, review, index, not_processed)
        print(f"{n} cards gained candidates; {len(review['operations'])} queued"
              + (f"; {len(not_processed)} not processed" if not_processed else ""))
        return 1 if not_processed else 0
    if cmd == "verify-suggestions":
        errors, warnings = verify_suggestions(review, index, client)
        write_state(repo_root, gazetteer, review, index)
        print("\n".join(["ERROR " + e for e in errors] + ["CHECK " + w for w in warnings]) or "ok")
        return 1 if errors else 0
    try:
        n = apply_decisions(gazetteer, review, json.loads(exported.read_text(encoding="utf-8")), index, client)
    except ValueError as e:
        sys.exit(str(e))
    write_state(repo_root, gazetteer, review, index)
    print(f"{n} decisions applied; {len(review['operations'])} awaiting review")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
