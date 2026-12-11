import struct, sys, re, json
sys.path.insert(0, '.')
from dt2 import load

def cell(row, c, le):
    v = row['fixed'][c]
    flag, off = v >> 12, v & 0xFFF
    s = row['stream']
    e = '<' if le else '>'
    if flag == 8:
        return None
    if flag == 2:
        return struct.unpack(e + 'I', s[off:off+4])[0]
    if flag == 5:
        return s[off]
    if flag == 6:
        return struct.unpack(e + 'H', s[off:off+2])[0]
    # string-ish (flag 0)
    end = s.find(b'\x00', off)
    try:
        return s[off:end].decode('utf8')
    except UnicodeDecodeError:
        return s[off:end]

def table(h):
    le, cols, rows, b = load(h)
    out = []
    for r in rows:
        vals = []
        for c in range(len(r['fixed'])):
            try: vals.append(cell(r, c, le))
            except Exception: vals.append(None)
        if vals: out.append(vals)
    return out

PAIRS = ['209FE403', '2855DD5F', '2C20F326', '2FD5C983', '31421E81', '315D2BB8', '32F05C88', '5A49AF8B',
         '6C959B73', '6D818DAD', '85308A0B', '87ED5268', 'DFA3054B', 'DFBE1282', 'E0AC3546', 'EC2588F0', 'FDED9E17', 'FE08AB4E']

if __name__ == '__main__':
    report = {}
    for jp in PAIRS:
        en = f'{int(jp, 16) - 0xBB:08X}'
        try:
            a, b = table(jp), table(en)
        except Exception as ex:
            print(jp, 'ERR', ex); continue
        ia = {r[0]: r for r in a}; ib = {r[0]: r for r in b}
        common = [k for k in ia if k in ib]
        # among common ids, how many have identical non-string cells (sanity that ids mean the same thing)
        same = 0
        for k in common:
            na = [x for x in ia[k] if not isinstance(x, str)]
            nb = [x for x in ib[k] if not isinstance(x, str)]
            same += na == nb
        ex = next(((ia[k], ib[k]) for k in common if any(isinstance(x, str) and x for x in ia[k][1:])), None)
        print(f'{jp}->{en} rows {len(a)}/{len(b)} commonIDs {len(common)} sameNumeric {same} ex {ex}')

