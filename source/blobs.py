"""Text blob finder for GB2 UI textures. mask = pixel differs from its row median (within region)."""
import numpy as np, sys, glob, json
sys.path.insert(0, '.')
import gtex

def textmask(img, box=None, thr=60):
    h, w = img.shape[:2]
    x0, y0, x1, y1 = box or (0, 0, w, h)
    sub = img[y0:y1, x0:x1].astype(np.int32)
    rgb = sub[..., :3] * (sub[..., 3:4] / 255.0)  # premultiplied for transparent parts
    med = np.median(rgb, axis=1, keepdims=True)
    d = np.abs(rgb - med).max(-1)
    m = np.zeros((h, w), bool); m[y0:y1, x0:x1] = d > thr
    return m

def dilate(m, rx, ry):
    o = m.copy()
    for dx in range(-rx, rx + 1):
        for dy in range(-ry, ry + 1):
            o |= np.roll(np.roll(m, dx, 1), dy, 0)
    return o

def components(m):
    h, w = m.shape; lab = np.zeros((h, w), np.int32); n = 0; boxes = []
    for y in range(h):
        for x in range(w):
            if m[y, x] and not lab[y, x]:
                n += 1; st = [(y, x)]; lab[y, x] = n; ys = []; xs = []
                while st:
                    cy, cx = st.pop(); ys.append(cy); xs.append(cx)
                    for ny, nx in ((cy+1, cx), (cy-1, cx), (cy, cx+1), (cy, cx-1)):
                        if 0 <= ny < h and 0 <= nx < w and m[ny, nx] and not lab[ny, nx]:
                            lab[ny, nx] = n; st.append((ny, nx))
                boxes.append((min(xs), min(ys), max(xs) + 1, max(ys) + 1, len(xs)))
    return boxes

if __name__ == '__main__':
    out = {}
    for f in sorted(glob.glob('texout/[0-9][0-9][0-9]_*.png')):
        i = int(f.split('\\')[-1][:3]) if '\\' in f else int(f.split('/')[-1][:3])
        img = gtex.png_read(f)
        m = textmask(img)
        b = [bb for bb in components(dilate(m, 4, 1)) if bb[4] > 20]
        out[i] = b
        print(i, img.shape[1], img.shape[0], [bb[:4] for bb in b][:12])
    json.dump(out, open('blobs.json', 'w'))
