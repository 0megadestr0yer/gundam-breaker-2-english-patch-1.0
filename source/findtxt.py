"""Search decompressed resources in a GDAT archive for a byte string. usage: findtxt.py archive needle [type]"""
import sys
sys.path.insert(0, '.')
from gdat import parse
from unpack import payload
path, needle = sys.argv[1], sys.argv[2].encode()
typ = int(sys.argv[3], 16) if len(sys.argv) > 3 else None
n, ents = parse(path)
hits = 0
with open(path, 'rb') as f:
    for (t, nh, off, sz) in ents:
        if typ is not None and t != typ:
            continue
        if sz > 64 * 1024 * 1024:
            continue
        f.seek(off); d = f.read(sz)
        try:
            m, h, b, ok = payload(d)
        except Exception:
            b = d
        i = b.find(needle)
        if i >= 0:
            hits += 1
            print(f'type {t:08X} name {nh:08X} magic {d[:4]!r} usize {len(b)} at {i:X}: {b[max(0,i-40):i+80]!r}')
            if hits > 30: break
print('hits', hits)
