"""Build English versions of GB2's localized UI textures.
usage: make_ui.py render   -> previews in texout/en/*.png + sheet
       make_ui.py patch <000.dat to patch in place>   (writes the English image into the JP, TW and HK slots)"""
import sys, os, json, glob, struct, subprocess
import numpy as np
SP = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, SP); os.chdir(SP)
import gtex, uitex, slots, dxtenc
from ui_spec import S, SKIP

FONT = 'Bahnschrift SemiBold Condensed'
SS = 4  # supersampling for text rendering

def area_resize(a, nh, nw):
    h, w = a.shape
    def mat(n, N):
        M = np.zeros((n, N), np.float32); s = N / n
        for i in range(n):
            lo, hi = i * s, (i + 1) * s
            for j in range(int(lo), min(int(np.ceil(hi)), N)):
                M[i, j] = min(hi, j + 1) - max(lo, j)
        return M / M.sum(1, keepdims=True)
    return mat(nh, h) @ a @ mat(nw, w).T

def render_all(texts):
    os.makedirs('txt', exist_ok=True)
    jobs = []; keys = {}
    for t in sorted(set(texts) | {'H'}):
        k = 'k%04d' % len(jobs); keys[t] = k; jobs.append(dict(key=k, text=t, font=FONT, em=120))
    json.dump(jobs, open('txt/jobs.json', 'w', encoding='utf8'), ensure_ascii=False)
    subprocess.run(['powershell', '-NoProfile', '-File', 'rendertext.ps1', 'txt/jobs.json', os.path.abspath('txt')], check=True)
    out = {}
    for t, k in keys.items():
        d = open(f'txt/{k}.raw', 'rb').read(); w, h, st = struct.unpack('<iii', d[:12])
        a = np.frombuffer(d[12:12 + st * h], np.uint8).reshape(h, st)[:, 1:4 * w:4][:, :w].astype(np.float32) / 255
        out[t] = a
    return out

def rows_cols(m):
    ys = np.where(m.any(1))[0]; xs = np.where(m.any(0))[0]
    return (ys.min(), ys.max() + 1, xs.min(), xs.max() + 1) if len(ys) else None

def lum(c): return c[..., 0] * .3 + c[..., 1] * .59 + c[..., 2] * .11

def maxfilter(a, r=1):
    o = a.copy(); h, w = a.shape
    p = np.pad(a, r)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            o = np.maximum(o, p[r + dy:r + dy + h, r + dx:r + dx + w])
    return o

def items_for(i, tw):
    spec = S[i]
    if isinstance(spec, list): return spec
    bl = [b for b in json.load(open('twblobs.json'))[str(i)] if b[2] - b[0] >= 6]
    if not bl: bl = [b for b in json.load(open('dblobs.json'))[str(i)] if b[2] - b[0] >= 6]
    b = max(bl, key=lambda b: (b[2] - b[0]) * (b[3] - b[1]))
    h, w = tw.shape[:2]
    return [dict(t=spec, e=(b[0], b[1], min(w, b[2] + 2), b[3]), L=(max(3, b[0] + 3), b[1], w - 3, b[3]), al='l')]

def build(i, tw, glyphs):
    img = tw.astype(np.float32).copy(); h, w = img.shape[:2]
    its = items_for(i, tw)
    bg = img.copy()
    for it in its:
        if it.get('clear'):
            x0, y0, x1, y1 = it['e']; bg[y0:y1, x0:x1] = 0
        else: bg = uitex.inpaint(bg, it['e'])
    for it in its:
        x0, y0, x1, y1 = it['e']
        sub = np.zeros((h, w), bool); sub[y0:y1, x0:x1] = True
        m = uitex.textmask(tw, bg) & sub
        icon = None
        if it.get('icon'):
            ix0, iy0, ix1, iy1 = it['icon']
            im_ = np.zeros((h, w), bool); im_[iy0:iy1, ix0:ix1] = True
            icon = (tw[iy0:iy1, ix0:ix1].astype(np.float32), maxfilter((m & im_)[iy0:iy1, ix0:ix1].astype(np.float32), 1))
            m &= ~im_
        img = bg if it is its[-1] else img
        it['_m'] = m; it['_icon'] = icon
    out = bg.copy()
    for it in its:
        if not it['t']: continue
        m = it['_m']; rc = rows_cols(m)
        x0, y0, x1, y1 = it.get('L', it['e'])
        if rc: oy0, oy1, ox0, ox1 = rc
        else: oy0, oy1, ox0, ox1 = y0 + 2, y1 - 2, x0, x1
        tp = tw[..., :3].astype(np.float32); bp = bg[..., :3]
        light = lum(tp[m]).mean() >= lum(bp[m]).mean() if m.any() else True
        # per-row fill colour from the original glyph pixels
        rowc = []
        for y in range(oy0, oy1):
            px = tp[y][m[y]]
            if len(px) == 0: rowc.append(None); continue
            L_ = lum(px); sel = px[L_ >= np.percentile(L_, 70)] if light else px[L_ <= np.percentile(L_, 30)]
            rowc.append(np.median(sel, 0))
        good = [c for c in rowc if c is not None]
        rowc = [c if c is not None else good[len(good) // 2] for c in rowc]
        glyph_h = oy1 - oy0
        cap = it.get('cap') or max(7, int(round((y1 - y0) * 0.70)))
        A4 = glyphs[it['t']]; H4 = glyphs['H']
        hr = rows_cols(H4 > 0.5); htop, hbot = hr[0], hr[1]
        s = cap / (hbot - htop)
        cols = np.where(A4.max(0) > 0.02)[0]; A4 = A4[:, cols.min():cols.max() + 1]
        rows = np.where(A4.max(1) > 0.02)[0]; r0, r1 = rows.min(), rows.max() + 1
        A4 = maxfilter(A4[r0:r1], 2)
        nh = max(1, int(round((r1 - r0) * s))); nw = max(1, int(round(A4.shape[1] * s)))
        iconw = (it['_icon'][0].shape[1] + 4) if it['_icon'] else 0
        avail = (x1 - x0) - iconw
        if nw > avail: nw = avail
        A = np.clip(area_resize(A4, nh, nw), 0, 1)
        captop = int(round((y0 + y1) / 2 - cap / 2))
        ty = captop - int(round((htop - r0) * s))
        al = it.get('al', 'l'); total = nw + iconw
        if al == 'l': gx = x0
        elif al == 'r': gx = x1 - total
        else: gx = int(round((x0 + x1) / 2 - total / 2))
        tx = gx + iconw
        if it['_icon']:
            ic, icm = it['_icon']; iy0 = it['icon'][1]; ih, iw = icm.shape
            reg = out[iy0:iy0 + ih, gx:gx + iw]; k = icm[..., None]
            out[iy0:iy0 + ih, gx:gx + iw] = reg * (1 - k) + ic * k
        canvas = np.zeros((h, w), np.float32)
        ya, yb = max(0, ty), min(h, ty + nh); xa, xb = max(0, tx), min(w, tx + nw)
        canvas[ya:yb, xa:xb] = A[ya - ty:yb - ty, xa - tx:xb - tx]
        col = np.zeros((h, 3), np.float32)
        for y in range(h):
            f = (y - captop) / max(1, cap - 1); f = min(max(f, 0), 1)
            col[y] = rowc[int(round(f * (len(rowc) - 1)))]
        if light:
            O = maxfilter(canvas, 1) * 0.6
            out[..., :3] *= (1 - O[..., None]); out[..., 3] = np.maximum(out[..., 3], O * 255)
        out[..., :3] = out[..., :3] * (1 - canvas[..., None]) + col[:, None, :] * canvas[..., None]
        out[..., 3] = np.maximum(out[..., 3], canvas * 255)
    return np.clip(np.rint(out), 0, 255).astype(np.uint8)

def main():
    mode = sys.argv[1]
    allt = slots.load_all(); L = json.load(open('loctex.json'))
    texts = []
    for i in S:
        sp = S[i]; texts += [sp] if isinstance(sp, str) else [x['t'] for x in sp if x['t']]
    glyphs = render_all(texts)
    os.makedirs('texout/en', exist_ok=True)
    built = {}
    for i in sorted(S):
        if i in SKIP: continue
        hh, b = allt[i]['tw']; tw = gtex.decode(b)
        en = build(i, tw, glyphs); built[i] = en
        gtex.png_write(f'texout/en/{i:03d}.png', en)
    if mode == 'render':
        ims = []
        for i in sorted(built):
            tw = gtex.decode(allt[i]['tw'][1])
            ims += [tw, built[i]]
        k = len(ims) // 2
        gtex.sheet(ims[:k], 'texout/en_sheetA.png'); gtex.sheet(ims[k:], 'texout/en_sheetB.png')
        print('built', len(built)); return
    dst = sys.argv[2]
    from gdat import parse
    from repack import unbilz, bilz
    n, ents = parse(dst); where = {(t, nh): j for j, (t, nh, o, s) in enumerate(ents)}
    with open(dst, 'r+b') as f:
        f.seek(0, 2); eof = f.tell(); cnt = 0
        for i, en in built.items():
            for k in ('jp', 'tw', 'hk'):
                hh, b = allt[i][k]
                w, h, pw, ph, fmt = gtex.info(b)
                assert en.shape[:2] == (h, w)
                nb = b[:12] + dxtenc.encode(en, pw, ph, fmt); assert len(nb) == len(b)
                j = where[(0xFC397BB3, hh)]; t, nh_, off, sz = ents[j]
                f.seek(off); hdr, body, ch = unbilz(f.read(sz))
                res = hdr + bilz(nb, max(ch) if len(ch) > 1 else max(len(nb), 1))
                if len(res) <= sz: f.seek(off); f.write(res + b'\0' * (sz - len(res))); newoff = off
                else: newoff = eof; f.seek(eof); f.write(res); eof += len(res)
                f.seek(8 + j * 16); f.write(struct.pack('>IIII', t, nh_, newoff, len(res))); cnt += 1
    print('patched textures', cnt, 'into', dst)

if __name__ == '__main__':
    main()
