"""gather.py <out.json> <archive>...: untranslated JP cells in the newest JP table of every localized family."""
import sys, os, json, re, collections
SP = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, SP)
from gdat import parse
import dt2, align
from repack import unbilz
from patch_any import translate_body, TYPE
JP = re.compile(r'[぀-ヿ㐀-鿿ｦ-ﾟ]')
SKIP = {0x4AF187AF}
out, archives = sys.argv[1], sys.argv[2:]
names, newest = set(), {}
for a in archives:
    n, ents = parse(a)
    for t, nh, o, s in ents:
        if t == TYPE:
            names.add(nh); newest[nh] = (a, o, s)
fams = sorted(h for h in names if h + 0x179 in names and h - 0x4F in names and h not in SKIP)
res = collections.OrderedDict()
summary = []
for fam in fams:
    a, o, s = newest[fam]
    with open(a, 'rb') as f:
        f.seek(o); hdr, body, ch = unbilz(f.read(s))
    try:
        cols, rows = dt2.load_body(body, False)
    except Exception:
        continue
    rep, done, total = translate_body(fam, body)
    miss = 0
    for i, r in enumerate(rows):
        for c in range(len(r['fixed'])):
            try: v = align.cell(r, c, False)
            except Exception: continue
            if isinstance(v, str) and JP.search(v) and c not in rep.get(i, {}):
                miss += 1
                e = res.setdefault(v, {'fams': [], 'n': 0}); e['n'] += 1
                if f'{fam:08X}' not in e['fams']: e['fams'].append(f'{fam:08X}')
    summary.append(f'{fam:08X} {done}/{total} missing {miss} ({os.path.basename(a)})')
json.dump(res, open(out, 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print('\n'.join(summary)); print('unique missing', len(res))
