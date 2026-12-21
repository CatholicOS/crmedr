import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import persons_text as pt  # noqa: E402


class NameKeyTest(unittest.TestCase):
    def test_folds_accents_case_and_latin_letters(self):
        self.assertEqual(pt.name_key("Ioánnes Iosephus"), pt.name_key("joannes josephus"))
        self.assertEqual(pt.name_key("Vincentius"), pt.name_key("Uincentius"))
        self.assertEqual(pt.name_key("Cæcilia"), "caecilia")

    def test_a_hyphen_is_a_space(self):
        # The subject "Ioannes Pak Hu Jae" is the printed "Ioánnis Pak Hu-jae" (#84).
        self.assertEqual(pt.name_key("Ioannes Pak Hu-jae"), pt.name_key("Ioannes Pak Hu Jae"))
        self.assertEqual(pt.name_key("Augustinus Yi Kwang-hŏn"), "augustinus yi kwang hon")


class NameSubjectsTest(unittest.TestCase):
    def test_the_words_a_discriminator_added_are_no_part_of_the_name(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "i18n").mkdir()
            (root / "data").mkdir()
            (root / "i18n" / "la.json").write_text(json.dumps({"mr:0101-almachius-romae": "Sanctus Almachius Romae",
                                                               "mr:0730-petrus-chrysologus": "Sanctus Petrus Chrysologus"}))
            (root / "i18n" / "it.json").write_text(json.dumps({"mr:0101-almachius-romae": "Sant’Almachio di Roma",
                                                               "mr:0110-miltiades-papa": "San Milziade, papa"}))
            (root / "data" / "subject_discriminators.json").write_text(json.dumps(
                {"discriminators": {"mr:0101-almachius-romae": {"la": "Romae", "it": "di Roma"},
                                    "mr:0110-miltiades-papa": {"it": "papa"}}}))
            self.assertEqual(pt.name_subjects(root, "la"), {"mr:0101-almachius-romae": "Sanctus Almachius",
                                                            "mr:0730-petrus-chrysologus": "Sanctus Petrus Chrysologus"})
            self.assertEqual(pt.name_subjects(root, "it"), {"mr:0101-almachius-romae": "Sant’Almachio",
                                                            "mr:0110-miltiades-papa": "San Milziade"})
            (root / "data" / "subject_discriminators.json").unlink()
            self.assertEqual(pt.name_subjects(root, "la")["mr:0101-almachius-romae"], "Sanctus Almachius Romae")


class SubjectNamesTest(unittest.TestCase):
    def test_single_and_pair(self):
        self.assertEqual(pt.subject_names("mr:0101-basilius", "Sanctus Basilius"), ["Basilius"])
        self.assertEqual(pt.subject_names("mr:0927-cosmas-et-damianus", "Sancti Cosmas et Damianus"),
                         ["Cosmas", "Damianus"])
        self.assertEqual(pt.subject_names("mr:0101-x", "Beatae Anatolia, Victoria et Audax"),
                         ["Anatolia", "Victoria", "Audax"])

    def test_companions_are_not_a_name(self):
        self.assertEqual(pt.subject_names("mr:0206-paulus-miki-et-socii", "Sancti Paulus Miki et socii"),
                         ["Paulus Miki"])

    def test_celebrations_name_no_one_unless_listed(self):
        self.assertEqual(pt.subject_names("mr:1225-nativitas-domini", "Nativitas Domini"), [])
        self.assertEqual(pt.subject_names("mr:0125-conversio-pauli-apostoli", "Conversio Sancti Pauli Apostoli"),
                         ["Paulus Apostolus"])

    def test_groups_name_no_one(self):
        self.assertEqual(pt.subject_names("mr:1228-sancti-innocentes", "Sancti Innocentes"), [])
        self.assertEqual(pt.subject_names("mr:0309-quadraginta-milites-sebastes",
                                          "Sancti Quadraginta Milites Sebastes"), [])

    def test_the_virgin_is_named_by_the_celebration_and_other_marias_are_themselves(self):
        self.assertEqual(pt.subject_names("mr:0211-maria-de-lourdes", "Beata Maria Virgo de Lourdes"),
                         ["Beata Maria Virgo de Lourdes"])
        self.assertEqual(pt.subject_names("mr:0815-assumptio-beatae-mariae-virginis",
                                          "Assumptio beatae Mariae Virginis"), ["Assumptio beatae Mariae Virginis"])
        self.assertEqual(pt.subject_names("mr:0909-maria-de-la-cabeza", "Beata Maria de La Cabeza"),
                         ["Maria de La Cabeza"])
        self.assertEqual(pt.subject_names("mr:0820-maria-de-mattias", "Sancta Maria de Mattias"),
                         ["Maria de Mattias"])


class FootnoteNamesTest(unittest.TestCase):
    def test_openings_groups_descriptors_and_particles(self):
        names, skipped = pt.footnote_names(
            "Quorum nomina: sancti Ioannes de Goto Soan, Iacobus Kisai, religiosi e Societate Iesu; "
            "Martinus ab Ascensione Aguirre, Franciscus Blanco, presbyteri ex Ordine Fratrum Minorum; "
            "Michael Kozaki et Thomas, eius filius, neophytae.")
        self.assertEqual(names, ["Ioannes de Goto Soan", "Iacobus Kisai", "Martinus ab Ascensione Aguirre",
                                 "Franciscus Blanco", "Michael Kozaki", "Thomas"])
        self.assertEqual(skipped, [])

    def test_other_openings_and_accents(self):
        self.assertEqual(pt.footnote_names("Quarum nómina: beatae Maria Fortunata Viti, Anna Rosa.")[0],
                         ["Maria Fortunata Viti", "Anna Rosa"])
        self.assertEqual(pt.footnote_names("Inter quos: Petrus Fictus, presbyter.")[0], ["Petrus Fictus"])

    def test_a_particle_that_is_a_latin_word_keeps_the_name(self):
        self.assertEqual(pt.footnote_names("Quorum nomina: Franciscus a Sancto Michaele de la Parilla.")[0],
                         ["Franciscus a Sancto Michaele de la Parilla"])

    def test_a_segment_without_a_name_is_reported_not_written(self):
        names, skipped = pt.footnote_names("Quorum nomina: Petrus Fictus; 3 alii.")
        self.assertEqual(names, ["Petrus Fictus"])
        self.assertEqual(skipped, ["3 alii"])

    def test_no_opening_reads_nothing(self):
        self.assertEqual(pt.footnote_names("Cf. Acta Sanctorum."), ([], ["Cf. Acta Sanctorum."]))


LEXICON = {pt.name_key(w): w for w in
           ["Paulus", "Ioannes", "Leo", "Felix", "Clemens", "Agatha", "Basilius", "Miki", "Chong", "Ha", "Sang",
            "Petrus", "Brito", "Iacobus"]}


class NominativeTest(unittest.TestCase):
    def test_declensions_resolved_by_the_lexicon(self):
        self.assertEqual(pt.nominative("Pauli", LEXICON), "Paulus")
        self.assertEqual(pt.nominative("Ioánnis", LEXICON), "Ioannes")
        self.assertEqual(pt.nominative("Leónis", LEXICON), "Leo")
        self.assertEqual(pt.nominative("Felícis", LEXICON), "Felix")
        self.assertEqual(pt.nominative("Cleméntis", LEXICON), "Clemens")
        self.assertEqual(pt.nominative("Ágathæ", LEXICON), "Agatha")
        self.assertEqual(pt.nominative("Basílii", LEXICON), "Basilius")

    def test_an_undeclined_name_is_itself(self):
        self.assertEqual(pt.nominative("Miki", LEXICON), "Miki")

    def test_unknown_or_ambiguous_is_none(self):
        self.assertIsNone(pt.nominative("Fictiánis", LEXICON))
        both = dict(LEXICON, **{pt.name_key("Paulius"): "Paulius"})  # Pauli: Paulus or Paulius
        self.assertIsNone(pt.nominative("Pauli", both))


class TextCompanionsTest(unittest.TestCase):
    def test_the_opening_group_of_names(self):
        names, uncertain = pt.text_companions(
            "Romæ, sanctórum mártyrum Pauli, Ioánnis et Leónis, qui sub Diocletiáno passi sunt.", LEXICON)
        self.assertEqual(names, ["Paulus", "Ioannes", "Leo"])
        self.assertEqual(uncertain, [])

    def test_multiword_names_particles_and_et_sociorum(self):
        names, _ = pt.text_companions(
            "In Corea, sanctórum Pauli Chong Ha Sang et Ioánnis de Brito et sociórum.", LEXICON)
        self.assertEqual(names, ["Paulus Chong Ha Sang", "Ioannes de Brito"])

    def test_an_uncertain_form_is_reported_not_guessed(self):
        names, uncertain = pt.text_companions("Sanctórum Pauli et Fictiánis, mártyrum.", LEXICON)
        self.assertEqual(names, ["Paulus"])
        self.assertEqual(uncertain, ["Fictiánis"])

    def test_a_reading_given_for_an_uncertain_form_is_read(self):
        # persons_review.py drafts readings so that the list reads on past an unknown name.
        names, uncertain = pt.text_companions("Sanctórum Pauli, Fictiánis et Leónis, mártyrum.", LEXICON,
                                              readings={"Fictiánis": "Fictianus"})
        self.assertEqual((names, uncertain), (["Paulus", "Fictianus", "Leo"], []))

    def test_a_descriptor_right_after_a_name_ends_it(self):
        # "Pauli diáconi Románi, Leónis": no comma before the descriptor, which describes Paulus.
        names, uncertain = pt.text_companions("Sanctórum Ioánnis, Pauli diáconi Románi, Felícis et Leónis.", LEXICON)
        self.assertEqual((names, uncertain), (["Ioannes", "Paulus", "Felix", "Leo"], []))

    def test_the_see_after_a_role_is_no_name(self):
        # "Sadoth, epíscopi Seleucíæ Pérsidis": his see, not a companion; a kin word names one ("fílii eius Petri").
        lexicon = LEXICON | {pt.name_key("Seleucia"): "Seleucia"}
        names, _ = pt.text_companions("Sanctórum Pauli, epíscopi Seleucíæ, et Leónis, mártyrum.", lexicon)
        self.assertEqual(names, ["Paulus", "Leo"])
        names, _ = pt.text_companions("Sanctórum Pauli et fílii eius Petri, mártyrum.", LEXICON)
        self.assertEqual(names, ["Paulus", "Petrus"])

    def test_a_place_adjective_in_ensis_is_no_name(self):
        # "Carpi, Thyatirénsis epíscopi": the bishop of Thyatira, not a person named Thyatirensis.
        # A subject puts the adjective in the lexicon ("Sancta Lydia Thyatirensis").
        lexicon = LEXICON | {pt.name_key("Romanensis"): "Romanensis"}
        names, _ = pt.text_companions("Sanctórum Pauli, Romanénsis epíscopi, Leónis, diáconi.", lexicon)
        self.assertEqual(names, ["Paulus", "Leo"])

    def test_a_grandmother_after_the_brothers_is_read(self):
        names, _ = pt.text_companions("Sanctórum Pauli, Leónis, fratrum, et eórum áviæ Agathæ, mártyrum.", LEXICON)
        self.assertEqual(names, ["Paulus", "Leo", "Agatha"])

    def test_no_plural_honorific_reads_nothing(self):
        self.assertEqual(pt.text_companions("Romæ, sancti Pauli, mártyris.", LEXICON), ([], []))


import extract_persons as ep  # noqa: E402

FOOT = {"mr:0206-paulus-miki-et-socii": [{"mark": "2", "after": "x", "text":
        "Quorum nomina: sancti Ioannes de Goto Soan, Paulus Miki; Thomas, eius filius."}]}


class SecularNameTest(unittest.TestCase):
    """#116: a name printed "Religious (Secular) Surname" is the secular name and the surname; the
    religious name and the surname are its other name."""
    LEX = {pt.name_key(w): w for w in ["Fictor", "Nemo", "Paulus", "Petrus", "Ioannes"]}

    def test_each_companion_by_the_secular_name(self):
        text = ("Romæ, beatórum mártyrum Fictóris (Petri) Nemúñez Fictez et Pauli (Ioánnis) Ficto, presbyterórum, "
                "atque Nemínis (Martiáni) López Nemo, religiósi, qui pro Christo occísi sunt.")
        variants = {}
        names, uncertain = pt.text_companions(text, self.LEX, variants=variants)
        self.assertEqual(names, ["Petrus Nemúñez Fictez", "Ioannes Ficto", "Martianus López Nemo"])
        self.assertEqual(variants, {0: ["Fictor Nemúñez Fictez"], 1: ["Paulus Ficto"], 2: ["Nemo López Nemo"]})
        self.assertEqual(uncertain, [])

    def test_a_religious_name_of_jesus_and_mary_is_one_name(self):
        text = "Romæ, beatórum Pauli a Iesu et María (Petri) Ficto et Ioánnis Nemo, mártyrum."
        variants = {}
        names, _ = pt.text_companions(text, self.LEX, variants=variants)
        self.assertEqual(names[0], "Petrus Ficto")
        self.assertEqual(variants[0], ["Paulus a Iesu et María Ficto"])


class KinAndOrderTest(unittest.TestCase):
    """A mother "atque filiarum eius" and her daughters, each "virginum ex Ordine X" between them."""
    LEX = {pt.name_key(w): w for w in ["Ficta", "Nemo", "Agatha", "Petra", "Paula", "Clara", "Lucia"]}

    def test_daughters_after_filiarum_eius_and_ex_ordine(self):
        text = ("Fictópoli, beatárum Fictæ Nemo atque filiárum eius Agathæ a Iesu (Petræ), Paulæ Nemo, "
                "vírginum ex Ordine Fictárum Capuccinárum, et Claræ a Cruce (Lucíæ) Nemo, vírginis ex Ordine "
                "Nemínum, mártyrum, quæ coronátæ sunt.")
        names, uncertain = pt.text_companions(text, self.LEX)
        self.assertEqual(names, ["Ficta Nemo", "Petra", "Paula Nemo", "Lucia Nemo"])
        self.assertEqual(uncertain, [])


class EulogyPersonsTest(unittest.TestCase):
    def test_subjects_then_text_then_footnote_without_repeats(self):
        lex = ep.build_lexicon({"mr:0206-paulus-miki-et-socii": "Sancti Paulus Miki et socii"}, FOOT)
        persons, issues = ep.eulogy_persons(
            "mr:0206-paulus-miki-et-socii", "Sancti Paulus Miki et socii",
            "Nagasákii, sanctórum mártyrum Pauli Miki et sociórum.", FOOT["mr:0206-paulus-miki-et-socii"],
            lex, {})
        self.assertEqual(persons, [
            {"name": "Paulus Miki", "where": "text"},
            {"name": "Ioannes de Goto Soan", "where": {"footnote": 1}},
            {"name": "Thomas", "where": {"footnote": 1}},
        ])
        self.assertEqual(issues, {"uncertain": [], "skipped": [], "printed_twice": [], "variants_unread": [],
                                  "socii_without_names": False})

    def test_alter_marks_another_person_of_a_name_in_the_text(self):
        # "alteriúsque Leónis" before the name, "Leóne áltero" after it: another Leo each time.
        lex = {pt.name_key(w): w for w in ["Paulus", "Leo"]}
        persons, _ = ep.eulogy_persons(
            "mr:0628-paulus-et-socii", "Sancti Paulus et socii",
            "Alexandríæ, sanctórum mártyrum Pauli, Leónis, Heraclídis catechúmeni alteriúsque Leónis, qui passi sunt.",
            [], lex, {})
        self.assertEqual(persons, [{"name": "Paulus", "where": "text"}, {"name": "Leo", "where": "text"},
                                   {"name": "Leo", "n": 2, "where": "text"}])
        persons, _ = ep.eulogy_persons(
            "mr:0324-paulus-et-socii", "Sancti Paulus et socii",
            "Cæsaréæ, sanctórum mártyrum Pauli et Leónis, qui cum sóciis Agápio et Leóne áltero passi sunt.",
            [], lex, {})
        self.assertEqual(persons, [{"name": "Paulus", "where": "text"}, {"name": "Leo", "where": "text"},
                                   {"name": "Leo", "n": 2, "where": "text"}])

    def test_a_curated_entry_replaces_extraction(self):
        persons, _ = ep.eulogy_persons("mr:1003-duo-ewaldi", "Duo Ewaldi", "…", [], {},
                                       {"mr:1003-duo-ewaldi": [{"name": "Ewaldus", "where": "text"}]})
        self.assertEqual(persons, [{"name": "Ewaldus", "where": "text"}])

    def test_a_curated_persons_italian_form_stays_out_of_the_persons(self):
        # The Italian form is for the Italian matcher (data/persons_curated.json), not data/persons.json.
        persons, _ = ep.eulogy_persons("mr:0116-x-et-socii", "Sancti X et socii", "…", [], {},
                                       {"mr:0116-x-et-socii": [{"name": "Accursius", "where": "text", "it": "Accorsio"}]})
        self.assertEqual(persons, [{"name": "Accursius", "where": "text"}])

    def test_et_socii_with_no_names_found_is_flagged(self):
        _, issues = ep.eulogy_persons("mr:0101-x-et-socii", "Sancti X et socii", "Romæ, sancti X et sociórum.",
                                      [], {}, {})
        self.assertTrue(issues["socii_without_names"])


class ValidateTest(unittest.TestCase):
    def test_rejects_bad_data(self):
        good = {"mr:0206-paulus-miki-et-socii": [{"name": "Ioannes de Goto Soan", "where": {"footnote": 1}}]}
        self.assertEqual(ep.validate(good, FOOT, {"mr:0206-paulus-miki-et-socii"}), [])
        self.assertTrue(ep.validate({"mr:9999-nemo": [{"name": "Nemo", "where": "text"}]}, {}, set()))
        self.assertTrue(ep.validate({"mr:0206-paulus-miki-et-socii": [
            {"name": "Petrus Fictus", "where": {"footnote": 1}}]}, FOOT, {"mr:0206-paulus-miki-et-socii"}))
        self.assertTrue(ep.validate({"mr:0206-paulus-miki-et-socii": [
            {"name": "Thomas", "where": {"footnote": 2}}]}, FOOT, {"mr:0206-paulus-miki-et-socii"}))
        self.assertTrue(ep.validate({"mr:0206-paulus-miki-et-socii": [
            {"name": "Thomas", "where": "text"}, {"name": "Thomas", "where": {"footnote": 1}}]},
            FOOT, {"mr:0206-paulus-miki-et-socii"}))


class RoleTest(unittest.TestCase):
    def test_a_person_the_eulogy_only_mentions_carries_the_role_and_any_other_role_is_an_error(self):
        mentioned = {"mr:0206-paulus-miki-et-socii": [{"name": "Ioannes de Goto Soan", "where": {"footnote": 1},
                                                      "role": "mentioned"}]}
        self.assertEqual(ep.validate(mentioned, FOOT, {"mr:0206-paulus-miki-et-socii"}), [])
        other = {"mr:0206-paulus-miki-et-socii": [{"name": "Ioannes de Goto Soan", "where": {"footnote": 1},
                                                  "role": "teacher"}]}
        self.assertIn("role", ep.validate(other, FOOT, {"mr:0206-paulus-miki-et-socii"})[0])


class ValidateParenthesesTest(unittest.TestCase):
    def test_a_name_read_across_a_parenthesis_is_printed(self):
        foot = {"mr:1124-x-et-socii": [{"mark": "1", "after": "x", "text": "Quorum nomina: Dominicus Nguyen Van (Doan) Xuyen."}]}
        self.assertEqual(ep.validate({"mr:1124-x-et-socii": [{"name": "Dominicus Nguyen Van Xuyen", "where": {"footnote": 1}}]},
                                     foot, {"mr:1124-x-et-socii"}), [])


class ValidateSharedSurnameTest(unittest.TestCase):
    FOOT = {"mr:0717-x-et-socii": [{"mark": "1", "after": "x", "text":
            "Quarum nomina: Ioanna, Magdalena et Petrina Sailland, Elisabeth Vérolot, Catharina et Teresia Soiron."}]}

    def check(self, name):
        return ep.validate({"mr:0717-x-et-socii": [{"name": name, "where": {"footnote": 1}}]},
                           self.FOOT, {"mr:0717-x-et-socii"})

    def test_first_names_printed_before_a_shared_surname_take_it(self):
        for name in ("Catharina Soiron", "Teresia Soiron", "Ioanna Sailland", "Magdalena Sailland",
                     "Petrina Sailland"):
            self.assertEqual(self.check(name), [], name)

    def test_a_shared_surname_may_hold_a_particle(self):
        foot = {"mr:0201-x-et-socii": [{"mark": "1", "after": "x", "text":
                "Quarum nomina: Ioanna, Magdalena et Petrina Sailland d’Espinatz, sorores."}]}
        for name in ("Ioanna Sailland d’Espinatz", "Magdalena Sailland d’Espinatz"):
            self.assertEqual(ep.validate({"mr:0201-x-et-socii": [{"name": name, "where": {"footnote": 1}}]},
                                         foot, {"mr:0201-x-et-socii"}), [], name)

    def test_a_shared_surname_after_a_two_word_first_name_and_an_honorific(self):
        # mr:0210-petrus-fremond-et-socii: "beatæ Catharina et Maria Ludovica du Verdier de la Sorinière".
        foot = {"mr:0210-x-et-socii": [{"mark": "1", "after": "x", "text":
                "Quarum nomina: beatæ Catharina et Maria Ludovica du Verdier de la Sorinière, sorores; "
                "Ludovica Poirier, uxor."}]}
        check = lambda name: ep.validate({"mr:0210-x-et-socii": [{"name": name, "where": {"footnote": 1}}]},
                                         foot, {"mr:0210-x-et-socii"})
        for name in ("Catharina du Verdier de la Sorinière", "Maria Ludovica du Verdier de la Sorinière"):
            self.assertEqual(check(name), [], name)
        for name in ("Catharina Poirier", "Catharina Maria", "Catharina Ludovica du Verdier de la Sorinière"):
            self.assertTrue(check(name), name)

    def test_a_capitalized_word_before_a_particle_stays_in_the_surname_unless_it_is_a_first_name(self):
        # "Sailland" is no first name of anyone in the eulogy: "Sailland de la Tour" is the shared surname.
        foot = {"mr:0201-x-et-socii": [{"mark": "1", "after": "x", "text":
                "Quarum nomina: Ioanna et Petrina Sailland de la Tour, sorores."}]}
        check = lambda name: ep.validate({"mr:0201-x-et-socii": [{"name": name, "where": {"footnote": 1}}]},
                                         foot, {"mr:0201-x-et-socii"})
        self.assertEqual(check("Ioanna Sailland de la Tour"), [])
        self.assertTrue(check("Ioanna de la Tour"))

    def test_the_surname_is_shared_only_across_first_names_of_one_list_item(self):
        # Elisabeth's own surname stands between her and Soiron; Vérolot is no shared surname either.
        for name in ("Elisabeth Soiron", "Catharina Sailland", "Petrina Vérolot"):
            self.assertTrue(self.check(name), name)

    def test_the_scan_back_stops_at_a_group_separator(self):
        # "Elisabeth; Catharina et Teresia Soiron": Elisabeth is in a group of her own.
        foot = {"mr:0717-x-et-socii": [{"mark": "1", "after": "x", "text":
                "Quarum nomina: Elisabeth; Maria, Catharina et Teresia Soiron."}]}
        check = lambda name: ep.validate({"mr:0717-x-et-socii": [{"name": name, "where": {"footnote": 1}}]},
                                         foot, {"mr:0717-x-et-socii"})
        self.assertEqual(check("Maria Soiron"), [])
        self.assertTrue(check("Elisabeth Soiron"))


class RenderTest(unittest.TestCase):
    def test_json_shape(self):
        import json
        doc = json.loads(ep.render_json({"mr:0101-basilius": [{"name": "Basilius", "where": "text"}]}))
        self.assertIn("$comment", doc)
        self.assertEqual(doc["editions"]["martyrologium_romanum_2004"]["mr:0101-basilius"][0]["name"], "Basilius")


class FirstRunFindingsTest(unittest.TestCase):
    """Found by the first run on the 2004 texts."""

    def test_a_name_never_opens_with_a_particle(self):
        names, skipped = pt.footnote_names(
            "Quorum nomina: Ioannes Fictus, e Congregatione Missionis; Paulus Alter, e Societate Iesu.")
        self.assertEqual(names, ["Ioannes Fictus", "Paulus Alter"])
        self.assertEqual(skipped, [])

    def test_a_religious_name_run_into_a_genitive_name_is_reported(self):
        lex = {pt.name_key(w): w for w in ["Teresia", "Sancto", "Augustino", "Maria", "Magdalena", "Rosa"]}
        names, uncertain = pt.text_companions(
            "Arausióne, beatárum Teresiæ a Sancto Augustíno Maríæ Magdalénæ Lidoine et Rosæ, vírginum.", lex)
        self.assertEqual(names, ["Rosa"])
        self.assertEqual(uncertain, ["Teresia a Sancto Augustino Maríæ"])

    def test_hebrew_names_decline_too(self):
        lex = {pt.name_key(w): w for w in ["Michael", "Samuel", "Simeon", "David", "Leo"]}
        self.assertEqual(pt.nominative("Michaélis", lex), "Michael")
        self.assertEqual(pt.nominative("Samuélis", lex), "Samuel")
        self.assertEqual(pt.nominative("Simeónis", lex), "Simeon")
        self.assertEqual(pt.nominative("Davídis", lex), "David")
        self.assertEqual(pt.nominative("Leónis", lex), "Leo")

    def test_an_unknown_genitive_after_a_particle_is_reported(self):
        lex = {pt.name_key(w): w for w in ["Maria", "Columna", "Martinez", "Ioannes", "Brito"]}
        names, uncertain = pt.text_companions(
            "Valéntiæ, beatárum Maríæ a Columna Iacóbæ Martinez et Ioánnis de Brito, mártyrum.", lex)
        self.assertEqual(names, ["Ioannes de Brito"])
        self.assertEqual(uncertain, ["Maria a Columna Iacóbæ"])

    def test_a_footnote_name_printed_in_the_genitive_is_reported(self):
        names, skipped = pt.footnote_names(
            "Quarum nomina: Teresiæ Henricæ ab Annuntiatione Faurie, Mariæ; Anna Rosa.")
        self.assertEqual(names, ["Anna Rosa"])
        self.assertEqual(skipped, ["Teresiæ Henricæ ab Annuntiatione Faurie", "Mariæ"])

    def test_a_descriptor_after_a_comma_starts_no_name_in_the_text(self):
        lex = {pt.name_key(w): w for w in ["Michael", "Carvalho", "Petrus"]}
        names, _ = pt.text_companions("Nagasákii, beatórum Michaélis Carvalho, e Societáte Iesu, et Petri.", lex)
        self.assertEqual(names, ["Michael Carvalho", "Petrus"])

    def test_groups_named_by_a_number_or_plurimi_name_no_one(self):
        self.assertEqual(pt.subject_names("mr:0205-plurimi-martyres-ponti", "Sancti Plurimi Martyres Ponti"), [])
        self.assertEqual(pt.subject_names("mr:0220-quinque-martyres-tyri", "Sancti Quinque Martyres Tyri"), [])
        self.assertEqual(pt.subject_names("mr:0814-octingenti-martyres-hydrunti", "Sancti Octingenti Martyres Hydrunti"), [])
        self.assertEqual(pt.subject_names("mr:0407-ducenti-milites-martyres-sinopes",
                                          "Sancti Ducenti Milites Martyres Sinopes"), [])

    def test_the_declined_nominative_wins_over_a_known_genitive(self):
        lex = {pt.name_key(w): w for w in ["Maria", "Mariae", "Franciscus", "Francisci"]}
        self.assertEqual(pt.nominative("Maríæ", lex), "Maria")
        self.assertEqual(pt.nominative("Francísci", lex), "Franciscus")

    def test_an_uncertain_word_drops_its_whole_name_and_known_words_keep_their_spelling(self):
        lex = {pt.name_key(w): w for w in ["Teresia", "Sancto", "Augustino", "Maria", "Anna"]}
        names, uncertain = pt.text_companions(
            "Compéndii, sanctárum Teresiæ a Sancto Augustíno, Fictiánæ Secúndæ et Maríæ Annæ, vírginum.", lex)
        self.assertEqual(names, ["Teresia a Sancto Augustino", "Maria Anna"])
        self.assertEqual(uncertain, ["Fictiánæ"])


class ReviewFindingsTest(unittest.TestCase):
    """Found by the final review on the real data; each a name written wrong, twice, or not at all."""

    # 1: a name the read breaks off is reported, never written half; a genitive in -ae is ambiguous
    def test_a_name_broken_off_is_reported_not_written(self):
        lex = {pt.name_key(w): w for w in ["Richardus", "Iulianus", "Xystus", "Ioannes", "Cornelius"]}
        names, uncertain = pt.text_companions("Valéntiæ, beatórum Richárdi de los Ríos Fabregat et Iuliáni, mártyrum.", lex)
        self.assertEqual(names, ["Richardus de los Ríos Fabregat", "Iulianus"])
        names, uncertain = pt.text_companions("Romæ, sanctórum Xysti papæ Secúndi et sociórum.", lex)
        self.assertEqual(names, [])
        self.assertEqual(uncertain, ["Xystus"])

    def test_andreae_is_ambiguous_between_andrea_and_andreas(self):
        lex = {pt.name_key(w): w for w in ["Andrea", "Andreas"]}
        self.assertIsNone(pt.nominative("Andréæ", lex))

    # 2: "a Iesu et Maria" is one religious name; shared surnames are reported
    def test_et_inside_a_religious_name_does_not_split(self):
        names, _ = pt.footnote_names("Quarum nomina: Maria Raymunda a Iesu et Maria Kukolowicz, Anna Rosa.")
        self.assertEqual(names, ["Maria Raymunda a Iesu et Maria Kukolowicz", "Anna Rosa"])

    def test_two_religious_names_joined_by_et_are_two_persons(self):
        names, _ = pt.footnote_names(
            "Quorum nomina: Thomas a Sancto Hyacintho et Antonius a Sancto Dominico, Maria Daniela a Iesu et Maria Immaculata Jozwik.")
        self.assertEqual(names, ["Thomas a Sancto Hyacintho", "Antonius a Sancto Dominico",
                                 "Maria Daniela a Iesu et Maria Immaculata Jozwik"])

    def test_first_names_sharing_a_surname_are_reported(self):
        names, skipped = pt.footnote_names(
            "Quarum nomina: Ioanna, Magdalena et Petrina Sailland d'Espinatz, sorores; Maria et Renata Grillard; Anna Rosa.")
        self.assertEqual(names, ["Anna Rosa"])
        self.assertEqual(skipped, ["Ioanna", "Magdalena et Petrina Sailland d'Espinatz", "Maria et Renata Grillard"])

    # 3: groups, and a singular honorific never splits
    def test_more_groups_and_singular_subjects(self):
        self.assertEqual(pt.subject_names("mr:1216-plurimae-virgines-africa", "Sanctae Plurimae Virgines Africa"), [])
        self.assertEqual(pt.subject_names("mr:0630-protomartyres-sanctae-romanae-ecclesiae",
                                          "Sancti Protomartyres Sanctae Romanae Ecclesiae"), [])
        self.assertEqual(pt.subject_names("mr:0724-dominicus-mazzarello", "Beatus Modestinus a Iesu et Maria"),
                         ["Modestinus a Iesu et Maria"])
        self.assertEqual(pt.subject_names("mr:1229-david-rex-et-propheta", "Sanctus David Rex et Propheta"),
                         ["David Rex et Propheta"])

    # 5: descriptors before a name, parentheses inside it, descriptors between names in the text
    def test_a_name_after_a_leading_descriptor_is_read(self):
        names, _ = pt.footnote_names(
            "Quorum nomina: sancti episcopi Aloysius Versiglia, presbyteri Caesidius Giacomantonio, "
            "necnon Maria a Pace, atque Agatha Lin; filii eius Dominicus, religiosi e Societate Iesu.")
        self.assertEqual(names, ["Aloysius Versiglia", "Caesidius Giacomantonio", "Maria a Pace", "Agatha Lin", "Dominicus"])

    def test_parentheses_do_not_cut_a_name(self):
        # Another reading of a Vietnamese name is dropped; a secular name names the person (#116), the
        # religious name is the other.
        variants = {}
        names, _ = pt.footnote_names("Quorum nomina: Dominicus Nguyen Van (Doan) Xuyen, Maria (Clara) Nanetti.",
                                     variants=variants)
        self.assertEqual(names, ["Dominicus Nguyen Van Xuyen", "Clara Nanetti"])
        self.assertEqual(variants, {1: ["Maria Nanetti"]})

    def test_an_east_asian_reading_in_parentheses_is_not_a_secular_name(self):
        names, _ = pt.footnote_names("Quorum nomina: Dominicus Nguyễn Văn (Đoàn) Xuyên, Clemens (Bosio) Vom.")
        self.assertEqual(names, ["Dominicus Nguyễn Văn Xuyên", "Clemens Vom"])

    def test_a_shorter_religious_name_is_a_whole_other_name(self):
        self.assertEqual(pt.full_variant("Maria Genovefa Meunier", "Constantia Meunier"), "Constantia Meunier")
        self.assertEqual(pt.full_variant("Ioannes Sordi", "Cacciafronte"), "Ioannes Cacciafronte")

    def test_a_singular_descriptor_between_names_in_the_text_is_skipped(self):
        lex = {pt.name_key(w): w for w in ["Thomas", "Bosgrave", "Patricius", "Salmon"]}
        names, _ = pt.text_companions("Dorcestriæ, beatórum Thomæ Bosgrave, presbýteri, et Patrícii Salmon, mártyrum.", lex)
        self.assertEqual(names, ["Thomas Bosgrave", "Patricius Salmon"])

    # 7: the report never quotes the print
    def test_the_report_quotes_no_printed_form(self):
        import extract_persons as ep
        report = ep.render_report({"mr:0101-x-et-socii": [{"name": "X", "where": "text"}]},
                                  {"mr:0101-x-et-socii": {"uncertain": ["Accúrsii"], "skipped": ["beatæ Teresiæ"],
                                                          "socii_without_names": True}})
        self.assertNotIn("Accúrsii", report)
        self.assertNotIn("Teresiæ", report)
        self.assertIn("mr:0101-x-et-socii", report)


class VariantsTest(unittest.TestCase):
    """A person known by more than one name (2026-10-10 name-variants spec)."""

    def test_full_variant(self):
        self.assertEqual(pt.full_variant("Mamas", "Mames"), "Mames")
        self.assertEqual(pt.full_variant("Ioannes Sordi", "Cacciafronte"), "Ioannes Cacciafronte")
        self.assertEqual(pt.full_variant("Ioannes Cayx", "Ioannes Dumas"), "Ioannes Dumas")

    def test_footnote_variants_after_seu_vel_and_qui_et(self):
        variants = {}
        names, skipped = pt.footnote_names(
            "Quorum nomina: Dativus, qui et Sanator, Felix; Maximianus seu Maximus, Telica vel Tazelita, Victor.",
            variants=variants)
        self.assertEqual(names, ["Dativus", "Felix", "Maximianus", "Telica", "Victor"])
        self.assertEqual(skipped, [])
        self.assertEqual(variants, {0: ["Sanator"], 2: ["Maximus"], 3: ["Tazelita"]})

    def test_qui_et_with_no_name_before_adds_nothing(self):
        variants = {}
        names, _ = pt.footnote_names("Quorum nomina: qui et Sanator, Felix.", variants=variants)
        self.assertEqual((names, variants), (["Felix"], {}))

    def test_text_companion_variants_and_unread_ones(self):
        lex = {pt.name_key(w): w for w in ["Marina", "Margarita", "Theodorus", "Petrus"]}
        variants, unread = {}, []
        names, uncertain = pt.text_companions(
            "Romæ, sanctórum Marínæ seu Margarítæ, Theodóri seu Ficténtis et Petri, mártyrum.", lex,
            variants=variants, unread=unread)
        self.assertEqual((names, uncertain), (["Marina", "Theodorus", "Petrus"], []))
        self.assertEqual((variants, unread), ({0: ["Margarita"]}, ["Theodorus"]))

    def test_footnote_variants_become_also_and_qui_et_is_no_person(self):
        import extract_persons as ep
        foot = [{"mark": "1", "after": "x", "text": "Quorum nomina: Dativus, qui et Sanator, Maximianus seu Maximus."}]
        persons, issues = ep.eulogy_persons("mr:0212-x-et-socii", "", "…", foot, {}, {})
        self.assertEqual(persons, [
            {"name": "Dativus", "also": ["Sanator"], "where": {"footnote": 1}},
            {"name": "Maximianus", "also": ["Maximus"], "where": {"footnote": 1}},
        ])
        self.assertEqual(issues["variants_unread"], [])

    def test_a_text_subjects_variant_after_seu(self):
        import extract_persons as ep
        lex = {pt.name_key(w): w for w in ["Ioannes", "Kinga", "Cunegundis"]}
        persons, _ = ep.eulogy_persons("mr:0316-ioannes-sordi", "Sanctus Ioannes Sordi",
                                       "Mántuæ, sancti Ioánnis Sordi seu Cacciafronte, epíscopi.", [], lex, {})
        self.assertEqual(persons, [{"name": "Ioannes Sordi", "also": ["Ioannes Cacciafronte"], "where": "text"}])
        persons, _ = ep.eulogy_persons("mr:0724-kinga-sandeciae", "Sancta Kinga",
                                       "In Polónia, sanctæ Kingæ seu Cunegúndis, vírginis.", [], lex, {})
        self.assertEqual(persons, [{"name": "Kinga", "also": ["Cunegundis"], "where": "text"}])

    def test_an_unread_text_variant_is_an_issue_not_a_guess(self):
        import extract_persons as ep
        # Found as "Theodóri"; "Ficténtis" is a genitive the lexicon does not know: reported, not guessed.
        # (Mamas himself is not found at all, "Mamántis" being irregular: his variant is curated, Task 5.)
        lex = {pt.name_key("Theodorus"): "Theodorus"}
        persons, issues = ep.eulogy_persons("mr:0101-theodorus", "Sanctus Theodorus",
                                            "Romæ, sancti Theodóri seu Ficténtis, mártyris.", [], lex, {})
        self.assertEqual((persons, issues["variants_unread"]), ([{"name": "Theodorus", "where": "text"}], ["Theodorus"]))

    def test_curated_variants_are_added_and_checked(self):
        import extract_persons as ep
        by_id = {"mr:0817-mamas-caesareae": [{"name": "Mamas", "where": "text"}]}
        self.assertEqual(ep.apply_curated_variants(by_id, {"$comment": "x", "mr:0817-mamas-caesareae": {"Mamas": ["Mames"]}}), [])
        self.assertEqual(by_id["mr:0817-mamas-caesareae"], [{"name": "Mamas", "also": ["Mames"], "where": "text"}])
        self.assertEqual(ep.apply_curated_variants(by_id, {"mr:0817-mamas-caesareae": {"Mamas": ["Mames"]}}), [])  # no repeat
        self.assertEqual(by_id["mr:0817-mamas-caesareae"][0]["also"], ["Mames"])
        for bad in ({"mr:0817-mamas-caesareae": {"Nemo": ["X"]}}, {"mr:9999-x": {"Mamas": ["X"]}},
                    {"mr:0817-mamas-caesareae": {"Mamas": ["Mamas"]}}, {"mr:0817-mamas-caesareae": {"Mamas": ["Mam#es"]}},
                    {"mr:0817-mamas-caesareae": {"Mamas": [""]}}, {"mr:0817-mamas-caesareae": {"Mamas": "Mames"}}):
            self.assertTrue(ep.apply_curated_variants({"mr:0817-mamas-caesareae": [{"name": "Mamas", "where": "text"}]}, bad), bad)

    def test_validate_checks_also(self):
        import extract_persons as ep
        foot = {"mr:0212-x": [{"mark": "1", "after": "x", "text": "Quorum nomina: Dativus, qui et Sanator."}]}
        d = {"name": "Dativus", "where": {"footnote": 1}}
        ok = ep.validate({"mr:0212-x": [dict(d, also=["Sanator"])]}, foot, {"mr:0212-x"})
        self.assertEqual(ok, [])
        for also in ([], ["Dativus"], ["Sanator", "Sanator"], ["Sa#nator"], "Sanator"):
            self.assertTrue(ep.validate({"mr:0212-x": [dict(d, also=also)]}, foot, {"mr:0212-x"}), also)

    def test_the_report_lists_unread_variants_without_the_printed_form(self):
        import extract_persons as ep
        report = ep.render_report({"mr:0817-mamas-caesareae": [{"name": "Mamas", "where": "text"}]},
                                  {"mr:0817-mamas-caesareae": {"uncertain": [], "skipped": [], "printed_twice": [],
                                                     "variants_unread": ["Mamas"], "socii_without_names": False}})
        self.assertIn("- mr:0817-mamas-caesareae: Mamas", report)
        self.assertNotIn("Mamétis", report)

    def test_a_curated_variant_corrects_an_extracted_spelling(self):
        import extract_persons as ep
        by_id = {"mr:0515-caleb-aethiopiae": [{"name": "Caleb", "also": ["Elésbaan"], "where": "text"}]}
        self.assertEqual(ep.apply_curated_variants(by_id, {"mr:0515-caleb-aethiopiae": {"Caleb": ["Elesbaan"]}}), [])
        self.assertEqual(by_id["mr:0515-caleb-aethiopiae"][0]["also"], ["Elesbaan"])
        self.assertTrue(ep.apply_curated_variants(by_id, {"mr:0515-caleb-aethiopiae": {"Caleb": ["Abba", "Abba"]}}))
        self.assertTrue(ep.apply_curated_variants(by_id, {"mr:0515-caleb-aethiopiae": ["Abba"]}))

    def test_an_unread_footnote_variant_is_reported(self):
        import extract_persons as ep
        foot = [{"mark": "1", "after": "x", "text": "Quorum nomina: Eligius Herque seu du Roule, Felix."}]
        persons, issues = ep.eulogy_persons("mr:0903-x-et-socii", "", "…", foot, {}, {})
        self.assertEqual([p["name"] for p in persons], ["Eligius Herque", "Felix"])
        self.assertEqual(issues["variants_unread"], ["Eligius Herque"])

    def test_a_name_after_the_variant_in_one_segment_is_kept(self):
        variants = {}
        names, skipped = pt.footnote_names(
            "Quorum nomina: Maximianus seu Maximus et Felix, Dativus, qui et Sanator et Victor.", variants=variants)
        self.assertEqual((names, skipped), (["Maximianus", "Felix", "Dativus", "Victor"], []))
        self.assertEqual(variants, {0: ["Maximus"], 2: ["Sanator"]})

    def test_qui_et_inline_and_in_the_text_and_after_a_printed_form(self):
        import extract_persons as ep
        variants = {}
        names, _ = pt.footnote_names("Quorum nomina: Dativus qui et Sanator, Felix.", variants=variants)
        self.assertEqual((names, variants), (["Dativus", "Felix"], {0: ["Sanator"]}))
        lex = {pt.name_key(w): w for w in ["Dativus", "Felix", "Petrus"]}
        variants = {}
        names, _ = pt.text_companions("Romæ, sanctórum Datívi qui et Felícis, et Petri, mártyrum.", lex,
                                      variants=variants)
        self.assertEqual((names, variants), (["Dativus", "Petrus"], {0: ["Felix"]}))
        persons, _ = ep.eulogy_persons("mr:0101-dativus", "Sanctus Dativus",
                                       "Romæ, sancti Datívi, qui et Felícis, mártyris.", [], lex, {})
        self.assertEqual(persons, [{"name": "Dativus", "also": ["Felix"], "where": "text"}])

    def test_every_connective_gives_another_name(self):
        import extract_persons as ep
        variants = {}
        names, _ = pt.footnote_names("Quorum nomina: Telica vel Tazelita seu Tazelitus, Felix.", variants=variants)
        self.assertEqual((names, variants), (["Telica", "Felix"], {0: ["Tazelita", "Tazelitus"]}))
        lex = {pt.name_key(w): w for w in ["Kinga", "Cunegundis", "Cunegunda"]}
        persons, _ = ep.eulogy_persons("mr:0724-kinga-sandeciae", "Sancta Kinga",
                                       "In Polónia, sanctæ Kingæ seu Cunegúndis sive Cunegúndæ, vírginis.", [], lex, {})
        self.assertEqual(persons, [{"name": "Kinga", "also": ["Cunegundis", "Cunegunda"], "where": "text"}])

    def test_an_unread_variant_stays_reported_until_curated_for_that_person(self):
        import extract_persons as ep
        lex = {pt.name_key(w): w for w in ["Kinga", "Cunegundis"]}
        persons, issues = ep.eulogy_persons("mr:0724-kinga-sandeciae", "Sancta Kinga",
                                            "In Polónia, sanctæ Kingæ seu Cunegúndis sive Ficténtis, vírginis.",
                                            [], lex, {})
        self.assertEqual(persons, [{"name": "Kinga", "also": ["Cunegundis"], "where": "text"}])
        self.assertEqual(issues["variants_unread"], ["Kinga"])  # Cunegundis read, Ficténtis not
        by_id, all_issues = {"mr:0724-kinga-sandeciae": persons}, {"mr:0724-kinga-sandeciae": issues}
        self.assertEqual(ep.resolve_unread(by_id, all_issues, {}), {"mr:0724-kinga-sandeciae": issues})
        self.assertEqual(ep.resolve_unread(by_id, all_issues, {"mr:0724-kinga-sandeciae": {"Kinga": ["Fictens"]}}), {})


class SamePersonTest(unittest.TestCase):
    # 4: a fuller or shorter form of a subject is the same person, in the subject's form
    def test_a_footnote_name_extending_a_subject_is_not_added(self):
        import extract_persons as ep
        foot = [{"mark": "1", "after": "x", "text": "Quarum nomina: Rosalia Clotildis a Sancta Pelagia Bes, Anna Rosa."}]
        persons, _ = ep.eulogy_persons("mr:0711-rosalia-clotildis-a-sancta-pelagia-et-socii",
                                       "Beatae Rosalia Clotildis a Sancta Pelagia et sociae", "…", foot, {}, {})
        self.assertEqual([p["name"] for p in persons], ["Rosalia Clotildis a Sancta Pelagia", "Anna Rosa"])


class RepeatedNamesTest(unittest.TestCase):
    """Persons who share a name in one eulogy (2026-10-10 spec)."""

    def test_person_key(self):
        self.assertEqual(pt.person_key({"name": "Felix", "where": "text"}), "Felix")
        self.assertEqual(pt.person_key({"name": "Felix", "n": 2, "where": "text"}), "Felix#2")
        self.assertIsNone(pt.person_key({"kind": "place"}))

    def test_a_name_after_alius_or_adhuc_is_read(self):
        names, skipped = pt.footnote_names(
            "Quorum nomina: Felix; alius Felix, Emeritus; Rogatianus, alius Rogatianus, adhuc Rogatianus alius, "
            "Iulia altera.")
        self.assertEqual(names, ["Felix", "Felix", "Emeritus", "Rogatianus", "Rogatianus", "Rogatianus", "Iulia"])
        self.assertEqual(skipped, [])

    def test_every_occurrence_in_one_footnote_list_is_a_person(self):
        import extract_persons as ep
        foot = [{"mark": "1", "after": "x", "text":
                 "Quorum nomina: Felix, Secunda; alius Felix, Rogatus; Felix, Secunda."}]
        persons, _ = ep.eulogy_persons("mr:0212-x-et-socii", "", "…", foot, {}, {})  # no subject: footnote only
        self.assertEqual(persons, [
            {"name": "Felix", "where": {"footnote": 1}},
            {"name": "Secunda", "where": {"footnote": 1}},
            {"name": "Felix", "n": 2, "where": {"footnote": 1}},
            {"name": "Rogatus", "where": {"footnote": 1}},
            {"name": "Felix", "n": 3, "where": {"footnote": 1}},
            {"name": "Secunda", "n": 2, "where": {"footnote": 1}},
        ])
        self.assertEqual([list(p) for p in persons][2], ["name", "n", "where"])

    def test_a_subject_named_again_in_a_footnote_is_one_person(self):
        import extract_persons as ep
        foot = [{"mark": "1", "after": "x", "text": "Quorum nomina: Paulus Miki, Thomas."},
                {"mark": "2", "after": "y", "text": "Quorum nomina: Thomas, Paulus Miki."}]
        persons, _ = ep.eulogy_persons("mr:0206-paulus-miki-et-socii", "Sancti Paulus Miki et socii", "…",
                                       foot, {}, {})
        self.assertEqual(persons, [{"name": "Paulus Miki", "where": "text"},
                                   {"name": "Thomas", "where": {"footnote": 1}}])

    def test_a_repeat_in_a_footnote_list_is_another_person_even_when_the_name_was_listed_before(self):
        import extract_persons as ep
        # The subject Felix, named again in the footnote list, then "alius Felix": another person.
        foot = [{"mark": "1", "after": "x", "text": "Quorum nomina: Felix, Victor, alius Felix."}]
        persons, _ = ep.eulogy_persons("mr:0101-felix-et-socii", "Sancti Felix et socii", "…", foot, {}, {})
        self.assertEqual(persons, [{"name": "Felix", "where": "text"}, {"name": "Victor", "where": {"footnote": 1}},
                                   {"name": "Felix", "n": 2, "where": {"footnote": 1}}])
        # Felix in footnote 1, then "Felix, alius Felix" in footnote 2: the first is him again, the second another.
        foot = [{"mark": "1", "after": "x", "text": "Quorum nomina: Felix."},
                {"mark": "2", "after": "y", "text": "Quorum nomina: Felix, alius Felix."}]
        persons, _ = ep.eulogy_persons("mr:0101-x-et-socii", "", "…", foot, {}, {})
        self.assertEqual(persons, [{"name": "Felix", "where": {"footnote": 1}},
                                   {"name": "Felix", "n": 2, "where": {"footnote": 2}}])

    def test_a_name_printed_twice_in_a_row_without_alius_counts_once_and_is_reported(self):
        twice = []
        names, skipped = pt.footnote_names("Quorum nomina: Dominicus Toai, Emmanuel Le Phung, Emmanuel Le Phung, "
                                           "Felix; alius Felix, Rogatianus, Rogatianus alius.", printed_twice=twice)
        self.assertEqual(names, ["Dominicus Toai", "Emmanuel Le Phung", "Felix", "Felix", "Rogatianus", "Rogatianus"])
        self.assertEqual((skipped, twice), ([], ["Emmanuel Le Phung"]))

    def test_a_marked_repeat_in_the_text_is_read_and_marked(self):
        lex = {pt.name_key(w): w for w in ["Theodorus", "Ioannes", "Petrus"]}
        marked = []
        names, uncertain = pt.text_companions(
            "Hierosólymæ, sanctórum Theodóri, Theodóri alteríus, Ioánnis, Ioánnis alteríus et Petri, mártyrum.",
            lex, marked=marked)
        self.assertEqual((names, uncertain), (["Theodorus", "Theodorus", "Ioannes", "Ioannes", "Petrus"], []))
        self.assertEqual(marked, [1, 3])

    def test_a_marked_repeat_in_the_text_is_another_person(self):
        import extract_persons as ep
        lex = {pt.name_key(w): w for w in ["Callinicus", "Theodorus", "Ioannes"]}
        persons, issues = ep.eulogy_persons(
            "mr:1106-callinicus-et-socii", "Sancti Callinicus et socii",
            "Hierosólymæ, sanctórum Calliníci, Theodóri, Theodóri alteríus et Ioánnis, mártyrum.", [], lex, {})
        self.assertEqual(persons, [{"name": "Callinicus", "where": "text"}, {"name": "Theodorus", "where": "text"},
                                   {"name": "Theodorus", "n": 2, "where": "text"}, {"name": "Ioannes", "where": "text"}])
        self.assertEqual(issues["printed_twice"], [])

    def test_a_name_printed_twice_is_an_issue_for_the_report(self):
        import extract_persons as ep
        foot = [{"mark": "1", "after": "x", "text": "Quorum nomina: Emmanuel Le Phung, Emmanuel Le Phung, Felix."}]
        persons, issues = ep.eulogy_persons("mr:1124-x-et-socii", "", "…", foot, {}, {})
        self.assertEqual([p["name"] for p in persons], ["Emmanuel Le Phung", "Felix"])
        self.assertEqual(issues["printed_twice"], ["Emmanuel Le Phung"])
        report = ep.render_report({"mr:1124-x-et-socii": persons}, {"mr:1124-x-et-socii": issues}, noted=set())
        self.assertIn("mr:1124-x-et-socii: Emmanuel Le Phung (needs a curator note)", report)
        report = ep.render_report({"mr:1124-x-et-socii": persons}, {"mr:1124-x-et-socii": issues},
                                  noted={"mr:1124-x-et-socii"})
        self.assertIn("mr:1124-x-et-socii: Emmanuel Le Phung (noted)", report)

    def test_a_marked_first_relisting_in_a_footnote_is_another_person(self):
        import extract_persons as ep
        # The subject Felix, then a footnote list opening "alius Felix": another person, not him again.
        foot = [{"mark": "1", "after": "x", "text": "Quorum nomina: alius Felix, Victor."}]
        persons, _ = ep.eulogy_persons("mr:0101-felix-et-socii", "Sancti Felix et socii", "…", foot, {}, {})
        self.assertEqual(persons, [{"name": "Felix", "where": "text"},
                                   {"name": "Felix", "n": 2, "where": {"footnote": 1}},
                                   {"name": "Victor", "where": {"footnote": 1}}])

    def test_footnote_names_reports_which_names_are_marked(self):
        marked = []
        names, _ = pt.footnote_names("Quorum nomina: Felix, alius Felix, Rogatianus alius, Victor.", marked=marked)
        self.assertEqual((names, marked), (["Felix", "Felix", "Rogatianus", "Victor"], [1, 2]))

    def test_the_numbering_of_a_name_is_checked(self):
        import extract_persons as ep
        foot = {"mr:0212-x": [{"mark": "1", "after": "x", "text": "Quorum nomina: Felix; alius Felix; Felix."}]}

        def errors(persons):
            return ep.validate({"mr:0212-x": persons}, foot, {"mr:0212-x"})

        f1 = {"name": "Felix", "where": {"footnote": 1}}
        self.assertEqual(errors([f1, dict(f1, n=2), dict(f1, n=3)]), [])
        self.assertTrue(errors([f1, dict(f1, n=3)]))                 # a gap
        self.assertTrue(errors([f1, dict(f1, n=2), dict(f1, n=2)]))  # a duplicate
        self.assertTrue(errors([dict(f1, n=1)]))                     # n is written only from 2
        self.assertTrue(errors([f1, dict(f1, n="2")]))               # not an integer
        self.assertTrue(errors([f1, dict(f1, n=True)]))              # nor a boolean
        self.assertTrue(errors([dict(f1, name="Felix#2")]))          # # is the key's separator


class AblativeNamesTest(unittest.TestCase):
    """Names a footnote list prints after "cum" are ablatives (issue #81)."""

    LEX = {pt.name_key(w): w for w in ["Saturninus", "Felix", "Maria", "Hilarion", "Dativus"]}
    ABITINA = ("Quorum nomina: sancti Saturninus, presbyter, cum quattuor filiis, id est Saturnino iuniore et "
               "Felice, lectoribus, Maria et Hilarione, infante; Dativus, qui et Sanator, Felix; alius Felix, "
               "Felix iunior.")

    def test_names_after_cum_are_read_as_nominatives(self):
        names, skipped = pt.footnote_names(self.ABITINA, lexicon=self.LEX)
        self.assertEqual(names, ["Saturninus", "Saturninus iunior", "Felix", "Maria", "Hilarion", "Dativus",
                                 "Felix", "Felix", "Felix iunior"])
        self.assertEqual(skipped, [])

    def test_an_ablative_not_confirmed_by_the_lexicon_is_reported_not_written(self):
        names, skipped = pt.footnote_names(self.ABITINA, lexicon={})
        self.assertEqual(names[:2], ["Saturninus", "Dativus"])
        self.assertEqual(skipped, ["Saturnino iuniore", "Felice", "Maria", "Hilarione"])
        # Without a lexicon (as when the lexicon itself is built), nothing after "cum" is written.
        names, _ = pt.footnote_names(self.ABITINA)
        self.assertNotIn("Felice", names)
        self.assertNotIn("Hilarione", names)

    def test_the_ablative_ends_with_its_group(self):
        names, _ = pt.footnote_names("Quorum nomina: Petrus cum filio, id est Paulo; Ioannes, Hilario.",
                                     lexicon={pt.name_key(w): w for w in ["Paulus", "Hilario", "Petrus"]})
        self.assertEqual(names, ["Petrus", "Paulus", "Ioannes", "Hilario"])

    def test_ablative_endings(self):
        lex = {pt.name_key(w): w for w in ["Felix", "Hilarion", "Victor", "Gregorius", "Agnes", "Florens", "Maria"]}
        self.assertEqual([pt.ablative_nominative(w, lex) for w in
                          ["Felice", "Hilarione", "Victore", "Gregorio", "Agnete", "Florente", "Maria", "Nemine"]],
                         ["Felix", "Hilarion", "Victor", "Gregorius", "Agnes", "Florens", "Maria", None])
        self.assertEqual(pt.ablative_nominative("iuniore", {}), "iunior")

    def test_iunior_is_part_of_a_name(self):
        names, _ = pt.footnote_names("Quorum nomina: Antonius Vilela Cid, Antonius Vilela iunior et filia eius, "
                                     "Felix senior.")
        self.assertEqual(names, ["Antonius Vilela Cid", "Antonius Vilela iunior", "Felix senior"])

    def test_the_abitinian_felixes_are_numbered_in_printed_order(self):
        import extract_persons as ep
        foot = [{"mark": "1", "after": "x", "text": self.ABITINA}]
        persons, issues = ep.eulogy_persons("mr:0212-martyres-abitinenses", "Sancti martyres Abitinenses", "…",
                                            foot, self.LEX, {})
        self.assertEqual([pt.person_key(p) for p in persons],
                         ["Saturninus", "Saturninus iunior", "Felix", "Maria", "Hilarion", "Dativus", "Felix#2",
                          "Felix#3", "Felix iunior"])
        self.assertEqual(issues["skipped"], [])
        self.assertEqual(ep.validate({"mr:0212-martyres-abitinenses": persons}, {"mr:0212-martyres-abitinenses": foot},
                                     {"mr:0212-martyres-abitinenses"}), [])


class Issue89And92Test(unittest.TestCase):
    """A relative's genitive is no person; "do"/"des" are particles (#89). A subject's fuller printed
    name is the subject, kept in its also (#92)."""

    def test_do_and_des_are_particles(self):
        names, _ = pt.footnote_names("Quorum nomina: Iosephus do Porto, Claudius Franciscus Gagnières des Granges.")
        self.assertEqual(names, ["Iosephus do Porto", "Claudius Franciscus Gagnières des Granges"])

    def test_a_relative_named_by_a_genitive_is_reported_not_written(self):
        names, skipped = pt.footnote_names("Quorum nomina: Antonius Vilela iunior et filia eius, "
                                           "filia Francisci Dias iunioris, Franciscus de Bastos.")
        self.assertEqual(names, ["Antonius Vilela iunior", "Franciscus de Bastos"])
        self.assertEqual(skipped, ["filia Francisci Dias iunioris"])
        # "filii eius Dominicus": the children are named, in the nominative.
        names, _ = pt.footnote_names("Quorum nomina: Ioannes Tomachi et filii eius Dominicus, Michael.")
        self.assertEqual(names, ["Ioannes Tomachi", "Dominicus", "Michael"])

    def test_a_subjects_fuller_name_in_the_text_is_the_subject(self):
        import extract_persons as ep
        lex = {pt.name_key(w): w for w in ["Fridericus", "Carolus", "Rubio", "Alvarez", "Primus"]}
        persons, _ = ep.eulogy_persons(
            "mr:0725-carolus-rubio-alvarez-et-socii", "Beati Fridericus Rubio Alvarez et socii",
            "Calatayúd, beatorum martyrum Friderici Caroli Rubio Alvarez et Primi.", [], lex, {})
        self.assertEqual(persons, [
            {"name": "Fridericus Rubio Alvarez", "also": ["Fridericus Carolus Rubio Alvarez"], "where": "text"},
            {"name": "Primus", "where": "text"},
        ])

    def test_a_companion_is_not_taken_for_the_subject_by_its_first_name_alone(self):
        self.assertTrue(ep_fuller("Ioannes Petrus Ruiz", "Ioannes Ruiz"))
        self.assertFalse(ep_fuller("Ioannes Petrus Garcia", "Ioannes Ruiz"))   # another surname
        self.assertFalse(ep_fuller("Ioannes Ruiz", "Ioannes Ruiz"))             # the same name
        self.assertFalse(ep_fuller("Ruiz Ioannes", "Ioannes Ruiz"))             # not in order


def ep_fuller(a, b):
    import extract_persons as ep
    return ep._fuller(a, b)



class TitledPersonsTest(unittest.TestCase):
    """Persons carry their titles: apostles, evangelists, prophets and the Old Testament figures."""

    def test_the_old_testament_persons_carry_their_titles(self):
        self.assertEqual(pt.subject_names("mr:1009-abraham-patriarcha", "Sanctus Abraham Patriarcha"),
                         ["Abraham Patriarcha"])
        self.assertEqual(pt.subject_names("mr:1229-david-rex-et-propheta", "Sanctus David Rex et Propheta"),
                         ["David Rex et Propheta"])
        self.assertEqual(pt.subject_names("mr:0826-melchisedech-rex-et-sacerdos",
                                          "Sanctus Melchisedech Rex et Sacerdos"), ["Melchisedech Rex et Sacerdos"])

    def test_a_plural_title_is_each_persons_own(self):
        self.assertEqual(pt.subject_names("mr:0503-philippus-et-iacobus-apostoli", "Sancti Philippus et Iacobus Apostoli"),
                         ["Philippus Apostolus", "Iacobus Apostolus"])
        self.assertEqual(pt.subject_names("mr:0704-osee-et-aggaeus-prophetae", "Sancti Osee et Aggaeus Prophetae"),
                         ["Osee Propheta", "Aggaeus Propheta"])
        self.assertEqual(pt.subject_names("mr:0929-michael-gabriel-et-raphael-archangeli",
                                          "Sancti Michael, Gabriel et Raphael Archangeli"),
                         ["Michael Archangelus", "Gabriel Archangelus", "Raphael Archangelus"])

    def test_feasts_of_an_apostle_name_him_with_his_title(self):
        self.assertEqual(pt.subject_names("mr:0125-conversio-pauli-apostoli", "Conversio Sancti Pauli Apostoli"),
                         ["Paulus Apostolus"])
        self.assertEqual(pt.subject_names("mr:0222-cathedra-petri-apostoli", "Cathedra Sancti Petri Apostoli"),
                         ["Petrus Apostolus"])


if __name__ == "__main__":
    unittest.main()
