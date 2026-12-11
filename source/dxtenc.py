"""Vectorised DXT1/DXT5 encoder matching gtex.decode layout (little-endian blocks, row-major)."""
import numpy as np

def _to565(c):
    c = np.clip(np.rint(c), 0, 255).astype(np.int32)
    return ((c[..., 0] * 31 + 127) // 255 << 11) | ((c[..., 1] * 63 + 127) // 255 << 5) | ((c[..., 2] * 31 + 127) // 255)

def _from565(v):
    r = (v >> 11) & 31; g = (v >> 5) & 63; b = v & 31
    return np.stack([(r * 255 + 15) // 31, (g * 255 + 31) // 63, (b * 255 + 15) // 31], -1).astype(np.float32)

def blocks(img, pw, ph):
    h, w = img.shape[:2]
    full = np.zeros((ph, pw, 4), np.uint8); full[:h, :w] = img
    # replicate edges into padding so blocks on the border encode cleanly
    if w < pw: full[:h, w:] = img[:, w - 1:w]
    if h < ph: full[h:, :] = full[h - 1:h, :]
    return full.reshape(ph // 4, 4, pw // 4, 4, 4).transpose(0, 2, 1, 3, 4).reshape(-1, 16, 4)

def encode(img, pw, ph, fmt):
    B = blocks(img, pw, ph).astype(np.float32); nb = len(B)
    rgb = B[..., :3]; a = B[..., 3]
    opaque = a >= 128
    w8 = (opaque if fmt == 'DXT1' else np.ones_like(opaque)).astype(np.float32)[..., None]
    cnt = np.maximum(w8.sum(1), 1)
    mean = (rgb * w8).sum(1) / cnt
    d = (rgb - mean[:, None]) * w8
    cov = np.einsum('nki,nkj->nij', d, d)
    v = np.ones((nb, 3), np.float32)
    for _ in range(8):
        v = np.einsum('nij,nj->ni', cov, v); v /= np.maximum(np.linalg.norm(v, axis=1, keepdims=True), 1e-6)
    t = np.einsum('nki,ni->nk', rgb - mean[:, None], v)
    big = 1e9
    tmin = np.where(w8[..., 0] > 0, t, big).min(1); tmax = np.where(w8[..., 0] > 0, t, -big).max(1)
    tmin = np.where(tmin == big, 0, tmin); tmax = np.where(tmax == -big, 0, tmax)
    e0 = mean + v * tmax[:, None]; e1 = mean + v * tmin[:, None]
    c0 = _to565(e0); c1 = _to565(e1)
    has_tr = (~opaque).any(1) if fmt == 'DXT1' else np.zeros(nb, bool)
    # 4-colour mode needs c0 > c1; 3-colour (transparent) mode needs c0 <= c1
    swap = np.where(has_tr, c0 > c1, c0 < c1)
    c0, c1 = np.where(swap, c1, c0), np.where(swap, c0, c1)
    eq = (c0 == c1) & ~has_tr
    c1 = np.where(eq & (c0 > 0), c0 - 1, c1); c0 = np.where(eq & (c0 == 0), 1, c0)
    C0, C1 = _from565(c0), _from565(c1)
    four = ~has_tr
    p2 = np.where(four[:, None], (2 * C0 + C1) / 3, (C0 + C1) / 2)
    p3 = np.where(four[:, None], (C0 + 2 * C1) / 3, 0)
    pal = np.stack([C0, C1, p2, p3], 1)  # nb,4,3
    dist = ((rgb[:, :, None, :] - pal[:, None, :, :]) ** 2).sum(-1)  # nb,16,4
    dist[:, :, 3] = np.where(four[:, None], dist[:, :, 3], 1e12)
    idx = dist.argmin(-1)
    if fmt == 'DXT1': idx = np.where(has_tr[:, None] & ~opaque, 3, idx)
    ind = (idx.astype(np.uint64) << (2 * np.arange(16, dtype=np.uint64))).sum(1).astype(np.uint32)
    cblk = np.zeros((nb, 8), np.uint8)
    cblk[:, 0:2] = c0.astype('<u2').view(np.uint8).reshape(nb, 2)
    cblk[:, 2:4] = c1.astype('<u2').view(np.uint8).reshape(nb, 2)
    cblk[:, 4:8] = ind.astype('<u4').view(np.uint8).reshape(nb, 4)
    if fmt == 'DXT1': return cblk.tobytes()
    a0 = a.max(1); a1 = a.min(1)
    a1 = np.where(a0 == a1, np.maximum(a0 - 1, 0), a1); a0 = np.where(a0 == a1, a1 + 1, a0)
    apal = np.stack([a0, a1] + [((7 - i) * a0 + i * a1) / 7 for i in range(1, 7)], 1)
    ai = np.abs(a[:, :, None] - apal[:, None, :]).argmin(-1).astype(np.uint64)
    abits = (ai << (3 * np.arange(16, dtype=np.uint64))).sum(1)
    ablk = np.zeros((nb, 8), np.uint8); ablk[:, 0] = a0; ablk[:, 1] = a1
    for i in range(6): ablk[:, 2 + i] = (abits >> np.uint64(8 * i)) & np.uint64(255)
    return np.concatenate([ablk, cblk], 1).tobytes()
