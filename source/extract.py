"""Extract decompressed resources of one type from a GDAT archive to an output dir.
usage: extract.py <archive> <typehex> <outdir> [namehash ...]"""
import sys, os
sys.path.insert(0, '.')
from gdat import parse
from unpack import payload

path, typ, outdir = sys.argv[1], int(sys.argv[2], 16), sys.argv[3]
only = {int(x, 16) for x in sys.argv[4:]}
os.makedirs(outdir, exist_ok=True)
n, ents = parse(path)
c = 0
with open(path, 'rb') as f:
    for (t, nh, off, sz) in ents:
        if t != typ or (only and nh not in only):
            continue
        f.seek(off); d = f.read(sz)
        try:
            m, h, b, ok = payload(d)
        except Exception as ex:
            print('fail', hex(nh), ex); continue
        with open(os.path.join(outdir, f'{nh:08X}.bin'), 'wb') as o:
            o.write(h + b)
        c += 1
print('extracted', c)
