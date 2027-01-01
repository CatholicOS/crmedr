"""Text helpers for the persons each eulogy names (standard library only).

Names are Latin nominatives without honorific. Nothing here stores text: the
helpers read a subject, a footnote or a eulogy and return names.
See docs/superpowers/specs/2026-10-08-persons-design.md.
"""

import json
import re
import unicodedata
from pathlib import Path

from gazetteer_text import fold

HONORIFICS = {"sanctus", "sancta", "sancti", "sanctae", "beatus", "beata", "beati", "beatae"}
PLURAL_HONORIFICS = {"sancti", "sanctae", "beati", "beatae"}
COMPANION_WORDS = {"socii", "sociae"}
PLURAL_TITLES = {"Apostoli": "Apostolus", "Prophetae": "Propheta", "Evangelistae": "Evangelista", "Archangeli": "Archangelus"}

# The celebrations of the Blessed Virgin Mary: the person is named by the celebration, its
# subject as it stands ("Beata Maria Virgo de Lourdes", "Visitatio beatae Mariae Virginis").
# Other Marias are themselves (mr:0909-maria-de-la-cabeza, mr:0820-maria-de-mattias...).
MARIAN_IDS = {
    "mr:0101-maria-dei-genetrix", "mr:0211-maria-de-lourdes", "mr:0513-maria-de-fatima",
    "mr:0531-visitatio-beatae-mariae-virginis", "mr:0716-maria-de-monte-carmelo",
    "mr:0815-assumptio-beatae-mariae-virginis", "mr:0822-maria-regina",
    "mr:0908-nativitas-beatae-mariae-virginis", "mr:0912-nomen-mariae", "mr:0915-maria-perdolens",
    "mr:1007-maria-de-rosario", "mr:1121-praesentatio-beatae-mariae-virginis",
    "mr:1208-conceptio-immaculata-beatae-mariae-virginis", "mr:1212-maria-de-guadalupe",
}
# Subjects decided by hand: celebrations that commemorate a saint but open without an honorific
# ("Conversio Sancti Pauli Apostoli": Paulus Apostolus, titled as the apostles are).
FEAST_PERSONS = {
    "mr:0125-conversio-pauli-apostoli": ["Paulus Apostolus"],
    "mr:0222-cathedra-petri-apostoli": ["Petrus Apostolus"],
    "mr:0325-bonus-latro": ["Bonus Latro"],
    # Named by the city she is known by; the person is her baptismal name (#116).
    "mr:0905-teresia-calcuttae": ["Agnes Gonxha Bojaxhiu"],
}
# Subjects with an honorific that name a group, not persons: its members are
# indexed only where a footnote names them.
GROUP_IDS = {
    "mr:0114-monachi-raithi", "mr:0208-martyres-monachi-dii-constantinopolitani",
    "mr:0212-martyres-abitinenses", "mr:0217-septem-fundatores-servorum-mariae",
    "mr:0219-monachi-martyres-palaestinae", "mr:0228-presbyteri-diaconi-plurimi-alexandriae",
    "mr:0306-quadraginta-duo-martyres-syriae", "mr:0309-quadraginta-milites-sebastes",
    "mr:0320-viginti-monachi-palaestinae", "mr:0321-martyres-alexandrini",
    "mr:0405-centum-undecim-viri-novem-mulieres-martyres", "mr:0405-martyres-regiarum",
    "mr:0516-quadraginta-quattuor-monachi-palaestinae", "mr:0521-martyres-alexandriae-sub-constantio",
    "mr:0523-martyres-cappadociae", "mr:0523-martyres-mesopotamiae",
    "mr:0524-triginta-octo-martyres-philippopolis", "mr:0708-monachi-abrahamitae",
    "mr:0717-martyres-scillitani", "mr:0722-martyres-massilitani", "mr:0727-septem-dormientes-ephesi",
    "mr:0728-martyres-thebaidis", "mr:0801-septem-fratres-martyres-antiochiae",
    "mr:0809-martyres-constantinopolis", "mr:0810-martyres-alexandriae-sub-valeriano",
    "mr:0818-martyres-massae-candidae", "mr:1005-martyres-trevirorum",
    "mr:1012-martyres-et-confessores-africae", "mr:1017-martyres-volitani",
    "mr:1021-virgines-coloniae-agrippinae", "mr:1115-viginti-martyres-hipponis-regii",
    "mr:1119-quadraginta-martyres-heracleae", "mr:1206-martyres-africae",
    "mr:1217-quinquaginta-milites-eleutheropolis", "mr:1222-triginta-martyres-romae",
    "mr:1222-quadraginta-tres-monachi-raithi", "mr:1228-sancti-innocentes",
}

# An ID whose slug opens with a number or a group word names a group
# ("mr:0205-plurimi-martyres-ponti", "mr:0220-quinque-martyres-tyri").
GROUP_HEADS = {
    "plurimi", "plurimae", "protomartyres", "martyres", "milites", "monachi", "virgines", "presbyteri", "innocentes",
    "duo", "tres", "quattuor", "quinque", "sex", "septem", "octo", "novem", "decem", "undecim", "duodecim",
    "tredecim", "quattuordecim", "quindecim", "sedecim", "septendecim", "duodeviginti", "undeviginti",
    "viginti", "triginta", "quadraginta", "quinquaginta", "sexaginta", "septuaginta", "octoginta",
    "nonaginta", "centum", "ducenti", "trecenti", "quadringenti", "quingenti", "sescenti", "septingenti",
    "octingenti", "nongenti", "mille",
}


def name_key(s):
    """A name compared across spellings: accents, case, i/j and u/v folded, an apostrophe or a hyphen
    read as a space ("Hu-jae", "Hu Jae")."""
    return " ".join(fold(s).replace("j", "i").replace("v", "u").replace("'", " ").replace("-", " ").split())


def person_key(p):
    """A person's key within their eulogy: the name, or "name#n" for the nth person of a
    name the eulogy repeats (n from 2; a person without n is the first)."""
    name, n = p.get("name"), p.get("n")
    n = 1 if n is None else n  # "n": null is the first too
    return name if n == 1 else f"{name}#{n}"


# Letters whose stroke or bar NFKD does not decompose (as in extract_subjects.STROKE_LETTERS), after
# lowercasing: transliterated, so that "Kukołowicz" is "kukolowicz", not "kuko-owicz".
SLUG_LETTERS = str.maketrans({"ł": "l", "ø": "o", "đ": "d", "ð": "d", "ħ": "h", "ŧ": "t", "þ": "th", "ß": "ss"})


def person_slug(p):
    """The person's part of their ID: the Latin name folded to ASCII (accents dropped, æ as ae, œ as oe,
    a stroke letter transliterated: ł as l, đ and ð as d), lowercase, each run of other characters (a
    space, a hyphen, an apostrophe) one hyphen; then "-n" for the nth person of a name the eulogy repeats
    (n from 2). "Saturninus iunior" -> "saturninus-iunior", the second Felix -> "felix-2",
    "Ioanna Sailland d’Espinatz" -> "ioanna-sailland-d-espinatz"."""
    slug = "-".join(re.findall(r"[a-z0-9]+", fold(p["name"]).translate(SLUG_LETTERS)))
    n = p.get("n")
    return slug if n in (None, 1) else f"{slug}-{n}"


def person_id(mrid, p):
    """A person's ID: their eulogy's ID, "/", and their slug (person_slug), e.g.
    mr:0212-martyres-abitinenses/felix-2. It follows the eulogy's ID: within a eulogy it names the same
    person in every edition, since the Italian marks carry the Latin name and n, but a eulogy an edition
    prints on another day (a same_eulogy twin) has its own ID, so its persons have IDs of their own there.
    Other databases (Cathopedia) record it, so a curated change that renames or renumbers a person moves
    their ID: say so in the change, so the records can be reconciled by their Wikidata items.
    martyrology-frontend#300 adds the reader's link /e/<person ID>, to open the eulogy with the person's
    marks highlighted."""
    return f"{mrid}/{person_slug(p)}"


def valid_where(where):
    """A mention's `where`: "text", or {"footnote": n} with n an integer from 1."""
    if where == "text":
        return True
    n = where.get("footnote") if isinstance(where, dict) and set(where) == {"footnote"} else None
    return isinstance(n, int) and not isinstance(n, bool) and n >= 1


def phrase_where(person, entry):
    """A mentioned person's phrase entry (data/persons_mentioned.json `la`/`it`) as (phrase, where): a string
    is printed in the person's `where`; an object {"phrase", "where"} names its own (a person printed in the
    text and in a footnote)."""
    if isinstance(entry, dict):
        return entry.get("phrase"), entry.get("where")
    return entry, person.get("where")


def valid_phrase(entry):
    """A phrase entry: a non-empty string, or {"phrase": non-empty string, "where": a valid where}."""
    if isinstance(entry, str):
        return bool(entry)
    return (isinstance(entry, dict) and set(entry) == {"phrase", "where"} and isinstance(entry["phrase"], str)
            and bool(entry["phrase"]) and valid_where(entry["where"]))


def proposal_shape_errors(person):
    """The malformed parts of a proposed mentioned person (its `where`, a phrase of `la` or `it` that is
    listed), one message each, without the eulogy."""
    name = person.get("name")
    errors = [] if valid_where(person.get("where")) else [f"{name!r} has a malformed where {person.get('where')!r}"]
    for lang in ("la", "it"):
        phrases = person.get(lang)
        if phrases is not None and not isinstance(phrases, list):
            errors.append(f"{name!r} has a malformed {lang} list {phrases!r}")
            continue
        errors += [f"{name!r} has a malformed {lang} phrase {e!r}" for e in phrases or [] if not valid_phrase(e)]
    return errors


MENTIONED_KEYS = ("name", "n", "where", "marks")  # a person of data/persons_mentioned.json
CHECK = re.compile(r"[0-9a-f]{8}")


def valid_mark(mark):
    """A mentioned person's mark: {where, start, end, check}, offsets in UTF-16 code units (start < end) and
    the check of the printed words (8 lowercase hex digits), never the words."""
    return (isinstance(mark, dict) and set(mark) == {"where", "start", "end", "check"} and valid_where(mark["where"])
            and all(isinstance(mark[k], int) and not isinstance(mark[k], bool) for k in ("start", "end"))
            and 0 <= mark["start"] < mark["end"] and isinstance(mark["check"], str)
            and CHECK.fullmatch(mark["check"]) is not None)


def mentioned_shape_errors(person):
    """The malformed parts of a person of data/persons_mentioned.json ({name, n?, where, marks: {la, it}}),
    one message each, without the eulogy: a key the file does not hold (its printed words are never
    stored), its `where`, its marks (marks.la not empty; marks.it listed, [] if the Italian does not name
    the person)."""
    name = person.get("name")
    errors = [f"{name!r} has a key {k!r} the file does not hold (marks hold offsets and a check, never the "
              f"printed words)" for k in person if k not in MENTIONED_KEYS]
    if not valid_where(person.get("where")):
        errors.append(f"{name!r} has a malformed where {person.get('where')!r}")
    marks = person.get("marks")
    if not isinstance(marks, dict):
        return errors + [f"{name!r} has malformed marks {marks!r}"]
    errors += [f"{name!r} has marks of {k!r}, not of la or it" for k in marks if k not in ("la", "it")]
    for lang in ("la", "it"):
        if lang not in marks:
            if lang == "it":
                errors.append(f"{name!r} has no marks.it; list its Italian marks, or [] if the Italian does not "
                              "name them")
            continue
        if not isinstance(marks[lang], list):
            errors.append(f"{name!r} has a malformed {lang} mark list {marks[lang]!r}")
            continue
        errors += [f"{name!r} has a malformed {lang} mark {m!r}" for m in marks[lang] if not valid_mark(m)]
    if not marks.get("la") and isinstance(marks.get("la", []), list):
        errors.append(f"{name!r} has no Latin mark (marks.la)")
    return errors


DISCRIMINATORS = "data/subject_discriminators.json"


def name_subjects(repo_root, lang):
    """The eulogy subjects of i18n/<lang>.json as persons are named from them: without the words a
    rename's discriminator added (data/subject_discriminators.json: "Sanctus Almachius Romae" names
    Almachius, as "Sant’Almachio di Roma" names Almachio)."""
    root = Path(repo_root)
    source = root / "i18n" / f"{lang}.json"
    subjects = json.loads(source.read_text(encoding="utf-8")) if source.exists() else {}
    path = root / DISCRIMINATORS
    added = json.loads(path.read_text(encoding="utf-8"))["discriminators"] if path.exists() else {}
    return {mrid: strip_discriminator(subject, (added.get(mrid) or {}).get(lang))
            for mrid, subject in subjects.items()}


def strip_discriminator(subject, words):
    """The subject without the discriminator words it ends with, after a comma or a space ("San
    Milziade, papa" -> "San Milziade"); unchanged when it does not end with them."""
    for sep in (", ", " "):
        if isinstance(subject, str) and words and subject.endswith(sep + words):
            return subject[:-len(sep + words)]
    return subject


def subject_names(mrid, subject):
    """The persons a subject of i18n/la.json names, honorific-free, in order."""
    if mrid in MARIAN_IDS:
        return [subject]
    if mrid in FEAST_PERSONS:
        return list(FEAST_PERSONS[mrid])
    if mrid in GROUP_IDS or mrid.split("-", 1)[1].split("-")[0] in GROUP_HEADS:
        return []
    words = subject.split()
    if not words or fold(words[0]) not in HONORIFICS:
        return []
    if fold(words[0]) not in PLURAL_HONORIFICS:
        return [" ".join(words[1:])]  # one person: "Modestinus a Iesu et Maria" is a religious name
    parts = [p.strip() for p in re.split(r",\s*|\s+et\s+", " ".join(words[1:]))
             if p.strip() and fold(p.strip()) not in COMPANION_WORDS]
    # "Philippus et Iacobus Apostoli": the plural title is each one's own ("Philippus Apostolus").
    title = PLURAL_TITLES.get(parts[-1].split()[-1]) if parts else None
    if title and len(parts) > 1:
        parts[-1] = parts[-1].rsplit(" ", 1)[0]
        parts = [f"{p} {title}" for p in parts]
    return parts

# Lowercase words inside a name, kept only when a capitalized word follows.
PARTICLES = {"de", "a", "ab", "van", "von", "di", "da", "du", "la", "le", "y", "dos", "das", "del", "der",
             "den", "ten", "ter", "e", "los", "las", "el", "do", "des"}  # "Iosephus do Porto", "Gagnières des Granges"
# Words that may come before a name in a footnote segment ("sancti episcopi Aloysius...",
# "necnon Maria...", "filii eius Dominicus").
LEADING_DESCRIPTORS = {"necnon", "atque", "ac", "et", "filii", "filius", "filia", "filiae", "eius", "eorum",
                       "earum", "episcopi", "episcopus", "presbyteri", "presbyter", "sacerdotes", "sacerdos",
                       "diaconi", "diaconus", "religiosi", "religiosae", "laici", "laicus", "catechistae",
                       "catechista", "uxor", "coniux", "coniuges", "frater", "fratres", "soror", "sorores",
                       "virgo", "virgines", "monachi", "monachus", "moniales", "seminarista", "seminaristae",
                       # another of a name just listed: "alius Felix", "adhuc Rogatianus alius"
                       "alius", "alia", "alter", "altera", "adhuc",
                       # the children a list gives after "cum quattuor filiis": "id est Saturnino..."
                       "id", "est", "scilicet", "videlicet"}
# A lowercase word that is part of the name before it: "Felix iunior", "Antonius Vilela iunior".
EPITHETS = {"iunior", "senior"}
ABLATIVE_EPITHETS = {"iuniore": "iunior", "seniore": "senior"}  # "Saturnino iuniore", after cum
# The preposition that puts the names after it in the ablative, to the end of the list's group:
# "Saturninus, presbyter, cum quattuor filiis, id est Saturnino iuniore et Felice..." (issue #81).
# Others (a/ab, de, ex/e) open a religious name or a description ("ex Ordine Prædicatorum"), never names.
ABLATIVE_PREPOSITIONS = {"cum"}
# A relative named after a person in the genitive ("filia Francisci Dias iunioris"): the segment
# names no one by name, so it is reported, not read ("filii eius Dominicus" names the children).
RELATIVES = {"filia", "filius", "uxor", "coniux", "soror", "frater", "mater", "pater", "vidua", "nepos", "neptis"}
# Words that mark a person as another of a name just listed, before or after it: "alius Felix",
# "Rogatianus alius", "Iulia altera", "Theodori alterius" (the genitive, in a eulogy's text).
REPEAT_WORDS = {"alius", "alia", "alter", "altera", "alterius", "adhuc"}
# Words that give another name of the person just named: "Maximianus seu Maximus", "Telica vel
# Tazelita"; a footnote segment "qui et Sanator" gives one too (VARIANT_OPENING).
VARIANT_WORDS = {"seu", "vel", "sive"}
VARIANT_INSIDE = re.compile(r"\s+(?:seu|vel|sive)\s+", re.I)
VARIANT_OPENING = re.compile(r"^(?:qui|quae|quæ)\s+et\s+", re.I)
# "Dativus qui et Sanator" inside a segment, or in a eulogy's text before a capitalized name: read as "seu".
QUI_ET = re.compile(r"\s+(?:qui|quae|quæ)\s+et\s+(?=[^\W\d_])", re.I)


def full_variant(name, variant):
    """A variant as a whole name: one with fewer words than the name stands for its last words
    ("Ioannes Sordi" seu "Cacciafronte" is "Ioannes Cacciafronte")."""
    words, alt = name.split(), variant.split()
    if len(alt) > 1 and alt[-1] == words[-1]:
        return variant  # a whole name with the same surname ("Constantia Meunier" for Maria Genovefa Meunier)
    return " ".join(words[:max(0, len(words) - len(alt))] + alt)
FOOTNOTE_OPENING = re.compile(r"^\s*(?:Quorum|Quarum)\s+n[oó]mina\s*:|^\s*Inter\s+quos\s*:", re.I)
WORD = re.compile(r"[^\W\d_][\w'’\-]*")


def _particle_run(words, i):
    """Whether words[i:] is one or more particles followed by a capitalized word ("de la Parilla")."""
    while i < len(words) and fold(words[i].strip(".,;:")) in PARTICLES:
        i += 1
    return 0 < i < len(words) and words[i][:1].isupper()


def _name_at_start(segment):
    """The name a segment opens with, or None: capitalized words, and runs of
    particles followed by a capitalized word, up to the first other lowercase word."""
    words = segment.split()
    while words and fold(words[0]) in HONORIFICS | LEADING_DESCRIPTORS:
        words = words[1:]
    if not words or not words[0][:1].isupper():
        return None  # "e Societate Iesu" describes the name before it
    out = []
    for i, w in enumerate(words):
        bare = w.strip(".,;:")
        if not bare:
            break
        if bare[0].isupper():
            out.append(bare)
        elif out and (fold(bare) in EPITHETS or fold(bare) in ABLATIVE_EPITHETS):
            out.append(bare)  # "Felix iunior", or "Saturnino iuniore" after cum
        elif fold(bare) in PARTICLES and _particle_run(words, i):
            out.append(bare)
        elif fold(bare) == "et" and JESUS_AND_MARY.search(" ".join(out)) and \
                i + 1 < len(words) and fold(words[i + 1]).startswith("mari"):
            out.append(bare)  # inside a religious name: "Maria a Iesu et Maria"
        else:
            break
        if w[-1] in ".,;:":
            break
    return " ".join(out) or None


def without_parentheses(text):
    """The text without its parenthetical asides ("Nguyen Van (Doan) Xuyen" -> "Nguyen Van Xuyen")."""
    return re.sub(r"\s*\([^)]*\)", "", text)


# A religious name "of Jesus and Mary" ("Maria Daniela a Iesu et Maria Immaculata"): its "et" joins
# no two persons. Other "a ... et ..." pairs are two ("Thomas a Sancto Hyacintho et Antonius...").
JESUS_AND_MARY = re.compile(r"\b(?:a|ab)\s+(?:\S+\s+)*Iesu$")


def _split_et(segment):
    """A segment's names joined by "et", except inside a religious name ("Maria a Iesu et Maria")."""
    parts = []
    for part in re.split(r"\s+et\s+", segment):
        if parts and JESUS_AND_MARY.search(parts[-1]) and fold(part).startswith("mari"):
            parts[-1] += " et " + part
        else:
            parts.append(part)
    return parts


# Vietnamese letters: a parenthesis in a Vietnamese name is another reading of it ("Nguyễn Văn (Đoàn)
# Xuyên"), not a secular name.
VIETNAMESE = re.compile(r"[ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ]", re.I)
# How a Latin given name in a footnote list ends: a parenthesis whose words do not ("Clemens (Bosio) Vom")
# is another reading of the name, not a secular name.
LATIN_GIVEN = re.compile(r"(?:us|a|is|er|el|or|on|es|ix|ex)$")


def _footnote_secular(body, lexicon):
    """A footnote list (nominatives) with each "Religious (Secular) Surname" written as "Secular Surname
    seu Religious Surname": the person is named by the secular name, the religious name is the other
    (#116). A parenthesis that is another reading of a Vietnamese or East Asian name is left as it is."""
    def repl(m):
        religious, lay, surname = m.group(1), m.group(2).split(), m.group(3).strip()
        if VIETNAMESE.search(m.group(0)) or not lay or not surname or any(
                not (lexicon and name_key(w) in lexicon) and not LATIN_GIVEN.search(fold(w)) for w in lay):
            return m.group(0)
        return f"{' '.join(lay)} {surname} seu {religious} {surname} "
    return PAREN_NAME.sub(repl, body)


def footnote_names(text, printed_twice=None, marked=None, variants=None, unread=None, lexicon=None):
    """The names a footnote list gives, in order, and the segments not read. A name printed twice
    in a row with no word marking another person ("alius") is read once, and appended to
    `printed_twice` when given: probably a misprint, for a curator's note. The positions (in the
    names) of those marked as another person of a name are appended to `marked` when given; a
    name's other names (after seu, vel, sive, or a segment "qui et X") go in `variants`,
    {position in names: [names]}, and the names whose other name could not be read in `unread`,
    when given. Names printed after "cum" are ablatives, read as nominatives that `lexicon` knows;
    one it does not confirm (or with no lexicon) is not read."""

    def other_name(alt):
        """Record `alt`, another name of the name read last, or report it unread."""
        name = _name_at_start(alt)
        if name and variants is not None:
            variants.setdefault(len(names) - 1, []).append(name)
        elif not name and unread is not None:
            unread.append(names[-1])
    m = FOOTNOTE_OPENING.match(text)
    if not m:
        return [], [text]
    names, skipped = [], []
    last = None  # the name read just before this one, in a row
    body = without_parentheses(_footnote_secular(text[m.end():], lexicon)).strip().rstrip(".")
    for group in body.split(";"):
        singles = []  # positions in names of the one-word names just before, in this group
        ablative = False  # after "cum", to the end of the group
        for seg in (s.strip() for s in group.split(",")):
            after_cum = any(w in ABLATIVE_PREPOSITIONS for w in seg.split())
            opening = VARIANT_OPENING.match(seg)
            if opening:
                # "Dativus, qui et Sanator [et Victor]": another name of the person just read, then
                # any names after it.
                rest = [p.strip() for p in _split_et(seg[opening.end():]) if p.strip()]
                if rest and last is not None:
                    other_name(rest[0])
                seg = " et ".join(rest[1:])
                if not seg:
                    continue
            # "Maximianus seu Maximus [sive Maximinus] [et Felix]": each part's other names, apart from its
            # name ("Dativus qui et Sanator" reads as "seu").
            seg = QUI_ET.sub(" seu ", seg)
            parts, alts = [], []
            for p in (p.strip() for p in _split_et(seg) if p.strip()):
                own, *alt = VARIANT_INSIDE.split(p)
                parts.append(own)
                alts.append(alt)
            read = [(_name_at_start(p), p) for p in parts]
            if ablative:
                # "id est Saturnino iuniore": the nominative, or the printed name reported, never written.
                unsure = [name for name, _ in read if name and not _ablative_name(name, lexicon)]
                read = [(_ablative_name(name, lexicon) if name else None, name if name in unsure else p)
                        for name, p in read]
            # "Ioanna, Magdalena et Petrina Sailland": first names sharing the last one's surname.
            if len(read) > 1 and read[0][0] and _name_words(read[0][0]) == 1 and \
                    read[-1][0] and _name_words(read[-1][0]) > 1:
                skipped += [names[i] for i in singles] + [seg]
                for i in reversed(singles):
                    del names[i]
                singles = []
                continue
            for k, (name, part) in enumerate(read):
                head = part.split()
                if len(head) > 1 and fold(head[0]) in RELATIVES and head[1][:1].isupper():
                    skipped.append(part)  # "filia Francisci Dias iunioris": a relative of someone named
                    last = None
                elif name and re.search(r"(?:ae|æ)$", fold(name.split()[0])):
                    skipped.append(part)  # a genitive ("Teresiae Henricae..."): not a nominative to write
                    last = None
                elif name:
                    is_marked = any(fold(w.strip(".,;:")) in REPEAT_WORDS for w in part.split())
                    if not is_marked and last is not None and name_key(name) == name_key(last):
                        if printed_twice is not None:
                            printed_twice.append(name)
                        continue  # printed twice in a row, no "alius": one person
                    singles = singles + [len(names)] if _name_words(name) == 1 else []
                    if is_marked and marked is not None:
                        marked.append(len(names))
                    names.append(name)
                    last = name
                    for alt in alts[k]:
                        other_name(alt)
                elif part[:1].isupper() or part[:1].isdigit() or (ablative and part in unsure):
                    skipped.append(part)
                    last = None
                else:
                    last = None
                # A lowercase segment ("presbyteri ex Ordine...", "eius filius") describes the
                # names before it: dropped.
            ablative = ablative or after_cum
    return names, skipped


def _name_words(name):
    """The words of a name, its epithet ("iunior") apart."""
    return sum(1 for w in name.split() if fold(w) not in EPITHETS)


# Genitive ending -> the nominative endings it may come from (personal names).
# Longest first; the lexicon of known names chooses among them.
GENITIVE_ENDINGS = [
    ("entis", ("ens",)), ("antis", ("ans",)), ("onis", ("o", "on")), ("inis", ("o", "en")),
    ("elis", ("el",)), ("idis", ("id", "is")),
    ("icis", ("ix", "ex")), ("ocis", ("ox",)), ("itis", ("es",)), ("ii", ("ius",)),
    ("ae", ("a", "as")), ("is", ("is", "es", "s")), ("i", ("us", "ius")), ("us", ("us",)),
]
PLURAL_HONORIFIC = re.compile(r"\b(?:sanct|beat)(?:orum|arum)\b")
# Lowercase words between the honorific and the names ("sanctorum martyrum Pauli").
NAME_DESCRIPTORS = {"martyrum", "virginum", "presbyterorum", "episcoporum", "monachorum", "fratrum",
                    "sororum", "coniugum", "confessorum", "diaconorum", "puerorum", "militum", "sacerdotum",
                    # the singular, between two names ("Thomae Bosgrave, presbyteri, et Patricii...")
                    "presbyteri", "episcopi", "diaconi", "monachi", "sacerdotis", "virginis", "martyris",
                    "religiosi", "laici", "catechistae", "abbatis", "eremitae", "monialis", "fratris",
                    "sororis", "matris", "patris", "filii", "filiae", "uxoris", "viri", "coniugis",
                    # kin before the next names ("atque filiarum eius Mariae...")
                    "filiorum", "filiarum", "eius", "eorum", "earum",
                    # a grandparent or grandchild of the names before ("et eorum aviae Leonillae")
                    "avi", "aviae", "nepotis", "neptis", "nepotum"}
# A role in the singular describes the name before it; the words after it up to the next comma are
# its see or its order, never a name ("Sadoth, episcopi Seleuciae Persidis"). A kin word names one.
ROLE_SINGULAR = {"presbyteri", "episcopi", "diaconi", "monachi", "sacerdotis", "abbatis", "eremitae",
                 "monialis", "religiosi", "laici", "catechistae"}


def nominative(word, lexicon):
    """The nominative of a genitive name, when exactly one possibility is a known name.
    A declined nominative wins over the word itself: "Mariae" is known too, from
    religious names ("a Sacro Corde Mariae"), but the genitive of a person is Maria."""
    key = name_key(word)
    found = _declined(key, lexicon) or ({lexicon[key]} if key in lexicon else set())
    return found.pop() if len(found) == 1 else None


def _genitive_ending(key):
    return any(key.endswith(e) and len(key) > len(e) + 1 for e, _ in GENITIVE_ENDINGS)


def _declined(key, lexicon):
    """The known nominatives a genitive (in name_key form) may come from."""
    for ending, noms in GENITIVE_ENDINGS:
        if key.endswith(ending) and len(key) > len(ending) + 1:
            stem = key[: -len(ending)]
            return {lexicon[stem + n] for n in noms if stem + n in lexicon}
    return set()


# Ablative ending -> the nominative endings it may come from (personal names), longest first,
# as GENITIVE_ENDINGS: "Felice" Felix, "Hilarione" Hilarion, "Saturnino" Saturninus.
ABLATIVE_ENDINGS = [
    ("ente", ("ens",)), ("ante", ("ans",)), ("ione", ("io", "ion")), ("one", ("o", "on")), ("ine", ("o", "en")),
    ("ice", ("ix", "ex")), ("oce", ("ox",)), ("ide", ("is", "id")), ("ete", ("es",)), ("ate", ("as",)),
    ("ore", ("or",)), ("ele", ("el",)), ("io", ("ius",)), ("o", ("us", "o")), ("e", ("is", "es", "e")),
    ("a", ("a", "as")),
]


def ablative_nominative(word, lexicon):
    """The nominative of an ablative name, when exactly one possibility is a known name; an epithet
    ("iuniore") by its own nominative. None otherwise: the form is not guessed."""
    key = name_key(word)
    if key in ABLATIVE_EPITHETS:
        return ABLATIVE_EPITHETS[key]
    for ending, noms in ABLATIVE_ENDINGS:
        if key.endswith(ending) and len(key) > len(ending) + 1:
            stem = key[: -len(ending)]
            found = {lexicon[stem + n] for n in noms if stem + n in lexicon}
            if found:
                return found.pop() if len(found) == 1 else None
    return None


def _ablative_name(name, lexicon):
    """A name printed in the ablative as a nominative, every word converted ("Saturnino iuniore"
    Saturninus iunior), or None when a word is not surely converted."""
    words = [w if not w[:1].isupper() and fold(w) in PARTICLES else ablative_nominative(w, lexicon or {})
             for w in name.split()]
    return None if None in words else " ".join(words)


# A name printed with its secular name in parentheses: "Ambrósii (Salvatóris) Chuliá Ferrandis", the
# religious name, the secular name, the surname (undeclined, up to a comma, "et" or a descriptor;
# none when a daughter's is the family's, printed once: "Maríæ a Iesu (Vincéntiæ), ...").
CAP = r"[A-ZÀ-ÝĐŁŚŠŽŻČĆ][^\s,;.:()]*"
PAREN_NAME = re.compile(
    rf"({CAP}(?:\s+(?:(?:a|ab|de|del|della|et(?=\s+Mar))\s+)?{CAP})*)\s*\(([^)]*)\)\s*"
    rf"((?:(?:{CAP}|de|del|della|la|y|da|do|dos|van|von|d['’]\S+)(?:\s+|(?=[,;.:])|$))*)")


def _paren_names(tail, lexicon):
    """`tail` with each "Religious (Secular) Surname" replaced by a placeholder word, and the
    placeholders: {word: (name, other name or None)}, name None when its secular name cannot be read
    (it is then reported, never half-written). The name is the secular name and the surname; the other
    name the religious name and the surname (#116). Given names are read as nominatives; the surname
    as printed."""
    ready = {}

    def by_rule(word):
        """A genitive given name the lexicon does not know, by its regular ending (Martiáni:
        Martianus, Iustæ: Iusta, Salvatóris: Salvator); None when the ending does not tell."""
        plain = "".join(c for c in unicodedata.normalize("NFD", word) if not unicodedata.combining(c))
        plain = plain.replace("æ", "ae")
        for end, nom in (("ii", "ius"), ("ae", "a"), ("oris", "or"), ("i", "us")):
            if plain.endswith(end):
                return plain[:-len(end)] + nom
        return None

    def given(words):
        noms = [(nominative(w, lexicon) or (w if not _genitive_ending(name_key(w)) else by_rule(w)))
                if w[:1].isupper() else w for w in words]
        return None if None in noms else noms

    def repl(m):
        religious, lay, surname = m.group(1).split(), m.group(2).split(), m.group(3).split()
        word = f"Qparen{len(ready)}q"
        lay_n, rel_n = given(lay), given(religious)
        name = " ".join(lay_n + surname) if lay_n else None
        other = " ".join(rel_n + surname) if rel_n and name else None
        ready[word] = (name, other, m.group(0).strip())
        return word + " "
    return PAREN_NAME.sub(repl, tail), ready


def text_companions(text, lexicon, marked=None, variants=None, unread=None, readings=None):
    """The names after a plural honorific at the head of a eulogy ("sanctorum
    martyrum A, B et C"), as nominatives; forms not surely converted are
    returned apart, as printed. The positions (in the names) of those marked as
    another person of a name ("Theodori alterius") are appended to `marked` when given. A name's
    other names (after seu, vel or sive) go in `variants`, {position in names: [names]}, and the
    names whose other name could not be read in `unread`, when given. A printed form `readings` gives
    ({"Accúrsii": "Accursius"}) is read as that nominative, never guessed here."""
    if not PLURAL_HONORIFIC.search(fold(text)):
        return [], []
    words = WORD.findall(text)
    fwords = [fold(w) for w in words]
    start = next(i for i, w in enumerate(fwords) if PLURAL_HONORIFIC.fullmatch(w)) + 1
    while start < len(words) and fwords[start] in NAME_DESCRIPTORS:
        start += 1
    names, uncertain, current, after_particle, skipping = [], [], [], False, False
    variant_of = None  # the position of the name the words being read are another name of
    tail = text.split(words[start - 1], 1)[1] if start > 0 else text
    tail = QUI_ET.sub(" seu ", tail)  # "Dativi qui et Felicis": another name, as after "seu"

    tail, ready = _paren_names(tail, lexicon)
    pending = None  # the other name of the name being read, from its parentheses

    def close():
        nonlocal variant_of, pending
        if current:
            if variant_of is None:
                if pending and variants is not None:
                    variants.setdefault(len(names), []).append(pending)
                names.append(" ".join(current))
            elif variants is not None:
                variants.setdefault(variant_of, []).append(" ".join(current))
            current.clear()
        variant_of, pending = None, None

    for token in re.findall(r"[^\W\d_][\w'’\-]*|[,.;:]", tail):
        if token in ",.;:":
            close()
            after_particle = skipping = False
            if token != ",":
                break
            continue
        f = fold(token)
        if f in ("et", "atque"):
            close()
            after_particle = skipping = False
            continue
        if skipping:
            continue
        if token in ready:
            name, other, printed = ready[token]
            if name is None:
                uncertain.append(printed)  # the secular name not read: the whole name is reported
                current.clear()
                skipping = True
            else:
                current.extend(name.split())
                pending = other
            continue
        if f in ("sociorum", "sociarum"):
            break
        if token[0].islower() and f not in PARTICLES:
            if f in VARIANT_WORDS and (current or names):
                close()
                variant_of = len(names) - 1  # "Marinae seu Margaritae": another name of hers
                continue
            if f in REPEAT_WORDS and current:
                close()  # "Theodori alterius": another Theodorus
                if marked is not None:
                    marked.append(len(names) - 1)
                skipping = True
                continue
            if f in NAME_DESCRIPTORS:
                if current:  # "Iosíppi diáconi Románi": the descriptor ends the name and describes it
                    close()
                    skipping = True
                elif f in ROLE_SINGULAR and (names or uncertain):
                    skipping = True  # "Sadoth, epíscopi Seleucíæ": the see of the name before
                continue
            if f == "ex" and not current:
                skipping = True  # "virginum ex Ordine N" describes the names before it
                continue
            if current:
                uncertain.append(" ".join(current))  # broken off ("Xysti papae Secundi"): not written
                current.clear()
            break
        if token[0].islower():
            if not current:
                skipping = True  # "e Societate Iesu" describes the name before it
                continue
            current.append(token)
            after_particle = True
            continue
        if name_key(token).endswith("ensis"):  # "Thyatirénsis epíscopi": a place adjective, never a name
            close()
            skipping = True
            continue
        if after_particle and (_declined(name_key(token), lexicon) or
                               (_genitive_ending(name_key(token)) and name_key(token) not in lexicon)):
            # A genitive after a religious name ("Teresiae a Sancto Augustino Mariae Magdalenae
            # Lidoine"), known or not: where one name ends is not sure, so the whole is reported.
            uncertain.append(" ".join(current + [token]))
            current.clear()
            after_particle, skipping = False, True
            continue
        if after_particle:
            # Not declined after a particle ("a Sancto Augustino"): the known spelling, without
            # the print's stress accents, else as printed.
            current.append(lexicon.get(name_key(token), token))
            continue
        nom = (readings or {}).get(token) or nominative(token, lexicon)
        if nom is None and variant_of is not None and not _genitive_ending(name_key(token)):
            nom = token  # an undeclined other name ("Sordi seu Cacciafronte"), as printed
        if nom is None:
            if variant_of is not None:
                if unread is not None:
                    unread.append(names[variant_of])  # the other name is not guessed
                variant_of = None
            else:
                uncertain.append(token)  # the whole name is dropped, never half-written
            current.clear()
            after_particle, skipping = False, True
            continue
        current.append(nom)
    close()
    return names, uncertain
