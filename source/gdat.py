import struct, sys, collections, os

def endian(path):
    with open(path, 'rb') as f:
        hdr = f.read(8)
    assert hdr[:4] == b'GDAT', hdr
    be = struct.unpack('>I', hdr[4:8])[0]
    le = struct.unpack('<I', hdr[4:8])[0]
    return '<' if le < be else '>'

def parse(path):
    e = endian(path)
    with open(path, 'rb') as f:
        f.read(4)
        n = struct.unpack(e + 'I', f.read(4))[0]
        raw = f.read(16 * n)
    ents = [struct.unpack(e + 'IIII', raw[i*16:i*16+16]) for i in range(n)]
    if e == '<':
        ents = [(t, nm, o, s) for (nm, t, o, s) in ents]
    return n, ents

if __name__ == '__main__':
    path = sys.argv[1]
    n, ents = parse(path)
    print('endian', endian(path), 'count', n, 'filesize', os.path.getsize(path))
    types = collections.Counter(e[0] for e in ents)
    with open(path, 'rb') as f:
        for t, c in types.most_common():
            sample = [e for e in ents if e[0] == t][:2]
            out = []
            for (_, nh, off, sz) in sample:
                f.seek(off)
                d = f.read(min(sz, 32))
                out.append(f'{nh:08X}@{off:X}+{sz:X}:{d[:24].hex()} {d[:24]!r}')
            print(f'type {t:08X} n={c}')
            for o in out:
                print('   ', o)
