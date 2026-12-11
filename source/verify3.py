import sys, os, re
SP = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, SP)
from gdat import parse
import dt2, align
from repack import unbilz
TYPE = 0x2C1CF0E2
JP = re.compile(r'[぀-ヿ]')
for path in sys.argv[1:]:
    n, ents = parse(path)
    tw = {nh - 0x179 for t, nh, o, s in ents if t == TYPE}
    names = {nh for t, nh, o, s in ents if t == TYPE}
    with open(path, 'rb') as f:
        for t, nh, o, s in ents:
            if t != TYPE or (nh - 0x179) not in names or nh - 0x179 + 0x179 != nh:
                continue
            if (nh - 0x179) not in names or (nh - 0x179 - 0x4F) not in names:
                continue  # nh is TW slot when JP=nh-0x179 and HK=JP-0x4F exist
            f.seek(o); hdr, body, ch = unbilz(f.read(s))
            cols, rows = dt2.load_body(body, False)
            kana = cells = 0; sample = []
            for r in rows:
                for c in range(len(r['fixed'])):
                    try: v = align.cell(r, c, False)
                    except Exception: continue
                    if isinstance(v, str) and v:
                        cells += 1
                        if JP.search(v): kana += 1
                        if nh - 0x179 == 0x2FD5C983 and c == 5 and len(sample) < 4: sample.append(v)
                        if nh - 0x179 == 0x164C728A and 'Event Skip' in v and len(sample) < 1: sample.append(v)
            print(os.path.basename(path), f'TW {nh:08X}', f'strings {cells} kana {kana}', sample[:4])
