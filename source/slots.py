"""Decode JP/TW/HK slot images for the 121 localized textures; text mask = where slots differ."""
import sys, json, numpy as np
sys.path.insert(0, '.')
from gdat import parse
from unpack import payload
import gtex, blobs

SRC = r'Gundam_Breaker_2_BLAS50770\Gundam Breaker 2 BLAS50770\PS3_GAME\USRDIR\masterPS3\GxArchivedFile000.dat'

def load_all(src=SRC):
    n, e = parse(src); tex = {h: (o, s) for t, h, o, s in e if t == 0xFC397BB3}
    L = json.load(open('loctex.json')); f = open(src, 'rb'); res = []
    for hs, r in L:
        h = int(hs, 16); slots = {}
        for k, hh in (('jp', h), ('tw', h + 0x179), ('hk', h - 0x4F)):
            o, s = tex[hh]; f.seek(o); mm, hd, b, ok = payload(f.read(s))
            slots[k] = (hh, b)
        res.append(slots)
    return res

def diffmask(imgs, thr=24):
    tw = imgs['tw'].astype(np.int32); m = np.zeros(tw.shape[:2], bool)
    for k in ('jp', 'hk'):
        m |= np.abs(tw - imgs[k].astype(np.int32)).max(-1) > thr
    return m

if __name__ == '__main__':
    allt = load_all(); out = {}
    for i, slots in enumerate(allt):
        imgs = {k: gtex.decode(b) for k, (hh, b) in slots.items()}
        m = diffmask(imgs)
        bl = [bb for bb in blobs.components(blobs.dilate(m, 5, 2)) if bb[4] > 15]
        out[i] = bl
        print(i, imgs['tw'].shape[1], imgs['tw'].shape[0], [bb[:4] for bb in bl][:14])
    json.dump(out, open('dblobs.json', 'w'))
