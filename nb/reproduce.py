"""Leave-one-out with ProsopyEstimation's own YellowPages and estimate_date, unchanged.
Only the people of the tablet being tested are loaded each time; estimate_date looks up nobody else.
Usage: python reproduce.py data.csv path/to/ProsopyEstimation/scripts [max_active_years] [nokings]"""
import sys, multiprocessing as mp, pandas as pd
sys.path.insert(0, sys.argv[2])
from yellow_pages import YellowPages
from estimation import estimate_date
from helpers import get_fully_dated_rows_by_julian
LIM = int(sys.argv[3]) if len(sys.argv) > 3 else 17
df = pd.read_csv(sys.argv[1], low_memory=False)
df['Split_Julian_dates'] = df['Split_Julian_dates'].apply(lambda x: str(int(x)) if pd.notna(x) else None)
F = get_fully_dated_rows_by_julian(df); F['Split_Julian_dates'] = F['Split_Julian_dates'].astype(int); F = F.reset_index(drop=True)
if 'nokings' in sys.argv: F = F[~F['Role'].astype(str).str.contains('king in')].reset_index(drop=True)
byp, byt = F.groupby('PID').indices, F.groupby('Tablet ID').indices
def one(t):
    tab = F.loc[byt[t]]; r = F.loc[sorted({i for p in tab['PID'].unique() for i in byp[p]}-set(byt[t]))]
    a, b = estimate_date(tab, YellowPages(r), max_active_years=LIM) if len(r) else (None, None)
    y = -tab['Split_Julian_dates'].iloc[0]
    return (t, y, a, b) + ((None,)*2 if a is None else (abs(y-(a+b)/2), a-1 <= y <= b+1))
if __name__ == '__main__':
    with mp.get_context('fork').Pool(4) as p: R = pd.DataFrame(p.map(one, list(byt), chunksize=50), columns=['Tablet ID', 'y', 'lo', 'hi', 'dev', 'hit'])
    e = R.dropna(subset=['lo']); h = e['hit'].astype(bool); R.to_csv(f"theirs_{LIM}{'_nokings' if 'nokings' in sys.argv else ''}.csv", index=False)
    print(dict(dated=len(R), estimated=len(e), hits=int(h.sum()), rate=round(100*h.mean(), 2), median=e.dev.median(), mean=round(e.dev.mean(), 2), width=round((e.hi-e.lo).mean(), 2)))
