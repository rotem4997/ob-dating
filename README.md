# Dating undated Old Babylonian contracts from the people named in them and from their wording

Many Old Babylonian contracts have lost their date. Their witnesses and parties often appear in other contracts that do have one. This script uses those shared people, and the wording and spelling of the contract itself, to estimate when an undated contract was written.

## Results

**This is version 5. The clean test below was made on version 4.** Version 5 makes two changes. It no longer uses undated tablets as evidence for each other, and the wording model also reads short runs of characters. In cross-validation by publication on 1,613 development contracts, the mean error is 13.0 years against 13.6 for version 4 (gain 0.6, 95% interval 0.1 to 1.7) and the median is 7 for both. There is no clean test of version 5.

**Weak spot: places with few dated texts.** When a city had fewer than five dated texts to learn from, only 58% of the narrow ranges held the true date (24 contracts, nearly all from Kutalla). Version 4 had 26%, because undated tablets of one archive reinforced each other's error. Estimates from such places are marked in the `warning` column and should not be relied on.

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

**Older held-out set.** On 214 contracts from publications set aside in the first data file, the median error is 8 years and the mean 17.8. Version 3 had 10 and 24.5, with fewer texts to learn from. This set has been used many times. `results/test_tablets.csv` lists it.

**Is the wording model reading leftover dates?** It only sees the lines before the first witness and the witness lines, because dates come after the witnesses. Lines near an oath, names of kings, and month and day words are removed. The gain stayed after these cuts.

**Kings in oaths.** Some undated contracts name the king by whom the parties swear. The model does not see him. Twelve such contracts had an estimate, and all twelve ranges overlapped his reign. Afterwards the king was used to narrow the estimates of these contracts only (`king_in_oath`). He is never used in the tests.

**Check against outside dates.** Twenty-two tablets with no date on CDLI are dated in ARCHIBAB. Ten were checked early on (`results/blind_check.csv`): nine ranges contain or overlap the ARCHIBAB date. Twelve come from a random sample of the estimates of version 3: nine ranges fit, and version 3, which the sample was drawn from, had ten. None of the 22 is a clean test of this version.

**Earlier tests.** `results/new_records_test.csv` (version 2 on 630 new contracts, median 13 years) and `results/later_tablets_test.csv` (version 1 on 121 later ones, median 12) are kept for reference.

## New estimates

`results/estimates.csv` lists 346 documents with a range of 50 years or less and no exact date or king on CDLI on 22 December 2026. Version 3 had 237. Ten of the 346 carry the warning about places with few dated texts. The column `archibab_2026_12_22` says what was found in ARCHIBAB: 18 are listed there without a date, 10 were not found, and 318 were not checked. Some may already have been dated in print. The list includes administrative texts with witnesses. On dated ones the mean error is about the same as on legal texts.

`results/estimates_raw.csv` holds every estimate, including wide ranges and tablets dated elsewhere.

## Run it

    npm install cdli-api-client
    node download.js
    pip install numpy scipy scikit-learn
    python ob_dating.py ob.ndjson ob_texts.ndjson

The data is not included here. Results will change as CDLI is updated.

## How it works

1. Remove the date formula, then collect names that follow markers such as *igi* (witness), *dumu* (son of) and *ki* (from), and father-son pairs. Common spelling variants are merged. Names whose damaged signs the editor restored are used, father-son pairs are followed across lines and on seals, and a word that usually follows a marker elsewhere counts as a name without one.
2. Find dated tablets that share a name or a pair. Tablets from the same city and from other cities are weighed separately. Tablets dated only to a reign count as spread over that reign.
3. Give extra weight to tablets that share several people with the contract. Allow for a generation between tablets when the same name is a father in one and active in the other. Tablets with close museum numbers add a little.
4. Learn from the dated contracts how wording and spelling changed over time, with names and numbers masked, and add that as one more piece of evidence.
5. Combine this with how the city's dated tablets are spread over time. The weights are fitted on the other 60% of the publications and on the second data file.
6. Widen the ranges to match the error measured there.

Copies of the same contract are never used as evidence. Years follow the Middle Chronology.

## Limits

- Different people can share a name. The method does not tell them apart.
- Only documents with at least two witnesses are estimated. Lists of fields can name owners from earlier generations and mislead it.
- Most of the evidence is from Sippar.
- No specialist has reviewed the estimates.

## Related work

Dating tablets through people is not new. For Nuzi, see "Computational Dating for the Nuzi Cuneiform Archive" (arXiv:2308.12883).

The code and analysis were made with an AI model (Claude).

## License

The code is released under the MIT License. The tablet data comes from CDLI (https://cdli.earth) and ARCHIBAB (https://archibab.fr) and is not covered by it.
