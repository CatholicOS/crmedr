import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import gazetteer_text as gt  # noqa: E402
from gazetteer_jev import NONE_REASON  # noqa: E402

REPO = Path(__file__).resolve().parent.parent


class FoldTest(unittest.TestCase):
    def test_fold(self):
        self.assertEqual(gt.fold("  Fictópoli  Ǽquæ  Nell’ "), "fictopoli aequae nell'")

    def test_country_of(self):
        self.assertEqual(gt.country_of("Israele"), "IL")  # no Holy Land convention since 2026-10-21
        self.assertEqual(gt.country_of("Francia"), "FR")
        self.assertEqual(gt.country_of("viet nam"), "VN")
        self.assertIsNone(gt.country_of("Fictia"))
        self.assertIn("DE", gt.ISO_CODES)


class IsoCodesTest(unittest.TestCase):
    def test_official_codes_only(self):
        self.assertIn("JE", gt.ISO_CODES)
        for withdrawn in ("AN", "CP", "CQ", "DD", "DG", "PC", "YU"):
            self.assertNotIn(withdrawn, gt.ISO_CODES)
        self.assertEqual(len(gt.ISO_CODES - {"XK"}), 249)


class ParseItalianTest(unittest.TestCase):
    def test_plain_place_and_region(self):
        p = gt.parse_italian("A Fictopoli in Fictia")
        self.assertEqual(p, {"heads": ["Fictopoli"], "regions": ["Fictia"], "claims": []})

    def test_elided_lead_and_modern_claim(self):
        p = gt.parse_italian("Presso Fictopoli nel Fictiense, nell’odierna Germania")
        self.assertEqual(p["heads"], ["Fictopoli"])
        self.assertEqual(p["regions"], ["Fictiense"])
        self.assertEqual(p["claims"], ["DE"])

    def test_claim_forms(self):
        for it in ("A Fictopoli in Fictia, ora in Francia", "A Fictopoli in Fictia, oggi in Francia",
                   "A Fictopoli nel territorio dell’attuale Francia", "A Fictopoli nell’attuale Francia",
                   "A Fictopoli in Fictia, nell’odierna Francia"):
            self.assertEqual(gt.parse_italian(it)["claims"], ["FR"], it)
        self.assertEqual(gt.parse_italian("Presso Fictopoli nel Fictiense, nell’odierno Belgio")["claims"], ["BE"])
        self.assertEqual(gt.parse_italian("A Fictopoli nel Fictiense, ora Viet Nam")["claims"], ["VN"])

    def test_a_bare_country_name_is_a_region_not_a_claim(self):
        # "in Siria" may name the ancient region; only explicit modern wording is a claim.
        for it in ("A Fictopoli sempre in Francia", "A Fictopoli ancora in Francia",
                   "A Fictopoli in Fictia, in Francia", "A Fictopoli in Francia"):
            p = gt.parse_italian(it)
            self.assertEqual(p["claims"], [], it)
            self.assertIn("Francia", p["regions"], it)
        p = gt.parse_italian("A Fictopoli nell’antica Armenia")
        self.assertEqual((p["claims"], p["regions"]), ([], ["Armenia"]))

    def test_site_heads(self):
        self.assertEqual(gt.parse_italian("Nel monastero di Fictiaco in Fictia")["heads"],
                         ["monastero di Fictiaco", "Fictiaco"])
        self.assertEqual(gt.parse_italian("Nell’isola di Fictosa nel Mare Fictum")["heads"],
                         ["isola di Fictosa", "Fictosa"])
        self.assertEqual(gt.parse_italian("In località Fictana in Fictia")["heads"],
                         ["località Fictana", "Fictana"])
        self.assertEqual(
            gt.parse_italian("Nel monastero delle monache fittizie di Fictiaco in Fictia")["heads"],
            ["monastero delle monache fittizie di Fictiaco", "Fictiaco"])

    def test_multiword_head_kept(self):
        self.assertEqual(gt.parse_italian("A Fictopoli di Fictaria in Fictia")["heads"],
                         ["Fictopoli di Fictaria"])

    def test_lowercase_head_dropped_and_lowercase_region_ignored(self):
        p = gt.parse_italian("In nave al largo di Fictopoli sulla costa fittizia")
        self.assertEqual(p["heads"], [])
        self.assertEqual(p["regions"], [])

    def test_antica_before_a_region(self):
        self.assertEqual(gt.parse_italian("A Fictopoli nell’antica Fictia")["regions"], ["Fictia"])
        self.assertEqual(gt.parse_italian("A Fictopoli nell’antico Fictiense")["regions"], ["Fictiense"])

    def test_vicino_a_is_a_connector_and_a_lead(self):
        p = gt.parse_italian("Vicino a Fictopoli presso Fictaria in Fictia")
        self.assertEqual(p["heads"], ["Fictopoli"])
        self.assertEqual(p["regions"], ["Fictaria", "Fictia"])


class LatinNominativesTest(unittest.TestCase):
    def test_endings(self):
        self.assertIn("fictinium", gt.latin_nominatives("Fictínii in Fíctia"))
        self.assertIn("fictopolis", gt.latin_nominatives("Fictópoli"))
        self.assertIn("ficta", gt.latin_nominatives("Fictæ in Fíctia"))
        self.assertIn("fictanum", gt.latin_nominatives("Fictáni"))
        self.assertIn("fictago", gt.latin_nominatives("Fictágine"))
        self.assertIn("fictii", gt.latin_nominatives("Fictiis"))

    def test_only_the_head_words_before_a_connector(self):
        noms = gt.latin_nominatives("Fictópoli in Fíctia")
        self.assertIn("fictopolis", noms)
        self.assertNotIn("fictia", noms)
        self.assertNotIn("altropolis", gt.latin_nominatives("Ficti prope Altrópoli in Fíctia"))
        self.assertIn("fictum", gt.latin_nominatives("Ficti prope Altrópoli in Fíctia"))
        self.assertEqual(gt.latin_nominatives("Fictópoli apud Sanctum Fictum") & {"fictus", "sanctus"}, set())

    def test_skips_lowercase_and_lead_words(self):
        noms = gt.latin_nominatives("In monastério Fictiacénsi")
        self.assertNotIn("in", noms)
        self.assertNotIn("monasterium", noms)
        self.assertIn("fictiacensis", noms)


import io  # noqa: E402
import json  # noqa: E402
import tempfile  # noqa: E402
import urllib.error  # noqa: E402
from urllib.parse import parse_qs, urlparse  # noqa: E402
from unittest import mock  # noqa: E402

import wikidata as wd  # noqa: E402


def snak(pid, value, rank="normal", qualifiers=None):
    if isinstance(value, str) and value.startswith("Q"):
        value = {"entity-type": "item", "id": value}
    return {"mainsnak": {"property": pid, "datavalue": {"value": value}}, "rank": rank,
            "qualifiers": qualifiers or {}}


def raw_entity(qid, it=(), la=(), en=None, p17=(), p31=("Q486972",), p297=None, p9314=None, coords=None):
    claims = {"P17": list(p17), "P31": [snak("P31", c) for c in p31]}
    if p297:
        claims["P297"] = [snak("P297", p297)]
    if p9314:
        claims["P9314"] = [snak("P9314", p9314)]
    if coords:
        claims["P625"] = [snak("P625", {"latitude": coords[0], "longitude": coords[1]})]
    labels, aliases = {}, {}
    for lang, names in (("it", it), ("la", la)):
        if names:
            labels[lang] = {"value": names[0]}
            aliases[lang] = [{"value": n} for n in names[1:]]
    if en:
        labels["en"] = {"value": en}
    return {"id": qid, "labels": labels, "aliases": aliases, "descriptions": {}, "claims": claims}


class CurrentCountryTest(unittest.TestCase):
    def test_ended_and_deprecated_excluded_preferred_wins(self):
        claims = {"P17": [
            snak("P17", "Q10", qualifiers={"P582": [{}]}),
            snak("P17", "Q11", rank="deprecated"),
            snak("P17", "Q12"),
            snak("P17", "Q13", rank="preferred", qualifiers={"P580": [{}]}),
        ]}
        self.assertEqual(wd.current_country_qids(claims), ["Q13"])

    def test_several_normal_kept(self):
        claims = {"P17": [snak("P17", "Q12"), snak("P17", "Q14")]}
        self.assertEqual(wd.current_country_qids(claims), ["Q12", "Q14"])

    def test_no_p17(self):
        self.assertEqual(wd.current_country_qids({}), [])


class SummarizeTest(unittest.TestCase):
    def test_summarize(self):
        raw = raw_entity("Q1", it=("Fictopoli", "Fictòpoli"), la=("Fictopolis",), en="Fictopolis",
                         p17=[snak("P17", "Q100")], p9314="f/fictopoli", coords=(1.5, 2.5))
        s = wd.summarize(raw)
        self.assertEqual(s["wikidata"], "Q1")
        self.assertEqual(s["label"], "Fictopolis")
        self.assertEqual(s["names_it"], ["fictopoli"])
        self.assertEqual(s["la"], ["Fictopolis"])
        self.assertTrue(s["p9314"])
        self.assertEqual(s["country_qids"], ["Q100"])
        self.assertIsNone(s["iso_self"])
        self.assertEqual(s["coords"], [1.5, 2.5])
        self.assertEqual(s["p9314_names"], ["fictopoli"])
        self.assertEqual(s["types"], ["Q486972"])

    def test_label_falls_back_to_the_multilingual_label(self):
        # Wikidata stores many names once, as "mul" (Cúcuta, Q216847), not per language.
        raw = raw_entity("Q2")
        raw["labels"]["mul"] = {"value": "Cúcuta"}
        self.assertEqual(wd.summarize(raw)["label"], "Cúcuta")

    def test_items_are_asked_for_with_multilingual_labels(self):
        with tempfile.TemporaryDirectory() as tmp:
            fetch = FakeFetch({"Q1": raw_entity("Q1", it=("Fictopoli",))}, {})
            wd.Wikidata(Path(tmp), fetch=fetch)._entities(["Q1"])
        self.assertIn("mul", parse_qs(urlparse(fetch.calls[0]).query)["languages"][0].split("|"))

    def test_label_falls_back_to_italian(self):
        self.assertEqual(wd.summarize(raw_entity("Q2", it=("Fictaria",)))["label"], "Fictaria")


class FakeFetch:
    """Answers wbsearchentities, wbgetentities and the SPARQL place-type query."""

    def __init__(self, entities, searches, place_classes=("Q486972",)):
        self.entities, self.searches, self.place_classes = entities, searches, set(place_classes)
        self.calls = []

    def __call__(self, url):
        self.calls.append(url)
        from urllib.parse import parse_qs, urlparse
        q = parse_qs(urlparse(url).query)
        if "query" in q and "P297" in q["query"][0]:
            return {"results": {"bindings": [
                {"c": {"value": "http://www.wikidata.org/entity/" + i}, "iso": {"value": wd.summarize(raw)["iso_self"]}}
                for i, raw in self.entities.items() if wd.summarize(raw)["iso_self"]]}}
        if "query" in q:
            found = [c for c in self.place_classes if f"wd:{c} " in q["query"][0]]
            return {"results": {"bindings": [{"c": {"value": "http://www.wikidata.org/entity/" + c}}
                                              for c in found]}}
        if q["action"] == ["wbsearchentities"]:
            return {"search": [{"id": i} for i in self.searches.get(q["search"][0], [])]}
        ids = q["ids"][0].split("|")
        return {"entities": {i: self.entities.get(i, {"id": i, "missing": ""}) for i in ids}}


class SparqlPrefixesTest(unittest.TestCase):
    def test_every_query_declares_its_prefixes(self):
        # WDQS v2 (QLever) predefines no prefix: a query must declare wd: and wdt: itself.
        import re
        from urllib.parse import parse_qs, urlparse
        with tempfile.TemporaryDirectory() as tmp:
            fetch = FakeFetch({}, {})
            client = wd.Wikidata(Path(tmp), fetch=fetch)
            client._place_types(["Q486972"])
            client._country_iso()
        queries = [parse_qs(urlparse(u).query)["query"][0] for u in fetch.calls if "query=" in u]
        self.assertEqual(len(queries), 2)
        for q in queries:
            for prefix in set(re.findall(r"\b(wdt?):[A-Z]", q)):
                self.assertIn(f"PREFIX {prefix}: <", q)


class CountryFallbackTest(unittest.TestCase):
    """A candidate with no P17 takes the one ISO country of its P131 area; a historical state's
    successor is never used."""

    def client(self, entities, search):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return wd.Wikidata(Path(tmp.name), fetch=FakeFetch(entities, search, place_classes=("Q486972",)))

    def test_a_historical_states_successor_gives_no_country(self):
        kingdom = raw_entity("Q70972", it=("Regno di Francia",), p31=("Q3024240",))
        kingdom["claims"]["P1366"] = [snak("P1366", "Q142")]
        entities = {"Q1": raw_entity("Q1", it=("Alvernia",), p17=[snak("P17", "Q70972")]),
                    "Q70972": kingdom, "Q142": raw_entity("Q142", it=("Francia",), p297="FR", p31=("Q6256",))}
        c = self.client(entities, {"Alvernia": ["Q1"]}).candidates("Alvernia")[0]
        # Not the successor's country: a successor is not where the place lies today (Taiwan under
        # Japanese rule is not in Japan; Hellespontine Phrygia, Achaemenid, is not in Iran).
        self.assertIsNone(c["country"])

    def test_ambiguous_successors_stay_empty(self):
        empire = raw_entity("Q2277", it=("Impero romano",), p31=("Q3024240",))
        empire["claims"]["P1366"] = [snak("P1366", "Q142"), snak("P1366", "Q38")]
        entities = {"Q1": raw_entity("Q1", it=("Pannonia",), p17=[snak("P17", "Q2277")]), "Q2277": empire,
                    "Q142": raw_entity("Q142", p297="FR", p31=("Q6256",)),
                    "Q38": raw_entity("Q38", p297="IT", p31=("Q6256",))}
        c = self.client(entities, {"Pannonia": ["Q1"]}).candidates("Pannonia")[0]
        self.assertIsNone(c["country"])

    def test_country_from_the_area_it_lies_in(self):
        bethany = raw_entity("Q1", it=("Betania",))
        bethany["claims"]["P131"] = [snak("P131", "Q941828")]
        entities = {"Q1": bethany,
                    "Q941828": raw_entity("Q941828", it=("Governatorato di Gerusalemme",), p17=[snak("P17", "Q219060")]),
                    "Q219060": raw_entity("Q219060", p297="PS", p31=("Q6256",))}
        c = self.client(entities, {"Betania": ["Q1"]}).candidates("Betania")[0]
        self.assertEqual(c["country"], "PS")

    def test_a_former_area_is_not_used(self):
        town = raw_entity("Q1", it=("Fictopoli",))
        town["claims"]["P131"] = [snak("P131", "Q2", qualifiers={"P582": [{"datavalue": {"value": {"time": "+1918"}}}]})]
        entities = {"Q1": town, "Q2": raw_entity("Q2", p17=[snak("P17", "Q100")]),
                    "Q100": raw_entity("Q100", p297="FX", p31=("Q6256",))}
        c = self.client(entities, {"Fictopoli": ["Q1"]}).candidates("Fictopoli")[0]
        self.assertIsNone(c["country"])

    def test_a_direct_iso_country_is_unchanged(self):
        entities = {"Q1": raw_entity("Q1", it=("Fictopoli",), p17=[snak("P17", "Q100")]),
                    "Q100": raw_entity("Q100", p297="FX", p31=("Q6256",))}
        c = self.client(entities, {"Fictopoli": ["Q1"]}).candidates("Fictopoli")[0]
        self.assertEqual(c["country"], "FX")


class PresentDayCountryTest(unittest.TestCase):
    """A historical place whose P17 has no ISO code (Ancient Rome) takes the ISO countries of where it
    lies today (P3842, "located in present-day administrative territorial entity")."""

    def client(self, entities, search):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return wd.Wikidata(Path(tmp.name), fetch=FakeFetch(entities, search, place_classes=("Q486972",)))

    def province(self, *present):
        p = raw_entity("Q1", it=("Cilicia",), p17=[snak("P17", "Q1747689")])
        p["claims"]["P3842"] = [snak("P3842", q) for q in present]
        return p

    def test_a_province_in_one_country_today(self):
        entities = {"Q1": self.province("Q43"), "Q1747689": raw_entity("Q1747689", it=("Antica Roma",)),
                    "Q43": raw_entity("Q43", p297="TR", p31=("Q6256",))}
        c = self.client(entities, {"Cilicia": ["Q1"]}).candidates("Cilicia")[0]
        self.assertEqual((c["country"], c["countries"]), ("TR", ["TR"]))

    def test_a_province_across_several_countries_lists_them(self):
        entities = {"Q1": self.province("Q224", "Q225"), "Q1747689": raw_entity("Q1747689"),
                    "Q224": raw_entity("Q224", p297="HR", p31=("Q6256",)),
                    "Q225": raw_entity("Q225", p297="BA", p31=("Q6256",))}
        c = self.client(entities, {"Cilicia": ["Q1"]}).candidates("Cilicia")[0]
        self.assertIsNone(c["country"])
        self.assertEqual(c["countries"], ["HR", "BA"])

    def test_a_present_day_region_gives_its_country(self):
        entities = {"Q1": self.province("Q5"), "Q1747689": raw_entity("Q1747689"),
                    "Q5": raw_entity("Q5", it=("Adana",), p17=[snak("P17", "Q43")]),
                    "Q43": raw_entity("Q43", p297="TR", p31=("Q6256",))}
        c = self.client(entities, {"Cilicia": ["Q1"]}).candidates("Cilicia")[0]
        self.assertEqual(c["country"], "TR")

    def test_an_iso_p17_wins_over_p3842(self):
        town = raw_entity("Q1", it=("Fictopoli",), p17=[snak("P17", "Q100")])
        town["claims"]["P3842"] = [snak("P3842", "Q43")]
        entities = {"Q1": town, "Q100": raw_entity("Q100", p297="FX", p31=("Q6256",)),
                    "Q43": raw_entity("Q43", p297="TR", p31=("Q6256",))}
        c = self.client(entities, {"Fictopoli": ["Q1"]}).candidates("Fictopoli")[0]
        self.assertEqual(c["country"], "FX")

    def test_an_ended_present_day_area_is_not_used(self):
        province = self.province()
        province["claims"]["P3842"] = [snak("P3842", "Q43", qualifiers={"P582": [{"datavalue": {"value": {"time": "+1923"}}}]})]
        entities = {"Q1": province, "Q1747689": raw_entity("Q1747689"),
                    "Q43": raw_entity("Q43", p297="TR", p31=("Q6256",))}
        c = self.client(entities, {"Cilicia": ["Q1"]}).candidates("Cilicia")[0]
        self.assertIsNone(c["country"])


class EventLocationCountryTest(unittest.TestCase):
    """An event with no country of its own (a council) takes the ISO countries of its location (P276)."""

    def client(self, entities, search):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return wd.Wikidata(Path(tmp.name), fetch=FakeFetch(entities, search, place_classes=("Q486972",)))

    def council(self, *locations):
        c = raw_entity("Q1", it=("Concilio di Efeso",), p31=("Q51645",))
        c["claims"]["P276"] = [snak("P276", q) for q in locations]
        return c

    def test_a_council_takes_its_citys_country(self):
        entities = {"Q1": self.council("Q47611"),
                    "Q47611": raw_entity("Q47611", it=("Efeso",), p17=[snak("P17", "Q43")]),
                    "Q43": raw_entity("Q43", p297="TR", p31=("Q6256",))}
        c = self.client(entities, {"Efeso": ["Q1"]}).candidates("Efeso")[0]
        self.assertEqual((c["country"], c["countries"]), ("TR", ["TR"]))

    def test_an_ancient_location_gives_its_present_day_country(self):
        city = raw_entity("Q2", it=("Fictopoli",), p17=[snak("P17", "Q1747689")])
        city["claims"]["P3842"] = [snak("P3842", "Q43")]
        entities = {"Q1": self.council("Q2"), "Q2": city, "Q1747689": raw_entity("Q1747689"),
                    "Q43": raw_entity("Q43", p297="TR", p31=("Q6256",))}
        c = self.client(entities, {"Efeso": ["Q1"]}).candidates("Efeso")[0]
        self.assertEqual(c["country"], "TR")

    def test_an_ended_location_is_not_used(self):
        council = self.council()
        council["claims"]["P276"] = [snak("P276", "Q47611", qualifiers={"P582": [{"datavalue": {"value": {"time": "+0432"}}}]})]
        entities = {"Q1": council, "Q47611": raw_entity("Q47611", p17=[snak("P17", "Q43")]),
                    "Q43": raw_entity("Q43", p297="TR", p31=("Q6256",))}
        c = self.client(entities, {"Efeso": ["Q1"]}).candidates("Efeso")[0]
        self.assertIsNone(c["country"])

class ClientTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        entities = {
            "Q1": raw_entity("Q1", it=("Fictopoli",), p17=[snak("P17", "Q100")]),
            "Q2": raw_entity("Q2", it=("Fictopoli",), p17=[snak("P17", "Q100")], p31=("Q3914",)),
            "Q3": raw_entity("Q3", it=("Fictia",), p17=[snak("P17", "Q100")], p31=("Q82794",)),
            "Q100": raw_entity("Q100", it=("Fictistan",), p297="FX", p31=("Q6256",)),
        }
        self.fetch = FakeFetch(entities, {"Fictopoli": ["Q1", "Q2"], "Fictia": ["Q3"], "Fictistan": ["Q100"]},
                               place_classes=("Q486972", "Q82794", "Q6256"))
        self.client = wd.Wikidata(Path(self.tmp.name), fetch=self.fetch)

    def test_candidates_enriched(self):
        cands = self.client.candidates("Fictopoli")
        self.assertEqual([c["wikidata"] for c in cands], ["Q1", "Q2"])
        self.assertEqual(cands[0]["country"], "FX")
        self.assertEqual(cands[0]["countries"], ["FX"])
        self.assertTrue(cands[0]["place_type"])
        self.assertFalse(cands[1]["place_type"])

    def test_cache_avoids_refetch(self):
        self.client.candidates("Fictopoli")
        n = len(self.fetch.calls)
        again = wd.Wikidata(Path(self.tmp.name), fetch=self.fetch)
        again.candidates("Fictopoli")
        self.assertEqual(len(self.fetch.calls), n)

    def test_country_iso_from_one_cached_query(self):
        self.client.candidates("Fictopoli")
        self.client.candidates("Fictia")
        fetched = [u for u in self.fetch.calls if "wbgetentities" in u and "Q100" in u]
        self.assertEqual(fetched, [])
        self.assertEqual(sum(1 for u in self.fetch.calls if "P297" in u), 1)

    def test_netherlands_constituent_country_maps_to_nl(self):
        self.fetch.entities["Q8"] = raw_entity("Q8", it=("Fictadam",), p17=[snak("P17", "Q55")])
        self.fetch.searches["Fictadam"] = ["Q8"]
        self.assertEqual(self.client.candidates("Fictadam")[0]["country"], "NL")

    def test_cache_writes_are_atomic(self):
        cache = Path(self.tmp.name)
        with mock.patch("wikidata.os.replace", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                self.client.candidates("Fictopoli")
        self.assertEqual(list(cache.glob("*.json")), [])
        self.assertEqual(list(cache.glob("*.tmp")), [])
        self.client.candidates("Fictopoli")
        self.assertTrue(list(cache.glob("*.json")))
        self.assertEqual(list(cache.glob("*.tmp")), [])
        self.assertTrue(all(json.loads(f.read_text(encoding="utf-8")) is not None for f in cache.glob("*.json")))

    def test_region_coords_skip_a_country_name(self):
        self.fetch.entities["Q9"] = raw_entity("Q9", it=("Fictistan",), p17=[snak("P17", "Q100")], coords=(1.0, 2.0))
        self.fetch.searches["Fictistan"] = ["Q100", "Q9"]
        self.assertEqual(self.client.region_coords("Fictistan"), [])

    def test_a_territory_item_keeps_its_own_code(self):
        self.fetch.entities["Q7"] = raw_entity("Q7", it=("Fictaria",), p17=[snak("P17", "Q100")], p297="FY")
        self.fetch.searches["Fictaria"] = ["Q7"]
        self.assertEqual(self.client.candidates("Fictaria")[0]["country"], "FY")

    def test_israel_stays_il(self):
        self.fetch.entities["Q801"] = raw_entity("Q801", it=("Israele",), p297="IL", p31=("Q6256",))
        self.fetch.entities["Q8"] = raw_entity("Q8", it=("Fictaroth",), p17=[snak("P17", "Q801")])
        self.fetch.searches["Fictaroth"] = ["Q8"]
        c = self.client.candidates("Fictaroth")[0]
        self.assertEqual((c["country"], c["countries"]), ("IL", ["IL"]))

    def test_region_countries(self):
        self.assertEqual(self.client.region_countries("Fictia"), {"FX"})
        self.assertEqual(self.client.region_countries("Fictistan"), {"FX"})
        self.assertEqual(self.client.region_countries("Nowhere"), set())

    def test_candidate_missing(self):
        self.assertIsNone(self.client.candidate("Q999"))
        self.assertEqual(self.client.candidate("Q1")["country"], "FX")


class RefreshClientTest(unittest.TestCase):
    """refresh=True re-fetches what the cache holds, once per run, and updates the cache."""

    def test_refresh_bypasses_the_cache_once_per_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            old = FakeFetch({"Q1": raw_entity("Q1", it=("Vecchia",))}, {})
            wd.Wikidata(Path(tmp), fetch=old)._entities(["Q1"])
            new = FakeFetch({"Q1": raw_entity("Q1", it=("Nuova",))}, {})
            client = wd.Wikidata(Path(tmp), fetch=new, refresh=True)
            self.assertEqual(client._entities(["Q1"])["Q1"]["labels"]["it"]["value"], "Nuova")
            client._entities(["Q1"])
            self.assertEqual(len(new.calls), 1)
            cached = wd.Wikidata(Path(tmp), fetch=FakeFetch({}, {}))._entities(["Q1"])
            self.assertEqual(cached["Q1"]["labels"]["it"]["value"], "Nuova")

    def test_items_are_enriched_summaries_by_qid(self):
        with tempfile.TemporaryDirectory() as tmp:
            entities = {"Q1": raw_entity("Q1", it=("Fictopoli",), p17=[snak("P17", "Q100")]),
                        "Q100": raw_entity("Q100", p297="FX", p31=("Q6256",))}
            items = wd.Wikidata(Path(tmp), fetch=FakeFetch(entities, {})).items(["Q1", "Q404"])
        self.assertEqual(list(items), ["Q1"])
        self.assertEqual(items["Q1"]["country"], "FX")

class HttpGetTest(unittest.TestCase):
    def test_retries_429_then_succeeds(self):
        ok = mock.MagicMock()
        ok.__enter__.return_value = io.BytesIO(json.dumps({"x": 1}).encode())
        err = urllib.error.HTTPError("u", 429, "slow down", {"Retry-After": "1"}, None)
        sleeps = []
        with mock.patch("wikidata.urllib.request.urlopen", side_effect=[err, ok]):
            self.assertEqual(wd.http_get("https://example/u", sleep=sleeps.append), {"x": 1})
        self.assertEqual(sleeps, [1])

    def test_maxlag_retried_and_other_errors_raise(self):
        lag = mock.MagicMock()
        lag.__enter__.return_value = io.BytesIO(json.dumps({"error": {"code": "maxlag"}}).encode())
        bad = mock.MagicMock()
        bad.__enter__.return_value = io.BytesIO(json.dumps({"error": {"code": "badvalue"}}).encode())
        with mock.patch("wikidata.urllib.request.urlopen", side_effect=[lag, bad]):
            with self.assertRaises(wd.WikidataError):
                wd.http_get("https://example/u", sleep=lambda s: None)

    def test_connection_reset_bad_json_and_date_retry_after_are_retried(self):
        import http.client
        ok = mock.MagicMock()
        ok.__enter__.return_value = io.BytesIO(json.dumps({"x": 1}).encode())
        html = mock.MagicMock()
        html.__enter__.return_value = io.BytesIO(b"<html>busy</html>")
        dated = urllib.error.HTTPError("u", 503, "down", {"Retry-After": "Wed, 21 Oct 2026 07:28:00 GMT"}, None)
        sleeps = []
        with mock.patch("wikidata.urllib.request.urlopen",
                        side_effect=[http.client.RemoteDisconnected("bye"), ConnectionResetError(), html, dated, ok]):
            self.assertEqual(wd.http_get("https://example/u", sleep=sleeps.append), {"x": 1})
        self.assertEqual(len(sleeps), 4)

    def test_gives_up(self):
        err = urllib.error.HTTPError("u", 503, "down", {}, None)
        with mock.patch("wikidata.urllib.request.urlopen", side_effect=[err] * 3):
            with self.assertRaises(wd.WikidataError):
                wd.http_get("https://example/u", retries=3, sleep=lambda s: None)


import build_gazetteer as bg  # noqa: E402


def cand(qid, it=(), la=(), country="IT", countries=None, place=True, p9314=False, label=None):
    return {"wikidata": qid, "label": label or qid, "description": "", "names_it": sorted(gt.fold(x) for x in it),
            "la": list(la), "p9314": p9314, "p9314_names": [], "country_qids": [], "iso_self": None,
            "country": country, "countries": countries if countries is not None else ([country] if country else []),
            "coords": None, "types": ["Q486972"], "place_type": place}


def item(*its, occ=("mr:0101-fictus",)):
    return {"it": list(its), "occurrences": list(occ)}


REGIONS = {"Fictia": {"IT"}, "Fictiense": {"IT"}, "Altrofictia": {"ES"}}


def regions(text):
    return REGIONS.get(text, set())


class PlaceIndexTest(unittest.TestCase):
    def test_index(self):
        places = {
            "mr:0102-b": [{"role": "death", "la": "Fictópoli", "it": "A Fictopoli", "source": "lead"}],
            "mr:0101-a": [{"role": "death", "la": "Fictópoli", "it": "A Fictopoli in Fictia", "source": "lead"},
                          {"role": "birth", "la": "in Fíctia", "source": "curated"}],
        }
        idx = bg.place_index(places)
        self.assertEqual(idx["Fictópoli"], {"it": ["A Fictopoli", "A Fictopoli in Fictia"],
                                           "occurrences": ["mr:0101-a", "mr:0102-b"]})
        self.assertEqual(idx["in Fíctia"], {"it": [], "occurrences": ["mr:0101-a"]})

    def test_scoped_phrase_is_keyed_per_eulogy(self):
        places = {
            "mr:0101-a": [{"role": "death", "la": "ecclésiam Sancti Petri", "it": "chiesa di San Pietro", "source": "body"}],
            "mr:0102-b": [{"role": "burial", "la": "ecclésiam Sancti Petri", "it": "basilica di San Pietro", "source": "body"}],
        }
        idx = bg.place_index(places, {"ecclésiam Sancti Petri": "two churches"})
        self.assertEqual(set(idx), {"ecclésiam Sancti Petri@mr:0101-a", "ecclésiam Sancti Petri@mr:0102-b"})
        self.assertEqual(idx["ecclésiam Sancti Petri@mr:0102-b"], {"it": ["basilica di San Pietro"],
                                                                   "occurrences": ["mr:0102-b"]})


class ScopedKeyTest(unittest.TestCase):
    def test_key_phrase_and_lookup(self):
        self.assertEqual(gt.place_key("X", "mr:0101-a", {"X"}), "X@mr:0101-a")
        self.assertEqual(gt.place_key("Y", "mr:0101-a", {"X"}), "Y")
        self.assertEqual(gt.phrase_of("X@mr:0101-a"), "X")
        self.assertEqual(gt.phrase_of("Y"), "Y")
        g = {"X@mr:0101-a": {"wikidata": "Q1"}, "Y": {"wikidata": "Q2"}}
        self.assertEqual(gt.lookup(g, "X", "mr:0101-a"), {"wikidata": "Q1"})
        self.assertIsNone(gt.lookup(g, "X", "mr:0102-b"))
        self.assertEqual(gt.lookup(g, "Y", "mr:0102-b"), {"wikidata": "Q2"})

    def test_make_op_keeps_the_phrase(self):
        op = bg.make_op("X@mr:0101-a", item("A X"), {"claims": [], "failed": [], "candidates": []}, None)
        self.assertEqual((op["id"], op["la"]), ("X@mr:0101-a", "X"))


class SplitTest(unittest.TestCase):
    INDEX = {"X@mr:0101-a": {"it": ["chiesa di San Pietro"], "occurrences": ["mr:0101-a"]},
             "X@mr:0102-b": {"it": ["basilica di San Pietro"], "occurrences": ["mr:0102-b"]}}

    def test_queued_phrase_becomes_one_card_per_eulogy(self):
        review = {"operations": [{"op": "resolve_place", "id": "X", "la": "X", "occurrences": ["mr:0101-a", "mr:0102-b"]}]}
        added, refused, failed = bg.split({}, review, self.INDEX, FakeClient(), {"X": "two churches"})
        self.assertEqual((added, refused, failed), (2, [], []))
        self.assertEqual(sorted(op["id"] for op in review["operations"]), ["X@mr:0101-a", "X@mr:0102-b"])
        self.assertTrue(all(op["la"] == "X" and op["decision"] is None for op in review["operations"]))
        # The per-eulogy keys are places of the index: the queue they make is valid.
        self.assertEqual(bg.validate({}, self.INDEX, review["operations"]), [])

    def test_decided_phrase_refused_unless_forced(self):
        gazetteer = {"X": {"wikidata": "Q1", "label": "X", "country": "IT", "status": "reviewed"}}
        review = {"operations": []}
        self.assertEqual(bg.split(gazetteer, review, self.INDEX, FakeClient(), {"X": "r"}), (0, ["X"], []))
        self.assertIn("X", gazetteer)
        self.assertEqual(bg.split(gazetteer, review, self.INDEX, FakeClient(), {"X": "r"}, force=True)[0], 2)
        self.assertNotIn("X", gazetteer)

    def test_existing_per_eulogy_cards_are_kept(self):
        kept = {"op": "resolve_place", "id": "X@mr:0101-a", "la": "X", "decision": "accept"}
        review = {"operations": [kept]}
        self.assertEqual(bg.split({}, review, self.INDEX, FakeClient(), {"X": "r"})[0], 1)
        self.assertIn(kept, review["operations"])

    def test_validate_scoped(self):
        places = {"mr:0101-a": [{"la": "X"}]}
        self.assertEqual(bg.validate_scoped({"X": "two churches"}, places), [])
        self.assertEqual(len(bg.validate_scoped({"Z": "r", "X": " "}, places)), 2)


class EvaluateTest(unittest.TestCase):
    def test_single_candidate_passing_all_is_auto(self):
        r = bg.evaluate("Fictópoli in Fíctia", item("A Fictopoli in Fictia"),
                        [cand("Q1", it=["Fictopoli"], la=["Fictopolis"])], regions)
        self.assertEqual(r["auto"]["wikidata"], "Q1")
        self.assertEqual(r["failed"], [])
        self.assertEqual(r["candidates"][0]["evidence"], ["it", "la", "country", "type"])

    def test_other_items_with_the_name_filtered_by_other_rules(self):
        r = bg.evaluate("Fictópoli", item("A Fictopoli"), [
            cand("Q2", it=["Fictopoli"], place=False),                # a school
            cand("Q3", it=["Fictopoli"]),                             # a hamlet, no Latin name
            cand("Q1", it=["Fictopoli"], la=["Fictopolis"])], regions)
        self.assertEqual(r["auto"]["wikidata"], "Q1")
        self.assertEqual(r["candidates"][0]["wikidata"], "Q1")

    def test_homonyms_go_to_review(self):
        r = bg.evaluate("Fictópoli", item("A Fictopoli"), [
            cand("Q1", it=["Fictopoli"], la=["Fictopolis"], country="IT"),
            cand("Q2", it=["Fictopoli"], la=["Fictopolis"], country="IT")], regions)
        self.assertIsNone(r["auto"])
        self.assertIn("2 candidates pass every rule", r["failed"])

    def test_region_separates_homonyms(self):
        r = bg.evaluate("Fictópoli in Altrofíctia", item("A Fictopoli in Altrofictia"), [
            cand("Q1", it=["Fictopoli"], la=["Fictopolis"], country="IT"),
            cand("Q2", it=["Fictopoli"], la=["Fictopolis"], country="ES")], regions)
        self.assertEqual(r["auto"]["wikidata"], "Q2")

    def test_every_italian_variant_must_match(self):
        r = bg.evaluate("Fictópoli", item("A Fictopoli", "In nave al largo di Fictopoli"),
                        [cand("Q1", it=["Fictopoli"], la=["Fictopolis"])], regions)
        self.assertIsNone(r["auto"])
        self.assertIn("no item has the Italian name of every variant", r["failed"])

    def test_claim_against_country_goes_to_review_with_claims(self):
        it = "A Fictopoli in Fictia, nell’odierna Germania"
        r = bg.evaluate("Fictópoli", item(it), [cand("Q1", it=["Fictopoli"], la=["Fictopolis"])], regions)
        self.assertIsNone(r["auto"])
        self.assertEqual(r["claims"], [{"country": "DE", "it": it}])
        self.assertIn("country: the Italian says DE, the item is in IT", r["failed"])

    def test_bare_italian_implies_italy(self):
        r = bg.evaluate("Fictópoli in Fíctia", item("A Fictopoli"),
                        [cand("Q1", it=["Fictopoli"], la=["Fictopolis"], country="HR")], regions)
        self.assertIsNone(r["auto"])
        self.assertIn("country: the Italian names no region or country (in the CEI edition: Italy); "
                      "the item is in HR", r["failed"])
        r = bg.evaluate("Fictópoli", item("A Fictopoli"),
                        [cand("Q1", it=["Fictopoli"], la=["Fictopolis"], country="IT")], regions)
        self.assertEqual(r["auto"]["wikidata"], "Q1")

    def test_bare_italian_naming_a_country_item(self):
        country = dict(cand("Q1", it=["Fictistan"], la=["Fictistania"], country="FR"), iso_self="FR")
        r = bg.evaluate("In Fictistánia", item("In Fictistan"), [country], regions)
        self.assertEqual(r["auto"]["wikidata"], "Q1")

    def test_p9314_alone_is_not_latin_evidence(self):
        r = bg.evaluate("Fictópoli", item("A Fictopoli"), [cand("Q1", it=["Fictopoli"], p9314=True)], regions)
        self.assertIsNone(r["auto"])
        self.assertIn("p9314", r["candidates"][0]["evidence"])
        self.assertNotIn("la", r["candidates"][0]["evidence"])

    def test_p9314_slug_matching_the_latin_head_counts(self):
        c = dict(cand("Q1", it=["Fictopoli"]), p9314=True, p9314_names=["fictopoliuae"])
        r = bg.evaluate("Fictopolívæ", item("A Fictopoli"), [c], regions)
        self.assertEqual(r["auto"]["wikidata"], "Q1")
        r = bg.evaluate("Altrópoli", item("A Fictopoli"), [c], regions)
        self.assertIsNone(r["auto"])

    def test_place_far_from_the_stated_region(self):
        far = dict(cand("Q1", it=["Fictopoli"], la=["Fictopolis"]), coords=[45.0, 8.0])
        near = dict(far, coords=[38.5, 16.0])
        coords = {"Fictia": [[38.1, 15.6]]}
        r = bg.evaluate("Fictópoli in Fíctia", item("A Fictopoli in Fictia"), [far], regions, coords.get)
        self.assertIsNone(r["auto"])
        self.assertTrue(any(f.startswith("region: the item is") and "from 'Fictia'" in f for f in r["failed"]))
        r = bg.evaluate("Fictópoli in Fíctia", item("A Fictopoli in Fictia"), [near], regions, coords.get)
        self.assertEqual(r["auto"]["wikidata"], "Q1")

    def test_region_without_coordinates_is_not_checked_but_candidate_without_is(self):
        c = dict(cand("Q1", it=["Fictopoli"], la=["Fictopolis"]), coords=None)
        r = bg.evaluate("Fictópoli in Fíctia", item("A Fictopoli in Fictia"), [c], regions, lambda r: [])
        self.assertEqual(r["auto"]["wikidata"], "Q1")
        r = bg.evaluate("Fictópoli in Fíctia", item("A Fictopoli in Fictia"), [c], regions,
                        lambda r: [[38.1, 15.6]])
        self.assertIsNone(r["auto"])

    def test_country_must_be_an_iso_code(self):
        r = bg.evaluate("Fictópoli", item("A Fictopoli in Fictia"),
                        [cand("Q1", it=["Fictopoli"], la=["Fictopolis"], country="TA")], lambda t: {"TA"})
        self.assertIsNone(r["auto"])
        self.assertIn("country: TA is not an ISO 3166-1 alpha-2 code", r["failed"])

    def test_a_bare_country_name_is_checked_as_a_region(self):
        r = bg.evaluate("Fictiochíæ in Sýria", item("Ad Fictiochia in Siria"),
                        [cand("Q1", it=["Fictiochia"], la=["Fictiochia"], country="TR")], lambda t: {"SY"})
        self.assertIsNone(r["auto"])
        self.assertEqual(r["claims"], [])
        self.assertIn("country: region 'Siria' is not in TR", r["failed"])

    def test_no_single_country(self):
        r = bg.evaluate("Fictópoli", item("A Fictopoli"),
                        [cand("Q1", it=["Fictopoli"], la=["Fictopolis"], country=None, countries=["FX", "FY"])],
                        regions)
        self.assertIsNone(r["auto"])
        self.assertIn("country: the item has no single current country (FX, FY)", r["failed"])

    def test_unresolvable_region(self):
        r = bg.evaluate("Fictópoli", item("A Fictopoli in Nowhere"),
                        [cand("Q1", it=["Fictopoli"], la=["Fictopolis"])], regions)
        self.assertIsNone(r["auto"])
        self.assertIn("country: region 'Nowhere' is not in IT", r["failed"])

    def test_no_italian_and_no_candidates(self):
        self.assertEqual(bg.evaluate("Fictópoli", item(), [], regions)["failed"],
                         ["no Italian phrase", "no candidates found"])

    def test_candidates_capped_and_ranked(self):
        cands = [cand(f"Q{i}", it=["Altro"]) for i in range(20)] + [cand("Q99", it=["Fictopoli"])]
        r = bg.evaluate("Fictópoli", item("A Fictopoli"), cands, regions)
        self.assertEqual(len(r["candidates"]), bg.MAX_CANDIDATES)
        self.assertEqual(r["candidates"][0]["wikidata"], "Q99")
        self.assertEqual(set(r["candidates"][0]),
                         {"wikidata", "label", "description", "country", "countries", "la", "p9314",
                          "coords", "types", "evidence"})


INDEX = {"Fictópoli": {"it": ["A Fictopoli, nell’odierna Germania"], "occurrences": ["mr:0101-a"]},
         "Altrópoli": {"it": [], "occurrences": ["mr:0102-b"]}}


class DeriveTextSaysTest(unittest.TestCase):
    def test_only_explicit_claims_that_disagree(self):
        its = ["Ad Fictiochia di Fictia, nell’odierna Turchia", "Ad Fictiochia di Fictia, oggi in Turchia",
               "Ad Fictiochia in Siria"]
        self.assertEqual(bg.derive_text_says(its, "TR"), [])
        self.assertEqual(bg.derive_text_says(its, "SY"), [
            {"country": "TR", "it": its[0]}, {"country": "TR", "it": its[1]}])


class ValidateTest(unittest.TestCase):
    def good(self):
        return {"Fictópoli": {"wikidata": "Q1", "label": "Fictopolis", "country": "FR", "status": "reviewed",
                              "text_says": [{"country": "DE", "it": "A Fictopoli, nell’odierna Germania"}]},
                "Altrópoli": {"wikidata": None, "status": "unresolved", "note": "no item"}}

    def test_good(self):
        self.assertEqual(bg.validate(self.good(), INDEX), [])

    def test_errors(self):
        cases = [
            ("Ignota", {"wikidata": "Q1", "label": "x", "country": "FR", "status": "auto"}, "not a place"),
            ("Fictópoli", {"wikidata": "Q1", "label": "x", "country": "FR", "status": "maybe"}, "status"),
            ("Fictópoli", {"wikidata": "1", "label": "x", "country": "FR", "status": "auto"}, "QID"),
            ("Fictópoli", {"wikidata": None, "label": "x", "country": "FR", "status": "auto"}, "QID"),
            ("Fictópoli", {"wikidata": "Q1", "country": "FR", "status": "auto"}, "label"),
            ("Fictópoli", {"wikidata": "Q1", "label": "x", "country": "XX", "status": "auto"}, "country"),
            ("Altrópoli", {"wikidata": None, "status": "unresolved"}, "note"),
            ("Altrópoli", {"wikidata": "Q1", "status": "unresolved", "note": "n"}, "null"),
            ("Fictópoli", {"wikidata": "Q1", "label": "x", "country": "FR", "status": "auto",
                           "text_says": [{"country": "DE", "it": "not a variant"}]}, "text_says"),
            ("Fictópoli", {"wikidata": "Q1", "label": "x", "country": "DE", "status": "auto",
                           "text_says": [{"country": "DE", "it": "A Fictopoli, nell’odierna Germania"}]},
             "text_says"),
            ("Fictópoli", {"wikidata": "Q1", "label": "x", "country": "FR", "status": "auto", "extra": 1},
             "keys"),
            # FR differs from the explicit "nell’odierna Germania": text_says is required
            ("Fictópoli", {"wikidata": "Q1", "label": "x", "country": "FR", "status": "reviewed"}, "text_says"),
        ]
        for la, entry, word in cases:
            errors = bg.validate({la: entry}, INDEX)
            self.assertTrue(errors and word in errors[0], (la, entry, errors))

    def test_israel_is_a_valid_country(self):
        gaz = {"Altrópoli": {"wikidata": "Q1", "label": "Altropolis", "country": "IL", "status": "reviewed"}}
        self.assertEqual(bg.validate(gaz, INDEX), [])

    def test_text_says_absent_when_the_text_agrees(self):
        good = {"Fictópoli": {"wikidata": "Q1", "label": "x", "country": "DE", "status": "reviewed"}}
        self.assertEqual(bg.validate(good, INDEX), [])

    def test_reviewed_place_in_no_country(self):
        # A macro-area (the Orient, Africa): no country, so no text_says either.
        good = {"Fictópoli": {"wikidata": "Q1", "label": "x", "country": None, "status": "reviewed"}}
        self.assertEqual(bg.validate(good, INDEX), [])

    def test_reviewed_place_in_several_countries(self):
        # Frisia: NL and DE. The Italian's Germania is one of them, so no text_says.
        good = {"Fictópoli": {"wikidata": "Q1", "label": "x", "country": None, "countries": ["NL", "DE"],
                              "status": "reviewed"}}
        self.assertEqual(bg.validate(good, INDEX), [])
        says = {"Fictópoli": {"wikidata": "Q1", "label": "x", "country": None, "countries": ["NL", "BE"],
                              "status": "reviewed"}}
        self.assertTrue(any("text_says" in e for e in bg.validate(says, INDEX)))

    def test_possible_sites(self):
        # Emmaus: an item for the biblical place and the curated items of its proposed sites.
        base = {"wikidata": "Q1", "label": "x", "country": None, "countries": ["NL", "DE"], "status": "reviewed"}
        self.assertEqual(bg.validate({"Fictópoli": {**base, "sites": ["Q2", "Q3"]}}, INDEX), [])
        for sites, word in ((["Q2"], "two or more"), (["Q2", "Q2"], "twice"), (["Q2", "x"], "QID"),
                            (["Q1", "Q2"], "the place itself"), ("Q2", "two or more")):
            errors = bg.validate({"Fictópoli": {**base, "sites": sites}}, INDEX)
            self.assertTrue(errors and word in errors[0], (sites, errors))
        jev = {**base, "status": "jev", "sites": ["Q2", "Q3"]}
        self.assertTrue(any("reviewed" in e for e in bg.validate({"Fictópoli": jev}, INDEX)))
        unresolved = {"wikidata": None, "status": "unresolved", "note": "x", "sites": ["Q2", "Q3"]}
        self.assertTrue(any("sites" in e for e in bg.validate({"Fictópoli": unresolved}, INDEX)))

    def test_bad_countries(self):
        base = {"wikidata": "Q1", "label": "x", "status": "reviewed"}
        for entry in (dict(base, country="NL", countries=["NL", "DE"]),
                      dict(base, country=None, countries=["NL"]),
                      dict(base, country=None, countries=["NL", "NL"]),
                      dict(base, country=None, countries=["NL", "XX"]),
                      dict(base, country=None, countries="NL,DE"),
                      dict(base, country=None, countries=[["NL"], "DE"]),
                      dict(base, country=None, countries=["NL", "DE"], status="auto")):
            errors = bg.validate({"Altrópoli": entry}, INDEX)
            self.assertTrue(errors and "countr" in errors[0], (entry, errors))

    def test_no_country_is_only_for_reviewed_places_and_explicit(self):
        for entry in ({"wikidata": "Q1", "label": "x", "country": None, "status": "auto"},
                      {"wikidata": "Q1", "label": "x", "status": "reviewed"}):
            errors = bg.validate({"Altrópoli": entry}, INDEX)
            self.assertTrue(errors and "country" in errors[0], (entry, errors))

    def test_key_both_decided_and_queued(self):
        errors = bg.validate(self.good(), INDEX, [{"op": "resolve_place", "id": "Fictópoli"}])
        self.assertTrue(any("also queued" in e for e in errors))

    def test_queued_place_no_longer_printed(self):
        # An extractor fix changed the phrase ("Romæ in cœmetério" → "... sancti Lauréntii via Tiburtína")
        # while a card for the old one was still queued.
        errors = bg.validate(self.good(), INDEX, [{"op": "resolve_place", "id": "Ignota"}])
        self.assertTrue(any("'Ignota'" in e and "not a place" in e for e in errors), errors)


class RenderJsonTest(unittest.TestCase):
    def test_key_order_and_sorting(self):
        out = json.loads(bg.render_json({"Zeta": {"status": "auto", "country": "FR", "label": "Z", "wikidata": "Q2"},
                                         "Alpha": {"note": "n", "status": "unresolved", "wikidata": None}}))
        self.assertEqual(list(out["places"]), ["Alpha", "Zeta"])
        self.assertEqual(list(out["places"]["Zeta"]), ["wikidata", "label", "country", "status"])
        self.assertEqual(out["statuses"], bg.STATUSES)


class FakeClient:
    def __init__(self, by_text=None, regions=None, fail_on=(), search=None):
        self.by_text, self.regions, self.fail_on = by_text or {}, regions or {}, set(fail_on)
        self.search = search or {}

    def candidates(self, text, language="it"):
        if text in self.fail_on:
            raise wd.WikidataError("boom")
        if (text, language) in self.search:
            return [dict(c) for c in self.search[(text, language)]]
        return [dict(c) for c in self.by_text.get(text, [])] if language == "it" else []

    def candidate(self, qid):
        for cs in self.by_text.values():
            for c in cs:
                if c["wikidata"] == qid:
                    return dict(c)
        return None

    def region_countries(self, text):
        return self.regions.get(text, set())


def index_of(**places):
    return {la: {"it": list(its), "occurrences": [f"mr:01{n:02d}-x"]}
            for n, (la, its) in enumerate(places.items(), 1)}


BETHLEHEM = cand("Q5776", it=["Betlemme"], la=["Béthlehem"])


def no_candidate_op(la, its, kind="place", reject=False, candidates=()):
    op = {"op": "resolve_place", "id": la, "la": la, "it": list(its), "occurrences": ["mr:0101-x"],
          "claims": [], "failed": ["no candidates found"], "candidates": list(candidates),
          "decision": None, "edited": None, "jev": {"kind": kind, "probability": 0.9, "confidence": 0.9, "model": "m"}}
    if reject:
        op["jev"].update(decision="reject", reason=NONE_REASON)
    return op


def _search_index(op):
    return {op["la"]: {"it": op["it"], "occurrences": op["occurrences"]}}


class SearchMoreTest(unittest.TestCase):
    def run_search(self, op, client):
        review = {"operations": [op]}
        return bg.search_more(review, _search_index(op), client), op

    def test_finds_by_the_head_without_qualifier(self):
        n, op = self.run_search(no_candidate_op("Béthlehem Iudæ", ["Betlemme di Giuda"]),
                                FakeClient(search={("Betlemme", "it"): [BETHLEHEM]}))
        self.assertEqual(n, 1)
        self.assertEqual([c["wikidata"] for c in op["candidates"]], [BETHLEHEM["wikidata"]])
        self.assertNotIn("jev", op)

    def test_latin_nominative_in_la(self):
        n, op = self.run_search(no_candidate_op("Béthlehem", ["Xyz"]),
                                FakeClient(search={("bethlehem", "la"): [BETHLEHEM]}))
        self.assertEqual(n, 1)

    def test_skips_non_places(self):
        n, op = self.run_search(no_candidate_op("anglus", ["inglese"], kind="people"),
                                FakeClient(search={("inglese", "it"): [BETHLEHEM]}))
        self.assertEqual(n, 0)
        self.assertEqual(op["candidates"], [])

    def test_keeps_jev_when_nothing_new(self):
        n, op = self.run_search(no_candidate_op("X", ["X"]), FakeClient(search={}))
        self.assertEqual(n, 0)
        self.assertIn("jev", op)

    def test_rejected_none_card_merges_without_duplicates(self):
        old = {"wikidata": "Q1", "label": "Q1"}
        op = no_candidate_op("Béthlehem", ["Betlemme"], reject=True, candidates=[old])
        n, op = self.run_search(op, FakeClient(search={("Betlemme", "it"): [cand("Q1", it=["Betlemme"]), BETHLEHEM]}))
        self.assertEqual(n, 1)
        self.assertEqual([c["wikidata"] for c in op["candidates"]], ["Q1", "Q5776"])
        self.assertNotIn("jev", op)
        self.assertEqual(op["failed"], ["no candidates found"])

    def test_scoped_card_is_searched_by_its_phrase(self):
        op = no_candidate_op("Béthlehem", ["Betlemme"])
        op["id"] = "Béthlehem@mr:0101-x"
        index = {op["id"]: {"it": op["it"], "occurrences": op["occurrences"]}}
        n = bg.search_more({"operations": [op]}, index, FakeClient(search={("bethlehem", "la"): [BETHLEHEM]}))
        self.assertEqual(n, 1)
        self.assertEqual([c["wikidata"] for c in op["candidates"]], [BETHLEHEM["wikidata"]])

    def test_wikidata_error_leaves_card(self):
        op = no_candidate_op("Béthlehem", ["Betlemme"])
        client = FakeClient(fail_on=["Betlemme"])
        n, op = self.run_search(op, client)
        self.assertEqual(n, 0)
        self.assertIn("jev", op)
        self.assertEqual(bg.search_more.not_processed[0][0], "Béthlehem")


class RefreshCountriesTest(unittest.TestCase):
    class Items:
        def __init__(self, items):
            self._items = items

        def items(self, qids):
            return {q: self._items[q] for q in qids if q in self._items}

    def test_updates_candidate_countries_and_keeps_the_rest(self):
        op = {"op": "resolve_place", "id": "Cilícia", "la": "Cilícia", "it": ["Cilicia"], "occurrences": ["mr:x"],
              "candidates": [{"wikidata": "Q4819648", "label": "Cilicia", "country": None, "countries": ["Q1747689"]},
                             {"wikidata": "Q620864", "label": "Cilicia", "country": "TR", "countries": ["TR"]},
                             {"wikidata": "Q404", "label": "gone", "country": None, "countries": []}],
              "jev": {"decision": "edit", "wikidata": "Q4819648", "probability": 0.71},
              "suggested": {"wikidata": "Q620864", "country": "TR"}, "decision": None, "edited": None}
        client = self.Items({"Q4819648": {"country": "TR", "countries": ["TR"]},
                             "Q620864": {"country": "TR", "countries": ["TR"]}})
        before = json.loads(json.dumps(op))
        n = bg.refresh_countries({"operations": [op]}, client)
        self.assertEqual(n, 1)
        self.assertEqual((op["candidates"][0]["country"], op["candidates"][0]["countries"]), ("TR", ["TR"]))
        self.assertEqual(op["candidates"][2], before["candidates"][2])
        for key in ("jev", "suggested", "decision", "edited", "id", "it", "occurrences"):
            self.assertEqual(op[key], before[key])

class NotPlacesTest(unittest.TestCase):
    def test_a_listed_non_place_is_never_plausible(self):
        # The airship Italia has coordinates (where it was lost), so the coordinates rule alone kept it.
        airship = {"wikidata": "Q1472152", "label": "Italia", "coords": [81.0, 28.0], "evidence": {}}
        self.assertFalse(bg.plausible(airship))
        self.assertFalse(bg.plausible(airship, suggested="Q1472152"))

    def test_prune_drops_it_from_the_queue(self):
        op = {"id": "regiónibus Itáliæ", "candidates": [
            {"wikidata": "Q38", "coords": [42.0, 12.0], "evidence": {"type": "country"}},
            {"wikidata": "Q1472152", "coords": [81.0, 28.0], "evidence": {}}]}
        self.assertEqual(bg.prune_queue({"operations": [op]}), 1)
        self.assertEqual([c["wikidata"] for c in op["candidates"]], ["Q38"])

class RegionFailsClient(FakeClient):
    def region_countries(self, text):
        raise wd.WikidataError("region boom")


class SearchMoreRegionErrorTest(unittest.TestCase):
    def test_error_in_evaluate_leaves_card_and_continues(self):
        first = no_candidate_op("Aaa", ["Betlemme in Fictia"])   # a region: evaluate asks Wikidata, fails
        second = no_candidate_op("Bbb", ["Betlemme"])            # no region: evaluate succeeds
        review = {"operations": [first, second]}
        index = {**_search_index(first), **_search_index(second)}
        client = RegionFailsClient(search={("Betlemme", "it"): [BETHLEHEM]})
        self.assertEqual(bg.search_more(review, index, client), 1)
        self.assertEqual(first["candidates"], [])
        self.assertIn("jev", first)
        self.assertEqual([c["wikidata"] for c in second["candidates"]], [BETHLEHEM["wikidata"]])
        self.assertNotIn("jev", second)
        self.assertEqual([la for la, _ in bg.search_more.not_processed], ["Aaa"])


class ProposeTest(unittest.TestCase):
    def setUp(self):
        self.client = FakeClient({
            "Fictopoli": [cand("Q1", it=["Fictopoli"], la=["Fictopolis"])],
            "Altropoli": [cand("Q2", it=["Altropoli"]), cand("Q3", it=["Altropoli"])],
        })
        self.index = index_of(Fictopoli=["A Fictopoli"], Altropoli=["A Altropoli"])

    def test_auto_and_queue(self):
        gaz, review = {}, bg.new_changeset([])
        self.assertEqual(bg.propose(gaz, review, self.index, self.client), [])
        self.assertEqual(gaz, {"Fictopoli": {"wikidata": "Q1", "label": "Q1", "country": "IT", "status": "auto"}})
        [op] = review["operations"]
        self.assertEqual(op["op"], "resolve_place")
        self.assertEqual(op["id"], "Altropoli")
        self.assertEqual(op["la"], "Altropoli")
        self.assertEqual(op["it"], ["A Altropoli"])
        self.assertEqual([c["wikidata"] for c in op["candidates"]], ["Q2", "Q3"])
        self.assertIsNone(op["decision"])
        self.assertEqual(review["schema"], "crmedr-changeset/v1")
        self.assertEqual(review["base"], {"edition": "martyrologium_romanum_2004", "registry": "data/places.json"})

    def test_existing_keys_untouched(self):
        gaz = {"Fictopoli": {"wikidata": "Q42", "label": "Other", "country": "FY", "status": "reviewed"}}
        review = bg.new_changeset([])
        bg.propose(gaz, review, self.index, self.client)
        self.assertEqual(gaz["Fictopoli"]["wikidata"], "Q42")
        self.assertNotIn("Fictopoli", [op["id"] for op in review["operations"]])

    def test_suggestions_kept_on_rerun(self):
        review = bg.new_changeset([{"op": "resolve_place", "id": "Altropoli", "candidates": [],
                                    "suggested": {"wikidata": "Q3", "country": "IT"},
                                    "reasoning": "r", "confidence": "high"}])
        bg.propose({}, review, self.index, self.client)
        [op] = review["operations"]
        self.assertEqual(op["suggested"], {"wikidata": "Q3", "country": "IT"})
        self.assertEqual((op["reasoning"], op["confidence"]), ("r", "high"))
        self.assertEqual(len(op["candidates"]), 2)

    def test_a_kept_suggestion_loses_its_text_says(self):
        review = bg.new_changeset([{"op": "resolve_place", "id": "Altropoli", "candidates": [],
                                    "suggested": {"wikidata": "Q3", "country": "IT",
                                                  "text_says": [{"country": "SY", "it": "A Altropoli"}]}}])
        bg.propose({}, review, self.index, self.client)
        self.assertEqual(review["operations"][0]["suggested"], {"wikidata": "Q3", "country": "IT"})

    def test_disagreeing_suggestion_keeps_the_place_queued(self):
        review = bg.new_changeset([{"op": "resolve_place", "id": "Fictopoli", "candidates": [],
                                    "suggested": {"wikidata": "Q9", "country": "IT"},
                                    "reasoning": "r", "confidence": "high"}])
        gaz = {}
        bg.propose(gaz, review, self.index, self.client)
        self.assertNotIn("Fictopoli", gaz)
        op = next(o for o in review["operations"] if o["id"] == "Fictopoli")
        self.assertEqual(op["suggested"]["wikidata"], "Q9")
        self.assertIn("the suggestion (Q9) disagrees with the item that passes every rule (Q1)", op["failed"])

    def test_agreeing_suggestion_lets_the_place_become_auto(self):
        review = bg.new_changeset([{"op": "resolve_place", "id": "Fictopoli", "candidates": [],
                                    "suggested": {"wikidata": "Q1", "country": "IT"}}])
        gaz = {}
        bg.propose(gaz, review, self.index, self.client)
        self.assertEqual(gaz["Fictopoli"]["status"], "auto")

    def test_network_failure_leaves_place_unprocessed(self):
        client = FakeClient(self.client.by_text, fail_on={"Altropoli"})
        gaz, review = {}, bg.new_changeset([])
        failed = bg.propose(gaz, review, self.index, client)
        self.assertEqual(failed, [("Altropoli", "boom")])
        self.assertIn("Fictopoli", gaz)
        self.assertNotIn("Altropoli", gaz)
        self.assertEqual(review["operations"], [])

    def test_forced_review_is_never_auto(self):
        gaz, review = {}, bg.new_changeset([])
        bg.propose(gaz, review, self.index, self.client, force_review={"Fictopoli": "the Latin names another Fictopoli"})
        self.assertNotIn("Fictopoli", gaz)
        op = next(o for o in review["operations"] if o["id"] == "Fictopoli")
        self.assertIn("forced review: the Latin names another Fictopoli", op["failed"])
        self.assertEqual(op["candidates"][0]["wikidata"], "Q1")

    def test_force_review_keys_are_places(self):
        self.assertTrue(set(bg.FORCE_REVIEW) <= set(bg.load_state(REPO)[2]))

    def test_ops_sorted_by_occurrences_then_la(self):
        index = index_of(Beta=["A Beta"], Alfa=["A Alfa"])
        index["Beta"]["occurrences"] = ["mr:0101-a", "mr:0102-b"]
        review = bg.new_changeset([])
        bg.propose({}, review, index, FakeClient({}))
        self.assertEqual([op["id"] for op in review["operations"]], ["Beta", "Alfa"])

    def test_gather_candidates_dedupes_across_variants(self):
        client = FakeClient({"Fictopoli": [cand("Q1")], "monastero di Fictiaco": [cand("Q5")],
                             "Fictiaco": [cand("Q5"), cand("Q1")]})
        got = bg.gather_candidates({"it": ["A Fictopoli", "Nel monastero di Fictiaco"]}, client)
        self.assertEqual([c["wikidata"] for c in got], ["Q1", "Q5"])


class ReportTest(unittest.TestCase):
    def test_report_sections(self):
        index = {"Fictópoli": {"it": ["A Fictopoli, nell’odierna Germania"], "occurrences": ["mr:0101-a"]},
                 "Altrópoli": {"it": ["A Altropoli"], "occurrences": ["mr:0102-b"]}}
        gaz = {"Fictópoli": {"wikidata": "Q1", "label": "Fictopolis", "country": "FR", "status": "reviewed",
                             "text_says": [{"country": "DE", "it": "A Fictopoli, nell’odierna Germania"}]}}
        ops = [{"op": "resolve_place", "id": "Altrópoli", "occurrences": ["mr:0102-b"], "failed": ["no candidates found"]}]
        md = bg.render_report(gaz, index, ops, not_processed=[("Gamma", "boom")])
        self.assertIn("| reviewed | 1 |", md)
        self.assertIn("1 awaiting review", md)
        self.assertIn("| Altrópoli | 1 | no candidates found |", md)
        self.assertIn("| Fictópoli | FR | DE |", md)
        self.assertNotIn("Preview", md)
        self.assertIn("Gamma", md)


def op(la, decision, candidates=(), suggested=None, edited=None):
    o = {"op": "resolve_place", "id": la, "la": la, "it": INDEX.get(la, {}).get("it", []),
         "candidates": [bg.published(c, []) for c in candidates], "decision": decision, "edited": edited}
    if suggested:
        o["suggested"] = suggested
    return o


class ApplyTest(unittest.TestCase):
    def setUp(self):
        self.c1 = cand("Q1", label="Fictopolis", country="FR")
        self.c2 = cand("Q2", label="Fictopolis Nova", country="DE")
        self.client = FakeClient({"x": [self.c1, self.c2, cand("Q7", label="Septima", country="IT")]})
        self.says = [{"country": "DE", "it": "A Fictopoli, nell’odierna Germania"}]

    def run_apply(self, *ops, gaz=None):
        gaz = {} if gaz is None else gaz
        review = bg.new_changeset([dict(o, decision=None, edited=None) for o in ops])
        n = bg.apply_decisions(gaz, review, bg.new_changeset(list(ops)), INDEX, self.client)
        return n, gaz, review

    def test_accept_uses_suggestion(self):
        n, gaz, review = self.run_apply(op("Fictópoli", "accept", [self.c2, self.c1],
                                           suggested={"wikidata": "Q1", "country": "FR"}))
        self.assertEqual(n, 1)
        self.assertEqual(gaz["Fictópoli"], {"wikidata": "Q1", "label": "Fictopolis", "country": "FR",
                                            "status": "reviewed", "text_says": self.says})
        self.assertEqual(review["operations"], [])

    def test_accept_without_suggestion_takes_top_candidate(self):
        _, gaz, _ = self.run_apply(op("Fictópoli", "accept", [self.c1, self.c2]))
        self.assertEqual(gaz["Fictópoli"]["wikidata"], "Q1")

    def test_edit_to_other_item_does_not_inherit_suggestion(self):
        _, gaz, _ = self.run_apply(op("Fictópoli", "edit", [self.c1, self.c2],
                                      suggested={"wikidata": "Q1", "country": "FR", "text_says": self.says},
                                      edited={"wikidata": "Q2"}))
        self.assertEqual(gaz["Fictópoli"], {"wikidata": "Q2", "label": "Fictopolis Nova", "country": "DE",
                                            "status": "reviewed"})

    def test_text_says_is_derived_not_taken_from_the_decision(self):
        _, gaz, _ = self.run_apply(op("Fictópoli", "edit", [self.c1, self.c2],
                                      suggested={"wikidata": "Q1", "country": "FR", "text_says": []},
                                      edited={"wikidata": "Q1", "country": "IT", "text_says": []}))
        self.assertEqual(gaz["Fictópoli"]["text_says"], self.says)

    def test_edit_to_item_not_in_candidates_is_fetched(self):
        _, gaz, _ = self.run_apply(op("Fictópoli", "edit", [self.c1], edited={"wikidata": "Q7", "country": "IT"}))
        self.assertEqual(gaz["Fictópoli"]["label"], "Septima")

    def test_decided_israel_stays_il(self):
        _, gaz, _ = self.run_apply(op("Altrópoli", "edit", [self.c1], edited={"wikidata": "Q1", "country": "IL"}))
        self.assertEqual(gaz["Altrópoli"]["country"], "IL")

    def test_edit_no_country(self):
        orient = cand("Q9", label="Orient", country=None, countries=[])
        _, gaz, _ = self.run_apply(op("Fictópoli", "edit", [orient], edited={"wikidata": "Q9", "no_country": True}))
        self.assertEqual(gaz["Fictópoli"], {"wikidata": "Q9", "label": "Orient", "country": None,
                                            "status": "reviewed"})

    def test_accept_a_suggestion_in_no_country(self):
        # The Orient, Western Oceania: the suggestion says no country, so the candidate's own P17 (NZ) is not taken.
        orient = cand("Q9", label="Orient", country="NZ")
        _, gaz, _ = self.run_apply(op("Fictópoli", "accept", [orient], suggested={"wikidata": "Q9", "no_country": True}))
        self.assertEqual(gaz["Fictópoli"], {"wikidata": "Q9", "label": "Orient", "country": None, "status": "reviewed"})
        # An edit to another item, or with a country, does not inherit it.
        _, gaz, _ = self.run_apply(op("Fictópoli", "edit", [orient, self.c1], suggested={"wikidata": "Q9", "no_country": True},
                                      edited={"wikidata": "Q1"}))
        self.assertEqual(gaz["Fictópoli"]["country"], "FR")

    def test_edit_several_countries(self):
        frisia = cand("Q9", label="Frisia", country=None, countries=["NL", "DE"])
        _, gaz, _ = self.run_apply(op("Fictópoli", "edit", [frisia], edited={"wikidata": "Q9", "countries": ["NL", "DE"]}))
        self.assertEqual(gaz["Fictópoli"], {"wikidata": "Q9", "label": "Frisia", "country": None,
                                            "countries": ["NL", "DE"], "status": "reviewed"})

    def test_several_countries_are_deduplicated_and_name_the_others(self):
        _, gaz, _ = self.run_apply(op("Fictópoli", "edit", [self.c1], edited={"wikidata": "Q1", "countries": ["IL", "PS", "IL"]}))
        self.assertEqual(gaz["Fictópoli"]["countries"], ["IL", "PS"])
        self.assertEqual(gaz["Fictópoli"]["text_says"], self.says)

    def test_countries_conflicts(self):
        for edited in ({"wikidata": "Q1", "countries": ["NL", "DE"], "country": "NL"},
                       {"wikidata": "Q1", "countries": ["NL", "DE"], "no_country": True},
                       {"wikidata": "Q1", "countries": ["NL"]}):
            with self.assertRaises(ValueError) as cm:
                self.run_apply(op("Fictópoli", "edit", [self.c1], edited=edited))
            self.assertIn("countries", str(cm.exception))

    def test_no_country_with_a_country_is_an_error(self):
        with self.assertRaises(ValueError) as cm:
            self.run_apply(op("Fictópoli", "edit", [self.c1], edited={"wikidata": "Q1", "country": "FR",
                                                                       "no_country": True}))
        self.assertIn("no_country", str(cm.exception))

    def test_reject_is_unresolved(self):
        _, gaz, _ = self.run_apply(op("Altrópoli", "reject", edited={"reason": "no item for the hill"}))
        self.assertEqual(gaz["Altrópoli"], {"wikidata": None, "status": "unresolved", "note": "no item for the hill"})

    def test_undecided_ops_stay(self):
        n, gaz, review = self.run_apply(op("Fictópoli", None, [self.c1]))
        self.assertEqual((n, gaz), (0, {}))
        self.assertEqual([o["id"] for o in review["operations"]], ["Fictópoli"])

    def test_all_errors_reported_and_nothing_written(self):
        gaz = {}
        ops = [op("Fictópoli", "accept", [cand("Q9", country=None, countries=["FR", "IT"])]),
               op("Altrópoli", "reject", edited={})]
        review = bg.new_changeset([dict(o, decision=None) for o in ops])
        with self.assertRaises(ValueError) as cm:
            bg.apply_decisions(gaz, review, bg.new_changeset(ops), INDEX, self.client)
        self.assertIn("needs a country", str(cm.exception))
        self.assertIn("needs a reason", str(cm.exception))
        self.assertEqual(gaz, {})
        self.assertEqual(len(review["operations"]), 2)

    def test_already_decided_and_unknown_place(self):
        gaz = {"Fictópoli": {"wikidata": "Q1", "label": "x", "country": "FR", "status": "auto"}}
        with self.assertRaises(ValueError) as cm:
            self.run_apply(op("Fictópoli", "accept", [self.c1]), op("Ignota", "accept", [self.c1]), gaz=gaz)
        self.assertIn("already decided", str(cm.exception))
        self.assertIn("not a place", str(cm.exception))

    def test_unknown_qid(self):
        with self.assertRaises(ValueError) as cm:
            self.run_apply(op("Fictópoli", "edit", [self.c1], edited={"wikidata": "Q404"}))
        self.assertIn("no such item", str(cm.exception))


class VerifySuggestionsTest(unittest.TestCase):
    def setUp(self):
        self.client = FakeClient({"x": [cand("Q1", it=["Fictopoli"], country="FR"),
                                        cand("Q7", label="Septima", country="IT")]})

    def test_missing_suggested_item_added_to_candidates(self):
        review = bg.new_changeset([op("Fictópoli", None, [cand("Q1", country="FR")],
                                      suggested={"wikidata": "Q7", "country": "IT"})])
        review["operations"][0]["confidence"] = "medium"
        errors, warnings = bg.verify_suggestions(review, INDEX, self.client)
        self.assertEqual((errors, warnings), ([], []))
        self.assertEqual([c["wikidata"] for c in review["operations"][0]["candidates"]], ["Q1", "Q7"])

    def test_errors_and_warnings(self):
        review = bg.new_changeset([
            op("Fictópoli", None, suggested={"wikidata": "Q404", "country": "FR"}),
            op("Altrópoli", None, suggested={"wikidata": "Q1", "country": "XX"}),
        ])
        review["operations"].append(op("Fictópoli", None, suggested={
            "wikidata": "Q1", "country": "DE", "text_says": [{"country": "DE", "it": "nope"}]}))
        for o in review["operations"]:
            o["confidence"] = "sure"
        errors, warnings = bg.verify_suggestions(review, INDEX, self.client)
        text = "\n".join(errors)
        for word in ("no such item", "not an ISO", "confidence"):
            self.assertIn(word, text)
        self.assertTrue(any("differs from the item's country FR" in w for w in warnings))

    def test_suggestion_in_several_countries(self):
        ok = op("Fictópoli", None, [cand("Q1", country="FR")], suggested={"wikidata": "Q1", "countries": ["IL", "PS"]})
        bad = op("Fictópoli", None, [cand("Q1", country="FR")], suggested={"wikidata": "Q1", "countries": ["IL"]})
        nested = op("Fictópoli", None, [cand("Q1", country="FR")], suggested={"wikidata": "Q1", "countries": [["IL"], "PS"]})
        for o, expected in ((ok, []), (bad, ["countries"]), (nested, ["countries"])):
            o["confidence"] = "medium"
            errors, _ = bg.verify_suggestions(bg.new_changeset([o]), INDEX, self.client)
            self.assertEqual([w for w in expected if not any(w in e for e in errors)], [], errors)
            self.assertEqual(bool(errors), bool(expected), errors)

    def test_suggestion_in_no_country(self):
        ok = op("Fictópoli", None, [cand("Q1", country="FR")], suggested={"wikidata": "Q1", "no_country": True})
        both = op("Fictópoli", None, [cand("Q1", country="FR")], suggested={"wikidata": "Q1", "no_country": True, "country": "FR"})
        loose = op("Fictópoli", None, [cand("Q1", country="FR")], suggested={"wikidata": "Q1", "no_country": "yes"})
        for o, bad in ((ok, False), (both, True), (loose, True)):
            o["confidence"] = "medium"
            errors, warnings = bg.verify_suggestions(bg.new_changeset([o]), INDEX, self.client)
            self.assertEqual(bool(errors), bad, errors)
            if not bad:
                self.assertEqual(warnings, [])
            else:
                self.assertTrue(any("no_country" in e for e in errors), errors)




class RedecideTest(unittest.TestCase):
    """A decided place can be queued again (redecide): its entry stays live until the card is decided."""
    def setUp(self):
        self.client = FakeClient({"x": [cand("Q1", label="Fictopolis", country="FR"), cand("Q2", label="Catacomb", country="DE")]})
        self.live = {"wikidata": "Q1", "label": "Fictopolis", "country": "DE", "status": "auto"}

    def card(self, redecide=True):
        o = op("Fictópoli", None, [cand("Q2", label="Catacomb", country="DE")], suggested={"wikidata": "Q2", "country": "DE"})
        o["confidence"] = "high"
        if redecide:
            o["redecide"] = True
        return o

    def test_a_redecide_card_may_sit_beside_its_live_entry(self):
        self.assertEqual(bg.validate({"Fictópoli": self.live}, INDEX, [self.card()]), [])
        self.assertTrue(any("also queued" in e for e in bg.validate({"Fictópoli": self.live}, INDEX, [self.card(False)])))
        self.assertTrue(any("redecide" in e for e in bg.validate({}, INDEX, [self.card()])))

    def test_deciding_a_redecide_card_replaces_the_live_entry(self):
        gaz = {"Fictópoli": dict(self.live)}
        review = bg.new_changeset([self.card()])
        decided = bg.new_changeset([dict(self.card(), decision="accept")])
        self.assertEqual(bg.apply_decisions(gaz, review, decided, INDEX, self.client), 1)
        self.assertEqual((gaz["Fictópoli"]["wikidata"], gaz["Fictópoli"]["status"]), ("Q2", "reviewed"))
        self.assertEqual(review["operations"], [])

    def test_the_flag_counts_only_on_the_queued_card(self):
        # An exported decision cannot claim redecide for a place the queue does not re-open.
        gaz = {"Fictópoli": dict(self.live)}
        review = bg.new_changeset([])
        with self.assertRaises(ValueError) as cm:
            bg.apply_decisions(gaz, review, bg.new_changeset([dict(self.card(), decision="accept")]), INDEX, self.client)
        self.assertIn("already decided", str(cm.exception))


class QueuedCandidateShapeTest(unittest.TestCase):
    """The review page renders every candidate's evidence: a candidate in the raw client shape broke it."""
    def test_a_candidate_without_the_published_keys_fails_validation(self):
        published = bg.published({k: None for k in bg.PUBLISHED_KEYS}, [])
        raw = {k: None for k in bg.PUBLISHED_KEYS} | {"admin_qids": []}
        for c, bad in ((published, False), (raw, True)):
            errors = bg.validate({}, INDEX, [{"id": "Fictópoli", "candidates": [c]}])
            self.assertEqual(bool(errors), bad, errors)
        self.assertIn("evidence", bg.validate({}, INDEX, [{"id": "Fictópoli", "candidates": [raw]}])[0])


class CommittedGazetteerTest(unittest.TestCase):
    def test_committed_files_validate(self):
        if not (REPO / "data" / "gazetteer.json").exists():
            self.skipTest("no data/gazetteer.json yet")
        gazetteer, review, index = bg.load_state(REPO)
        self.assertEqual(bg.validate(gazetteer, index, review["operations"]), [])
        self.assertEqual(set(gazetteer) | {op["id"] for op in review["operations"]}, set(index))


class PruneNonPlacesTest(unittest.TestCase):
    """Candidates that are neither a place type nor located (films, songs,
    people, surnames, schools named after a city) are not offered for review."""

    def test_evaluate_does_not_publish_non_places_without_coordinates(self):
        film = cand("Q2", it=["Fictopoli"], place=False)
        university = dict(cand("Q3", it=["Fictopoli"], place=False), coords=[45.0, 9.0])
        r = bg.evaluate("Fictópoli", item("A Fictopoli"), [cand("Q1", it=["Fictopoli"]), film, university],
                        regions)
        self.assertEqual({c["wikidata"] for c in r["candidates"]}, {"Q1", "Q3"})

    def test_non_places_do_not_use_up_the_candidate_slots(self):
        junk = [cand(f"Q{i}", it=["Fictopoli"], place=False) for i in range(20)]
        r = bg.evaluate("Fictópoli", item("A Fictopoli"), junk + [cand("Q99", it=["Altro"])], regions)
        self.assertEqual([c["wikidata"] for c in r["candidates"]], ["Q99"])

    def test_diagnosis_still_sees_pruned_candidates(self):
        r = bg.evaluate("Fictópoli", item("A Fictopoli"), [cand("Q2", it=["Fictopoli"], place=False)], regions)
        self.assertEqual(r["candidates"], [])
        self.assertIn("type: the item is not a place", r["failed"])

    def test_propose_keeps_the_suggested_candidate_even_if_not_a_place(self):
        province = cand("Q9", it=["Altropoli"], place=False)
        client = FakeClient({"Altropoli": [cand("Q2", it=["Altropoli"]), province]})
        index = index_of(Altropoli=["A Altropoli"])
        review = bg.new_changeset([dict(op("Altropoli", None, [province]),
                                        suggested={"wikidata": "Q9", "country": "IT"})])
        bg.propose({}, review, index, client)
        [o] = review["operations"]
        self.assertIn("Q9", [c["wikidata"] for c in o["candidates"]])

    def test_prune_queue_keeps_places_located_items_and_the_suggestion(self):
        place = bg.published(cand("Q1"), ["it", "type"])
        located = dict(bg.published(cand("Q3", place=False), ["it"]), coords=[45.0, 9.0])
        film = bg.published(cand("Q2", place=False), ["it"])
        province = bg.published(cand("Q9", place=False), [])
        review = bg.new_changeset([
            dict(op("Fictópoli", None), candidates=[place, film, located]),
            dict(op("Altrópoli", None), candidates=[province, film], suggested={"wikidata": "Q9", "country": "IT"}),
        ])
        self.assertEqual(bg.prune_queue(review), 2)
        self.assertEqual([[c["wikidata"] for c in o["candidates"]] for o in review["operations"]],
                         [["Q1", "Q3"], ["Q9"]])


class SuggestionEvidenceTest(unittest.TestCase):
    """verify-suggestions evaluates the suggested item instead of publishing it
    with no evidence, so the reviewer sees why it is (or is not) plausible."""

    def setUp(self):
        self.client = FakeClient({"x": [cand("Q7", it=["Fictopoli"], la=["Fictopolis"], country="DE")]})

    def suggested_op(self, candidates):
        o = op("Fictópoli", None, suggested={"wikidata": "Q7", "country": "DE"})
        o["candidates"], o["confidence"] = candidates, "high"
        return o

    def evidence(self, review):
        [c] = [c for c in review["operations"][0]["candidates"] if c["wikidata"] == "Q7"]
        return c["evidence"]

    def test_appended_suggestion_is_evaluated(self):
        review = bg.new_changeset([self.suggested_op([])])
        self.assertEqual(bg.verify_suggestions(review, INDEX, self.client), ([], []))
        self.assertEqual(self.evidence(review), ["it", "la", "country", "type"])

    def test_suggestion_with_empty_evidence_is_backfilled_in_place(self):
        other = bg.published(cand("Q1"), ["type"])
        stale = bg.published(cand("Q7", country="DE"), [])
        review = bg.new_changeset([self.suggested_op([other, stale])])
        bg.verify_suggestions(review, INDEX, self.client)
        self.assertEqual([c["wikidata"] for c in review["operations"][0]["candidates"]], ["Q1", "Q7"])
        self.assertEqual(self.evidence(review), ["it", "la", "country", "type"])

    def test_suggestion_with_evidence_is_left_alone(self):
        kept = bg.published(cand("Q7", country="DE"), ["type"])
        review = bg.new_changeset([self.suggested_op([kept])])
        bg.verify_suggestions(review, INDEX, self.client)
        self.assertEqual(self.evidence(review), ["type"])


class PlaceVariantsTest(unittest.TestCase):
    GAZ = {"Fictópoli seu Fíctia": {"wikidata": "Q1", "label": "Fictopolis", "country": "IT", "status": "reviewed"}}

    def test_names_of_a_decided_place_pass(self):
        self.assertEqual(bg.validate_variants({"$comment": "", "Q1": ["Fictopolis", "Fictia"]}, self.GAZ), [])

    def test_bad_entries_are_refused(self):
        errors = bg.validate_variants({
            "Q2": ["A", "B"],            # no such place
            "Q1": ["Fictopolis"],        # one name
        }, self.GAZ)
        self.assertEqual(len(errors), 2)
        self.assertEqual(len(bg.validate_variants({"Q1": ["Fictópolis", "Fictopolis"]}, self.GAZ)), 1)
        self.assertEqual(len(bg.validate_variants({"Q1": ["Fictopolis", " "]}, self.GAZ)), 1)

    def test_the_repository_file_is_valid(self):
        gazetteer = json.loads((REPO / "data" / "gazetteer.json").read_text(encoding="utf-8"))["places"]
        variants = json.loads((REPO / "data" / "places_variants_curated.json").read_text(encoding="utf-8"))
        self.assertEqual(bg.validate_variants(variants, gazetteer), [])


class DecideJevTest(unittest.TestCase):
    def setUp(self):
        self.c1 = cand("Q1", label="Fictopolis", country="FR")
        self.c2 = cand("Q2", label="Fictopolis Nova", country="DE")
        self.frisia = cand("Q3", label="Frisia", country=None, countries=["NL", "DE"])
        self.client = FakeClient({"x": [self.c1, self.c2, self.frisia]})

    def card(self, la="Fictópoli", pick="Q2", p=0.96, decision=None, prefilled=None, candidates=None,
             country="DE", jev_decision="edit", suggested=None):
        o = op(la, decision, candidates if candidates is not None else [self.c1, self.c2], suggested=suggested)
        o["jev"] = {"kind": "place", "probability": p, "confidence": p, "model": "m", "decision": jev_decision,
                    "wikidata": pick, **({"country": country} if country else {})}
        if prefilled:
            o["prefilled"] = prefilled
        return o

    def decide(self, *ops, threshold=0.95):
        gaz, review = {}, bg.new_changeset(list(ops))
        counts = bg.decide_jev(gaz, review, INDEX, self.client, threshold)
        return counts, gaz, review

    def test_decide_at_threshold(self):
        counts, gaz, review = self.decide(self.card(), self.card("Altrópoli", p=0.94))
        self.assertEqual(gaz["Fictópoli"], {"wikidata": "Q2", "label": "Fictopolis Nova", "country": "DE",
                                            "status": "jev"})
        self.assertEqual([o["id"] for o in review["operations"]], ["Altrópoli"])
        self.assertEqual(counts["decided"], 1)

    def test_decide_skips_curator_decisions(self):
        _, gaz, review = self.decide(self.card(decision="accept"))
        self.assertEqual(gaz, {})
        self.assertEqual(len(review["operations"]), 1)

    def test_decide_replaces_a_prefill(self):
        _, gaz, _ = self.decide(self.card(decision="accept", prefilled="jev"))
        self.assertEqual(gaz["Fictópoli"]["status"], "jev")

    def test_decide_with_candidate_countries(self):
        _, gaz, _ = self.decide(self.card(pick="Q3", country=None, candidates=[self.c1, self.frisia]))
        self.assertEqual(gaz["Fictópoli"], {"wikidata": "Q3", "label": "Frisia", "country": None,
                                            "countries": ["NL", "DE"], "status": "jev"})

    def test_decide_with_suggested_countries(self):
        _, gaz, _ = self.decide(self.card(pick="Q1", country=None, jev_decision="accept",
                                          suggested={"wikidata": "Q1", "countries": ["FR", "BE"]}))
        self.assertEqual(gaz["Fictópoli"]["countries"], ["FR", "BE"])

    def test_decide_with_the_suggested_country(self):
        _, gaz, _ = self.decide(self.card(pick="Q1", country=None, jev_decision="accept",
                                          suggested={"wikidata": "Q1", "country": "BE"}))
        self.assertEqual((gaz["Fictópoli"]["country"], gaz["Fictópoli"]["status"]), ("BE", "jev"))

    def test_decide_with_a_repeated_candidate_country(self):
        dup = cand("Q5", label="Nederlanders", country=None, countries=["NL", "NL"])
        _, gaz, _ = self.decide(self.card(pick="Q5", country=None, candidates=[dup]))
        self.assertEqual(gaz["Fictópoli"]["country"], "NL")
        self.assertNotIn("countries", gaz["Fictópoli"])

    def test_decide_ignores_a_country_without_an_iso_code(self):
        thebaid = cand("Q6", label="Thebaid", country=None, countries=["Q11768"])
        _, gaz, review = self.decide(self.card(pick="Q6", country=None, candidates=[thebaid]))
        self.assertEqual(gaz, {})
        self.assertEqual(len(review["operations"]), 1)

    def test_decide_falls_back_from_a_withdrawn_country(self):
        sark = cand("Q7", label="Sark", country="CQ", countries=["GG"])
        _, gaz, _ = self.decide(self.card(pick="Q7", country="CQ", candidates=[sark]))
        self.assertEqual(gaz["Fictópoli"]["country"], "GG")

    def test_decide_needs_a_candidate(self):
        _, gaz, _ = self.decide(self.card(pick="Q9"))
        self.assertEqual(gaz, {})

    def test_decide_never_rejects(self):
        o = self.card()
        o["jev"] = {"kind": "people", "probability": 0.99, "confidence": 0.99, "model": "m",
                    "decision": "reject", "reason": "Jev: a nationality or people, not a place"}
        _, gaz, _ = self.decide(o)
        self.assertEqual(gaz, {})

    def test_decide_leaves_an_invalid_entry_queued(self):
        bad = self.card("Altrópoli")
        bad["candidates"][1]["label"] = ""  # an entry without a label does not validate
        counts, gaz, review = self.decide(self.card(), bad)
        self.assertEqual(list(gaz), ["Fictópoli"])
        self.assertEqual([o["id"] for o in review["operations"]], ["Altrópoli"])
        self.assertEqual(counts["invalid"], ["Altrópoli"])

    def test_jev_status_validates(self):
        gaz = {"Fictópoli": {"wikidata": "Q3", "label": "Frisia", "country": None, "countries": ["NL", "DE"],
                             "status": "jev"},
               "Altrópoli": {"wikidata": "Q4", "label": "Orient", "country": None, "status": "jev"}}
        self.assertEqual(bg.validate(gaz, INDEX), [])


class AcceptCountryFromCandidateCountriesTest(unittest.TestCase):
    def test_accept_takes_the_one_iso_code_of_the_candidates_countries(self):
        babylon = cand("Q5684", label="Babylon", country=None, countries=["Q1747689", "IQ"])
        client = FakeClient({"x": [babylon]})
        gaz, review = {}, bg.new_changeset([dict(op("Fictópoli", None, [babylon]))])
        n = bg.apply_decisions(gaz, review, bg.new_changeset([op("Fictópoli", "accept", [babylon])]), INDEX, client)
        self.assertEqual((n, gaz["Fictópoli"]["country"]), (1, "IQ"))


class PlacesItTest(unittest.TestCase):
    """The places printed only in the Italian, resolved by hand in places_it (#310)."""
    PLACES = {"mr:0101-a": [{"role": "birth", "la": "Fictópoli", "source": "curated"},
                            {"role": "death", "it": "A Fittocastro", "source": "curated"}]}
    ENTRY = {"wikidata": "Q7", "label": "Fittocastro", "country": "IT", "status": "reviewed"}

    def test_not_in_the_latin_index(self):
        self.assertEqual(list(bg.place_index(self.PLACES)), ["Fictópoli"])

    def test_valid(self):
        self.assertEqual(bg.validate_places_it({"A Fittocastro": self.ENTRY}, self.PLACES), [])
        self.assertEqual(bg.validate_places_it({"A Fittocastro@mr:0101-a": self.ENTRY}, self.PLACES), [])

    def test_a_scope_without_a_eulogy_is_stray(self):
        both = {"A Fittocastro": self.ENTRY, "A Fittocastro@": self.ENTRY}
        self.assertTrue(any("'A Fittocastro@'" in e for e in bg.validate_places_it(both, self.PLACES)))

    def test_missing_stray_and_unreviewed(self):
        self.assertTrue(any("has no entry" in e for e in bg.validate_places_it({}, self.PLACES)))
        stray = {"A Fittocastro": self.ENTRY, "A Altrove": self.ENTRY}
        self.assertTrue(any("'A Altrove'" in e for e in bg.validate_places_it(stray, self.PLACES)))
        auto = {"A Fittocastro": dict(self.ENTRY, status="auto")}
        self.assertTrue(any("by hand" in e for e in bg.validate_places_it(auto, self.PLACES)))
        no_qid = {"A Fittocastro": dict(self.ENTRY, wikidata=None)}
        self.assertTrue(any("QID" in e for e in bg.validate_places_it(no_qid, self.PLACES)))

    def test_the_entry_rules_of_the_latin_places_apply(self):
        no_label = {"A Fittocastro": {k: v for k, v in self.ENTRY.items() if k != "label"}}
        self.assertTrue(any("missing label" in e for e in bg.validate_places_it(no_label, self.PLACES)))
        bad_country = {"A Fittocastro": dict(self.ENTRY, country="XX")}
        self.assertTrue(any("ISO 3166-1" in e for e in bg.validate_places_it(bad_country, self.PLACES)))
        unresolved = {"A Fittocastro": {"wikidata": "Q7", "status": "unresolved"}}
        errors = bg.validate_places_it(unresolved, self.PLACES)
        self.assertTrue(any("wikidata null" in e for e in errors) and any("note" in e for e in errors))
        ok = {"A Fittocastro": {"wikidata": None, "status": "unresolved", "note": "not identified"}}
        self.assertEqual(bg.validate_places_it(ok, self.PLACES), [])
        self.assertTrue(all("places_it" in e for e in bg.validate_places_it(no_label, self.PLACES)))

    def test_countries_need_a_null_country(self):
        no_country = {"A Fittocastro": {"wikidata": "Q7", "label": "F", "countries": ["NL", "DE"], "status": "reviewed"}}
        self.assertTrue(any("country null" in e for e in bg.validate_places_it(no_country, self.PLACES)))
        ok = {"A Fittocastro": dict(no_country["A Fittocastro"], country=None)}
        self.assertEqual(bg.validate_places_it(ok, self.PLACES), [])

    def test_rendered_after_places(self):
        out = json.loads(bg.render_json({}, {"A Fittocastro": self.ENTRY}))
        self.assertEqual(list(out), ["$comment", "statuses", "places", "places_it"])
        self.assertNotIn("places_it", json.loads(bg.render_json({})))
