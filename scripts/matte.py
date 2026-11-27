"""Difference matte: python -I matte.py black.png white.png out.png [pad]"""
import sys
import numpy as np
from PIL import Image
b = np.array(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32) / 255
w = np.array(Image.open(sys.argv[2]).convert('RGB')).astype(np.float32) / 255
pad = int(sys.argv[4]) if len(sys.argv) > 4 else 30
al = np.clip(1 - (w - b).mean(-1), 0, 1)
al[al < 0.004] = 0
rgb = np.where(al[..., None] > 1e-3, b / np.maximum(al[..., None], 1e-3), 0)
rgb = np.clip(rgb, 0, 1)
ys, xs = np.where(al > 0.01)
x0, x1, y0, y1 = max(xs.min() - pad, 0), min(xs.max() + pad + 1, al.shape[1]), max(ys.min() - pad, 0), min(ys.max() + pad + 1, al.shape[0])
print('bbox', xs.min(), xs.max(), ys.min(), ys.max(), 'touch edges:', xs.min() == 0, ys.min() == 0, xs.max() == al.shape[1] - 1, ys.max() == al.shape[0] - 1)
out = np.dstack([rgb, al])[y0:y1, x0:x1]
Image.fromarray((out * 255 + 0.5).astype(np.uint8), 'RGBA').save(sys.argv[3])
print('saved', out.shape)
