# Ur III: rules written before any model was trained (22 Dec 2026, 12:20 UTC)

Question: does dating by people and wording work outside the Old Babylonian period, on far more data, and well enough to call it a breakthrough?

Data: CDLI's public dump of 18 Oct 2021 (47,570 texts with one exact catalogue year). Years: middle chronology, Shulgi 1 = 2094 BCE.
Any line with a year name, or that looks like one, is removed. So is any line that carries on from it. Month names stay. Seal texts stay, and results are given with and without texts whose seal names a king.

Locked test: 20% of the volumes, chosen by a hash of the volume's name (sha256 of "ur3-lock:"+volume, first 8 hex digits mod 100 < 20). The whole volume is hidden. A test text whose words nearly repeat a training text (copies, envelopes) is left out. Run once, after the model and all settings are fixed on the other 80%.

Compared on the same tablets:
1. the typical year of the place;
2. ProsopyEstimation, code unchanged, names only, 17-year limit (its default choice here);
3. an ordinary text classifier (words, logistic regression over years);
4. our model. It also sees the place. The results say so, and add our result without the place.

Counts as a breakthrough only if ALL hold on the locked test:
a. mean error at most half that of ProsopyEstimation on the tablets both date, 95% interval of the gain (resampling volumes) above 0;
b. mean error at least 20% lower than the ordinary classifier, interval above 0;
c. at least half of ALL test tablets within 2 years;
d. the range meant to hold 80% holds 75 to 85%;
e. the second test points the same way: tablets with no year in the 2021 dump and an exact year on CDLI today, with every one of them predicted before their year is read. If there are fewer than 50, this is reported as inconclusive.

Old Babylonian: carrying something over from Ur III counts only if the mean error falls on Old Babylonian texts never used, interval above 0.
If a target is missed, it is reported as missed.

Clarified before the test was run (12:26 UTC), after looking at development texts only:
- "Nearly repeat" means cosine 0.95 or more between word counts (words, neighbouring word pairs, whole lines) and any text of another volume. Those texts are left out of the main result and reported separately.
- A few more words that mark a broken year name were added to the filter (mu-du3, ba-du3, en-mah-gal-an-na, en-unu6-gal).

Added before the locked test was run and before any of these dates was read (22 Dec 2026, 13:36 UTC):
- A third test: texts that CDLI added since the 2021 dump (no text there then) and that have one exact year on CDLI today. Their dates are in a file of their own (fresh_dates_UNREAD.pkl) that is opened only after the estimates are saved. Nothing about them was used in development. Their volumes are not hidden, because that is how the model meets new tablets. Near repeats (0.95) are left out as above. Reported with the same comparisons.
- The final model: eight small networks (settings in pipe.py, MIX), the evidence rows of rows3.py, and the weights of join.py learned on the development folds. 4,910 unlocked texts with two dates in one year or in neighbouring years are used for training only.
- Tried and dropped on development: a transformer with pretraining, a memory of dated texts inside the network, neighbouring museum numbers.
- ProsopyEstimation is run in two ways, names only and names within one place. The rule (half its error) is judged on names only, as written above; the other is reported too.
- The ordinary classifier is run with exact years and with years smoothed over neighbours (better on development). The rule is judged on the better one.
