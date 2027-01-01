"""A person mark covers the whole printed "Religious (Secular) Surname", whichever of the names the person is
stored under (#325). Names here are invented; the corpus check reads the private martyrology-texts when it is
checked out beside crmedr (or at MARTYROLOGY_TEXTS) and is skipped otherwise."""
import json
import os
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import extract_mentions as em  # noqa: E402
from extract_typology import load_texts  # noqa: E402


def person_marks(text, persons, lang="la"):
    ms, _, _ = em.eulogy_mentions(text, [], [], persons, lang=lang, place_qid=lambda it: None,
                                  person_qid=lambda n: None)
    return [text[m["start"]:m["end"]] for m in ms if m["kind"] == "person"]


class WholeParenNameTest(unittest.TestCase):
    def test_found_under_the_religious_name(self):
        text = "Romæ, beáti Nemónis de Fictía (Fictíni) Nemau, religiósi."
        self.assertEqual(person_marks(text, [{"name": "Nemo de Fictia", "where": "text"}]),
                         ["Nemónis de Fictía (Fictíni) Nemau"])

    def test_found_under_the_secular_name(self):
        text = "Romæ, beáti Nemónis de Fictía (Fictíni) Nemau, religiósi."
        self.assertEqual(person_marks(text, [{"name": "Fictinus Nemau", "where": "text", "also": ["Nemo de Fictia"]}]),
                         ["Nemónis de Fictía (Fictíni) Nemau"])

    def test_a_title_opening_the_sentence_is_left_out(self):
        text = "Sancti Nemónis (Fictíni) Nemau, presbýteri."
        self.assertEqual(person_marks(text, [{"name": "Nemo", "where": "text"}]), ["Nemónis (Fictíni) Nemau"])

    def test_no_surname_after_the_parenthesis_adds_nothing(self):
        text = "Romæ, beátæ Nemónis (Fictínæ), vírginis."
        self.assertEqual(person_marks(text, [{"name": "Nemo", "where": "text"}]), ["Nemónis"])

    def test_the_comma_after_the_surname_is_left_out(self):
        text = "Romæ, beátæ Nemónis a Iesu (Fictínæ) d’Nemau, vírginis."
        self.assertEqual(person_marks(text, [{"name": "Nemo a Iesu", "where": "text"}]),
                         ["Nemónis a Iesu (Fictínæ) d’Nemau"])

    def test_a_particle_after_the_parenthesis_is_no_surname(self):
        text = "Romæ, beáti Nemónis (Fictíni) de urbe Fíctia, religiósi."
        self.assertEqual(person_marks(text, [{"name": "Nemo", "where": "text"}]), ["Nemónis"])

    def test_a_particle_after_the_surname_is_left_out(self):
        text = "Romæ, beáti Nemónis (Fictíni) Nemau de urbe Fíctia, religiósi."
        self.assertEqual(person_marks(text, [{"name": "Nemo", "where": "text"}]), ["Nemónis (Fictíni) Nemau"])

    def latin(self, text, found, places=()):
        start = text.index(found)
        a, b = em.with_paren_name(text, (start, start + len(found)), [], places)
        return text[a:b]

    def test_found_inside_the_parenthesis_goes_back_past_a_back_reference(self):
        self.assertEqual(self.latin("Item Nemónis (Fictíni) Nemau, religiósi.", "Fictíni) Nemau"),
                         "Nemónis (Fictíni) Nemau")

    def test_found_inside_the_parenthesis_goes_back_only_to_after_a_title(self):
        self.assertEqual(self.latin("Romæ Beáti Nemónis (Fictíni) Nemau, religiósi.", "Fictíni) Nemau"),
                         "Nemónis (Fictíni) Nemau")

    def test_a_place_marked_before_the_name_is_left_out(self):
        self.assertEqual(self.latin("Romæ Nemónis (Fictíni) Nemau, religiósi.", "Fictíni) Nemau", [(0, 4)]),
                         "Nemónis (Fictíni) Nemau")

    def test_found_by_a_later_word_of_the_religious_name_goes_back_to_its_start(self):
        self.assertEqual(self.latin("Romæ, Nema Fictína (Fictína) Nemau, vírgo.", "Fictína (Fictína) Nemau"),
                         "Nema Fictína (Fictína) Nemau")

    def test_italian_widened_over_secular_name_and_surname(self):
        self.assertEqual(em.with_paren_tail("A Roma, beata Nema di Gesù (Fictina) Nemau, vergine.", (14, 27), []),
                         (14, 42))

    def test_italian_stops_at_another_mention(self):
        text = "A Roma, beato Nemo (Fictino) Nemau da Fictia, sacerdote."
        place = text.index("Fictia")
        start, end = em.with_paren_tail(text, (14, 18), [(place, place + 6)])
        self.assertEqual(text[start:end], "Nemo (Fictino) Nemau")

    def test_italian_the_surname_must_be_in_the_words_added(self):
        # the secular name in the parenthesis is no evidence for the surname after it
        text = "A Roma, beato Nemo (Fictino) Altro, sacerdote."
        self.assertEqual(em.with_paren_tail(text, (14, 18), [], ["Nemo", "Fictino"]), (14, 18))

    def test_italian_a_surname_clipped_by_another_mark_is_no_evidence(self):
        text = "A Roma, beato Nemo (Fictino) Altro Nemau, sacerdote."
        other = text.index("Nemau")
        self.assertEqual(em.with_paren_tail(text, (14, 18), [(other, other + 5)], ["Nemau"]), (14, 18))

    def test_italian_a_surname_opening_with_a_particle(self):
        for surname in ("de Gordon", "d’Gordon"):
            text = f"A Roma, beata Nema di Fictia (Fictina) {surname}, vergine."
            start, end = em.with_paren_tail(text, (14, 28), [], ["Fictia", "Gordon"])
            self.assertEqual(text[start:end], f"Nema di Fictia (Fictina) {surname}")

    def test_italian_without_a_surname_is_unchanged(self):
        self.assertEqual(em.with_paren_tail("A Roma, beata Nema (Fictina), vergine.", (14, 18), []), (14, 18))


def _texts_repo():
    path = Path(os.environ.get("MARTYROLOGY_TEXTS", ROOT.parent / "martyrology-texts"))
    return path if (path / "data" / "editions").is_dir() else None


# A "(Name) Surname" right after a mark: the mark stopped before the rest of the printed name.
AFTER = re.compile(r"\s*\([^()]{1,80}\)\s*[A-ZÀ-ÝĐŁŚŠŽŻČĆ]")


@unittest.skipUnless(_texts_repo(), "martyrology-texts is not checked out")
class NoMarkStopsBeforeParenNameTest(unittest.TestCase):
    def test_no_person_mark_stops_right_before_a_paren_name_and_surname(self):
        repo = _texts_repo()
        mentions = json.loads((ROOT / "data" / "mentions.json").read_text(encoding="utf-8"))["editions"]
        for edition in ("martyrologium_romanum_2004", "martyrologium_romanum_2004_it_IT"):
            texts = load_texts(repo, edition)
            notes = json.loads((repo / "data" / "editions" / edition / "footnotes.json").read_text(encoding="utf-8"))
            stopped = []
            for mrid, marks in mentions[edition].items():
                for m in marks:
                    if m["kind"] != "person":
                        continue
                    src = texts.get(mrid, "") if m["where"] == "text" else em.nth_note(notes.get(mrid, []),
                                                                                      m["where"]["footnote"])
                    src = src.get("text", "") if isinstance(src, dict) else src or ""
                    if AFTER.match(src, m["end"]):
                        stopped.append((mrid, m["where"], m.get("name")))
            self.assertEqual(stopped, [], edition)



class NameTailTest(unittest.TestCase):
    """A religious name printed with the surname and no parenthesis ("Maríæ a Iesu López de Rivas"):
    a variant that is the whole name and the surname widens the mark over the surname."""

    def test_the_variant_s_surname_is_marked(self):
        text = "Romæ, beátæ Nemónis a Fictía Nemau de Fictor, vírginis."
        self.assertEqual(person_marks(text, [{"name": "Nemo a Fictia", "where": "text",
                                              "also": ["Nemo a Fictia Nemau de Fictor"]}]),
                         ["Nemónis a Fictía Nemau de Fictor"])

    def test_without_the_variant_the_mark_is_unchanged(self):
        text = "Romæ, beátæ Nemónis a Fictía Nemau de Fictor, vírginis."
        self.assertEqual(person_marks(text, [{"name": "Nemo a Fictia", "where": "text"}]), ["Nemónis a Fictía"])

    def test_other_words_after_the_name_are_not_taken(self):
        text = "Romæ, beátæ Nemónis a Fictía Fictor, vírginis."
        span = (text.index("Nemónis"), text.index(" Fictor"))
        self.assertEqual(em.with_name_tail(text, span, "Nemo a Fictia", ["Nemo a Fictia Nemau"], []), span)
        self.assertEqual(em.with_name_tail(text, span, "Nemo a Fictia", ["Nemo a Fictia Fictor"], []),
                         (span[0], text.index(",", span[1])))

    def test_a_taken_surname_is_not_marked(self):
        text = "Romæ, beátæ Nemónis a Fictía Nemau, vírginis."
        span, nemau = (text.index("Nemónis"), text.index(" Nemau")), text.index("Nemau")
        self.assertEqual(em.with_name_tail(text, span, "Nemo a Fictia", ["Nemo a Fictia Nemau"], [(nemau, nemau + 5)]),
                         span)

    def test_the_italian_run_is_widened_by_the_variant_s_surname(self):
        text = "A Roma, beata Nemina di Gesù Fictor de Nemau, vergine."
        span = (text.index("Nemina"), text.index(" de Nemau"))
        self.assertEqual(text[slice(*span)], "Nemina di Gesù Fictor")
        self.assertEqual(text[slice(*em.with_surname_after(text, span, ["Nemau"], []))], "Nemina di Gesù Fictor de Nemau")

    def test_a_misprinted_surname_matches_as_printed(self):
        text = "Romæ, beátæ Nemónis a Fictía Nema, vírginis."
        span = (text.index("Nemónis"), text.index(" Nema"))
        self.assertEqual(em.with_name_tail(text, span, "Nemo a Fictia", ["Nemo a Fictia Nemau"], []), span)
        self.assertEqual(text[slice(*em.with_name_tail(text, span, "Nemo a Fictia", ["Nemo a Fictia Nemau"], [],
                                                       {"Nemau": "Nema"}))], "Nemónis a Fictía Nema")

    def test_latin_persons_carry_their_edition_s_misprints(self):
        persons = {"mr:0101-nemo": [{"name": "Nemo a Fictia", "where": "text"}]}
        misprints = [{"id": "mr:0101-nemo", "edition": em.PERSONS_EDITION, "printed": "Nema", "intended": "Nemau"},
                     {"id": "mr:0101-nemo", "edition": "martyrologium_romanum_2004_it_IT", "printed": "Nemu", "intended": "Nemau"}]
        self.assertEqual(em.latin_persons(persons, misprints)["mr:0101-nemo"][0]["printed_as"], {"Nemau": "Nema"})


if __name__ == "__main__":
    unittest.main()
