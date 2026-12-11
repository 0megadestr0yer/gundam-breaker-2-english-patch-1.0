"""Rebuild a dt2 table body from scratch: header, row index, fixed area, streams."""
import struct, sys
sys.path.insert(0, '.')
from dt2 import load_body

def cell_layout(fixed, stream):
    cells = []
    for c, v in enumerate(fixed):
        flag, off = v >> 12, v & 0xFFF
        if flag == 8:
            continue
        if flag == 2: size = 4
        elif flag == 5: size = 1
        elif flag == 6: size = 2
        else:
            end = stream.find(b'\x00', off)
            size = end - off + 1
        align = 4 if off % 4 == 0 else 2 if off % 2 == 0 else 1
        cells.append((c, flag, off, size, align))
    cells.sort(key=lambda x: x[2])
    return cells

def rebuild(body, le, replace):
    """replace: dict row_index -> {col: new_str}"""
    e = '<' if le else '>'
    cols, rows = load_body(body, le)
    n = len(rows)
    fixed_start = 8 + n * 8
    fixed_area = bytearray()
    fixed_offs = []
    new_streams = []
    for i, r in enumerate(rows):
        fixed, stream = r['fixed'], r['stream']
        if not fixed:
            fixed_offs.append(fixed_start + len(fixed_area))
            new_streams.append(None)  # dummy row: shares next row's stream offset
            continue
        cells = cell_layout(fixed, stream)
        has_int = any(x[1] == 2 for x in cells)
        rep = replace.get(i, {})
        new = bytearray()
        newfixed = list(fixed)
        for (c, flag, off, size, align) in cells:
            if flag in (2, 6):
                a = align
            else:
                a = 4 if (align == 4 and has_int and off != 0) else 1
            while len(new) % a:
                new.append(0)
            pos = len(new)
            if c in rep and flag == 0:
                new += rep[c].encode('utf8') + b'\x00'
            else:
                new += stream[off:off+size]
            if pos > 0xFFF:
                raise ValueError(f'row {i} too long')
            newfixed[c] = (flag << 12) | pos
        while len(new) % 4:
            new.append(0)
        fixed_offs.append(fixed_start + len(fixed_area))
        fixed_area += struct.pack(e + 'H' * len(newfixed), *newfixed)
        new_streams.append(bytes(new))
    stream_start = fixed_start + len(fixed_area)
    out = bytearray(struct.pack(e + 'II', cols, n))
    pos = stream_start
    sos = []
    for s in new_streams:
        sos.append(pos)
        if s is not None:
            pos += len(s)
    # dummy rows point at the following row's stream (as in originals)
    for i in range(n):
        if new_streams[i] is None:
            j = next((k for k in range(i + 1, n) if new_streams[k] is not None), None)
            sos[i] = sos[j] if j is not None else pos
    for i, r in enumerate(rows):
        nc = len(r['fixed'])
        fo = fixed_offs[i]
        out += struct.pack(e + 'I', sos[i])
        out += bytes([nc]) + (fo.to_bytes(3, 'little') if le else fo.to_bytes(3, 'big'))
    out += fixed_area
    for s in new_streams:
        if s is not None:
            out += s
    return bytes(out)
