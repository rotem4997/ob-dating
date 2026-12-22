# Dating undated Old Babylonian contracts from the people named in them

Many Old Babylonian contracts have lost their date. Their witnesses and parties often appear in other contracts that do have one. This script uses those shared people to estimate when an undated contract was written.

## Results

**Test on held-out publications.** Forty percent of the publications in the first data file were set aside. Each test tablet was dated with every other tablet from its publication hidden, because tablets published together often come from one archive.

| Same 213 test contracts | Median error | Mean error |
| --- | --- | --- |
| This version | 10 years | 24.1 years |
| Previous version | 11 years | 27.2 years |

- The gain in the mean error is 3.1 years (95% interval 0.6 to 6.0, resampling publications).
- Ranges are meant to contain the true date 80% of the time. Ranges of 50 years or less did so 80% of the time (121 contracts, median error 5 years). Wider ranges did so 70% of the time. Do not rely on them.
- This set is not untouched. Earlier versions were tested on it several times, and this version was run on it twice: the second run added a rule that keeps kings named in oaths out of the evidence.

`results/test_tablets.csv` lists every test tablet with its true and estimated date.

**Clean test of the previous version.** The first download missed legal texts that CDLI does not tag as Akkadian. They include 630 dated contracts that had never been used. On these the previous version had a median error of 13 years and a mean error of 21.1 (`results/new_records_test.csv`). A guess from the city alone had 27 and 38.4. The earlier README reported a median of 7 years, for 163 contracts sharing a person with a dated tablet from the same city. 13 is the fairer figure for that version.

**There is no clean test of this version yet.** The 630 contracts were used to develop it. In cross-validation by publication on 1,230 development contracts, the median error is 8 years and the mean 15.3. The previous version had 10 and 17.6 with the same data. These figures are somewhat optimistic, because several variants were compared on the same contracts.

**Check against outside dates.** Ten tablets with no date on CDLI are dated in ARCHIBAB (`results/blind_check.csv`). Nine of the ten ranges contain or overlap the ARCHIBAB date. The previous version had ten of ten, with wider ranges in most cases. These tablets were also used to check earlier versions.

**Tablets that came later.** The first version claimed a median error of 8 years. On 121 contracts that CDLI added or dated afterwards it was 12 (`results/later_tablets_test.csv`), which is why whole publications are now hidden in the test.

## New estimates

`results/estimates.csv` lists 237 contracts with a range of 50 years or less and no exact date or king on CDLI on 22 December 2026. The previous version had 75. Most of the increase comes from the added texts. The column `archibab_2026_12_22` says what was found in ARCHIBAB: 7 are listed there without a date, 6 were not found by museum number, and 224 were not checked. Some may already have been dated in print.

`results/estimates_raw.csv` holds every estimate, including wide ranges and tablets dated elsewhere.

## Run it

    npm install cdli-api-client
    node download.js
    pip install numpy scipy
    python ob_dating.py ob.ndjson ob_legal.ndjson

The data is not included here. Results will change as CDLI is updated.

## How it works

1. Remove the date formula, then collect names that follow markers such as *igi* (witness), *dumu* (son of) and *ki* (from), and father-son pairs. Common spelling variants are merged. Names whose damaged signs the editor restored are used, father-son pairs are followed across lines and on seals, and a word that usually follows a marker elsewhere counts as a name without one.
2. Find dated tablets that share a name or a pair. Tablets from the same city and from other cities are weighed separately. Tablets dated only to a reign count as spread over that reign.
3. Estimate the undated tablets once, and let those with a fairly narrow range help date the others.
4. Give extra weight to tablets that share several people with the contract.
5. Combine this with how the city's dated tablets are spread over time. The weights are fitted on the other 60% of the publications and on the second data file.
6. Widen the ranges to match the error measured there.

Copies of the same contract are never used as evidence. Years follow the Middle Chronology.

## Limits

- Different people can share a name. The method does not tell them apart.
- Only contracts with at least two witnesses are estimated. Lists of fields can name owners from earlier generations and mislead it.
- Most of the evidence is from Sippar.
- No specialist has reviewed the estimates.

## Related work

Dating tablets through people is not new. For Nuzi, see "Computational Dating for the Nuzi Cuneiform Archive" (arXiv:2308.12883).

The code and analysis were made with an AI model (Claude).

## License

The code is released under the MIT License. The tablet data comes from CDLI (https://cdli.earth) and ARCHIBAB (https://archibab.fr) and is not covered by it.
