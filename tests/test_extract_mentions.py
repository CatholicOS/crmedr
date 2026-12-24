import contextlib
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import extract_mentions as em  # noqa: E402

GAZETTEER = {"Cæsaréæ in Cappadócia": "Q48338", "Londínii in Anglia": "Q84"}
BASIL_TEXT = "Cæsaréæ in Cappadócia, commemorátio sancti Basilíi, magístri."
BASIL_PLACE = {"role": "burial", "la": "Cæsaréæ in Cappadócia", "it": "A Cesarea in Cappadocia", "source": "lead"}


def mentions_of(text, places=(), persons=(), notes=(), lang="la", qids=None):
    return em.eulogy_mentions(text, list(notes), list(places), list(persons), lang=lang,
                              place_qid=lambda it: GAZETTEER.get(it["la"]), person_qid=lambda n: (qids or {}).get(n))


class EulogyMentionsTest(unittest.TestCase):
    def test_a_place_and_a_person(self):
        ms, review, hows = mentions_of(BASIL_TEXT, [BASIL_PLACE], [{"name": "Basilius", "where": "text"}],
                                       qids={"Basilius": "Q19546"})
        s = BASIL_TEXT.index("Basilíi")
        self.assertEqual(ms, [
            {"kind": "place", "where": "text", "start": 0, "end": 21, "form": "Cæsaréæ in Cappadócia", "qid": "Q48338",
             "roles": [{"role": "burial"}]},
            {"kind": "person", "where": "text", "start": s, "end": s + 7, "form": "Basilíi", "name": "Basilius",
             "qid": "Q19546"},
        ])
        self.assertEqual(review, [])
        self.assertEqual(hows, [("place", True, "as printed"), ("person", True, "stem")])

    def test_an_italian_back_reference(self):
        place = {"role": "death", "la": "Londínii in Anglia", "it": "A Londra in Inghilterra", "source": "lead",
                 "via": "mr:0101-x"}
        ms, _, hows = mentions_of("Sempre a Londra, beato Tommaso, sacerdote.", [place], lang="it")
        self.assertEqual(ms, [{"kind": "place", "where": "text", "start": 0, "end": 15, "form": "Sempre a Londra",
                               "qid": "Q84", "roles": [{"role": "death"}]}])
        self.assertEqual(hows, [("place", True, "back-reference")])

    def test_a_curated_back_reference_beside_an_italian_only_place_keeps_its_qid(self):
        lead = {"role": "death", "la": "Londínii in Anglia", "it": "A Londra in Inghilterra", "source": "lead",
                "via": "mr:0101-x"}
        only_it = {"role": "burial", "it": "Fittocastro", "source": "curated"}
        text = "Sempre a Londra, beato Tommaso, sepolto a Fittocastro."
        ms = [{"kind": "place", "where": "text", "start": 0, "end": 15, "form": "Sempre a Londra", "qid": None}]
        qids = {"A Londra in Inghilterra": "Q84", "Fittocastro": "Q7"}
        em.curated_place_roles(ms, [lead, only_it], text, "it", lambda it: qids.get(it["it"]))
        self.assertEqual((ms[0]["qid"], ms[0]["roles"]), ("Q84", [{"role": "death"}]))

    def test_a_place_without_a_form_in_this_language_is_not_expected(self):
        place = {"role": "death", "la": "Romæ", "source": "lead"}
        self.assertEqual(mentions_of("A Roma, san Nemo.", [place], lang="it")[:2], ([], []))

    def test_a_footnote_person(self):
        notes = ["Quorum nómina: Nemárdus Fictin et Nemárdus Némau."]
        ms, _, _ = mentions_of("Nagasáki, sanctórum Nemárdi Fictin et sociórum.",
                               persons=[{"name": "Nemardus Nemau", "where": {"footnote": 1}}], notes=notes)
        self.assertEqual(ms[0]["where"], {"footnote": 1})
        self.assertEqual(notes[0][ms[0]["start"]:ms[0]["end"]], "Nemárdus Némau")

    def test_footnotes_count_from_one_in_printed_order_and_offsets_from_the_footnote(self):
        notes = ["Nemárdus Némau, presbýter.", "Inter quos: Nemárdus Némau et Fictínus Nemáki."]
        ms, _, _ = mentions_of("Nagasáki, sanctórum mártyrum.",
                               persons=[{"name": "Fictinus Nemaki", "where": {"footnote": 2}}], notes=notes)
        s = notes[1].index("Fictínus")
        self.assertEqual((ms[0]["where"], ms[0]["start"], ms[0]["end"]), ({"footnote": 2}, s, s + len("Fictínus Nemáki")))

    def test_longer_names_are_placed_first(self):
        text = "Romæ, beatórum Nemárdi a Fictúra Néma, presbýteri, et Némæ, vírginis."
        ms, review, _ = mentions_of(text, persons=[{"name": "Nema", "where": "text"},
                                                   {"name": "Nemardus a Fictura Nema", "where": "text"}])
        self.assertEqual([m["form"] for m in ms], ["Nemárdi a Fictúra Néma", "Némæ"])
        self.assertEqual(review, [])

    def test_of_two_names_as_long_a_decided_one_is_placed_first(self):
        text = "In Coréa, sancti Pauli Nem Nŭm-ka, mártyris."
        persons = [{"name": "Paulus Nem Num Ka", "where": "text"}, {"name": "Paulus Nem Nŭm-ka", "where": "text"}]
        ms, review, _ = mentions_of(text, persons=persons, qids={"Paulus Nem Nŭm-ka": "Q1"})
        self.assertEqual([(m["name"], m["qid"]) for m in ms], [("Paulus Nem Nŭm-ka", "Q1")])
        self.assertEqual([(r["op"], r["name"]) for r in review], [("add_mention", "Paulus Nem Num Ka")])

    def test_a_longer_undecided_name_still_comes_before_a_shorter_decided_one(self):
        text = "Romæ, beáti Nemárdi a Fictúra Néma, presbýteri."
        persons = [{"name": "Nema", "where": "text"}, {"name": "Nemardus a Fictura Nema", "where": "text"}]
        ms, review, _ = mentions_of(text, persons=persons, qids={"Nema": "Q2"})
        self.assertEqual([(m["name"], m["form"]) for m in ms], [("Nemardus a Fictura Nema", "Nemárdi a Fictúra Néma")])
        self.assertEqual([(r["op"], r["name"]) for r in review], [("add_mention", "Nema")])

    def test_a_person_inside_a_place_phrase_is_reviewed_as_a_mark_inside_the_place(self):
        # "In civitáte Sancti Ioánnis" may name a city, not the saint: the curator decides; the place stays.
        text = "In civitáte Sancti Ioánnis, commemorátio sanctórum mártyrum."
        ms, review, _ = mentions_of(text, [{"role": "cult", "la": "In civitáte Sancti Ioánnis", "source": "lead"}],
                                    [{"name": "Ioannes", "where": "text"}])
        self.assertEqual([m["kind"] for m in ms], ["place"])
        self.assertEqual([(r["op"], r["kind"], r["form"]) for r in review], [("add_mention", "person", "Ioánnis")])
        self.assertIn("inside the place", review[0]["reasoning"])

    def test_two_persons_inside_one_place_phrase_are_each_reviewed_and_nothing_is_removed(self):
        text = "In civitáte Sancti Ioánnis Páuli, commemorátio sanctórum."
        ms, review, _ = mentions_of(text, [{"role": "cult", "la": "In civitáte Sancti Ioánnis Páuli",
                                            "source": "lead"}],
                                    [{"name": "Ioannes", "where": "text"}, {"name": "Paulus", "where": "text"}])
        self.assertEqual([m["kind"] for m in ms], ["place"])
        self.assertEqual([r["op"] for r in review], ["add_mention", "add_mention"])
        adds = sorted((r["start"], r["end"]) for r in review)
        self.assertLessEqual(adds[0][1], adds[1][0])

    def test_an_italian_list_person_is_never_marked_outside_their_place_in_the_list(self):
        # Bo is listed between Annalisa and Carlotta (longer names, placed first): "Bo" before Annalisa is not
        # theirs to mark.
        note = "Bo, Annalisa, Carlotta."
        persons = [{"name": n, "where": {"footnote": 1}, "rank": i, "forms": [n]}
                   for i, n in enumerate(["Annalisa", "Bo", "Carlotta"])]
        ms, review, _ = mentions_of("Romæ, sanctórum.", persons=persons, notes=[note], lang="it")
        self.assertEqual(sorted(m["name"] for m in ms), ["Annalisa", "Carlotta"])
        self.assertEqual([r["name"] for r in review], ["Bo"])

    def test_a_place_inside_a_persons_italian_name_keeps_both_marks(self):
        text = "Ad Ascoli Piceno, beato Costanzo Sérvoli da Fabriano, sacerdote."
        ms, review, _ = mentions_of(text, [{"role": "birth", "la": "Fabriáno", "it": "Fabriano", "source": "record"}],
                                    [{"name": "Constantius de Fabriano Servoli", "where": "text",
                                      "forms": ["Costanzo Sérvoli da Fabriano"]}], lang="it")
        self.assertEqual(review, [])
        self.assertEqual(sorted((m["kind"], m["form"]) for m in ms),
                         [("person", "Costanzo Sérvoli da Fabriano"), ("place", "Fabriano")])

    def test_a_place_inside_a_persons_name_keeps_both_marks(self):
        text = "Romæ, beáti Ioánnis Fæsuláni, cognoménto Angélici, presbýteri."
        ms, review, _ = mentions_of(text, [{"role": "birth", "la": "Fæsuláni", "source": "record"}],
                                    [{"name": "Ioannes Faesulani Angelicus", "where": "text"}])
        self.assertEqual(review, [])
        # The name is cut at its joiner, as ever ("cognoménto" left out); the place lies inside the first piece.
        self.assertEqual(sorted((m["kind"], m["form"]) for m in ms),
                         [("person", "Angélici"), ("person", "Ioánnis Fæsuláni"), ("place", "Fæsuláni")])

    def test_an_unfound_person_is_reviewed_with_its_best_partial_match(self):
        text = "Romæ, beáti Nemárdi a Fictúra, presbýteri."
        ms, review, _ = mentions_of(text, persons=[{"name": "Nemardus Baptista", "where": "text"}])
        self.assertEqual(ms, [])
        self.assertEqual((review[0]["op"], review[0]["kind"], review[0]["name"], review[0]["form"]),
                         ("add_mention", "person", "Nemardus Baptista", "Nemárdi"))

    def test_a_person_with_no_match_at_all_has_no_span(self):
        _, review, _ = mentions_of("Romæ, sancti Nemo.", persons=[{"name": "Felix", "where": "text"}])
        self.assertEqual((review[0]["start"], review[0]["end"], review[0]["form"]), (None, None, None))

    def test_a_further_match_is_proposed_as_the_same_person_and_nothing_is_removed(self):
        text = "Romæ, sanctórum Felícis presbýteri et Felícis diáconi."
        ms, review, _ = mentions_of(text, persons=[{"name": "Felix", "where": "text"}])
        second = text.index("Felícis", text.index("Felícis") + 1)
        self.assertEqual([(m["start"], m["name"]) for m in ms], [(text.index("Felícis"), "Felix")])
        self.assertEqual([(r["op"], r["kind"], r["start"], r["name"]) for r in review],
                         [("add_mention", "person", second, "Felix")])
        self.assertNotIn("n", review[0])

    def test_an_unfound_place_is_reviewed(self):
        ms, review, _ = mentions_of("Romæ, beáti Nemo.", [{"role": "death", "la": "Londínii in Anglia",
                                                           "source": "lead"}])
        self.assertEqual(ms, [])
        self.assertEqual((review[0]["op"], review[0]["kind"], review[0]["start"]), ("add_mention", "place", None))
        self.assertEqual(review[0]["qid"], "Q84")

    def test_where_key(self):
        self.assertEqual((em.where_key("text"), em.where_key({"footnote": 2})), ("text", "footnote:2"))


class RepeatedNamesTest(unittest.TestCase):
    NOTE = "Quorum nómina: Felix, Emeritus; álius Felix, Rogatus; Felix."

    def test_persons_of_one_name_take_its_matches_in_order(self):
        persons = [{"name": "Felix", "where": {"footnote": 1}}, {"name": "Felix", "n": 2, "where": {"footnote": 1}},
                   {"name": "Felix", "n": 3, "where": {"footnote": 1}}]
        ms, review, _ = mentions_of("Romæ.", persons=persons, notes=[self.NOTE], qids={"Felix#2": "Q2"})
        starts = [i for i in range(len(self.NOTE)) if self.NOTE.startswith("Felix", i)]
        self.assertEqual([(m["start"], m.get("n"), m["qid"]) for m in ms],
                         [(starts[0], None, None), (starts[1], 2, "Q2"), (starts[2], 3, None)])
        self.assertEqual(list(ms[1]), ["kind", "where", "start", "end", "form", "name", "n", "qid"])
        self.assertEqual(review, [])

    def test_a_decided_second_person_does_not_take_the_first_match(self):
        persons = [{"name": "Felix", "where": {"footnote": 1}}, {"name": "Felix", "n": 2, "where": {"footnote": 1}}]
        ms, _, _ = mentions_of("Romæ.", persons=persons, notes=[self.NOTE], qids={"Felix#2": "Q2"})
        self.assertEqual([m.get("n") for m in sorted(ms, key=lambda m: m["start"])], [None, 2])

    def test_a_match_after_the_last_person_of_a_name_is_proposed_as_that_person(self):
        persons = [{"name": "Felix", "where": {"footnote": 1}}, {"name": "Felix", "n": 2, "where": {"footnote": 1}}]
        ms, review, _ = mentions_of("Romæ.", persons=persons, notes=[self.NOTE])
        third = self.NOTE.rindex("Felix")
        self.assertEqual(len(ms), 2)
        self.assertEqual([(r["op"], r["start"], r["name"], r["n"]) for r in review],
                         [("add_mention", third, "Felix", 2)])
        self.assertIn("matched again", review[0]["reasoning"])

    def test_a_footnote_person_of_the_name_does_not_hide_a_further_match_in_the_text(self):
        # Felix (the subject, in the text) and another Felix in a footnote: the text's last person of the
        # name is Felix 1, so the text's second "Felícis" is proposed as him.
        text = "Romæ, sanctórum Felícis et Felícis."
        persons = [{"name": "Felix", "where": "text"}, {"name": "Felix", "n": 2, "where": {"footnote": 1}}]
        ms, review, _ = mentions_of(text, persons=persons, notes=["Quorum nómina: álius Felix, Victor."])
        self.assertEqual([(m["where"], m.get("n")) for m in ms], [("text", None), ({"footnote": 1}, 2)])
        self.assertEqual([(r["op"], r["where"], r["start"], r["name"], r.get("n")) for r in review],
                         [("add_mention", "text", text.rindex("Felícis"), "Felix", None)])

    def test_a_person_named_again_by_the_first_name_alone_is_proposed_as_them(self):
        # 1201: "Cum eo … sancti Radúlphus et Alexánder" are Sherwin and Briant once more.
        text = "Londínii, sanctórum Edmúndi Campion et Radúlphi Sherwin. Cum eo passus est sanctus Radúlphus."
        persons = [{"name": "Edmundus Campion", "where": "text"}, {"name": "Radulphus Sherwin", "where": "text"}]
        ms, review, _ = mentions_of(text, persons=persons)
        self.assertEqual([m["form"] for m in ms], ["Edmúndi Campion", "Radúlphi Sherwin"])
        self.assertEqual([(r["op"], r["start"], r["form"], r["name"]) for r in review],
                         [("add_mention", text.rindex("Radúlphus"), "Radúlphus", "Radulphus Sherwin")])
        self.assertIn("matched again", review[0]["reasoning"])

    def test_the_first_name_alone_opening_a_sentence_is_proposed(self):
        text = "Commemorátio sanctórum Basilíi Magni et Gregórii Nazianzéni. Basilíus, epíscopus Cæsariénsis, óbiit."
        persons = [{"name": "Basilius Magnus", "where": "text"}, {"name": "Gregorius Nazianzenus", "where": "text"}]
        _, review, _ = mentions_of(text, persons=persons)
        self.assertEqual([(r["form"], r["name"]) for r in review], [("Basilíus", "Basilius Magnus")])

    def test_the_first_name_alone_in_a_name_not_the_persons_is_not_proposed(self):
        # The Virgin in an institute's name; the founder in an order's or a rule's; a religious name.
        for text in ("Romæ, beátæ Maríæ Dominicæ Mazzarello, quæ Institútum Filiárum Maríæ Auxiliatrícis fundávit.",
                     "Romæ, beátæ Maríæ Dominicæ Mazzarello, quæ beátæ Maríæ Vírginis præséntiam expérta est.",
                     "Romæ, beáti Ioánnis Grande, religiósi ex Ordine Sancti Ioánnis a Deo.",
                     "Romæ, sancti Benedícti Biscop, qui sub Régula sancti Benedícti vixit.",
                     "Romæ, beátæ Terésiæ Maríæ a Cruce, e Carmelítis a Sancta Terésia.",
                     # another John by his own surname (1019)
                     "Romæ, sancti Ioánnis de Brébeuf; qua die sanctus Ioánnes de la Lande occísus est."):
            name = {"Mar": "Maria Dominica Mazzarello", "Ioá": "Ioannes Grande", "Ben": "Benedictus Biscop",
                    "Ter": "Teresia Maria a Cruce"}[text.split(", ")[1].split()[1][:3]]
            if "Brébeuf" in text:
                name = "Ioannes de Brebeuf"
            with self.subTest(text=text):
                _, review, _ = mentions_of(text, persons=[{"name": name, "where": "text"}])
                self.assertEqual(review, [])

    def test_the_first_name_alone_before_another_surname_is_not_proposed(self):
        text = "Londínii, sancti Radúlphi Sherwin. Eódem die sanctus Radúlphus Smith passus est."
        _, review, _ = mentions_of(text, persons=[{"name": "Radulphus Sherwin", "where": "text"}])
        self.assertEqual(review, [])

    def test_the_first_name_alone_before_a_capitalized_title_is_proposed(self):
        # 0807: "Xystus Póntifex" is Xystus II again; a title is no surname.
        text = "Romæ, sancti Xysti papæ Secúndi. Xystus Póntifex, dum sacra peragébat, captus est."
        _, review, _ = mentions_of(text, persons=[{"name": "Xystus II", "where": "text"}])
        self.assertEqual([r["form"] for r in review], ["Xystus"])

    def test_a_first_name_two_persons_share_is_not_proposed_alone(self):
        text = "Londínii, sanctórum Ioánnis Speed et Ioánnis Larke. Ioánnes vero laicus erat."
        persons = [{"name": "Ioannes Speed", "where": "text"}, {"name": "Ioannes Larke", "where": "text"}]
        _, review, _ = mentions_of(text, persons=persons)
        self.assertEqual(review, [])

    def test_in_italian_the_first_word_of_the_form_it_was_found_under(self):
        text = "A Londra, santi Edmondo Campion e Rodolfo Sherwin. Con lui patì san Rodolfo."
        persons = [{"name": "Edmundus Campion", "where": "text", "forms": ["Edmondo Campion"]},
                   {"name": "Radulphus Sherwin", "where": "text", "forms": ["Rodolfo Sherwin"]}]
        _, review, _ = mentions_of(text, persons=persons, lang="it")
        self.assertEqual([(r["form"], r["name"]) for r in review], [("Rodolfo", "Radulphus Sherwin")])

    def test_a_further_match_found_at_another_step_is_proposed_too(self):
        # The first match is verbatim, the second only by stem: still a further match of the name.
        text = "Romæ, sanctus Felix, mártyr; ídem Felícis memória."
        ms, review, _ = mentions_of(text, persons=[{"name": "Felix", "where": "text"}])
        self.assertEqual([m["form"] for m in ms], ["Felix"])
        self.assertEqual([(r["op"], r["form"]) for r in review], [("add_mention", "Felícis")])

    def test_persons_of_one_name_take_its_matches_in_printed_order_whatever_the_case(self):
        # Felix 1 is printed in the ablative ("cum ... Felice"), before Felix 2 in the nominative: each
        # person of the name takes the next match in print, not the verbatim one first (issue #81).
        note = "Quorum nómina: Saturninus cum filio, id est Felíce; Dativus, Felix."
        persons = [{"name": "Felix", "where": {"footnote": 1}}, {"name": "Felix", "n": 2, "where": {"footnote": 1}}]
        ms, review, _ = mentions_of("Romæ.", persons=persons, notes=[note])
        self.assertEqual([(m["form"], m.get("n")) for m in ms], [("Felíce", None), ("Felix", 2)])
        self.assertEqual(review, [])

    def test_spellings_of_one_name_are_one_name(self):
        # Two martyrs whose names differ only in their accents: name_key folds them together, so
        # extract_persons numbers the second, and each keeps its own words.
        note = "Quorum nómina: Iosephus Tuấn, Petrus, Iosephus Tuân."
        persons = [{"name": "Iosephus Tuấn", "where": {"footnote": 1}},
                   {"name": "Iosephus Tuân", "n": 2, "where": {"footnote": 1}}]
        # Spellings of one name may differ in length ("Æmilia", "Aemilia"): still placed in n order.
        aemiliae = [{"name": "Æmilia", "where": {"footnote": 1}}, {"name": "Aemilia", "n": 2, "where": {"footnote": 1}}]
        ms = mentions_of("Romæ.", persons=aemiliae, notes=["Quorum nómina: Æmilia, Petrus, Æmilia."])[0]
        self.assertEqual([m.get("n") for m in ms], [None, 2])
        for qids in ({}, {"Iosephus Tuân#2": "Q2"}):
            ms, review, _ = mentions_of("Romæ.", persons=persons, notes=[note], qids=qids)
            self.assertEqual([(m["form"], m.get("n")) for m in ms], [("Iosephus Tuấn", None), ("Iosephus Tuân", 2)])
            self.assertEqual(review, [])


class ItalianBynamesTest(unittest.TestCase):
    """The Italian prints a person's other name after "o" (the Latin's seu) and a byname after
    "detto" (the Latin's cognomento): two pieces of one person, the joiner and its article unmarked."""

    def test_another_name_after_o_is_a_second_piece(self):
        text = "A Metz in Austrasia, san Goeríco o Abbone, vescovo, che succedette a sant’Arnolfo."
        ms, review, _ = mentions_of(text, persons=[{"name": "Goericus", "forms": ["Goerico"], "other_names": True,
                                                    "where": "text"}], lang="it")
        self.assertEqual([(m["form"], m["name"]) for m in ms], [("Goeríco", "Goericus"), ("Abbone", "Goericus")])
        self.assertEqual(review, [])

    def test_o_without_another_name_in_the_latin_joins_nothing(self):
        text = "A Roma, san Giovanni o Paolo, martire."
        ms, _, _ = mentions_of(text, persons=[{"name": "Ioannes", "forms": ["Giovanni"], "where": "text"}], lang="it")
        self.assertEqual([m["form"] for m in ms], ["Giovanni"])

    def test_a_byname_after_detto_is_a_second_piece_without_its_article(self):
        for text, forms, name, pieces in (
                ("A Ravenna, san Pietro, detto Crisologo, vescovo.", ["Pietro Crisologo"], "Petrus Chrysologus",
                 ["Pietro", "Crisologo"]),
                ("A Bourges, san Sulpicio, detto il Pio, vescovo.", ["Sulpicio il Pio"], "Sulpicius Pius",
                 ["Sulpicio", "Pio"]),
                ("Ad Alessandria, san Giuseppe, detto l’Innografo, sacerdote.", ["Giuseppe l’Innografo"],
                 "Iosephus Hymnographus", ["Giuseppe", "Innografo"])):
            ms, review, _ = mentions_of(text, persons=[{"name": name, "forms": forms, "where": "text"}], lang="it")
            self.assertEqual([m["form"] for m in ms], pieces, text)
            self.assertEqual({m["name"] for m in ms}, {name})
            self.assertEqual(review, [])

    def test_a_byname_with_its_own_other_name_is_three_pieces(self):
        text = "Nell’Uganda, san Mattia Kalemba, detto Mulumba o il Forte, martire."
        ms, _, _ = mentions_of(text, persons=[{"name": "Matthias Kalemba Mulumba", "forms": ["Mattia Kalemba"],
                                               "other_names": True, "where": "text"}], lang="it")
        self.assertEqual([m["form"] for m in ms], ["Mattia Kalemba", "Mulumba", "Forte"])


class VariantsTest(unittest.TestCase):
    def test_a_name_and_its_variant_are_two_pieces_of_one_person(self):
        # A mark covers name words only: "seu" is left unmarked, both pieces are Kinga.
        text = "In Polónia, sanctæ Kingæ seu Cunegúndis, vírginis."
        ms, review, hows = mentions_of(text, persons=[{"name": "Kinga", "also": ["Cunegundis"], "where": "text"}])
        self.assertEqual([(m["form"], m["name"]) for m in ms], [("Kingæ", "Kinga"), ("Cunegúndis", "Kinga")])
        self.assertEqual(review, [])
        self.assertEqual(len([h for h in hows if h[0] == "person"]), 1)  # one person found, in two pieces

    def test_a_name_across_cognomento_is_marked_without_it(self):
        text = "In monastério Horténsi, tránsitus sancti Martíni, cognoménto Sacerdótis, qui epíscopus."
        ms, review, _ = mentions_of(text, persons=[{"name": "Martinus Sacerdos", "where": "text"}])
        self.assertEqual([(m["form"], m["name"]) for m in ms],
                         [("Martíni", "Martinus Sacerdos"), ("Sacerdótis", "Martinus Sacerdos")])
        self.assertEqual(review, [])
        self.assertEqual(em.validate({"ed": {"mr:x": ms}}, lambda e, m, w: text), [])

    def test_a_byname_with_its_own_variant_is_three_pieces(self):
        text = "Constantinópoli, sancti Petri, cognoménto Apselámi seu Bálsami, presbýteri."
        ms, _, _ = mentions_of(text, persons=[{"name": "Petrus Apselamus", "also": ["Petrus Balsamus"],
                                               "where": "text"}])
        self.assertEqual([m["form"] for m in ms], ["Petri", "Apselámi", "Bálsami"])
        self.assertEqual({m["name"] for m in ms}, {"Petrus Apselamus"})

    def test_a_person_printed_only_under_a_variant_is_marked(self):
        text = "Romæ, sanctæ Cunegúndis, vírginis."
        ms, _, _ = mentions_of(text, persons=[{"name": "Kinga", "also": ["Cunegundis"], "where": "text"}])
        self.assertEqual([(m["form"], m["name"]) for m in ms], [("Cunegúndis", "Kinga")])

    def test_the_main_name_is_matched_before_a_variant(self):
        text = "Romæ, sanctæ Margarítæ, et sanctæ Marínæ, vírginum."
        ms, _, _ = mentions_of(text, persons=[{"name": "Marina", "also": ["Margarita"], "where": "text"}])
        self.assertEqual([m["form"] for m in ms], ["Marínæ"])

    def test_a_variant_already_marked_is_not_covered_twice(self):
        text = "Romæ, sanctórum Dativi seu Sanatóris et Sanatóris."
        persons = [{"name": "Sanator", "where": "text"}, {"name": "Dativus", "also": ["Sanator"], "where": "text"}]
        ms, _, _ = mentions_of(text, persons=persons)
        self.assertEqual(sorted(m["form"] for m in ms), ["Dativi", "Sanatóris"])
        self.assertEqual(em.validate({"ed": {"mr:x": ms}}, lambda e, m, w: text), [])

    def test_a_person_found_under_the_variant_is_marked_from_the_name_before_it(self):
        # "Mamántis" matches neither Mamas nor Mames; "Mamétis" matches Mames: the mark still
        # covers the whole phrase.
        text = "Cæsaréæ, sancti Mamántis seu Mamétis, mártyris."
        ms, _, _ = mentions_of(text, persons=[{"name": "Mamas", "also": ["Mames"], "where": "text"}])
        self.assertEqual([m["form"] for m in ms], ["Mamántis", "Mamétis"])

    def test_a_variant_never_takes_the_words_of_a_person_of_that_name(self):
        text = "Romæ, sanctórum Maximiáni et Maximi."
        persons = [{"name": "Maximianus", "also": ["Maximus"], "where": "text"}, {"name": "Maximus", "where": "text"}]
        ms, review, _ = mentions_of(text, persons=persons)
        self.assertEqual([(m["form"], m["name"]) for m in ms], [("Maximiáni", "Maximianus"), ("Maximi", "Maximus")])
        self.assertEqual(review, [])
        text = "Cæsaréæ, sancti Mamántis et Mamétis."
        persons = [{"name": "Mamas", "also": ["Mames"], "where": "text"}, {"name": "Mames", "where": "text"}]
        ms, _, _ = mentions_of(text, persons=persons)
        self.assertEqual([(m["form"], m["name"]) for m in ms], [("Mamétis", "Mames")])

    def test_a_footnote_mark_leaves_qui_et_out(self):
        note = "Quorum nómina: Dativus, qui et Sanator, Felix."
        ms, _, _ = mentions_of("Romæ.", persons=[{"name": "Dativus", "also": ["Sanator"], "where": {"footnote": 1}}],
                               notes=[note])
        self.assertEqual([m["form"] for m in ms], ["Dativus", "Sanator"])


ED = "martyrologium_romanum_2004"
PLACES = {"mr:0101-basilius": [BASIL_PLACE], "mr:0102-nemo": [{"role": "death", "la": "Romæ", "source": "lead"}]}
PERSONS = {"mr:0101-basilius": [{"name": "Basilius", "where": "text"}]}
ITEMS = {"mr:0101-basilius": {"Basilius": {"wikidata": "Q19546", "status": "auto"}}}
GAZ = {"Cæsaréæ in Cappadócia": {"wikidata": "Q48338", "status": "auto"}}


class BuildEditionTest(unittest.TestCase):
    def build(self, curated=None):
        return em.build_edition("la", {"mr:0101-basilius": BASIL_TEXT}, {}, PLACES, PERSONS, GAZ, ITEMS,
                                curated or {})

    def test_marks_counts_and_skips_eulogies_without_a_text(self):
        out, review, counts = self.build()
        self.assertEqual([m["form"] for m in out["mr:0101-basilius"]], ["Cæsaréæ in Cappadócia", "Basilíi"])
        self.assertEqual([m["qid"] for m in out["mr:0101-basilius"]], ["Q48338", "Q19546"])
        self.assertNotIn("mr:0102-nemo", out)
        self.assertEqual(counts["no_text"], ["mr:0102-nemo"])
        self.assertEqual(counts["expected"][("place", True)], 2)
        self.assertEqual(counts["found"][("person", True, "stem")], 1)

    def test_a_curated_eulogy_replaces_the_extraction_and_takes_its_qids(self):
        s = BASIL_TEXT.index("Basilíi")
        curated = {"mr:0101-basilius": [{"kind": "person", "where": "text", "start": s, "end": s + 7,
                                         "check": em.check("Basilíi"), "name": "Basilius", "qid": "Q1"}]}
        out, _, counts = self.build(curated)
        self.assertEqual(out["mr:0101-basilius"], [{"kind": "person", "where": "text", "start": s, "end": s + 7,
                                                    "form": "Basilíi", "name": "Basilius", "qid": "Q19546"}])
        self.assertEqual(counts["found"][("person", True, "curated")], 1)

    def test_a_curated_second_person_takes_the_qid_decided_for_its_key(self):
        text = "Romæ, sanctórum Felícis et Felícis."
        s = text.rindex("Felícis")
        curated = {"mr:0101-felix": [{"kind": "person", "where": "text", "start": s, "end": s + 7,
                                      "check": em.check("Felícis"), "name": "Felix", "n": 2, "qid": None}]}
        out, _, _ = em.build_edition("la", {"mr:0101-felix": text}, {}, {}, {}, {},
                                     {"mr:0101-felix": {"Felix": {"wikidata": "Q1", "status": "auto"},
                                                        "Felix#2": {"wikidata": "Q2", "status": "auto"}}},
                                     curated)
        self.assertEqual([(m["n"], m["qid"]) for m in out["mr:0101-felix"]], [(2, "Q2")])

    def test_a_curated_mark_naming_two_persons_takes_each_ones_qid(self):
        text = "Romæ, duóbus discípulis, quibus nomen Felix."
        s = text.rindex("Felix")
        curated = {"mr:0101-felix": [{"kind": "person", "where": "text", "start": s, "end": s + 5,
                                      "check": em.check("Felix"), "name": "Felix", "qid": None,
                                      "others": [{"name": "Felix", "n": 2, "qid": None}]}]}
        out, _, _ = em.build_edition("la", {"mr:0101-felix": text}, {}, {}, {}, {},
                                     {"mr:0101-felix": {"Felix": {"wikidata": "Q1", "status": "auto"},
                                                        "Felix#2": {"wikidata": "Q2", "status": "auto"}}},
                                     curated)
        m = out["mr:0101-felix"][0]
        self.assertEqual((m["qid"], m["others"]), ("Q1", [{"name": "Felix", "n": 2, "qid": "Q2"}]))

    def test_a_curated_eulogy_still_marks_a_person_its_list_lacks(self):
        # A curated list written before a person joined data/persons.json (Blandina, 2 June) keeps its marks;
        # the person it lacks is matched as in any other eulogy, beside them.
        text = "Lugdúni, sanctórum Pothíni et Blandínæ."
        s = text.index("Pothíni")
        curated = {"mr:0602-pothinus": [{"kind": "person", "where": "text", "start": s, "end": s + 7,
                                         "check": em.check("Pothíni"), "name": "Pothinus", "qid": None}]}
        persons = {"mr:0602-pothinus": [{"name": "Pothinus", "where": "text"}, {"name": "Blandina", "where": "text"}]}
        out, _, counts = em.build_edition("la", {"mr:0602-pothinus": text}, {}, {}, persons, {}, {}, curated)
        self.assertEqual([(m["name"], m["form"]) for m in out["mr:0602-pothinus"]],
                         [("Pothinus", "Pothíni"), ("Blandina", "Blandínæ")])
        self.assertEqual(counts["found"][("person", True, "curated")], 1)

    def test_a_person_the_curators_left_unmarked_stays_unmarked(self):
        text = "Lugdúni, sanctórum Pothíni et Blandínæ."
        persons = {"mr:0602-pothinus": [{"name": "Pothinus", "where": "text"}, {"name": "Blandina", "where": "text"}]}
        out, _, _ = em.build_edition("la", {"mr:0602-pothinus": text}, {}, {}, persons, {}, {},
                                     {"mr:0602-pothinus": []}, unmarked={"mr:0602-pothinus": [{"name": "Blandina"}]})
        self.assertEqual([m["name"] for m in out["mr:0602-pothinus"]], ["Pothinus"])

    def test_a_person_a_curated_list_lacks_may_nest_inside_a_curated_place(self):
        # A person inside a place phrase is marked inside it, one level deep, as elsewhere.
        text = "Romæ, in basílica Blandínæ."
        s = text.index("basílica")
        curated = {"mr:0602-y": [{"kind": "place", "where": "text", "start": s, "end": s + 17,
                                  "check": em.check("basílica Blandínæ"), "qid": None}]}
        persons = {"mr:0602-y": [{"name": "Blandina", "where": "text"}]}
        out, _, _ = em.build_edition("la", {"mr:0602-y": text}, {}, {}, persons, {}, {}, curated)
        self.assertEqual([(m["kind"], m["form"]) for m in out["mr:0602-y"]],
                         [("place", "basílica Blandínæ"), ("person", "Blandínæ")])

    def test_a_person_a_curated_list_lacks_is_not_marked_over_a_curated_mark(self):
        text = "Lugdúni, sanctórum Blandínæ."
        b = text.index("Blandínæ")
        curated = {"mr:0602-x": [{"kind": "person", "where": "text", "start": b, "end": b + 8,
                                  "check": em.check("Blandínæ"), "name": "Blandina", "qid": None}]}
        persons = {"mr:0602-x": [{"name": "Blandina", "where": "text"}, {"name": "Blandina", "n": 2, "where": "text"}]}
        out, _, _ = em.build_edition("la", {"mr:0602-x": text}, {}, {}, persons, {}, {}, curated)
        self.assertEqual([(m.get("name"), m.get("n")) for m in out["mr:0602-x"]], [("Blandina", None)])

    def test_a_curated_span_whose_check_fails_is_an_error(self):
        s = BASIL_TEXT.index("Basilíi")
        curated = {"mr:0101-basilius": [{"kind": "person", "where": "text", "start": s, "end": s + 7,
                                         "check": em.check("Basilii"), "name": "Basilius", "qid": None}]}
        out, _, _ = self.build(curated)
        errors = em.validate({ED: out}, lambda e, m, w: BASIL_TEXT)
        self.assertEqual(len(errors), 1)
        self.assertIn("mr:0101-basilius", errors[0])
        self.assertIn("does not pass its check", errors[0])


def person(start, end, form, name="Nemo"):
    return {"kind": "person", "where": "text", "start": start, "end": end, "form": form, "name": name, "qid": None}


class ValidateTest(unittest.TestCase):
    def errors(self, mentions, text="Romæ, sancti Nemínis."):
        return em.validate({"ed": {"mr:x": mentions}}, lambda e, m, w: text)

    def test_a_valid_mention(self):
        self.assertEqual(self.errors([person(13, 20, "Nemínis")]), [])

    def test_a_span_that_is_not_its_words_is_an_error(self):
        self.assertIn("does not pass its check", self.errors([person(0, 4, "Nemo")])[0])

    def test_overlaps_are_errors(self):
        self.assertIn("overlaps", self.errors([person(13, 20, "Nemínis"), person(13, 17, "Nemí")])[0])

    def test_a_place_inside_a_person_is_one_level_of_nesting(self):
        text = "Romæ, beáti Conrádi de Placéntia Confalonieri, eremítæ."
        p = person(12, 45, "Conrádi de Placéntia Confalonieri")
        inner = {"kind": "place", "where": "text", "start": 23, "end": 32, "form": "Placéntia", "qid": None}
        self.assertEqual(self.errors([p, inner], text), [])

    def test_partial_overlaps_same_kind_nesting_and_two_levels_are_errors(self):
        text = "Romæ, beáti Conrádi de Placéntia Confalonieri, eremítæ."
        p = person(12, 45, "Conrádi de Placéntia Confalonieri")
        def place(s, e):
            return {"kind": "place", "where": "text", "start": s, "end": e, "form": text[s:e], "qid": None}
        self.assertIn("overlaps", self.errors([p, place(6, 19)], text)[0])  # "beáti Conrádi": across its start
        self.assertIn("overlaps", self.errors([p, person(23, 32, "Placéntia")], text)[0])
        outer = place(6, 45)
        self.assertIn("overlaps", self.errors([outer, p, place(23, 32)], text)[0])

    def test_a_person_needs_a_name_and_a_place_has_none(self):
        nameless = dict(person(13, 20, "Nemínis"), name=None)
        self.assertIn("a person needs a name", self.errors([nameless])[0])

    def test_a_mark_may_name_other_persons(self):
        shared = dict(person(13, 20, "Nemínis"), others=[{"name": "Nemo", "n": 2, "qid": None}])
        self.assertEqual(self.errors([shared]), [])

    def test_the_other_persons_of_a_mark_are_named_distinct_persons(self):
        same = dict(person(13, 20, "Nemínis"), others=[{"name": "Nemo", "qid": None}])
        twice = dict(person(13, 20, "Nemínis"), others=[{"name": "Nemo", "n": 2, "qid": None}] * 2)
        nameless = dict(person(13, 20, "Nemínis"), others=[{"name": None, "qid": None}])
        place = {"kind": "place", "where": "text", "start": 0, "end": 4, "form": "Romæ", "qid": None,
                 "others": [{"name": "Nemo", "qid": None}]}
        for mention in (same, twice, nameless, place):
            self.assertIn("other persons", self.errors([mention])[0])

    def test_a_missing_footnote_is_an_error(self):
        m = dict(person(0, 4, "Nemo"), where={"footnote": 3})
        errors = em.validate({"ed": {"mr:x": [m]}}, lambda e, mrid, w: None)
        self.assertIn("has no text", errors[0])


class CheckTest(unittest.TestCase):
    def test_check_is_sha256_of_the_utf8_printed_words(self):
        self.assertEqual(em.check("Cæsaréæ"), hashlib.sha256("Cæsaréæ".encode("utf-8")).hexdigest()[:8])
        self.assertNotEqual(em.check("Cæsaréæ"), em.check("Caesareae"))
        self.assertRegex(em.check("Basilíi"), r"^[0-9a-f]{8}$")

    def test_a_span_over_a_surrogate_pair(self):
        text = "\U0001D510 Nemo"
        doc = json.loads(em.render_json({"ed": {"mr:x": [dict(person(0, 1, "\U0001D510"), name="X")]}},
                                        lambda e, m, w: text, None))
        m = doc["editions"]["ed"]["mr:x"][0]
        self.assertEqual((m["start"], m["end"]), (0, 2))
        self.assertEqual(m["check"], hashlib.sha256("\U0001D510".encode("utf-8")).hexdigest()[:8])
        self.assertEqual(em.from_file(m, text)["form"], "\U0001D510")


class RenderTest(unittest.TestCase):
    def test_offsets_are_utf16_the_words_are_a_check_and_the_texts_commit_is_recorded(self):
        text = "\U0001D510 Nemo"
        doc = json.loads(em.render_json({"ed": {"mr:x": [person(2, 6, "Nemo")]}}, lambda e, m, w: text, "abc123"))
        self.assertEqual(list(doc), ["$comment", "texts", "editions"])
        self.assertEqual(doc["texts"], {"commit": "abc123"})
        m = doc["editions"]["ed"]["mr:x"][0]
        self.assertEqual((m["start"], m["end"], m["check"]), (3, 7, em.check("Nemo")))
        self.assertEqual(list(m), ["kind", "where", "start", "end", "check", "name", "qid"])

    def test_a_second_person_keeps_n_in_the_file(self):
        text = "Romæ, sanctórum Felícis et Felícis."
        s = text.rindex("Felícis")
        m = {"kind": "person", "where": "text", "start": s, "end": s + 7, "form": "Felícis", "name": "Felix", "n": 2,
             "qid": None}
        self.assertEqual(list(em.to_file(m, text)), ["kind", "where", "start", "end", "check", "name", "n", "qid"])
        self.assertEqual(em.from_file(em.to_file(m, text), text), m)

    def test_a_mark_naming_several_persons_keeps_them_in_the_file(self):
        text = "Romæ, duóbus discípulis, quibus nomen Felix."
        s = text.rindex("Felix")
        m = {"kind": "person", "where": "text", "start": s, "end": s + 5, "form": "Felix", "name": "Felix",
             "qid": "Q1", "others": [{"name": "Felix", "n": 2, "qid": "Q2"}]}
        self.assertEqual(list(em.to_file(m, text)), ["kind", "where", "start", "end", "check", "name", "qid", "others"])
        self.assertEqual(em.from_file(em.to_file(m, text), text), m)

    def test_report(self):
        _, _, counts = em.build_edition("la", {"mr:0101-basilius": BASIL_TEXT}, {}, PLACES, PERSONS, GAZ, ITEMS, {})
        report = em.render_report({"martyrologium_romanum_2004": counts})
        self.assertIn("| Persons in the text | 1 | 1 | 100.0% | stem 1 |", report)
        self.assertIn("`mr:0102-nemo`", report)
        self.assertNotIn("Basilíi", report)

    def test_texts_commit_outside_git_is_none(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertIsNone(em.texts_commit(Path(d)))

    def test_every_curated_person_mark_names_a_person_of_its_eulogy(self):
        # A person renamed in data/persons.json is renamed in the curated lists too (the secular names of #116).
        root = Path(__file__).resolve().parent.parent / "data"
        curated = json.loads((root / "mentions_curated.json").read_text(encoding="utf-8"))
        persons = json.loads((root / "persons.json").read_text(encoding="utf-8"))["editions"][em.PERSONS_EDITION]
        stale = [f"{ed} {mrid}: {em.person_key(p)}"
                 for ed, by_id in curated["editions"].items() for mrid, ms in by_id.items()
                 for m in ms if m["kind"] == "person" for p in [m, *(m.get("others") or [])]
                 if em.person_key(p) not in {em.person_key(q) for q in persons.get(mrid, [])}]
        self.assertEqual(stale, [])

    def test_the_curated_file_carries_the_one_comment(self):
        curated = json.loads((Path(__file__).resolve().parent.parent / "data" / "mentions_curated.json")
                             .read_text(encoding="utf-8"))
        self.assertEqual(curated["$comment"], em.CURATED_COMMENT)


class FootnoteTest(unittest.TestCase):
    NOTES = {"mr:0101-basilius": ["Prima nota.", "Nemínis in nota."]}

    def test_source_text_numbers_footnotes_from_one(self):
        src = (self.texts(), self.NOTES)
        self.assertEqual(em.source_text(src, "mr:0101-basilius", {"footnote": 1}), "Prima nota.")
        self.assertEqual(em.source_text(src, "mr:0101-basilius", {"footnote": 2}), "Nemínis in nota.")
        self.assertIsNone(em.source_text(src, "mr:0101-basilius", {"footnote": 0}))
        self.assertIsNone(em.source_text(src, "mr:0101-basilius", {"footnote": 3}))
        self.assertIsNone(em.source_text(src, "mr:0102-nemo", {"footnote": 1}))
        self.assertEqual(em.source_text(src, "mr:0101-basilius", "text"), BASIL_TEXT)

    def texts(self):
        return {"mr:0101-basilius": BASIL_TEXT}

    def test_a_footnote_mention_is_relative_to_its_footnote(self):
        ms, _, hows = em.eulogy_mentions(BASIL_TEXT, self.NOTES["mr:0101-basilius"], [],
                                         [{"name": "Nemo", "where": {"footnote": 2}}], lang="la",
                                         place_qid=lambda it: GAZETTEER.get(it["la"]), person_qid=lambda n: None)
        self.assertEqual((ms[0]["where"], ms[0]["start"], ms[0]["form"]), ({"footnote": 2}, 0, "Nemínis"))
        self.assertEqual(hows, [("person", False, "stem")])

    def test_a_curated_footnote_mention_passes_through_build_and_render(self):
        curated = {"mr:0101-basilius": [{"kind": "person", "where": {"footnote": 2}, "start": 0, "end": 7,
                                         "check": em.check("Nemínis"), "name": "Nemo", "qid": None}]}
        out, _, counts = em.build_edition("la", self.texts(), self.NOTES, {}, {}, GAZ, {}, curated)
        self.assertEqual(out["mr:0101-basilius"][0]["form"], "Nemínis")
        self.assertEqual(counts["found"][("person", False, "curated")], 1)
        source = lambda e, m, w: em.source_text((self.texts(), self.NOTES), m, w)
        self.assertEqual(em.validate({ED: out}, source), [])
        doc = json.loads(em.render_json({ED: out}, source, None))
        m = doc["editions"][ED]["mr:0101-basilius"][0]
        self.assertEqual((m["where"], m["start"], m["end"], m["check"]),
                         ({"footnote": 2}, 0, 7, em.check("Nemínis")))


FICTURA = "Romæ, beáti Nemárdi a Fictúra, presbýteri."


class ReviewOpsTest(unittest.TestCase):
    def test_an_add_with_a_span(self):
        s = FICTURA.index("Nemárdi")
        review = {"mr:x": [{"op": "add_mention", "kind": "person", "where": "text", "start": s, "end": s + 7,
                            "form": "Nemárdi", "name": "Nemardus Baptista", "reasoning": "Nemardus Baptista was not found"}]}
        op = em.review_ops(ED, review, lambda e, m, w: FICTURA)[0]
        self.assertEqual(list(op), ["op", "id", "edition", "eulogy", "where", "start", "end", "form", "kind", "name",
                                    "context", "context_start", "reasoning", "decision", "edited"])
        self.assertEqual(op["id"], f"{ED}|mr:x|text|{s}")
        self.assertEqual(op["context"][op["start"] - op["context_start"]:][:7], "Nemárdi")
        self.assertEqual((op["decision"], op["edited"]), (None, None))

    def test_an_add_without_a_span_quotes_the_whole_text_and_ends_its_id_with_the_name(self):
        notes = "Quorum nómina: Paulus et Ioánnes."
        review = {"mr:x": [{"op": "add_mention", "kind": "person", "where": {"footnote": 2}, "start": None,
                            "end": None, "form": None, "name": "Felix", "reasoning": "Felix was not found"}]}
        op = em.review_ops(ED, review, lambda e, m, w: notes)[0]
        self.assertEqual(op["id"], f"{ED}|mr:x|footnote:2|Felix")
        self.assertEqual((op["start"], op["end"], op["form"], op["context"], op["context_start"]),
                         (None, None, None, notes, 0))

    def test_a_spanless_place_add_ends_its_id_with_its_qid(self):
        review = {"mr:x": [{"op": "add_mention", "kind": "place", "where": "text", "start": None, "end": None,
                            "form": None, "qid": "Q48338", "reasoning": "the place was not found"}]}
        op = em.review_ops(ED, review, lambda e, m, w: FICTURA)[0]
        self.assertEqual(op["id"], f"{ED}|mr:x|text|Q48338")
        self.assertNotIn("name", op)

    def test_a_spanless_place_add_without_a_qid_ends_its_id_with_place(self):
        review = {"mr:x": [{"op": "add_mention", "kind": "place", "where": "text", "start": None, "end": None,
                            "form": None, "qid": None, "reasoning": "the place was not found"}]}
        op = em.review_ops(ED, review, lambda e, m, w: FICTURA)[0]
        self.assertEqual(op["id"], f"{ED}|mr:x|text|place")

    def test_two_ops_at_one_offset_get_distinct_ids(self):
        review = {"mr:x": [
            {"op": "remove_mention", "kind": "place", "where": "text", "start": 0, "end": 4, "form": "Romæ",
             "reasoning": "x"},
            {"op": "add_mention", "kind": "person", "where": "text", "start": 0, "end": 4, "form": "Romæ",
             "name": "Roma", "reasoning": "y"}]}
        ids = [op["id"] for op in em.review_ops(ED, review, lambda e, m, w: FICTURA)]
        self.assertEqual(len(set(ids)), 2)
        self.assertEqual(ids[0], f"{ED}|mr:x|text|0")
        self.assertEqual(ids[1], f"{ED}|mr:x|text|0|add_mention")

    def test_an_add_for_a_second_person_carries_n_and_a_spanless_one_ends_its_id_with_the_key(self):
        notes = "Quorum nómina: Paulus et Ioánnes."
        review = {"mr:x": [{"op": "add_mention", "kind": "person", "where": {"footnote": 1}, "start": None,
                            "end": None, "form": None, "name": "Felix", "n": 2, "reasoning": "Felix was not found"}]}
        op = em.review_ops(ED, review, lambda e, m, w: notes)[0]
        self.assertEqual(op["id"], f"{ED}|mr:x|footnote:1|Felix#2")
        self.assertEqual((op["name"], op["n"]), ("Felix", 2))
        self.assertEqual(list(op)[9:11], ["name", "n"])

    def test_a_remove_has_a_kind_and_no_edited(self):
        review = {"mr:x": [{"op": "remove_mention", "kind": "place", "where": "text", "start": 0, "end": 4,
                            "form": "Romæ", "reasoning": "x"}]}
        op = em.review_ops(ED, review, lambda e, m, w: FICTURA)[0]
        self.assertEqual(op["kind"], "place")
        self.assertNotIn("edited", op)
        self.assertNotIn("name", op)

    def test_a_persons_add_shows_enough_text_after_it_for_the_whole_name(self):
        # Found in part ("Ioséphi"): the card must show the rest of the name to select it (#91 review).
        text = ("Almériæ ad litus Vandalíciæ Hispániæ regiónis, beatórum Ioséphi Cæcílii (Bonifátii) "
                "Rodríguez González, Theodemíri Ióachim, mártyrum.")
        s = text.index("Ioséphi")
        review = {"mr:x": [{"op": "add_mention", "kind": "person", "where": "text", "start": s, "end": s + 7,
                            "form": "Ioséphi", "name": "Iosephus Caecilius Bonifatius Rodriguez Gonzalez",
                            "reasoning": "not found"}]}
        op = em.review_ops(ED, review, lambda e, m, w: text)[0]
        self.assertIn("González", op["context"])

    def test_a_persons_add_shows_the_clause_to_its_end(self):
        # A printed name much longer than the person's (a religious name between): the card runs to the comma.
        text = ("Medellíni in Colúmbia, beátæ Láuræ a Sancta Catharína Senénsi Montoya y Upegui, vírginis, "
                "quæ Congregatiónem Sorórum Missionariárum fundávit.")
        s = text.index("Láuræ")
        review = {"mr:x": [{"op": "add_mention", "kind": "person", "where": "text", "start": s, "end": s + 5,
                            "form": "Láuræ", "name": "Laura Montoya y Upegui", "reasoning": "not found"}]}
        op = em.review_ops(ED, review, lambda e, m, w: text)[0]
        self.assertIn("Upegui,", op["context"])

    def test_the_context_is_words_around_the_span(self):
        text = "Alpha beta gamma delta " * 6 + "Nemo" + " epsilon zeta eta theta" * 6
        s = text.index("Nemo")
        ctx, at = em.context(text, s, s + 4)
        self.assertTrue(0 < at < s and s + 4 < at + len(ctx) < len(text))
        self.assertEqual(text[at:at + len(ctx)], ctx)
        self.assertEqual(text[at - 1], " ")


def write(path, doc):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")


ALLOWED_STRINGS = {"kind", "qid", "name", "check", "where", "role"}


def no_printed_words(doc):
    """Every string value of a mentions file that is not an id, QID, name, kind,
    check or where ("text"): the policy test. `form` must never appear."""
    found = []

    def walk(node, key=None):
        if isinstance(node, dict):
            for k, v in node.items():
                if k == "form":
                    found.append(("form", v))
                elif k not in ("$comment", "commit"):
                    walk(v, k)
        elif isinstance(node, list):
            for v in node:
                walk(v, key)
        elif isinstance(node, str) and key not in ALLOWED_STRINGS:
            found.append((key, node))

    walk(doc)
    return found


IT_TEXT = "A Cesarea in Cappadocia, san Basilio, vescovo."
IT_ED = "martyrologium_romanum_2004_it_IT"


def fixture(root, files=None):
    """A crmedr root and a texts checkout with one Latin and one Italian eulogy.
    `files` maps an edition to its {eulogy: text}, to replace those of the default."""
    repo, texts = root / "crmedr", root / "texts"
    write(repo / "data" / "places.json", {"places": PLACES})
    write(repo / "data" / "persons.json", {"editions": {ED: PERSONS}})
    write(repo / "data" / "gazetteer.json", {"places": GAZ})
    write(repo / "data" / "person_items.json", {"persons": ITEMS})
    (repo / "docs").mkdir(parents=True)
    files = files or {ED: {"mr:0101-basilius": BASIL_TEXT}, IT_ED: {"mr:0101-basilius": IT_TEXT}}
    for edition, by_id in files.items():
        for month in range(1, 13):
            write(texts / "data" / "editions" / edition / f"{month:02d}.json", by_id if month == 1 else {})
    return repo, texts


def run_main(argv):
    """em.main without its progress line in the test output."""
    with contextlib.redirect_stdout(io.StringIO()):
        em.main(argv)


class MainTest(unittest.TestCase):
    def test_writes_mentions_report_and_review(self):
        with tempfile.TemporaryDirectory() as d:
            repo, texts = fixture(Path(d))
            review = Path(d) / "private" / "mentions-review.json"
            review.parent.mkdir()
            run_main([str(texts), str(repo), "--review", str(review)])
            doc = json.loads((repo / "data" / "mentions.json").read_text(encoding="utf-8"))
            self.assertEqual(doc["texts"], {"commit": None})
            self.assertEqual([m["check"] for m in doc["editions"][ED]["mr:0101-basilius"]],
                             [em.check("Cæsaréæ in Cappadócia"), em.check("Basilíi")])
            # The Italian marks the person too, under the Italian form of the name (#97).
            self.assertEqual([m["check"] for m in doc["editions"][IT_ED]["mr:0101-basilius"]],
                             [em.check("A Cesarea in Cappadocia"), em.check("Basilio")])
            self.assertTrue((repo / "docs" / "mentions-report.md").exists())
            changeset = json.loads(review.read_text(encoding="utf-8"))
            self.assertEqual((changeset["schema"], changeset["operations"]), ("crmedr-changeset/v1", []))

    def test_mentions_json_holds_no_printed_words(self):
        with tempfile.TemporaryDirectory() as d:
            repo, texts = fixture(Path(d))
            run_main([str(texts), str(repo), "--review", str(Path(d) / "mentions-review.json")])
            doc = json.loads((repo / "data" / "mentions.json").read_text(encoding="utf-8"))
            self.assertEqual(no_printed_words(doc), [])
            self.assertEqual(doc["editions"][ED]["mr:0101-basilius"][1]["check"], em.check("Basilíi"))

    def test_the_review_path_is_required(self):
        with tempfile.TemporaryDirectory() as d:
            repo, texts = fixture(Path(d))
            with self.assertRaises(SystemExit):
                run_main([str(texts), str(repo)])
            self.assertFalse((repo / "data" / "mentions.json").exists())

    def test_a_review_path_inside_the_repository_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            repo, texts = fixture(Path(d))
            with self.assertRaises(SystemExit) as cm:
                run_main([str(texts), str(repo), "--review", str(repo / "data" / "mentions-review.json")])
            self.assertIn("outside the repository", str(cm.exception.code))

    def test_an_exported_change_set_inside_the_repository_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            repo, texts = fixture(Path(d))
            exported = repo / "data" / "mentions-review-exported.json"
            write(exported, {"operations": []})
            with self.assertRaises(SystemExit) as cm:
                run_main(["apply", str(exported), str(texts), str(repo), "--review", str(Path(d) / "r.json")])
            self.assertIn("outside the repository", str(cm.exception.code))
            self.assertFalse((repo / "data" / "mentions.json").exists())

    def test_a_text_filed_under_a_twin_is_recorded_under_the_twin(self):
        with tempfile.TemporaryDirectory() as d:
            # The persons and places belong to mr:0101-basilius; the editions file the text under its twin.
            files = {ED: {"mr:0614-basilius": BASIL_TEXT}, IT_ED: {"mr:0614-basilius": IT_TEXT}}
            repo, texts = fixture(Path(d), files)
            write(repo / "data" / "martyrology_ids.json", {"entries": [
                {"id": "mr:0101-basilius", "same_eulogy": ["mr:0614-basilius"]},
                {"id": "mr:0614-basilius", "deprecated": True}]})
            run_main([str(texts), str(repo), "--review", str(Path(d) / "mentions-review.json")])
            doc = json.loads((repo / "data" / "mentions.json").read_text(encoding="utf-8"))
            for edition in (ED, IT_ED):
                self.assertEqual(list(doc["editions"][edition]), ["mr:0614-basilius"])
            ms = doc["editions"][ED]["mr:0614-basilius"]
            self.assertEqual([m["check"] for m in ms], [em.check("Cæsaréæ in Cappadócia"), em.check("Basilíi")])
            s = BASIL_TEXT.index("Basilíi")  # offsets into the twin's text
            self.assertEqual((ms[1]["start"], ms[1]["end"], ms[1]["name"], ms[1]["qid"]), (s, s + 7, "Basilius", "Q19546"))
            report = (repo / "docs" / "mentions-report.md").read_text(encoding="utf-8")
            self.assertIn("`mr:0101-basilius` (as `mr:0614-basilius`)", report)
            self.assertNotIn("no text of their own in this edition: `mr:0101", report)

    def test_a_twin_with_mentions_of_its_own_is_left_alone(self):
        entries = [{"id": "mr:0101-a", "same_eulogy": ["mr:0614-b"]}]
        places, persons, twins, _ = em.file_under_twins(entries, {"mr:0614-b": "x"}, {"mr:0101-a": [1], "mr:0614-b": [2]}, {})
        self.assertEqual((twins, places), ({}, {"mr:0101-a": [1], "mr:0614-b": [2]}))

    def test_each_kind_is_filed_apart(self):
        # The twin names persons of its own but no place: the current eulogy's place is filed under it.
        entries = [{"id": "mr:0101-a", "same_eulogy": ["mr:0614-b"]}]
        place = {"role": "death", "la": "Fictópoli", "source": "lead"}
        places, persons, twins, person_twins = em.file_under_twins(entries, {"mr:0614-b": "x"}, {"mr:0101-a": [place]},
                                                                   {"mr:0101-a": [3], "mr:0614-b": [4]})
        # The place keeps the ID its gazetteer decision is scoped to.
        self.assertEqual((twins, places, persons),
                         ({"mr:0101-a": "mr:0614-b"}, {"mr:0614-b": [place | {"decided_as": "mr:0101-a"}]},
                          {"mr:0101-a": [3], "mr:0614-b": [4]}))
        # Only the place moved: the person decisions and the Latin marks stay with the current eulogy.
        self.assertEqual(person_twins, {})

    def test_a_text_filed_under_a_twin_reports_a_review_op_under_the_twin(self):
        with tempfile.TemporaryDirectory() as d:
            files = {ED: {"mr:0614-basilius": "Alia verba nulla."}, IT_ED: {}}
            repo, texts = fixture(Path(d), files)
            write(repo / "data" / "martyrology_ids.json", {"entries": [
                {"id": "mr:0101-basilius", "same_eulogy": ["mr:0614-basilius"]}]})
            review = Path(d) / "mentions-review.json"
            run_main([str(texts), str(repo), "--review", str(review)])
            ops = json.loads(review.read_text(encoding="utf-8"))["operations"]
            self.assertTrue(ops)
            self.assertEqual({op["eulogy"] for op in ops}, {"mr:0614-basilius"})
            self.assertTrue(all(op["id"].startswith(f"{ED}|mr:0614-basilius|") for op in ops))


def stored(kind, start, end, words, name=None, qid=None):
    """A mention as the data files hold it (UTF-16 offsets, check)."""
    m = {"kind": kind, "where": "text", "start": start, "end": end, "check": em.check(words)}
    if kind == "person":
        m["name"] = name
    m["qid"] = qid
    return m


class ApplyDecisionsTest(unittest.TestCase):
    MENTIONS = {ED: {"mr:x": [stored("place", 0, 4, "Romæ", qid="Q220"), stored("person", 13, 20, "Nemínis", "Nemo")]}}

    def op(self, op, decision="accept", **kw):
        return {"op": op, "edition": ED, "eulogy": "mr:x", "where": "text", "decision": decision, **kw}

    def test_accept_remove_edit_add_and_ignore_the_rest(self):
        exported = {"operations": [
            self.op("remove_mention", kind="person", start=13, end=20, form="Nemínis"),
            self.op("add_mention", "edit", kind="person", name="Nemo", start=None, end=None, form=None,
                    edited={"start": 13, "end": 17, "form": "Nemí"}),
            self.op("remove_mention", "reject", kind="place", start=0, end=4, form="Romæ"),
            {"op": "resolve_person", "decision": "accept"},
        ]}
        curated = {}
        applied, errors = em.apply_decisions(curated, self.MENTIONS, exported)
        self.assertEqual((applied, errors), (2, []))
        self.assertEqual([(m["start"], m.get("name")) for m in curated[ED]["mr:x"]], [(0, None), (13, "Nemo")])
        # The added mention waits for apply to check it against the texts.
        self.assertEqual((curated[ED]["mr:x"][1]["form"], "check" in curated[ED]["mr:x"][1]), ("Nemí", False))
        self.assertEqual(len(self.MENTIONS[ED]["mr:x"]), 2)  # the input is not changed

    def test_a_rejection_curates_the_eulogy_as_it_stands(self):
        # So the proposal it rejects is not made again; the eulogy's marks are kept.
        exported = {"operations": [self.op("add_mention", "reject", kind="person", name="Nemo", start=30, end=35,
                                           form="Nemo")]}
        curated = {}
        applied, errors = em.apply_decisions(curated, self.MENTIONS, exported)
        self.assertEqual((applied, errors), (0, []))
        self.assertEqual(curated[ED]["mr:x"], self.MENTIONS[ED]["mr:x"])

    def test_a_curated_eulogy_never_copies_its_event_marks(self):
        # Events come from data/events_curated.json at every extraction; a copy in the curated entry
        # would be marked again over itself (mr:0210-petrus-fremond-et-socii, the French Revolution).
        mentions = {ED: {"mr:x": [stored("place", 0, 4, "Romæ", qid="Q220"), stored("event", 30, 40, "persecutio", qid="Q1"),
                                  stored("person", 13, 20, "Nemínis", "Nemo")]}}
        for decision in ("accept", "reject"):
            curated = {}
            em.apply_decisions(curated, mentions, {"operations": [
                self.op("add_mention", decision, kind="person", name="Alius", start=50, end=55, form="Alius")]})
            self.assertNotIn("event", [m["kind"] for m in curated[ED]["mr:x"]], decision)

    def test_an_added_second_person_keeps_n(self):
        exported = {"operations": [self.op("add_mention", kind="person", name="Nemo", n=2, start=13, end=20,
                                           form="Nemínis")]}
        mentions = {ED: {"mr:x": [stored("place", 0, 4, "Romæ", qid="Q220")]}}
        curated = {}
        em.apply_decisions(curated, mentions, exported)
        added = curated[ED]["mr:x"][1]
        self.assertEqual((added["name"], added["n"]), ("Nemo", 2))

    def test_an_added_mark_keeps_the_other_persons_it_names(self):
        exported = {"operations": [self.op("add_mention", kind="person", name="Nemo", start=13, end=20,
                                           form="Nemínis", others=[{"name": "Nemo", "n": 2}])]}
        mentions = {ED: {"mr:x": [stored("place", 0, 4, "Romæ", qid="Q220")]}}
        curated = {}
        em.apply_decisions(curated, mentions, exported)
        self.assertEqual(curated[ED]["mr:x"][1]["others"], [{"name": "Nemo", "n": 2, "qid": None}])

    def test_set_span_with_an_edit(self):
        exported = {"operations": [self.op("set_span", "edit", kind="place", **{"from": {"start": 0, "end": 4},
                                            "to": {"start": 0, "end": 3, "form": "Rom"}},
                                            edited={"start": 0, "end": 5, "form": "Romæ,"})]}
        curated = {}
        em.apply_decisions(curated, self.MENTIONS, exported)
        moved = curated[ED]["mr:x"][0]
        self.assertEqual((moved["start"], moved["end"], moved["form"], "check" in moved), (0, 5, "Romæ,", False))

    def test_an_added_mention_needs_a_span(self):
        exported = {"operations": [self.op("add_mention", kind="person", name="Felix", start=None, end=None,
                                           form=None)]}
        applied, errors = em.apply_decisions({}, self.MENTIONS, exported)
        self.assertEqual(applied, 0)
        self.assertIn("needs a span", errors[0])

    def test_an_operation_on_a_mention_that_is_not_there_is_an_error(self):
        exported = {"operations": [self.op("remove_mention", kind="place", start=1, end=4, form="omæ")]}
        applied, errors = em.apply_decisions({}, self.MENTIONS, exported)
        self.assertEqual(applied, 0)
        self.assertIn("no such mention", errors[0])

    def test_removing_a_persons_last_mark_records_them_as_unmarked(self):
        unmarked = {}
        em.apply_decisions({}, self.MENTIONS, {"operations": [
            self.op("remove_mention", kind="person", start=13, end=20, form="Nemínis")]}, unmarked)
        self.assertEqual(unmarked, {ED: {"mr:x": [{"name": "Nemo"}]}})

    def test_a_rejected_mark_records_its_person_as_unmarked_and_an_accepted_one_clears_it(self):
        unmarked = {}
        reject = self.op("add_mention", "reject", kind="person", name="Felix", n=2, start=30, end=35, form="Felix")
        em.apply_decisions({}, self.MENTIONS, {"operations": [reject]}, unmarked)
        self.assertEqual(unmarked, {ED: {"mr:x": [{"name": "Felix", "n": 2}]}})
        accept = self.op("add_mention", kind="person", name="Felix", n=2, start=30, end=35, form="Felix")
        em.apply_decisions({}, self.MENTIONS, {"operations": [accept]}, unmarked)
        self.assertEqual(unmarked, {})

    def test_a_curated_eulogy_is_edited_where_it_stands(self):
        curated = {ED: {"mr:x": [stored("place", 0, 4, "Romæ")]}}
        em.apply_decisions(curated, self.MENTIONS, {"operations": [
            self.op("remove_mention", kind="place", start=0, end=4, form="Romæ")]})
        self.assertEqual(curated[ED]["mr:x"], [])


class ApplyCommandTest(unittest.TestCase):
    def applied(self, d, operations, files=None):
        """Extract, then apply `operations` through main; the repo and the curated file's content."""
        repo, texts = fixture(Path(d), files)
        review = Path(d) / "mentions-review.json"
        run_main([str(texts), str(repo), "--review", str(review)])
        exported = Path(d) / "exported.json"
        write(exported, {"operations": operations})
        run_main(["apply", str(exported), str(texts), str(repo), "--review", str(review)])
        curated = json.loads((repo / "data" / "mentions_curated.json").read_text(encoding="utf-8"))
        return repo, curated

    def test_apply_writes_the_curated_file_and_extracts_again(self):
        with tempfile.TemporaryDirectory() as d:
            s = BASIL_TEXT.index("Basilíi")
            repo, curated = self.applied(d, [{"op": "remove_mention", "edition": ED, "eulogy": "mr:0101-basilius",
                                              "where": "text", "kind": "person", "start": s, "end": s + 7,
                                              "form": "Basilíi", "decision": "accept"}])
            self.assertEqual(curated["$comment"], em.CURATED_COMMENT)
            self.assertEqual([m["kind"] for m in curated["editions"][ED]["mr:0101-basilius"]], ["place"])
            self.assertEqual(no_printed_words(curated), [])
            doc = json.loads((repo / "data" / "mentions.json").read_text(encoding="utf-8"))
            self.assertEqual([m["kind"] for m in doc["editions"][ED]["mr:0101-basilius"]], ["place"])

    def test_apply_computes_the_check_from_the_texts(self):
        with tempfile.TemporaryDirectory() as d:
            s = BASIL_TEXT.index("Basilíi")
            _, curated = self.applied(d, [{"op": "set_span", "edition": ED, "eulogy": "mr:0101-basilius",
                                           "where": "text", "kind": "person", "from": {"start": s, "end": s + 7},
                                           "to": {"start": s, "end": s + 8, "form": "Basilíi,"},
                                           "decision": "accept"}])
            moved = curated["editions"][ED]["mr:0101-basilius"][1]
            self.assertEqual(list(moved), ["kind", "where", "start", "end", "check", "name", "qid"])
            self.assertEqual((moved["end"], moved["check"]), (s + 8, em.check("Basilíi,")))
            self.assertEqual(no_printed_words(curated), [])

    def test_a_decision_on_a_twin_filed_eulogy_checks_its_span_in_the_twin_text(self):
        with tempfile.TemporaryDirectory() as d:
            files = {ED: {"mr:0614-basilius": BASIL_TEXT}, IT_ED: {"mr:0614-basilius": IT_TEXT}}
            ids = Path(d) / "crmedr" / "data" / "martyrology_ids.json"
            write(ids, {"entries": [{"id": "mr:0101-basilius", "same_eulogy": ["mr:0614-basilius"]},
                                    {"id": "mr:0614-basilius", "deprecated": True}]})
            s = BASIL_TEXT.index("Basilíi")
            _, curated = self.applied(d, [{"op": "set_span", "edition": ED, "eulogy": "mr:0614-basilius",
                                           "where": "text", "kind": "person", "from": {"start": s, "end": s + 7},
                                           "to": {"start": s, "end": s + 8, "form": "Basilíi,"},
                                           "decision": "accept"}], files)
            self.assertEqual(curated["editions"][ED]["mr:0614-basilius"][1]["check"], em.check("Basilíi,"))

    def test_an_apply_that_breaks_a_span_writes_nothing(self):
        with tempfile.TemporaryDirectory() as d:
            repo, texts = fixture(Path(d))
            exported = Path(d) / "exported.json"
            write(exported, {"operations": [{"op": "add_mention", "edition": ED, "eulogy": "mr:0101-basilius",
                                             "where": "text", "kind": "person", "name": "Nemo", "start": 0,
                                             "end": 4, "form": "Nemo", "decision": "accept"}]})
            with self.assertRaises(SystemExit):
                run_main(["apply", str(exported), str(texts), str(repo), "--review", str(Path(d) / "r.json")])
            self.assertFalse((repo / "data" / "mentions_curated.json").exists())


class PlaceRolesTest(unittest.TestCase):
    def mentions(self, text, places):
        ms, review, _ = em.eulogy_mentions(text, [], places, [], lang="la",
                                           place_qid=lambda la: None, person_qid=lambda k: None)
        return [m for m in ms if m["kind"] == "place"], review

    def test_lead_and_body_roles(self):
        ms, review = self.mentions("Fictopoli, sancti Ficti, qui Romæ natus est.",
                                   [{"role": "death", "la": "Fictopoli", "source": "lead"},
                                    {"role": "birth", "la": "Romæ", "source": "curated", "person": "Fictus"}])
        self.assertEqual([(m["form"], m["roles"]) for m in ms],
                         [("Fictopoli", [{"role": "death"}]), ("Romæ", [{"role": "birth", "name": "Fictus"}])])
        self.assertEqual(review, [])

    def test_two_items_on_one_printing_share_a_mention(self):
        ms, review = self.mentions("Fictopoli, sancti Ficti, qui Romæ natus et sepultus est.",
                                   [{"role": "death", "la": "Fictopoli", "source": "lead"},
                                    {"role": "birth", "la": "Romæ", "source": "curated"},
                                    {"role": "burial", "la": "Romæ", "source": "curated"}])
        self.assertEqual([m["roles"] for m in ms], [[{"role": "death"}], [{"role": "birth"}, {"role": "burial"}]])
        self.assertEqual(review, [])

    def test_occurrence_picks_the_printing(self):
        ms, _ = self.mentions("Romæ, sancti Ficti, qui Romæ natus est.",
                              [{"role": "death", "la": "Romæ", "source": "lead"},
                               {"role": "birth", "la": "Romæ", "source": "curated", "occurrence": 2}])
        self.assertEqual([(m["start"], m["roles"][0]["role"]) for m in ms], [(0, "death"), (24, "birth")])

    def test_unfound_body_place_is_proposed(self):
        _, review = self.mentions("Fictopoli, sancti Ficti.",
                                  [{"role": "death", "la": "Fictopoli", "source": "lead"},
                                   {"role": "birth", "la": "Romæ", "source": "curated"}])
        self.assertEqual([(r["op"], r["kind"]) for r in review], [("add_mention", "place")])

    def test_curated_mentions_take_roles_by_printing(self):
        text = "Romæ, sancti Ficti, qui Romæ natus est."
        ms = [{"kind": "place", "where": "text", "start": 0, "end": 4, "form": "Romæ", "qid": None},
              {"kind": "place", "where": "text", "start": 24, "end": 28, "form": "Romæ", "qid": None}]
        items = [{"role": "death", "la": "Romæ", "source": "lead"},
                 {"role": "birth", "la": "Romæ", "source": "curated", "occurrence": 2}]
        self.assertEqual(em.curated_place_roles(ms, items, text, "la"), [])
        self.assertEqual([m["roles"] for m in ms], [[{"role": "death"}], [{"role": "birth"}]])

    def test_a_curated_eulogy_missing_a_body_place_not_printed_is_proposed(self):
        text = "Romæ, sancti Ficti, qui Lutetiæ natus est."
        ms = [{"kind": "place", "where": "text", "start": 0, "end": 4, "form": "Romæ", "qid": None}]
        items = [{"role": "death", "la": "Romæ", "source": "lead"},
                 {"role": "birth", "la": "Parisiis", "source": "curated"}]
        review = em.curated_place_roles(ms, items, text, "la")
        self.assertEqual([(r["op"], r["kind"]) for r in review], [("add_mention", "place")])
        self.assertEqual(ms[0]["roles"], [{"role": "death"}])

    def test_a_curated_eulogy_marks_a_decided_body_place_printed_free(self):
        text = "Romæ, sancti Ficti, qui Parisiis natus est."
        ms = [{"kind": "place", "where": "text", "start": 0, "end": 4, "form": "Romæ", "qid": None}]
        items = [{"role": "death", "la": "Romæ", "source": "lead"},
                 {"role": "birth", "la": "Parisiis", "source": "curated"}]
        qids = {"Parisiis": "Q90"}
        self.assertEqual(em.curated_place_roles(ms, items, text, "la", lambda it: qids.get(it["la"])), [])
        self.assertEqual(ms[1], {"kind": "place", "where": "text", "start": 24, "end": 32, "form": "Parisiis",
                                 "qid": "Q90", "roles": [{"role": "birth"}]})

    def test_a_decided_body_place_inside_a_persons_mark_is_marked_inside_it(self):
        text = "Romæ, sancti Conradi de Placentia, qui natus est."
        ms = [{"kind": "place", "where": "text", "start": 0, "end": 4, "form": "Romæ", "qid": None},
              {"kind": "person", "where": "text", "start": 13, "end": 33, "form": "Conradi de Placentia",
               "name": "Conradus", "qid": None}]
        items = [{"role": "death", "la": "Romæ", "source": "lead"},
                 {"role": "birth", "la": "Placentia", "source": "curated"}]
        review = em.curated_place_roles(ms, items, text, "la", lambda it: {"Placentia": "Q13362"}.get(it["la"]))
        self.assertEqual(review, [])
        self.assertEqual([(m["kind"], m["start"], m["end"], m.get("qid")) for m in ms[2:]],
                         [("place", 24, 33, "Q13362")])

    def test_a_decided_place_phrase_holding_a_persons_mark_is_marked_around_it(self):
        text = "Dedicatio basilicae Sancti Michaelis via Salaria, ubi colitur."
        ms = [{"kind": "person", "where": "text", "start": 27, "end": 36, "form": "Michaelis",
               "name": "Michael", "qid": None}]
        items = [{"role": "cult", "la": "basilicae Sancti Michaelis via Salaria", "source": "curated"}]
        review = em.curated_place_roles(ms, items, text, "la", lambda it: {"basilicae Sancti Michaelis via Salaria": "Q1"}.get(it["la"]))
        self.assertEqual(review, [])
        self.assertEqual([(m["kind"], m["form"]) for m in ms[1:]], [("place", "basilicae Sancti Michaelis via Salaria")])

    def test_a_decided_body_place_inside_another_place_is_proposed_at_its_printing(self):
        text = "In civitate Placentiae, sancti Conradi, qui natus est."
        ms = [{"kind": "place", "where": "text", "start": 0, "end": 22, "form": "In civitate Placentiae", "qid": None},
              {"kind": "person", "where": "text", "start": 31, "end": 38, "form": "Conradi",
               "name": "Conradus", "qid": None}]
        items = [{"role": "death", "la": "In civitate Placentiae", "source": "lead"},
                 {"role": "birth", "la": "Placentiae", "source": "curated"}]
        review = em.curated_place_roles(ms, items, text, "la", lambda it: {"Placentiae": "Q13362"}.get(it["la"]))
        self.assertEqual([(r["start"], r["end"], r["form"], r["qid"]) for r in review], [(12, 22, "Placentiae", "Q13362")])
        self.assertIn("inside the mark of In civitate Placentiae", review[0]["reasoning"])
        self.assertEqual(len(ms), 2)

    def test_file_round_trip_keeps_roles(self):
        m = {"kind": "place", "where": "text", "start": 0, "end": 4, "form": "Romæ", "qid": "Q220",
             "roles": [{"role": "birth", "name": "Fictus", "n": 2}]}
        out = em.to_file(m, "Romæ natus")
        self.assertEqual(list(out), ["kind", "where", "start", "end", "check", "qid", "roles"])
        self.assertEqual(em.from_file(out, "Romæ natus")["roles"], m["roles"])

    def test_validate_rejects_an_unknown_role(self):
        m = {"kind": "place", "where": "text", "start": 0, "end": 4, "form": "Romæ", "qid": None,
             "roles": [{"role": "nativity"}]}
        errors = em.validate({"la": {"mr:0101-a": [m]}}, lambda e, i, w: "Romæ natus")
        self.assertTrue(any("role" in e for e in errors), errors)



class EventTest(unittest.TestCase):
    TEXT = "Sollemnitas, quam Patres in Concílio Ephesíno Theotókon acclamavérunt."
    PLACE = {"kind": "place", "where": "text", "start": 37, "end": 45, "form": "Ephesíno", "qid": "Q47611",
             "roles": [{"role": "mention"}]}

    def test_an_event_marks_its_whole_phrase_and_the_place_inside_it_goes(self):
        ms, errors = em.with_events([dict(self.PLACE)], [{"la": "Concílio Ephesíno", "it": "Concilio di Efeso",
                                                          "qid": "Q184332"}], lambda w: self.TEXT, "la")
        self.assertEqual(errors, [])
        self.assertEqual(ms, [{"kind": "event", "where": "text", "start": 28, "end": 45, "form": "Concílio Ephesíno",
                               "qid": "Q184332"}])

    def test_an_event_that_keeps_its_places_holds_the_place_mark_inside_it(self):
        ms, errors = em.with_events([dict(self.PLACE)], [{"la": "Concílio Ephesíno", "qid": "Q184332",
                                                          "keep_places": True}], lambda w: self.TEXT, "la")
        self.assertEqual(errors, [])
        self.assertEqual([m["kind"] for m in ms], ["event", "place"])
        self.assertEqual(ms[1], self.PLACE)
        self.assertEqual(em.validate({"ed": {"mr:x": ms}}, lambda e, i, w: self.TEXT), [])

    def test_an_event_phrase_not_printed_is_an_error(self):
        _, errors = em.with_events([], [{"la": "Concílio Nicǽno", "it": "Concilio di Nicea", "qid": "Q133331"}],
                                   lambda w: self.TEXT, "la")
        self.assertEqual(len(errors), 1)
        self.assertIn("Concílio Nicǽno", errors[0])

    def test_an_event_has_no_name_and_no_roles(self):
        ev = {"kind": "event", "where": "text", "start": 28, "end": 45, "form": "Concílio Ephesíno", "qid": "Q184332"}
        check = lambda m: em.validate({"ed": {"mr:x": [m]}}, lambda e, i, w: self.TEXT)
        self.assertEqual(check(ev), [])
        self.assertTrue(check(dict(ev, name="Ephesus")))
        self.assertTrue(check(dict(ev, roles=[{"role": "mention"}])))

    def test_the_report_counts_the_events(self):
        from collections import Counter
        counts = {"expected": Counter({("event", True): 2}), "found": Counter({("event", True, "curated"): 2}),
                  "review": Counter(), "no_text": []}
        self.assertIn("| Events in the text | 2 | 2 | 100.0% | curated 2 |", em.render_report({"ed": counts}))

    def test_an_event_round_trips_through_the_file_without_name_or_roles(self):
        ev = {"kind": "event", "where": "text", "start": 28, "end": 45, "form": "Concílio Ephesíno", "qid": "Q184332"}
        out = em.to_file(ev, self.TEXT)
        self.assertEqual(list(out), ["kind", "where", "start", "end", "check", "qid"])
        self.assertEqual(em.from_file(out, self.TEXT), ev)


def mentioned_mark(src, phrase, where="text", nth=0):
    """A mentioned person's mark as data/persons_mentioned.json holds it: UTF-16 offsets and the check."""
    s = -1
    for _ in range(nth + 1):
        s = src.index(phrase, s + 1)
    return {"where": where, "start": em.utf16(src, s), "end": em.utf16(src, s + len(phrase)), "check": em.check(phrase)}


class MentionedPersonsTest(unittest.TestCase):
    """Persons a eulogy only mentions (data/persons_mentioned.json, #230): marked on their stored spans,
    with role "mentioned" and the eulogies that commemorate the same item."""
    TEXT = "Laude Pompéia, sancti Bassiáni, qui ab Ambrósio Mediolanénsi ordinátus est."
    HENRY = "Henríci regis uxor, quæ post mortem Henríci Confúgiam venit."

    @staticmethod
    def person(name, la, it=None, **kw):
        return {"name": name, "where": "text", **kw, "marks": {"la": la, **({"it": it} if it is not None else {})}}

    def test_a_mentioned_person_is_marked_on_its_span(self):
        text = self.TEXT
        ms = em.with_mentioned_marks([], [self.person("Ambrosius", [mentioned_mark(text, "Ambrósio Mediolanénsi")])],
                                     {"text": text}.get, "la", person_qid=lambda p: "Q43746",
                                     commemorated={"Q43746": ["mr:1207-ambrosius"]})
        self.assertEqual([(text[m["start"]:m["end"]], m["form"], m["role"], m["commemorated_in"]) for m in ms],
                         [("Ambrósio Mediolanénsi", "Ambrósio Mediolanénsi", "mentioned", ["mr:1207-ambrosius"])])

    def test_the_offsets_are_utf16_code_units(self):
        text = "\U0001d504 ab Ambrósio"  # one code point, two UTF-16 code units, before the name
        ms = em.with_mentioned_marks([], [self.person("Ambrosius", [mentioned_mark(text, "Ambrósio")])],
                                     {"text": text}.get, "la", person_qid=lambda p: None, commemorated={})
        self.assertEqual([(m["start"], m["form"]) for m in ms], [(text.index("Ambrósio"), "Ambrósio")])

    def test_two_marks_of_one_person(self):
        marks = [mentioned_mark(self.HENRY, "Henríci"), mentioned_mark(self.HENRY, "Henríci", nth=1)]
        ms = em.with_mentioned_marks([], [self.person("Henricus", marks)], {"text": self.HENRY}.get, "la",
                                     person_qid=lambda p: "Q103556",
                                     commemorated={"Q103556": ["mr:0713-henricus-imperator"]})
        self.assertEqual([m["start"] for m in ms], [0, self.HENRY.index("Henríci", 1)])
        self.assertTrue(all(m["name"] == "Henricus" and m["qid"] == "Q103556" for m in ms))

    def test_a_mark_failing_its_check_is_an_error(self):
        # CodeRabbit #271: the check ties the stored span to the printed words, as for curated marks.
        errors = []
        bad = dict(mentioned_mark(self.HENRY, "Henríci"), check=em.check("Henríco"))
        ms = em.with_mentioned_marks([], [self.person("Henricus", [bad, mentioned_mark(self.HENRY, "Henríci", nth=1)])],
                                     {"text": self.HENRY}.get, "la", person_qid=lambda p: None, commemorated={},
                                     errors=errors)
        self.assertEqual(len(ms), 1)
        self.assertEqual(errors, ["the mentioned person Henricus: the mark at text 0-7 does not pass its check "
                                  "(has the text changed?)"])

    def test_a_mark_in_a_missing_footnote_is_an_error(self):
        errors = []
        ms = em.with_mentioned_marks([], [self.person("Henricus", [dict(mentioned_mark(self.HENRY, "Henríci"),
                                                                        where={"footnote": 2})])],
                                     lambda w: {"text": self.HENRY}.get(em.where_key(w)), "la",
                                     person_qid=lambda p: None, commemorated={}, errors=errors)
        self.assertEqual(ms, [])
        self.assertEqual(errors, ["the mentioned person Henricus: the mark at footnote:2 0-7 does not pass its check "
                                  "(has the text changed?)"])

    def test_build_edition_names_the_eulogy_of_a_mark_failing_its_check(self):
        mrid = "mr:0303-x"
        _, _, counts = em.build_edition("la", {mrid: self.HENRY}, {}, {}, {mrid: [
            {"name": "Henricus", "where": "text", "role": "mentioned"}]}, {}, {}, {},
            mentioned={mrid: [self.person("Henricus", [dict(mentioned_mark(self.HENRY, "Henríci"), check="00000000")],
                                          [])]}, commemorated={})
        self.assertEqual(counts["mentioned_errors"], [
            "mr:0303-x: the mentioned person Henricus: the mark at text 0-7 does not pass its check (has the text "
            "changed?)"])

    def test_the_italian_uses_its_own_marks_and_an_empty_list_marks_none(self):
        la = [mentioned_mark("Symeónis", "Symeónis")]
        self.assertEqual(em.with_mentioned_marks([], [self.person("Symeon", la, [])], {"text": "di Simeone"}.get,
                                                 "it", person_qid=lambda p: None, commemorated={}), [])
        ms = em.with_mentioned_marks([], [self.person("Symeon", la, [mentioned_mark("di Simeone", "Simeone")])],
                                     {"text": "di Simeone"}.get, "it", person_qid=lambda p: None, commemorated={})
        self.assertEqual([(m["form"], m["commemorated_in"]) for m in ms], [("Simeone", [])])

    def test_a_mentioned_person_without_marks_for_the_language_is_an_error(self):
        errors = []
        ms = em.with_mentioned_marks([], [self.person("Symeon", [mentioned_mark("Symeónis", "Symeónis")])],
                                     {"text": "di Simeone"}.get, "it", person_qid=lambda p: None, commemorated={},
                                     errors=errors)
        self.assertEqual(ms, [])
        self.assertEqual(errors, ["mentioned person 'Symeon' has no it marks; list them, or [] if the Italian "
                                  "does not name them"])

    def test_build_edition_names_the_eulogy_of_a_person_without_marks(self):
        mrid = "mr:0417-x"
        _, _, counts = em.build_edition("it", {mrid: "di Simeone"}, {}, {}, {mrid: [
            {"name": "Symeon", "where": "text", "role": "mentioned"}]}, {}, {}, {},
            mentioned={mrid: [self.person("Symeon", [mentioned_mark("Symeónis", "Symeónis")])]}, commemorated={})
        self.assertEqual(counts["mentioned_errors"], [
            "mr:0417-x: mentioned person 'Symeon' has no it marks; list them, or [] if the Italian does not name "
            "them"])

    def test_a_curated_mark_of_a_mentioned_person_is_kept_not_doubled(self):
        text = "Ewaldi, presbyteri, qui cum sancto Willibrórdi sociis venérunt."
        s = text.index("Willibrórdi")
        curated = {"kind": "person", "where": "text", "start": s, "end": s + 11, "form": "Willibrórdi",
                   "name": "Willibrordus", "qid": "Q160714"}
        ms = em.with_mentioned_marks([curated], [self.person("Willibrordus", [mentioned_mark(text, "Willibrórdi")])],
                                     {"text": text}.get, "la", person_qid=lambda p: "Q160714",
                                     commemorated={"Q160714": ["mr:1107-willibrordus"]})
        self.assertEqual(ms, [dict(curated, role="mentioned", commemorated_in=["mr:1107-willibrordus"])])

    def test_a_mentioned_person_shares_a_name_with_a_commemorated_one_by_n(self):
        text = "Zeno, cum Zenóni"
        zeno = {"kind": "person", "where": "text", "start": 0, "end": 4, "form": "Zeno", "name": "Zeno", "qid": "Q1"}
        ms = em.with_mentioned_marks([zeno], [self.person("Zeno", [mentioned_mark(text, "Zenóni")], n=2)],
                                     {"text": text}.get, "la", person_qid={"Zeno": "Q1", "Zeno#2": "Q2"}.get,
                                     commemorated={})
        self.assertEqual([(m["form"], m.get("n"), m["qid"], m.get("role")) for m in ms],
                         [("Zeno", None, "Q1", None), ("Zenóni", 2, "Q2", "mentioned")])

    def test_a_mark_names_its_own_where(self):
        # One person printed in the text and in a footnote.
        sources = {"text": "ab Ambrósio ordinátus", "footnote:1": "Vide Ambrósium."}
        person = self.person("Ambrosius", [mentioned_mark(sources["text"], "Ambrósio"),
                                           mentioned_mark(sources["footnote:1"], "Ambrósium", {"footnote": 1})])
        ms = em.with_mentioned_marks([], [person], lambda w: sources.get(em.where_key(w)), "la",
                                     person_qid=lambda k: None, commemorated={})
        self.assertEqual([(m["where"], m["form"], m["start"]) for m in ms],
                         [("text", "Ambrósio", 3), ({"footnote": 1}, "Ambrósium", 5)])

    def test_build_edition_marks_the_footnote_mark_of_a_text_person(self):
        mrid = "mr:0119-x"
        text, note = "ab Ambrósio ordinátus", "Vide Ambrósium."
        out, _, counts = em.build_edition("la", {mrid: text}, {mrid: [note]}, {},
                                          {mrid: [{"name": "Ambrosius", "where": "text", "role": "mentioned"}]},
                                          {}, {}, {}, mentioned={mrid: [self.person(
                                              "Ambrosius", [mentioned_mark(text, "Ambrósio"),
                                                            mentioned_mark(note, "Ambrósium", {"footnote": 1})], [])]},
                                          commemorated={})
        self.assertEqual(counts.get("mentioned_errors"), [])
        self.assertEqual([(m["where"], m["form"]) for m in out[mrid]],
                         [("text", "Ambrósio"), ({"footnote": 1}, "Ambrósium")])

    def test_the_span_error_names_an_opening_place_and_asks_for_a_shorter_phrase(self):
        # Final review 6: an opening place cannot be removed from data/places_curated.json.
        ms = [{"kind": "person", "role": "mentioned", "name": "Ambrosius", "where": "text", "start": 0, "end": 21},
              {"kind": "place", "where": "text", "start": 9, "end": 21, "form": "Mediolanénsi", "qid": "Q490"}]
        lead = [{"role": "death", "la": "Mediolanénsi", "it": "Milano", "source": "lead"}]
        self.assertEqual(em.validate_mentioned_spans(ms, "mr:x", lead, "la"), [
            "mr:x: the opening place 'Mediolanénsi' (Q490) lies inside the mentioned person Ambrosius's phrase; "
            "the phrase must not cover the opening place (shorten the phrase)"])
        body = [{"role": "mention", "la": "Mediolanénsi", "it": "Milano", "source": "curated"}]
        self.assertEqual(em.validate_mentioned_spans(ms, "mr:x", body, "la"), [
            "mr:x: the curated body place 'Mediolanénsi' (Q490) lies inside the mentioned person Ambrosius's "
            "phrase; remove it from data/places_curated.json"])
        it_ms = [dict(ms[0]), dict(ms[1], form="Milano")]
        self.assertEqual(em.validate_mentioned_spans(it_ms, "mr:x", body, "it"), [
            "mr:x: the Italian place 'Milano' of the curated body place 'Mediolanénsi' (Q490) lies inside the "
            "mentioned person Ambrosius's phrase; remove it from data/places_curated.json"])
        self.assertEqual(em.validate_mentioned_spans(it_ms, "mr:x", lead, "it"), [
            "mr:x: the Italian place 'Milano' of the opening place 'Mediolanénsi' (Q490) lies inside the "
            "mentioned person Ambrosius's phrase; the phrase must not cover the opening place (shorten the "
            "phrase)"])

    def test_commemorated_items_ignore_mentioned_and_the_same_eulogy(self):
        items = {"mr:1003-duo-ewaldi": {"Willibrordus": {"wikidata": "Q160714", "status": "reviewed"},
                                        "Ewaldus Niger": {"wikidata": "Q28648434", "status": "reviewed"},
                                        "Ewaldus Albus": {"wikidata": "Q28648431", "status": "proposed"}},
                 "mr:1107-willibrordus": {"Willibrordus": {"wikidata": "Q160714", "status": "auto"}}}
        persons = {
            "la": {"mr:1003-duo-ewaldi": [{"name": "Ewaldus Niger", "where": "text"},
                                          {"name": "Ewaldus Albus", "where": "text"},
                                          {"name": "Willibrordus", "where": "text", "role": "mentioned"}],
                   "mr:1107-willibrordus": [{"name": "Willibrordus", "where": "text"}]},
            # The Italian edition's curated marks name him without the role: still mentioned there.
            "it": {"mr:1003-duo-ewaldi": [{"name": "Willibrordus", "where": "text"}],
                   "mr:1107-willibrordus": [{"name": "Willibrordus", "where": "text"}]}}
        self.assertEqual(em.commemorated_items(persons, items),
                         {"Q160714": ["mr:1107-willibrordus"], "Q28648434": ["mr:1003-duo-ewaldi"]})

    def test_commemorated_items_count_the_others_of_a_mark(self):
        items = {"mr:x": {"Anastasius#2": {"wikidata": "Q2", "status": "reviewed"}}}
        persons = {"it": {"mr:x": [{"name": "Anastasius", "others": [{"name": "Anastasius", "n": 2}]}]}}
        self.assertEqual(em.commemorated_items(persons, items), {"Q2": ["mr:x"]})

    def test_a_mentioned_mark_writes_its_role_and_eulogies_and_reads_back_without_them(self):
        m = {"kind": "person", "where": "text", "start": 39, "end": 60, "form": "Ambrósio Mediolanénsi",
             "name": "Ambrosius", "qid": "Q43746", "role": "mentioned", "commemorated_in": ["mr:1207-ambrosius"]}
        out = em.to_file(m, self.TEXT)
        self.assertEqual(list(out), ["kind", "where", "start", "end", "check", "name", "qid", "role",
                                     "commemorated_in"])
        self.assertEqual(out["commemorated_in"], ["mr:1207-ambrosius"])
        # Derived at each extraction: a curated list written from the file does not keep them.
        back = em.from_file(out, self.TEXT)
        self.assertNotIn("role", back)
        self.assertNotIn("commemorated_in", back)

    def test_validate_accepts_only_a_person_mentioned_with_its_eulogies(self):
        m = {"kind": "person", "where": "text", "start": 39, "end": 60, "form": "Ambrósio Mediolanénsi",
             "name": "Ambrosius", "qid": "Q43746", "role": "mentioned", "commemorated_in": []}
        check = lambda m: em.validate({"ed": {"mr:x": [m]}}, lambda e, i, w: self.TEXT)
        self.assertEqual(check(m), [])
        self.assertTrue(check(dict(m, role="commemorated")))
        self.assertTrue(check({k: v for k, v in m.items() if k != "commemorated_in"}))
        self.assertTrue(check({k: v for k, v in m.items() if k != "role"}))

    def build_bassianus(self, places=None):
        mrid = "mr:0119-bassianus"
        persons = {mrid: [{"name": "Bassianus", "where": "text"},
                          {"name": "Ambrosius", "where": "text", "role": "mentioned"}]}
        items = {mrid: {"Bassianus": {"wikidata": "Q1289858", "status": "reviewed"},
                        "Ambrosius": {"wikidata": "Q43746", "status": "reviewed"}}}
        mentioned = {mrid: [self.person("Ambrosius", [mentioned_mark(self.TEXT, "Ambrósio Mediolanénsi")], [])]}
        gazetteer = {"Mediolanénsi": {"wikidata": "Q490", "status": "auto"}}
        return em.build_edition("la", {mrid: self.TEXT}, {}, places or {}, persons, gazetteer, items, {},
                                mentioned=mentioned, commemorated={"Q43746": ["mr:1207-ambrosius"]})

    def test_build_edition_marks_the_mentioned_by_their_marks_not_by_matching(self):
        out, review, counts = self.build_bassianus()
        self.assertEqual([(m["form"], m.get("role"), m.get("commemorated_in")) for m in out["mr:0119-bassianus"]],
                         [("Bassiáni", None, None), ("Ambrósio Mediolanénsi", "mentioned", ["mr:1207-ambrosius"])])
        self.assertEqual(review, {})
        self.assertEqual(counts["found"][("person", True, "mentioned")], 1)
        self.assertEqual(counts.get("mentioned_errors"), [])

    def test_build_edition_reports_a_place_inside_a_mentioned_name(self):
        _, _, counts = self.build_bassianus(
            {"mr:0119-bassianus": [{"role": "mention", "la": "Mediolanénsi", "it": "Milano", "source": "curated"}]})
        self.assertEqual(counts["mentioned_errors"], [
            "mr:0119-bassianus: the curated body place 'Mediolanénsi' (Q490) lies inside the mentioned person "
            "Ambrosius's phrase; remove it from data/places_curated.json"])

    def test_bassianus_lists_no_milan(self):
        root = Path(__file__).resolve().parent.parent
        places = json.loads((root / "data" / "places.json").read_text(encoding="utf-8"))["places"]
        self.assertNotIn("Mediolanénsi", [p["la"] for p in places["mr:0119-bassianus-laudis-pompeiae"]])


class ItalianOnlyPlaceTest(unittest.TestCase):
    """A place printed only in the Italian (#310) is marked in the Italian with its places_it item."""
    PLACE = {"role": "death", "it": "A Fittocastro in Fittia", "source": "curated"}
    PLACES_IT = {"A Fittocastro in Fittia": {"wikidata": "Q7", "status": "reviewed"}}

    def edition(self, lang, text):
        return em.build_edition(lang, {"mr:0101-x": text}, {}, {"mr:0101-x": [self.PLACE]}, {}, {}, {}, {},
                                gazetteer_it=self.PLACES_IT)

    def test_marked_in_the_italian(self):
        out, review, _ = self.edition("it", "A Fittocastro in Fittia, san Nemo.")
        self.assertEqual([(m["start"], m["end"], m["qid"], m["roles"]) for m in out["mr:0101-x"]],
                         [(0, 23, "Q7", [{"role": "death"}])])
        self.assertEqual(review.get("mr:0101-x", []), [])

    def test_a_curated_latin_mark_keeps_its_only_latin_place(self):
        """An Italian-only item beside the Latin one does not take away the Latin mark's fallback QID."""
        latin = {"role": "death", "la": "Romæ", "source": "lead", "via": "mr:0101-w"}
        m = {"kind": "place", "where": "text", "start": 0, "end": 7, "check": "x"}
        out = em.curated_mention(m, [latin, self.PLACE], "la", lambda it: {"Romæ": "Q220"}.get(it.get("la")),
                                 lambda k: None, lambda where: "Ibídem, sancti Nemonis.")
        self.assertEqual(out["qid"], "Q220")

    def test_an_italian_only_place_does_not_take_over_an_unmatched_italian_mark(self):
        latin = {"role": "death", "la": "Romæ", "source": "lead"}  # no Italian form
        m = {"kind": "place", "where": "text", "start": 0, "end": 6, "check": "x"}
        qids = lambda it: {"Romæ": "Q220"}.get(it.get("la")) or self.PLACES_IT.get(it.get("it"), {}).get("wikidata")  # noqa: E731
        out = em.curated_mention(m, [latin, self.PLACE], "it", qids, lambda k: None, lambda where: "A Roma, san Nemo.")
        self.assertEqual(out["qid"], "Q220")  # the sole Latin-backed place, as before #310

    def test_a_widened_mark_keeps_its_italian_only_place(self):
        # Gerard Majella: Muro in the Latin, Materdomini only in the Italian; a span edit took in the comma.
        muro = {"role": "birth", "la": "Muri in Lucánia", "it": "A Muro Lucano", "source": "curated"}
        text = "A Fittocastro in Fittia, san Nemo."
        m = {"kind": "place", "where": "text", "start": 0, "end": 24, "check": em.check(text[:24])}
        qid = lambda it: "Q52613" if "la" in it else "Q7"  # noqa: E731
        out = em.curated_mention(m, [muro, self.PLACE], "it", qid, lambda k: None, lambda where: text)
        self.assertEqual((out["form"], out["qid"]), ("A Fittocastro in Fittia,", "Q7"))
        ms = [out]
        self.assertEqual(em.curated_place_roles(ms, [muro, self.PLACE], text, "it", qid), [{"op": "add_mention",
                         "kind": "place", "where": "text", "start": None, "end": None, "form": None, "qid": None,
                         "reasoning": "the curated mentions have no mark for the place A Muro Lucano"}])
        self.assertEqual(ms[0]["roles"], [{"role": "death"}])

    def test_a_widened_mark_takes_an_italian_only_place_only_at_its_printing(self):
        york = {"role": "burial", "it": "York", "source": "curated", "occurrence_it": 2}
        latin = {"role": "death", "la": "Neo-Eboráci", "source": "lead"}
        text = "Sempre a New York, san Nemo, già vescovo di York."
        m = {"kind": "place", "where": "text", "start": 0, "end": 17, "check": em.check(text[:17])}
        qid = lambda it: "Q60" if "la" in it else "Q42462"  # noqa: E731
        out = em.curated_mention(m, [latin, york], "it", qid, lambda k: None, lambda where: text)
        self.assertEqual(out["qid"], "Q60")  # the second "York" is not inside the opening mark

    def test_a_mark_takes_the_italian_only_place_printed_at_it(self):
        opening = {"role": "death", "la": "Fictocastri", "it": "A Fittocastro", "source": "lead"}
        body = {"role": "burial", "it": "A Fittocastro", "source": "curated", "occurrence_it": 2}
        text = "A Fittocastro, san Nemo, sepolto poi A Fittocastro."
        s = text.rindex("A Fittocastro")
        m = {"kind": "place", "where": "text", "start": s, "end": s + 13, "check": em.check("A Fittocastro")}
        qid = lambda it: "Q1" if "la" in it else "Q7"  # noqa: E731
        out = em.curated_mention(m, [opening, body], "it", qid, lambda k: None, lambda where: text)
        self.assertEqual(out["qid"], "Q7")

    def test_body_places_printed_alike_keep_their_printings_in_either_order(self):
        birth = {"role": "birth", "la": "Fictocastri", "it": "A Fittocastro", "source": "curated", "occurrence_it": 1}
        burial = {"role": "burial", "it": "A Fittocastro", "source": "curated", "occurrence_it": 2}
        text = "A Fittocastro nacque san Nemo, sepolto poi A Fittocastro."
        qid = lambda it: "Q1" if "la" in it else "Q7"  # noqa: E731
        spans = [(0, 13), (text.rindex("A Fittocastro"), len(text) - 1)]
        for items in ([birth, burial], [burial, birth]):
            got = [em.curated_mention({"kind": "place", "where": "text", "start": s, "end": e,
                                       "check": em.check(text[s:e])}, items, "it", qid, lambda k: None,
                                      lambda where: text)["qid"] for s, e in spans]
            self.assertEqual(got, ["Q1", "Q7"])

    def test_the_opening_role_does_not_fall_back_to_another_place_s_mark(self):
        opening = {"role": "death", "la": "Fictocastri", "it": "A Fittocastro", "source": "lead"}
        body = {"role": "burial", "it": "A Fittocastro", "source": "curated", "occurrence_it": 2}
        text = "A Fittocastro, san Nemo, sepolto poi A Fittocastro."
        s = text.rindex("A Fittocastro")
        ms = [{"kind": "place", "where": "text", "start": s, "end": s + 13, "form": "A Fittocastro", "qid": "Q7"}]
        em.curated_place_roles(ms, [opening, body], text, "it", lambda it: "Q1" if "la" in it else "Q7")
        self.assertEqual(ms[0]["roles"], [{"role": "burial"}])

    def test_a_widened_mark_takes_every_role_of_its_printing(self):
        death, burial = dict(self.PLACE), dict(self.PLACE, role="burial")
        text = "A Fittocastro in Fittia, san Nemo."
        ms = [{"kind": "place", "where": "text", "start": 0, "end": 24, "form": text[:24], "qid": "Q7"}]
        em.curated_place_roles(ms, [death, burial], text, "it", lambda it: "Q7")
        self.assertEqual((len(ms), ms[0]["roles"]), (1, [{"role": "death"}, {"role": "burial"}]))

    def test_the_sole_latin_place_still_gives_its_role_beside_an_italian_only_place(self):
        latin = {"role": "death", "la": "Romæ", "source": "lead"}
        ms = [{"kind": "place", "where": "text", "start": 0, "end": 5, "form": "Ibidem", "qid": "Q220"}]
        em.curated_place_roles(ms, [latin, self.PLACE], "Ibidem, sancti Nemonis.", "la",
                               lambda it: "Q220" if "la" in it else "Q7")
        self.assertEqual(ms[0]["roles"], [{"role": "death"}])

    def test_the_sole_latin_role_is_not_given_to_another_place_s_mark(self):
        latin = {"role": "death", "la": "Romæ", "it": "A Roma", "source": "lead"}
        unresolved = {"role": "burial", "it": "A Fittocastro", "source": "curated", "occurrence_it": 2}
        text = "A Fittocastro, san Nemo, sepolto poi A Fittocastro."
        s = text.rindex("A Fittocastro")
        other = {"kind": "place", "where": "text", "start": 0, "end": 13, "form": "A Fittocastro", "qid": "Q9"}
        owned = {"kind": "place", "where": "text", "start": s, "end": s + 13, "form": "A Fittocastro", "qid": None}
        ms = [other, owned]
        em.curated_place_roles(ms, [latin, unresolved], text, "it", lambda it: "Q220" if "la" in it else None)
        self.assertEqual((other.get("roles"), owned["roles"]), (None, [{"role": "burial"}]))

    def test_an_italian_only_place_is_not_taken_by_form_away_from_its_printing(self):
        latin = {"role": "death", "la": "Romæ", "source": "lead"}  # no Italian form
        body = {"role": "burial", "it": "A Fittocastro", "source": "curated", "occurrence_it": 2}
        text = "A Fittocastro, san Nemo, sepolto poi A Fittocastro."
        m = {"kind": "place", "where": "text", "start": 0, "end": 13, "check": em.check("A Fittocastro")}
        out = em.curated_mention(m, [latin, body], "it", lambda it: "Q220" if "la" in it else "Q7",
                                 lambda k: None, lambda where: text)
        self.assertEqual(out["qid"], "Q220")  # the sole Latin-backed place, as before #310

    def test_a_widened_mark_prefers_the_italian_only_printing_it_contains(self):
        opening = {"role": "death", "la": "Fictocastri", "it": "A Fittocastro", "source": "lead"}
        body = {"role": "burial", "it": "Fittocastro", "source": "curated", "occurrence_it": 2}
        text = "A Fittocastro, san Nemo, sepolto poi A Fittocastro."
        s = text.rindex("A Fittocastro")
        m = {"kind": "place", "where": "text", "start": s, "end": s + 13, "check": em.check("A Fittocastro")}
        qid = lambda it: "Q1" if "la" in it else "Q7"  # noqa: E731
        out = em.curated_mention(m, [opening, body], "it", qid, lambda k: None, lambda where: text)
        self.assertEqual(out["qid"], "Q7")
        ms = [out]
        em.curated_place_roles(ms, [opening, body], text, "it", qid)
        self.assertEqual(ms[0]["roles"], [{"role": "burial"}])

    def test_the_opening_is_not_looked_for_at_an_italian_only_printing(self):
        opening = {"role": "death", "la": "Londínii", "it": "A Londra", "source": "lead", "via": "mr:0101-w"}
        body = {"role": "burial", "it": "a Londra", "source": "curated"}
        text = "Ivi, san Nemo, sepolto poi a Londra."
        s = text.index("a Londra")
        qid = lambda it: "Q84" if "la" in it else None  # noqa: E731
        ivi = {"kind": "place", "where": "text", "start": 0, "end": 3, "form": "Ivi", "qid": None}
        later = {"kind": "place", "where": "text", "start": s, "end": s + 8, "form": "a Londra", "qid": None}
        ms = [ivi, later]
        em.curated_place_roles(ms, [opening, body], text, "it", qid)
        self.assertEqual((ivi["qid"], ivi["roles"], later["qid"], later["roles"]),
                         ("Q84", [{"role": "death"}], None, [{"role": "burial"}]))
        auto, _, _ = em.eulogy_mentions(text, [], [opening, body], [], lang="it", place_qid=qid,
                                        person_qid=lambda n: None)
        self.assertEqual([(m["start"], m["roles"]) for m in auto], [(0, [{"role": "death"}]), (s, [{"role": "burial"}])])

    def test_a_widened_mark_keeps_a_latin_backed_role_of_its_printing(self):
        burial = dict(self.PLACE, role="burial")
        birth = {"role": "birth", "la": "Fictocastri", "it": "A Fittocastro in Fittia", "source": "curated"}
        text = "A Fittocastro in Fittia, san Nemo."
        ms = [{"kind": "place", "where": "text", "start": 0, "end": 24, "form": text[:24], "qid": "Q7"}]
        for items in ([burial, birth], [birth, burial]):
            ms = [{"kind": "place", "where": "text", "start": 0, "end": 24, "form": text[:24], "qid": "Q7"}]
            review = em.curated_place_roles(ms, items, text, "it", lambda it: "Q7")
            self.assertEqual((sorted(r["role"] for r in ms[0]["roles"]), review), (["birth", "burial"], []))

    def test_a_footnote_mark_is_matched_by_its_form(self):
        a = {"role": "death", "la": "Romæ", "source": "curated", "occurrence": 1}
        b = {"role": "burial", "la": "Romæ", "source": "curated", "occurrence": 2}
        note = "Romæ et iterum Romæ."
        s = note.rindex("Romæ")
        m = {"kind": "place", "where": {"footnote": 1}, "start": s, "end": s + 4, "check": em.check("Romæ")}
        out = em.curated_mention(m, [a, b], "la", lambda it: {1: "QA", 2: "QB"}[it["occurrence"]],
                                 lambda k: None, lambda where: note)
        self.assertEqual(out["qid"], "QA")

    def test_a_place_filed_under_a_twin_keeps_its_scoped_decision(self):
        place = dict(self.PLACE, decided_as="mr:0101-own")
        scoped = {"A Fittocastro in Fittia@mr:0101-own": {"wikidata": "Q9", "status": "reviewed"}}
        out, _, _ = em.build_edition("it", {"mr:0101-x": "A Fittocastro in Fittia, san Nemo."}, {},
                                     {"mr:0101-x": [place]}, {}, {}, {}, {}, gazetteer_it=dict(self.PLACES_IT, **scoped))
        self.assertEqual([m["qid"] for m in out["mr:0101-x"]], ["Q9"])

    def test_not_in_the_latin(self):
        out, _, counts = self.edition("la", "Fictocastri, sancti Nemonis.")
        self.assertEqual(out.get("mr:0101-x", []), [])
        self.assertEqual(counts["expected"][("place", True)], 0)


if __name__ == "__main__":
    unittest.main()
