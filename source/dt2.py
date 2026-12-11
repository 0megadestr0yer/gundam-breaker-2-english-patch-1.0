"""dt2 table reader (both games).
Layout (after 0x80 resource header):
  u32 cols, u32 rows
  rows x { u32 stream_offset, packed(u8 ncols, u24 fixed_offset) }   (row 0 is usually a dummy with ncols=0)
  fixed area: per row, ncols x u16 cell descriptors (flag<<12 | offset in row stream)
    flag 2 = u32, 5 = u8, 6 = u16, 8 = empty, 0 = UTF-8 string
  stream area: per-row variable bytes.
"""
import struct, sys, os, re
sys.path.insert(0, '.')
from dt2rec import find

def packed(raw, le):
    if le:
        return raw[0], raw[1] | raw[2] << 8 | raw[3] << 16
    return raw[0], raw[1] << 16 | raw[2] << 8 | raw[3]

def index(b, le):
    e = '<' if le else '>'
    cols, rows = struct.unpack(e + 'II', b[:8])
    idx = []
    for i in range(rows):
        so = struct.unpack(e + 'I', b[8 + i*8: 12 + i*8])[0]
        nc, fo = packed(b[12 + i*8: 16 + i*8], le)
        idx.append((so, nc, fo))
    return cols, rows, idx

def load_body(b, le):
    e = '<' if le else '>'
    cols, rows, idx = index(b, le)
    starts = sorted(set(so for so, nc, fo in idx))
    out = []
    for (so, nc, fo) in idx:
        nxt = [s for s in starts if s > so]
        end = nxt[0] if nxt else len(b)
        fixed = list(struct.unpack(e + 'H' * nc, b[fo: fo + 2*nc])) if nc else []
        out.append({'fixed': fixed, 'stream': b[so:end], 'so': so})
    return cols, out

def load(h):
    p, le = find(h)
    b = open(p, 'rb').read()[0x80:]
    cols, out = load_body(b, le)
    return le, cols, out, b

def strings(stream):
    return [s.decode('utf8', 'replace') for s in re.findall(rb'[\x20-\x7e\x80-\xff]{2,}', stream)]

if __name__ == '__main__':
    h = sys.argv[1]
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    le, cols, rows, b = load(h)
    print(h, 'GB3' if le else 'GB2', 'cols', cols, 'rows', len(rows))
    for i, r in enumerate(rows[:n]):
        print(i, ' '.join(f'{v:04X}' for v in r['fixed']), '|', r['stream'][:40].hex(' '), '|', strings(r['stream'])[:3])
