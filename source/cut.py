"""Cuts the picture along the joints of the wall: the sign, the four projects, the coin. Each piece is a link of its own on the page."""
import sys
import numpy as np
from PIL import Image
t = sys.argv[1]; im = Image.open(f'r/{t}.png'); w = im.width; a, b, c = (int(q) for q in np.load(f'r/{t}.npz')['rows']); q = w // 4
parts = {'sign': (0, 0, w, a), 'tip': (0, a + b, w, a + b + c)} | {n: (i * q, a, i * q + q, a + b) for i, n in enumerate(('grinder', 'laundry', 'tvbox', 'thermometer'))}
for n, box in parts.items(): im.crop(box).save(f"../images/{n}{'-phone' if t == 'phone' else ''}.webp", quality=90, method=6)
