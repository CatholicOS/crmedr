import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import extract_subjects as s  # noqa: E402


class VernacularSubjectTest(unittest.TestCase):
    def test_saint_of_the_place_is_skipped_for_the_subject(self):
        it = "A Fictopoli presso San Paolo sulla via Fittizia, beato Fictitio, sacerdote."
        self.assertEqual(s.vern_subject("mr:0101-fictitius", it, s.IT_M), "Beato Fictitio")

    def test_no_name_match_and_no_latin_gives_nothing(self):
        it = "A Fictopoli presso San Paolo sulla via Fittizia, la memoria dei fedeli."
        self.assertIsNone(s.vern_subject("mr:0101-fictitius", it, s.IT_M))

    def test_aligned_with_the_latin_subject(self):
        la = "In monastério Sancti Fictii, beáti Altrónis, mónachi."
        it = "Nel monastero di San Fittio, beato Altrone, monaco."
        self.assertEqual(s.vern_subject("mr:0101-ignotus", it, s.IT_M, la), "Beato Altrone")

    def test_english_lowercase_honorific(self):
        en = "At Fictopolis, at Saint Paul’s on the Fictive Way, blessed Fictitius, priest."
        self.assertEqual(s.vern_subject("mr:0101-fictitius", en, s.EN_M), "Blessed Fictitius")

    def test_order_named_after_a_saint(self):
        en = "At Fictopolis, blessed Altro, priest of the Order of Saint Augustine."
        la = "Fictópoli, beáti Altrónis, presbýteri ex Ordine Sancti Augustíni."
        self.assertEqual(s.vern_subject("mr:0101-altro", en, s.EN_M, la), "Blessed Altro")

    def test_elided_italian_honorific(self):
        it = "A Fictopoli, al tempo di san Gregorio Magno, sant’Eufittio, vescovo."
        la = "Fictópoli, témpore sancti Gregórii Magni, sancti Eufittii, epíscopi."
        self.assertEqual(s.vern_subject("mr:0101-eufittius", it, s.IT_M, la), "Sant’Eufittio")
        self.assertEqual(s.vern_subject("mr:0101-ignotus", "Sant’Altrone, monaco.", s.IT_M), "Sant’Altrone")

    def test_italian_name_must_be_capitalized(self):
        it = "A Fictopoli, beato Fictitio, che condusse una santa vita."
        self.assertEqual([m.group(2) for m in s.IT_M.finditer(it)], ["Fictitio"])

    LA_TEMPORE = "Fictópoli, témpore sancti Gregórii papæ, sancti Guillélmi, abbátis."
    IT_TEMPORE = "A Fictopoli, al tempo di san Gregorio papa, san Guglielmo, abate."
    EN_TEMPORE = "At Fictopolis, in the time of Saint Gregory the pope, Saint William, abbot."

    def test_temporal_reference_is_not_the_subject(self):
        # Neither name matches the slug: the Latin position decides, and the saint
        # in "tempore sancti ..." only dates the eulogy.
        self.assertEqual(s.latin_subject_index(self.LA_TEMPORE), 1)
        self.assertEqual(s.vern_subject("mr:0101-ignotus", self.IT_TEMPORE, s.IT_M, self.LA_TEMPORE),
                         "San Guglielmo")
        self.assertEqual(s.vern_subject("mr:0101-ignotus", self.EN_TEMPORE, s.EN_M, self.LA_TEMPORE),
                         "Saint William")

    def test_fuzzy_slug_match_only_at_the_subject_position(self):
        # "egregius" is fuzzily like "Gregorio" but names neither saint.
        self.assertEqual(s.vern_subject("mr:0101-egregius", self.IT_TEMPORE, s.IT_M, self.LA_TEMPORE),
                         "San Guglielmo")
        self.assertEqual(s.vern_subject("mr:0101-egregius", self.EN_TEMPORE, s.EN_M, self.LA_TEMPORE),
                         "Saint William")

    def test_exact_slug_prefix_still_wins_anywhere(self):
        # No Latin to align with: an exact four-letter match on the slug decides.
        en = "At Fictopolis, in the time of Saint Gregory the pope, Saint Fictitius, abbot."
        it = "A Fictopoli, al tempo di san Gregorio papa, san Fictizio, abate."
        self.assertEqual(s.vern_subject("mr:0101-fictitius", en, s.EN_M), "Saint Fictitius")
        self.assertEqual(s.vern_subject("mr:0101-fictitius", it, s.IT_M), "San Fictizio")

    def test_drop_cap_heading(self):
        self.assertEqual(s.vern_subject("mr:0101-fictitius", "San Fittizio, vescovo.", s.IT_M), "San Fittizio")


if __name__ == "__main__":
    unittest.main()


class LatinSubjectTest(unittest.TestCase):
    def test_accented_honorific(self):
        # crmedr#95: "beátæ" is Beata, not the "Sanctus" of an honorific not found.
        text = "Apud Rhédones in Gállia, beátæ Maríæ a Cruce (Ioánnæ) Jugan, vírginis."
        self.assertEqual(s.la_subject("mr:0829-ioanna-jugan", text), "Beata Ioanna Jugan")

    def test_gender_from_the_printed_honorific(self):
        self.assertEqual(s.la_subject("mr:0603-conus", "In monastério Sanctæ Maríæ de Cadóssa, sancti Coni, mónachi."),
                         "Sanctus Conus")
        self.assertEqual(s.la_subject("mr:0312-fina", "Apud oppidum Sancti Geminiáni, beátæ Finæ, vírginis."),
                         "Beata Fina")

    def test_sancti_in_the_name_takes_no_second_honorific(self):
        # The Holy Innocents: "sancti" is part of their name (curator, 2026-12-21), not an honorific to add.
        text = "Festum sanctórum Innocéntium mártyrum. Púeri, qui Béthlehem Iudæ ab Heróde ímpio rege interfécti sunt."
        self.assertEqual(s.la_subject("mr:1228-sancti-innocentes", text), "Sancti Innocentes")

    def test_another_saint_named_first_is_not_the_subject(self):
        text = "Romæ apud sanctum Damiánum sanctæ Agnétis, vírginis et mártyris."
        self.assertEqual(s.la_subject("mr:1116-agnes", text), "Sancta Agnes")

    def test_a_noun_may_stand_between_honorific_and_name(self):
        text = "In Coréa, sanctárum mártyrum Ágathæ Yi, vírginis, et Terésiæ Kim, víduæ."
        self.assertEqual(s.la_subject("mr:0109-agatha-yi-et-teresia-kim", text), "Sanctae Agatha Yi et Teresia Kim")

    def test_the_id_gives_the_number(self):
        # The honorific agrees with the first name; the companions make the subject plural.
        text = "In Gállia, beáti Petri Iacóbi Maríæ Vitális, presbýteri, et sociórum."
        self.assertEqual(s.la_subject("mr:0902-petrus-iacobus-maria-vitalis-et-socii", text),
                         "Beati Petrus Iacobus Maria Vitalis et socii")
        # Two titles of one person are not a pair.
        text = "Commemorátio sancti David, regis et prophétæ."
        self.assertEqual(s.la_subject("mr:1229-david-rex-et-propheta", text), "Sanctus David Rex et Propheta")

    def test_sancti_in_a_place_name_is_not_a_group(self):
        text = "In óppido Burgi Sancti Sepúlcri, beáti Ubáldi, presbýteri."
        self.assertEqual(s.la_subject("mr:0409-ubaldus-de-burgo-sancti-sepulcri", text),
                         "Beatus Ubaldus de Burgo Sancti Sepulcri")


class LatinSubjectOverridesTest(unittest.TestCase):
    def test_cei_only_eulogies_keep_their_latin_subjects(self):
        self.assertEqual(s.LA_SUBJECT_OVERRIDES, {
            "mr:0712-proclus-et-hilarion": "Sancti Proclus et Hilarion",
            "mr:0825-eusebius-et-socii": "Sancti Eusebius et socii",
            "mr:0709-maria-a-iesu-crucifixo": "Beata Maria a Iesu Crucifixo Petkovic",
        })


class ItalianLabelTest(unittest.TestCase):
    """#75: names cut at a particle, the -et-socii form, CEI stress marks."""

    def test_name_runs_through_surname_particles(self):
        it = "A Fictopoli, beato Giovanni Battista Fittizio du Fictier de la Fictière, sacerdote."
        self.assertEqual(s.vern_subject("mr:0101-ioannes-baptista-fictitius", it, s.IT_M),
                         "Beato Giovanni Battista Fittizio du Fictier de la Fictière")

    def test_bracketed_baptismal_name_and_descriptor_are_skipped(self):
        it = "A Fictopoli, beati martiri Edmigio (Isidoro) Primo Fittizio e compagni, martiri."
        self.assertEqual(s.vern_subject("mr:0101-edmigius-primo-fictitius-et-socii", it, s.IT_M),
                         "Beati Edmigio Primo Fittizio")

    def test_stress_marks_are_removed_from_italianized_names(self):
        self.assertEqual(s.it_label("mr:0101-fictitius", "San Fittízio", la_text="sancti Fictítii"),
                         "San Fittizio")
        self.assertEqual(s.it_label("mr:0101-fictitius", "Sant’Ágabo", la_text="sancti Ágabi"), "Sant’Agabo")

    def test_spelling_accents_are_kept(self):
        # Final accents are Italian spelling; a surname the Latin prints too is foreign spelling.
        self.assertEqual(s.it_label("mr:0101-maria-a-iesu", "Beata Maria di Gesù García",
                                    la_text="beátae Maríae a Iesu García"), "Beata Maria di Gesù García")

    def test_et_socii_takes_e_compagni(self):
        self.assertEqual(s.it_label("mr:0101-fictitius-et-socii", "Santi Fittizio"), "Santi Fittizio e compagni")
        self.assertEqual(s.it_label("mr:0101-fictitius-et-socii", "Santi martiri Fittizio e dodici compagni"),
                         "Santi Fittizio e compagni")
        self.assertEqual(s.it_label("mr:0101-fictitius-et-socii", "Sant’Fittizio e Altrone"),
                         "Santi Fittizio e compagni")
        self.assertEqual(s.it_label("mr:0101-fictitius-et-socii", "Beato Fittizio"), "Beati Fittizio e compagni")

    def test_et_socii_women_take_e_compagne(self):
        self.assertEqual(s.it_label("mr:0101-fictitia-et-socii", "Beata Fittizia"), "Beate Fittizia e compagne")
        self.assertEqual(s.it_label("mr:0101-fictitius-et-socii", "Beati Fittizio",
                                    "beati Fittizio e cinque compagne, martiri."), "Beati Fittizio e compagne")

    def test_elided_honorific_takes_the_companions_gender(self):
        self.assertEqual(s.it_label("mr:0101-agnes-et-socii", "Sant’Agnese", "sant’Agnese e compagne, vergini."),
                         "Sante Agnese e compagne")
        self.assertEqual(s.it_label("mr:0101-andreas-et-socii", "Sant’Andrea e compagni"),
                         "Santi Andrea e compagni")

    def test_singular_and_feminine_descriptors_are_skipped(self):
        it = "A Fictopoli, passione del santo martire Giovanni Fittizio, sacerdote."
        self.assertEqual(s.vern_subject("mr:0101-ioannes-fictitius", it, s.IT_M), "Santo Giovanni Fittizio")
        self.assertEqual(s.it_label("mr:0101-ioannes-fictitius", "Santo Giovanni Fittizio"), "San Giovanni Fittizio")
        it = "A Fictopoli, sante sorelle Fittizia e Altrona, vergini."
        self.assertEqual(s.vern_subject("mr:0101-fictitia-et-altrona", it, s.IT_M), "Sante Fittizia e Altrona")

    def test_religious_name_with_e_is_not_cut(self):
        self.assertEqual(s.it_label("mr:0101-fictitius-a-iesu-et-socii", "Beati Fittizio di Gesù e Maria"),
                         "Beati Fittizio di Gesù e Maria e compagni")

    def test_descriptor_before_a_name_is_dropped(self):
        self.assertEqual(s.it_label("mr:0101-fictitius-et-altro", "Santi martiri Fittizio e Altrone"),
                         "Santi Fittizio e Altrone")
        self.assertEqual(s.it_label("mr:0101-ioannes-fictitius", "Santo martire Giovanni Fittizio"),
                         "San Giovanni Fittizio")

    def test_group_keeps_its_noun(self):
        self.assertEqual(s.it_label("mr:0101-martyres-fictitiani", "Santi martiri Fittiziani"),
                         "Santi martiri Fittiziani")
