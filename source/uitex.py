"""Shared helpers: inpaint boxes, TW text mask, line blobs."""
import numpy as np, json, sys
sys.path.insert(0, '.')
import gtex, blobs

def inpaint(img, box):
    """Fill box rows by linear interpolation between pixels just outside left/right edges."""
    out = img.astype(np.float32).copy(); h, w = img.shape[:2]
    x0, y0, x1, y1 = [int(v) for v in box]
    x0 = max(0, x0); y0 = max(0, y0); x1 = min(w, x1); y1 = min(h, y1)
    L = out[y0:y1, x0 - 1] if x0 > 0 else None
    R = out[y0:y1, x1] if x1 < w else None
    if L is None and R is None: return out
    if L is None: L = R
    if R is None: R = L
    n = x1 - x0; t = (np.arange(n) + 1) / (n + 1)
    out[y0:y1, x0:x1] = L[:, None, :] * (1 - t)[None, :, None] + R[:, None, :] * t[None, :, None]
    return out

def textmask(img, bg, thr=40):
    a = img.astype(np.float32); b = bg.astype(np.float32)
    pa = a[..., :3] * a[..., 3:4] / 255; pb = b[..., :3] * b[..., 3:4] / 255
    return np.abs(pa - pb).max(-1) > thr

def line_blobs(mask, dx=7, dy=1, minpx=12):
    return sorted([bb for bb in blobs.components(blobs.dilate(mask, dx, dy)) if bb[4] >= minpx], key=lambda b: (b[1] // 8, b[0]))
