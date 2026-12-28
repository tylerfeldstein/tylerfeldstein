"""The mark tf. in dots: python3 mark.py writes ../images/tf-*.svg. Needs numpy, Pillow and the typeface Inter.
A dot is a line without length and with round ends. So all the dots that swell at the same moment are one path, and one animation of its width moves them."""
import os
from math import cos, pi
import numpy as np
from PIL import Image, ImageDraw, ImageFont

N, C, SECONDS, STEPS, PHASES = 36, 10, 6, 16, 48      # dots per side, their distance, length of the wave, its key frames, groups of dots
S = N * C
f = ImageFont.truetype(os.path.expanduser('~/Library/Fonts/InterVariable.ttf'), 900); f.set_variation_by_axes([32, 800])
t = Image.new('L', (1200, 1200)); d = ImageDraw.Draw(t); b = d.textbbox((0, 0), 'tf.', font=f)
d.text((600 - (b[0] + b[2]) / 2, 600 - (b[1] + b[3]) / 2), 'tf.', font=f, fill=255)
m = max(b[2] - b[0], b[3] - b[1]) * .72
v = np.asarray(t.crop((600 - m, 600 - m, 600 + m, 600 + m)).resize((N * 8, N * 8), Image.LANCZOS)).astype(float).reshape(N, 8, N, 8).mean((1, 3)) / 255   # how much of the letters is under each dot

quiet, letters = {}, {}
for j in range(N):
    for i in range(N):
        at = f'M{i * C + C // 2} {j * C + C // 2}h.01'
        if v[j, i] < .04: quiet.setdefault(round((i / N * .8 + j / N) * .8 * PHASES) % PHASES, []).append(at)
        else: letters.setdefault(round(2 * C * (.12 * (1 - v[j, i]) + .45 * v[j, i]), 1), []).append(at)
width = lambda x: 2 * C * (.075 + .085 * (.5 + .5 * cos(2 * pi * x)) ** 2)

for theme, ink in (('dark', '#f0f6fc'), ('light', '#1f2328')):
    for still in (False, True):
        s = ''.join(f'<path stroke-width="{w}" d="{"".join(p)}"/>' for w, p in sorted(letters.items())) + '<g stroke-opacity=".5">'
        for q, p in sorted(quiet.items()):
            w = [f'{width(k / STEPS - q / PHASES):.2f}' for k in range(STEPS + 1)]
            s += f'<path stroke-width="{w[0]}" d="{"".join(p)}">' + ('' if still else f'<animate attributeName="stroke-width" dur="{SECONDS}s" repeatCount="indefinite" values="{";".join(w)}"/>') + '</path>'
        open(f'../images/tf-{theme}{"-still" if still else ""}.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}" role="img" aria-label="tf." fill="none" stroke="{ink}" stroke-linecap="round">{s}</g></svg>\n')
