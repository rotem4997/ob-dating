# Neo-Babylonian test against ProsopyEstimation

The code behind the Neo-Babylonian section of the paper. The model gives a tablet a probability for every year, from the people named in it. The people were identified by the specialists of Prosobab.

Seventeen archives were set aside before the model was fixed, and the test on them was opened once. Only the tablet's own date is hidden. Other dated tablets of its archive stay visible to both methods. The weights come from other archives.

| Test | Tablets | Ranges holding the true year, ours | ProsopyEstimation | Mean error, ours | ProsopyEstimation |
| --- | --- | --- | --- | --- | --- |
| Kings included | 2,053 | 87.6% | 69.6% | 3.2 | 5.0 |
| Kings left out | 1,955 | 74.1% | 63.8% | 4.8 | 5.7 |

A range counts as holding the true year if it misses by one year at most. Without kings, the gain in mean error is not significant when archives are resampled.

## Run it

The data are not included, because their terms are non-commercial or not stated. Get them from their owners:

- `data/processed/preprocessed_whole_data.csv` from https://github.com/DigitalPasts/ProsopyBase (Git LFS; commit 608a43f, SHA-256 starts with 81626546)
- the `scripts` folder of https://github.com/DigitalPasts/ProsopyEstimation (commit be19898)

```
pip install -r requirements.txt
python reproduce.py preprocessed_whole_data.csv ProsopyEstimation/scripts 17
python locked_test.py preprocessed_whole_data.csv 1
python by_archive.py locked.csv
```

The first script runs ProsopyEstimation unchanged and gives its published 69.22%. For the test without kings, add `nokings` to the first script and use `0` in the second.

`results/` holds the output of the original run and its weights. A rerun on 23 December 2026 gave the same shares with kings. Without kings it gave 74.3% instead of 74.1%, probably because of different library versions.
