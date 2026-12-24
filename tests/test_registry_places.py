import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import registry_places as rp  # noqa: E402

GAZ = {
    "Fictópoli": {"wikidata": "Q1", "label": "Fictopolis", "country": "FR", "status": "auto"},
    "Altrópoli": {"wikidata": "Q2", "label": "Altropolis", "country": "DE", "status": "reviewed",
                  "text_says": [{"country": "AT", "it": "A Altropoli, nell’odierna Austria"}]},
    "Hierosólymæ": {"wikidata": "Q1218", "label": "Jerusalem", "country": "PS", "status": "reviewed"},
    "Nullópoli": {"wikidata": None, "status": "unresolved", "note": "n"},
    "Oriénte": {"wikidata": "Q205653", "label": "Orient", "country": None, "status": "reviewed"},
    "Frísia": {"wikidata": "Q165111", "label": "Frisia", "country": None, "countries": ["NL", "DE"],
               "status": "reviewed"},
}


def entry(mr_id, country, *places, **extra):
    e = {"id": mr_id, "month": 1, "day": 1, "entry": 1, "asterisk": False, "country": country}
    if places:
        e["places"] = [dict(p) for p in places]
    return e | extra


def lead(la, it=None, role="death"):
    p = {"role": role, "la": la, "source": "lead"}
    return p | ({"it": it} if it else {})


class ApplyTest(unittest.TestCase):
    def test_per_eulogy_key_wins(self):
        gaz = dict(GAZ, **{"Fictópoli@mr:0102-b": {"wikidata": "Q9", "label": "Other", "country": "DE",
                                                  "status": "reviewed"}})
        out = rp.apply([entry("mr:0101-a", "IT", lead("Fictópoli")), entry("mr:0102-b", "IT", lead("Fictópoli"))],
                       gaz, {})
        self.assertEqual([(e["places"][0]["wikidata"], e["country"]) for e in out], [("Q1", "FR"), ("Q9", "DE")])

    def test_resolved_lead_sets_country_and_fields(self):
        out = rp.apply([entry("mr:0101-a", "IT", lead("Fictópoli", "A Fictopoli"))], GAZ, {})
        self.assertEqual(out[0]["country"], "FR")
        self.assertEqual(out[0]["places"][0], {"role": "death", "la": "Fictópoli", "it": "A Fictopoli",
                                               "source": "lead", "wikidata": "Q1", "label": "Fictopolis",
                                               "country": "FR"})

    def test_text_says_filtered_by_it(self):
        out = rp.apply([entry("mr:0101-a", "DE", lead("Altrópoli", "A Altropoli, nell’odierna Austria")),
                        entry("mr:0102-b", "DE", lead("Altrópoli", "Ad Altropoli"))], GAZ, {})
        self.assertEqual(out[0]["places"][0]["text_says"], [{"country": "AT", "it": "A Altropoli, nell’odierna Austria"}])
        self.assertNotIn("text_says", out[1]["places"][0])

    def test_queued_lead_falls_back_to_curated_and_gets_no_fields(self):
        out = rp.apply([entry("mr:0101-a", "IT", lead("Ignótia", "A Ignozia"))], GAZ, {"mr:0101-a": "ES"})
        self.assertEqual(out[0]["country"], "ES")
        self.assertEqual(out[0]["places"][0], lead("Ignótia", "A Ignozia"))

    def test_lead_in_no_country_takes_the_curated_country(self):
        out = rp.apply([entry("mr:0101-a", "IT", lead("Oriénte")), entry("mr:0102-b", "IT", lead("Oriénte"))],
                       GAZ, {"mr:0101-a": "SY", "mr:0102-b": None})
        self.assertEqual([e["country"] for e in out], ["SY", None])
        self.assertEqual(out[0]["places"][0]["wikidata"], "Q205653")
        self.assertIsNone(out[0]["places"][0]["country"])

    def test_place_in_several_countries_keeps_them_and_the_eulogy_takes_the_curated_one(self):
        out = rp.apply([entry("mr:0101-a", "IT", lead("Frísia"))], GAZ, {"mr:0101-a": "NL"})
        self.assertEqual(out[0]["country"], "NL")
        self.assertEqual({k: out[0]["places"][0][k] for k in ("wikidata", "country", "countries")},
                         {"wikidata": "Q165111", "country": None, "countries": ["NL", "DE"]})
        self.assertRegex("\n".join(rp.validate([entry("mr:0101-a", "IT", lead("Frísia"))], GAZ, {})),
                         r"no single country")

    def test_unresolved_place_gets_no_fields(self):
        out = rp.apply([entry("mr:0101-a", "IT", lead("Nullópoli"))], GAZ, {"mr:0101-a": "IT"})
        self.assertEqual(out[0]["places"][0], lead("Nullópoli"))

    def test_no_lead_uses_curated_value_note_and_null(self):
        curated_place = {"role": "cult", "la": "Fictópoli", "source": "curated"}
        out = rp.apply([entry("mr:0101-a", "IT", curated_place), entry("mr:0102-b", None),
                        entry("mr:0103-c", "IT")],
                       GAZ, {"mr:0101-a": "IT", "mr:0102-b": None, "mr:0103-c": {"country": "DE", "note": "died at Köln"}})
        self.assertEqual([e["country"] for e in out], ["IT", None, "DE"])
        self.assertEqual(out[0]["places"][0]["wikidata"], "Q1")  # curated (body) places get fields too

    def test_israel_stays_il_on_both_paths(self):
        gaz = GAZ | {"Lyddæ": {"wikidata": "Q207540", "label": "Lod", "country": "IL", "status": "reviewed"}}
        out = rp.apply([entry("mr:0101-a", "IL", lead("Lyddæ")), entry("mr:0102-b", "IL")], gaz, {"mr:0102-b": "IL"})
        self.assertEqual([e["country"] for e in out], ["IL", "IL"])
        self.assertEqual(out[0]["places"][0]["country"], "IL")

    def test_deprecated_untouched(self):
        dep = entry("mr:0101-z", "IL", deprecated=True, attested_in="x")
        out = rp.apply([dep], GAZ, {})
        self.assertEqual(out, [dep])

    def test_idempotent(self):
        entries = [entry("mr:0101-a", "IT", lead("Altrópoli", "A Altropoli, nell’odierna Austria"))]
        once = rp.apply(entries, GAZ, {})
        self.assertEqual(rp.apply(once, GAZ, {}), once)

    def test_key_order_of_place_items(self):
        out = rp.apply([entry("mr:0101-a", "IT", lead("Altrópoli", "A Altropoli, nell’odierna Austria"))], GAZ, {})
        self.assertEqual(list(out[0]["places"][0]),
                         ["role", "la", "source", "it", "wikidata", "label", "country", "text_says"])

    def test_input_not_mutated(self):
        entries = [entry("mr:0101-a", "IT", lead("Fictópoli"))]
        rp.apply(entries, GAZ, {})
        self.assertEqual(entries[0]["country"], "IT")
        self.assertNotIn("wikidata", entries[0]["places"][0])


class ValidateTest(unittest.TestCase):
    def errors(self, entries, curated):
        return "\n".join(rp.validate(entries, GAZ, curated))

    def test_resolved_lead_in_curated_file(self):
        self.assertRegex(self.errors([entry("mr:0101-a", "FR", lead("Fictópoli"))], {"mr:0101-a": "FR"}),
                         r"mr:0101-a: .*resolved.*remove it from data/countries_curated\.json")

    def test_lead_in_no_country_needs_a_curated_value(self):
        self.assertRegex(self.errors([entry("mr:0101-a", "IT", lead("Oriénte"))], {}),
                         r"mr:0101-a: .*no single country.*add its country to data/countries_curated\.json")

    def test_missing_curated_value(self):
        self.assertRegex(self.errors([entry("mr:0101-a", "IT")], {}),
                         r"mr:0101-a: .*add .*data/countries_curated\.json")

    def test_unknown_and_deprecated_ids(self):
        dep = entry("mr:0101-z", "IT", deprecated=True)
        msg = self.errors([dep], {"mr:0101-z": "IT", "mr:0909-nemo": "IT"})
        self.assertIn("mr:0101-z: in data/countries_curated.json but deprecated", msg)
        self.assertIn("mr:0909-nemo: in data/countries_curated.json but unknown", msg)

    def test_bad_values(self):
        msg = self.errors([entry("mr:0101-a", None), entry("mr:0102-b", None), entry("mr:0103-c", None)],
                          {"mr:0101-a": "XX", "mr:0102-b": {"country": "IT", "nota": "x"}, "mr:0103-c": 7})
        self.assertIn("mr:0101-a: 'XX' is not an ISO 3166-1 alpha-2 code", msg)
        self.assertIn("mr:0102-b: unexpected keys", msg)
        self.assertIn("mr:0103-c: a value is a code, null or {country, note}", msg)

    def test_malformed_objects_are_errors_not_tracebacks(self):
        ids = ["mr:0101-a", "mr:0102-b", "mr:0103-c"]
        msg = self.errors([entry(i, None) for i in ids],
                          {"mr:0101-a": {"note": "no country"}, "mr:0102-b": {"country": ["IT"]},
                           "mr:0103-c": {"country": 5, "note": "x"}})
        self.assertIn("mr:0101-a: an object needs a country (a code or null)", msg)
        self.assertIn("mr:0102-b: a value is a code, null or {country, note}", msg)
        self.assertIn("mr:0103-c: a value is a code, null or {country, note}", msg)

    def test_apply_raises_on_errors(self):
        with self.assertRaisesRegex(ValueError, "mr:0101-a"):
            rp.apply([entry("mr:0101-a", "IT")], GAZ, {})



ROOT = Path(__file__).resolve().parent.parent


class CommittedDataTest(unittest.TestCase):
    def test_committed_registry_is_current(self):
        self.assertEqual(rp.main(["--check", str(ROOT)]), 0)


class CheckTest(unittest.TestCase):
    def test_check_reports_a_stale_country(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for rel in ("data/martyrology_ids.json", "data/gazetteer.json", "data/countries_curated.json",
                        "data/places.json"):
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(ROOT / rel, root / rel)
            shutil.copytree(ROOT / "registry", root / "registry")
            reg = json.loads((root / "data/martyrology_ids.json").read_text(encoding="utf-8"))
            e = next(x for x in reg["entries"] if x["id"] == "mr:0101-basilius-magnus")
            e["country"] = "GR"
            (root / "data/martyrology_ids.json").write_text(
                json.dumps(reg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            self.assertEqual(rp.main(["--check", str(root)]), 1)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(rp.main([str(root)]), 0)
            self.assertEqual(rp.main(["--check", str(root)]), 0)

    def test_places_come_from_places_json(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for rel in ("data/martyrology_ids.json", "data/gazetteer.json", "data/countries_curated.json",
                        "data/places.json"):
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(ROOT / rel, root / rel)
            shutil.copytree(ROOT / "registry", root / "registry")
            places = json.loads((root / "data/places.json").read_text(encoding="utf-8"))
            places["places"]["mr:0101-basilius-magnus"].append({"role": "birth", "la": "Cæsaréæ", "source": "curated"})
            (root / "data/places.json").write_text(json.dumps(places, ensure_ascii=False, indent=2) + "\n",
                                                   encoding="utf-8")
            self.assertEqual(rp.main(["--check", str(root)]), 1)
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(rp.main([str(root)]), 0)
            reg = json.loads((root / "data/martyrology_ids.json").read_text(encoding="utf-8"))
            e = next(x for x in reg["entries"] if x["id"] == "mr:0101-basilius-magnus")
            self.assertEqual(e["places"][-1]["la"], "Cæsaréæ")


class ItalianOnlyTest(unittest.TestCase):
    """A place printed only in the Italian resolves through the gazetteer's places_it (#310)."""
    ITEM = {"role": "death", "it": "A Fittocastro", "source": "curated"}
    PLACES_IT = {"A Fittocastro": {"wikidata": "Q7", "label": "Fittocastro", "country": "IT", "status": "reviewed"}}

    def test_resolved_from_places_it(self):
        out = rp.apply([entry("mr:0101-a", "IT", lead("Fictópoli"), self.ITEM)], GAZ, {}, self.PLACES_IT)
        self.assertEqual(out[0]["places"][1], self.ITEM | {"wikidata": "Q7", "label": "Fittocastro", "country": "IT"})
        self.assertEqual(out[0]["country"], "FR")  # the opening place still decides the country

    def test_a_per_eulogy_override_beside_the_global_entry(self):
        both = dict(self.PLACES_IT, **{"A Fittocastro@mr:0101-a": dict(self.PLACES_IT["A Fittocastro"], wikidata="Q8")})
        out = rp.apply([entry("mr:0101-a", "IT", lead("Fictópoli"), self.ITEM)], GAZ, {}, both)
        self.assertEqual(out[0]["places"][1]["wikidata"], "Q8")
        stray = dict(self.PLACES_IT, **{"A Fittocastro@mr:0102-b": self.PLACES_IT["A Fittocastro"]})
        with self.assertRaisesRegex(ValueError, "mr:0102-b"):
            rp.apply([entry("mr:0101-a", "IT", lead("Fictópoli"), self.ITEM)], GAZ, {}, stray)

    def test_a_scope_without_a_eulogy_is_stray(self):
        both = dict(self.PLACES_IT, **{"A Fittocastro@": self.PLACES_IT["A Fittocastro"]})
        with self.assertRaisesRegex(ValueError, "'A Fittocastro@'"):
            rp.apply([entry("mr:0101-a", "IT", lead("Fictópoli"), self.ITEM)], GAZ, {}, both)

    def test_missing_and_stray_entries_are_errors(self):
        with self.assertRaisesRegex(ValueError, "no entry in places_it"):
            rp.apply([entry("mr:0101-a", "IT", lead("Fictópoli"), self.ITEM)], GAZ, {}, {})
        with self.assertRaisesRegex(ValueError, "no Italian-only place"):
            rp.apply([entry("mr:0101-a", "IT", lead("Fictópoli"))], GAZ, {}, self.PLACES_IT)


if __name__ == "__main__":
    unittest.main()
