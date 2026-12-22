# Dating undated Old Babylonian contracts from the people named in them and from their wording

Many Old Babylonian contracts have lost their date. Their witnesses and parties often appear in other contracts that do have one. This script uses those shared people, and the wording and spelling of the contract itself, to estimate when an undated contract was written.

**Also here: Ur III tablets.** `ur3/` holds a separate model for administrative tablets of the Ur III period, its locked test and estimates for 2,221 tablets. On 12,243 locked tablets that have a date the median error is 2 years. A check on undated tablets failed for the lower grades, which were removed. See `ur3/README.md`. The rest of this page is about Old Babylonian contracts.

## Results

**This is version 9.** It limits how much certainty a long list of names can add. The published dates move by one year at most. Each estimate has a reliability grade and a second, wider range.

The grade comes from the probability the model gives to the ten years on each side of its estimate (`chance_within_10_years`): A from 85%, B from 65%, C from 40%, D below that. Places with fewer than five dated texts always get D. The cut-offs have not changed since version 7, which introduced them.

**What version 9 changes.** Every shared name used to add certainty, without limit. A sheep record from Ur (YOS 5 1), tried with 44 names from a printed index, got grade A and was about 200 years off. Now names and father-son pairs beyond 25 add nothing more, and the same record gets grade D with a wide range that reaches its true date. No document in the published list had this problem. The longest one, CT 47 68, stays at grade B with a lower chance. In cross-validation the change in accuracy is not significant (mean error 13.4 years before, 13.5 after).

**What version 8 corrected.** In version 7, estimates with grade A missed by more than ten years more often when many people were shared, not less, typically by 20 to 27 years. People are active for decades, so all the evidence for a contract can be off together by part of a career. The model counted it as independent. Version 8 blurs each estimate over part of a career, by an amount learned from dated contracts that depends on the evidence.

Cross-validation on dated contracts, whole publication hidden (strict):

| Grade | Dated contracts | Median error | Mean error | Within 10 years | Off by more than 40 | Wide range holds |
| --- | --- | --- | --- | --- | --- | --- |
| A | 380 | 3 years | 5.1 years | 88% | 0.8% | 94% |
| B | 501 | 5 years | 9.9 years | 72% | 3.0% | 96% |
| C | 493 | 9 years | 14.3 years | 55% | 6.5% | 96% |
| D | 390 | 18 years | 25.1 years | 30% | 19.5% | 94% |

The same with other dated texts of the publication visible, which is closer to how undated documents are estimated:

| Grade | Dated contracts | Median error | Mean error | Within 10 years | Off by more than 40 | Wide range holds |
| --- | --- | --- | --- | --- | --- | --- |
| A | 830 | 2 years | 4.4 years | 90% | 0.7% | 93% |
| B | 410 | 6 years | 9.8 years | 70% | 2.7% | 95% |
| C | 303 | 8 years | 13.0 years | 61% | 5.6% | 95% |
| D | 222 | 16 years | 24.5 years | 34% | 18.0% | 95% |

- For version 8 against version 7, the wide range in grade A holds 94% of the time instead of 90% in the strict test. It is meant to hold 95%.
- With other texts of the publication visible, grade A grew from 619 to 832 contracts and its share within 10 years fell from 92% to 90%.
- In the strict test the overall gain of version 8 in log score is not significant (0.027, 95% interval -0.003 to 0.046). With other texts visible it is (0.051, 0.020 to 0.089).
- These are development results, not a clean test.
- Contracts from before about 1840 BCE are still dated too late, and their ranges are too narrow: the strict wide range held only about two thirds of 42 such contracts. Few dated texts are that early.
- Grade A is not a guarantee. Of the 18 undated tablets checked in ARCHIBAB, 11 have grade A, and the wide range misses for two of them: MC 3 51 (estimate off by 11 years) and UET 5 124 (26 years). VS 18 7 has grade B and is off by 49 years.

**Version 6** added 579 exact dates that were already in CDLI's data but not usable before (`results/new_dates.csv`):

- 399 tablets dated to kings the model did not know, such as Sumu-el of Larsa, Damiq-ilishu of Isin and Rim-Anum of Uruk.
- 180 tablets with a year name in the text and no usable date in the catalogue. `read_years.py` compares it with year names on dated tablets. On dated tablets, with their own publication left out, this reading was within a year in 97% of cases. Four of these tablets are also dated in ARCHIBAB, and all four dates agree.

It also began to use titles: "Ilshu-bani the scribe" is matched as one person.

| Cross-validation, 1,765 development contracts | Median error | Mean error |
| --- | --- | --- |
| Whole publication hidden (strict) | 7 years | 13.4 years |
| Other dated texts of the publication visible | 5 years | 9.7 years |
| Same, only the 83 contracts that the catalogue leaves undated and whose year name was read from the text | 6 years | 13.3 years |

The rows answer different questions. The second is easier, and is not an improvement over the first. The third is the best guide to the error on tablets that really have no date: they are harder than dated ones.

**A trap we did not fall into.** Adding the dates of the neighbouring texts in the same publication cut the mean error from 9.7 to 7.9 years. It did nothing for the contracts in the third row (13.3 and 13.2). Editors often arrange dated texts by date, so the text number gives the answer away for dated tablets only. This evidence is not used.

**Published estimates checked against the tablets themselves.** Among the 346 estimates published with version 5, 37 turned out to be tablets with a readable year name. The range held that year for 31 of them, and the median error was 4 years (`results/year_name_check.csv`). Two or three of the year names may be misread.

**Clean test, and what it showed.** 145 of the newly dated contracts were set aside before any tuning and scored once, with the publication hidden (`results/clean_test_2.csv`).

- Titles alone gave no significant gain: mean error 31.0 years against 31.2 for version 5 (95% interval of the gain -0.5 to 1.1).
- On the 77 contracts with a year name read from the text, the median error was 9 years and the mean 14.7.
- On the 68 contracts of kings the model did not know, it was wrong by about 50 years. Earlier versions had this fault too.

After that test the new dates were added. In cross-validation the mean error on contracts of those kings fell from 49 to 24 years (95% interval of the gain 14 to 33). The other contracts did not change (12.7 and 12.8). There is no clean test of version 6 with the new dates.

**Compared with ProsopyEstimation on the same contracts.** The dating functions of ProsopyEstimation (Klein, Romach and Gordin 2026, code by DigitalPasts) were run unchanged, with their 17-year limit, on the contracts used here. The whole publication was hidden from both methods, and copies were left out. That method was built for people identified by specialists. Here there are only names, so a person was taken to be a name with the father's name, or the bare name when that gave no date.

| Contracts, publication hidden | Version 8 | ProsopyEstimation |
| --- | --- | --- |
| Development contracts that get a date, of 1,771 | 1,764 | 1,470 |
| Median error on those 1,470 | 7 years | 12 years |
| Mean error on those 1,470 | 12.8 years | 23.7 years |
| True year inside a range of the same width | 38% | 29% |

- With name and father only, ProsopyEstimation dates 559 of these contracts. The mean error on them is 12.1 years, against 7.6 for version 8.
- On the older held-out set it dates 185 of 214, with a median error of 12 years against 7. With name and father only (84 contracts) the difference is not significant.
- Version 8 was developed on these contracts, and the held-out set has been used many times. With people identified by specialists, ProsopyEstimation could do better than it does here.

**Clean test against ProsopyEstimation, on texts known only from a name index.** CDLI has an exact year but no text for 651 tablets published in YOS 12 and YOS 13. Neither method had seen them. The people named in them were taken from the printed name indexes of the two volumes. The rules were fixed first and the test was run once. All YOS texts were hidden from both methods. Both got the same names. Our method also used the museum number and, for the 374 tablets where CDLI gives one, the place. ProsopyEstimation uses names only.

This is not exactly version 8 as published. There was no wording to use, and names were reduced to a phonetic form so that the spellings of the index and of CDLI could be matched. The model was then fitted as usual on the development contracts.

| 651 tablets | Method of version 8 | ProsopyEstimation |
| --- | --- | --- |
| Get a date | 635 | 341 |
| Median error on the same 341 | 10 years | 21 years |
| Mean error on the same 341 | 23.4 years | 37.9 years |

- The gain in the mean error on those 341 is 14.6 years (95% interval 10 to 19).
- Without the place and the museum number, our method has a median error of 11 years and a mean of 27.5 on the same 341. The gain over ProsopyEstimation is then 10.5 years (95% interval 6 to 15). This was measured after the test.
- A simple guess, the typical year of the place, has a median error of 21 years on those 341, the same as ProsopyEstimation, and a mean of 40.1.
- On all 635 the median error is 11 years and the mean 26.0. Using the place alone gives 21 and 39.2, and giving every tablet the same year gives 24 and 53.4.
- Where the father's name is known (53 tablets) there is no clear difference: the mean error is 15.3 years against 13.6 for ProsopyEstimation.
- The ranges are too narrow here. Those meant to hold the true year 80% of the time held it 74% of the time, and those meant for 95% held it 90%.
- Tablets later than Samsu-iluna (after 1711 BCE) are much harder: median error 21 years and mean 40.5, against 7 and 13.1 for his reign.
- Few of these tablets get grade A without the wording: 15, of which 10 are within ten years. Of the 250 with grade B, 66% are.
- The indexes are not ours to republish, so neither they nor an extract are included here.

**Two more tests on texts known only from a name index, one of them failed.** The same was done with 216 exactly dated tablets from YOS 5, YOS 8, BE 6/1 and BE 6/2 whose text CDLI does not have. The indexes were read by OCR. Each tablet was dated with its whole volume hidden. Half were locked for a test, with the rules written first.

| Tablets dated by both methods | Method of version 8, mean error | ProsopyEstimation, mean error |
| --- | --- | --- |
| First half, 101 tablets, clean test | 26.2 years | 40.7 years |
| Second half, 100 tablets, not fully clean | 30.0 years | 50.0 years |

- Here too our method had the place, where known, and the museum number as well. In the first half the typical year of the place alone has a mean error of 32.4 years on the same 101 tablets.
- On all it could date, the method had a median error of 20 years and a mean of 28.9 in the first half (106 tablets), and 19 and 30.5 in the second (107).
- A new variant, meant to correct the ranges, failed the first test: its mean error was 66.6 years. An index name was linked once for every spelling of it, so one person counted many times.
- With that fixed, the variant was tested on the second half. Its 80% ranges held 67% of the time instead of 55%, and its 95% ranges 93.5% instead of 84%. The error itself did not improve significantly (mean 28.2 years).
- The second test is not fully clean. Its tablets had never been scored, but they were used as evidence in one development run, and the fault was found on the other half of the same volumes.
- This variant is only for tablets known from names alone. It is not in this repository and does not affect the published estimates.

**Outside check against a printed register.** Some tablets of BE 6/2 have no date on CDLI, but the volume's own register gives one. Their estimates, from names, place and museum number, were fixed before the register was read. For 17 of them it gives an exact year: median error 9 years, mean 19.9, ten within ten years, the worst off by 94. The 95% range held 15 of the 17.

**Check on contracts dated only to a king.** 235 contracts with a text are dated on CDLI to a reign without an exact year. They had never been scored. Version 8 dated them with the publication hidden. The 95% range reached the reign for 93% of them. The estimate fell inside the reign, or within ten years of it, for 36 of 42 contracts with grade A and 60 of 74 with grade B. This is easier than hitting an exact year.

**Weak spot: Abi-eshuh.** Few dated tablets come from his reign (1711 to 1684 BCE). When only names are known, thin evidence leaves such tablets in the busier reign before him, some 30 years too early. The 24 contracts of his with a text, among the 235 above, show no such bias.

**Weak spot: early texts.** Eighteen contracts name an early local king of Sippar (Immerum, Ilumma-ila or Buntahtun-ila), so they should be earlier than about 1845 BCE. They were never used before. Version 8 dates them about 20 years too late on average. Spreading the city's dates more evenly over the years cut this to about 14 years, but made the older held-out set worse (mean 18.3 years against 16.4), so it is not used. Treat estimates between about 1850 and 1800 BCE as possibly too late.

**Weak spot: places with few dated texts.** In version 5, when a city had fewer than five dated texts to learn from, only 58% of the narrow ranges held the true date (24 contracts, nearly all from Kutalla). Estimates from such places are marked in the `warning` column and should not be relied on.

**Clean test of version 4.** 336 dated contracts from 26 publications, found in a later and fuller CDLI download and never used before. The model and the test script were fixed before the download was complete, and the test was run once. Each contract was dated with its whole publication hidden. Copies of texts already known were left out.

| Same 336 contracts | Median error | Mean error |
| --- | --- | --- |
| Version 4 | 8 years | 14.1 years |
| Version 3 | 9 years | 16.7 years |
| City alone | 37.5 years | 45.1 years |

- The gain in the mean error is 2.6 years (95% interval 1.6 to 3.8, resampling publications).
- Ranges are meant to contain the true date 80% of the time. Ranges of 50 years or less did so 81% of the time (230 contracts, median error 6 years). Wider ranges did so 89% of the time (106 contracts).
- 8% of the estimates were off by more than 40 years.

`results/clean_test.csv` lists every contract with its true and estimated date. These contracts have since been added to the development data, so a clean test of a later version will need new ones.

**Older held-out set.** On 214 contracts from publications set aside in the first data file, the median error is 7 years and the mean 16.5. Version 8 had 7 and 16.4, versions 6 and 7 had 7 and 16.2, version 5 had 8 and 17.8. This set has been used many times. `results/test_tablets.csv` lists it.

**Is the wording model reading leftover dates?** It only sees the lines before the first witness and the witness lines, because dates come after the witnesses. Lines near an oath, names of kings, and month and day words are removed. The gain stayed after these cuts.

**Kings in oaths.** Some undated contracts name the king by whom the parties swear. The model does not see him. Twelve such contracts had an estimate, and all twelve ranges overlapped his reign. Afterwards the king was used to narrow the estimates of these contracts only (`king_in_oath`). He is never used in the tests.

**Check against outside dates.** Eighteen tablets that still have no date in the data used here are dated in ARCHIBAB. Six were checked early on (`results/blind_check.csv`): five ranges contain or overlap the ARCHIBAB date. Twelve come from a random sample of the estimates of version 3: nine ranges fit. None of the 18 is a clean test of this version. These counts refer to the narrower range.

**Earlier tests.** `results/new_records_test.csv` (version 2 on 630 new contracts, median 13 years) and `results/later_tablets_test.csv` (version 1 on 121 later ones, median 12) are kept for reference.

## New estimates

`results/estimates.csv` lists 292 documents with a range of 50 years or less, no exact date or king in the CDLI catalogue on 22 December 2026, and no year name that we found in the text on CDLI. This does not mean that nobody has dated them: some may already have been dated in print. The 18 tablets found dated in ARCHIBAB are left out. The list is sorted by grade: 92 A, 106 B, 82 C and 12 D. Nine carry a warning about places with few dated texts. The column `archibab_2026_12_22` says what was found in ARCHIBAB: 15 are listed there without a date, 10 were not found, and 267 were not checked. The list includes administrative texts with witnesses.

**Correction.** Version 9 first listed 354 documents and said that none had a readable year name. That was wrong. On 62 of them the text on CDLI still shows a year name or traces of one. They are now in `results/year_name_on_tablet.csv`. The model never saw those lines, so they also serve as a check:

- For 26 we identified a single year. The median error is 2 years and the mean 4.9, and 22 are within ten years. The wide range holds 25. With the whole publication of each tablet hidden, the median error is 4.5 years, the mean 10.2, 20 are within ten years and the wide range holds all 26.
- For 15 only the king or a few possible years are known. The wide range fits all of them.
- For 21 the year name is broken, local or not identified.
- We identified the years by comparison with dated tablets, after the estimates were known. No specialist has checked them. The worst miss with grade A is MHET 2/5 620: estimate 1751, year name 1771.

`results/estimates_raw.csv` holds every estimate, including wide ranges and tablets dated elsewhere. The columns `earliest_95_bce` and `latest_95_bce` give the wide range.

## Run it

    npm install cdli-api-client
    node download.js
    pip install numpy scipy scikit-learn
    python read_years.py ob.ndjson ob_texts.ndjson
    python ob_dating.py ob.ndjson ob_texts.ndjson --dates new_dates.csv

The data is not included here. Results will change as CDLI is updated. Repeated runs on the same data can differ by a year.

## How it works

1. Remove the date formula, then collect names that follow markers such as *igi* (witness), *dumu* (son of) and *ki* (from), and father-son pairs. Common spelling variants are merged. Names whose damaged signs the editor restored are used, father-son pairs are followed across lines and on seals, and a word that usually follows a marker elsewhere counts as a name without one.
2. Find dated tablets that share a name or a pair. Tablets from the same city and from other cities are weighed separately. Tablets dated only to a reign count as spread over that reign.
3. Give extra weight to tablets that share several people with the contract. Allow for a generation between tablets when the same name is a father in one and active in the other. Tablets with close museum numbers add a little. A name together with a title, such as scribe or overseer, counts as extra evidence.
4. Learn from the dated contracts how wording and spelling changed over time, with names and numbers masked, and add that as one more piece of evidence.
5. Combine this with how the city's dated tablets are spread over time. The weights are fitted on the other 60% of the publications and on the second data file.
6. Limit what more than 25 shared names can add. Then correct how sure the estimate is, allowing for evidence that is off together by part of a career, and widen the ranges to match the error measured on dated contracts.

Copies of the same contract are never used as evidence. Years follow the Middle Chronology.

## Limits

- Different people can share a name. The method does not tell them apart.
- Only documents with at least two witnesses are estimated. Lists of fields can name owners from earlier generations and mislead it.
- Most of the evidence is from Sippar.
- No specialist has reviewed the estimates.

## Related work

Dating tablets through people is not new.

- "Dating Tablets in the Garshana Corpus" (FLAIRS 2017) dates Ur III tablets from one archive by computer.
- "Computational Dating for the Nuzi Cuneiform Archive" (arXiv:2308.12883) uses family trees at Nuzi.
- Klein, Romach and Gordin 2026 (preprint, doi:10.21203/rs.3.rs-9033722) date Neo-Babylonian tablets through a network of people. Their method is compared with this one above.

The code and analysis were made with an AI model (Claude).

## License

The code is released under the MIT License. The tablet data comes from CDLI (https://cdli.earth) and ARCHIBAB (https://archibab.fr) and is not covered by it.
