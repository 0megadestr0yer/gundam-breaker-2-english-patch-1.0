import os, re, sys
sys.path.insert(0, '.')
from mapping import g2, g3, L2, L3, lang  # reuses computed dicts

def sample(p, n=3):
    b = open(p, 'rb').read()[0x80:].decode('utf8', 'ignore')
    s = [x for x in re.findall(r'[^\x00-\x1f]{4,}', b) if re.search(r'[A-Za-z\u3040-\u9fff]{2}', x)]
    return len(s), s[:n]

print('--- GB3 English tables')
for k in sorted(k for k, l in L3.items() if l == 'en'):
    jp = k + 0xBB
    print(f'{k:08X} size {os.path.getsize(g3[k])} | gb2 jp {jp:08X}:{L2.get(jp)} tw {jp+0x179:08X}:{L2.get(jp+0x179)} hk {jp-0x4F:08X}:{L2.get(jp-0x4F)} | gb3 same-jp:{L3.get(jp)}', sample(g3[k]))
print('--- GB2 zh tables without GB3 en partner')
for k in sorted(k for k, l in L2.items() if l == 'zh'):
    for jp in (k - 0x179, k + 0x4F):
        if L2.get(jp) == 'jp' and L3.get(jp - 0xBB) != 'en':
            print(f'gb2 jp {jp:08X} zh {k:08X}', sample(g2[jp]))
