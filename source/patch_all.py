"""Patch all GB2 archives (disc + update) with English, slot-aware.
For each localized family, build an English map keyed by (row ID, occurrence, column) from the newest JP
table available. Then, for every JP/TW/HK slot table in every archive, replace only the cells that have
English; untranslated cells keep that slot's own language (so the Chinese font never sees kana).
usage: patch_all.py <out root> <archive> [<archive> ...]   (archives in priority order: oldest first)"""
import sys, os, json, struct, shutil, re
SP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SP)
from gdat import parse
import dt2, dt2write, align
from repack import unbilz, bilz
from patch_any import translate_body, FAMILIES, TYPE

def rows_of(body):
    cols, rows = dt2.load_body(body, False)
    out = []
    for i, r in enumerate(rows):
        vals = []
        for c in range(len(r['fixed'])):
            try: vals.append(align.cell(r, c, False))
            except Exception: vals.append(None)
        out.append(vals)
    return out

def keyed(vals_list):
    """row index -> (id, occurrence) key"""
    seen, keys = {}, {}
    for i, v in enumerate(vals_list):
        if not v: continue
        k = v[0] if not isinstance(v[0], str) else None
        n = seen.get(k, 0); seen[k] = n + 1
        keys[i] = (k, n) if k is not None else ('idx', i)
    return keys

def main(outroot, archives):
    idx = {}
    for a in archives:
        n, ents = parse(a)
        idx[a] = (ents, {(t, nh): i for i, (t, nh, o, s) in enumerate(ents)})
    def read(a, h):
        ents, where = idx[a]
        i = where.get((TYPE, h))
        if i is None: return None
        with open(a, 'rb') as f:
            f.seek(ents[i][2]); return unbilz(f.read(ents[i][3]))
    # English map per family, from the newest JP table (last archive wins)
    emap = {}
    for fam in FAMILIES:
        src = None
        for a in archives:
            r = read(a, fam)
            if r: src = r
        if not src: continue
        hdr, body, ch = src
        rep, done, total = translate_body(fam, body)
        vals = rows_of(body); keys = keyed(vals)
        emap[fam] = {(keys[i], c): e for i, cols in rep.items() for c, e in cols.items() if i in keys}
    log = []
    for a in archives:
        ents, where = idx[a]
        jobs = []
        for fam, m in emap.items():
            for slot in (fam, fam + 0x179, fam - 0x4F):
                r = read(a, slot)
                if not r: continue
                hdr, body, ch = r
                vals = rows_of(body); keys = keyed(vals)
                rep = {}
                for i, v in enumerate(vals):
                    if i not in keys: continue
                    for c in range(len(v)):
                        e = m.get((keys[i], c))
                        if e is not None and isinstance(v[c], str):
                            rep.setdefault(i, {})[c] = e
                if not rep: continue
                nb = dt2write.rebuild(body, False, rep)
                jobs.append((where[(TYPE, slot)], hdr + bilz(nb, max(ch) if len(ch) > 1 else max(len(nb), 1))))
                log.append(f'{os.path.basename(a)} {slot:08X} ({"JP" if slot == fam else "TW" if slot == fam + 0x179 else "HK"} of {fam:08X}): {sum(len(x) for x in rep.values())} cells')
        if not jobs: continue
        rel = 'PS3_GAME/USRDIR/masterPS3' if 'masterPS3' in a else 'UPDATE_BLAS50770/USRDIR'
        dst = os.path.join(outroot, rel, os.path.basename(a))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(a, dst)
        with open(dst, 'r+b') as f:
            f.seek(0, 2); eof = f.tell()
            for i, res in jobs:
                t, nh, off, sz = ents[i]
                if len(res) <= sz:
                    f.seek(off); f.write(res + b'\x00' * (sz - len(res))); newoff = off
                else:
                    newoff = eof; f.seek(eof); f.write(res); eof += len(res)
                f.seek(8 + i * 16); f.write(struct.pack('>IIII', t, nh, newoff, len(res)))
        print(dst, 'resources', len(jobs))
    open(os.path.join(outroot, 'patch_log.txt'), 'w', encoding='utf8').write('\n'.join(log))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
