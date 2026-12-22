# Dating undated Old Babylonian contracts from the people named in them

Many Old Babylonian contracts have lost their date. Their witnesses and parties often appear in other contracts that do have one. This script uses those shared people to estimate when an undated contract was written.

## Results

Forty percent of the publications were set aside for the test. Each test tablet was dated with every other tablet from its publication hidden, because tablets published together often come from one archive.

| 163 test contracts sharing a person with a dated tablet from the same city | Median error | Mean error | Off by more than 40 years |
| --- | --- | --- | --- |
| This version | 7 years | 17.4 years | 13% |
| Previous version | 8 years | 21.7 years | 14% |
| Guess from the city alone | 51 years | 53.2 years | 56% |

- The gain over the previous version is 4.3 years in the mean error (95% interval 0.3 to 10, resampling publications). Most of it comes from fewer very large errors. A typical contract is dated about as well as before.
- This version also tries contracts that only share people with tablets from other cities or with undated tablets. With those included, the test has 213 contracts, a median error of 11 years and a mean error of 27.2. The extra 50 contracts are dated badly.
- Ranges are meant to contain the true date 80% of the time. In the test, ranges of 50 years or less did so 85% of the time (98 contracts, median error 6 years). Wider ranges did so only 70% of the time. Do not rely on them.

`results/test_tablets.csv` lists every test tablet with its true and estimated date.

**The test was run more than once.** The first run gave a mean error of 15.2 years, but parts of some date formulas had been left in the text. They were removed, word evidence was dropped so that only people count, and the test was repeated. Some of these tablets had also been used while developing the previous version.

**Check against outside dates.** Ten tablets with no date on CDLI are dated in ARCHIBAB (`results/blind_check.csv`). In eight the range is 50 years or less. All ten ranges contain or overlap the ARCHIBAB date, although one estimate is 38 years off. These tablets were also used to check the previous version.

**Tablets that came later.** The first version claimed a median error of 8 years. On 121 contracts that CDLI added or dated afterwards it was 12 (`results/later_tablets_test.csv`), which is why whole publications are now hidden in the test.

## New estimates

`results/estimates.csv` lists 75 contracts with a range of 50 years or less and no date on CDLI on 22 December 2026. The previous version had 55. The column `archibab_2026_12_22` says what was found in ARCHIBAB: 9 are listed there without a date, 6 were not found by museum number, and 60 were not checked. Some may already have been dated in print.

`results/estimates_raw.csv` holds every estimate, including wide ranges and tablets dated elsewhere.

## Run it

    npm install cdli-api-client
    node download.js
    pip install numpy scipy
    python ob_dating.py ob.ndjson

The data is not included here. Results will change as CDLI is updated.

## How it works

1. Remove the date formula, then collect names that follow markers such as *igi* (witness), *dumu* (son of) and *ki* (from), and father-son pairs. Common spelling variants are merged.
2. Find dated tablets that share a name or a pair. Tablets from the same city and from other cities are weighed separately. Tablets dated only to a reign count as spread over that reign.
3. Estimate the undated tablets once, and let those with a fairly narrow range help date the others.
4. Give extra weight to tablets that share several people with the contract.
5. Combine this with how the city's dated tablets are spread over time. The weights are fitted on the other 60% of the publications.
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
