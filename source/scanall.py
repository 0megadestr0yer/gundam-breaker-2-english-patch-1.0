"""scanall.py <archive> <needle>...: decompress every resource and report which contain any needle
(UTF-8, UTF-16, Big5, Shift-JIS, GBK). Also counts resources that failed to decompress."""
import sys, os, collections
SP = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, SP)
from gdat import parse
from unpack import payload
path, needles = sys.argv[1], sys.argv[2:]
pats = []
for x in needles:
    for enc in ('utf8', 'utf-16-le', 'utf-16-be', 'cp950', 'shift_jis', 'gbk'):
        try: pats.append((x, enc, x.encode(enc)))
        except Exception: pass
n, ents = parse(path)
fails, typecount = collections.Counter(), collections.Counter()
with open(path, 'rb') as f:
    for t, nh, o, s in ents:
        typecount[t] += 1
        f.seek(o); d = f.read(s)
        try:
            m, h, b, ok = payload(d)
        except Exception:
            b = d; fails[t] += 1
        for x, enc, p in pats:
            if p in b:
                print(f'type {t:08X} name {nh:08X} size {len(b)} hit {x} ({enc}) at {b.find(p)}')
print('done', n, 'fails', {f'{k:08X}': v for k, v in fails.items()})
print('types', {f'{k:08X}': v for k, v in typecount.most_common(25)})
