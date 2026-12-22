# Dating Ur III tablets from their wording and the people in them

A model for administrative tablets of the Third Dynasty of Ur, years 2075 to 2005 BCE (middle chronology, Shulgi 20 to Ibbi-Suen 24). It learns from 47,570 texts that have one exact year in CDLI's public data of October 2021, and dates tablets whose year is not in the catalogue. Every line with a year name, or that looks like one, is removed before the model sees a text.

## Locked test

The rules were written before any model was trained (`RULES.md`; later additions are marked there with their time). One fifth of the publication volumes was locked and opened once. The whole volume of a tablet is hidden while it is dated. Texts that nearly repeat a known text are left out of the main result.

| 12,243 tablets, 234 volumes | Median error | Mean error | Within 2 years |
| --- | --- | --- | --- |
| This model | 2 years | 3.6 years | 61% |
| This model, without the tablet's place | 2 years | 3.9 years | 56% |
| Strong opponent: blend of four standard methods, added later | 2 years | 3.6 years | 61% |
| Well-tuned linear text classifier, added later | 2 years | 3.9 years | 57% |
| Ordinary text classifier, poorly tuned | 3 years | 4.9 years | 44% |
| Typical year of the place | 5 years | 6.9 years | 26% |

**Correction, 22 December 2026.** This page first said that the model's mean error is 27% below that of an ordinary text classifier. That classifier was poorly tuned. We then built stronger opponents on the development volumes and ran them on these tablets after the test had been opened, so this comparison is not a clean test. Against a well-tuned linear classifier our mean error is 8% lower (95% interval 4 to 14%). Against a blend of four standard methods (two linear classifiers, nearest dated texts and a small transformer) it is a tie: 3.573 against 3.583 years, with a gain of 0.01 (95% interval -0.13 to 0.18). The blend is our own, not a published system.

ProsopyEstimation (Klein, Romach and Gordin 2026, code unchanged) does not date every tablet, so it is compared on the tablets both methods date:

| Same tablets | This model, mean error | ProsopyEstimation, mean error | Ratio (95% interval) |
| --- | --- | --- | --- |
| ProsopyEstimation with names only, 11,320 tablets | 3.4 years | 7.7 years | 0.45 (0.37 to 0.53) |
| ProsopyEstimation with names within one place, 12,014 tablets | 3.5 years | 6.4 years | 0.55 (0.50 to 0.59) |

The range meant to hold the true year 80% of the time held it 81% of the time, and the 95% range 97%.

**Five conditions were set in advance. Three held. One held only against a poorly tuned opponent, so we no longer count it as met. One is undecided.**

1. At most half the mean error of ProsopyEstimation with names only: held. The interval of the ratio reaches 0.53.
2. At least 20% below the ordinary classifier: **not met** against a well-tuned one (8%). It held only against the poorly tuned one used in the test (27%).
3. At least half of all tablets within two years: held (61%).
4. The 80% range holds 75 to 85%: held.
5. The same on tablets that had no year in 2021 and have one on CDLI now: **undecided**. There are only 20 such tablets, and the rule asked for 50. The set of five is therefore not complete.

**A further test on new tablets**, added to the rules before any of these dates was read: 4,785 tablets whose text CDLI added after October 2021. Estimates were saved first (`results/estimates_fixed_before_reading.txt`). Other tablets of the same collections could be known to the model here. Median error 2 years, mean 3.4, 60% within 2 years, and the 80% range held 81%. The poorly tuned classifier has a mean of 4.3. The stronger opponents were not run on these tablets. On the 4,338 tablets that ProsopyEstimation dates from names, the means are 3.3 and 6.8.

**A small check added later:** 40 tablets without a year in the catalogue still have a readable year name. The saved estimates have a median error of 2 years and a mean of 3.3 (`results/yn_score.txt`). We read these year names ourselves.

**A check against another catalogue, which failed.** After the list below was first published, estimates for tablets without an exact year in CDLI were compared with the years in BDTNS (Database of Neo-Sumerian Texts, M. Molina, CSIC). The rules and the estimates were fixed first. 52 tablets had an exact year there and no trace of a year name in our copy of the text.

| 52 tablets | This model | Typical year of the place | Ordinary classifier (poorly tuned) |
| --- | --- | --- | --- |
| Median error | 4 years | 7.5 years | 6 years |
| Mean error | 9.5 years | 10.2 years | 8.8 years |
| Within 2 years | 38% | 25% | 35% |

- The gain over the typical year of the place is not significant, fewer than half are within two years, and the 80% range held only 60%. All three conditions of this test were missed.
- With three more tablets from other published work, grades A and B did well: 14 of 16 within 2 years, mean error 1.1. Grades C and D did not: 7 of 39 within 2 years, mean error 12.6, no better than the typical year of the place.
- The sample is small, and these are tablets on which two catalogues differ, so they are not a random draw.
- The good results above are for tablets that have a date. They do not carry over to undated tablets in general.

## Limits

- ProsopyEstimation was made for people identified by specialists. Here it gets raw names, so this is not its best case. Our model also uses wording.
- An earlier study of one archive, "Dating Tablets in the Garshana Corpus" (Hearne et al., FLAIRS 2017), reports 51 to 61% accuracy for classifiers that use personal names, and 73 to 84% when place names are added. It does not say outright that the unit is the exact year, or whether the lines with the date were removed. In our copy of the setting, on CDLI's texts and not on their annotated corpus, adding place names gives a rise of that size (to 71 to 77%) only when the places come from the date lines, because year names mention places. Without the date lines the result stays at 42 to 53%. A leak of the date into their features is therefore likely, but not proven. With date lines removed, our model gets 55% of the tablets in exactly the right year and 81% within one year (`results/garshana.txt`), and an ordinary support vector machine gets 57% in exactly the right year. We do not claim to be better than that study.
- Nearly all tests use tablets that do have a date. Tablets without one may be harder.
- The model assumes a date between 2075 and 2005 BCE.
- Girsu is the weakest large site (mean error 5.0 years). Drehem is the best (1.7).
- No specialist has reviewed the estimates.
- The locked and new tablets have now been used. An improved model needs a new test.

## Estimates

`results/undated_tablets.csv` lists 2,221 tablets, tags, bullae and envelopes with grade A or B, a text on CDLI and no exact year in its catalogue on 22 December 2026. The first version also listed 10,412 with grades C and D. They were removed after the failed check. This does not mean that nobody has dated them: some may be dated in print. The grade comes from the probability the model gives to the two years on each side of its estimate. The shares are from dated tablets, near repeats left out:

| Grade | Probability | Tablets listed | Locked test, within 2 years | New tablets, within 2 years |
| --- | --- | --- | --- | --- |
| A | 80% or more | 364 | 98% | 99% |
| B | 60 to 80% | 1,857 | 91% | 89% |

**Food lists for travellers ("messenger texts"): the grade can be wrong without showing it.** 650 of the 2,221 tablets are of this kind: 498 from Umma and 152 from Girsu (lists with "id-gur2" oil jars). On dated lists, with their own volume hidden, grades A and B are right within two years for 95% at Umma (1,320 tablets). For the Girsu type only 9 dated tablets could be checked; all 9 were right, which is too few to rely on.

This accuracy holds only if the undated lists come from years that also have dated lists. We do not know that they do. As a test, all dated Umma lists of one year were hidden from a simpler model than the one used here. With 2040 BCE hidden, 283 of its 307 lists still got grade A or B, and grade A was right within two years for only 12%. For 2039 it was 11%, for 2036 58%, for 2034 99%. So neither the grade nor anything else we tried shows when the true year is one without dated lists. Hardly any dated Umma lists are known from before 2040, and only one from 2038 and 2037 together. 438 of the 498 Umma tablets are placed in 2040 or 2039. Treat these years as a suggestion, not as a date.

`broken_mu_line` marks 171 tablets with a broken line that may have held a year name.

`results/possible_year_name_on_tablet.csv` lists 464 more tablets with a line that looks like a year name, whole or in part. Read that line first, and ignore estimates there with grade C or D. Some of these lines are not year names.

`results/locked_test.csv` and `results/new_tablets_test.csv` give the true year and every method's estimate for each tablet.

## Code

The scripts are the ones used, with local paths shortened. They run in this order: `load`, `prep`, `split`, `feat`, `pipe rows|nets`, `join`, `compare`, `pipe_lock rows|nets`, `lockrun`, `judge`; then `download.js`, `fresh`, `final build|rows|nets|join`, `judgefresh base|near|score`, `yearname`, `yntable`, `traces`, `undated`. Arguments are described at the top of each script. They were not rerun end to end after the paths were changed.

They need numpy, scipy, scikit-learn, pandas and torch. `cdli_2021/` must hold `cat.csv` and `cdliatf_unblocked.atf` from CDLI's public data repository (github.com/cdli-gh/data, October 2021). `ProsopyEstimation/` must hold a copy of that project. Neither is included here.
