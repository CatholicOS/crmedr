#!/usr/bin/env python3
"""Extract the places stated by each current eulogy (Latin editio altera 2004).

Each place is quoted exactly as printed in the Latin editio altera (`la`) and,
where the Italian (CEI) edition has it, in Italian (`it`), and given a role.
Place designations are factual and may be quoted; no other elogium text is
stored.
The opening place is extracted automatically and its role comes from
data/typology.json; places in the body come from data/places_curated.json.
Documented in docs/canonicalization-report.md ("Places").

  data/places.json        {id: [places]} for current IDs with a place
  docs/places-report.md   review report and curation candidates

Usage:
  python3 extract_places.py /path/to/martyrology-texts [repo_root]

Standard library only.
"""

import json
import re
import sys
import unicodedata
from pathlib import Path

from extract_typology import RECOVERY, latin_texts, load_texts

ROLES = ["death", "burial", "translation", "dedication", "cult", "birth", "education", "religious_life",
         "ministry", "foundation", "exile", "captivity", "journey", "mention"]
ROLE_OF_TYPOLOGY = {
    "dies_natalis": "death",
    "depositio": "burial",
    "translatio": "translation",
    "inventio": "translation",
    "dedicatio": "dedication",
    "ordinatio": "ministry",
    "celebratio": "cult",
    "commemoratio": "cult",
}
MAX_WORDS = 12

# The opening place ends at the first stop word that is lowercase, or at a stop
# word that opens the text in any case. The print capitalizes a saint inside a
# place name ("in monasterio Sancti N.") but not the subject's honorific.
STOP_WORDS = {
    "sanctus", "sancta", "sancti", "sanctae", "sanctæ", "sanctorum", "sanctarum",
    "beatus", "beata", "beati", "beatae", "beatæ", "beatorum", "beatarum",
    "depositio", "translatio", "inventio", "dedicatio", "ordinatio",
    "natalis", "passio", "transitus", "commemoratio", "commemorantur",
    "memoria", "festum", "sollemnitas", "dormitio",
    # "Sanctissimi Nominis ..." opens a feast; lowercase it would be a title.
    "sanctissimi", "sanctissimae", "sanctissimæ",
}
# Honorifics among the stop words. A text that opens with a capitalized one
# is a drop-cap memorial ("Sancti N., episcopi, ...") -- unless the first word
# after the first comma is a lowercase stop word: then the opening is a place
# named after a saint ("Sancti Trudonis Fani in Brabantia, transitus sancti N.").
HONORIFICS_LA = {w for w in STOP_WORDS if w.startswith(("sanct", "beat")) and not w.startswith("sanctissim")}
# A lowercase honorific right after one of these words names the place, not the
# subject ("Romæ in cœmetério sancti Lauréntii via Tiburtína, sancti N.").
NAMED_AFTER_A_SAINT = {"cœmeterio"}
WORD = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿæœÆŒ]+")
TRIM = " ,;: "
# A comma followed by a relative pronoun, a reign ("sub N. imperatore") or a
# time phrase starts a clause that is not part of the place; the phrase is
# cut there (it must stay verbatim, so the clause is never removed from the
# middle).
CLAUSE = re.compile(
    r",\s*(?:(?:quod|quam|quo|qui|quae|quæ|sub)\b|in eadem persecutione\b|(?:[a-z]+ )+post annis\b)")
# ", eodem die et anno" (on the same day and year) is not part of the place.
TIME_TAIL = re.compile(r",?\s*eodem die(?: et anno)?$")
BACK_REFS = {"Ibidem", "Item"}
EDITION_LA = "martyrologium_romanum_2004"
EDITION_IT = "martyrologium_romanum_2004_it_IT"
EDITION_EN = "martyrologium_romanum_2004_en_unofficial"
MISPRINT_KEYS = {"id", "edition", "printed", "intended", "verified"}
# A misprint in a footnote names it: the eulogy's nth footnote in that edition, from 1.
MISPRINT_OPTIONAL_KEYS = {"footnote"}
# A misprint is recorded as the misprinted word, or as the shortest phrase (up
# to three words) that makes it unique in the text ("un Inghilterra").
MISPRINT_MAX_WORDS = 3
# A whole eulogy printed a second time on another day (an entry-level print error):
# the duplicated eulogy's ID, the edition, and where the copy is printed.
DUPLICATED_ENTRY_KEYS = {"id", "edition", "month", "day", "before_entry", "verified"}


def _base(c):
    b = "".join(x for x in unicodedata.normalize("NFD", c) if not unicodedata.combining(x))
    return b if len(b) == 1 else c


def base_copy(text):
    """Strip accents one character to one, keeping ligatures and case, so
    that offsets in the copy are offsets in the printed text."""
    return "".join(_base(c) for c in text)


def _saint_named_place(text, copy, stop_words):
    first = WORD.match(copy)
    comma = copy.find(",")
    if not first or not first.group(0)[0].isupper() or first.group(0).lower() not in HONORIFICS_LA or comma < 0:
        return None
    after = WORD.search(copy, comma)
    if after and after.group(0)[0].islower() and after.group(0).lower() in stop_words:
        return text[:comma].strip(TRIM)
    return None


def opening_phrase(text, stop_words=STOP_WORDS):
    copy = base_copy(text)
    place = _saint_named_place(text, copy, stop_words)
    if place:
        return place
    prev = None
    for i, m in enumerate(WORD.finditer(copy)):
        w = m.group(0)
        if w.lower() in stop_words and (w[0].islower() or i == 0) and prev not in NAMED_AFTER_A_SAINT:
            phrase = text[:m.start()].strip(TRIM)
            break
        prev = w.lower()
    else:
        return None
    # "Item commemoratio ..." means "also, the commemoration of", not "at the
    # same place": there is no opening place.
    if base_copy(phrase) == "Item" and w.lower().startswith("commemora"):
        return None
    clause = CLAUSE.search(base_copy(phrase))
    if clause:
        phrase = phrase[:clause.start()].strip(TRIM)
    tail = TIME_TAIL.search(base_copy(phrase))
    if tail:
        phrase = phrase[:tail.start()].strip(TRIM)
    return phrase or None


def split_lead(phrase):
    copy = base_copy(phrase)
    if copy in BACK_REFS:
        return "back", None
    m = re.match(r"Item\b[\s,]*", copy)
    if m:
        return "place", phrase[m.end():]
    if re.match(r"Ibidem\b", copy):
        return "extend", phrase
    return "place", phrase


# Italian (CEI 2004). Same rule as the Latin: a stop word counts when it is
# lowercase or opens the text. "anniversario (della morte)" renders natalis,
# "martirio" passio, "Parimenti si commemorano" Item commemorantur.
STOP_WORDS_IT = {
    "san", "sant", "santo", "santa", "santi", "sante",
    "beato", "beata", "beati", "beate", "santissimo", "santissima",
    "memoria", "commemorazione", "commemorano", "parimenti",
    "deposizione", "traslazione", "natale", "anniversario", "martirio",
    "passione", "transito", "dedicazione", "festa", "solennita", "dormizione",
}
# A comma segment is kept when it opens with one of these (a locative or a
# modern-country hint such as ", nell'odierna Turchia"), unless it is a
# relative or time clause (CUT_IT).
LOCATIVE_IT = {
    "in", "nel", "nella", "nello", "nell", "nei", "negli", "nelle",
    "presso", "vicino", "sul", "sulla", "sulle", "sui", "al", "alla", "ai",
    "lungo", "tra", "fra", "ora", "oggi", "attualmente", "sempre", "ancora",
    "a", "ad", "all", "sull", "dal", "dall",
    # a naming clause ("chiamata poi Saint Albans") is part of the place, as
    # in the Latin ("postea ab eo Oswestria nuncupato")
    "chiamata", "chiamato",
}
CUT_IT = re.compile(
    r"^(?:dove|da lui|che|sotto|in odio)\b|\banni (?:dopo|piu tardi)\b|^(?:nello stesso )?giorno e anno\b"
    # a year (", nel 1597", ", nell'anno 1597"), not a distance (", al 120 miglio")
    r"|\b\d{3,4}\b(?! (?:miglio|miglia|km|chilometri|metri|passi)\b)")
BACK_REFS_IT = {"nello stesso luogo", "nella stessa citta"}
# Openings that name a time, not a place.
TIME_OPENINGS_IT = {"nello stesso giorno"}
HONORIFICS_IT = {"san", "sant", "santo", "santa", "santi", "sante",
                 "beato", "beata", "beati", "beate", "santissimo", "santissima"}
# The CEI edition prints some church and monastery names lowercase ("presso
# san Pietro", "monastero di sant'Elia"): an honorific directly after one of
# these, with no punctuation between, belongs to the place name.
PREPOSITIONS_IT = {
    "a", "ad", "di", "da", "in", "presso", "verso", "nel", "nella", "nello", "del",
    "della", "dello", "dei", "degli", "delle", "al", "alla", "sul", "sulla",
}
# A phrase ending in one of these was cut inside a place name.
FUNCTION_WORDS_IT = PREPOSITIONS_IT | {"il", "lo", "la", "i", "gli", "le", "e"}
MAX_WORDS_IT = 20


def italian_phrase(text, stop_words=STOP_WORDS_IT):
    """The Italian opening phrase, or None when there is none or it is a
    bare back-reference ("Nello stesso luogo")."""
    if not text:
        return None
    copy = base_copy(text)
    words = list(WORD.finditer(copy))
    for i, m in enumerate(words):
        w = m.group(0)
        if w.lower() in stop_words and (w[0].islower() or i == 0):
            if i and w.lower() in HONORIFICS_IT and words[i - 1].group(0).lower() in PREPOSITIONS_IT \
                    and not copy[words[i - 1].end():m.start()].strip(" ’'"):
                continue
            phrase = text[:m.start()].strip(TRIM)
            break
    else:
        return None
    segments = phrase.split(",")
    kept = segments[0]
    for seg in segments[1:]:
        s = base_copy(seg).strip().lower()
        first = WORD.match(s)
        if not s or CUT_IT.search(s) or not first or first.group(0) not in LOCATIVE_IT:
            break
        kept += "," + seg
    kept = kept.strip(TRIM)
    adverb = re.match(r"(?:Sempre|Ancora)\s+", base_copy(kept))
    if adverb:
        kept = kept[adverb.end():]
    if base_copy(kept).lower() in BACK_REFS_IT | TIME_OPENINGS_IT:
        return None
    return kept or None


# Openings not taken as one place: not a place at all, or several places recorded in data/places_curated.json.
NOT_A_PLACE = {
    "mr:0101-maria-dei-genetrix": "a time phrase (the octave of Christmas), not a place",
    "mr:0101-iustinus-episcopus": "two regions, Campania and Abruzzo, each its own place (curator, 2026-11-02)",
    "mr:1016-gerardus-maiella": "the Latin opens with Muro Lucano, his birthplace, the Italian with Materdomini, where he died: both in data/places_curated.json (curator, 2026-12-23)",
}


def lead_items(order, texts, typology, *, not_a_place, stop_words=STOP_WORDS):
    """Opening-place items by ID, and the IDs of back-references with no
    earlier place on their day, and the IDs of the bare back-references. A
    bare back-reference takes the `la` of the
    last place named that day and names that entry in `via`; an extended
    one keeps its own phrase and names its antecedent in `via` (and is
    reported as unresolved when it has none)."""
    items, unresolved, last, bare = {}, [], {}, set()
    for mrid, month, day in order:
        phrase = None if mrid in not_a_place else opening_phrase(texts[mrid], stop_words)
        if phrase is None:
            continue
        kind, la = split_lead(phrase)
        day_key = (month, day)
        item = {"role": ROLE_OF_TYPOLOGY[typology[mrid]]}
        if kind == "back":
            if day_key not in last:
                unresolved.append(mrid)
                continue
            root_la, root = last[day_key]
            item.update(la=root_la, source="lead", via=root)
            bare.add(mrid)
        else:
            item.update(la=la, source="lead")
            if kind == "extend":
                if day_key in last:
                    item["via"] = last[day_key][1]
                else:
                    # No antecedent: keep the printed phrase, but report it.
                    unresolved.append(mrid)
            # A later bare back-reference means "at the place just named",
            # which is this one (for an extend, its own printed phrase).
            last[day_key] = (la, mrid)
        items[mrid] = item
    return items, unresolved, bare


CURATED_KEYS = ("role", "la", "it", "person", "n", "occurrence", "occurrence_it")


def occurrences(text, form):
    """Start offsets of the exact, non-overlapping printings of form in text."""
    out, start = [], text.find(form) if form else -1
    while start >= 0:
        out.append(start)
        start = text.find(form, start + len(form))
    return out


def _printing(text, form, n, what, mrid):
    """(start, end) of the nth printing of form, or an error message."""
    found = occurrences(text, form)
    if n is None:
        if len(found) > 1:
            return None, f"{mrid}: {what} {form!r} is printed {len(found)} times; give its occurrence"
        n = 1
    if not isinstance(n, int) or n < 1 or n > len(found):
        return None, f"{mrid}: {what} {form!r} has no printing {n}"
    return (found[n - 1], found[n - 1] + len(form)), None


def _inherited(lead):
    """A bare back-reference's opening place: its root's la, not printed at its own opening."""
    return "via" in lead and not re.match(r"(?:Ibidem|Item)\b", base_copy(lead["la"]))


def validate_curated(curated, texts, current_ids, leads, texts_it=None, persons=None):
    errors = []
    for mrid, entries in curated.items():
        if mrid not in current_ids:
            errors.append(f"{mrid}: not a current ID")
            continue
        lead = leads.get(mrid)
        if lead and _inherited(lead):
            lead = None  # nothing of the root's name is printed at this eulogy's opening
        lead_at = occurrences(texts[mrid], lead["la"])[:1] if lead else []
        lead_span = (lead_at[0], lead_at[0] + len(lead["la"])) if lead_at else None
        lead_it = lead.get("it") if lead else None
        lead_at_it = occurrences((texts_it or {}).get(mrid, ""), lead_it)[:1] if lead_it else []
        lead_span_it = (lead_at_it[0], lead_at_it[0] + len(lead_it)) if lead_at_it else None
        names = {(p["name"], p.get("n", 1)) for p in (persons or {}).get(mrid, [])}
        seen = set()
        for it in entries:
            if not ({"role", "la"} <= set(it) <= set(CURATED_KEYS)
                    or {"role", "it"} <= set(it) <= set(CURATED_KEYS) - {"la", "occurrence"}):
                errors.append(f"{mrid}: curated item keys must be role, la and optionally "
                              f"{', '.join(CURATED_KEYS[2:])}, or role, it (a place printed only in "
                              f"the Italian) and optionally person, n, occurrence_it: {sorted(it)}")
                continue
            if it["role"] not in ROLES:
                errors.append(f"{mrid}: unknown role {it['role']!r}")
            if "la" in it:  # else a place printed only in the Italian: only its it is checked
                if not isinstance(it["la"], str) or not it["la"].strip():
                    errors.append(f"{mrid}: la is empty")
                    continue
                if it["la"] not in texts[mrid]:
                    errors.append(f"{mrid}: la is not verbatim in the elogium: {it['la']!r}")
                    continue
                if len(it["la"].split()) > MAX_WORDS:
                    errors.append(f"{mrid}: la has more than {MAX_WORDS} words")
                span, error = _printing(texts[mrid], it["la"], it.get("occurrence"), "la", mrid)
                if error:
                    errors.append(error)
                elif lead_span and span[0] < lead_span[1] and lead_span[0] < span[1]:
                    errors.append(f"{mrid}: la {it['la']!r} overlaps the opening place")
            if "it" in it:
                text_it = (texts_it or {}).get(mrid, "")
                if not isinstance(it["it"], str) or not it["it"].strip():
                    errors.append(f"{mrid}: it is empty")
                elif it["it"] not in text_it:
                    errors.append(f"{mrid}: it is not verbatim in the Italian elogium: {it['it']!r}")
                elif len(it["it"].split()) > MAX_WORDS_IT:
                    errors.append(f"{mrid}: it has more than {MAX_WORDS_IT} words")
                else:
                    span_it, error = _printing(text_it, it["it"], it.get("occurrence_it"), "it", mrid)
                    if error:
                        errors.append(error)
                    elif lead_span_it and span_it[0] < lead_span_it[1] and lead_span_it[0] < span_it[1]:
                        errors.append(f"{mrid}: it {it['it']!r} overlaps the opening place")
            elif "occurrence_it" in it:
                errors.append(f"{mrid}: occurrence_it without it")
            if "n" in it and "person" not in it:
                errors.append(f"{mrid}: n needs a person")
                continue
            if "person" in it and (not isinstance(it["person"], str) or not it["person"].strip()):
                errors.append(f"{mrid}: person must be a name: {it['person']!r}")
                continue
            if "n" in it and (type(it["n"]) is not int or it["n"] < 2):
                errors.append(f"{mrid}: n must be an integer of at least 2: {it['n']!r}")
                continue
            if "person" in it and persons is not None and (it["person"], it.get("n", 1)) not in names:
                who = it["person"] + (f"#{it['n']}" if "n" in it else "")
                errors.append(f"{mrid}: no person {who} in data/persons.json")
            printed = ("la", it["la"], it.get("occurrence", 1)) if "la" in it else (
                "it", it["it"], it.get("occurrence_it", 1))
            key = tuple(repr(v) for v in (*printed, it["role"], it.get("person"), it.get("n")))
            if key in seen:
                errors.append(f"{mrid}: duplicate item {it['role']} {printed[1]!r}")
            seen.add(key)
    return errors


def load_persons(repo_root):
    """The Latin 2004 persons of each eulogy (data/persons.json); missing file: none."""
    path = repo_root / "data" / "persons.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))["editions"].get(EDITION_LA, {})

# Role cues in the body, used only to list curation candidates.
CUES = {
    "birth": re.compile(r"\b(?:natus|nata|ortus|orta|oriundus|oriunda)\b"),
    "ministry": re.compile(r"\bepiscop(?:us|i) \w+ensis\b|\bsedem\b"),
    "burial": re.compile(r"\b(?:sepultus|sepulta|tumulatus|tumulata)\b"),
    "death": re.compile(r"\b(?:obiit|obdormivit|defunctus|defuncta|occubuit)\b"),
}


def cue_matches(text, stop_words=STOP_WORDS):
    """{role: [matched cue words]} for the cues outside the opening phrase."""
    rest = base_copy(text).lower()[len(opening_phrase(text, stop_words) or ""):]
    found = {role: sorted({m.group(0) for m in cue.finditer(rest)}) for role, cue in CUES.items()}
    return {role: words for role, words in sorted(found.items()) if words}


# Opening places over MAX_WORDS that are still pure place designations.
LONG_LEAD_OK = {
    "mr:0420-anastasius-pankiewicz": "a route between two camps (Dachau to Hartheim near Linz)",
    "mr:0514-theodora-guerin": "a village name plus its state and country",
    "mr:0721-gabriel-pergaud": "a prison ship at anchor off Rochefort",
    "mr:0827-ioannes-baptista-de-souzy-et-udalricus-guillaume": "a prison ship at anchor off Rochefort",
}


def _covered(text, items):
    """Spans of the printings the eulogy's items point at (a lead: its la's first printing; a bare
    back-reference: none)."""
    spans = []
    for it in items:
        if it["source"] == "lead" and _inherited(it) or "la" not in it:
            continue  # a bare back-reference, or a place printed only in the Italian, prints no Latin
        found = occurrences(text, it["la"])
        n = it.get("occurrence", 1)
        if 0 < n <= len(found):
            spans.append((found[n - 1], found[n - 1] + len(it["la"])))
    return spans


def load_mentioned(repo_root):
    """The persons each eulogy only mentions (data/persons_mentioned.json, by eulogy); missing file: none."""
    path = repo_root / "data" / "persons_mentioned.json"
    if not path.exists():
        return {}
    return {k: v for k, v in json.loads(path.read_text(encoding="utf-8")).items() if not k.startswith("$")}


def mentioned_text_spans(text, persons):
    """The code-point spans of the Latin text marks of the persons a eulogy only mentions (`persons`: its
    entries in data/persons_mentioned.json, marks in UTF-16 code units); a footnote mark covers nothing in
    the text."""
    from mentions_text import from_utf16  # mentions_text imports this module
    return [(from_utf16(text, m["start"]), from_utf16(text, m["end"])) for person in persons
            for m in (person.get("marks") or {}).get("la") or [] if m.get("where") == "text"]


def unrecorded(texts, places, known, mentioned=None):
    """{id: [la]}: known place designations printed in a eulogy at a printing no item covers. A place
    printed inside a Latin text mark of a person the eulogy only mentions (`mentioned`:
    data/persons_mentioned.json) is part of that name, not a place of the eulogy, and is not listed."""
    out = {}
    for mrid, text in texts.items():
        spans = _covered(text, places.get(mrid, [])) + mentioned_text_spans(text, (mentioned or {}).get(mrid, []))
        missing = sorted({la for la in known for s in occurrences(text, la)
                          if not any(a <= s and s + len(la) <= b for a, b in spans)})
        if missing:
            out[mrid] = missing
    return dict(sorted(out.items()))


def print_order(entries):
    """(id, month, day) in print order; an entry with no number goes last in its day."""
    ordered = sorted(entries, key=lambda e: (e["month"], e["day"],
                                             e["entry"] if e["entry"] is not None else float("inf")))
    return [(e["id"], e["month"], e["day"]) for e in ordered]


def check_typology(typology, current_ids):
    assert set(typology) == set(current_ids), (
        "data/typology.json does not match the current IDs. " + RECOVERY)


def load_misprints(repo_root):
    """Verified print misprints (data/misprints.json). Missing file: none."""
    path = repo_root / "data" / "misprints.json"
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f)["misprints"]


def load_duplicated_entries(repo_root):
    """Eulogies a printed edition repeats on another day (data/misprints.json)."""
    path = repo_root / "data" / "misprints.json"
    if not path.exists():
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f).get("duplicated_entries", [])


def validate_duplicated_entries(records, entries, texts_by_edition):
    """Each record names a current eulogy present in the edition's texts under its
    own day, and a printed position on another day within that day's numbering."""
    errors = []
    current = {e["id"]: e for e in entries if not e.get("deprecated")}
    for r in records:
        if set(r) != DUPLICATED_ENTRY_KEYS:
            errors.append(f"duplicated-entry record keys must be {sorted(DUPLICATED_ENTRY_KEYS)}: {sorted(r)}")
            continue
        e = current.get(r["id"])
        if e is None:
            errors.append(f"{r['id']}: not a current ID")
            continue
        if r["edition"] not in texts_by_edition:
            errors.append(f"{r['id']}: unknown edition {r['edition']!r}")
            continue
        if r["id"] not in texts_by_edition[r["edition"]]:
            errors.append(f"{r['id']}: no text in {r['edition']}")
        if (r["month"], r["day"]) == (e["month"], e["day"]):
            errors.append(f"{r['id']}: the copy must be printed on another day than the eulogy's own")
            continue
        numbered = [x for x in current.values()
                    if (x["month"], x["day"]) == (r["month"], r["day"]) and not x.get("unnumbered")]
        if not numbered:
            errors.append(f"{r['id']}: no entries on {r['month']}/{r['day']}")
        elif type(r["before_entry"]) is not int or not 1 <= r["before_entry"] <= len(numbered) + 1:
            errors.append(f"{r['id']}: before_entry must be 1 to {len(numbered) + 1} on {r['month']}/{r['day']}")
    keys = [(r.get("id"), r.get("edition")) for r in records]
    if keys != sorted(keys, key=lambda k: (str(k[0]), str(k[1]))):
        errors.append("duplicated-entry records must be sorted by id, then edition")
    return errors


def validate_misprints(misprints, texts_by_edition, current_ids, footnotes_by_edition=None):
    errors = []
    for r in misprints:
        if not MISPRINT_KEYS <= set(r) <= MISPRINT_KEYS | MISPRINT_OPTIONAL_KEYS:
            errors.append(f"misprint record keys must be {sorted(MISPRINT_KEYS)} (and optionally "
                          f"{sorted(MISPRINT_OPTIONAL_KEYS)}): {sorted(r)}")
            continue
        if r["id"] not in current_ids:
            errors.append(f"{r['id']}: not a current ID")
            continue
        if r["edition"] not in texts_by_edition:
            errors.append(f"{r['id']}: unknown edition {r['edition']!r}")
            continue
        if not all(isinstance(r[k], str) and 1 <= len(r[k].split()) <= MISPRINT_MAX_WORDS
                   for k in ("printed", "intended")):
            errors.append(f"{r['id']}: printed and intended must be 1 to {MISPRINT_MAX_WORDS} words")
            continue
        where = texts_by_edition[r["edition"]].get(r["id"], "")
        if "footnote" in r:
            notes = (footnotes_by_edition or {}).get(r["edition"], {}).get(r["id"], [])
            n = r["footnote"]
            if type(n) is not int or not 1 <= n <= len(notes):
                errors.append(f"{r['id']}: footnote {n!r} is not a footnote of the eulogy in {r['edition']}")
                continue
            where = notes[n - 1]["text"]
        count = len(re.findall(r"(?<![\w’'])" + re.escape(r["printed"]) + r"(?![\w’'])", where))
        if count != 1:
            place = f"footnote {r['footnote']} in " if "footnote" in r else ""
            errors.append(f"{r['id']}: {r['printed']!r} occurs {count} times in {place}{r['edition']}")
    keys = [(r.get("id"), r.get("edition")) for r in misprints]
    if keys != sorted(keys, key=lambda k: (str(k[0]), str(k[1]))):
        errors.append("misprint records must be sorted by id, then edition")
    return errors


def misprint_stop_words(misprints, edition, stop_words):
    """Printed misprints (accent-stripped, lowercase) of a stop word in `edition`."""
    fold = lambda w: base_copy(w).lower()
    return {fold(r["printed"]) for r in misprints
            if r["edition"] == edition and "footnote" not in r and fold(r["intended"]) in stop_words}


def with_it(item, it):
    """item with `it` inserted right after `la` (key order is output order)."""
    out = {}
    for k, v in item.items():
        if k == "it":
            continue
        out[k] = v
        if k == "la":
            out["it"] = it
    return out


def build(order, texts, typology, curated, *, not_a_place, stop_words=STOP_WORDS,
          texts_it=None, stop_words_it=STOP_WORDS_IT):
    leads, unresolved, bare = lead_items(order, texts, typology, not_a_place=not_a_place,
                                         stop_words=stop_words)
    no_it, it_only = [], []
    if texts_it is not None:
        for mrid, _, _ in order:
            phrase = italian_phrase(texts_it.get(mrid), stop_words_it)
            if mrid not in leads:
                if phrase and mrid not in not_a_place and mrid not in curated:
                    it_only.append((mrid, phrase))
                continue
            item = leads[mrid]
            if mrid in bare:
                phrase = leads[item["via"]].get("it")   # a bare back-reference takes its root's it
            if phrase:
                leads[mrid] = with_it(item, phrase)
            else:
                no_it.append(mrid)
    places = {}
    for mrid, _, _ in order:
        items = [leads[mrid]] if mrid in leads else []
        for it in curated.get(mrid, []):
            cur = ({"role": it["role"], "la": it["la"], "source": "curated"} if "la" in it
                   else {"role": it["role"], "it": it["it"], "source": "curated"})  # in the Italian only
            cur |= {k: it[k] for k in ("person", "n", "occurrence", "occurrence_it") if k in it}
            items.append(with_it(cur, it["it"]) if "it" in it and "la" in it else cur)
        if items:
            places[mrid] = items
    return {
        "places": places,
        "unresolved": unresolved,
        "no_place": [mrid for mrid, _, _ in order if mrid not in places],
        "long": [(mrid, leads[mrid]["la"]) for mrid, _, _ in order
                 if mrid in leads and len(leads[mrid]["la"].split()) > MAX_WORDS],
        "candidates": {mrid: cues for mrid, cues in
                       ((mrid, cue_matches(texts[mrid], stop_words)) for mrid, _, _ in order) if cues},
        "comma": [(mrid, leads[mrid]["la"]) for mrid, _, _ in order
                  if mrid in leads and "," in leads[mrid]["la"]],
        "curated_ids": set(curated),
        "day_of": {mrid: (month, day) for mrid, month, day in order},
        "no_it": no_it,
        "it_only": it_only,
        "bare": bare,
    }

ROMAN_NUMERAL = re.compile(r"[IVXLC]+")


def it_cut_word(phrase):
    """The function word an Italian phrase ends in, so cut inside a place name; None otherwise. A
    Roman numeral in capitals ends a name ("Concilio Ecumenico Vaticano I"), not an article "i"."""
    words = WORD.findall(base_copy(phrase))
    if not words or ROMAN_NUMERAL.fullmatch(words[-1]):
        return None
    last = words[-1].lower()
    return last if last in FUNCTION_WORDS_IT else None


def validate(result, texts, current_ids, deprecated_ids, typology, curated, *, long_ok, texts_it=None,
             persons=None):
    places = result["places"]
    assert set(places) <= set(current_ids), f"non-current IDs: {sorted(set(places) - set(current_ids))}"
    assert not set(places) & set(deprecated_ids), "deprecated IDs must not have places"
    leads = {}
    for mrid, items in places.items():
        for it in items:
            assert it["role"] in ROLES, f"{mrid}: unknown role {it['role']!r}"
            if "via" in it:
                via = it["via"]
                assert via in texts, f"{mrid}: via {via} has no text"
                assert result["day_of"].get(via) == result["day_of"].get(mrid), (
                    f"{mrid}: via {via} is not on the same day")
                if it["source"] == "lead" and mrid in result["bare"]:
                    # A bare back-reference takes its root's opening place.
                    root = places.get(via, [{}])[0].get("la")
                    assert it["la"] == root, f"{mrid}: la is not the root {via}'s la: {it['la']!r}"
                else:
                    assert it["la"] in texts[mrid], f"{mrid}: la is not verbatim: {it['la']!r}"
            elif "la" in it:
                assert it["la"] in texts[mrid], f"{mrid}: la is not verbatim: {it['la']!r}"
            else:
                assert it["source"] == "curated" and "it" in it, (
                    f"{mrid}: a place with no la must be curated and printed in the Italian")
            if "it" in it:
                assert texts_it is not None, f"{mrid}: it present but no Italian texts given"
                assert len(it["it"].split()) <= MAX_WORDS_IT, f"{mrid}: it has more than {MAX_WORDS_IT} words"
                cut = it_cut_word(it["it"])
                assert cut is None, f"{mrid}: it ends in {cut!r}, cut inside a place name: {it['it']!r}"
                if it["source"] == "lead" and mrid in result["bare"]:
                    root = places.get(it["via"], [{}])[0].get("it")
                    assert it["it"] == root, f"{mrid}: it is not the root {it['via']}'s it: {it['it']!r}"
                else:
                    assert it["it"] in texts_it.get(mrid, ""), f"{mrid}: it is not verbatim: {it['it']!r}"
            elif it["source"] == "lead" and mrid in result["bare"]:
                root = places.get(it["via"], [{}])[0]
                assert "it" not in root, f"{mrid}: bare back-reference lacks its root's it"
            if it["source"] == "lead":
                leads[mrid] = it
                expected = ROLE_OF_TYPOLOGY[typology[mrid]]
                assert it["role"] == expected, f"{mrid}: lead role {it['role']} != {expected} from typology"
    too_long = [mrid for mrid, _ in result["long"] if mrid not in long_ok]
    assert not too_long, f"opening places over {MAX_WORDS} words, not in LONG_LEAD_OK: {too_long}"
    errors = validate_curated(curated, texts, set(current_ids), leads, texts_it, persons)
    assert not errors, "invalid curated places:\n" + "\n".join(errors)


def render_json(places):
    out = {
        "$comment": "Places stated by each current eulogy: the place designation as printed "
                    "in the Latin editio altera 2004 (la), the same place in the Italian (CEI) "
                    "edition where it has one (it), and its role; a curated place printed only in the "
                    "Italian has it and no la. Generated by "
                    "scripts/extract_places.py; see docs/canonicalization-report.md (Places). "
                    "Draft pending committee review.",
        "roles": ROLES,
        "places": dict(sorted(places.items())),
    }
    return json.dumps(out, ensure_ascii=False, indent=2) + "\n"


def _cue_cell(cues):
    return "; ".join(f"{role} ({', '.join(words)})" for role, words in cues.items())


def render_report(result):
    places = result["places"]
    items = [it for its in places.values() for it in its]
    role_counts = {r: sum(1 for it in items if it["role"] == r) for r in ROLES}
    source_counts = {s: sum(1 for it in items if it["source"] == s) for s in ("lead", "curated")}
    lines = [
        "# Places report",
        "",
        "Generated by `scripts/extract_places.py`. It holds IDs, cue words and "
        "place designations only.",
        "",
        "## Counts",
        "",
        f"{len(places)} entries with at least one place; "
        f"{source_counts['lead']} opening places, {source_counts['curated']} curated places; "
        f"{sum(1 for it in items if 'it' in it)} with an Italian phrase.",
        "",
        "| Role | Places |",
        "| --- | --- |",
        *[f"| {r} | {role_counts[r]} |" for r in ROLES],
        "",
        "## Unresolved back-references",
        "",
        "*Ibidem* or bare *Item* with no earlier place on the same day.",
        "",
        *([f"- `{m}`" + (" (kept its own phrase)" if m in places else "") for m in result["unresolved"]]
          or ["None."]),
        "",
        "## Opening places over 12 words",
        "",
        *([f"- `{m}`: {la}" for m, la in result["long"]] or ["None."]),
        "",
        "## Opening places with a comma",
        "",
        "Check that the part after each comma is still a place designation.",
        "",
        *([f"- `{m}`: {la}" for m, la in result["comma"]] or ["None."]),
        "",
        "## Latin places without an Italian phrase",
        "",
        ", ".join(f"`{m}`" for m in result.get("no_it", [])) or "None.",
        "",
        "## Places printed only in the Italian",
        "",
        "Curated places the Italian edition prints and the Latin does not; `data/gazetteer.json` "
        "resolves them in `places_it`.",
        "",
        *([f"- `{m}` {it['role']}: {it['it']}" for m, its in places.items() for it in its if "la" not in it]
          or ["None."]),
        "",
        "## Italian places without a Latin place",
        "",
        "Curation candidates: some are places the Latin rule missed.",
        "",
        *([f"- `{m}`: {it}" for m, it in result.get("it_only", [])] or ["None."]),
        "",
        "## Curation candidates",
        "",
        "Entries whose text holds a role cue outside the opening place. Add the "
        "places they state to `data/places_curated.json`.",
        "",
        "| ID | Cued roles (cue words) | Curated |",
        "| --- | --- | --- |",
        *[f"| `{m}` | {_cue_cell(cues)} | {'yes' if m in result['curated_ids'] else ''} |"
          for m, cues in result["candidates"].items()],
        "",
        "## Places named but not recorded",
        "",
        "Places the gazetteer knows, printed in a eulogy where no place item covers them: "
        "candidates for body places (see `scripts/body_places.py`).",
        "",
        *([f"- `{m}`: {', '.join(las)}" for m, las in result.get("unrecorded", {}).items()] or ["None."]),
        "",
        "## Proposals that failed the check",
        "",
        "Body-place proposals that still broke the rules after one correction "
        "(`scripts/body_places.py check --final`); they never reach review.",
        "",
        *([f"- `{f['eulogy']}` {f['role']} *{f['la']}*: {'; '.join(f['errors'])}"
           for f in result.get("unqueued", [])] or ["None."]),
        "",
        "## Entries with no place",
        "",
        ", ".join(f"`{m}`" for m in result["no_place"]) or "None.",
    ]
    return "\n".join(lines) + "\n"


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    texts_repo = Path(sys.argv[1])
    repo_root = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent.parent
    with open(repo_root / "data" / "martyrology_ids.json", encoding="utf-8") as f:
        entries = json.load(f)["entries"]
    order = print_order([e for e in entries if not e.get("deprecated")])
    deprecated = {e["id"] for e in entries if e.get("deprecated")}
    with open(repo_root / "data" / "typology.json", encoding="utf-8") as f:
        typology = json.load(f)["typology"]
    check_typology(typology, {m for m, _, _ in order})
    misprints = load_misprints(repo_root)
    curated = {}
    curated_path = repo_root / "data" / "places_curated.json"
    if curated_path.exists():
        with open(curated_path, encoding="utf-8") as f:
            curated = json.load(f)
    texts = load_texts(texts_repo)
    texts_it = load_texts(texts_repo, EDITION_IT)
    # The CEI files the June Durando's Italian text under mr:1210: give the
    # June ID its same_eulogy twin's text.
    texts_it = latin_texts(entries, texts_it)
    # Places are read from the Latin 2004 text: a eulogy the Latin print lacks
    # (printed only in the CEI) has none.
    latin_order = [o for o in order if o[0] in texts]
    # The unofficial English 2004 edition's misprints are checked too (not used for places).
    texts_en = load_texts(texts_repo, EDITION_EN)
    footnotes = {}
    for edition in (EDITION_LA, EDITION_IT):
        path = texts_repo / "data" / "editions" / edition / "footnotes.json"
        if path.exists():
            footnotes[edition] = json.loads(path.read_text(encoding="utf-8"))
    errors = validate_misprints(misprints, {EDITION_LA: texts, EDITION_IT: texts_it, EDITION_EN: texts_en},
                                {m for m, _, _ in order}, footnotes)
    errors += validate_duplicated_entries(load_duplicated_entries(repo_root), entries,
                                          {EDITION_LA: texts, EDITION_IT: texts_it})
    assert not errors, "invalid data/misprints.json:\n" + "\n".join(errors)
    stop_words = STOP_WORDS | misprint_stop_words(misprints, EDITION_LA, STOP_WORDS)
    stop_words_it = STOP_WORDS_IT | misprint_stop_words(misprints, EDITION_IT, STOP_WORDS_IT)
    result = build(latin_order, texts, typology, curated, not_a_place=NOT_A_PLACE, stop_words=stop_words,
                   texts_it=texts_it, stop_words_it=stop_words_it)
    validate(result, texts, {m for m, _, _ in latin_order}, deprecated, typology, curated,
             long_ok=LONG_LEAD_OK, texts_it=texts_it, persons=load_persons(repo_root))
    gazetteer_path = repo_root / "data" / "gazetteer.json"
    known = json.loads(gazetteer_path.read_text(encoding="utf-8"))["places"] if gazetteer_path.exists() else {}
    known = [la for la, g in known.items() if g.get("wikidata") and len(la) > 3]
    result["unrecorded"] = unrecorded({m: texts[m] for m, _, _ in latin_order}, result["places"], known,
                                      load_mentioned(repo_root))
    review_path = repo_root / "data" / "places_review.json"
    if review_path.exists():
        result["unqueued"] = json.loads(review_path.read_text(encoding="utf-8")).get("unqueued", [])
    (repo_root / "data" / "places.json").write_text(render_json(result["places"]), encoding="utf-8")
    (repo_root / "docs" / "places-report.md").write_text(render_report(result), encoding="utf-8")
    print(f"{len(result['places'])} entries with places; {len(result['unresolved'])} unresolved "
          f"back-references; {len(result['candidates'])} curation candidates; "
          f"{sum(1 for its in result['places'].values() for it in its if 'it' in it)} with it; "
          f"{len(result['no_it'])} without it; {len(result['it_only'])} Italian-only")


if __name__ == "__main__":
    main()
