"""dumptab.py <archive> <hash> [patched archive]: print rows (JP and patched TW side by side)."""
import sys, os
SP = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, SP)
from gdat import parse
import dt2, align
from repack import unbilz
TYPE = 0x2C1CF0E2

def rows_of(path, h):
    n, ents = parse(path)
    for t, nh, o, s in ents:
        if t == TYPE and nh == h:
            with open(path, 'rb') as f:
                f.seek(o); hdr, body, ch = unbilz(f.read(s))
            cols, rows = dt2.load_body(body, False)
            out = []
            for r in rows:
                vals = []
                for c in range(len(r['fixed'])):
                    try: vals.append(align.cell(r, c, False))
                    except Exception: vals.append('?')
                out.append(vals)
            return out
    return None

if __name__ == '__main__':
    h = int(sys.argv[2], 16)
    a = rows_of(sys.argv[1], h)
    b = rows_of(sys.argv[3], h + 0x179) if len(sys.argv) > 3 else None
    for i, r in enumerate(a or []):
        print(i, r)
        if b and i < len(b) and b[i] != r: print('  TW>', b[i])
