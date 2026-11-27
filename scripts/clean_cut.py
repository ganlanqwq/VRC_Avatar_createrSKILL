"""Clean the difference-matte cutout and build sticker variants.
usage: python -I clean_cut.py <in_cutout.png> <out_dir> [prefix]
outputs: <prefix>_clean.png, <prefix>_sticker_white.png, <prefix>_sticker_pink.png, check_clean.png
steps: lift semi-transparent glass blobs, snap alpha, decontaminate edge colour,
       drop tiny islands, sticker stroke on the OUTER contour only (holes get no rim).
"""
import sys, os
import numpy as np
from PIL import Image
from scipy import ndimage as nd

src, out = sys.argv[1], sys.argv[2]
pre = sys.argv[3] if len(sys.argv) > 3 else 'char'
os.makedirs(out, exist_ok=True)
a = np.array(Image.open(src).convert('RGBA')).astype(np.float32) / 255
rgb, al = a[..., :3].copy(), a[..., 3].copy()

# 1) semi-transparent blobs (glass halo, snow globe): lift alpha so they read as solid glass
semi = (al > 0.05) & (al < 0.9)
lab, n = nd.label(nd.binary_closing(semi, iterations=2))
sizes = nd.sum(semi, lab, range(1, n + 1))
blob = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s > 100])
blob = nd.binary_dilation(blob, iterations=2)
lift = np.clip((al - 0.03) / 0.62, 0, 1)
al = np.where(blob, np.maximum(al, lift), al)

# 2) kill near-zero speckle, snap near-opaque to opaque
al[al < 0.02] = 0
al[al > 0.97] = 1

# 3) edge decontamination: pull colour of thin edge pixels toward nearby solid colour
solid = (al > 0.95).astype(np.float32)
sig = 3
w = nd.gaussian_filter(solid, sig) + 1e-6
near = np.stack([nd.gaussian_filter(rgb[..., c] * solid, sig) for c in range(3)], -1) / w[..., None]
edge = (al < 0.6) & ~blob
t = np.clip(1 - al / 0.6, 0, 1)[..., None] * edge[..., None]
rgb = np.clip(rgb * (1 - t) + near * t, 0, 1)

# 4) remove tiny isolated islands (< 30 px)
m = al > 0.02
lab, n = nd.label(m)
sizes = nd.sum(m, lab, range(1, n + 1))
small = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s < 30])
al[small] = 0

clean = np.dstack([rgb, al])
Image.fromarray((clean * 255 + 0.5).astype(np.uint8), 'RGBA').save(os.path.join(out, pre + '_clean.png'))

# 5) sticker: stroke only on the OUTER contour; enclosed holes stay transparent, no rim
def sticker(r, col):
    pad = r + 4
    A = np.pad(al, pad); C = np.pad(rgb, ((pad, pad), (pad, pad), (0, 0)))
    mask = A > 0.5
    bgl, nb = nd.label(~mask)
    border = np.unique(np.concatenate([bgl[0], bgl[-1], bgl[:, 0], bgl[:, -1]]))
    outer = np.isin(bgl, border[border > 0])
    d = nd.distance_transform_edt(~mask)
    s = np.clip(r + 0.5 - d, 0, 1)
    # smooth the stroke silhouette a little so it doesn't follow every hair strand
    s = np.clip(nd.gaussian_filter(s, 1.5) * 1.6 - 0.3, 0, 1)
    s = s * outer + 0  # holes get no stroke
    # composite character over stroke
    colv = np.array(col, np.float32)
    out_a = A + s * (1 - A)
    out_c = (C * A[..., None] + colv * (s * (1 - A))[..., None]) / np.maximum(out_a, 1e-6)[..., None]
    return np.dstack([np.clip(out_c, 0, 1), out_a])

for name, col in (('white', (1, 1, 1)), ('pink', (1.0, 0.86, 0.91))):
    st = sticker(12, col)
    Image.fromarray((st * 255 + 0.5).astype(np.uint8), 'RGBA').save(os.path.join(out, pre + '_sticker_%s.png' % name))

# check sheet: clean on saturated + sticker on pink, a few zooms
def comp(img, bg):
    return img[..., :3] * img[..., 3:4] + np.array(bg) * (1 - img[..., 3:4])
st = np.array(Image.open(os.path.join(out, pre + '_sticker_white.png'))).astype(np.float32) / 255
c1 = comp(clean, (0.1, 0.75, 0.25)); c2 = comp(st, (0.98, 0.8, 0.86))
boxes = [(60, 40, 460, 440), (380, 1450, 1180, 2050), (900, 2000, 1292, 2500)]
tiles = []
for b in boxes:
    for c in (c1, c2):
        off = 0 if c is c1 else 16
        x0, y0, x1, y1 = b
        tiles.append(Image.fromarray((np.clip(c[y0 + off:y1 + off, x0 + off:x1 + off], 0, 1) * 255).astype(np.uint8)).resize((400, int(400 * (y1 - y0) / (x1 - x0)))))
sheet = Image.new('RGB', (2400, 400), 'white')
x = 0
for t in tiles:
    sheet.paste(t.crop((0, 0, 400, 400)), (x, 0)); x += 400
sheet.save(os.path.join(out, 'check_clean.png'))
print('done', clean.shape)
