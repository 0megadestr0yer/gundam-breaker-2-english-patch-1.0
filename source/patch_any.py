"""Translate and patch dt2 text tables inside any GB2 GDAT archive (disc or update).
usage: patch_any.py <src archive> <dst archive>
For each localized family (JP hash in FAMILIES), takes the JP table found in this archive,
translates it (GB3 English by row ID for ID tables, else glossary/terms by exact string),
and writes the result into every JP/TW/HK slot present in the archive."""
import sys, os, json, struct, shutil, re
SP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SP)
from gdat import parse
import dt2, dt2write, align
from repack import unbilz, bilz

TYPE = 0x2C1CF0E2
JP = re.compile(r'[぀-ヿ㐀-鿿ｦ-ﾟ]')
PLACEHOLDER = {'NA', '-', '', 'Not In Use', 'Unused'}
glossary = json.load(open(os.path.join(SP, 'glossary.json'), encoding='utf8'))
phr = json.load(open(os.path.join(SP, 'phrases.json'), encoding='utf8'))
terms = sorted(phr.get('terms', {}).items(), key=lambda kv: -len(kv[0]))
FAMILIES = [int(h, 16) for h in json.load(open(os.path.join(SP, 'translations.json'), encoding='utf8'))]
from translate import ID_TABLES
ID_TABLES = {int(h, 16) for h in ID_TABLES}
_en_cache = {}
# hand-made GB2 translations win over GB3 row-ID text (GB3 rewrote some columns, e.g. part info)
OVERRIDE = {}
for _f in ('sysmsg.json', 'sysmsg2.json', 'sysmsg3.json', 'sysmsg4.json', 'story_tr.json', 'sysmsg5.json', 'sysmsg6.json'):
    if os.path.exists(os.path.join(SP, _f)):
        OVERRIDE.update(json.load(open(os.path.join(SP, _f), encoding='utf8')))
# small localized tables not in translations.json
FAMILIES += [h for h in (0xF39FF09A, 0xFD9DEC03, 0x442325BC, 0x2D9CC8FE, 0x4AF187AF, 0xDFA3054B, 0xDFA3CB28, 0xDFBE1282) if h not in FAMILIES]
import segtr

def en_rows(fam):
    if fam not in _en_cache:
        try:
            _en_cache[fam] = {r[0]: r for r in align.table(f'{fam - 0xBB:08X}')}
        except Exception:
            _en_cache[fam] = {}
    return _en_cache[fam]

def tr_string(v):
    e = glossary.get(v)
    if e is None and terms:
        s = v
        for k, t in terms:
            s = s.replace(k, t)
        if not JP.search(s):
            e = s
    if e is None:
        e = segtr.seg_translate(v)
    return e

def translate_body(fam, body):
    cols, rows = dt2.load_body(body, False)
    en = en_rows(fam) if fam in ID_TABLES else {}
    rep, done, total = {}, 0, 0
    for i, r in enumerate(rows):
        if not r['fixed']:
            continue
        vals = []
        for c in range(len(r['fixed'])):
            try: vals.append(align.cell(r, c, False))
            except Exception: vals.append(None)
        for c, v in enumerate(vals):
            if not (isinstance(v, str) and JP.search(v)):
                continue
            total += 1
            e = OVERRIDE.get(v)
            er = None if e is not None else en.get(vals[0])
            if er is not None and c < len(er):
                x = er[c]
                if isinstance(x, str) and x.strip() not in PLACEHOLDER and not JP.search(x):
                    e = x
            if e is None:
                e = tr_string(v)
            if e is not None:
                rep.setdefault(i, {})[c] = e; done += 1
    return rep, done, total

def main(src, dst):
    n, ents = parse(src)
    where = {(t, nh): i for i, (t, nh, o, s) in enumerate(ents)}
    jobs, log = [], []
    with open(src, 'rb') as f:
        for fam in FAMILIES:
            slots = [s for s in (fam, fam + 0x179, fam - 0x4F) if (TYPE, s) in where]
            if not slots:
                continue
            if (TYPE, fam) not in where:
                log.append(f'{fam:08X}: JP table not in this archive, slots {slots} left alone'); continue
            i = where[(TYPE, fam)]
            f.seek(ents[i][2]); hdr, body, chunks = unbilz(f.read(ents[i][3]))
            rep, done, total = translate_body(fam, body)
            if not rep:
                continue
            nb = dt2write.rebuild(body, False, rep)
            res = hdr + bilz(nb, max(chunks) if len(chunks) > 1 else max(len(nb), 1))
            for s in slots:
                jobs.append((where[(TYPE, s)], res))
            log.append(f'{fam:08X}: {done}/{total} cells -> slots ' + ' '.join(f'{s:08X}' for s in slots))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
    with open(dst, 'r+b') as f:
        f.seek(0, 2); eof = f.tell()
        for i, res in jobs:
            t, nh, off, sz = ents[i]
            if len(res) <= sz:
                f.seek(off); f.write(res + b'\x00' * (sz - len(res))); newoff = off
            else:
                newoff = eof; f.seek(eof); f.write(res); eof += len(res)
            f.seek(8 + i * 16); f.write(struct.pack('>IIII', t, nh, newoff, len(res)))
    print(os.path.basename(src)); print('\n'.join(log)); print('resources patched', len(jobs))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
