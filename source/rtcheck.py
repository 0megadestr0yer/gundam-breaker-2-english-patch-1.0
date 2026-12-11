import sys, struct
sys.path.insert(0, '.')
import dt2write, align
from dt2rec import find

def cells_from_body(body, le):
    e = '<' if le else '>'
    import dt2
    cols, rws = dt2.load_body(body, le)
    out = []
    for r in rws:
        vals = []
        for c in range(len(r['fixed'])):
            try: vals.append(align.cell(r, c, le))
            except Exception: vals.append('ERR')
        out.append(vals)
    return out

def check(h, replace=None):
    p, le = find(h)
    body = open(p, 'rb').read()[0x80:]
    nb = dt2write.rebuild(body, le, replace or {})
    a, b = cells_from_body(body, le), cells_from_body(nb, le)
    return a, b, nb

if __name__ == '__main__':
    for h in align.PAIRS:
        for hh in (h, f'{int(h,16)-0xBB:08X}'):
            try:
                a, b, nb = check(hh)
                print(hh, 'OK' if a == b else 'MISMATCH', len(a))
            except Exception as ex:
                print(hh, 'ERR', ex)

