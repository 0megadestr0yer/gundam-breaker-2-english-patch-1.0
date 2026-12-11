"""Build GB3-internal JP->EN glossary (GB3 JP table vs its EN sibling, same row ID + col), check coverage of missing.json."""
import os, re, json, sys
SP = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, SP)
import align
JP = re.compile(r'[぀-ヿ㐀-鿿ｦ-ﾟ]')
KANA = re.compile(r'[぀-ヿ]')
PH = {'NA', '-', '', 'Not In Use', 'Unused'}
hs = set()
for d in ('gb3_001_dt2', 'gb3_002_dt2'):
    hs |= {f[:-4] for f in os.listdir(os.path.join(SP, 'out', d))}
gl, conflicts = {}, 0
for h in sorted(hs):
    en = f'{int(h, 16) - 0xBB:08X}'
    if en not in hs: continue
    try:
        a, b = align.table(h), align.table(en)
    except Exception:
        continue
    if not any(isinstance(v, str) and KANA.search(v) for r in a for v in r): continue
    def key(t):
        m = {}
        for i, r in enumerate(t):
            k = (r[0], ) if r and not isinstance(r[0], str) else (i,)
            m.setdefault(k, r)
        return m
    ka, kb = key(a), key(b)
    for k, ra in ka.items():
        rb = kb.get(k)
        if not rb: continue
        for c, v in enumerate(ra):
            if isinstance(v, str) and JP.search(v) and c < len(rb):
                e = rb[c]
                if isinstance(e, str) and e.strip() not in PH and not JP.search(e):
                    gl.setdefault(v, e)
json.dump(gl, open(os.path.join(SP, 'gb3gloss.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
M = json.load(open(os.path.join(SP, 'missing.json'), encoding='utf8'))
hit = [s for s in M if s in gl]
print('gb3 glossary', len(gl), 'covers missing', len(hit), 'of', len(M))
for s in hit[:40]: print(s[:50], '=>', gl[s][:60])
