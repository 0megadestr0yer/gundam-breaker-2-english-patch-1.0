import struct, sys, os, re
sys.path.insert(0, '.')
from dt2rec import find
for h in sys.argv[1:]:
    p, le = find(h)
    b = open(p, 'rb').read()[0x80:]
    e = '<' if le else '>'
    cols, rows = struct.unpack(e + 'II', b[:8])
    s = b.decode('utf8', 'ignore')
    strs = [x for x in re.findall(r'[^\x00-\x1f]{3,}', s) if re.search(r'[A-Za-z]{3}|[\u3040-\u30ff\u4e00-\u9fff]{2}', x)]
    print(f'{h} {"GB3" if le else "GB2"} cols={cols} rows={rows} strings={len(strs)} first={strs[:5]}')
