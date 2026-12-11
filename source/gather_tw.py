"""gather_tw.py <out.json> <patched archive>...: Chinese text left in TW slots after patching (TW-only rows)."""
import sys, os, json, re, collections
SP = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, SP)
from gdat import parse
from dumptab import rows_of
TYPE = 0x2C1CF0E2
CJK = re.compile(r'[一-鿿]')
SKIP = {0x2D37B8BE, 0x2D387E9B, 0x2D52C5F5, 0xDFA3054B, 0xDFA3CB28, 0xDFBE1282, 0x87ED5268, 0x4AF187AF}
out, res = sys.argv[1], collections.OrderedDict()
for a in sys.argv[2:]:
    n, ents = parse(a)
    names = {nh for t, nh, o, s in ents if t == TYPE}
    for t, nh, o, s in ents:
        if t != TYPE: continue
        jp = nh - 0x179
        if jp in SKIP: continue
        # TW slot: JP or HK sibling must exist somewhere; accept if HK sibling exists in this archive
        if (jp - 0x4F) not in names: continue
        for r in rows_of(a, nh) or []:
            for c, v in enumerate(r):
                if isinstance(v, str) and CJK.search(v):
                    e = res.setdefault(v, {'tab': f'{jp:08X}', 'id': r[0] if r else None, 'col': c, 'arch': os.path.basename(a)})
json.dump(res, open(out, 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print('remaining TW strings', len(res))
for k, v in list(res.items())[:80]: print(v['tab'], v['id'], k[:80])
