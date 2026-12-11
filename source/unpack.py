import sys, struct, zlib, re, collections
sys.path.insert(0, '.')
from gdat import parse

def payload(d):
    """Return (magic, header, decompressed body). Handles 0x80 header + BILZ zlib chunks."""
    magic = d[:4]
    hdr = d[:0x80]
    body = d[0x80:]
    out = bytearray()
    p = 0
    if body[:4] != b'BILZ':
        return magic, hdr, bytes(body), False
    while p < len(body) and body[p:p+4] == b'BILZ':
        usz, csz, flag = struct.unpack('>III', body[p+4:p+16])
        if csz > len(body):
            usz, csz, flag = struct.unpack('<III', body[p+4:p+16])
        chunk = body[p+16:p+16+csz]
        out += zlib.decompress(chunk) if flag else chunk
        p += 16 + csz
    return magic, hdr, bytes(out), p

UTF8_JP = re.compile(rb'(?:[\xe3-\xe9][\x80-\xbf]{2}){2,}')
UTF16BE_JP = re.compile(rb'(?:[\x30-\x9f][\x00-\xff]){3,}')

def stats(path, skip_types=()):
    n, ents = parse(path)
    res = collections.defaultdict(lambda: [0, 0, 0, 0, None])
    with open(path, 'rb') as f:
        for (t, nh, off, sz) in ents:
            if t in skip_types:
                continue
            f.seek(off); d = f.read(sz)
            try:
                m, h, b, ok = payload(d)
            except Exception as ex:
                continue
            r = res[t]
            r[0] += 1
            r[1] += len(b)
            u8 = UTF8_JP.findall(b)
            r[2] += len(u8)
            if u8 and r[4] is None:
                r[4] = (f'{nh:08X}', b[:0].decode(), [x.decode('utf8', 'replace') for x in u8[:5]])
            r[3] += 1 if ok else 0
    return res

if __name__ == '__main__':
    path = sys.argv[1]
    skip = {int(x, 16) for x in sys.argv[2:]}
    res = stats(path, skip)
    for t, r in sorted(res.items(), key=lambda kv: -kv[1][2]):
        print(f'{t:08X} files={r[0]} bytes={r[1]} utf8jp_hits={r[2]} bilz={r[3]} sample={r[4]}')
