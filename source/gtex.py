"""GB2 PS3 texture (resource type FC397BB3) + PNG helpers. numpy only.
Payload: u16 w, u16 h (BE), 4 bytes fmt, 4 bytes ?, then DXT blocks.
Stored width padded to a power of two; DXT1 if bytes == pw*ph/2 else DXT5."""
import struct, zlib, numpy as np

def pow2(x):
    p = 1
    while p < x: p <<= 1
    return p

def info(b):
    w, h = struct.unpack('>HH', b[:4])
    data = len(b) - 12
    ph = (h + 3) // 4 * 4
    for pw in sorted({pow2(w), (w + 3) // 4 * 4}):
        if data == pw * ph // 2: return w, h, pw, ph, 'DXT1'
        if data == pw * ph: return w, h, pw, ph, 'DXT5'
    return w, h, None, ph, None

def _c565(c):
    r = (c >> 11) & 31; g = (c >> 5) & 63; b = c & 31
    return np.stack([(r * 255 + 15) // 31, (g * 255 + 31) // 63, (b * 255 + 15) // 31], -1).astype(np.int32)

def decode(b, le=True):
    w, h, pw, ph, fmt = info(b)
    raw = np.frombuffer(b[12:], np.uint8)
    bs = 8 if fmt == 'DXT1' else 16
    nb = (pw // 4) * (ph // 4)
    blk = raw[:nb * bs].reshape(nb, bs)
    cb = blk[:, -8:]
    u16 = '<u2' if le else '>u2'
    c0 = cb[:, 0:2].copy().view(u16)[:, 0].astype(np.int32)
    c1 = cb[:, 2:4].copy().view(u16)[:, 0].astype(np.int32)
    idx = cb[:, 4:8].copy().view('<u4' if le else '>u4')[:, 0].astype(np.int64)
    C0, C1 = _c565(c0), _c565(c1)
    four = (c0 > c1) | (fmt == 'DXT5')
    pal = np.zeros((nb, 4, 4), np.int32); pal[..., 3] = 255
    pal[:, 0, :3] = C0; pal[:, 1, :3] = C1
    pal[:, 2, :3] = np.where(four[:, None], (2 * C0 + C1) // 3, (C0 + C1) // 2)
    pal[:, 3, :3] = np.where(four[:, None], (C0 + 2 * C1) // 3, 0)
    if fmt == 'DXT1': pal[:, 3, 3] = np.where(four, 255, 0)
    sel = (idx[:, None] >> (2 * np.arange(16))) & 3
    px = np.take_along_axis(pal, sel[:, :, None].repeat(4, 2), 1)  # nb,16,4
    if fmt == 'DXT5':
        ab = blk[:, :8].astype(np.int32); a0, a1 = ab[:, 0], ab[:, 1]
        ai = np.zeros(nb, np.int64)
        for i in range(6): ai |= ab[:, 2 + i].astype(np.int64) << (8 * i)
        apal = np.zeros((nb, 8), np.int32); apal[:, 0] = a0; apal[:, 1] = a1
        big = a0 > a1
        for i in range(1, 7): apal[:, 1 + i] = np.where(big, ((7 - i) * a0 + i * a1) // 7, 0)
        for i in range(1, 5): apal[:, 1 + i] = np.where(big, apal[:, 1 + i], ((5 - i) * a0 + i * a1) // 5)
        apal[:, 6] = np.where(big, apal[:, 6], 0); apal[:, 7] = np.where(big, apal[:, 7], 255)
        asel = (ai[:, None] >> (3 * np.arange(16))) & 7
        px[:, :, 3] = np.take_along_axis(apal, asel, 1)
    img = px.reshape(ph // 4, pw // 4, 4, 4, 4).transpose(0, 2, 1, 3, 4).reshape(ph, pw, 4)
    return img[:h, :w].astype(np.uint8)

def png_write(path, a):
    a = np.ascontiguousarray(a.astype(np.uint8)); h, w, c = a.shape
    ct = {3: 2, 4: 6}[c]
    raw = b''.join(b'\0' + a[y].tobytes() for y in range(h))
    def ch(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, ct, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 6)) + ch(b'IEND', b''))

def png_read(path):
    d = open(path, 'rb').read(); p = 8; idat = b''; pal = trns = None
    while p < len(d):
        n, = struct.unpack('>I', d[p:p+4]); t = d[p+4:p+8]; c = d[p+8:p+8+n]; p += 12 + n
        if t == b'IHDR': w, h, bd, ct, _, _, il = struct.unpack('>IIBBBBB', c)
        elif t == b'PLTE': pal = np.frombuffer(c, np.uint8).reshape(-1, 3)
        elif t == b'tRNS': trns = np.frombuffer(c, np.uint8)
        elif t == b'IDAT': idat += c
    assert bd == 8 and il == 0, (bd, il)
    nc = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ct]
    raw = zlib.decompress(idat); st = w * nc
    out = np.zeros((h, st), np.uint8); prev = np.zeros(st, np.int32); q = 0
    for y in range(h):
        f = raw[q]; line = np.frombuffer(raw[q+1:q+1+st], np.uint8).astype(np.int32); q += 1 + st
        if f == 0: cur = line
        elif f == 2: cur = (line + prev) & 255
        else:
            cur = np.zeros(st, np.int32)
            for i in range(st):
                a = cur[i-nc] if i >= nc else 0; b_ = prev[i]; c_ = prev[i-nc] if i >= nc else 0
                if f == 1: pr = a
                elif f == 3: pr = (a + b_) >> 1
                else:
                    pa, pb, pc = abs(b_ - c_), abs(a - c_), abs(a + b_ - 2 * c_)
                    pr = a if pa <= pb and pa <= pc else (b_ if pb <= pc else c_)
                cur[i] = (line[i] + pr) & 255
        out[y] = cur; prev = cur
    img = out.reshape(h, w, nc)
    if ct == 3:
        rgba = np.zeros((h, w, 4), np.uint8); rgba[..., :3] = pal[img[..., 0]]; rgba[..., 3] = 255
        if trns is not None:
            t = np.full(256, 255, np.uint8); t[:len(trns)] = trns; rgba[..., 3] = t[img[..., 0]]
        return rgba
    if ct == 0: img = np.concatenate([img.repeat(3, 2), np.full((h, w, 1), 255, np.uint8)], 2)
    if ct == 4: img = np.concatenate([img[..., :1].repeat(3, 2), img[..., 1:]], 2)
    if ct == 2: img = np.concatenate([img, np.full((h, w, 1), 255, np.uint8)], 2)
    return img

def sheet(imgs, path, maxw=1600, bg=(40, 40, 60)):
    """imgs: list of (label_unused, rgba). Packs rows; composites over bg."""
    rows = []; cur = []; cw = 0; pad = 6
    for im in imgs:
        if cw + im.shape[1] + pad > maxw and cur: rows.append(cur); cur = []; cw = 0
        cur.append(im); cw += im.shape[1] + pad
    if cur: rows.append(cur)
    H = sum(max(i.shape[0] for i in r) + pad for r in rows); W = maxw
    out = np.zeros((H, W, 3), np.uint8); out[:] = bg; y = 0
    for r in rows:
        x = 0
        for im in r:
            a = im[..., 3:4] / 255.0
            out[y:y+im.shape[0], x:x+im.shape[1]] = (im[..., :3] * a + np.array(bg) * (1 - a)).astype(np.uint8)
            x += im.shape[1] + pad
        y += max(i.shape[0] for i in r) + pad
    png_write(path, out)
