"""findstr.py <archive> <needle> [...]: list dt2 cells containing any needle."""
import sys, os
SP = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, SP)
from gdat import parse
import dt2, align
from repack import unbilz
TYPE = 0x2C1CF0E2
path, needles = sys.argv[1], sys.argv[2:]
n, ents = parse(path)
with open(path, 'rb') as f:
    for t, nh, o, s in ents:
        if t != TYPE: continue
        f.seek(o)
        try:
            hdr, body, ch = unbilz(f.read(s)); cols, rows = dt2.load_body(body, False)
        except Exception: continue
        for i, r in enumerate(rows):
            for c in range(len(r['fixed'])):
                try: v = align.cell(r, c, False)
                except Exception: continue
                if isinstance(v, str) and any(x in v for x in needles):
                    try: rid = align.cell(r, 0, False)
                    except Exception: rid = None
                    print(f'{nh:08X} row{i} id={rid} c{c}: {v[:150]}')
