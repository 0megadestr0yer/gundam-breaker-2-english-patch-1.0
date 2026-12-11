"""Build patched GB2 archives with English text tables.
usage: repack.py <gb2 masterPS3 dir> <output masterPS3 dir>
Writes English into the JP table and its TW/HK sibling slots, so the text shows whatever language the game picks.
Original archives are never modified: changed archives are copied to the output dir and patched there."""
import sys, os, struct, zlib, json, shutil
sys.path.insert(0, '.')
from gdat import parse
import dt2write
SP = '.'
TYPE_DT2 = 0x2C1CF0E2

def read_res(f, off, sz):
    f.seek(off); return f.read(sz)

def unbilz(d):
    hdr, body = d[:0x80], d[0x80:]
    out, p, chunk_usz = bytearray(), 0, []
    while p < len(body) and body[p:p+4] == b'BILZ':
        usz, csz, flag = struct.unpack('>III', body[p+4:p+16])
        c = body[p+16:p+16+csz]
        out += zlib.decompress(c) if flag else c
        chunk_usz.append(usz)
        p += 16 + csz
    return hdr, bytes(out), chunk_usz

def bilz(data, chunk):
    out = bytearray()
    for i in range(0, len(data), chunk):
        part = data[i:i+chunk]
        c = zlib.compress(part, 9)
        out += b'BILZ' + struct.pack('>III', len(part), len(c), 7) + c
    return bytes(out)

def main(src, dst):
    trans = json.load(open(os.path.join(SP, 'translations.json'), encoding='utf8'))
    os.makedirs(dst, exist_ok=True)
    log = []
    for arc in sorted(os.listdir(src)):
        if not (arc.startswith('GxArchivedFile') and arc.endswith('.dat')):
            continue
        sp = os.path.join(src, arc)
        n, ents = parse(sp)
        where = {(t, nh): i for i, (t, nh, o, s) in enumerate(ents)}
        jobs = []  # (entry_index, new_resource_bytes)
        with open(sp, 'rb') as f:
            for jp, rep in trans.items():
                k = int(jp, 16)
                if (TYPE_DT2, k) not in where or not rep:
                    continue
                i = where[(TYPE_DT2, k)]
                hdr, body, chunks = unbilz(read_res(f, ents[i][2], ents[i][3]))
                newbody = dt2write.rebuild(body, False, {int(r): {int(c): v for c, v in cols.items()} for r, cols in rep.items()})
                chunk = max(chunks) if len(chunks) > 1 else max(len(newbody), 1)
                res = hdr + bilz(newbody, chunk)
                for slot in (k, k + 0x179, k - 0x4F):  # JP, TW, HK
                    if (TYPE_DT2, slot) in where:
                        jobs.append((where[(TYPE_DT2, slot)], res))
                        log.append(f'{arc} {slot:08X} <- EN from {jp} ({len(rep)} rows changed)')
        if not jobs:
            continue
        dp = os.path.join(dst, arc)
        print('copying', arc); shutil.copyfile(sp, dp)
        with open(dp, 'r+b') as f:
            f.seek(0, 2); eof = f.tell()
            for i, res in jobs:
                t, nh, off, sz = ents[i]
                if len(res) <= sz:
                    f.seek(off); f.write(res + b'\x00' * (sz - len(res)))
                    newoff = off
                else:
                    newoff = eof; f.seek(eof); f.write(res); eof += len(res)
                if newoff > 0xFFFFFFFF:
                    raise ValueError('archive over 4 GB')
                f.seek(8 + i * 16)
                f.write(struct.pack('>IIII', t, nh, newoff, len(res)))
    open(os.path.join(dst, 'patch_log.txt'), 'w', encoding='utf8').write('\n'.join(log))
    print('\n'.join(log)); print('patched resources:', len(log))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
