# Draft canonical IDs — Martyrologium Romanum (CRMEDR working document)

Generated mechanically from the Latin texts (editio altera 2004, 'elaborazione' transcription,
corrected against the Vatican print where noted). **All IDs are drafts for committee review.**

## Scheme

`mr:MMDD-slug` — MMDD anchors the entry's placement in the editio altera 2004;
the slug is the Latin nominative lemma of the first-named subject (corrected where the 2004 editions misprint the name: mr:0603-paulus-dong, see Special identity decisions), ASCII-folded,
lowercase, honorific-free (no sanctus/beatus; one exception, where *sancti* is part of the name: mr:1228-sancti-innocentes, see Special identity decisions). The day is part of the identity: `MMDD`
is the day an edition prints the eulogy. Each edition's position within the day (entry
number, asterisk, unnumbered) is a per-edition attribute, not part of the identity; a
eulogy printed on another day has its own ID there, linked by `same_eulogy` (#49).

Rules applied, in order:
1. Personal names extracted after the first sanctity marker (sancti/beatae/sanctorum...);
   genitive converted to nominative by declension rules + a curated irregular map.
2. Religious-name titles after a/de remain uninflected (teresia-a-iesu, ignatius-de-loyola).
   A consecrated person printed with a secular name in parentheses is named by that secular name
   and the surname, unless the religious name is the one the saint is known by (see "Secular
   name first", #116).
3. Papal ordinals rendered as roman numerals (pius-x, clemens-i); non-papal regnal
   ordinals remain Latin adjectives (ludovicus-nonus).
4. Cognomento epithets appended (petrus-chrysologus, albertus-magnus).
5. Two named subjects: both joined (cosmas-et-damianus), the second by its full name
   (ioannes-fisher-et-thomas-more). Three or more, or explicit 'et sociorum' or other
   companions (*et decem martyrum*): first-named + et-socii (paulus-miki-et-socii). Exception (curator,
   2027-01-02): the companions' names instead of -et-socii when -et-socii, even with its place, is
   already another group's on another day: the second (and third) names as printed
   (cyriacus-et-paulillus, faustus-dius-et-ammonius); see "Shared slugs across days".
6. Marian titles: maria + invocation (maria-de-lourdes, maria-de-guadalupe).
7. Christological/liturgical feasts: manual override slugs (see below).
8. Anonymous groups: [number-]class-<place in the genitive>, "the martyrs *of* X"
   (quadraginta-milites-sebastes, martyres-alexandriae); a group known by a name or a
   demonym takes that name in the nominative plural (martyres-scillitani,
   monachi-abrahamitae).
9. Same-slug collisions within a day: the day's lead keeps the bare slug; numbered
   entries take the place of death (or see, in the genitive) or an epithet; never a number
   (mr:0408-dionysius-2 became mr:0408-dionysius-corinthi, #59).

## Special identity decisions

**Feb 28/29**: the four leap-day elogia printed twice in both IT and LA editions carry
ONE identity each, anchored at 0229; the Feb 28 rows bear the same ID:
- mr:0229-hilarius-papa (also at Feb 28, voce 4)
- mr:0229-oswaldus-vigorniae (also at Feb 28, voce 5)
- mr:0229-antonia-de-florentia (also at Feb 28, voce 6)
- mr:0229-augustus-chapdelaine (also at Feb 28, voce 7)

**Entries absent from the "with IDs" workbook** (both present in the parallel-texts
workbook, whose reviewer comments document their numbering across editions):
- mr:0104-abrunculus — entry 2* in the Latin print (its entry is now 2 in the registry),
  absent from the Italian (CEI) edition and from Mons. Barba's Word transcription
- mr:0104-emmanuel-gonzalez-garcia — entry 12* in the Latin print (entry 12 in the
  registry), numbered 11* in the Italian (CEI) edition (`editions` entry 11) and in Mons.
  Barba's Word transcription (Bl. M. González García,
  canonized 2016: status change with no ID change, as intended)

**Per-edition asterisk discrepancies (29)**: the registry follows the Latin print; each
affected entry carries a note. All were counter-verified against the page scans of BOTH
editions (July 2026), independently of the digitized workbook:

- *Latin editio altera 2004 print*: presence claims via the OCR text layer with visual
  spot-checks (sancti Servuli 4\*, sancti Wendelini 8\*, sancti Gohardi 7\* confirmed on
  scan), and every absence claim visually confirmed on the scan (clean bold numbers with
  asterisked neighbouring entries ruling out OCR dropout).
- *Italian (CEI) edition print*: all 23 claimed unasterisked entries visually confirmed
  as plain numbers on the scans (each adjacent to cleanly printed asterisked entries),
  and all 6 claimed asterisked entries confirmed (Rebecca 11\* and the Nam Định martyrs
  11\* visually; the remaining four via the OCR text layer, where asterisk presence is
  reliable). The workbook's CEI digitization is therefore fully corroborated for these
  entries: no transcription taint detected.

Asterisked in the Latin print, no asterisk in the CEI edition (23):
mr:0104-ferreolus (4\*), mr:0104-rigomerus (5\*), mr:0104-pharaildis (7\*),
mr:0122-ladislaus-batthyany-strattmann (15\*), mr:0502-boleslaus-strzelecki (12\*),
mr:0512-imelda-lambertini (10\*), mr:0524-servulus-tergestis (4\*), mr:0611-bardo-moguntiae (4\*),
mr:0624-gohardus-nannetum (7\*) — note: the earlier draft called this entry "Goardo" without a date;
it is Gohardus of Nantes at June 24, not Goar of the Rhine (July 6, plain 7.) nor
Agoardus (June 24, plain 4.), both of which were visually confirmed unasterisked —
mr:0711-leontius-burdigalae (5\*), mr:0718-olga-mackiv (13\*), mr:0730-godeleva-gistellae (6\*),
mr:0802-betharius-carnuti (8\*), mr:0807-donatus-vesontione (7\*),
mr:0909-franciscus-garate-aranguren (10\*), mr:1021-wendelinus-trevirorum (8\*), mr:1026-eata-axeloduni (7\*),
mr:1103-libertinus-agrigenti (3\*), mr:1103-odrada-alemi (10\*), mr:1118-theofredus-vellavorum (6\*),
mr:1119-eudo-vellavorum (6\*), mr:1215-marinus-cavensis (3\*), mr:1230-egwinus-eveshamii (7\*).

Plain in the Latin print, asterisked in the CEI edition (6):
mr:0323-rebecca-ar-rayyas (11.), mr:0812-iacobus-do-mai-nam-et-socii (11., Nam Định martyrs),
mr:0821-iosephus-dang-dinh-vien (11., Hưng Yên), mr:1201-domnolus-parisiensis (5.), mr:1203-lucius-curiae (5., Chur),
mr:1212-simon-phan-dac-hoa (11., Phan Đắc Hòa).

**Slug correction**: the workbook ID mr:0206-paulus-mikus-et-socii is corrected on
extraction to mr:0206-paulus-miki-et-socii — surnames are not latinized unless an
already well-known Latin form exists (rule 5's example shows the intended form).

**Slug correction (#84)**: the workbook ID mr:0903-ioannes-pak-hu-ja-et-socii is corrected
to mr:0903-ioannes-pak-hu-jae-et-socii. The print declines only *Ioánnis* and leaves the
Korean given name *Hu-jae* (박후재) as it is; its final *-ae* was read as a Latin genitive.
The Latin subject follows the other Korean subjects: Sancti Ioannes Pak Hu Jae et socii.

**Old Testament titles**: as the prophets keep `-propheta`, the apostles `-apostolus` and
mr:1229-david-rex-et-propheta its titles, four Old Testament figures keep the title the 2004
Latin gives them: mr:1009-abraham-patriarcha (*patriárchæ et ómnium credéntium patris*; the
only Old Testament patriarch in the 1630, 1749, 1914 and 2004 editions), mr:0926-gedeon-iudex
(*qui iudex fuit in Israel*), mr:0826-melchisedech-rex-et-sacerdos (*regis Salem et sacerdótis
Dei altíssimi*) and mr:0701-aaron-sacerdos (*sacérdos Véteris Testaménti*). Their Latin subjects
carry the title (Sanctus Abraham Patriarcha); the person is named without it (Abraham).

**Apostles and evangelists**: Matthew and John, whom the 2004 Latin calls *Apóstoli et
Evangelístæ*, keep both titles: mr:0921-matthaeus-apostolus-et-evangelista and
mr:1227-ioannes-apostolus-et-evangelista. Their persons stay Matthaeus Apostolus and Ioannes
Apostolus, as the other apostles.

**A pair of martyrs** (#95): the eulogy of 27 September (entry 11) names two martyrs, Francisca
Xaveria Fenollosa Alcayna and Herminia Martínez Amigó:
mr:0927-francisca-xaveria-fenollosa-alcayna-et-herminia-martinez-amigo. Its Latin prints the
honorific misprinted (*betárum*, in data/misprints.json); the subject is Beatae, as printed in the
Italian (*beate martiri*).

**The archangels** (#113): the eulogy of 29 September is the feast of Michael, Gabriel and
Raphael, *archangelórum*, not a saint and his companions: mr:0929-michael-gabriel-et-raphael-archangeli.
Its persons carry the title, as the apostles do: Michael Archangelus, Gabriel Archangelus, Raphael
Archangelus.

**Two cities read as saints** (#109): the eulogies of 17 March and 23 June commemorate *plurimórum
sanctórum mártyrum Alexandríæ* and *… Nicomedíæ*, many unnamed martyrs of the city, not a saint named
after it: mr:0317-alexandria → mr:0317-plurimi-martyres-alexandriae and mr:0623-nicomedia →
mr:0623-plurimi-martyres-nicomediae, as mr:0209-plurimi-martyres-alexandriae. They name no person; the
city is their place of death (curated, since it does not open the text).

**Joseph the Worker** (#248): the eulogy of 1 May is the memorial of Saint Joseph the Worker
(*Sancti Ioseph opíficis*), not of Joseph as Spouse of the Blessed Virgin Mary, whose solemnity is
19 March: mr:0501-ioseph-sponsus-mariae → mr:0501-ioseph-opifex. The ID follows its subject, Sanctus
Ioseph Opifex; the person mentioned is Joseph (Q128267), as on 19 March.

**Joseph, Spouse of the Blessed Virgin Mary** (#251): the subject of mr:0319-ioseph-sponsus-mariae
carries the full title, Sanctus Ioseph Sponsus Beatae Mariae Virginis. The ID keeps its short form; the
title is a discriminator, so the person stays Ioseph (Q128267).

**Simeon bar Sabas and his companions** (#250): the first eulogy of 17 April commemorates Simeon
bar Sabas, bishop of Seleucia and Ctesiphon, with a *turba centum ámplius sociórum*, bishops,
priests and clerics put to the sword before him: mr:0417-simeon-seleuciae →
mr:0417-simeon-bar-sabas-et-socii (Sancti Simeon bar Sabas et socii). Its person is Simeon bar Sabas
(Q2166439). The next eulogy, mr:0417-plurimi-martyres-persidis, keeps its ID: it commemorates the many
martyrs *post óbitum sancti Symeónis*, so Symeon there is a person mentioned, not its subject.

**The Holy Innocents** (curator, 2026-12-21, from the bare-names review): mr:1228-innocentes → mr:1228-sancti-innocentes. They are not canonized saints, and *sancti* here is not the honorific of a saint or blessed: it means "holy" and is part of their name, the Holy Innocents (*Festum sanctórum Innocéntium mártyrum*), so the slug keeps it, and they need no place. The old ID is not kept as deprecated: deprecated IDs are those of eulogies of earlier editions that the 2004 edition no longer holds.

**Paul Dương** (curator, 2026-12-23): mr:0603-petrus-dong → mr:0603-paulus-dong. All three 2004 editions name the martyr of 3 June 1862 Peter (*Petri Ðông*), but the Holy See names him Paul in the brief of beatification (AAS 43, 1951, p. 308), in the decretal letter of canonization *Quasi semine sanguinis* (1988) and in its list of the 117 martyrs, and no other of the 117 died on 3 June. *Petrus* is recorded as a misprint in data/misprints.json and the ID follows the corrected name; the texts stay as printed, and data/persons_variants_curated.json keeps *Petrus Dong* as the printed form. The old ID is not kept as deprecated, as for the Holy Innocents: the identifiers had not yet been released.

**Secular or religious name, three IDs moved** (curator, 2026-12-29 and 2026-12-31, from the review of the 222
persons printed «Religious (Secular) Surname»; #325). By the rule of "Secular name first" below, the ID takes the
secular name unless the person is known by the religious name:
- mr:0207-aegidius-maria-a-sancto-ioseph → mr:0207-franciscus-pontillo. St Giles Mary of St Joseph is not known
  by his religious name the way Pius of Pietrelcina is. *Pontillo* is the official form, not a misprint: the
  decretal letter of canonization *Ite ergo* (2 June 1996) has «saeculari nomine Franciscus Pontillo appellatus»
  and «ex Cataldo Pontillo et Gratia Procaccio»; *Postillo*, in the title of the Vatican's Italian biography
  and on Wikipedia, is a variant. Person "Franciscus Pontillo", variant "Aegidius Maria a Sancto Ioseph Pontillo".
- mr:0111-franciscus-antonius-placidi → mr:0111-thomas-de-cora. The other way: St Thomas of Cori is known by his
  religious name (every Wikipedia article is titled "Tommaso da Cori" or its translation; none uses Placidi).
  Person "Thomas de Cora", variant "Franciscus Antonius Placidi" (2026-12-31: "Thomas de Cora Placidi" dropped; a
  religious name that is a place is not written with the family surname after it).
- mr:0911-petrus-de-alcantara → mr:0911-laurentius-villanueva-larrayoz (2026-12-29, #325). The fame of the name
  is that of St Peter of Alcántara (mr:1018-petrus-de-alcantara), from whom the blessed took it, not his own.
  Person "Laurentius Villanueva Larrayoz", variant "Petrus de Alcantara" (2026-12-31: without the surname, since
  the marker reaches "(Laurentius) Villanueva Larrayoz" itself).

Two were weighed and kept: mr:0110-aegidius-di-bello keeps the religious name (devotion and the diocese of
Acerenza say "Egidio da Laurenzana"; *Bernardino* appears only as an "al secolo" gloss), and
mr:0104-oringa-menabuoi keeps the secular name (usage is split: Wikidata, Italian Wikipedia and Butler say Oringa,
the local cult and the Augustinians Cristiana; neither is dominant enough for the exception). The old IDs are
not kept as deprecated, for the same reason as Paul Dương's.

**Deprecated twins** (curator, 2026-11-01, from the bare-names drafts of #74): a deprecated ID that is a bare
name takes the discriminator of its current `same_eulogy` twin, 207 of them (mr:0714-henricus →
mr:0714-henricus-imperator, mr:0105-simeon → mr:0105-simeon-stylitae). Where the twin is a group but the old
eulogy names one person, the old eulogy keeps the no-bare-name rules on its own print, 17 of them
(mr:0124-timotheus → mr:0124-timotheus-ephesi, mr:0421-simeon → mr:0421-simeon-seleuciae: the 1749 prints
*Episcopi Seleuciae*, not Bar Sabas; mr:0317-ioseph → mr:0317-ioseph-ab-arimathaea, as 1749 prints it). A group
in the old eulogy as well would take the twin's slug: there is none, since mr:0118-liberata, whose subject
read *Sanctae Liberata et Faustina*, names Liberata alone in 1749 and in the 1914 English (*Novocomi sanctae
Liberatae Virginis*): mr:0118-liberata → mr:0118-liberata-comi, Sancta Liberata. Joachim's day of death,
mr:0320-ioachim (*festum agitur* on 16 August), takes his feast's form, mr:0320-ioachim-pater-mariae (#262).
The deprecated IDs whose slug differs from the twin's because the old edition names the eulogy otherwise
(*Circumcisio Domini*, *Vincentius a Paulo*) keep it.

**Day of death and feast** (curator, 2026-11-01, #262): a saint whose day of death and feast are two
eulogies takes one slug on both days, the form he is known by, though each eulogy prints its place in its own
form. mr:0526-augustinus-cantuariae → mr:0526-augustinus-cantuariensis and mr:0801-eusebius-vercellarum →
mr:0801-eusebius-vercellensis, after their feasts (*epíscopi Cantuariénsis*, *primi epíscopi Vercellénsis*);
mr:0321-benedictus-casini → mr:0321-benedictus-nursiae, Benedict of Norcia, not of Monte Cassino; and
mr:0312-gregorius-i-magnus → mr:0312-gregorius-magnus, Gregory the Great, as on 3 September. Each subject
follows its ID; Gregory keeps his printed name, *Gregórii papæ Primi, cognoménto Magni*, as his person
("Gregorius I Magnus", `data/persons_curated.json`). Their lint exceptions are removed.

**Surname over place** (curator, 2026-11-01, from the overlaps review): where the print gives a surname or a
cognomen after the place, the ID takes it and the place is a mark inside the name. *Ioánnis Fæsuláni, cognoménto
Angélici*: mr:0218-ioannes-faesulani-angelicus → mr:0218-ioannes-angelicus (Beatus Ioannes Angelicus; a printed
cognomen outranks the place, as in mr:0102-basilius-magnus). *Constántii de Fabriáno Servoli*:
mr:0224-constantius-de-fabriano → mr:0224-constantius-servoli. *Salvatóris de Horta Grionesos*:
mr:0318-salvator-de-horta → mr:0318-salvator-grionesos. *Ioánnis de Parma Buralli*: mr:0319-ioannes-de-parma →
mr:0319-ioannes-buralli. *Rebéccæ de Himláya ar-Rayyās*: mr:0323-rebecca-de-himlaya → mr:0323-rebecca-ar-rayyas.
Each person keeps the whole printed name ("Constantius de Fabriano Servoli", `data/persons_curated.json`), so the
mark covers it with the place inside. A name with no surname keeps its place: mr:0229-antonia-de-florentia,
mr:0327-peregrinus-de-phalerone, mr:0331-bonaventura-de-foro-livii, mr:0528-herculanus-de-plegali.
mr:0330-ludovicus-de-casaurea (*Ludovíci de Casáurea (Archángeli) Palmentieri*) keeps his religious name as the
ID, an exception for a famous religious name like Pius de Pietrelcina's; his secular name, Archangelus
Palmentieri, is his other name.
A surname the print leaves out may still name a saint the world knows by it (curator, 2026-11-02): Dominic, the
founder of the Friars Preachers, whose eulogies print no surname, is known as Dominic de Guzmán, not by Bologna,
where he died. mr:0806-dominicus-bononiae, mr:0808-dominicus-bononiae and the 1630 twin
mr:0804-dominicus-bononiae → mr:0806-dominicus-de-guzman, mr:0808-dominicus-de-guzman,
mr:0804-dominicus-de-guzman (Sanctus Dominicus de Guzman, Saint Dominic de Guzmán, San Domenico di Guzmán).

**Henry, emperor**: the eulogy of 13 July commemorates Henry alone, *Sancti Henríci*; his wife
appears only in a clause about him, *cum uxóre sua sancta Cunegúnde*, and is commemorated in her own
eulogy, mr:0303-cunegundis-confugiae, where Henry in turn is only named, *una cum cóniuge sancto
Henríco imperatóre*. So #253's mr:0713-henricus-gronae → mr:0713-henricus-et-cunegundis is undone, and
the ID takes the printed *Romanórum imperátor*: mr:0713-henricus-imperator (Sanctus Henricus,
imperator). Like -papa, imperator is a unique title and outranks the place of death; the 1630 and 1749
twins, mr:0714-henricus and mr:0715-henricus, are drafted to the same -imperator. Each saint is a person
mentioned in the other's eulogy: Cunegundis (Q61620) on 13 July, once; Henricus (Q103556) on 3 March,
twice, *cum cóniuge sancto Henríco* and *sancti Henríci ossa*. mr:0303-cunegundis-confugiae keeps its printed place: Kaufungen, where she
died; Luxembourg, her family's, is not printed. The edition's *in Francónia* for Grona near Göttingen,
in Saxony, stays a source-error note.

**Faith of Agen** (#251): *sanctæ Fídei, mártyris* is feminine, Saint Faith (Santa Fede), so
mr:1006-fideus-aginni → mr:1006-fides-aginni, after her subject Sancta Fides Aginni.

**Hermosilla and his companions** (#254): the eulogy of 1 November commemorates three Dominican
martyrs of Tonkin, the bishops Hierónymus Hermosilla and Valentínus Berrio Ochoa *atque Petri Almató
Ribeira, presbýteri*: mr:1101-hieronymus-hermosilla-et-valentinus-berrio-ochoa →
mr:1101-hieronymus-hermosilla-et-socii (Sancti Hieronymus Hermosilla et socii), the *et socii* form of
eulogies of three or more persons. Peter Almató is the same person (Q3826988) as among the martyrs
of Vietnam of 24 November.

**Repaired source text**: the Word transcription's 3-20 v1 was truncated; the la cell was
restored from the print (Commemoratio sancti Archippi...). ID: mr:0320-archippus-commilito.

## Manual feast overrides (34)

- mr:0101-maria-dei-genetrix  (1/1 voce 1)
- mr:0103-nomen-iesu  (1/3 voce 1)
- mr:0106-epiphania-domini  (1/6 voce 1)
- mr:0125-conversio-pauli-apostoli  (1/25 voce 1)
- mr:0202-praesentatio-domini  (2/2 voce 1)
- mr:0217-septem-fundatores-servorum-mariae  (2/17 voce 1)
- mr:0222-cathedra-petri-apostoli  (2/22 voce 1)
- mr:0320-archippus-commilito  (3/20 voce 1)
- mr:0325-annuntiatio-domini  (3/25 voce 1)
- mr:0325-bonus-latro  (3/25 voce 2)
- mr:0531-visitatio-beatae-mariae-virginis  (5/31 voce 1)
- mr:0717-alexius-romae  (7/17 voce 5)
- mr:0724-translatio-trium-magorum  (7/24 voce 13)
- mr:0728-martyres-thebaidis  (7/28 voce 3)
- mr:0805-dedicatio-basilicae-sanctae-mariae  (8/5 voce 1)
- mr:0806-transfiguratio-domini  (8/6 voce 1)
- mr:0815-assumptio-beatae-mariae-virginis  (8/15 voce 1)
- mr:0820-pius-x  (8/20 voce 9)
- mr:0822-maria-regina  (8/22 voce 1)
- mr:0908-nativitas-beatae-mariae-virginis  (9/8 voce 1)
- mr:0912-nomen-mariae  (9/12 voce 1)
- mr:0913-dedicatio-basilicarum-hierosolymis  (9/13 voce 3)
- mr:0914-exaltatio-sanctae-crucis  (9/14 voce 1)
- mr:0915-maria-perdolens  (9/15 voce 1)
- mr:1002-angeli-custodes  (10/2 voce 1)
- mr:1003-duo-ewaldi  (10/3 voce 7)
- mr:1101-omnes-sancti  (11/1 voce 1)
- mr:1102-omnium-fidelium-defunctorum  (11/2 voce 1)
- mr:1109-dedicatio-basilicae-lateranensis  (11/9 voce 1)
- mr:1118-dedicatio-basilicarum-petri-et-pauli-apostolorum  (11/18 voce 1)
- mr:1121-praesentatio-beatae-mariae-virginis  (11/21 voce 1)
- mr:1208-conceptio-immaculata-beatae-mariae-virginis  (12/8 voce 1)
- mr:1224-avi-iesu-christi  (12/24 voce 1)
- mr:1225-nativitas-domini  (12/25 voce 1)

## Anonymous groups — mechanical slugs, review recommended (39)

- mr:0114-monachi-raithi
  - *Incipit:* Commemorátio sanctórum monachórum, qui Raíthi et…
- mr:0205-plurimi-martyres-ponti
  - *Incipit:* In Ponto, commemorátio plurimórum sanctórum mártyrum…
- mr:0208-martyres-monachi-dii-constantinopolitani
  - *Incipit:* Commemorátio sanctórum mártyrum monachórum monastérii Dii…
- mr:0209-plurimi-martyres-alexandriae
  - *Incipit:* Item Alexandríæ, pássio plurimórum sanctórum mártyrum,…
- mr:0211-plurimi-martyres-numidiae
  - *Incipit:* Commemorátio plurimórum sanctórum mártyrum, qui in…
- mr:0212-martyres-abitinenses
  - *Incipit:* Carthágine, commemorátio sanctórum mártyrum Abitinénsium, qui,…
- mr:0219-monachi-martyres-palaestinae
  - *Incipit:* Commemorátio sanctórum monachórum et aliórum mártyrum,…
- mr:0220-quinque-martyres-tyri
  - *Incipit:* Commemorátio beatórum quinque mártyrum, qui, sub…
- mr:0228-presbyteri-diaconi-plurimi-alexandriae
  - *Incipit:* Commemorátio sanctórum presbyterórum, diaconórum et aliórum…
- mr:0306-quadraginta-duo-martyres-syriae
  - *Incipit:* In Sýria, pássio sanctórum quadragínta duórum…
- mr:0309-quadraginta-milites-sebastes
  - *Incipit:* Apud Sebástem in Arménia, pássio sanctórum…
- mr:0330-plurimi-martyres-constantinopolis
  - *Incipit:* Commemorátio sanctórum plurimórum mártyrum, qui Constantinópoli,…
- mr:0405-centum-undecim-viri-novem-mulieres-martyres
  - *Incipit:* Item, commemorátio centum úndecim virórum ac…
- mr:0405-martyres-regiarum
  - *Incipit:* Régiis in Mauretánia, pássio sanctórum mártyrum,…
- mr:0407-ducenti-milites-martyres-sinopes
  - *Incipit:* Sinópe in Ponto, sanctórum ducentórum mílitum…
- mr:0509-trecenti-decem-martyres-persidis
  - *Incipit:* In Pérside, sanctórum mártyrum trecentórum et…
- mr:0516-quadraginta-quattuor-monachi-palaestinae
  - *Incipit:* In Palæstína, pássio sanctórum quadragínta quáttuor…
- mr:0521-martyres-alexandriae
  - *Incipit:* Commemorátio sanctórum mártyrum utriúsque sexus, quos…
- mr:0523-martyres-cappadociae
  - *Incipit:* Commemorátio sanctórum mártyrum, qui in Cappadócia…
- mr:0523-martyres-mesopotamiae
  - *Incipit:* Item commemorátio sanctórum mártyrum, qui eódem…
- mr:0524-triginta-octo-martyres-philippopolis
  - *Incipit:* Commemorátio sanctórum trigínta et octo mártyrum,…
- mr:0708-monachi-abrahamitae
  - *Incipit:* Constantinópoli, pássio sanctórum monachórum Abrahamitárum, qui,…
- mr:0801-septem-fratres-martyres-antiochiae
  - *Incipit:* Commemorátio passiónis sanctórum septem fratrum mártyrum,…
- mr:0809-martyres-constantinopolis
  - *Incipit:* Constantinópoli, commemorátio sanctórum mártyrum, qui, cum…
- mr:0810-martyres-alexandriae
  - *Incipit:* Commemorátio sanctórum mártyrum, qui Alexandríæ in…
- mr:0814-octingenti-martyres-hydrunti
  - *Incipit:* Hydrúnti in Apúlia, beatórum fere octingentórum…
- mr:0830-sexaginta-martyres-coloniae-sufetanae
  - *Incipit:* Commemorátio sanctórum sexagínta mártyrum, qui, Colóniæ…
- mr:1005-martyres-trevirorum
  - *Incipit:* Tréviris in Gállia Bélgica, commemorátio sanctórum…
- mr:1010-daniel-et-socii
  - *Incipit:* Apud Septam in Mauritánia Tingitána, pássio…
- mr:1012-martyres-et-confessores-africae
  - *Incipit:* Commemorátio sanctórum mártyrum et fídei confessórum…
- mr:1021-virgines-coloniae-agrippinae
  - *Incipit:* Apud Colóniam Agrippínam in Germánia, commemorátio…
- mr:1113-arcadius-et-socii
  - *Incipit:* In Africa, commemorátio sanctórum mártyrum hispanórum…
- mr:1115-viginti-martyres-hipponis-regii
  - *Incipit:* Hippóne Régio in Numídia, sanctórum vigínti…
- mr:1119-quadraginta-martyres-heracleae
  - *Incipit:* Heracléæ in Thrácia, sanctárum mulíerum, vírginum…
- mr:1206-martyres-africae
  - *Incipit:* In Africa, commemorátio sanctórum mártyrum, témpore…
- mr:1216-plurimae-virgines-africa
  - *Incipit:* Commemorátio plurimárum sanctárum vírginum, quæ, in…
- mr:1217-quinquaginta-milites-eleutheropolis
  - *Incipit:* Eleutherópoli in Palæstína, pássio sanctórum quinquagínta…
- mr:1222-triginta-martyres-romae
  - *Incipit:* Romæ via Labicána in cœmetério ad…
- mr:1222-quadraginta-tres-monachi-raithi
  - *Incipit:* In Raíthi regióne in Ægýpto, sanctórum…

## Collision resolutions (36)

- 1/27 voce 2: iulianus → place sorae
- 1/27 voce 3: iulianus → place cenomanum
- 2/4 voce 5: aventinus → place castelloduni
- 2/4 voce 6: aventinus → place trecis
- 2/13 voce 4: stephanus → place lugduni
- 2/13 voce 5: stephanus → place reate
- 4/1 voce 6: hugo → place gratianopoli
- 4/1 voce 7: hugo → place cisterciensi-bonae
- 4/3 voce 4: ioannes → place neapoli
- 4/3 voce 9: ioannes → place pinnae
- 4/8 voce 3: dionysius → ordinal 2
- 4/8 voce 5: dionysius → place alexandriae
- 4/17 voce 9: robertus → place casae
- 4/17 voce 10: robertus → place molismensi
- 4/23 voce 1: georgius → lead-bare 
- 4/23 voce 6: georgius → place suellis
- 7/3 voce 2: anatolius → place laodiceae
- 7/3 voce 6: anatolius → place constantinopoli
- 8/7 voce 4: donatus → place aretii
- 8/7 voce 7: donatus → place vesontione
- 9/13 voce 8: amatus → place vosegos
- 9/13 voce 10: amatus → place broili
- 9/18 voce 3: ferreolus → place galliae-viennensi
- 9/18 voce 6: ferreolus → place lemovici
- 10/9 voce 5: domninus → place iuliam
- 10/9 voce 8: domninus → place tiferni-tiberini
- 10/23 voce 3: ioannes → place perside
- 10/23 voce 7: ioannes → place syracusis
- 11/11 voce 2: menna → place mareotidem
- 11/11 voce 4: menna → place samnii
- 11/17 voce 2: gregorius → place neocaesareae
- 11/17 voce 7: gregorius → place turonis
- 11/17 voce 11: hugo → place nucariae
- 11/17 voce 12: hugo → place lincolniae
- 11/21 voce 3: maurus → place parentii
- 11/21 voce 6: maurus → place caesenae

## Full-corpus asterisk sweep (July 2026)

All 4,641 workbook rows were matched by text similarity against the OCR text layers of
both printed editions (each row's Latin and Italian text against the numbered-entry
sequences parsed from the respective scans), and every printed entry number and asterisk
was compared against the registry. Rows that could not be matched confidently and every
flagged difference were triaged individually, with visual page-scan verification wherever
the OCR was ambiguous or a claim rested on the absence of a mark.

**Result: zero new asterisk discrepancies.** The 29 documented overrides were
re-validated on both editions; every other matched entry agrees with the registry.

**Unnumbered header eulogies**: 212 entries across 194 days are printed as unnumbered
drop-cap paragraphs in both editions — the header eulogies for celebrations with
liturgical rank that open a day (177 days with one, 16 days with two, and May 25 with
three: Bede + Gregory VII + Mary Magdalene de' Pazzi). The printed numbering counts them
implicitly, so entry numbers stay aligned. They are marked in the registry with an
`unnumbered` flag in the JSON and a parenthesized entry number in the monthly tables;
the per-day counts are derived mechanically from the sweep (`UNNUMBERED_LEADS` in the
extraction script) and validated against the ranked celebrations of the General Roman
Calendar. None carries an asterisk anywhere, consistent with the registry.

The sweep did surface four cross-edition **structural** differences (all verified on the
page scans of both editions):

- **mr:0610-marcus-antonius-durando** / **mr:1210-marcus-antonius-durando**: the Latin
  editio altera 2004 (and the English edition) place Bl. Marcantonio Durando at June 10
  (entry 9\*); the Italian (CEI) edition places him at December 10 (entry 9\*). The one
  eulogy has two IDs, each anchored to its own day: `mr:0610-…` (Latin print, English) and
  `mr:1210-…` (CEI), linked as `same_eulogy`. See "Per-edition placements".
- **mr:0712-proclus-et-hilarion**: entry 1 at July 12 in the CEI edition; absent from the
  Latin print, whose July 12 numbering begins at 2 with the gap left unrenumbered.
- **mr:0825-eusebius-romae-et-socii**: entry 3 at August 25 in the CEI edition; absent from the
  Latin print, where the numbered entries begin at 3 (Genesius) after the two unnumbered
  memorias (Louis IX, Joseph Calasanz).
- **mr:0709-maria-petkovic**: entry 11\* at July 9 in the CEI edition;
  absent from the Latin print, whose July 9 ends at entry 10\*. (Bl. Marija Petković was
  beatified on 6 June 2003.)

Numbering conventions observed: the two editions renumber after a removed entry in some
places (Aug 25) and leave a gap in others (July 12); the leap-day elogia are printed
twice with independent numbering in both editions (Feb 28 entries 4–7 = Feb 29 entries
1–4), as already reflected in the registry.

**Slug correction (applied)**: the workbook ID mr:0331-domninus (3/31 voce 4) is
corrected on extraction to mr:0331-guido-pomposae — the elogium's first-named subject is San
Guido, abbot; "Domninus" comes from the place name (Burgi Sancti Domníni, Borgo San
Donnino, today Fidenza). No collision on the day.

**Slug correction (applied, October 2026, #20)**: the workbook ID
mr:1130-stephanus-fanus (11/30) is corrected on extraction to mr:1130-cuthbertus-mayne.
The slug had been coined from the place, "Sancti Stephani Fanum" (Launceston), not from
the first-named subject, St Cuthbert Mayne; surnames are not latinized. The `la` and
`en` subjects, which had been derived from the bad slug, are corrected too. As with the
earlier slug fixes (#5) this is a rename, not a deprecation. No collision on the day;
the only other Cuthbert is mr:0320-cuthbertus-lindisfarnensis.

**Slug corrections (applied, October 2026, #25)**: 24 more workbook IDs had been
coined from the saint named in the opening place (a monastery, convent, town or
district named after a saint, often a monastery of St Mary), not from the subject,
which is the first lowercase *sancti/beati* after the place. They were found by
comparing each slug with the saints named in its opening place, then with the
subject after any place named after a saint. Renamed (not deprecated), each in
`ID_CORRECTIONS`:

| Workbook ID | Corrected ID | Subject |
| --- | --- | --- |
| mr:0130-benedictus-de-maretiolo | mr:0130-columba-marmion | Bl. Columba Marmion |
| mr:0205-caesarius | mr:0205-sabas-iunior | St Sabas the Younger |
| mr:0212-cornelius | mr:0212-benedictus-anianensis | St Benedict of Aniane |
| mr:0320-sabas | mr:0320-viginti-monachi-palaestinae | the twenty monks of Mar Saba (rule 8) |
| mr:0330-iulianus | mr:0330-iulius-alvarez | St Julius Álvarez |
| mr:0406-maria | mr:0406-catharina-de-pallantia | Bl. Catherine of Pallanza |
| mr:0412-ioseph | mr:0412-david-uribe | St David Uribe |
| mr:0413-maria-de-capella | mr:0413-ida-boloniensis | Bl. Ida of Boulogne (another Ida is mr:0413-ida-vallis-rosarum) |
| mr:0419-bertinus | mr:0419-bernardus-paenitens | Bl. Bernard the Penitent |
| mr:0426-isidorus-de-duenas | mr:0426-raphael-arnaiz-baron | Bl. Raphael Arnáiz Barón |
| mr:0502-gallus | mr:0502-wiborada-sancti-galli | St Wiborada |
| mr:0508-maria-della-serra | mr:0508-angelus-de-massatio | Bl. Angelo of Massaccio |
| mr:0524-hyacinthus | mr:0524-ludovicus-zephyrinus-moreau | Bl. Louis-Zéphirin Moreau |
| mr:0526-papulus | mr:0526-berengarius-sancti-papuli | St Berengar |
| mr:0603-maria-de-cadossa | mr:0603-conus-cadossae | St Conus |
| mr:0620-iacobus-fodiensi | mr:0620-ioannes-de-mateola | St John of Matera (printed *de Matéola*) |
| mr:0705-maria-de-terreto | mr:0705-thomas-terreti | St Thomas, abbot |
| mr:0726-benedictus | mr:0726-simeon-mantuae | St Simeon of Polirone |
| mr:0823-philippus | mr:0823-antonius-de-hieracio | St Anthony of Gerace |
| mr:1114-maria | mr:1114-siardus-horti-sanctae-mariae | St Siard |
| mr:1114-maria-de-gualdo-mazocca | mr:1114-ioannes-de-tupharia | Bl. John of Tufara |
| mr:1205-petrus-de-aquara | mr:1205-lucidus-aquarae | St Lucidus |
| mr:1210-nicolaus-de-viotorito | mr:1210-lucas-de-insula | St Luke, bishop of Isola |

mr:1126-bonaventura (from "in convéntu Sancti Bonaventúræ") is St Leonard of Port
Maurice, who already had a deprecated ID on the day, attested in 1749:
mr:1126-leonardus-a-portu-mauritio. As for Postel and Hildegard, that ID becomes
current and the deprecated entry is removed; the 1749 and 1914 texts already carry
it. The 2004 Latin prints *Leonárdi de Portu Maurítio*; the ID keeps the older
*a Portu Mauritio* so that one ID spans the three editions. mr:0526-franciscus-patrizus
(a latinized surname) is corrected to mr:0526-franciscus-patrizi.

The wrong 2004 IDs had also misled the alignment of the historical editions
(martyrology-api), which is corrected there: the 1749 and 1914 eulogies of St Photina
and companions (20 March) and the 1749 feast of St Philip Benizi (23 August) had been
aligned to mr:0320-sabas and mr:0823-philippus; the 1914 Pigmenius (24 March, "in the
time of Julian the Apostate") to mr:0330-iulianus. Three deprecated IDs are coined:
mr:0320-photina-et-socii (1749), mr:0823-philippus-benizi (1749) and mr:0324-pigmenius
(1914 English); the 1914 Philip Benizi (23 August) is aligned to mr:0822-philippus-benizi.

The subjects follow the 2004 texts, each language its own edition (the Latin and the
Italian sometimes differ in *sanctus/beatus*). The same review corrected subjects
that had been taken from the place too: 19 Latin honorifics (e.g. mr:0726-camilla-gentili,
"Sanctus Camilla" -> "Beata Camilla Gentili"; mr:0104-oringa-menabuoi, from "In
Sancta Cruce", is *beata*), 16 Latin honorifics of the wrong gender or number
("Sanctus Agnes", "Sanctus Scillitani"), 14 Italian subjects that were the place
("Santa Croce in Val d’Arno") and 4 English ones that named the place's saint.

**Slug corrections (applied, October 2026, #33)**: 34 slugs had been coined from a
Latin **genitive** instead of the subject's nominative lemma (rule 1), from a misread
byname, or from a truncated name. The 2004 Latin prints the subject in the genitive
(*beáti Notkéri Bálbuli*); declined Latin words carry a stress accent there, which the
scan used to tell them from modern surnames (Fatati, Régis, Sanchís), left as printed.
Ablatives inside religious names (*a Vírgine Perdolénti*) and the place-locative
disambiguators (mr:0213-stephanus-lugduni, mr:0403-ioannes-neapoli) are kept.
mr:0603-ioannes-vigesimi-iii follows the papal-ordinal form (mr:0110-gregorius-x);
mr:0727-dormientium-ephesi becomes a rule-8 group, mr:0727-septem-dormientes-ephesi;
in mr:1212-alexandrini-epimachi-et-alexander "Alexandrinorum" is "of Alexandria", not a
person. Renamed (not deprecated), each in `ID_CORRECTIONS`; the Latin subjects follow
the slugs.

| Workbook ID | Corrected ID |
| --- | --- |
| mr:0406-notkerus-balbuli | mr:0406-notkerus-balbulus |
| mr:0727-dormientium-ephesi | mr:0727-septem-dormientes-ephesi |
| mr:0413-carpus-et-thyatirensis | mr:0413-carpus-et-socii |
| mr:0724-bor-et-gleb | mr:0724-boris-et-gleb |
| mr:0110-petrus-urseoli | mr:0110-petrus-urseolus |
| mr:0125-arthematis | mr:0125-arthemas-puteolorum |
| mr:0129-gilda-sapientis | mr:0129-gilda-sapiens |
| mr:0226-pietatis-a-cruce-ortiz-real | mr:0226-thomasina-ortiz-real |
| mr:0307-paulus-simplicis | mr:0307-paulus-simplex |
| mr:0424-gulielmus-firmati | mr:0424-gulielmus-firmatus |
| mr:0425-pasicratis-et-valentio | mr:0425-pasicrates-et-valentio |
| mr:0426-paschasius-radberti | mr:0426-paschasius-radbertus |
| mr:0505-sacerdotis | mr:0505-sacerdos-lemovicum |
| mr:0522-humilitatis | mr:0522-humilitas-florentiae |
| mr:0603-ioannes-vigesimi-iii | mr:0603-ioannes-xxiii |
| mr:0705-athanasius-hierosolymitani | mr:0705-athanasius-hierosolymitanus |
| mr:0712-ioannes-gualberti | mr:0712-ioannes-gualbertus |
| mr:0713-myropis | mr:0713-myrope-chii |
| mr:0713-ludovicus-armandi-iosephus-adam | mr:0713-ludovicus-armandus-iosephus-adam-et-bartholomaeus-jarrige-de-la-morelie-de-biars |
| mr:0828-carolus-arnaldi-hanus | mr:0828-carolus-arnaldus-hanus |
| mr:0831-raymundus-nonnati | mr:0831-raymundus-nonnatus |
| mr:0904-caletricis | mr:0904-caletricus-carnuti |
| mr:0911-sacerdotis | mr:0911-sacerdos-lugdunensis |
| mr:0914-ioannes-chrysostomi | mr:0914-ioannes-chrysostomus |
| mr:0916-martinus-sacerdotis | mr:0916-martinus-sacerdos |
| mr:1115-caius-coreani | mr:1115-caius-coreanus |
| mr:1120-gregorius-decapolitani | mr:1120-gregorius-decapolitanus |
| mr:1128-papinianus-vitensis-et-mansuetus-urusitani | mr:1128-papinianus-vitensis-et-mansuetus-urusitanus |
| mr:1128-iacobus-piceni | mr:1128-iacobus-picenus |
| mr:1204-ioannes-damasceni | mr:1204-ioannes-damascenus |
| mr:1212-alexandrini-epimachi-et-alexander | mr:1212-epimachus-et-alexander |
| mr:0417-robertus-molismensi | mr:0417-robertus-molismensis |
| mr:0918-ferreolus-galliae-viennensi | mr:0918-ferreolus-viennensis |
| mr:0401-hugo-cisterciensi-bonae | mr:0401-hugo-bonaevallensis |

**Multi-subject, truncated and group slugs (applied, October 2026, #40)**: 236 slugs
renamed (not deprecated), each in `ID_CORRECTIONS`; the Latin, Italian and English
subjects follow the slugs.
- 110 eulogies of a pair (*sanctórum [mártyrum] X … et Y*) and 82 of three or more had
  kept only the first-named subject; they take `-et-<second>` or `-et-socii` (rule 5).
  A companion named only by relation (mr:0626-salvius-valentianae, "and his disciple") gives no
  second name and is kept. mr:0823-laurentius was a place-lead slug ("in the cemetery of
  St Lawrence"); its subjects are Abundius and Irenaeus.
- 14 single-subject slugs were cut short at a letter the fold did not decompose — the
  Vietnamese Đ, or the apostrophe of a Korean name (mr:0309-petrus-ch, *Ch’oe*). The
  full name is kept, every word of a multi-word surname included; Đ folds to `d`, a
  parenthetical alternate name is dropped (mr:0821-iosephus-dang-dinh-vien, *(Niên)*).
  The same completion is applied to the first name of five multi-subject slugs above.
- 30 anonymous-group slugs follow rule 8 as revised: the place in the genitive
  (*Sebastem* → *sebastes*, *Carthagine* → the named group *martyres-abitinenses*),
  `martyres-` for a demonym group (mr:0717-scillitani → mr:0717-martyres-scillitani),
  and mr:0630-sancta-romana-ecclesia → mr:0630-protomartyres-sanctae-romanae-ecclesiae,
  whose subject is the protomartyrs, not the Church.

<details><summary>Workbook-to-corrected table (236)</summary>

| Previous ID | Corrected ID |
| --- | --- |
| mr:0108-theophilus | mr:0108-theophilus-et-helladius |
| mr:0109-agatha-yi | mr:0109-agatha-yi-et-teresia-kim |
| mr:0112-tigrius | mr:0112-tigrius-et-eutropius |
| mr:0113-gumesindus | mr:0113-gumesindus-et-servusdei |
| mr:0123-clemens | mr:0123-clemens-et-agathangelus |
| mr:0124-gulielmus-ireland | mr:0124-gulielmus-ireland-et-ioannes-grove |
| mr:0125-praeiectus | mr:0125-praeiectus-et-amarinus |
| mr:0129-sarbelius | mr:0129-sarbelius-et-bebaia |
| mr:0201-conorus-o-devany | mr:0201-conorus-o-devany-et-patricius-o-lougham |
| mr:0204-philea | mr:0204-philea-et-philoromus |
| mr:0206-dorothea | mr:0206-dorothea-et-theophilus |
| mr:0207-anselmus-polanco | mr:0207-anselmus-polanco-et-philippus-ripoll |
| mr:0207-iacobus-sales | mr:0207-iacobus-sales-et-gulielmus-saultemouche |
| mr:0214-cyrillus | mr:0214-cyrillus-et-methodius |
| mr:0225-aloysius-versiglia | mr:0225-aloysius-versiglia-et-callistus-caravario |
| mr:0303-marinus | mr:0303-marinus-et-asterius |
| mr:0309-petrus-ch | mr:0309-petrus-choe-hyong-et-ioannes-baptista-chon-chang-un |
| mr:0311-marcus-chong-ui-ba | mr:0311-marcus-chong-ui-bae-et-alexius-u-se-yong |
| mr:0313-rudericus | mr:0313-rudericus-et-salomon |
| mr:0316-hilarius | mr:0316-hilarius-et-tatianus |
| mr:0318-ioannes-thules | mr:0318-ioannes-thules-et-rogerius-wrenno |
| mr:0326-montanus | mr:0326-montanus-et-maxima |
| mr:0402-didacus-aloysius-de-san-vitores | mr:0402-didacus-aloysius-de-san-vitores-et-petrus-calungsod |
| mr:0403-robertus-middleton | mr:0403-robertus-middleton-et-thurstanus-hunt |
| mr:0404-agathopodus | mr:0404-agathopodus-et-theodulus |
| mr:0407-eduardus-oldcorne | mr:0407-eduardus-oldcorne-et-radulphus-ashley |
| mr:0417-petrus | mr:0417-petrus-et-hermogenes |
| mr:0420-franciscus-page | mr:0420-franciscus-page-et-robertus-watkinson |
| mr:0502-vindemialis | mr:0502-vindemialis-et-longinus |
| mr:0506-marianus | mr:0506-marianus-et-iacobus |
| mr:0519-ioannes-de-cetina | mr:0519-ioannes-de-cetina-et-petrus-de-duenas |
| mr:0522-petrus-ab-assumptione | mr:0522-petrus-ab-assumptione-et-ioannes-baptista-machado |
| mr:0526-ioannes | mr:0526-ioannes-doan-trinh-hoan-et-matthaeus-nguyen-van-phuong |
| mr:0527-barbara-kim | mr:0527-barbara-kim-et-barbara-yi |
| mr:0530-gulielmus-scott | mr:0530-gulielmus-scott-et-richardus-newport |
| mr:0531-robertus-thorpe | mr:0531-robertus-thorpe-et-thomas-watkinson |
| mr:0602-marcellinus | mr:0602-marcellinus-et-petrus |
| mr:0604-antonius-zawistowski | mr:0604-antonius-zawistowski-et-stanislaus-starowieyski |
| mr:0610-thomas-green | mr:0610-thomas-green-et-gualterius-pierson |
| mr:0615-petrus-snow | mr:0615-petrus-snow-et-radulphus-grimston |
| mr:0622-ioannes-fisher | mr:0622-ioannes-fisher-et-thomas-more |
| mr:0625-dominicus-henares | mr:0625-dominicus-henares-et-franciscus-do-minh-chieu |
| mr:0626-nicolaus-konrad | mr:0626-nicolaus-konrad-et-vladimirus-pryjma |
| mr:0629-maria-du-tianshi | mr:0629-maria-du-tianshi-et-magdalena-du-fengju |
| mr:0701-ioannes-baptista-duverneuil | mr:0701-ioannes-baptista-duverneuil-et-petrus-aredius-labrouhe-de-laborderie |
| mr:0707-antoninus-fantosati | mr:0707-antoninus-fantosati-et-iosephus-maria-gambaro |
| mr:0707-rogerius-dickinson | mr:0707-rogerius-dickinson-et-radulphus-milner |
| mr:0710-maria-gertrudis-a-sancta-sophia-de-ripert | mr:0710-maria-gertrudis-a-sancta-sophia-et-sylvia-de-romillon |
| mr:0711-placidus | mr:0711-placidus-et-sigisbertus |
| mr:0713-ludovicus-armandus-iosephus-adam | mr:0713-ludovicus-armandus-iosephus-adam-et-bartholomaeus-jarrige-de-la-morelie-de-biars |
| mr:0716-andreas-de-soveral | mr:0716-andreas-de-soveral-et-dominicus-carvalho |
| mr:0716-ioannes-sugar | mr:0716-ioannes-sugar-et-robertus-grissold |
| mr:0716-lang-yangzhi | mr:0716-lang-yangzhi-et-paulus-lang-fu |
| mr:0716-nicolaus-savouret | mr:0716-nicolaus-savouret-et-claudius-beguignot |
| mr:0717-zoerardus | mr:0717-zoerardus-et-benedictus |
| mr:0719-elisabeth-qin-bianzhi | mr:0719-elisabeth-qin-bianzhi-et-simon-qin-chunfu |
| mr:0722-philippus-evans | mr:0722-philippus-evans-et-ioannes-lloyd |
| mr:0723-petrus-ruiz | mr:0723-petrus-ruiz-de-los-panos-et-iosephus-sala-pico |
| mr:0726-eduardus-thwing | mr:0726-eduardus-thwing-et-robertus-nutter |
| mr:0726-marcellus-gaucherius-labigne-de-reignefort | mr:0726-marcellus-gaucherius-labigne-de-reignefort-et-petrus-iosephus-le-groing-de-la-romagere |
| mr:0726-vincentius-pinilla | mr:0726-vincentius-pinilla-et-emmanuel-martin-sierra |
| mr:0728-emmanuel-segura | mr:0728-emmanuel-segura-et-david-carlos |
| mr:0729-lazarus | mr:0729-lazarus-et-maria |
| mr:0731-dionysius-vicente-ramos | mr:0731-dionysius-vicente-ramos-et-franciscus-remon-jativa |
| mr:0731-petrus | mr:0731-petrus-doan-cong-quy-et-emmanuel-phung |
| mr:0801-dominicus-nguyen-van-hanh | mr:0801-dominicus-nguyen-van-hanh-et-bernardus-vu-van-due |
| mr:0803-alphonsus-lopez-lopez | mr:0803-alphonsus-lopez-lopez-et-michael-remon-salvador |
| mr:0809-faustinus-oteiza | mr:0809-faustinus-oteiza-et-florentinus-felipe |
| mr:0810-franciscus-drzewiecki | mr:0810-franciscus-drzewiecki-et-eduardus-grzymala |
| mr:0812-florianus-stepniak | mr:0812-florianus-stepniak-et-iosephus-straszewski |
| mr:0813-patricius-o-healy | mr:0813-patricius-o-healy-et-connus-o-rourke |
| mr:0814-dominicus-ibanez-de-erquicia | mr:0814-dominicus-ibanez-de-erquicia-et-franciscus-shoyemon |
| mr:0817-iacobus-kyuhei-gorobioye-tomonaga | mr:0817-iacobus-kyuhei-gorobioye-tomonaga-et-michael-kurobioye |
| mr:0823-florentinus-perez-romero | mr:0823-florentinus-perez-romero-et-urbanus-gil-saez |
| mr:0823-laurentius | mr:0823-abundius-et-irenaeus |
| mr:0827-ioannes-baptista-de-souzy | mr:0827-ioannes-baptista-de-souzy-et-udalricus-guillaume |
| mr:0829-ioannes-de-perusia | mr:0829-ioannes-de-perusia-et-petrus-de-saxoferrato |
| mr:0830-didacus-ventaja-milan | mr:0830-didacus-ventaja-milan-et-emmanuel-medina-olmos |
| mr:0905-petrus-nguyen-van-tu | mr:0905-petrus-nguyen-van-tu-et-iosephus-hoang-luong-canh |
| mr:0907-festus | mr:0907-festus-et-desiderius |
| mr:0907-randulphus-corby | mr:0907-randulphus-corby-et-ioannes-duckett |
| mr:0915-emila | mr:0915-emila-et-ieremias |
| mr:0916-rogellus | mr:0916-rogellus-et-servusdei |
| mr:0921-franciscus-jaccard | mr:0921-franciscus-jaccard-et-thomas-tran-van-thien |
| mr:0921-vincentius-galbis-girones | mr:0921-vincentius-galbis-girones-et-emmanuel-torro-garcia |
| mr:0922-vincentius-pelufo-corts | mr:0922-vincentius-pelufo-corts-et-iosepha-moscardo-montalva |
| mr:0924-gulielmus-spenser | mr:0924-gulielmus-spenser-et-robertus-hardesty |
| mr:0927-iosephus-fenollosa-alcayna | mr:0927-iosephus-fenollosa-alcayna-et-fidelis-climent-sanches |
| mr:0929-paulus-bori-puig | mr:0929-paulus-bori-puig-et-vincentius-sales-genoves |
| mr:1002-franciscus-carceller | mr:1002-franciscus-carceller-et-isidorus-bover-oliver |
| mr:1010-eulampius | mr:1010-eulampius-et-eulampia |
| mr:1016-amandus | mr:1016-amandus-et-iunianus |
| mr:1016-anicetus-koplinski | mr:1016-anicetus-koplinski-et-iosephus-jankowski |
| mr:1019-lucas-alphonsus-gorda | mr:1019-lucas-alphonsus-gorda-et-matthaeus-kohioye |
| mr:1022-philippus | mr:1022-philippus-et-hermes |
| mr:1023-ioannes-perside | mr:1023-ioannes-et-iacobus |
| mr:1025-martyrius | mr:1025-martyrius-et-marcianus |
| mr:1103-valentinus | mr:1103-valentinus-et-hilarius |
| mr:1104-nicandrus | mr:1104-nicandrus-et-hermes |
| mr:1110-narses | mr:1110-narses-et-iosephus |
| mr:1113-florentius | mr:1113-florentius-et-amantius |
| mr:1115-guria | mr:1115-guria-et-samona |
| mr:1115-marinus | mr:1115-marinus-et-anianus |
| mr:1119-elisaeus-garcia | mr:1119-elisaeus-garcia-et-alexander-planas-sauri |
| mr:1126-hugo-taylor | mr:1126-hugo-taylor-et-marmaducus-bowes |
| mr:1126-thomas | mr:1126-thomas-dinh-viet-du-et-dominicus-nguyen-van-xuyen |
| mr:1129-dionysius-a-nativitate-berthelot | mr:1129-petrus-berthelot-et-thomas-rodriguez |
| mr:1210-antonius-martin-hernandez | mr:1210-antonius-martin-hernandez-et-augustinus-garcia-calvo |
| mr:1210-edmundus-gennings | mr:1210-edmundus-gennings-et-swithinus-wells |
| mr:1229-henricus-ioannes-requena | mr:1229-henricus-ioannes-requena-et-iosephus-perpina-nacher |
| mr:0121-fructuosus | mr:0121-fructuosus-et-socii |
| mr:0128-agatha-lin-zhao | mr:0128-agatha-lin-zhao-et-socii |
| mr:0201-paulus-hong-yong-ju | mr:0201-paulus-hong-yong-ju-et-socii |
| mr:0215-isicus | mr:0215-isicus-et-socii |
| mr:0304-christophorus-bales | mr:0304-christophorus-bales-et-socii |
| mr:0307-simeon-berneux | mr:0307-simeon-berneux-et-socii |
| mr:0312-mygdo | mr:0312-mygdo-et-socii |
| mr:0313-macedonius | mr:0313-macedonius-et-socii (since 2027-01-01 mr:0313-macedonius-nicomediae-et-socii) |
| mr:0323-victorianus | mr:0323-victorianus-et-socii |
| mr:0330-antonius-daveluy | mr:0330-antonius-daveluy-et-socii |
| mr:0401-venantius | mr:0401-venantius-et-socii |
| mr:0407-theodorus | mr:0407-theodorus-et-socii |
| mr:0416-optatus | mr:0416-optatus-et-socii |
| mr:0417-donnanus | mr:0417-donnanus-et-socii |
| mr:0417-elias | mr:0417-elias-et-socii (since 2027-01-01 mr:0417-elias-cordubae-et-socii) |
| mr:0428-paulus-pham-khac-khoan | mr:0428-paulus-pham-khac-khoan-et-socii |
| mr:0430-amator | mr:0430-amator-et-socii |
| mr:0501-torquatus | mr:0501-torquatus-et-socii |
| mr:0524-augustinus-yi-kwang-hon | mr:0524-augustinus-yi-kwang-hon-et-socii |
| mr:0529-gulielmus-arnaud | mr:0529-gulielmus-arnaud-et-socii |
| mr:0529-sisinnius | mr:0529-sisinnius-et-socii |
| mr:0601-alphonsus-navarrete | mr:0601-alphonsus-navarrete-et-socii |
| mr:0601-ischyrion | mr:0601-ischyrion-et-socii |
| mr:0602-pothinus | mr:0602-pothinus-et-socii |
| mr:0607-petrus | mr:0607-petrus-et-socii (since 2027-01-01 mr:0607-petrus-cordubae-et-socii) |
| mr:0614-anastasius | mr:0614-anastasius-et-socii |
| mr:0616-aureus | mr:0616-aureus-et-socii |
| mr:0616-dominicus-nguyen | mr:0616-dominicus-nguyen-et-socii |
| mr:0629-paulus-wu-juan | mr:0629-paulus-wu-juan-et-socii |
| mr:0702-liberatus | mr:0702-liberatus-et-socii |
| mr:0704-gulielmus-andleby | mr:0704-gulielmus-andleby-et-socii |
| mr:0704-ioannes-cornelius | mr:0704-ioannes-cornelius-et-socii |
| mr:0713-alexander | mr:0713-alexander-et-socii |
| mr:0715-catulinus | mr:0715-catulinus-et-socii |
| mr:0715-philippus | mr:0715-philippus-et-socii |
| mr:0716-reinildis | mr:0716-reinildis-et-socii |
| mr:0720-maria-zhao-guozhus | mr:0720-maria-zhao-guozhi-et-socii |
| mr:0722-anna-wang | mr:0722-anna-wang-et-socii |
| mr:0725-fridericus-rubio-alvarez | mr:0725-carolus-rubio-alvarez-et-socii |
| mr:0725-petrus-a-corde-redondo | mr:0725-petrus-a-corde-et-socii |
| mr:0727-georgius | mr:0727-georgius-et-socii |
| mr:0729-ludovicus-bertran | mr:0729-ludovicus-bertran-et-socii |
| mr:0730-iosephus-maria-muro-sanmiguel | mr:0730-iosephus-maria-muro-sanmiguel-et-socii |
| mr:0801-maria-stella-a-sanctissimo-sacramento-mardosewicz | mr:0801-adelheidis-mardosewicz-et-socii |
| mr:0804-iosephus-batalla-parramon | mr:0804-iosephus-batalla-parramon-et-socii |
| mr:0807-martinus-a-sancto-felice-woodcock | mr:0807-ioannes-woodcock-et-socii |
| mr:0810-claudius-iosephus-jouffret-de-bonnefont | mr:0810-claudius-iosephus-jouffret-de-bonnefont-et-socii |
| mr:0812-iacobus | mr:0812-iacobus-do-mai-nam-et-socii |
| mr:0812-porcarius | mr:0812-porcarius-et-socii |
| mr:0815-aloysius-batis-sainz | mr:0815-aloysius-batis-sainz-et-socii |
| mr:0816-simon-bokusai-kyota | mr:0816-simon-bokusai-kyota-et-socii |
| mr:0821-bassa | mr:0821-bassa-et-socii |
| mr:0821-bernardus | mr:0821-bernardus-et-socii |
| mr:0823-constantinus-carbonell-sempere | mr:0823-constantinus-carbonell-sempere-et-socii |
| mr:0825-michael-carvalho | mr:0825-michael-carvalho-et-socii |
| mr:0827-marcellinus | mr:0827-marcellinus-et-socii |
| mr:0901-petrus-rivera | mr:0901-petrus-rivera-et-socii |
| mr:0907-marcus-crisini | mr:0907-marcus-crisini-et-socii |
| mr:0907-thomas-tsuji | mr:0907-thomas-tsuji-et-socii |
| mr:0908-thomas-palaser | mr:0908-thomas-palaser-et-socii |
| mr:0911-gaspar-koteda | mr:0911-gaspar-koteda-et-socii |
| mr:0912-apollinaris-franco | mr:0912-apollinaris-franco-et-socii |
| mr:0916-laureanus-ferrer-cardet | mr:0916-salvator-ferrer-cardet-et-socii |
| mr:0921-laurentius-imbert | mr:0921-laurentius-imbert-et-socii |
| mr:0923-sophia-ximenez-ximenez | mr:0923-sophia-ximenez-ximenez-et-socii |
| mr:0925-ioannes-petrus-bengoa-aranguren | mr:0925-iosephus-bengoa-aranguren-et-socii |
| mr:0928-ioannes-shozaburo | mr:0928-ioannes-shozaburo-et-socii |
| mr:1010-septem-martyres-presbyteri-septam | mr:1010-daniel-et-socii |
| mr:1018-proculus | mr:1018-proculus-et-socii |
| mr:1025-maria-teresia-ferragud-roig | mr:1025-maria-teresia-ferragud-roig-et-socii |
| mr:1028-franciscus-serrano | mr:1028-franciscus-serrano-et-socii |
| mr:1101-petrus-paulus-navarro | mr:1101-petrus-paulus-navarro-et-socii |
| mr:1108-iosephus-nguyen | mr:1108-iosephus-nguyen-dinh-nghi-et-socii |
| mr:1113-martyres-africa | mr:1113-arcadius-et-socii |
| mr:1115-hugo-faringdon | mr:1115-hugo-faringdon-et-socii |
| mr:1115-richardus-whiting | mr:1115-richardus-whiting-et-socii |
| mr:1118-leonardus-kimura | mr:1118-leonardus-kimura-et-socii |
| mr:1122-salvator-lilli | mr:1122-salvator-lilli-et-socii |
| mr:1124-petrus-dumoulin-borie | mr:1124-petrus-dumoulin-borie-et-socii |
| mr:1204-franciscus-galvez | mr:1204-franciscus-galvez-et-socii |
| mr:1209-richardus | mr:1209-richardus-de-los-rios-fabregat-et-socii |
| mr:1222-chaeremon | mr:1222-chaeremon-et-socii |
| mr:0509-iosephus | mr:0509-iosephus-do-quang-hien |
| mr:0522-michael-ho | mr:0522-michael-ho-dinh-hy |
| mr:0525-petrus | mr:0525-petrus-doan-van-van |
| mr:0603-petrus | mr:0603-petrus-dong (since renamed mr:0603-paulus-dong, see Special identity decisions) |
| mr:0617-petrus | mr:0617-petrus-da |
| mr:0630-vincentius | mr:0630-vincentius-do-yen |
| mr:0703-iosephus-nguyen | mr:0703-iosephus-nguyen-dinh-uyen |
| mr:0718-dominicus-nicolaus | mr:0718-dominicus-nicolaus-dinh-dat |
| mr:0821-iosephus | mr:0821-iosephus-dang-dinh-vien |
| mr:0912-franciscus-ch | mr:0912-franciscus-choe-kyong-hwan |
| mr:1021-petrus-yu-tae-ch | mr:1021-petrus-yu-tae-chol |
| mr:1024-iosephus-le | mr:1024-iosephus-le-dang-thi |
| mr:1028-ioannes | mr:1028-ioannes-dat |
| mr:1212-simon-phan | mr:1212-simon-phan-dac-hoa |
| mr:0212-martyres-carthagine | mr:0212-martyres-abitinenses |
| mr:0219-monachi-martyres-palaestina | mr:0219-monachi-martyres-palaestinae |
| mr:0306-quadraginta-duo-martyres-syria | mr:0306-quadraginta-duo-martyres-syriae |
| mr:0309-quadraginta-milites-sebastem | mr:0309-quadraginta-milites-sebastes |
| mr:0320-viginti-monachi-palaestina | mr:0320-viginti-monachi-palaestinae |
| mr:0321-alexandrini | mr:0321-martyres-alexandrini |
| mr:0330-plurimi-martyres-constantinopoli | mr:0330-plurimi-martyres-constantinopolis |
| mr:0405-martyres-regiis | mr:0405-martyres-regiarum |
| mr:0407-ducenti-milites-martyres-sinope | mr:0407-ducenti-milites-martyres-sinopes |
| mr:0509-martyres-trecenti-decem-perside | mr:0509-trecenti-decem-martyres-persidis |
| mr:0516-quadraginta-quattuor-monachi-palaestina | mr:0516-quadraginta-quattuor-monachi-palaestinae |
| mr:0523-martyres-cappadocia | mr:0523-martyres-cappadociae |
| mr:0524-triginta-octo-martyres-philippopoli | mr:0524-triginta-octo-martyres-philippopolis |
| mr:0630-sancta-romana-ecclesia | mr:0630-protomartyres-sanctae-romanae-ecclesiae |
| mr:0708-monachi-constantinopoli | mr:0708-monachi-abrahamitae |
| mr:0717-scillitani | mr:0717-martyres-scillitani |
| mr:0722-massilitani | mr:0722-martyres-massilitani |
| mr:0809-martyres-constantinopoli | mr:0809-martyres-constantinopolis |
| mr:0818-massa-candida | mr:0818-martyres-massae-candidae |
| mr:1005-martyres-treviris | mr:1005-martyres-trevirorum |
| mr:1012-martyres-confessores-quattuor-sexaginta-africa | mr:1012-martyres-et-confessores-africae |
| mr:1017-volitani | mr:1017-martyres-volitani |
| mr:1021-virgines-coloniam-agrippinam | mr:1021-virgines-coloniae-agrippinae |
| mr:1115-viginti-martyres-hippone-regio | mr:1115-viginti-martyres-hipponis-regii |
| mr:1119-mulieres-virgines-viduae-quadraginta-martyres-heracleae | mr:1119-quadraginta-martyres-heracleae |
| mr:1206-martyres-africa | mr:1206-martyres-africae |
| mr:1217-quinquaginta-milites-eleutheropoli | mr:1217-quinquaginta-milites-eleutheropolis |
| mr:0523-martyres-mesopotamia | mr:0523-martyres-mesopotamiae |
| mr:0205-plurimi-martyres-ponto | mr:0205-plurimi-martyres-ponti |
| mr:0211-plurimi-martyres-numidia | mr:0211-plurimi-martyres-numidiae |

</details>

## Per-edition placements

An entry's main placement (`month`, `day`, `entry`, `asterisk`) follows the Latin editio
altera 2004 print. Where another edition differs, the entry carries an `editions` object
keyed by edition ID (`martyrologium_romanum_2004`, `martyrologium_romanum_2004_it_IT`,
`martyrologium_romanum_2004_en_unofficial`), holding only the differences: `entry` (that
edition's own number), `asterisk` (that edition's own marker) and `absent: true` (the
edition does not print the eulogy at all) and `unnumbered` (that edition prints it
without a number). `same_eulogy` lists the IDs of the same
eulogy printed on a different day in another edition (a symmetric link).

Four days are numbered differently in the Latin print and in the CEI edition (56 current
entries carry `editions`):

- **4 January**: Abrunculus is 2 (absent from the CEI), so Gregorius is 3 (CEI 2) ...
  Emmanuel González García 12 (CEI 11).
- **10 June**: Durando is 9 (absent from the CEI at this day; the CEI has it at 10
  December), so Eduardus Poppe is 10 (CEI 9).
- **25 August**: Eusebius et socii is 3 in the CEI only (absent from the Latin print and
  the English edition), so Genesius is 3 (CEI 4) ... Aloysius Urbano Lanaspa 13 (CEI 14).
- **10 December**: Durando is 9 in the CEI only (absent from the Latin print and the
  English edition), so Gundisalvus Vines Masip is 9 (CEI 10) and Antonius Martin Hernandez
  et Augustinus Garcia Calvo 10 (CEI 11).

26 existing IDs changed entry number on those days (the only new ID is
mr:1210-marcus-antonius-durando). The 29 asterisk discrepancies between the Latin print
and the CEI (see the sweep above) are recorded as CEI overrides (`editions` ->
`martyrologium_romanum_2004_it_IT` -> `asterisk`); the explanatory notes remain on the
entries.

**Deprecated IDs merged into current IDs (applied, October 2026, #45)**: 21 eulogies
of the 1749 edition had a coined deprecated ID although they are the same eulogy as a
current ID on the same day, whose slug extends the deprecated one: the alignment had
not matched them (mr:0211-maria is the apparition at Lourdes, mr:0211-maria-de-lourdes;
the digitized 1749 copy is a later printing, which already has it). As for
mr:1126-leonardus-a-portu-mauritio (#25), each deprecated entry is removed and the
1749 and 1914 texts are re-keyed to the current ID (martyrology-api); the current ID and
its subjects are unchanged. Kept: mr:0827-rufus-et-carpophorus (a separate eulogy of two
martyrs) and same-day homonyms (mr:0124-timotheus, mr:0513-maria, mr:0629-maria,
mr:0917-franciscus).

| Removed deprecated ID | Current ID |
| --- | --- |
| mr:0211-maria | mr:0211-maria-de-lourdes |
| mr:0731-ignatius | mr:0731-ignatius-de-loyola |
| mr:1015-teresia | mr:1015-teresia-a-iesu |
| mr:1110-leo | mr:1110-leo-i |
| mr:0419-leo | mr:0419-leo-ix |
| mr:1115-albertus | mr:1115-albertus-magnus |
| mr:1116-gertrudis | mr:1116-gertrudis-magna |
| mr:0323-turibius | mr:0323-turibius-de-mogrovejo |
| mr:0517-paschalis | mr:0517-paschalis-baylon |
| mr:0406-petrus | mr:0406-petrus-veronensis |
| mr:0924-gerardus | mr:0924-gerardus-sagredo |
| mr:0930-gregorius | mr:0930-gregorius-illuminator |
| mr:0312-theophanes | mr:0312-theophanes-chronographus |
| mr:0107-canutus | mr:0107-canutus-lavard |
| mr:1126-silvester | mr:1126-silvester-gozzolini |
| mr:0220-eucherius-aurelianensis | mr:0220-eucherius-aurelianensis |
| mr:0228-presbyteri-diaconi | mr:0228-presbyteri-diaconi-plurimi-alexandriae |
| mr:0615-vitus-et-socii | mr:0615-vitus-lucaniae |
| mr:0917-petrus-de-arbues-caesaraugustae | mr:0917-petrus-de-arbues |
| mr:1018-paulus-a-cruce-romae | mr:1018-paulus-a-cruce |
| mr:1018-petrus-de-alcantara-arenis | mr:1018-petrus-de-alcantara |

**February 20 (applied, October 2026, #47)**: the historical editions had several
eulogies of the day under the wrong ID.
- St Eleutherius of Tournai, the current mr:0220-eleutherius, is renamed
  mr:0220-eleutherius-tornaci (in `ID_CORRECTIONS`), told apart by his see from the
  other Eleutherii of the day. In the 1749 edition his eulogy (*Tornaci, in Galliis,
  sancti Eleutherii, Episcopi et Confessoris*) had been run into the end of the
  mr:0220-eucherius-aurelianensis text by the OCR; it is split out and keyed to him, as is the 1914
  text.
- *Constantinopoli sancti Eleutherii, Episcopi et Martyris* (1749, 1914), which the
  alignment had keyed to the Tournai eulogy, is a different saint with no 2004
  eulogy: a new deprecated mr:0220-eleutherius-constantinopoli.
- *In Perside natalis sancti Eleutherii, Episcopi, et aliorum centum viginti octo*
  (1749) had the truncated deprecated ID mr:0220-eleutherius-pe; it becomes
  mr:0220-eleutherius-et-socii (rule 5). The 1749 print names Eleutherius on this day,
  so the eulogy keeps its own ID; its registry `note` records that it is probably the
  eulogy of Sadoth and 128 companions (mr:0218-sadoth-et-socii), as the 1914 edition,
  which names Sadoth, has it.
- The 1749 and 1914 eulogy keyed mr:0220-tyrannion commemorates the countless martyrs
  of Tyre under Veturius, naming Tyrannio among the bishops who encouraged them: it is
  re-keyed to mr:0220-quinque-martyres-tyri. mr:0220-tyrannion-tyri (Antioch) keeps its
  slug: its honorific is singular, and Zenobius, named with him, has his own eulogy
  (mr:1029-zenobius-sidonis).

**The Ursulines of Orange, July 9 (applied, October 2026, #77)**: the Latin 2004 prints
*beatárum Melániæ et Maríæ Annæ Magdalénæ de Guilhermier atque Maríæ Annæ Margarítæ ab
Angelis de Rocher*. The other Orange eulogies give the baptismal name in brackets after the
religious name (*Agnétis a Iesu (Sýlviæ) de Romillon*), and "et" stands where that bracket
would be: Melania is the religious name of Maria Anna Magdalena de Guilhermier (Sister
Sainte-Mélanie), and the eulogy commemorates two martyrs, guillotined at Orange on 9 July 1794.
The workbook ID, mr:0709-melania-et-maria-anna-magdalena-de-guilhermier, had taken the one
woman for the pair and left out the second. It becomes
mr:0709-melania-et-maria-anna-margarita-ab-angelis, named by the religious names like
mr:0710-maria-gertrudis-a-sancta-sophia-et-sylvia-de-romillon (`ID_CORRECTIONS`, kept identical to
CatholicOS/martyrology-texts). Edition notes record the error in the Latin, the unofficial
English ("Mélanie and Mary Anne Magdalen") and the CEI ("Melania Marianna, Maddalena de
Guilhermier").

It is renamed again, mr:0709-magdalena-de-guilhermier-et-margarita-de-rocher (curator, 2027-01-02): the two
were baptized Marie-Anne-Madeleine de Guilhermier (Sœur Sainte-Mélanie) and Marie-Anne-Marguerite de Rocher
(Sœur Marie-des-Anges) (J. Méritan, *Les trente-deux martyres d'Orange*; the Ursulines of the Roman Union
list them as «Madeleine de Guilhermier» and «Marie-Anne de Rocher»). The slug drops the «Maria Anna» both
share and keeps the name that tells them apart, with the surname and its particle. Their persons are curated
(`data/persons_curated.json`): «Melania de Guilhermier» (…/melania-de-guilhermier; also «Maria Anna Magdalena
de Guilhermier», «Magdalena de Guilhermier», «Melania») and «Maria Anna Margarita ab Angelis de Rocher»
(…/maria-anna-margarita-ab-angelis-de-rocher; also «Maria Anna Margarita de Rocher», «Maria ab Angelis de
Rocher»). Her marks are curated (`data/mentions_curated.json`) to the whole printed name, the misprinted «et»
included: «Melániæ et Maríæ Annæ Magdalénæ de Guilhermier», «Melania Marianna, Maddalena de Guilhermier».

**Eulogies printed on another day (applied, October 2026, #49)**: the day is part of the
identity. The 1749 and 1914 alignments had keyed 331 eulogies (211 distinct, read one by
one against the 2004 text) to an ID of another day. Each now has an ID of the day it is
printed on:
- 131 are the same eulogy as the 2004 one, moved: a new deprecated ID on the historical
  day with the 2004 slug (mr:1220-ammon-et-socii for mr:0601-ammon-et-socii), linked to it
  both ways by `same_eulogy`; 6 more 1914 eulogies link the same way to a deprecated 1749
  ID of another day.
- 9 are another saint who has a 2004 eulogy on another day (Stephen Harding, John Francis
  Regis, John of Lycopolis, the martyrs of Ceuta, ...): a new deprecated ID with the
  saint's own slug, linked to that eulogy.
- 54 are another saint, a namesake the aligner had matched (Liberata of Como had been
  keyed to mr:0427-liberalis-altini), with no 2004 eulogy: a new deprecated ID, no link.
- 9 are an ID of the same day (Anselm of Lucca, Hilary of Arles, Landelin, Nilus, Albert
  of Trapani, Hesperus and Zoe, Pope Eutychian, Philip Benizi's 1749 ID, and the 1914
  Christmas proclamation, which the OCR had split in two): re-keyed, no new ID.
- Two garbled 1749 IDs are re-minted. mr:0523-martyru is Quinctianus, Lucius and Julian of
  Africa, whom the 1914 alignment had keyed to the different current eulogy
  mr:0523-lucius-et-socii (Lucius, Montanus and companions of Carthage): both editions now
  key mr:0523-quinctianus-et-socii. mr:0504-triginta-martyres-inmetallo is the thirty-nine
  martyrs of the mines of Phaeno, a eulogy of its own in 1749 and 1914 after that of Silvanus
  of Gaza, with whom the 2004 edition commemorates them (mr:0504-silvanus-et-socii): both
  editions now key mr:0504-triginta-novem-martyres-phaenonis (rule 8), with a note.

A slug already taken on the day takes a place or byname (mr:0111-salvius-ambiani,
mr:0524-vincentius-portuensis, mr:0926-eusebius-papa). The deprecated entries carry their
links in `data/deprecated_ids.json`; `extract_registry.py` records each link back on the
counterpart and validates every link (another day, both ways). The full table is in #49.

**More deprecated IDs merged into current IDs (applied, October 2026, #49)**: 42 more
1749 eulogies had a coined deprecated ID although they are the same eulogy as a current ID
on the same day, whose slug the deprecated one extends or declines (mr:0413-ursi for
mr:0413-ursus-ravennae, Ursus of Ravenna; mr:0525-leo-in for mr:0525-leo-mentuniaci). They are the merges the
deprecated-ID sweep's audit had accepted, each read again against the 2004 text. As in #45,
each deprecated entry is removed and the 1749 text (and the 1914 one, where printed) is
re-keyed to the current ID. The 1749 texts of mr:0518-ericus-upsalae and mr:0528-iustus-urgelli still carry
the following eulogies of their day, run in by the OCR.

| Removed deprecated ID | Current ID |
| --- | --- |
| mr:0110-paulus-thebaide | mr:0110-paulus-thebaidis |
| mr:0114-datius-mediolani | mr:0114-datius-mediolani |
| mr:0115-maurus-in | mr:0115-maurus-glannafolii |
| mr:0116-marcellus-primus-romae | mr:0116-marcellus-i |
| mr:0222-petrus-damianus-cardinalis | mr:0222-petrus-damianus |
| mr:0312-petrus-ibidem | mr:0312-petrus-nicomediae |
| mr:0413-ursi | mr:0413-ursus-ravennae |
| mr:0422-caji | mr:0422-caius-papa |
| mr:0425-marcus-evangelista-hic | mr:0425-marcus-evangelista |
| mr:0510-job-propheta | mr:0510-iob-patiens |
| mr:0518-ericus-upsali | mr:0518-ericus-upsalae |
| mr:0519-ivo-lohaneti | mr:0519-ivo-trecorii |
| mr:0525-leo-in | mr:0525-leo-mentuniaci |
| mr:0528-justus | mr:0528-iustus-urgelli |
| mr:0629-syri | mr:0629-syrus-genuae |
| mr:0720-paulus-cordubae | mr:0720-paulus-cordubae |
| mr:0729-olavus-norvegia | mr:0729-olavus-nidarosiae |
| mr:0729-lupi | mr:0729-lupus-trecis |
| mr:0730-ursi | mr:0730-ursus-autissiodori |
| mr:0731-fabius-caesareae | mr:0731-fabius-caesareae |
| mr:0816-rochus-montem | mr:0816-rochus-langobardiae |
| mr:0819-magnus-anagniae | mr:0819-magnus-fabrateriae |
| mr:0823-luppus-item | mr:0823-luppus-novarum |
| mr:0825-ludovicus-noni | mr:0825-ludovicus-nonus |
| mr:0827-rufi | mr:0827-rufus-capuae |
| mr:0829-sebbus-anglia | mr:0829-sebbus-londinii |
| mr:0901-lupi | mr:0901-lupus-senonum |
| mr:0903-gregorius-magnus-item | mr:0903-gregorius-magnus |
| mr:0908-petrus-claver-carthagine | mr:0908-petrus-claver |
| mr:0923-lini | mr:0923-linus-papa |
| mr:0927-caji | mr:0927-caius-mediolani |
| mr:1006-fideus-agenni | mr:1006-fides-aginni |
| mr:1007-marcus-romae | mr:1007-marcus-papa |
| mr:1016-lullus-moguntiae | mr:1016-lullus-moguntinus |
| mr:1022-donatus-scotus-tuscia | mr:1022-donatus-scotus |
| mr:1026-fulcus-papiae | mr:1026-fulcus-papiae |
| mr:1102-justus | mr:1102-iustus-tergestis |
| mr:1110-justus | mr:1110-iustus-cantuariae |
| mr:1209-syri | mr:1209-syrus-papiae |
| mr:1209-petrus-fourier-graji | mr:1209-petrus-fourier |
| mr:1216-ado-viennae | mr:1216-ado-viennae |
| mr:1221-petrus-canisius-friburgi | mr:1221-petrus-canisius |

**Historical keys read against their texts: rubrics and misaligned keys (applied, October
2026, #51)**: every eulogy of the 1749 and 1914 editions was read against the key it carries
(1,225 findings, reviewed in martyrology-frontend's `/review` by class). This first part
applies two classes:
- **Rubrics.** Five keys held a rubric, an instruction to the reader, not a eulogy (the
  1749 *Quod sequitur, legitur in tono Lectionis consueto* of Christmas, the leap-year
  notes of 23 February in both editions, the 1749 note on All Souls falling on a Sunday,
  which had been keyed mr:1102-domninus-viennae). They move to the day's `rubricae` in the edition
  files, each placed after the eulogy it follows (or at the head of the day); a key that
  held only a rubric is dropped (mr:1225-quodsequitur-legitur-in and
  mr:0223-matthia-apostolus are removed). The 1914 Milburga keeps its eulogy; only the
  leap-year rubric appended to it moves.
- **Misaligned keys.** 172 placements carried the key of another eulogy, usually a saint
  named in the text but not its subject (Septiminus, Januarius and Felix keyed by their
  parents mr:0828-bonifatius-et-thecla; Macrina keyed by her teacher
  mr:0114-gregorius-thaumaturgus; the Transfiguration keyed mr:0806-dominicus, now mr:0806-dominicus-de-guzman), or a
  namesake of another see (Marcellus of Trier on the 2004 Marcellus of Chalon). Each is
  re-keyed: 28 placements to the current ID of the eulogy, the rest to a deprecated ID of
  the day, 77 of them new. A 2004 eulogy whose historical text had been keyed elsewhere
  gets its own text back (mr:1101-caesarius-tarracinae, mr:1205-crispina-thagorensis,
  mr:1210-eulalia-emeritae). One 1749 key holding two eulogies is split (mr:0311-constantinus-scotiae), and
  mr:0224-cyprianus is re-minted mr:0224-montanus-et-socii.
- **Same eulogy, subject changed by 2004.** Where the 2004 edition kept a historical eulogy
  but changed its subject (it reduced a group: Cyrinus, Primus and Theogenes to Theogenes;
  it corrected the saint or the place: Euphrasius in Africa to Euphrasius of Clermont,
  Maximus of Apamea to Maximus of Cumae), the historical eulogy keeps an ID of its own and
  is linked to the current one by `same_eulogy`, on the same day. `validate_editions` now
  accepts a same-day link when one side is deprecated; between two current IDs it is still
  an error. The 1914 English, which fuses Ingenuinus and Albuinus of Brixen, is linked to
  both.

Eleven deprecated IDs no longer key any eulogy and are removed (among them
mr:0114-gregorius-thaumaturgus, mr:0828-bonifatius-et-thecla with its wrong link to
mr:0830-bonifatius-et-thecla, mr:1101-caesarius-tarracinae, mr:1205-crispina,
mr:1210-eulalia-emeritae, mr:1025-milites-quadraginta-sex). The positions (`entry`) of the
deprecated IDs follow the re-keyed days. The run-in eulogies, the garbled slugs and the
remaining same-eulogy links and notes follow in later parts of #51.

**Run-in eulogies split (applied, October 2026, #51 part 2)**: the OCR of both historical
editions had lost the paragraph break between eulogies, so one key held two or more of them
(406 keys: 336 in 1749, 70 in 1914; mr:1224-vigilia-nativitatis-domini held the vigil and
John of Kęty, mr:0424-rosa-virginia-pelletier held Bova and Doda, Euphrasia
Pelletier and the Conversion of Augustine). Each key is cut where the next eulogy begins,
and each part takes the ID of its eulogy: the ID the other edition already gives it, a
current ID of the day, or a new deprecated ID (28). Where the key's own eulogy is
not the first part (mr:0316-abraham opened with Patricius), the first part takes its own ID
and the key stays with its eulogy. The
texts are only cut, never changed: every day of both editions still reads the same
characters. A split part that links to a eulogy of another day carries the link
(mr:0429-robertus-molismensis to mr:0417-robertus-molismensis). mr:1031-alfonsus-rodriguez-coadjutoris
no longer keys a eulogy (its text is the current mr:1031-alphonsus-rodriguez) and is removed.

**Garbled deprecated slugs re-minted (applied, October 2026, #51 part 3)**: 388 deprecated
IDs (415 reviewed cards) coined from OCR fragments, function words, genitives, truncations or *j* spellings
take the rule-built slug of their eulogy's subject, read against the text: mr:0418-a →
mr:0418-apollonius, mr:1118-eodem-die-sanc → mr:1118-oriculus-et-socii,
mr:0314-in-africa-s → mr:0314-petrus-et-aphrodisius, mr:0107-julianus → mr:0107-iulianus.
The rules of #52 and #56 apply to them: prophets and apostles keep the epithet
(mr:0704-osee-et-aggaeus-prophetae, mr:0224-matthias-apostolus), and feast phrases drop the
honorific (mr:1129-vigilia-andreae-apostoli, mr:0102-octava-stephani-protomartyris) except in
a church's name (mr:0801-dedicatio-sancti-petri-apostoli-ad-vincula). Thirteen garbled IDs
are the same eulogy as an ID parts 1–2 coined or a current one, and merge into it
(mr:0302-octoginta-martyres-campania into mr:0302-octoginta-martyres-campaniae,
mr:0813-maximus-abbatus into mr:0813-maximus-confessor). Two re-minted slugs that had already
named another eulogy take the place of death instead (rule 9): mr:1022-philippus-firmi,
mr:1110-leo-milleduni. A eulogy that is the same as one of another day carries its
`same_eulogy` link (79 new links). mr:0922-iraidis is retired (the 1914 key of the same
eulogy, mr:0922-irais-et-socii, remains). The Latin subjects follow the new slugs.

**Same-eulogy IDs merged and linked (applied, October 2026, #51 part 4)**: 51 deprecated IDs
key a eulogy that already has an ID of the same day, under another spelling or a garbled
slug, and merge into it (mr:0110-willhelmus into mr:0110-gulielmus, mr:0806-dominicus-bononiae
into mr:0806-dominicus (now mr:0806-dominicus-de-guzman), mr:1101-festivitas-omnium-sanctorum-quam into mr:1101-omnes-sancti);
the IDs merged into keep their subjects. 46 `same_eulogy` links are added, among them the
renamed celebrations of the same day (mr:0101-circumcisio-domini to mr:0101-maria-dei-genetrix)
and eulogies whose subject the editio altera changed (mr:0510-quartus-et-quinctus to
mr:0510-quartus-et-quintus). mr:0220-sadoth-et-socii (1914) keeps its ID, as mr:0220-eleutherius-et-socii
(1749) keeps the name it prints (#47), and the two are linked. Four deprecated IDs whose
counterpart is uncertain carry a note instead (mr:0123-agathangelus).

**Links and notes (applied, October 2026, #51 part 5)**: the last set of the audit links
historical eulogies to the eulogy they continue on another day or under another subject, and
records the errors of the sources as curator notes. An error of one edition's text is a note on
that edition only, in the new `edition_notes` field (`EDITION_NOTES` for current IDs): most are
errors of the unofficial 1914 English against the 1749 Latin (Brixia rendered Brixen at
mr:0127-angela-merici, Domitian for Diocletian at mr:0824-tatio-claudiopoli, Pettau rendered Poitiers at
mr:1102-victorinus-poetovionis), two concern the 1749 print (a dropped line at mr:0821-privatus-gabalorum). Remarks on
the eulogy itself stay in `note` (`ENTRY_NOTES`): Candidus and Candida at mr:1003-candida-romae. Three Latin subjects are corrected (Sancta Fides,
Sancta Marina, Sanctus Ioannes Therestus).

**The Italian 2004 against the Latin 2004 (October 2026)**: every eulogy of the Italian (CEI)
edition was read against the Latin print. The discrepancies of substance found with high
confidence are curator notes on the edition that errs, published for review: on the Italian
(Holsatia rendered Alsazia at mr:0217-evermodus-raceburgi, Vasconia rendered Guascogna at
mr:0223-raphaela-de-villalonga-ybarra, Christ "seduto" for "stantem" at mr:1226-stephanus-hierosolymorum) or,
twice, on the Latin (sub Iacobo rege Primo at mr:0829-richardus-herst; the misprint dístulit for
diffúdit at mr:0612-laurentius-maria-a-sancto-francisco-xaverio, in `data/misprints.json`). The
Italian's rank of a feast for the patrons of Italy and of Europe (Festa for Memoria) is its own
calendar, not an error. Of its 183 findings of medium and low confidence, 138 are noted
(`REVIEW_EDITION_NOTES`): the curator decided the first fifty, and the rest were sorted the same
way. Errors of fact, place, name, title or number are noted; renderings that only loosen or
compress the Latin (a double monastery as two, a godfather as the baptizer, a minor locator left
out) are not. Two Italian cards became one Latin note: the Latin puts Nitra on the Váh
(mr:0630-ladislaus-nitravae, mr:0717-zoerardus-et-benedictus), where it lies on the Nitra.

**The unofficial English 2004 against the Latin 2004 (October 2026)**: the same reading of the
unofficial English, with the Italian as a second witness. Its high-confidence errors are curator
notes on the English: "rebuilt" for aedificare, Gallia Lugdunensis rendered "Lyon France",
look-alike places (Pontoise rendered Pont-Sainte-Maxence, Senlis rendered Autun), senses reversed
(mr:1022-abercius-hierapoli, mr:0720-aurelius-carthaginensis), misreadings ("confessed" for confossa at
mr:0706-maria-goretti, "twice" from albis at mr:1028-genesius-tigerni). Faults of the digitized copy
rather than of the translation (footnote markers left in the text, an encoding slip of "d",
broken words, run-in eulogies) are corrected in the texts, not noted. Its 382 findings of medium
and low confidence (373 on the English, 9 on the Latin) were accepted together, the first thirty
checked by hand, to be weighed in public review (`REVIEW_EDITION_NOTES`); a note found wanting
can be withdrawn on its own.

**Current IDs renamed (applied, October 2026, #52)**: 27 current slugs, in all four
repositories (then kept on regeneration by `ID_CORRECTIONS`; since #127 the registry holds them):
- Five misnamed their eulogy: mr:0905-v → mr:0905-quintus-capuae (truncated);
  mr:0809-laurentius → mr:0809-romanus-romae (the slug had taken the cemetery's name, *in
  coemeterio sancti Laurentii*; the eulogy is St Romanus, so the 1914 deprecated
  mr:0809-romanus-romae, the same eulogy, merges into it); mr:0629-petrus-et-paulus-simon →
  mr:0629-petrus-et-paulus (*Simon* opens the next sentence; -apostoli since #56); mr:1028-fidel →
  mr:1028-fidelis-comi and mr:0424-fidel-de-sigmaringa → mr:0424-fidelis-de-sigmaringa (the
  genitive stem for the nominative).
- **Prophets** keep the word in the slug, `-propheta` (`-prophetae` for two or more), so that
  they are told apart at a glance, with the nominative lemma: the writing prophets
  (mr:1017-osea → mr:1017-osee-propheta, mr:0921-iona → mr:0921-ionas-propheta,
  mr:1218-malachia → mr:1218-malachias-propheta, ...), Elias, Elisaeus, Samuel and Moyses,
  Agabus of the New Testament, mr:1229-david-rex-et-propheta (*regis et prophetae*) and
  mr:0203-simeon-et-anna-prophetissa (only Anna is called *prophetissa*). The Latin subject
  follows ("Sanctus Amos Propheta"). Deprecated prophet IDs follow the same rule in #51.

**Apostles and feast phrases (applied, October 2026, #56)**: as for the prophets, the
apostles keep the epithet in the slug, `-apostolus` (`-apostoli` for two), in the nominative:
the twelve, Matthias, and Paul, whom the Martyrology calls *Apostolus*
(mr:0514-matthias-apostolus, mr:1028-simon-et-iudas-apostoli,
mr:0629-petrus-et-paulus-apostoli). A feast phrase keeps the print's epithet in the
genitive, but, like every other slug, drops the honorific *sancti/sanctae/sanctorum*:
mr:0125-conversio-pauli-apostoli, mr:0222-cathedra-petri-apostoli,
mr:1118-dedicatio-basilicarum-petri-et-pauli-apostolorum. The honorific stays where it is
part of a name: a church's (mr:0805-dedicatio-basilicae-sanctae-mariae), the Holy Cross
(mr:0914-exaltatio-sanctae-crucis), All Saints (*omnium sanctorum*). The Latin subject keeps
the printed form ("Cathedra Sancti Petri Apostoli"). Thirteen current IDs are renamed;
the deprecated feast and apostle IDs follow in #51.
The two evangelists who were not apostles keep their epithet the same way (#59):
mr:0425-marcus-evangelista, mr:1018-lucas-evangelista. The 1749 and 1914 translation of St Mark,
coined as a person (mr:0131-marcus-evangelista), becomes the feast phrase
mr:0131-translatio-marci-evangelistae. mr:0116-marcellus-primus becomes mr:0116-marcellus-i: papal
ordinals are roman numerals (rule 3). The last numeric disambiguator, mr:0408-dionysius-2, becomes
mr:0408-dionysius-corinthi (rule 9). In a feast naming several saints, only the first-named keeps
the epithet, so as not to lengthen the slug (mr:0509-translatio-andreae-apostoli-lucae-et-timothei).

**One name form per saint (applied, October 2026, #63)**: an ID names the saint the way they are
conventionally known, in one form: the religious name, with its title or place left uninflected
(rule 2; mr:0923-pius-de-pietrelcina, mr:0809-editha-stein, mr:0808-maria-helena-mackillop), or
the given name and surname (mr:0730-leopoldus-mandic), never a mix of the two. When a surname is
used, no place is needed unless ambiguity remains. Surnames that contain *de*, *la* or *y* stay
whole (Galvão de França, Jarrige de la Morélie). 153 current IDs are renamed after a reviewed table
(85 candidates already used one form and keep theirs); their Latin subjects follow.

**Secular name first (October 2026, #116)**: the 2004 Latin often prints a consecrated person
with both names, the secular (baptismal) one in parentheses in the middle: *sancti Raphaélis a
Sancto Ioseph (Ioséphi) Kalinowski*. The ID is minted from the **secular name and the surname**
(mr:1115-raphael-kalinowski becomes mr:1115-iosephus-kalinowski), and the religious name, Raphael a
Sancto Ioseph Kalinowski, is kept as an alternative form of the person
(`data/persons_variants_curated.json`). The secular name is preferred because it is less likely to
collide (religious names repeat across congregations and centuries: three current IDs are *maria-a-iesu*,
three *maria-ab-incarnatione*), it is generally shorter (no title or place: *a Sancto Ioseph*, *ab
Immaculata Conceptione*), and it is less obscure: the surname and baptismal name are what records,
biographies and Wikidata use. The exception is a religious name so widely used that the
saint is known by it (mr:0923-pius-de-pietrelcina): that one keeps the ID, and the secular name is
the alternative form. Either way the ID uses one form, never a mix (`raphael-kalinowski` mixes the
religious given name with the secular surname). This refines the rule above, which allowed either
form. A parenthesized name that is not a secular name, such as the alternative reading of a
Vietnamese or Korean name (*Phạm Trọng (Án) Khảm*), is not concerned. 198 current IDs are under
review (#116).

## The registry as its own source (October 2026, #127)

The registry was first extracted from the private digitization workbook ("Roman Martyrology LA IT
EN with IDs.xlsx"), with maps in `scripts/extract_registry.py` correcting what the workbook
recorded. Every value the workbook supplied has since been corrected or curated, so
`data/martyrology_ids.json` is now the source: `extract_registry.py` rebuilds the registry from it,
and a change to an ID, a placement or an asterisk is made there, then carried to the consumers
downstream (martyrology-texts, martyrology-api, martyrology-frontend; `AGENTS.md`, *Changing an ID, a
placement or an asterisk*). The rebuild reproduced the committed registry and month tables byte for byte.

What the registry holds, per current entry: `id`, `month`, `day`, `entry`, `asterisk`,
`unnumbered`, `also_on`, `editions` and the `same_eulogy` links between current IDs. What each
run derives: `note` (`ENTRY_NOTES`), `edition_notes` (`EDITION_NOTES`, after the asterisk notes),
`typology`, `places`, `country`, and the deprecated entries with their links back.

The maps that only patched the workbook are folded into the data they corrected and removed:
`ID_CORRECTIONS` (716 renames; the tables above record them), `UNNUMBERED_LEADS` (now the
entries' `unnumbered`), `LATIN_RENUMBERING`, `LATIN_ASTERISKED` / `LATIN_PLAIN` /
`ASTERISK_OVERRIDES` (the main placement and the CEI's `editions` override), `CEI_ONLY` (`absent`),
`PRINT_ONLY_ENTRIES`, `SAME_EULOGY`, the empty `PLACEMENT_OVERRIDES`, and the leap-day merge
(`also_on`). The asterisk notes on the Latin and the CEI are now derived from the entry's own
data: wherever the CEI's `editions` override carries an asterisk, both editions get their note.
`openpyxl` is no longer needed. `--check` fails when the committed files differ from the rebuild;
the tests run it.

## Country-code corrections (September 2026)

`country` is the ISO 3166-1 alpha-2 code of the modern country of the place of the
elogium: the place-lead when there is one, otherwise the place of death. When the
printed text names the wrong modern country, the actual location wins. A review of
the elogia against their codes (issue #8) found **34 wrong codes**, now corrected
on extraction via `COUNTRY_CORRECTIONS` in `scripts/extract_registry.py`. Most
errors come from a homonymous place resolved to the wrong country: Guadalajara
(Jalisco vs. Castile), Eger (Cheb in Bohemia vs. Hungary), Nizza Monferrato vs.
Nice, and Catalan Montserrat coded `MS` (the British overseas territory). Four
corrections go against the printed text: mr:0504-florianus-lauriaci → AT (Lorch/Enns; the
text says "nell'odierna Germania"), mr:0304-casimirus-grodnae → BY (Grodno; the text says
"in Lituania"), mr:0603-morandus-cluniacensis → FR (Altkirch in Alsace) and mr:0827-gebhardus-constantiensis →
DE (Petershausen, Konstanz); the last two texts say "odierna Svizzera". Two entries
are left as they are: mr:1011-philippus-caesareae stays `PS` (Caesarea Maritima), because
the workbook uses `PS` for the whole Holy Land (90 current entries) and changing
one entry would break that convention. mr:0814-arnulphus-suessionensis stays `BE` (Oudenburg),
although the text says "Altenburg nelle Fiandre, ora in Germania".

`COUNTRY_CORRECTIONS` was retired in October 2026: these codes now come from the
opening place or from `data/countries_curated.json` (see "Countries from opening
places" under Places).

## Typology (September 2026)

Each current entry carries `typology`: **what the date of the elogium marks**.
Liturgical rank (*sollemnitas / festum / memoria*) is a different axis and is not
recorded here. Values: `dies_natalis` (the day of death or martyrdom, or the fallback when the
text states no other event),
`depositio` (burial), `translatio` (moving of relics), `inventio` (finding of
relics), `dedicatio` (dedication of a church or altar, including a saint's feast kept on
the anniversary of the dedication of a church in their honour, "in die
dedicationis"), `ordinatio` (episcopal
ordination), `celebratio` (the date is fixed by a liturgical celebration, not by
an event: feasts of the Lord and of Mary, the Chair of Peter, the Holy Cross,
the Angels, All Saints, and saints' memorials placed away from their death day)
and `commemoratio` (a commemoration with no event behind the date).

Tags are derived from the Latin editio altera 2004 by
`scripts/extract_typology.py` into `data/typology.json`. The first rule that
applies wins: hand overrides (`TYPOLOGY_OVERRIDES`); a dedication day stated in
the text ("in die dedicationis", "die anniversaria dedicationis"); off-day memorials, resolved
from the "cuius memoria … agitur" cross-references on the dies natalis; the
explicit `FEAST_IDS`; the first marker word in the lead of the elogium (before
the first relative pronoun that follows the subject's honorific, and not directly
after an honorific, where it is a name, nor after *postridie / pridie*, where it
names a neighbouring day's event); otherwise `dies_natalis`, the unmarked convention of the 2004 edition.
`docs/typology-report.md` lists every tag other than `dies_natalis` with the rule
that produced it.

Counts: dies_natalis 4,163, commemoratio 323, depositio 80, celebratio 60,
dedicatio 6, translatio 5, ordinatio 2, inventio 0. Deprecated entries carry no
typology yet. Memorials whose text doesn't say what their date marks keep
`dies_natalis` (e.g. mr:0319-ioseph-sponsus-mariae, mr:0703-thomas-apostolus, mr:0726-ioachim-et-anna,
mr:0827-monica-ostiae), pending committee review.

## Places (September 2026)

Current entries may carry `places`: the places the elogium states, each quoted
exactly as printed in the Latin editio altera 2004 (`la`) and given a role:
`death`, `burial`, `translation`, `dedication`, `cult` (where the saint is
venerated or commemorated), `birth`, `education`, `religious_life`, `ministry` (see
or field of work), `foundation`, `exile`, `journey` and `mention` (see "Every place
named, with its role" below). Place
designations are factual and are the one piece of elogium text the repository
quotes.

The **opening place** is extracted by `scripts/extract_places.py`: the text before
the first lowercase honorific or marker word (the print capitalizes a saint inside
a place name, "in monasterio Sancti N.", but not the subject's honorific), without
a trailing "eodem die et anno". Its role follows `typology` (dies_natalis → death,
depositio → burial, translatio/inventio → translation, dedicatio → dedication,
ordinatio → ministry, celebratio/commemoratio → cult). A leading *Item* is dropped;
*Ibidem* and a bare *Item* take the place of the nearest earlier entry of the same
day, named in `via`. "Item commemoratio …" means "also, the commemoration of", so
it has no opening place.

**Body places** (birth, see, burial or death elsewhere) are hand-curated in
`data/places_curated.json`; `docs/places-report.md` lists the candidate entries
whose text holds a role cue. A later step resolves each distinct place to a
Wikidata item and a modern country (#12).

Each place may also carry `it`: the same place designation quoted from the Italian
(CEI) edition, which often gives the modern name and country ("A Ramosch in Rezia,
nel territorio dell'odierna Svizzera") — a hint for resolving the modern place, not
a verified fact (see the country-code corrections above). The Latin decides whether
a place exists; a bare Latin back-reference takes its root's `it`. In the Italian
phrase a comma segment is kept only when it is a locative or a modern-country
hint, and a leading *Sempre / Ancora* ("also") is dropped.

An opening place is cut at a comma that starts a relative clause (*quod, quam,
quo, qui, quae*), a reign (*sub N. imperatore*) or a time phrase (*in eadem
persecutione*, "… post annis"), since only the place designation is quoted.

A place named after a saint can open the elogium with a capitalized honorific
("Sancti Trudonis Fani in Brabantia" = Sint-Truiden, "Sancti Iacobi in Chilia" =
Santiago): when the first word after the first comma is a lowercase honorific or
marker ("…, transitus sancti N."), the text before that comma is the place, not a
drop-cap memorial. In the Italian phrase a naming clause ("chiamata poi Saint
Albans") is kept, as its Latin counterpart is ("postea ab eo Oswestria nuncupato").

Counts: 4,266 entries with places (4,265 opening places and 1 curated), 3 unresolved
back-references (two *Ibidem* after a memorial whose place is stated only in its
body, and one bare *Item* after an "Item commemoratio" entry), 548 curation
candidates; 4,262 places with an Italian phrase.

**Misprints in the 2004 prints (verified)**, recorded in `data/misprints.json` for
footnoting when the texts are displayed; place extraction treats each as the word
intended:
- Latin editio altera, September 27, entry 11\* (mr:0927-francisca-xaveria-fenollosa-alcayna-et-herminia-martinez-amigo):
  "betárum mártyrum" for *beatárum* (the subjects are women), verified on the page
  image and in its OCR layer.
- Latin editio altera and Italian (CEI) edition, October 4, entry 8\*
  (mr:1004-alaphridus-pellicer-munoz), also inside the quoted place designation
  (`places[].la` and `places[].it` keep the printed form): "Bellrreguart" for
  *Bellreguart* in the Latin (the Spanish name) and for *Bellreguard* in the Italian
  (the Valencian, official name, as in the English translation); the CEI edition
  copied the Latin typo.
- Latin editio altera, December 4, entry 8\* (mr:1204-adrehildis-cenomanorum), also inside the
  quoted designation of her body place (`places[].la` keeps the printed form):
  "monastériii" for *monastérii*, verified on the page image (p. 657) and in its OCR
  layer.
- Latin editio altera and Italian (CEI) edition, December 19, entry 6\*
  (mr:1219-maria-eva-de-providentia-et-maria-martha-de-iesu): "Wołowsk" for *Wołowska*
  (Bl. Marta Wołowska, beatified in 1999), in the text and in the index of both prints.
  The variant «Maria Martha de Iesu Wołowska» matches the printed form.
- Italian (CEI) edition, October 13 (mr:1013-comganus-hiensis): "desposizione" for
  *deposizione*.
- Italian (CEI) edition, October 14 (mr:1014-venantius-lunae): "comemorazione" for
  *commemorazione*.
- Italian (CEI) edition, June 2, footnote to entry 2 (mr:0602-pothinus-et-socii): "Emillia" for
  *Emilia* in the list of the martyrs of Lyons (the Latin has *Æmilia*), verified on the page
  image (p. 443) and in its OCR layer.
- Italian (CEI) edition, names of the martyrs, each verified on the page image and in its text
  layer, against the Latin print's spelling:
  - June 20, footnote 17 (mr:0620-franciscus-pacheco-et-socii, p. 483): "Sadmatsu" for *Sadamatsu*;
  - July 10, footnote 21 (mr:0710-emmanuel-ruiz-et-socii, p. 533): "Pinzao" for *Pinazo*;
  - July 26 (mr:0726-eduardus-thwing-et-robertus-nutter, p. 579): "Twing" for *Thwing*;
  - September 1 (mr:0901-petrus-rivera-et-socii, p. 689): "Múñoz" for *Muñoz*;
  - September 2, footnote 43 (mr:0902-ioannes-maria-du-lau-et-socii, p. 691): "Lejardiniere" for
    *Lejardinier* and "Lemeunierre" for *Lemeunier*.
  - October 23 (mr:1023-paulus-tong-viet-buong, p. 828): "Buờng" for *Bường*;
  - November 28 (mr:1128-andreas-tran-van-trong, p. 913): "Trǒng" for *Trông* (ǒ, with a caron, is
    not a Vietnamese letter).
- Italian (CEI) edition, October 23 (mr:1023-paulus-tong-viet-buong), verified on the page image
  (p. 828): "santi" for *san*; the Latin has *sancti Pauli … mártyris*, one martyr, the only one named.
- Italian (CEI) edition, also inside quoted place designations (`places[].it` keeps
  the printed form):
  - March 5 (mr:0305-phoca-sinopes): "nell’odiena" for *nell’odierna*;
  - July 4 (mr:0704-ioannes-cornelius-et-socii): "un Inghilterra" for *in Inghilterra*;
  - August 7, entry 13\* (mr:0807-ioannes-woodcock-et-socii): "Inghiltera" for
    *Inghilterra*;
  - September 6 (mr:0906-bertrandus-de-garrigues): "Mel" for *Nel*;
  - September 17 (mr:0917-ioannes-ventura-solsona): "vicno" for *vicino*;
  - September 22 (mr:0922-mauritius-et-socii): "nell territorio" for *nel territorio*;
  - October 7 (mr:1007-ioannes-hunot): "prospicente" for *prospiciente*.

A record holds the misprinted word, or the shortest phrase of up to three words that
makes it unique in the text ("un Inghilterra"); it occurs exactly once there, as whole
words.

**Duplicated entries (verified)**, recorded under `duplicated_entries` in the same
file: an edition prints a whole eulogy a second time on another day. The copy has no
identity of its own and is left out of the texts and the registry; the record names
the eulogy, the edition, the day of the copy and the numbered entry it precedes.
- Italian (CEI) edition, April 6 (p. 305): the drop-cap eulogy of St Vincent Ferrer
  (mr:0405-vincentius-ferrer, April 5) is repeated word for word as an unnumbered
  header before entry 1. April 6 is numbered from 1 as usual, so its numbering is
  unaffected.

### Gazetteer (October 2026)

Each distinct place designation (the `la` of `data/places.json`) is resolved once
in `data/gazetteer.json` to the most specific place that has a stable Wikidata
item, usually the settlement or territory: *Romæ apud sanctum Petrum* resolves to
Rome; a monastery resolves to its own item when Wikidata has one. Each entry has
the QID, the item's label and the place's modern country (ISO 3166-1 alpha-2), with
two conventions: the whole Holy Land is `PS`, as in the registry's own `country`, and
a dependent territory with its own code takes it (Réunion `RE`, Guam `GU`, Puerto
Rico `PR`). Each entry's `country` now follows it (next subsection).

A place is `auto` only when exactly one Wikidata candidate passes every rule:
its Italian label or alias is the head toponym of every Italian phrase of the
place; a Latin label or alias matches a nominative of the Latin head word, or its
Latin Place Names ID (P9314) slug is that word's form; it has one current country (P17), which agrees with every
modern country the Italian names and every region it states; and it is a place
(P31 through P279* to settlement, administrative entity, monastery, church,
archaeological site, island, mountain, region, cave, castle or country). When no
Italian phrase of the place names a region or country, the item must be in Italy
(the CEI edition names none for Italian places), unless it is itself a country;
this keeps foreign namesakes out (Ragusa in Sicily is not Dubrovnik). A stated
region with coordinates must lie within 500 km of the place (Hadrianopolis in
Paphlagonia is not Edirne).
`FORCE_REVIEW` in `scripts/build_gazetteer.py` lists places that pass every rule
but are known to be wrong because the Italian and Wikidata agree on another place
(*In Cornúbia Armóricæ* is Cornouaille in Brittany, not Cornwall). Every other place
goes to the review change-set `data/gazetteer_review.json` and is decided in
martyrology-frontend (`reviewed`, or `unresolved` with a note). Places awaiting
review have no key.

Where the printed Italian explicitly names the wrong modern country ("nell'odierna
X", "oggi in X", "ora in X"), the actual location wins and the entry records the
printed claim in `text_says`, with the Italian phrase it comes from (e.g.
Lorch/Enns, "nell'odierna Germania", is in Austria). It is derived from the
phrases and the place's country, not chosen. A bare "in Siria" or "in Armenia" is
not such a claim, since it may name the ancient region: for Antioch three phrases
say "oggi in Turchia" and one says only "in Siria", and nothing is recorded.

### Countries from opening places (October 2026)

`scripts/registry_places.py` copies the gazetteer onto the registry: each place item
whose place is resolved carries the place's `wikidata`, `label` and `country`, and
the `text_says` claims of its own Italian phrase. Each current entry's `country` is
then derived, never taken from the workbook:

1. the country of its opening place, when the gazetteer resolves it to a single country
   (4,224 of 4,640 current entries when introduced);
2. otherwise the value in `data/countries_curated.json` (no opening place, one still
   awaiting review, or one in no single country or in several), seeded from the
   registry's earlier, already corrected codes, with the notes of the former
   `COUNTRY_CORRECTIONS` where they apply;
3. `COUNTRY_CONVENTIONS` last (empty since 2026-10-21; it was the Holy Land convention,
   `IL` becoming `PS`).

The actual modern country wins over the country the text names and over the borders
of the time: places printed "in Polónia" that are now in Belarus or Ukraine are `BY`
or `UA`. A Holy Land place is `IL` or `PS` by where it lies today, and both when it
spans them (see the revision below; until 2026-10-21 the Holy Land was `PS` everywhere
and the check rejected `IL`). To correct a country, correct the place
in `data/gazetteer.json` (or the curated value) and rerun the script; a test fails
when the committed registry is out of date. Deprecated entries keep their `country`.

The change altered 109 current entries: 80 now follow their
opening place, and 29 Holy Land entries with no opening place moved from
`IL` to `PS`.

**Revised 2026-10-21: no Holy Land convention.** With places in several countries
(`countries` in `data/gazetteer.json`), a Holy Land place takes `IL` or `PS` by where it
lies today, and both when it spans them: Acre, Caesarea Maritima, Lod, Ashkelon,
Eleutheropolis and Mount Carmel are `IL`; Bethlehem, Gaza, Maiuma, Mar Saba, Koziba,
Wadi Khureitun and Sebastia `PS`; Jerusalem, the Judaean Desert and the region of
Palestine (now Q23792, not the State of Palestine Q219060) `IL` and `PS`.
`COUNTRY_CONVENTIONS` is empty. A eulogy opening at a place in both has its country in
`data/countries_curated.json`: the 22 that open at Jerusalem, the Judaean Desert or
Palestine keep `PS`. Of the curated `PS` entries, three moved to `IL` (Priscus and
companions and Cornelius at Caesarea, George at Lydda). 24 current entries changed, all
from `PS` to `IL`.

| ID | Opening place | Before | After |
| --- | --- | --- | --- |
| `mr:0104-hermes-et-caius` | Moesia (Q199499) | RO | BG |
| `mr:0110-ioannes` | Jerusalem (Q1218) | IL | PS |
| `mr:0110-petrus-urseolus` | Saint-Michel-de-Cuxa (Q306121) | IT | FR |
| `mr:0113-petrus` | Capitolias (Q1226916) | SY | JO |
| `mr:0122-anastasius` | Resafa (Q631407) | IR | SY |
| `mr:0125-teresia-grillo` | Alessandria (Q6088) | EG | IT |
| `mr:0126-xenophon-et-maria` | Jerusalem (Q1218) | IL | PS |
| `mr:0127-manfredus-settala` | Riva San Vitale (Q67130) | IT | CH |
| `mr:0130-matthias` | Jerusalem (Q1218) | IL | PS |
| `mr:0202-praesentatio-domini` | no opening place | IL | PS |
| `mr:0203-simeon-et-anna-prophetissa` | Jerusalem (Q1218) | IL | PS |
| `mr:0213-iordanus-de-saxonia` | Acre (Q126084) | IL | PS |
| `mr:0217-petrus-yu-chong-nyul` | Pyongyang (Q18808) | KR | KP |
| `mr:0217-antonius-leszczewicz` | Rosica (Q3442846) | PL | BY |
| `mr:0218-georgius-kaszyra` | Rosica (Q3442846) | PL | BY |
| `mr:0227-gregorius-narecensis` | Narekavank (Q3336090) | AM | TR |
| `mr:0303-winwaloeus-landevenecensis` | Cornouaille (Q1134273) | GB | FR |
| `mr:0304-miecislaus-bohatkiewicz-et-socii` | Bierazviečča (Q776469) | PL | BY |
| `mr:0306-fridolinus-saconii` | Bad Säckingen (Q522362) | CH | DE |
| `mr:0307-basilius-et-socii` | Chersonesus (Q638445) | GR | UA |
| `mr:0310-macarius-hierosolymitanus` | no opening place | IL | PS |
| `mr:0311-sophronius-hierosolymorum` | Jerusalem (Q1218) | IL | PS |
| `mr:0316-papa-seleuciae` | Seleucia (Q1136681) | TR | IQ |
| `mr:0318-cyrillus-hierosolymitanus` | no opening place | IL | PS |
| `mr:0318-alexander-hierosolymorum` | no opening place | IL | PS |
| `mr:0324-maccarthemus-clocerie` | Clogher (Q2283248) | IE | GB |
| `mr:0325-everardus-probatopolis` | Schaffhausen (Q9009) | DE | CH |
| `mr:0326-montanus-et-maxima` | Sirmium (Q833060) | HR | RS |
| `mr:0328-hilarion-pelecetensis` | Uludağ (Q925688) | GR | TR |
| `mr:0402-theodora-caesareae` | Caesarea Maritima (Q319242) | LB | PS |
| `mr:0405-pherbutha-seleuciae` | Seleucia (Q1136681) | IR | IQ |
| `mr:0406-irenaeus-sirmii` | Sirmium (Q833060) | HR | RS |
| `mr:0409-demetrius-thessalonicensis` | Sirmium (Q833060) | HR | RS |
| `mr:0413-ida-vallis-rosarum` | Roosendael Abbey (Q23129797) | NL | BE |
| `mr:0413-ioannes-bernardus-rousseau` | Réunion (Q17070) | FR | RE |
| `mr:0420-anastasius-pankiewicz` | Hartheim Euthanasia Centre (Q2464181) | DE | AT |
| `mr:0423-georgius-diospoli` | no opening place | IL | PS |
| `mr:0424-maria-cleopha-et-salome` | Jerusalem (Q1218) | IL | PS |
| `mr:0425-marcus-evangelista` | no opening place | IL | PS |
| `mr:0427-simeon-hierosolymorum` | Jerusalem (Q1218) | IL | PS |
| `mr:0501-ieremias-propheta` | no opening place | IL | PS |
| `mr:0503-ansfridus-ultraiectensis` | Heiligenberg (Leusden) (Q18768221) | BE | NL |
| `mr:0504-silvanus-et-socii` | Punon (Q2907858) | PS | JO |
| `mr:0505-maximus-hierosolymitanus` | no opening place | IL | PS |
| `mr:0516-andreas-bobola` | Ivanava (Q956207) | PL | BY |
| `mr:0524-simeon-stylita` | Samandağ district (Q2782103) | SY | TR |
| `mr:0525-nicolaus-cehelskyj` | Yavas (Q770345) | MD | RU |
| `mr:0529-iosephus-gerard` | Roma (Q991643) | IT | LS |
| `mr:0605-petrus-spano` | Ciano (Q18433614) | TR | IT |
| `mr:0611-barnabas-apostolus` | no opening place | IL | PS |
| `mr:0613-maria-anna-biernacka` | Navumavičy (Q11790218) | PL | BY |
| `mr:0615-amos-propheta` | no opening place | IL | PS |
| `mr:0615-bernardus-de-menthone` | Great St Bernard Pass (Q623424) | IT | CH |
| `mr:0616-quiricus-et-iulitta` | Asia Minor (Q12824780) |  | TR |
| `mr:0622-eusebius-samosatensis` | Doliche (Q1235555) | SY | TR |
| `mr:0623-maria-oignaci` | Oignies (Q3349930) | FR | BE |
| `mr:0626-iosephus-ma-taishun` | Hejian (Q1601618) | IT | CN |
| `mr:0703-marcus-et-mocianus` | Moesia (Q199499) | RO | BG |
| `mr:0705-athanasius-hierosolymitanus` | no opening place | IL | PS |
| `mr:0705-martha-montis-mirabilis` | Samandağ district (Q2782103) | SY | TR |
| `mr:0706-monenna-armachana` | County Armagh (Q192761) | IE | GB |
| `mr:0712-nabor-et-felix` | Milan (Q490) | DZ | IT |
| `mr:0716-maria-de-monte-carmelo` | no opening place | IL | PS |
| `mr:0719-achilles-puchala-et-hermannus-stepien` | Baravikoŭščyna (Q21632023) | PL | BY |
| `mr:0720-elias-thesbita-propheta` | no opening place | IL | PS |
| `mr:0723-ezechiel-propheta` | no opening place | IL | PS |
| `mr:0729-martha-bethaniae` | no opening place | IL | PS |
| `mr:0801-adelheidis-mardosewicz-et-socii` | Navahrudak (Q278743) | PL | BY |
| `mr:0808-vladimirus-laskowski` | Gusen concentration camp (Q681748) | DE | AT |
| `mr:0813-maximus-confessor` | Tsageri (Q140314) | TR | GE |
| `mr:0820-samuel-propheta` | no opening place | IL | PS |
| `mr:0823-zachaeus-hierosolymorum` | no opening place | IL | PS |
| `mr:0823-eugenius-ardstratensis` | Derry (Q163584) | IE | GB |
| `mr:0824-bartholomaeus-apostolus` | no opening place | IL | PS |
| `mr:0828-pelagius-constantiae` | Constance (Q3834) | CH | DE |
| `mr:0829-basilla-sirmii` | Sirmium (Q833060) | HR | RS |
| `mr:0831-ioseph-de-arimathaea-et-nicodemus` | Jerusalem (Q1218) | IL | PS |
| `mr:0901-iosue-filius-nun` | no opening place | IL | PS |
| `mr:0903-marinus-montis-titani` | Monte Titano (Q158526) | IT | SM |
| `mr:0906-zacharias-propheta` | no opening place | IL | PS |
| `mr:0908-hadrianus-nicomediae` | Rome (Q220) | TR | IT |
| `mr:0908-ladislaus-bladzinski` | Gross-Rosen concentration camp (Q160268) | DE | PL |
| `mr:0913-dedicatio-basilicarum-hierosolymis` | Jerusalem (Q1218) | IL | PS |
| `mr:0914-notburga-eben` | Eben am Achensee (Q691906) | IT | AT |
| `mr:0926-gedeon-iudex` | no opening place | IL | PS |
| `mr:1001-wasnulphus-condatis` | Condé-sur-l'Escaut (Q494533) | BE | FR |
| `mr:1002-maria-antonina-kratochwil` | Ivano-Frankivsk (Q156726) | PL | UA |
| `mr:1010-daniel-et-socii` | Ceuta (Q5823) | MA | ES |
| `mr:1011-anastasius-schemaris` | Tsageri (Q140314) | IT | GE |
| `mr:1016-longinus-hierosolymorum` | Jerusalem (Q1218) | IL | PS |
| `mr:1022-marcus-hierosolymitanus` | no opening place | IL | PS |
| `mr:1029-narcissus-hierosolymitanus` | no opening place | IL | PS |
| `mr:1106-felix-thinissae` | El Kala (Q3050005) | TN | DZ |
| `mr:1106-callinicus-et-socii` | Jerusalem (Q1218) | IL | PS |
| `mr:1109-henricus-hlebowicz` | Barysaw (Q19313) | PL | BY |
| `mr:1114-serapion-icosii` | Algiers (Q3561) | TN | DZ |
| `mr:1114-nicolaus-tavelic-et-socii` | Jerusalem (Q1218) | IL | PS |
| `mr:1115-rochus-gonzalez-et-alphonsus-rodriguez` | Caibaté (Q742521) | PY | BR |
| `mr:1119-abdias-propheta` | no opening place | IL | PS |
| `mr:1121-praesentatio-beatae-mariae-virginis` | no opening place | IL | PS |
| `mr:1122-ananias-arbelorum` | Arbela (Q56324805) | IR | IQ |
| `mr:1201-clementina-nengapeta-anuarite` | Isiro (Q899873) | CG | CD |
| `mr:1204-ioannes-damascenus` | no opening place | IL | PS |
| `mr:1205-sabas-hierosolymorum` | Holy Lavra of Saint Sabbas (Q1059946) | IL | PS |
| `mr:1217-modestus-hierosolymorum` | Jerusalem (Q1218) | IL | PS |
| `mr:1219-maria-eva-de-providentia-et-maria-martha-de-iesu` | Slonim (Q863576) | PL | BY |
| `mr:1225-nativitas-domini` | no opening place | IL | PS |
| `mr:1226-stephanus-hierosolymorum` | no opening place | IL | PS |
| `mr:1229-david-rex-et-propheta` | no opening place | IL | PS |

### Every place named, with its role (October 2026)

The goal is to record every place a eulogy names, not only its opening place, and to
mark each one in the Latin and Italian texts. So far the records hold the opening places
and a few hand-curated body places; the rest are to come through the review below, and
the places report lists, as candidates, places the gazetteer knows that are named but
not yet recorded. The decisions:

- **A role belongs to one eulogy's place item, never to the place.** The gazetteer
  says what a place is (Wikidata item, label, country); `places` says what it means in
  that eulogy. One town can be a `foundation` in one eulogy, a `death` in another and a
  `ministry` in a third.
- **Fine-grained roles first**; merging roles later is a mechanical change.
- **A role names its person** (`person`, and `n` for a repeated name, as
  `data/persons.json` has them) when the eulogy commemorates several persons and the
  role is one person's; it is omitted for the whole group or the only subject.
- **The model proposes, a script checks, a person decides.** Body places are proposed
  by a model reading the texts, checked by `scripts/body_places.py` with the rules
  below, and reviewed in martyrology-frontend (op `add_place`); only accepted items
  enter `data/places_curated.json`.
- **The registry's `country` stays with the opening place**; body places never change
  it.

| Role | Covers |
| --- | --- |
| `death` | death or martyrdom (the opening place of a `dies_natalis`; a body place when it is elsewhere) |
| `burial` | burial |
| `translation` | where relics were moved |
| `dedication` | the church dedicated |
| `cult` | where venerated |
| `birth` | birth or origin |
| `education` | upbringing, studies |
| `religious_life` | a monastery or house entered, professed or lived in |
| `ministry` | a see, parish, office or mission field |
| `foundation` | something founded there |
| `exile` | exile, deportation, imprisonment |
| `journey` | pilgrimage, travel, passing through |
| `mention` | a place named for another reason: an event, a council, another person's see or title |

A body place quotes the place designation only, verbatim (`la` at most 12 words, `it`
at most 20), without its cue word (*Núrsiæ in Umbria*, not *…natus*); an adjectival
see is quoted as the adjective. When the phrase is printed more than once,
`occurrence` (Latin) or `occurrence_it` (Italian) says which printing. An item may
not overlap the opening place's printing, and no two items of a eulogy repeat the same
place, printing, role and person; a place with two roles has two items. A place
mention in `data/mentions.json` lists in `roles` every item on its printed span. The
places report lists, as candidates, places the gazetteer knows that a eulogy names
where no item records them.

**A place inside a person's name** (curator, 2026-12-21, from the overlaps review). A place printed inside a
name (*Antóniæ de Floréntia*, *Secúndus Abulæ*, *Urbánus Girbitánus*) is a place mention, and marked inside the
person's mark, when it names a real tie between the person and the place: birth or the family's origin,
upbringing, a religious house, a see or ministry, death. A name that only resembles a place, a surname or an
estate with no tie to the person in the sources, gets no place mention: marking it could assert what is not
so. The 53 marks inside names in both editions (October 2026 review) were checked one by one; each names a real
tie, and two roles were corrected: Horta is the friary where Salvator Grionesos lived (`religious_life`); he was
born at Santa Coloma de Farners. The sees of the nine bishops exiled with Papinianus and Mansuetus (28 November)
are their own sees, commemorated with them (`ministry`, not `mention`), and so are Vita and Urusi, the sees of
Papinianus and Mansuetus (2026-12-23). Urusi (probably Henchir Soudga, disputed) and Theudalis (probably Henchir Aouan, near Mateur)
now have Wikidata items, made after Pleiades; Vita and Mdila stay without an item, since neither site is identified.
The same holds for a Marian title that names its place (curator, 2026-12-22): the title's mark covers the whole title, *Beátæ Maríæ Vírginis de Monte Carmélo* (13 May: *…de Fatima*), with the place inside it, in Latin and Italian. A mark may not cross another, so Fátima's place is now the name alone, *Fatima* (Q191133), no longer the phrase *Fatima in Lusitánia*.

## Post-2004 official variations

The Dicastery's page for the Martyrologium Romanum
(cultodivino.va → pubblicazioni → libri liturgici → aliæ) lists a single official act
issued after the editio typica altera 2004:

> Congregatio de Cultu Divino et Disciplina Sacramentorum, Decretum *Postquam Summus
> Pontifex*, Variationes. XXI octobris 2021 (Prot. N. 394/21) in Notitiae 57 (2021), 222.

Inspection of the published text (Notitiae 57, p. 222) shows the Variationes touch only
the **Praenotanda**, not the elogia:

- **V. De Propriis Martyrologii, n. 38** — dioceses, nations and religious families may
  prepare a *Proprium Martyrologii seu Appendix Martyrologii* for their proper Saints and
  Blesseds (absent from the Martyrologium Romanum, or celebrated on a different day, at a
  different grade, or with a somewhat amplified elogium), to be transmitted to the
  Dicastery for review and confirmation.
- **VI. De aptationibus quæ Conferentiis Episcoporum competunt, n. 41** — in Conference
  editions, elogia proper to the whole nation by concession of the Holy See are placed
  first after the elogia of General-Calendar celebrations and printed in the same type,
  while regional or diocesan elogia always go in a particular Appendix; Conference
  edition texts are approved ad normam iuris and submitted to the Apostolic See for
  confirmation (the same holding, mutatis mutandis, for religious families).

**Impact on the registry: none.** No elogium is added, removed, repositioned or
re-graded by the decree, so no canonical ID is affected; the editio typica altera 2004
remains the anchor. The decree is nonetheless relevant to the registry's future scope:
the *Propria Martyrologii / Appendix* framework it regulates is the natural home for a
committee decision on whether (and under what namespace) eulogies of diocesan, national
and religious-family propria should receive canonical IDs, parallel to how the CLEDR
treats proper liturgical calendars.

## Proper eulogies and owner namespaces (proposal)

Principle: **a proprium that amplifies, moves or re-grades the eulogy of a saint
already in the universal Martyrology does not create a new identity** — n. 38's
"diverso die celebrentur vel alio gradu celebrationis peragantur vel quorum elogium…
amplificare visum est" describes per-proprium *attributes* of the existing `mr:` ID,
exactly as entry number and asterisk are per-edition attributes. Only eulogies absent
from the universal Martyrology receive proper IDs, with an owner segment:

- `mr:MMDD-slug` — universal (editio typica); the existing 4,639 IDs, unchanged;
- `mr:<iso2>:MMDD-slug` — national proprium; the bare two-letter alphabetic segment is
  reserved for ISO 3166-1 alpha-2 codes (`mr:it:…`), consistent with the country codes
  already used in this registry;
- `mr:cecdr/<circumscription>:MMDD-slug` — diocesan or eparchial proprium, keyed by the
  [CECDR](https://github.com/CatholicOS/cecdr) canonical ID without its prefix
  (`mr:cecdr/us-boston:…`);
- `mr:ciclsaldr/<institute>:MMDD-slug` — religious-family proprium, keyed by the
  [CICLSALDR](https://github.com/CatholicOS/ciclsaldr) canonical ID without its prefix
  (`mr:ciclsaldr/ofm:…`), owned by an institute or by a family grouping
  (`mr:ciclsaldr/familia-franciscana:…`).

`MMDD` in a proper ID anchors to the proprium's own text as confirmed by the Dicastery
(the confirmation n. 38 requires guarantees a citable official act). Owner segments are
syntactically unambiguous: four digits = placement, two alphabetic letters = ISO
nation, `registry/key` = a CatholicOS registry key. All of this is a draft for
committee review, to be decided together with the namespace prefixes of the three
registries (`mr:` / `circ:` / `icl:`).

## Deprecated IDs from historical editions (draft)

The digitization of the public-domain **1749 (Benedict XIV) edition** in the
[martyrology-api](https://github.com/CatholicOS/martyrology-api) was mechanically
aligned against this registry (July 2026): of its 2,842 elogia (after merging OCR-split
continuation fragments), 1,495 matched a current ID on the same calendar day and 128 on
a different day (saints repositioned by the post-conciliar reform — e.g. Telesphorus
Jan 5 → Jan 2, Cosmas & Damian Sep 27 → Sep 26), using name-stem and text-similarity
evidence with per-match method and score recorded in the edition's `alignment.json`.

The remaining **1,219 elogia with no identified counterpart in the editio altera 2004
received coined canonical IDs with `deprecated: true`**, listed in
`data/deprecated_ids.json` and merged into the registry. A subsequent alignment of
the public-domain **1914 unofficial English edition** coined a further **225**
deprecated IDs (`attested_in: martyrologium_romanum_1914_en_unofficial`). The
**1630 (Urban VIII) edition**, Baronius's annotated Vatican printing, was then
transcribed from a two-pass proofread TEI (October 2026) and aligned Latin-to-Latin
against the IDs of each day (its 1749 and 2004 texts, or the subject name for IDs
attested only in the 1914 English; an ID's name must be in the text): of its 2,812
elogia, 2,770 matched an ID of the same day and 42 were settled by reviewed overrides —
spelling variants and other names of the same subject the name check rejects (the 1630
*Lucinius* of Angers under the 1914-attested `mr:0213-licinius`, now linked to
`mr:1101-licinius-andegavi`; *Peregrinus* under `mr:0613-cetheus-peregrinus`, *Dominica* under
`mr:0706-cyriaca-nicomediae`, *Margarita* under `mr:0720-marina-antiochiae`). **6 of these IDs are new
deprecated IDs** (`attested_in: martyrologium_romanum_1630`): eulogies that 1630 prints
on another day than any other edition (`mr:0105-domnio`, `mr:0714-henricus`,
`mr:0816-hyacinthus`, `mr:0820-stephanus`, `mr:0824-vigilia-bartholomaei-apostoli`,
`mr:0825-bartholomaeus-apostolus`), each with its twins' slug and linked by `same_eulogy`.
After later corrections (#25, #44, #45, #47, #49, #51, #52, #56) the registry holds **6,256** entries (`entry_count` =
`current_count` + `deprecated_count`) — **4,640 current + 1,616 deprecated**. Their `MMDD` anchors the placement in the
edition named by `attested_in`. The Latin subject for every ID (current and
deprecated) lives in `i18n/la.json`, the single source of truth for subjects;
each deprecated entry additionally carries a `country` (ISO 3166-1 alpha-2 of the
modern country of the elogium's place, or `null`), inferred from its elogium as
for current entries.

Coined slugs follow the registry's own rules: **nominative lemma** of the first-named
subject (genitives converted via an empirical genitive→nominative dictionary mined
from the 4,639 current slugs paired with their 2004 Latin texts, plus declension
rules: mr:0101-martina, mr:0101-bonfilius, mr:0101-concordius), no honorifics;
feast-type entries take the feast phrase (mr:0101-circumcisio-domini; octaves and
vigils follow the manual-override convention, honorific-free since #51/#56,
octava-stephani-protomartyris, like conversio-pauli-apostoli); **genuinely anonymous** groups follow rule 8, number +
class + place (mr:0101-triginta-milites-romae, mr:1103-martyres-caesaraugustae for the
"innumerable Martyrs" of Saragossa). Continuation fragments that the OCR split
mid-elogium are merged before alignment, so every ID corresponds to a real elogium.

**Group eulogies — first-named subject (July 2026 correction).** An early coining pass
mis-slugged multi-martyr eulogies with the *place* name (e.g. `mr:0103-martyres-cilicia`
for what is actually "Zosimus and Athanasius"), because the extractor stopped at the
intervening genitive class-word (*Martyrum*, *fratrum*) before reaching the names. These
were rebuilt to the registry's own convention — the first-named subject in nominative
lemma, with `-et-<second>` for a named pair and `-et-socii` for three or more
(`mr:0103-zosimus-et-athanasius`, `mr:0102-argeus-et-socii`). Of the 271 affected
entries, **17 already existed as current 2004 IDs** (the same saints, sometimes shifted
a few days by the reform) and were de-coined to those IDs; **233 became correctly-slugged
deprecations**; **21 are genuinely anonymous** ("plurimorum … Martyrum", numbered legions)
and keep a `martyres-<place>` slug. Two non-martyr entries swept in by the buggy lead
token were also corrected: the Christmas Proclamation (mis-slugged `martyres-anno`) was
consolidated under `mr:1225-nativitas-domini`, and St Sacerdos of Limoges under
`mr:0504-sacerdos` / `mr:0912-sacerdos`.

**Caveats**: both the alignment and the deprecated status are mechanical drafts. Some
"deprecated" entries may still have a 2004 counterpart the matcher missed (heavily
rewritten texts); some cross-day matches may be wrong; rare 3rd-declension lemmas may be
imperfect. The committee review path is: confirm high-score matches, adjudicate the
low-score band, and re-classify any remaining false deprecations as merges into current IDs.

## Eulogy subjects (i18n)

Every canonical ID carries a **subject** — the saint, blessed or celebration the
eulogy is directed to, in nominative display form — stored per language in
[`i18n/`](../i18n/) (generated by `scripts/extract_subjects.py`). All locale files carry the identical complete key set (all 6,256 IDs), with empty
strings for untranslated subjects. The Latin file is fully filled (honorific from the
sanctity marker of the 2004 text, suppressed for feasts, pluralized for pairs and
groups; name from the slug; deprecated IDs from their historical-edition extraction).
The Italian (4,825 filled) and English (6,158 filled) files are partial extractions
from the 2004-edition texts (English also drawing deprecated subjects from the aligned
1914 edition), kept only when verified against the slug, and await translator
completion. Subject and slug are
tightly coupled and edition-independent.

**Complete vernacular subjects (October 2026, #61).** Many English and Italian subjects had kept only the bare name
("Saint Paul" for Paul of the Cross, "Saint Gregory" for Gregory of Nyssa, "Saint Peter" for the Chair of Peter).
In a reviewed pass, 415 labels were completed with what tells the subject apart: a byname or place ("Saint Gregory of
Nyssa"), a papal ordinal ("Saint Pius V"), a feast's own name ("The Chair of Saint Peter the Apostle"), and the
epithets the IDs now carry ("Saint Amos the Prophet", "Saint Thomas the Apostle", "Saint Mark the Evangelist"; in
Italian "Sant’Amos Profeta"). English labels use the conventional English names of the prophets (Hosea, Haggai, not
Osee, Aggaeus). Two curator notes record where the unofficial English text errs: "the Youth" for Theophilus the
Younger, and "Leo III the Isaurian" for Leo VI in the eulogy of Anthony Cauleas.

**Italian subject labels (October 2026, #75).** 537 Italian labels are corrected. Every `-et-socii` eulogy now
follows the Latin "Sancti N. et socii": plural honorific, the first-named subject, "e compagni" ("e compagne" for
women), with no count ("e dodici compagni") and no second name ("Santi Caritone e compagni"); 181 of the 297 labels
change, 166 of which had lost the "e compagni". A descriptor before a name is dropped ("Santi martiri Vittorino" -> "Santi Vittorino"),
except in anonymous groups ("Santi martiri Scillitani"). Names cut at a particle are completed ("San Luigi Maria
Grignion de Montfort", not "… Grignion de"), as are surnames the slug carries ("Beata Maria Teresa Fasce"), but a
religious-name label does not gain the surname the slug leaves out (rule of one name form). The CEI prints a stress
mark on the names it Italianizes (Argéo, Teógene, Sant’Ágabo): it is not their spelling and is removed (Argeo);
final accents (Gesù, Natività) and the accents of names left untranslated (García, Brébeuf, Nguyễn), which the Latin
text prints the same way, are kept. Also corrected: 16 pair labels that had lost their second name ("Santi Cornelio
e Cipriano"), 16 Vietnamese names garbled in an earlier copy of the CEI text ("Nguyñên" -> "Nguyễn"), and 9 labels
taken from the wrong words (mr:0302-agnes-pragae "Santa Chiara nel monastero da lei" -> "Sant’Agnese"). `extract_subjects.py`
now runs a name on through surname particles, skips a bracketed baptismal name and a leading descriptor, and
normalizes each Italian label with `it_label`.

**Review of the Italian and English subjects (October 2026, #31).** The extraction
had taken the first saint named anywhere in the text when it fell within its first 60
characters, which is usually a saint in the opening place, a church or an order ("San
Paolo sulla via Ostiense", "Saint Augustine" from "Order of Saint Augustine"). It also
missed the elided "sant’Eutizio" and let lowercase words pass as names ("una santa
vita"). Three detectors (the mention aligned with the Latin subject, the first mention
after the opening place, and honorifics that contradict the text) flagged 346 IDs;
each was read against its 2004 text, and 180 subjects were corrected (99 Italian, 81
English, after settling a few conventions): e.g. mr:0628-irenaeus-lugdunensis "San Girolamo" ->
"Sant’Ireneo", mr:0724-bor-et-gleb "Saint Sigolena" -> "Saints Boris and Gleb". Each
language follows its own edition's honorific; names are as printed, nominative, without
titles; groups take "e compagni/e compagne" and "and companions"; English feasts keep
their leading "The". `extract_subjects.py` now prefers the mention that names the slug,
then the one aligned with the Latin subject, skips Italian honorifics capitalized
mid-text, and no longer has the 60-character escape; on the reviewed IDs it gets the
right person for 294 Italian and 277 English subjects (163 and 203 before). A full
rerun still overwrites curated values, so its output is diffed, not committed as is.

## Known caveats for the committee

- Rare genitives with no safe rule remain in genitive form (single-occurrence Greek
  and Germanic names); they are still unique and stable, but not always nominative.
- Surname/epithet ambiguity for tokens in -i is resolved by corpus frequency; a
  1-in-corpus Latin epithet may remain unconverted while surnames are protected.
- The namespace prefix `mr:` and the anchor-edition choice are placeholders for
  committee decision; changing either is a mechanical rewrite.

## Shared slugs across days (January 2027)

A slug two different saints shared on different days gains a disambiguator, as rule 9
does within a day: the place of death (or the see) in the locative/genitive, as the lead
prints it, or an epithet where both died in the same place. A group of three or more keeps
`-et-socii`, the place coming before it, unless another group of the same name and place has it: then
the companions' names (rule 5's exception, 2027-01-02). The deprecated twins follow. The same saint on
several days keeps one slug (the lint's same-subject rule); only the Faustus of Córdoba gains his city.
Curator's decision, 2027-01-01. The two Faustus eulogies of Alexandria, first left alike as one Faustus,
are two groups: mr:0908-faustus-et-socii became mr:0908-faustus-dius-et-ammonius (and its 1749 twin
mr:1126-faustus-et-socii, mr:1126-faustus-dius-et-ammonius), while the one Faustus of both keeps one
person item (the 1003 eulogy has him martyred later under Diocletian). 0908's subject names all three
(«Santi Fausto, Dio e Ammonio»), so the same-subject rule no longer binds the two (curator, 2027-01-02).

| Old ID | New ID |
|---|---|
| mr:0102-ioannes-bonus | mr:0102-ioannes-bonus-mediolani |
| mr:0107-iosephus-tuan | mr:0107-iosephus-tuan-agricola |
| mr:0110-ioannes-bonus | mr:0110-ioannes-bonus-mediolani |
| mr:0114-felix-nolae | mr:0114-felix-nolae-presbyter |
| mr:0118-beatrix-estensis | mr:0118-beatrix-estensis-ferrariae |
| mr:0216-elias-et-socii | mr:0216-elias-caesareae-et-socii |
| mr:0227-maria-a-iesu | mr:0227-maria-a-iesu-deluil-martiny |
| mr:0313-macedonius-et-socii | mr:0313-macedonius-nicomediae-et-socii |
| mr:0325-quirinus-romae | mr:0325-quirinus-romae-pontiani |
| mr:0417-elias-et-socii | mr:0417-elias-cordubae-et-socii |
| mr:0428-eusebius-et-socii | mr:0428-eusebius-nicomediae-et-socii |
| mr:0430-iosephus-tuan | mr:0430-iosephus-tuan-presbyter |
| mr:0430-quirinus-romae | mr:0430-quirinus-romae-tribunus |
| mr:0510-beatrix-estensis | mr:0510-beatrix-estensis-patavii |
| mr:0515-petrus-et-socii | mr:0515-petrus-lampsaci-et-socii |
| mr:0607-petrus-et-socii | mr:0607-petrus-cordubae-et-socii |
| mr:0613-gerardus-claravallensis | mr:0613-gerardus-claravallensis-monachus |
| mr:0709-maria-a-iesu-crucifixo | mr:0709-maria-petkovic |
| mr:0719-macedonius-et-socii | mr:0719-macedonius-meri-et-socii |
| mr:0815-straton-et-socii | mr:0815-straton-nicomediae-et-socii |
| mr:0817-straton-et-socii | mr:0817-straton-nicomediae-et-socii |
| mr:0819-andreas-et-socii | mr:0819-andreas-ciliciae-et-socii |
| mr:0823-claudius-et-socii | mr:0823-claudius-aegearum-et-socii |
| mr:0825-eusebius-et-socii | mr:0825-eusebius-romae-et-socii |
| mr:0912-macedonius-et-socii | mr:0912-macedonius-meri-et-socii |
| mr:0913-maria-a-iesu | mr:0913-maria-a-iesu-lopez-de-rivas |
| mr:0915-straton-et-socii | mr:0915-straton-tomorum-et-socii |
| mr:0921-eusebius-et-socii | mr:0921-eusebius-gazae-et-socii |
| mr:0923-andreas-et-socii | mr:0923-andreas-africae-et-socii |
| mr:1013-faustus-et-socii | mr:1013-faustus-cordubae-et-socii |
| mr:1016-gerardus-claravallensis | mr:1016-gerardus-claravallensis-abbas |
| mr:1023-ioannes-bonus | mr:1023-ioannes-bonus-mantuae |
| mr:1030-claudius-et-socii | mr:1030-claudius-legionis-et-socii |
| mr:1115-felix-nolae | mr:1115-felix-nolae-episcopus |
| mr:1123-ioannes-bonus | mr:1123-ioannes-bonus-mantuae |

mr:0709-maria-a-iesu-crucifixo (CEI only) is named by her secular name, as the rule for a consecrated person gives: mr:0709-maria-petkovic.

mr:1223-maria-margarita is renamed mr:1223-maria-margarita-d-youville: «Maria Margarita» alone names no one, and the print gives her surname after a particle with no parenthesis («Maríæ Margarítæ d’Youville»), kept in the slug as in mr:0222-aemilia-d-oultremont. Her person is curated with the whole name (`data/persons_curated.json`), so its ID is …/maria-margarita-d-youville. Curator's decision, 2027-01-01.

**Paulina Visintainer.** mr:0709-paulina-a-corde-iesu-agonizante became mr:0709-paulina-visintainer: she is
known as Paulina (Madre Paulina) Visintainer, not by the whole religious name nor by her secular name Amabile,
so the slug takes the religious name with the surname, a form of its own beside the rule for consecrated
persons. Her person is curated with the whole name as printed, the surname after her secular name in
parentheses («Paulínæ a Corde Iesu Agonizánte (Amábilis) Visintainer»), as d’Youville's is
(`data/persons_curated.json`), so her marks and Latin label carry the surname and her person ID is
…/paulina-a-corde-iesu-agonizante-visintainer (Q289346); «Amabilis Visintainer», «Paulina Visintainer» and
«Paulina a Corde Iesu Agonizante» are its variants. The nine others printed the same way (religious name,
secular name in parentheses, surname: «Pii de Pietrelcína (Francísci) Forgione») keep the religious name, the
surname going with the secular name («Franciscus Forgione»), since none is known by the two together
(curator, 2027-01-02).

**1749 eulogies that shared a current slug (January 2027).** A 1630/1749 eulogy whose slug a current eulogy
also carries, with nothing linking the two, was read against it (curator's decision, 2027-01-02). Different
martyrs gain a slug of their own (the place, as `macedonius-nicomediae-et-socii`, or the companions' names where
the place does not tell them apart, or the persecution); another commemoration of the same saint names the event,
as `translatio-` and `inventio-` do:

| Old ID | New ID | Why |
|---|---|---|
| mr:0209-alexander-et-socii | mr:0209-alexander-romae-et-socii | Rome: Alexander and 38 others |
| mr:0227-alexander-et-socii | mr:0227-alexander-abundius-antigonus-et-fortunatus | Rome: Alexander, Abundius, Antigonus, Fortunatus |
| mr:1022-alexander-et-socii | mr:1022-alexander-et-heraclius | Alexander bishop, Heraclius soldier and companions |
| mr:0901-ammon-et-socii | mr:0901-ammon-heracleae-et-socii | Heraclea: the deacon Ammon and forty virgins under Licinius |
| mr:0908-ammon-et-socii | mr:0908-ammon-theophilus-et-neoterius | Alexandria: Ammon, Theophilus, Neoterius and 22 others |
| mr:0111-anastasius-et-socii | mr:0111-anastasius-soractis-et-socii | Suppentonia by Mount Soracte: the monk and companions |
| mr:0511-anastasius-et-socii | mr:0511-anastasius-camerini-et-socii | Camerino under Decius |
| mr:1011-anastasius-et-socii | mr:1011-anastasius-placidus-et-genesius | the priest Anastasius, Placidus, Genesius |
| mr:0810-bassa-et-socii | mr:0810-bassa-paula-et-agathonica | Carthage: three virgins |
| mr:0407-cyriacus-et-socii | mr:0407-cyriacus-nicomediae-et-socii | Nicomedia: Cyriacus and ten others |
| mr:1219-cyriacus-et-socii | mr:1219-cyriacus-et-paulillus | Nicomedia again: Cyriacus, Paulillus, Secundus and others |
| mr:0208-dionysius-et-socii | mr:0208-dionysius-aemilianus-et-sebastianus | Lesser Armenia |
| mr:0128-leonides-et-socii | mr:0128-leonides-thebaidis-et-socii | the Thebaid under Diocletian |
| mr:0801-leontius-et-socii | mr:0801-leontius-pergae-et-socii | Perge: Leontius, Attius, Alexander and six farmers |
| mr:1224-lucianus-et-socii | mr:1224-lucianus-tripoli-et-socii | Tripoli in Phoenicia |
| mr:0211-lucius-et-socii | mr:0211-lucius-hadrianopoli-et-socii | Adrianople: the bishop Lucius under Constantius |
| mr:0218-lucius-et-socii | mr:0218-lucius-africae-et-socii | Africa: Lucius, Silvanus, Rutulus and others |
| mr:0302-lucius-et-socii | mr:0302-lucius-absalon-et-lorgius | Caesarea in Cappadocia |
| mr:1201-lucius-et-socii | mr:1201-lucius-rogatus-cassianus-et-candida | Rome |
| mr:0106-martyres-africae | mr:0106-martyres-africae-sub-severo | burned at the stake under Severus; the current 1206 died under the Vandals |
| mr:0218-maximus-et-socii | mr:0218-maximus-ostiae-et-socii | Ostia: Maximus, Claudius, Praepedigna and her sons |
| mr:0511-maximus-et-socii | mr:0511-maximus-bassus-et-fabius | Rome, via Salaria |
| mr:0915-maximus-et-socii | mr:0915-maximus-hadrianopoli-et-socii | Adrianople: Maximus, Theodore, Asclepiodotus |
| mr:0104-priscus-et-socii | mr:0104-priscus-romae-et-socii | Rome under Julian: Priscus, Priscillian, Benedicta |
| mr:1001-priscus-et-socii | mr:1001-priscus-tomis-et-socii | Tomis: Priscus, Crescens, Evagrius |
| mr:0214-proculus-et-socii | mr:0214-proculus-interamnae-et-socii | Terni, at St Valentine's tomb |
| mr:1115-secundus-et-socii | mr:1115-secundus-fidentianus-et-varicus | Africa |
| mr:0826-simplicius-et-socii | mr:0826-simplicius-constantius-et-victorianus | the Marsi: a father and two sons |
| mr:0904-theodorus-et-socii | mr:0904-theodorus-oceanus-ammianus-et-iulianus | under Maximian |
| mr:0920-theodorus-et-socii | mr:0920-theodorus-et-philippa | Perge: Theodore and his mother Philippa |
| mr:0331-theodulus-et-socii | mr:0331-theodulus-africae-et-socii | Africa: Theodulus, Anesius, Felix, Cornelia |
| mr:0420-victor-et-socii | mr:0420-victor-nicomediae-et-socii | Nicomedia: converted by St George's passion |
| mr:0724-victor-et-socii | mr:0724-victor-emeritae-et-socii | Merida: the soldier and his brothers |
| mr:1017-victor-et-socii | mr:1017-victor-alexander-et-marianus | the three |
| mr:0122-vincentius-et-socii | mr:0122-vincentius-ebroduni-et-socii | Embrun: Vincent, Orontius, Victor |
| mr:0624-faustus-et-socii | mr:0624-faustus-romae-et-socii | Rome: Faustus and 23 others |
| mr:0906-faustus-et-socii | mr:0906-faustus-et-macarius | Alexandria under Decius: Faustus, Macarius and ten |
| mr:0614-basilius-magnus | mr:0614-ordinatio-basilii-magni | his episcopal ordination; his natalis is 1 January |
| mr:0118-cathedra-petri-apostoli | mr:0118-cathedra-petri-romae | the Chair at Rome; 2004 keeps one Chair, 22 February |
| mr:0506-ioannes-apostolus-et-evangelista | mr:0506-ioannes-ante-portam-latinam | St John before the Latin Gate |
| mr:0510-nazarius-et-celsus | mr:0510-inventio-nazarii-et-celsi | the finding of the bodies by Ambrose |

The same eulogy moved to another day is linked as `same_eulogy` in `data/deprecated_ids.json` and keeps its slug:
agabus-propheta 0213→0408, amos-propheta 0331→0615, ezechiel-propheta 0410→0723, malachias-propheta 0114→1218,
diodorus-et-rhodopianus 0503→0430, felix-et-fortunatus 0611→0514, ioannes-et-iacobus 1101→1023,
iulianus-et-basilissa 0109→0106, liberatus-et-socii 0817→0702, marana-et-cyra 0803→0228, papias-et-socii 0226→0204,
quadratus-athenarum 0526→0921, victorinus-et-socii 0225→0131, maximus-et-socii 0413→0428 (Dorostorum),
faustus-dius-et-ammonius 1126→0908 (Faustus, Dius and Ammonius under Diocletian), and, as probable, ioannes-et-festus
1221→0624 (1749 «In Tuscia», 2004 Rome). mr:0509-gregorius-nazianzenus keeps its link to the 2 January memorial.

**Martyrs of Alexandria, by their persecution.** Several martyrs and groups of Alexandria shared a slug though they are
different subjects; as all died at Alexandria, the disambiguator names the persecution as the lead prints it
(curator's decision, 2027-01-01):

| Old ID | New ID | Why |
|---|---|---|
| mr:0220-serapion-alexandriae | mr:0220-serapion-alexandriae-sub-decio | under Decius, c. 249 (Dionysius of Alexandria in Eusebius, HE 6.41); Q3955785 |
| mr:0713-serapion-alexandriae | mr:0713-serapion-alexandriae-sub-severo | burned under Septimius Severus and the prefect Aquila (206-211); it had been linked to Q3955785, and Q143558317 was created for him |
| mr:1114-serapion-alexandriae | mr:1114-serapion-alexandriae-sub-decio | the 1630/1749 eulogy of mr:0220 («sub Decio Principe»), now linked as `same_eulogy` |
| mr:0209-plurimi-martyres-alexandriae | mr:0209-plurimi-martyres-alexandriae-ab-arianis | killed by the Arians during the synaxis (356); the 2004 text names no emperor |
| mr:0128-martyres-alexandriae | mr:0128-plurimi-martyres-alexandriae-ab-arianis | its 1749 eulogy («a factione Syriani, Ducis Ariani»), now linked as `same_eulogy` |
| mr:0317-plurimi-martyres-alexandriae | mr:0317-plurimi-martyres-alexandriae-sub-theodosio | seized by the worshippers of Serapis under Theodosius |
| mr:0521-martyres-alexandriae | mr:0521-martyres-alexandriae-sub-constantio | killed at Pentecost under Constantius by the Arian bishop George |
| mr:0810-martyres-alexandriae | mr:0810-martyres-alexandriae-sub-valeriano | under Valerian and the prefect Aemilianus |
| mr:1030-martyres-alexandriae | mr:1030-martyres-alexandriae-sub-decio | 1749 only: thirteen martyrs with Julian, Eunus and Macarius under Decius |

mr:0321-martyres-alexandrini (Good Friday, under Constantius and Philagrius) and
mr:0228-presbyteri-diaconi-plurimi-alexandriae (the plague under Gallienus) keep their slugs, which no other eulogy shares.
The 1749 mr:0513-martyres-alexandriae (killed by the Arians in the church of Theonas) keeps its ID: whether it is the
attack of 356 again (mr:0209) or another commemoration is open.
