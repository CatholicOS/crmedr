import json
import sys
import tempfile
import unittest
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import wikidata as wd  # noqa: E402
import person_details as pd  # noqa: E402


def claim(time, precision=9, rank="normal", circa=False):
    c = {"rank": rank, "mainsnak": {"datavalue": {"value": {"time": time, "precision": precision}}}}
    if circa:
        c["qualifiers"] = {"P1480": [{"datavalue": {"value": {"id": "Q5727902"}}}]}
    return c


def life(time, precision=9, circa=False):
    return wd.life_date({"P569": [claim(time, precision, circa=circa)]}, "P569")


class LifeDateTest(unittest.TestCase):
    def test_a_day_or_a_year_is_a_year(self):
        self.assertEqual(life("+1597-02-05T00:00:00Z", 11), {"year": 1597, "precision": "year", "circa": False})
        self.assertEqual(life("+0329-00-00T00:00:00Z"), {"year": 329, "precision": "year", "circa": False})

    def test_decade_and_century(self):
        self.assertEqual(life("+0330-00-00T00:00:00Z", 8)["precision"], "decade")
        self.assertEqual(life("+0400-00-00T00:00:00Z", 7), {"year": 400, "precision": "century", "circa": False})

    def test_coarser_than_a_century_is_unknown(self):
        self.assertIsNone(life("+1000-00-00T00:00:00Z", 6))

    def test_circa(self):
        self.assertTrue(life("+0329-00-00T00:00:00Z", circa=True)["circa"])

    def test_bce_is_negative(self):
        self.assertEqual(life("-0100-00-00T00:00:00Z")["year"], -100)

    def test_preferred_first_deprecated_never(self):
        claims = {"P570": [claim("+0400-00-00T00:00:00Z", rank="deprecated"), claim("+0379-00-00T00:00:00Z"),
                           claim("+0378-00-00T00:00:00Z", rank="preferred")]}
        self.assertEqual(wd.life_date(claims, "P570")["year"], 378)

    def test_the_old_date_helper_is_unchanged(self):
        self.assertEqual(wd._date({"P569": [claim("+0329-00-00T00:00:00Z")]}, "P569"), "0329")

    def test_the_old_date_helper_prefers_a_preferred_day_and_skips_deprecated(self):
        claims = {"P570": [claim("+0379-00-00T00:00:00Z"), claim("+0378-00-00T00:00:00Z", rank="deprecated"),
                           claim("+0379-01-01T00:00:00Z", 11, rank="preferred")]}
        self.assertEqual(wd._date(claims, "P570"), "0379-01-01")
        self.assertIsNone(wd._date({"P570": [claim("+0378-00-00T00:00:00Z", rank="deprecated")]}, "P570"))

    def test_conflicting_values_of_the_best_rank_give_no_date(self):
        # Isaac (Q671872): three normal-rank deaths, 1886, 1716 and 1671 BC; none is the date.
        claims = {"P570": [claim("-1886-00-00T00:00:00Z"), claim("-1716-00-00T00:00:00Z"),
                           claim("-1671-00-00T00:00:00Z")]}
        self.assertIsNone(wd.life_date(claims, "P570"))

    def test_a_preferred_unknown_value_makes_the_date_unknown(self):
        # Isaac (Q671872): the preferred birth is "unknown value" between bounds; a normal 1896 BC is not shown.
        unknown = {"rank": "preferred", "mainsnak": {"snaktype": "somevalue"}}
        self.assertIsNone(wd.life_date({"P569": [unknown, claim("-1896-00-00T00:00:00Z")]}, "P569"))

    def test_a_preferred_value_settles_a_conflict_below_it(self):
        claims = {"P570": [claim("-1886-00-00T00:00:00Z"), claim("-1671-00-00T00:00:00Z", rank="preferred")]}
        self.assertEqual(wd.life_date(claims, "P570")["year"], -1671)

    def test_values_a_few_years_apart_keep_the_first_as_circa(self):
        claims = {"P569": [claim("+1214-04-25T00:00:00Z", 11), claim("+1215-00-00T00:00:00Z")]}
        self.assertEqual(wd.life_date(claims, "P569"), {"year": 1214, "precision": "year", "circa": True})

    def test_a_century_is_read_as_its_interval(self):
        # 400 at century precision is 301-400: 450 is 50 years past it, too far to be the same date.
        claims = {"P570": [claim("+0450-00-00T00:00:00Z"), claim("+0400-00-00T00:00:00Z", 7)]}
        self.assertIsNone(wd.life_date(claims, "P570"))
        near = {"P570": [claim("+0420-00-00T00:00:00Z"), claim("+0400-00-00T00:00:00Z", 7)]}
        self.assertEqual(wd.life_date(near, "P570"), {"year": 420, "precision": "year", "circa": True})

    def test_values_that_agree_within_their_precision_keep_the_first(self):
        claims = {"P570": [claim("+0304-00-00T00:00:00Z"), claim("+0304-01-01T00:00:00Z", 11),
                           claim("+0400-00-00T00:00:00Z", 7)]}
        self.assertEqual(wd.life_date(claims, "P570"), {"year": 304, "precision": "year", "circa": False})

    def test_undated(self):
        self.assertIsNone(wd.life_date({}, "P569"))
        self.assertIsNone(wd.life_date({"P569": [{"mainsnak": {"snaktype": "somevalue"}}]}, "P569"))


class DetailsClientTest(unittest.TestCase):
    def test_entities_and_commons(self):
        urls = []

        def fetch(url):
            urls.append(url)
            if url.startswith(wd.COMMONS_API):
                return {"query": {"normalized": [{"from": "File:Basil_of_Caesarea.jpg",
                                                  "to": "File:Basil of Caesarea.jpg"}],
                                  "pages": {"1": {"title": "File:Basil of Caesarea.jpg", "imageinfo": [
                                      {"extmetadata": {"LicenseShortName": {"value": "Public domain"}}}]},
                                            "-1": {"title": "File:Gone.jpg", "missing": ""}}}}
            return {"entities": {"Q19546": {"id": "Q19546", "descriptions": {}, "claims": {}, "sitelinks": {}},
                                 "Q404": {"id": "Q404", "missing": ""}}}

        with tempfile.TemporaryDirectory() as d:
            client = wd.Wikidata(Path(d), fetch=fetch)
            self.assertEqual(list(client.details_entities(["Q19546", "Q404"])), ["Q19546"])
            self.assertIn("sitefilter=enwiki%7Citwiki%7Cfrwiki%7Cdewiki%7Ceswiki%7Cptwiki", urls[0])
            self.assertIn("props=descriptions%7Cclaims%7Csitelinks", urls[0])
            self.assertEqual(client.commons_files(["Basil_of_Caesarea.jpg", "Gone.jpg"]),
                             {"Basil_of_Caesarea.jpg": {"LicenseShortName": {"value": "Public domain"}}})

    def test_a_renamed_file_is_mapped_back_to_the_name_as_given(self):
        urls = []

        def fetch(url):
            urls.append(url)
            return {"query": {"redirects": [{"from": "Old.jpg", "to": "New.jpg"}],
                              "pages": {"7": {"title": "File:New.jpg", "imageinfo": [
                                  {"extmetadata": {"LicenseShortName": {"value": "CC0"}}}]}}}}

        with tempfile.TemporaryDirectory() as d:
            client = wd.Wikidata(Path(d), fetch=fetch)
            self.assertEqual(client.commons_files(["Old.jpg"]), {"Old.jpg": {"LicenseShortName": {"value": "CC0"}}})
            self.assertIn("redirects=1", urls[0])

    def test_every_name_that_resolves_to_one_page_gets_its_credits(self):
        meta = {"LicenseShortName": {"value": "CC0"}}

        def fetch(url):
            return {"query": {"normalized": [{"from": "File:Some_file.jpg", "to": "File:Some file.jpg"}],
                              "redirects": [{"from": "Old.jpg", "to": "New.jpg"},
                                            {"from": "File:Some file.jpg", "to": "File:New.jpg"}],
                              "pages": {"7": {"title": "File:New.jpg", "imageinfo": [{"extmetadata": meta}]}}}}

        with tempfile.TemporaryDirectory() as d:
            client = wd.Wikidata(Path(d), fetch=fetch)
            self.assertEqual(client.commons_files(["Old.jpg", "New.jpg", "Some_file.jpg"]),
                             {"Old.jpg": meta, "New.jpg": meta, "Some_file.jpg": meta})

    def test_long_file_names_are_split_so_no_url_is_too_long(self):
        urls = []
        files = [f"Жития Святых (1903-1911) - икона {n:05d} Апеллий и Лука.png" for n in range(50)]

        def fetch(url):
            urls.append(url)
            return {"query": {"pages": {}}}

        with tempfile.TemporaryDirectory() as d:
            wd.Wikidata(Path(d), fetch=fetch).commons_files(files)
        self.assertGreater(len(urls), 1)
        self.assertTrue(all(len(u) <= wd.COMMONS_URL_MAX for u in urls))
        asked = [t for u in urls for t in urllib.parse.parse_qs(urllib.parse.urlsplit(u).query)["titles"][0].split("|")]
        self.assertEqual(asked, ["File:" + f for f in files])

    def test_wikitext_of_files_mapped_back_to_the_names_as_given(self):
        urls = []

        def fetch(url):
            urls.append(url)
            return {"query": {"normalized": [{"from": "File:Some_file.jpg", "to": "File:Some file.jpg"}],
                              "pages": {"7": {"title": "File:Some file.jpg", "revisions": [
                                  {"slots": {"main": {"*": "{{Art Photo}}"}}}]},
                                        "-1": {"title": "File:Gone.jpg", "missing": ""}}}}

        with tempfile.TemporaryDirectory() as d:
            client = wd.Wikidata(Path(d), fetch=fetch)
            self.assertEqual(client.commons_wikitext(["Some_file.jpg", "Gone.jpg"]), {"Some_file.jpg": "{{Art Photo}}"})
            self.assertIn("rvprop=content", urls[0])


RAW = {
    "id": "Q19546",
    "descriptions": {"en": {"value": "Greek bishop"}, "la": {"value": "episcopus"}},
    "claims": {"P569": [claim("+0329-00-00T00:00:00Z", circa=True)],
               "P570": [claim("+0379-01-01T00:00:00Z", 11)],
               "P18": [{"rank": "normal", "mainsnak": {"datavalue": {"value": "Basil.jpg"}}}]},
    "sitelinks": {"enwiki": {"title": "Basil of Caesarea"}, "lawiki": {"title": "Basilius Magnus"}},
}
CREDIT = {"Artist": {"value": "<a href='https://x'>Unknown</a> painter"},
          "LicenseShortName": {"value": "Public domain"}}


class SummarizeTest(unittest.TestCase):
    def test_details_in_the_interface_languages_only(self):
        self.assertEqual(pd.summarize_details(RAW, {"Basil.jpg": CREDIT}), {
            "description": {"en": "Greek bishop"},
            "born": {"year": 329, "precision": "year", "circa": True},
            "died": {"year": 379, "precision": "year", "circa": False},
            "image": {"file": "Basil.jpg", "author": "Unknown painter", "license": "Public domain",
                      "license_url": None},
            "wikipedia": {"en": "Basil of Caesarea"},
        })

    def test_commons_attribution_credits_the_portrait(self):
        meta = {"Artist": {"value": "Unknown author"},
                "Attribution": {"value": "Classical Numismatic Group, Inc. <a href='http://x'>http://x</a>"},
                "AttributionRequired": {"value": "true"},
                "Credit": {"value": "<a href='http://x'>CNG Coins</a>"},
                "LicenseShortName": {"value": "CC BY-SA 2.5"}}
        image = pd.summarize_details(RAW, {"Basil.jpg": meta})["image"]
        self.assertEqual(image["author"], "Classical Numismatic Group, Inc. http://x")

    def test_credit_when_commons_names_no_artist(self):
        meta = {"Credit": {"value": "<a href='//commons.wikimedia.org/wiki/User:J'>Marie-Lan Nguyen</a> (2011)"},
                "AttributionRequired": {"value": "true"}, "LicenseShortName": {"value": "CC BY 2.5"}}
        image = pd.summarize_details(RAW, {"Basil.jpg": meta})["image"]
        self.assertEqual(image["author"], "Marie-Lan Nguyen (2011)")

    def test_credit_is_not_an_author_when_no_attribution_is_required(self):
        meta = {"Credit": {"value": "Own work"}, "LicenseShortName": {"value": "Public domain"}}
        self.assertIsNone(pd.summarize_details(RAW, {"Basil.jpg": meta})["image"]["author"])

    def test_the_artist_comes_before_the_attribution(self):
        meta = {"Artist": {"value": "Louis Desprez"}, "Attribution": {"value": "© Marie-Lan Nguyen"},
                "AttributionRequired": {"value": "true"}, "LicenseShortName": {"value": "CC BY 2.5"}}
        self.assertEqual(pd.summarize_details(RAW, {"Basil.jpg": meta})["image"]["author"], "Louis Desprez")

    def test_own_work_or_a_bare_link_is_not_a_credit(self):
        meta = {"AttributionRequired": {"value": "true"}, "LicenseShortName": {"value": "CC BY-SA 3.0"}}
        for credit in ("Own work", "<a href='https://x/y.jpg'>https://x/y.jpg</a> Gallery: https://x"):
            meta["Credit"] = {"value": credit}
            self.assertIsNone(pd.summarize_details(RAW, {"Basil.jpg": meta})["image"]["author"], credit)

    def test_no_license_no_image(self):
        self.assertIsNone(pd.summarize_details(RAW, {"Basil.jpg": {"Artist": {"value": "X"}}})["image"])
        self.assertIsNone(pd.summarize_details(RAW, {})["image"])

    def test_a_creative_commons_link_from_the_license_code(self):
        # Commons sometimes drops LicenseUrl and keeps only the License code.
        credit = {"LicenseShortName": {"value": "CC BY-SA 4.0"}, "License": {"value": "cc-by-sa-4.0"}}
        self.assertEqual(pd.summarize_details(RAW, {"Basil.jpg": credit})["image"]["license_url"],
                         "https://creativecommons.org/licenses/by-sa/4.0")
        for code, url in (("cc-by-2.0-de", "https://creativecommons.org/licenses/by/2.0/de"),
                          ("cc-zero", "https://creativecommons.org/publicdomain/zero/1.0"),
                          ("pd", None), (None, None)):
            self.assertEqual(pd.license_url_from_code(code), url, code)

    def test_a_given_license_url_wins(self):
        credit = {"LicenseShortName": {"value": "CC BY-SA 2.0 de"}, "License": {"value": "cc-by-sa-2.0-de"},
                  "LicenseUrl": {"value": "https://creativecommons.org/licenses/by-sa/2.0/de/deed.en"}}
        self.assertEqual(pd.summarize_details(RAW, {"Basil.jpg": credit})["image"]["license_url"],
                         "https://creativecommons.org/licenses/by-sa/2.0/de/deed.en")

    def test_a_bare_item(self):
        self.assertEqual(pd.summarize_details({"id": "Q1"}, {}),
                         {"description": {}, "born": None, "died": None, "image": None, "wikipedia": {}})


ART_PHOTO = """=={{int:filedesc}}==
{{Art Photo
 |artwork license  = {{PD-because|old}}{{PD-author|x}}
 |photographer     = [[User:Bingar1234|Bingar1234]]
 |source           = {{own}}
 |photo license    = %s
 |other_versions   =
}}
"""


class PlainTest(unittest.TestCase):
    def test_a_hidden_copy_of_the_text_is_dropped(self):
        # {{Unknown|author}} on Commons (File:Saint Faustyna Kowalska portrait (1931).jpg)
        raw = '<div class="fn value">\nUnknown author<span style="display: none;">Unknown author</span></div>'
        self.assertEqual(pd.plain(raw), "Unknown author")

    def test_the_hidden_fallback_of_anonymous_is_dropped(self):
        raw = 'Anonymous<span style="display:none">Unknown author</span>, no author disclosure'
        self.assertEqual(pd.plain(raw), "Anonymous, no author disclosure")

    def test_a_hidden_element_is_dropped_with_everything_nested_in_it(self):
        self.assertEqual(pd.plain('Alice<span style="display:none">x<span>y</span>z</span> Smith'), "Alice Smith")

    def test_visible_spans_keep_their_text(self):
        self.assertEqual(pd.plain('<span style="color: red">Giotto</span> di Bondone'), "Giotto di Bondone")

    def test_an_unknown_author_still_falls_back_to_the_attribution(self):
        meta = {"LicenseShortName": {"value": "CC BY-SA 4.0"}, "AttributionRequired": {"value": "true"},
                "Artist": {"value": 'Unknown author<span style="display: none;">Unknown author</span>'},
                "Attribution": {"value": "Photo: A. Vescovo"}}
        self.assertEqual(pd.image_credit("F.jpg", meta)["author"], "Photo: A. Vescovo")


class PhotoLicenseTest(unittest.TestCase):
    def test_the_photographs_own_creative_commons_license(self):
        self.assertEqual(pd.photo_license(ART_PHOTO % "{{self|cc-by-sa-4.0|attribution=Bingar1234}}"),
                         ("CC BY-SA 4.0", "https://creativecommons.org/licenses/by-sa/4.0"))
        self.assertEqual(pd.photo_license(ART_PHOTO % "{{cc-by-sa-3.0-de|x}}"),
                         ("CC BY-SA 3.0 de", "https://creativecommons.org/licenses/by-sa/3.0/de"))
        self.assertEqual(pd.photo_license(ART_PHOTO % "{{self|cc-zero}}"),
                         ("CC0", "https://creativecommons.org/publicdomain/zero/1.0"))

    def test_after_a_notice_template(self):
        notice = "{{NoImageNotes|1=[[File:No Facebook.svg|80px]]\nThis file is copyrighted. }}{{self|cc-by-sa-4.0}}"
        self.assertEqual(pd.photo_license(ART_PHOTO % notice)[0], "CC BY-SA 4.0")

    def test_inside_a_template_over_several_lines(self):
        nested = "{{Licensed-PD\n  |{{PD-Art |PD-old-auto |deathyear = 1640 }}\n  |{{self |cc-by-3.0 |attribution=x }}\n  }}"
        self.assertEqual(pd.photo_license(ART_PHOTO % nested), ("CC BY 3.0", "https://creativecommons.org/licenses/by/3.0"))

    def test_licence_ouverte(self):
        self.assertEqual(pd.photo_license(ART_PHOTO % "{{Licence ouverte}}"),
                         ("Licence Ouverte 1.0", "https://www.etalab.gouv.fr/licence-ouverte-open-licence"))

    def test_none_when_the_photograph_has_no_license_of_its_own(self):
        self.assertIsNone(pd.photo_license("{{Information|description=x}}\n{{PD-old-100}}"))
        self.assertIsNone(pd.photo_license(ART_PHOTO % ""))
        self.assertIsNone(pd.photo_license(ART_PHOTO % "{{PD-self}}"))
        self.assertIsNone(pd.photo_license(ART_PHOTO % "Public domain"))
        self.assertIsNone(pd.photo_license(ART_PHOTO % "PD"))

    def test_an_unknown_license_has_no_name(self):
        self.assertEqual(pd.photo_license(ART_PHOTO % "{{GFDL}}"), (None, None))

    def test_the_photographs_license_replaces_the_artworks(self):
        photo = ("CC BY-SA 4.0", "https://creativecommons.org/licenses/by-sa/4.0")
        image = pd.summarize_details(RAW, {"Basil.jpg": CREDIT}, {"Basil.jpg": photo})["image"]
        self.assertEqual((image["license"], image["license_url"]), photo)
        self.assertEqual(image["author"], "Unknown painter")

    def test_no_image_when_the_photographs_license_is_unknown(self):
        self.assertIsNone(pd.summarize_details(RAW, {"Basil.jpg": CREDIT}, {"Basil.jpg": (None, None)})["image"])


class BuildTest(unittest.TestCase):
    def test_person_qids(self):
        doc = {"editions": {"ed": {"mr:x": [{"kind": "person", "qid": "Q19546"}, {"kind": "person", "qid": None},
                                            {"kind": "place", "qid": "Q220"}, {"kind": "person", "qid": "Q9"}]}}}
        self.assertEqual(pd.person_qids(doc), ["Q9", "Q19546"])

    def test_person_qids_include_the_other_persons_a_mark_names(self):
        doc = {"editions": {"ed": {"mr:x": [{"kind": "person", "qid": "Q1",
                                             "others": [{"name": "Nemo", "n": 2, "qid": "Q2"}, {"name": "X", "qid": None}]}]}}}
        self.assertEqual(pd.person_qids(doc), ["Q1", "Q2"])

    def test_build_skips_missing_items_and_asks_commons_once(self):
        class Client:
            files = None

            def details_entities(self, qids):
                return {"Q19546": RAW}

            def commons_files(self, files):
                self.files = files
                return {"Basil.jpg": CREDIT}

            def commons_wikitext(self, files):
                self.texts = files
                return {"Basil.jpg": ART_PHOTO % "{{self|cc-by-sa-4.0}}"}

        client = Client()
        out = pd.build(client, ["Q19546", "Q404"])
        self.assertEqual(list(out), ["Q19546"])
        self.assertEqual(client.files, ["Basil.jpg"])
        self.assertEqual(client.texts, ["Basil.jpg"])
        self.assertEqual(out["Q19546"]["image"]["license"], "CC BY-SA 4.0")

    def test_build_reads_only_the_pages_of_public_domain_files(self):
        class Client:
            texts = None

            def details_entities(self, qids):
                return {"Q19546": RAW}

            def commons_files(self, files):
                return {"Basil.jpg": {"LicenseShortName": {"value": "CC BY 4.0"}}}

            def commons_wikitext(self, files):
                self.texts = files
                return {}

        client = Client()
        self.assertEqual(pd.build(client, ["Q19546"])["Q19546"]["image"]["license"], "CC BY 4.0")
        self.assertIsNone(client.texts)

    def test_render_json(self):
        doc = json.loads(pd.render_json({"Q20": {}, "Q3": {}}))
        self.assertEqual(list(doc), ["$comment", "Q3", "Q20"])


if __name__ == "__main__":
    unittest.main()
