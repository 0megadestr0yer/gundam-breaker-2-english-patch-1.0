import struct, sys, os, re
SP = r'.\out'

def find(h):
    for d in os.listdir(SP):
        p = os.path.join(SP, d, h + '.bin')
        if os.path.exists(p):
            return p, d.startswith('gb3')

def records(h):
    p, le = find(h)
    b = open(p, 'rb').read()[0x80:]
    e = '<' if le else '>'
    a, n, pool = struct.unpack(e + 'III', b[:12])
    recs = []
    for i in range(n):
        off, meta = struct.unpack(e + 'II', b[8 + i*8: 16 + i*8])
        recs.append(off)
    out = []
    for i, off in enumerate(recs):
        end = recs[i+1] if i + 1 < n else len(b)
        r = b[off:end]
        rid = struct.unpack(e + 'H', r[:2])[0]
        strs = [s.decode('utf8', 'replace') for s in re.findall(rb'[\x20-\xff]{2,}', r[2:]) if re.search(rb'[A-Za-z]{2}|[\xe3-\xe9]', s)]
        out.append((rid, strs[:2]))
    return a, n, pool, out

if __name__ == '__main__':
    A, B = sys.argv[1], sys.argv[2]
    ra, rb_ = records(A), records(B)
    print(A, ra[:3]); print(B, rb_[:3])
    ida = {r[0]: r[1] for r in ra[3]}; idb = {r[0]: r[1] for r in rb_[3]}
    common = set(ida) & set(idb)
    print(f'records {len(ida)} vs {len(idb)}, common ids {len(common)}')
    for k in sorted(common)[:8]:
        print(k, ida[k], '=>', idb[k])
