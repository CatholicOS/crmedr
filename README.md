# CRMEDR

The home of the **Common Roman Martyrology Eulogy Data Repository**, curated by the **Catholic Engineering Task Force** of the [Catholic Digital Commons Foundation](https://github.com/CatholicOS).

## What is CRMEDR?

The Common Roman Martyrology Eulogy Data Repository (CRMEDR) provides a canonicalized list of identifiers for the eulogies (elogia) of the [Roman Martyrology](https://en.wikipedia.org/wiki/Roman_Martyrology) (*Martyrologium Romanum*), the official martyrology of the Roman Rite — and thereby for the saints, blesseds and celebrations to which the eulogies are directed.

The [Editio Typica](https://en.wikipedia.org/wiki/Editio_typica) of the Roman Martyrology is the official source for its eulogies, and all language editions of the Roman Martyrology are based off of the Latin Editio Typica published by the [Dicastery for Divine Worship and the Discipline of the Sacraments](https://www.cultodivino.va/en.html). The current reference edition is the **editio typica altera (2004)**, which anchors the identifiers in this repository.

The Roman Martyrology is a living source: eulogies are added with new canonizations and beatifications, and existing eulogies can be revised or repositioned from one edition to the next. The CRMEDR will therefore need to be revised with each new edition (and with Decrees of the Dicastery that touch the Martyrology). The only official variation issued since the editio altera — the decree *Postquam Summus Pontifex* (Variationes, 21 October 2021, Prot. N. 394/21, in Notitiae 57 (2021), 222) — touches only the Praenotanda (nn. 38 and 41, on the *Propria Martyrologii* and on Bishops' Conference editions) and affects no eulogy and therefore no canonical ID. The day is part of a eulogy's identity: `MMDD` is the day an edition prints it. Each edition's position of the eulogy within the day (its entry number, asterisk marker, and whether it is unnumbered) is a per-edition attribute, not part of the identity: an eulogy printed on the same day keeps its canonical ID across editions. A eulogy that an edition prints on another day has its own ID on that day, linked to its counterpart by `same_eulogy`. The editions of the Roman Martyrology themselves are tracked in the [Common Liturgical Books Data Repository](https://github.com/CatholicOS/clbdr) (`martyrologium_romanum_1584` … `martyrologium_romanum_2004`); liturgical celebrations that correspond to martyrology eulogies can be cross-referenced with the [Common Liturgical Events Data Repository](https://github.com/CatholicOS/cledr).

## The identifier scheme

Identifiers take the form:

```
mr:MMDD-slug
```

- **`mr:`** — namespace prefix for the Roman Martyrology (placeholder pending committee decision);
- **`MMDD`** — the month and day that anchor the eulogy's placement in the editio typica altera 2004;
- **`slug`** — the Latin nominative lemma of the first-named subject of the eulogy, ASCII-folded, lowercase, without honorifics (no *sanctus*/*beatus*).

Examples: simple names (`mr:0101-basilius`), religious-name titles (`mr:0731-ignatius-de-loyola`, `mr:0128-thomas-de-aquino`), *cognomento* epithets (`mr:0730-petrus-chrysologus`), joined pairs (`mr:0926-cosmas-et-damianus`), companion groups (`mr:0206-paulus-miki-et-socii`), Marian invocations (`mr:0211-maria-de-lourdes`), and manual overrides for Christological and liturgical feasts (`mr:0806-transfiguratio-domini`).

### Owner segments for proper eulogies (proposal)

The Praenotanda of the Martyrologium Romanum (n. 38, as amended by the decree *Postquam Summus Pontifex*, 2021) foresee *Propria Martyrologii* of nations, dioceses and religious families. Eulogies **absent from the universal Martyrology** would receive IDs with an owner segment naming the registry that defines the owner:

```
mr:MMDD-slug                              universal (editio typica) — as above
mr:it:MMDD-slug                           national proprium (bare ISO 3166-1 alpha-2)
mr:cecdr/<circumscription>:MMDD-slug      diocesan/eparchial proprium
mr:ciclsaldr/<institute>:MMDD-slug        religious-family proprium
```

The circumscription and institute keys are the canonical IDs of the [Common Ecclesiastical Circumscription Data Repository](https://github.com/CatholicOS/cecdr) and of the [Common Institutes of Consecrated Life and Societies of Apostolic Life Data Repository](https://github.com/CatholicOS/ciclsaldr), without their own prefixes — e.g. `mr:cecdr/us-boston:0705-…`, `mr:ciclsaldr/ofm:0824-…`. A proprium that merely amplifies, moves or re-grades the eulogy of a saint already in the universal Martyrology does **not** create a new identity: those variations are per-proprium attributes of the existing `mr:` ID, just as entry number and asterisk are per-edition attributes. `MMDD` anchors to the proprium's own Dicastery-confirmed text.

The full derivation rules, the manual feast overrides, the leap-day (February 29) identity decisions, the anonymous-group slugs, the same-day collision resolutions, and the cross-edition verification work are documented in [docs/canonicalization-report.md](docs/canonicalization-report.md).

> **Note:** all IDs in this repository are **drafts pending committee review**. The namespace prefix and the anchor-edition choice are placeholders; changing either is a mechanical rewrite.

## Repository contents

- [`data/martyrology_ids.json`](data/martyrology_ids.json) — the machine-readable registry: 4,640 current canonical IDs with their calendar placement (month, day, entry position within the day), asterisk marker, the ISO 3166-1 alpha-2 code of the modern country corresponding to the place of the eulogy, and — where applicable — `editions` (where an edition's own entry number or asterisk differs from the main placement, or it does not print the eulogy: `{edition: {entry, asterisk, absent, unnumbered}}`), `same_eulogy` (IDs of the same eulogy: placed on another day by another edition, or, on the same day, a deprecated ID whose subject the editio altera changed), `note` (a curator's note on the eulogy) and `edition_notes` (`{edition: note}`, a curator's note on one edition's text only, such as a mistranslation in the 1914 English; deprecated IDs carry both too), an `unnumbered` flag marking header eulogies (the drop-cap paragraphs that open a day for celebrations with liturgical rank: they are counted in the day's numbering but printed without a number); plus 1,616 **deprecated** IDs (`deprecated: true`, from [`data/deprecated_ids.json`](data/deprecated_ids.json)) coined for eulogies attested in historical editions with no counterpart in the editio altera 2004, or printed by them on another day than their counterpart, or keeping their own subject where the editio altera changed it (a reduced group, a corrected saint or place); either way linked to the counterpart by `same_eulogy` — anchored to their placement in the edition named by `attested_in`. Multi-martyr eulogies use the first-named subject (`-et-<second>` for a pair, `-et-socii` for three or more); only genuinely anonymous groups take a `[number-]class-<place in the genitive>` slug (`mr:0309-quadraginta-milites-sebastes`), or `martyres-` plus the name of a group known by one (`mr:0717-martyres-scillitani`).
- [`data/typology.json`](data/typology.json) — the typology of each current eulogy (what its date marks: `dies_natalis`, `depositio`, `translatio`, `inventio`, `dedicatio`, `ordinatio`, `celebratio`, `commemoratio`), also merged into `data/martyrology_ids.json` and the `registry/` tables; review report in [`docs/typology-report.md`](docs/typology-report.md)
- [`data/places.json`](data/places.json) — the places each current eulogy states, quoted as printed in the Latin editio altera 2004, each with a role (`death`, `burial`, `translation`, `dedication`, `cult`, `birth`, `ministry`); and the same place in the Italian CEI edition (`it`), which often names the modern place; also merged into `data/martyrology_ids.json`. Body places are curated in [`data/places_curated.json`](data/places_curated.json); report and curation candidates in [`docs/places-report.md`](docs/places-report.md)
- [`data/gazetteer.json`](data/gazetteer.json) — each place designation of `data/places.json` resolved to a Wikidata item, its label and the place's actual modern country (ISO 3166-1 alpha-2), with a status (`auto`, `reviewed`, `unresolved`) and, where a printed Italian phrase names the wrong modern country, `text_says`. Places still awaiting review are in [`data/gazetteer_review.json`](data/gazetteer_review.json); progress in [`docs/gazetteer-report.md`](docs/gazetteer-report.md)
- [`data/persons.json`](data/persons.json) — the saints and blessed each eulogy of the Latin editio altera 2004 commemorates: the person's ID, the Latin nominative name and where it is printed (the text, or the eulogy's nth footnote), including the companions its footnote lists; names are stored as facts, no text is. A **person ID** is the eulogy's ID, `/`, the name folded to ASCII (ł as l, đ as d) and hyphenated, and `-n` for the nth person of a name the eulogy repeats: `mr:0212-martyres-abitinenses/felix-2` is the second Felix the footnote of the Abitinian martyrs lists, whether it prints him as plain *Felix* or as *alius Felix* («un altro Felice» in the Italian). It names the same person in every edition, since the Italian marks carry the Latin name and n, The reader's link `https://romanmartyrology.com/e/<person ID>`, to open the eulogy with that person's names highlighted, is added by [martyrology-frontend#300](https://github.com/CatholicOS/martyrology-frontend/pull/300). Like the eulogy IDs it is a draft pending committee review. Hand entries in [`data/persons_curated.json`](data/persons_curated.json); report in [`docs/persons-report.md`](docs/persons-report.md)
- [`data/person_items.json`](data/person_items.json) — each of those persons identified with a Wikidata item (`auto`, `reviewed`, or `unresolved` with a note), by eulogy and name. Persons awaiting review are in [`data/person_items_review.json`](data/person_items_review.json); progress in [`docs/person-items-report.md`](docs/person-items-report.md)
- [`data/mentions.json`](data/mentions.json) — where each eulogy of the 2004 Latin and Italian editions names its persons and places: offsets into its text or a footnote, a hash of the printed words (never the words), and the Wikidata item decided for it; for martyrology-frontend's marked-up reader. Curators' corrections in [`data/mentions_curated.json`](data/mentions_curated.json); counts in [`docs/mentions-report.md`](docs/mentions-report.md); the review operations in [`docs/mentions-changeset.md`](docs/mentions-changeset.md)
- [`data/person_details.json`](data/person_details.json) — for each person those mentions link to, the Wikidata description and Wikipedia title per interface language, the dates of birth and death, and the portrait with its Commons author and license
- [`data/misprints.json`](data/misprints.json) — verified misprints in the printed 2004 editions (Latin and Italian) and the unofficial English 2004 text: entry, edition, printed and intended word, for footnoting when the texts are displayed
- [`registry/`](registry/) — human-readable per-month tables of the same data; unnumbered header eulogies show their entry number in parentheses.
- [`i18n/`](i18n/) — the **subjects** of the eulogies: the saint, blessed or celebration each eulogy is directed to, in nominative display form per language. All locale files carry the identical complete key set (all 6,256 IDs); untranslated subjects are empty strings. `la.json` is fully filled — "Sancta Maria Dei Genetrix", "Sanctus Basilius" — including the deprecated IDs; `it.json` (4,825 filled) and `en.json` (6,158 filled) were extracted mechanically from the 2004 edition texts and reviewed against them (#25, #31); empty ones await translators. Subject and slug are tightly coupled and edition-independent: the eulogy text may change between editions while subject and canonical ID remain the same.
- [`docs/canonicalization-report.md`](docs/canonicalization-report.md) — the canonicalization methodology, the special identity decisions, and the print-verification record.
- [`scripts/extract_registry.py`](scripts/extract_registry.py) — the script that rebuilds the registry from itself (IDs and placements) and the curated notes and generated data (typology, places, countries); `--check` verifies the committed files.

## Copyright and the absence of texts

The texts of the eulogies of the Roman Martyrology — in Latin and in the various language editions — are copyrighted (© Dicastery for Divine Worship and the Discipline of the Sacraments / national episcopal conferences for the vernacular editions) and are **not** included in this repository. What is included here is only the non-copyrightable structural registry: the canonical identifiers and factual metadata about placement. Citation-length incipits appear in the methodology report solely to identify entries, following standard scholarly practice. Place designations are the one exception: they are factual and are quoted verbatim, in Latin and in Italian, in the places data.

## Work in Progress

The goal is to establish a unified, canonical identifier system for the eulogies of the Roman Martyrology that can serve as a reference for interoperability between different liturgical applications — martyrology readers, liturgical calendar APIs such as the [Liturgical Calendar API](https://github.com/Liturgical-Calendar/LiturgicalCalendarAPI), and digital editions — in the same way that the [CLEDR](https://github.com/CatholicOS/cledr) does for liturgical celebrations of the Roman Missal.

## License

The data and documentation in this repository are licensed under the [Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International License](https://creativecommons.org/licenses/by-nc-nd/4.0/) (CC BY-NC-ND 4.0). See [`LICENSE`](LICENSE) for the full legal code.

The source code in [`scripts/`](scripts/) and [`tests/`](tests/) is licensed under the [Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0). See [`scripts/LICENSE`](scripts/LICENSE) and [`tests/LICENSE`](tests/LICENSE).
