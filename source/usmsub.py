"""usmsub.py dump <out.json> <usm>... : extract @SBT subtitle entries
   usmsub.py patch <map.json> <src.usm> <dst.usm> : rewrite subtitle text in place (same chunk size)
Chunk body: u16 hdr(0x18) u16 pad ... ; payload at hdr: u32 ch, u32 unit, u32 start, u32 dur, u32 len, text."""
import sys, struct, json, os
def chunks(data):
    p = 0
    while p + 8 <= len(data):
        sig = data[p:p+4]; size = struct.unpack('>I', data[p+4:p+8])[0]
        yield sig, p + 8, size
        p += 8 + size
def subs(data):
    for sig, b, size in chunks(data):
        if sig != b'@SBT': continue
        hdr, pad = struct.unpack('>HH', data[b:b+4])
        if data[b+7] != 0: continue  # data type 0 = actual data (1 hdr, 2 sectionend)
        q = b + hdr
        ch, unit, start, dur, ln = struct.unpack('>5I', data[q:q+20])
        room = size - hdr - pad - 20  # bytes available for text, excl. padding
        txt = data[q+20:q+20+ln].split(b'\0')[0].decode('utf8', 'replace')
        yield dict(off=q, ch=ch, start=start, dur=dur, ln=ln, room=size - hdr - 20, text=txt)
if sys.argv[1] == 'dump':
    out = {}
    for p in sys.argv[3:]:
        d = open(p, 'rb').read()
        out[os.path.basename(p)] = list(subs(d))
        print(os.path.basename(p), len(out[os.path.basename(p)]))
    json.dump(out, open(sys.argv[2], 'w', encoding='utf8'), ensure_ascii=False, indent=0)
elif sys.argv[1] == 'patch':
    m = json.load(open(sys.argv[2], encoding='utf8'))  # {(start as str): english} per file name
    src, dst = sys.argv[3], sys.argv[4]
    d = bytearray(open(src, 'rb').read())
    fm = m.get(os.path.basename(src).replace('_asia', ''), {})
    n = over = 0
    for s in list(subs(bytes(d))):
        e = fm.get(str(s['start']))
        if e is None: continue
        b = e.encode('utf8') + b'\0'
        if len(b) > s['room']:
            over += 1; print('TOO LONG', s['start'], len(b), s['room'], e); continue
        # keep the 4-byte alignment of the length field, write text, zero-fill the rest of the room
        q = s['off']
        d[q+16:q+20] = struct.pack('>I', len(b))
        d[q+20:q+20+s['room']] = b + b'\0' * (s['room'] - len(b))
        n += 1
    open(dst, 'wb').write(d)
    print(os.path.basename(src), 'patched', n, 'too long', over)
