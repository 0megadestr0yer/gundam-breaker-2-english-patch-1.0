"""GB2 UI texture packs (resource type 2A79F65E, names GP/ui/...), in GxArchivedFile003.dat.
Layout: record 0 = (u32 count, u32 trailerSize, name[0x100]); records 1..count-1 = (u32 type, u32 blobSize, name[0x100]).
The last record slot holds the trailer's type/size instead (e.g. B5B3DF09 layout).
Then blobs in record order; each blob = 0x80 resource header + BILZ chunks; trailer resource last."""
import struct, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from repack import unbilz, bilz

def parse_pack(b):
    n = struct.unpack('>I', b[:4])[0]
    recs = []
    for i in range(1, n):
        o = 0x108 * i
        t, s = struct.unpack('>II', b[o:o+8])
        name = b[o+8:o+0x108].split(b'\0')[0].decode('latin1')
        recs.append([t, s, name])
    p = 0x108 * n + 8   # trailer record is just (type, size)
    out = []
    for t, s, name in recs:
        out.append(dict(type=t, size=s, name=name, off=p)); p += s
    return out, p

def textures(b):
    recs, end = parse_pack(b)
    res = []
    for r in recs:
        if r['type'] != 0xFC397BB3: continue
        blob = b[r['off']:r['off'] + r['size']]
        hdr, body, ch = unbilz(blob)
        res.append((r, hdr, body, ch))
    return res

def rebuild(b, newbodies):
    """newbodies: {record index in parse order: new texture payload}. Returns new pack bytes."""
    recs, end = parse_pack(b)
    n = struct.unpack('>I', b[:4])[0]
    head = bytearray(b[:0x108 * n + 8]); blobs = []
    for i, r in enumerate(recs):
        blob = b[r['off']:r['off'] + r['size']]
        if i in newbodies:
            hdr, body, ch = unbilz(blob)
            nb = newbodies[i]
            blob = hdr + bilz(nb, max(ch) if len(ch) > 1 else max(len(nb), 1))
            struct.pack_into('>I', head, 0x108 * (i + 1) + 4, len(blob))
        blobs.append(blob)
    return bytes(head) + b''.join(blobs) + b[end:]
