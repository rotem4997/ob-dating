import pandas as pd, unicodedata
def repair(s):
    """Undo UTF-8 text that was read as Hebrew Windows-1255 on the way here. Clean text comes back unchanged."""
    if not isinstance(s, str) or s.isascii(): return s
    b = bytearray()
    for c in s:
        try: b += c.encode('cp1255')
        except UnicodeEncodeError:
            if ord(c) < 256: b.append(ord(c))
            else: return unicodedata.normalize('NFC', s)
    for t in (bytes(b), bytes(b).replace(b'\xc5 ', b'\xc5\xa0')):
        try: return unicodedata.normalize('NFC', t.decode('utf8'))
        except UnicodeDecodeError: pass
    return s
def load(path):
    d = pd.read_csv(path, low_memory=False, on_bad_lines='skip')
    d = d[d['Role'].notna() & d['Tablet ID'].notna()].copy(); d['Tablet ID'] = d['Tablet ID'].astype(int); d['PID'] = d['PID'].astype(int)
    for c in ('ind.Name', 'ind.Patronym', 'ind.Family name', 'Archive', 'Role', 'Place of writing', 'Publication'): d[c] = d[c].map(repair)
    return d
