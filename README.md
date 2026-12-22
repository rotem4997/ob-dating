# Dating undated Old Babylonian contracts from the people named in them

Many Old Babylonian contracts have lost their date. Their witnesses and parties often appear in other contracts that do have one. This script uses those shared people to estimate when an undated contract was written.

## Results

Dates were hidden from 673 dated contracts with witnesses. In 640 of them at least one person was shared with another dated tablet from the same city.

| | This method | Guess from the city alone |
| --- | --- | --- |
| Median error | 8 years | 36.5 years |
| Mean error | 17.1 years | 45.6 years |

- 40% of estimates fall within 5 years and 68% within 15. About 10% are off by more than 40 years.
- Each estimate has a range meant to contain the true date 80% of the time. On held-out halves, ranges of 50 years or less did so 81% of the time.

**Check against outside dates.** Fifteen tablets had no date in the data used here but are dated in ARCHIBAB or on the live CDLI site (`results/blind_check.csv`).

- Ranges of 50 years or less: 11 tablets. Six have an exact year, with a median error of 2.5 years, and five of the six fall inside the range. For the other five only the reign is known: four estimates fall inside it and one misses by 3 years.
- Wider ranges: 4 tablets, and only two fall inside the range. Do not rely on wide ranges.

## New estimates

`results/estimates.csv` lists 28 contracts with a range of 50 years or less and no date on CDLI on 22 December 2026. The column `archibab_2026_12_22` says what was found in ARCHIBAB: 16 are listed there without a date, 10 were not found by museum number, and 2 were not checked. Some may already have been dated in print.

`results/estimates_raw.csv` holds every estimate, including wide ranges.

## Run it

    pip install numpy
    python ob_dating.py --cat cdli_cat.csv --atf cdliatf_unblocked.atf

The two input files are the CDLI bulk export (github.com/cdli-gh/data). They are not included here. The export used is from about 2022.

## How it works

1. Collect names that follow markers such as *igi* (witness), *dumu* (son of) and *ki* (from), and father-son pairs.
2. For each undated contract, find dated tablets from the same city that share a name or a pair. Pairs count for more.
3. Combine this evidence with how the city's dated tablets are spread over time.
4. Widen the ranges so that they match the error measured on dated contracts.

Copies of the same contract are never used as evidence. Years follow the Middle Chronology.

## Limits

- Different people can share a name. The method does not tell them apart.
- Only contracts with at least two witnesses are estimated. Lists of fields can name owners from earlier generations and mislead it: MHET 2/6, 894, a dated list, came out almost 100 years too early.
- Most of the evidence is from Sippar. Results for other cities are weaker.
- Three settings were chosen on 40% of the dated tablets, some of which are also among the 640 above. An earlier version tested only on the other 60% gave a median error of 7 years.
- No specialist has reviewed the estimates.

## Related work

Dating tablets through people is not new. For Nuzi, see "Computational Dating for the Nuzi Cuneiform Archive" (arXiv:2308.12883).

The code and analysis were made with an AI model (Claude).

## License

The code is released under the MIT License. The tablet data comes from CDLI and ARCHIBAB and is not covered by it.
