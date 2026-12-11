import os, re, glob, sys, collections, json
SP = r'.\out'
KANA = re.compile(rb'\xe3[\x81-\x83][\x80-\xbf]')
HAN_TRAD = re.compile('[鋼彈戰達擊]')

def load(prefix):
    t = {}
    for d in glob.glob(os.path.join(SP, prefix + '_*_dt2')):
        for f in glob.glob(os.path.join(d, '*.bin')):
            t[int(os.path.basename(f)[:8], 16)] = f
    return t

def lang(path):
    b = open(path, 'rb').read()[0x80:]
    kana = len(KANA.findall(b))
    s = b.decode('utf8', 'ignore')
    trad = len(HAN_TRAD.findall(s))
    eng = len(re.findall(r'[A-Za-z]{3,} [A-Za-z]{3,}', s))
    if kana > 5 and kana > trad: return 'jp'
    if trad > 3: return 'zh'
    if eng > 5: return 'en'
    return '-'

g2, g3 = load('gb2'), load('gb3')
L2 = {k: lang(v) for k, v in g2.items()}
L3 = {k: lang(v) for k, v in g3.items()}
print('gb2 langs', collections.Counter(L2.values()))
print('gb3 langs', collections.Counter(L3.values()))
# delta stats: for each GB3 en table, which GB3 tables exist at fixed offsets
deltas = collections.Counter()
for k, l in L3.items():
    if l != 'en': continue
    for k2, l2 in L3.items():
        if l2 == 'jp' and abs(k2 - k) < 0x400:
            deltas[k2 - k] += 1
print('gb3 jp-minus-en deltas', deltas.most_common(8))
d2 = collections.Counter()
for k, l in L2.items():
    if l != 'jp': continue
    for k2, l2 in L2.items():
        if l2 == 'zh' and abs(k2 - k) < 0x400:
            d2[k2 - k] += 1
print('gb2 zh-minus-jp deltas', d2.most_common(8))

# mapping: GB2 jp table J -> GB3 en J-0xBB
rows = []
for k, l in sorted(L2.items()):
    if l != 'jp': continue
    en = (k - 0xBB) & 0xFFFFFFFF
    rows.append({'gb2_jp': f'{k:08X}', 'gb2_tw': f'{(k+0x179)&0xFFFFFFFF:08X}' if (k+0x179) in g2 else None,
                 'gb2_hk': f'{(k-0x4F)&0xFFFFFFFF:08X}' if (k-0x4F) in g2 else None,
                 'gb3_en': f'{en:08X}' if en in g3 else None, 'gb3_en_lang': L3.get(en),
                 'gb3_jp_same': k in g3,
                 'size2': os.path.getsize(g2[k]), 'size3jp': os.path.getsize(g3[k]) if k in g3 else None})
json.dump(rows, open(os.path.join(SP, '..', 'mapping.json'), 'w'), indent=1)
c = collections.Counter((r['gb3_en'] is not None, r['gb2_tw'] is not None) for r in rows)
print('gb2 jp tables', len(rows), 'has(gb3_en, gb2_tw):', c)
print('with en+same-name jp in gb3:', sum(1 for r in rows if r['gb3_en'] and r['gb3_jp_same']))
