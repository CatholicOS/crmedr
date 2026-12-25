import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from extract_persons import with_mentioned  # noqa: E402


def mark(where="text", start=0, end=8, check="0123abcd"):
    return {"where": where, "start": start, "end": end, "check": check}


def person(name="Ambrosius", la=None, it=(), **kw):
    """A mentioned person as data/persons_mentioned.json holds it: marks, never the printed words."""
    return {"name": name, "where": "text", **kw,
            "marks": {"la": [mark()] if la is None else la, **({"it": list(it)} if it is not None else {})}}


class WithMentionedTest(unittest.TestCase):
    def test_mentioned_persons_are_added_with_their_role(self):
        persons = {"mr:0119-bassianus-laudis-pompeiae": [{"name": "Bassianus", "where": "text"}]}
        mentioned = {"mr:0119-bassianus-laudis-pompeiae": [person(it=[mark()])]}
        self.assertEqual(with_mentioned(persons, mentioned), [])
        self.assertEqual(persons["mr:0119-bassianus-laudis-pompeiae"][1],
                         {"name": "Ambrosius", "where": "text", "role": "mentioned"})

    def test_a_eulogy_without_persons_of_its_own_still_gets_its_mentioned_ones(self):
        persons = {}
        self.assertEqual(with_mentioned(persons, {"mr:x": [person()]}), [])
        self.assertEqual(persons, {"mr:x": [{"name": "Ambrosius", "where": "text", "role": "mentioned"}]})

    def test_a_mentioned_person_needs_a_new_name_or_n(self):
        persons = {"mr:x": [{"name": "Zeno", "where": "text"}]}
        errs = with_mentioned(persons, {"mr:x": [person("Zeno")]})
        self.assertIn("mr:x: 'Zeno' is already a person of the eulogy; give the mentioned one n", errs[0])
        self.assertEqual(with_mentioned({"mr:x": [{"name": "Zeno", "where": "text"}]}, {"mr:x": [person("Zeno", n=2)]}),
                         [])

    def test_a_mentioned_person_needs_a_latin_mark(self):
        errs = with_mentioned({}, {"mr:x": [person(la=[])]})
        self.assertEqual(errs, ["mr:x: 'Ambrosius' has no Latin mark (marks.la)"])

    def test_the_italian_marks_must_be_listed(self):
        # CodeRabbit #271: [] means the Italian does not name the person; no list is an error.
        errs = with_mentioned({}, {"mr:x": [person(it=None)]})
        self.assertEqual(errs, ["mr:x: 'Ambrosius' has no marks.it; list its Italian marks, or [] if the Italian "
                                "does not name them"])

    def test_a_text_and_a_footnote_mark_are_one_person(self):
        # A mark names its own where; the person's where stays the first printing.
        persons = {}
        mentioned = {"mr:x": [person(la=[mark(), mark({"footnote": 1}, 5, 14)])]}
        self.assertEqual(with_mentioned(persons, mentioned), [])
        self.assertEqual(persons, {"mr:x": [{"name": "Ambrosius", "where": "text", "role": "mentioned"}]})

    def test_printed_words_are_never_stored(self):
        # CodeRabbit #271 (AGENTS.md): a person's printed forms are read to check them, never stored.
        for bad in ({"la": ["Ambrósio"]}, {"it": ["Ambrogio"]}, {"marks": {"la": ["Ambrósio"], "it": []}},
                    {"marks": {"la": [mark() | {"form": "Ambrósio"}], "it": []}}):
            errs = with_mentioned({}, {"mr:x": [person() | bad]})
            self.assertTrue(errs and all(e.startswith("mr:x: 'Ambrosius' has ") for e in errs), (bad, errs))

    def test_malformed_wheres_and_marks_are_errors(self):
        for bad, message in (
                ({"where": "body"}, "mr:x: 'Ambrosius' has a malformed where 'body'"),
                ({"marks": {"la": [mark(start=3, end=3)], "it": []}},
                 "mr:x: 'Ambrosius' has a malformed la mark {'where': 'text', 'start': 3, 'end': 3, "
                 "'check': '0123abcd'}"),
                ({"marks": {"la": [mark()], "it": [mark({"footnote": 0})]}},
                 "mr:x: 'Ambrosius' has a malformed it mark {'where': {'footnote': 0}, 'start': 0, 'end': 8, "
                 "'check': '0123abcd'}"),
                ({"marks": {"la": [mark(check="Ambrósio")], "it": []}},
                 "mr:x: 'Ambrosius' has a malformed la mark {'where': 'text', 'start': 0, 'end': 8, "
                 "'check': 'Ambrósio'}"),
                ({"marks": "x"}, "mr:x: 'Ambrosius' has malformed marks 'x'")):
            persons = {}
            self.assertEqual(with_mentioned(persons, {"mr:x": [person() | bad]}), [message], bad)
            self.assertEqual(persons, {}, bad)


if __name__ == "__main__":
    unittest.main()


class PersonIdTest(unittest.TestCase):
    """A person's ID: the eulogy's ID, "/", the folded name, "-n" for the nth of a repeated name."""

    def test_the_slug_folds_the_name_and_numbers_a_repeat(self):
        from persons_text import person_id, person_slug
        self.assertEqual(person_slug({"name": "Felix", "where": "text"}), "felix")
        self.assertEqual(person_slug({"name": "Felix", "n": 2, "where": {"footnote": 1}}), "felix-2")
        self.assertEqual(person_slug({"name": "Felix", "n": None, "where": "text"}), "felix")
        self.assertEqual(person_slug({"name": "Saturninus iunior", "where": "text"}), "saturninus-iunior")
        self.assertEqual(person_slug({"name": "Ioanna Sailland d’Espinatz", "where": "text"}),
                         "ioanna-sailland-d-espinatz")
        self.assertEqual(person_slug({"name": "Petrus Hong Pyŏng-ju", "where": "text"}), "petrus-hong-pyong-ju")
        self.assertEqual(person_slug({"name": "Cæcilia", "where": "text"}), "caecilia")
        self.assertEqual(person_slug({"name": "Anna Kukołowicz", "where": "text"}), "anna-kukolowicz")
        self.assertEqual(person_slug({"name": "Łucja Đurić", "where": "text"}), "lucja-duric")
        self.assertEqual(person_id("mr:0212-martyres-abitinenses", {"name": "Felix", "n": 3, "where": "text"}),
                         "mr:0212-martyres-abitinenses/felix-3")

    def test_the_ids_are_written_first(self):
        import json
        from extract_persons import render_json
        doc = json.loads(render_json({"mr:x": [{"name": "Felix", "where": "text"},
                                               {"name": "Felix", "n": 2, "where": {"footnote": 1}}]}))
        persons = doc["editions"]["martyrologium_romanum_2004"]["mr:x"]
        self.assertEqual([list(p)[0] for p in persons], ["id", "id"])
        self.assertEqual([p["id"] for p in persons], ["mr:x/felix", "mr:x/felix-2"])

    def test_two_persons_with_one_id_are_an_error(self):
        from extract_persons import validate
        persons = {"mr:x": [{"name": "Ioannes Baptista", "where": "text"},
                            {"name": "Ioannes-Baptista", "n": 2, "where": "text"},
                            {"name": "Ioannes Baptista", "n": 2, "where": "text"}]}
        errors = validate(persons, {}, {"mr:x"})
        self.assertTrue(any("two persons have the person ID mr:x/ioannes-baptista-2" in e for e in errors), errors)

    def test_the_committed_ids_are_unique_and_rebuilt(self):
        import json
        from persons_text import person_id
        doc = json.loads((Path(__file__).resolve().parent.parent / "data" / "persons.json").read_text(encoding="utf-8"))
        seen = set()
        for mrid, persons in doc["editions"]["martyrologium_romanum_2004"].items():
            for p in persons:
                self.assertEqual(p["id"], person_id(mrid, p))
                self.assertNotIn(p["id"], seen)
                seen.add(p["id"])
