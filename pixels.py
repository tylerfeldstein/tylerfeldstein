"""One grid of dots, sixteen colours and one typeface: everything the page is drawn with."""
import re
from PIL import Image, ImageDraw, ImageFont

COLOURS = dict(black="#000000", maroon="#800000", green="#008000", olive="#808000", navy="#000080", purple="#800080", teal="#008080",
               silver="#c0c0c0", gray="#808080", red="#ff0000", lime="#00ff00", yellow="#ffff00", blue="#0000ff", aqua="#00ffff", white="#ffffff")
RGB = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in COLOURS.items()}
_fonts, _ink = {}, {}


def font(size=11, bold=False):
    if (size, bold) not in _fonts:
        _fonts[size, bold] = ImageFont.truetype(f"/System/Library/Fonts/Supplemental/Tahoma{' Bold' if bold else ''}.ttf", size, layout_engine=ImageFont.Layout.BASIC)
    return _fonts[size, bold]


def ink(ch, size, bold):
    """First and last column a letter really covers."""
    if (ch, size, bold) not in _ink:
        im = Image.new("1", (size * 3, size * 3))
        d = ImageDraw.Draw(im)
        d.fontmode = "1"
        d.text((size, size), ch, font=font(size, bold), fill=1)
        box = im.getbbox() or (size, 0, size, 0)
        _ink[ch, size, bold] = (box[0] - size, box[2] - size)
    return _ink[ch, size, bold]


def places(s, size, bold):
    """Where each letter goes. Small letters stand one empty dot apart, as the old screen fonts did."""
    x, out = 0, []
    for i, ch in enumerate(s):
        out.append(x)
        advance = round(font(size, bold).getlength(ch, mode="1"))
        nxt = s[i + 1] if i + 1 < len(s) else ""
        if size == 11 and ch.isalnum() and nxt.isalnum():
            advance = ink(ch, size, bold)[1] + 1 - ink(nxt, size, bold)[0]
        elif size == 11 and nxt == " ":
            advance = ink(ch, size, bold)[1] + 1
        elif size == 11 and ch == " " and nxt:
            advance = 3 - ink(nxt, size, bold)[0]
        x += advance
    return out, x


class Screen:
    def __init__(self, w, h, ground="teal"):
        self.w, self.h = w, h
        self.im = Image.new("RGB", (w, h), RGB[ground])
        self.d = ImageDraw.Draw(self.im)
        self.d.fontmode = "1"

    def copy(self):
        s = Screen(self.w, self.h)
        s.im.paste(self.im)
        return s

    def dot(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.im.putpixel((int(x), int(y)), RGB[c])

    def box(self, x, y, w, h, c, c2=None):
        """A filled box. With a second colour the two are mixed as a chequered pattern."""
        if w <= 0 or h <= 0:
            return
        self.d.rectangle((x, y, x + w - 1, y + h - 1), fill=RGB[c])
        if c2:
            for j in range(y, y + h):
                for i in range(x + (x + j) % 2, x + w, 2):
                    self.dot(i, j, c2)

    def sparse(self, x, y, w, h, c):
        for j in range(y, y + h, 2):
            for i in range(x + (j // 2 % 2) * 2, x + w, 4):
                self.dot(i, j, c)

    def line(self, pts, c, width=1):
        self.d.line(pts, fill=RGB[c], width=width)

    def poly(self, pts, c, edge=None):
        self.d.polygon(pts, fill=RGB[c], outline=RGB[edge] if edge else None)

    def disc(self, cx, cy, rx, ry, c, c2=None, clip=None):
        for j in range(-ry, ry + 1):
            for i in range(-rx, rx + 1):
                if (i / (rx + .35)) ** 2 + (j / (ry + .35)) ** 2 <= 1 and (not clip or clip(cx + i, cy + j)):
                    self.dot(cx + i, cy + j, c2 if c2 and (cx + i + cy + j) % 2 else c)

    # lettering, one whole dot at a time
    def width(self, s, size=11, bold=False):
        return places(s, size, bold)[1]

    def text(self, x, y, s, c="black", size=11, bold=False, middle=False):
        f = font(size, bold)
        if middle:
            x -= self.width(s, size, bold) // 2
        for at, ch in zip(places(s, size, bold)[0], s):
            self.d.text((x + at, y), ch, font=f, fill=RGB[c])

    def wrap(self, s, w):
        rows = [""]
        for word in s.split():
            trial = (rows[-1] + " " + word).strip()
            if self.width(trial) <= w or not rows[-1]:
                rows[-1] = trial
            else:
                rows.append(word)
        return rows

    def para(self, x, y, s, w, c="black", step=14):
        for row in self.wrap(s, w):
            self.text(x, y, row, c)
            y += step
        return y

    # window parts
    def edge(self, x, y, w, h, light, dark):
        self.line((x, y + h - 1, x, y, x + w - 1, y), light)
        self.line((x, y + h - 1, x + w - 1, y + h - 1, x + w - 1, y), dark)

    def raised(self, x, y, w, h, fill="silver"):
        self.box(x, y, w, h, fill)
        self.edge(x, y, w, h, "white", "black")
        self.edge(x + 1, y + 1, w - 2, h - 2, fill, "gray")

    def sunken(self, x, y, w, h, fill="white"):
        self.box(x, y, w, h, fill)
        self.edge(x, y, w, h, "gray", "white")
        self.edge(x + 1, y + 1, w - 2, h - 2, "black", "silver")

    def button(self, x, y, w, words, h=21, default=False):
        if default:
            self.box(x - 1, y - 1, w + 2, h + 2, "black")
        self.raised(x, y, w, h)
        self.text(x + w // 2, y + (h - 13) // 2, words, middle=True)

    def title(self, x, y, w, words):
        self.box(x, y, w, 16, "navy")
        self.text(x + 5, y + 1, words, "white", bold=True)
        for i in range(3):
            bx = x + w - 16 - (0 if i == 2 else 2 + (2 - i) * 14 - 0) - (0 if i == 2 else 0)
            self.raised(bx, y + 2, 14, 12)
            if i == 0:
                self.box(bx + 3, y + 10, 6, 2, "black")
            elif i == 1:
                self.box(bx + 3, y + 3, 8, 7, "black"); self.box(bx + 4, y + 5, 6, 4, "silver")
            else:
                for k in range(6):
                    self.box(bx + 3 + k, y + 4 + k, 2, 1, "black"); self.box(bx + 8 - k, y + 4 + k, 2, 1, "black")

    def window(self, x, y, w, h, words):
        self.raised(x, y, w, h)
        self.title(x + 3, y + 3, w - 6, words)

    def shape(self, x, y, parts):
        """Draws an icon from outlines whose corners all lie on whole dots."""
        for c, path in parts:
            loops, pos, start = [], (0, 0), (0, 0)
            for cmd, args in re.findall(r"([MmHhVvz])([^MmHhVvz]*)", path):
                n = [int(v) for v in re.findall(r"-?\d+", args)]
                if cmd in "Mm":
                    base = pos if cmd == "m" else (0, 0)
                    pos = start = (base[0] + n[0], base[1] + n[1]); loops.append([pos])
                elif cmd in "HhVv":
                    for v in n:
                        pos = (v if cmd == "H" else pos[0] + (v if cmd == "h" else 0), v if cmd == "V" else pos[1] + (v if cmd == "v" else 0))
                        loops[-1].append(pos)
                else:
                    pos = start
            for loop in loops:
                ys = [p[1] for p in loop]
                for j in range(min(ys), max(ys)):
                    cuts = sorted(a[0] for a, b in zip(loop, loop[1:] + loop[:1]) if a[0] == b[0] and min(a[1], b[1]) <= j < max(a[1], b[1]))
                    for a, b in zip(cuts[::2], cuts[1::2]):
                        self.box(x + a, y + j, b - a, 1, c)
