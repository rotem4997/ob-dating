# Dating undated Old Babylonian contracts from the people named in them

Many Old Babylonian contracts have lost their date. Their witnesses and parties often appear in other contracts that do have one. This script uses those shared people to estimate when an undated contract was written.

## Results

The main test hides a dated contract together with every other tablet from the same publication, then estimates its date. Tablets published together often come from one archive, so leaving them in makes the task too easy.

| 711 contracts with witnesses | This method | Guess from the city alone |
| --- | --- | --- |
| Median error | 11 years | 44 years |
| Mean error | 20.3 years | 49.1 years |

- 33% of estimates fall within 5 years and 61% within 15. About 14% are off by more than 40 years.
- Each estimate has a range meant to contain the true date 80% of the time. When calibrated on half of the publications and checked on the other half, ranges of 50 years or less did so 81% of the time.
- If only the contract itself is hidden, the median error is 7 years. Real cases fall somewhere between the two.

**Tablets that came later.** The first version used an export from about 2022. CDLI has since added or dated 121 contracts it could be tested on. Its median error on them was 12 years, against 46 for the guess from the city (`results/later_tablets_test.csv`). It had claimed 8 years, and its ranges of 50 years or less held the true date only 66% of the time. This version was recalibrated because of that.

**Check against outside dates.** Fifteen tablets without a date in the first version are dated in ARCHIBAB or on the live CDLI site (`results/blind_check.csv`). Ten have a range of 50 years or less. Five of these have an exact year: all five are inside the range, with a median error of 3 years. For the other five only the reign is known, and every range overlaps it. Of the five with wider ranges, only two are inside. Do not rely on wide ranges.

## New estimates

`results/estimates.csv` lists 55 contracts with a range of 50 years or less and no date on CDLI on 22 December 2026. The column `archibab_2026_12_22` says what was found in ARCHIBAB: 12 are listed there without a date, 7 were not found by museum number, and 36 were not checked. Some may already have been dated in print.

`results/estimates_raw.csv` holds every estimate, including wide ranges and tablets dated elsewhere.

## Run it

    npm install cdli-api-client
    node download.js
    pip install numpy
    python ob_dating.py ob.ndjson

The data is not included here. Results will change as CDLI is updated.

## How it works

1. Collect names that follow markers such as *igi* (witness), *dumu* (son of) and *ki* (from), and father-son pairs.
2. For each undated contract, find dated tablets from the same city that share a name or a pair. Pairs count for more.
3. Combine this evidence with how the city's dated tablets are spread over time.
4. Widen the ranges so that they match the error measured on dated contracts.

Copies of the same contract are never used as evidence. Years follow the Middle Chronology.

## Limits

- Different people can share a name. The method does not tell them apart.
- Only contracts with at least two witnesses are estimated. Lists of fields can name owners from earlier generations and mislead it: MHET 2/6, 894, a dated list, came out almost 100 years too early.
- Most of the evidence is from Sippar.
- Four settings were chosen on part of the older data, which is also in the main test.
- No specialist has reviewed the estimates.

## Related work

Dating tablets through people is not new. For Nuzi, see "Computational Dating for the Nuzi Cuneiform Archive" (arXiv:2308.12883).

The code and analysis were made with an AI model (Claude).

## License

The code is released under the MIT License. The tablet data comes from CDLI (https://cdli.earth) and ARCHIBAB (https://archibab.fr) and is not covered by it.
