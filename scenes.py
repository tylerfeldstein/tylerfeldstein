"""The three project pictures, the coin and the small icons."""
import math
import random
from pixels import Screen

CLOUD = [("black", "M6 0h6v1h2v1h1v2h3v1h2v1h1v5h-1v1h-2v1H3v-1H1v-1H0V7h1V6h2V3h1V2h1V1h1z"), ("silver", "M6 1h6v1h2v3h4v1h2v4h-1v1h-2v1H3v-1H1V7h2V6h1V3h1V2h1z"), ("white", "M6 1h6v1h1v2h-1v1h4v1h3v2h-3v1h-5v1H8V9H1V7h2V6h1V3h1V2h1z")]
FOLDER = [("black", "M1 5h12v3h18v20H1z"), ("yellow", "M2 6h10v3h18v18H2z"), ("white", "M2 9h28v1H2zM2 6h10v1H2z"), ("olive", "M2 26h28v1H2zM29 10h1v17h-1z")]
BIN = [("black", "M5 4h22v4h-1v22h-1v1H7v-1H6V8H5z"), ("silver", "M6 5h20v2H6zM7 8h18v21h-1v1H8v-1H7z"), ("white", "M6 5h20v1H6zM8 9h2v19H8z"), ("gray", "M22 9h3v20h-3zM13 10h1v18h-1zM18 10h1v18h-1zM7 8h18v1H7z")]


def fit(w, h, wall):
    return Screen(w, h, wall), w // 2


def grinder(w, h, f):
    """Coffee falls into the portafilter while the scale counts up to 19.0."""
    s, c = fit(w, h, "white")
    for y in range(0, 62, 12):                                          # tiles
        s.line((0, y, w, y), "silver")
        for x in range((y // 12 % 2) * 9 - 2, w, 18):
            s.line((x, y, x, y + 11), "silver")
    s.box(0, 64, w, h - 64, "maroon", "olive"); s.box(0, 64, w, 2, "black"); s.box(0, 66, w, 1, "yellow", "olive")
    x = c - 40
    s.box(x - 5, 80, 66, 3, "black", "maroon")
    s.poly([(x + 8, 3), (x + 48, 3), (x + 42, 21), (x + 14, 21)], "silver", "black")          # hopper and beans
    s.poly([(x + 11, 9), (x + 45, 9), (x + 41, 20), (x + 15, 20)], "maroon")
    r = random.Random(5)
    for _ in range(46):
        bx, by = r.randrange(x + 15, x + 42), r.randrange(10, 19)
        s.dot(bx, by, "black"); s.dot(bx + 1, by, r.choice(["olive", "black"]))
    s.box(x + 6, 1, 45, 3, "black"); s.box(x + 7, 2, 43, 1, "gray"); s.line((x + 13, 7, x + 16, 19), "white")
    s.box(x + 4, 21, 48, 29, "black"); s.box(x + 5, 22, 46, 27, "gray"); s.box(x + 5, 22, 46, 1, "white"); s.box(x + 5, 22, 1, 27, "silver"); s.box(x + 42, 23, 9, 26, "black", "gray")
    s.box(x + 9, 26, 33, 18, "black"); s.edge(x + 8, 25, 35, 20, "black", "silver")
    n = min(19.0, 1.9 * (f + 1)) if f is not None else 19.0
    s.text(x + 13 if n >= 10 else x + 18, 28, f"{n:.1f}", "lime", bold=True)
    s.box(x + 18, 50, 8, 28, "black"); s.box(x + 5, 50, 13, 28, "gray", "black"); s.box(x + 5, 50, 1, 28, "silver")                      # column
    s.box(x + 28, 50, 16, 4, "black"); s.box(x + 31, 54, 10, 3, "gray"); s.edge(x + 30, 53, 12, 5, "black", "black")       # spout
    if f is not None and f < 10:
        for k in range(7):
            s.dot(x + 33 + (k * 5 + f * 3) % 7, 58 + (k * 3 + f * 2) % 7, "maroon"); s.dot(x + 34 + (k * 3 + f) % 6, 58 + (k * 2 + f * 3) % 7, "black")
    s.box(x + 26, 65, 21, 8, "black"); s.box(x + 27, 66, 19, 6, "silver"); s.box(x + 27, 66, 19, 1, "white"); s.box(x + 40, 67, 6, 5, "gray")     # portafilter
    s.box(x + 47, 67, 22, 5, "black"); s.box(x + 48, 68, 20, 1, "olive"); s.box(x + 30, 63 if n > 9 else 64, 13, 2 if n > 9 else 1, "maroon")
    s.box(x - 1, 77, 56, 5, "black"); s.box(x, 78, 54, 2, "silver"); s.box(x, 78, 54, 1, "white")
    u = c + 38                                                              # a cup
    s.box(u - 5, 79, 26, 3, "black"); s.box(u - 4, 79, 24, 1, "white")
    s.poly([(u - 1, 66), (u + 17, 66), (u + 14, 78), (u + 2, 78)], "white", "black"); s.box(u + 11, 68, 3, 9, "silver"); s.box(u, 67, 16, 2, "maroon")
    s.line((u + 17, 68, u + 21, 68, u + 21, 73, u + 16, 74), "black")
    p = (f or 0) % 4
    for k in range(9):
        s.dot(u + 5 + [0, 1, 1, 0][(k // 2 + p) % 4], 62 - k, "gray"); s.dot(u + 11 + [1, 0, 0, 1][(k // 2 + p) % 4], 60 - k, "gray")
    return s


def laundry(w, h, f):
    """A washer and a dryer, both turning."""
    s, c = fit(w, h, "aqua")
    s.box(0, 0, w, 68, "white", "aqua")
    s.box(0, 60, w, 6, "white"); s.box(0, 59, w, 1, "gray"); s.box(0, 66, w, 1, "black")
    s.box(0, 67, w, h - 67, "gray", "silver")
    s.box(0, 67, w, 2, "gray", "black")
    turn = (f or 0) * math.pi / 4
    for m, (x, wet) in enumerate(((c - 60, True), (c + 2, False))):
        s.box(x + 2, 81, 60, 3, "black", "gray")
        s.box(x, 4, 58, 78, "black"); s.box(x + 1, 5, 56, 76, "gray"); s.box(x + 1, 5, 56, 1, "white"); s.box(x + 1, 5, 1, 76, "silver"); s.box(x + 48, 21, 9, 60, "black", "gray")
        s.box(x + 1, 19, 56, 1, "black"); s.box(x + 1, 20, 56, 1, "silver")
        s.box(x + 5, 9, 13, 6, "black"); s.box(x + 6, 10, 11, 1, "silver")
        s.disc(x + 27, 12, 4, 4, "black"); s.disc(x + 27, 12, 3, 3, "silver"); s.dot(x + 27, 9, "black"); s.dot(x + 27, 10, "black")
        s.box(x + 35, 8, 19, 9, "black")
        for i, on in enumerate(("1011101", "1011101") if wet else ("1011011", "1101011")):                    # digits of the timer
            gx = x + 38 + i * 7
            for seg, lit in zip(((0, 0, 4, 1), (0, 0, 1, 3), (3, 0, 1, 3), (0, 3, 4, 1), (0, 3, 1, 3), (3, 3, 1, 3), (0, 6, 4, 1)), on):
                if lit == "1":
                    s.box(gx + seg[0], 9 + seg[1], seg[2], seg[3], "aqua" if wet else "yellow")
        cx, cy = x + 28, 49
        s.disc(cx, cy, 25, 25, "black"); s.disc(cx, cy, 24, 24, "silver"); s.disc(cx - 1, cy - 1, 22, 22, "white"); s.disc(cx, cy, 21, 21, "gray"); s.disc(cx, cy, 19, 19, "black")
        inside = lambda a, b, r=17: (a - cx) ** 2 + (b - cy) ** 2 <= r * r + 6
        s.disc(cx, cy, 17, 17, "navy" if wet else "maroon", "black")
        if wet:
            for a in range(cx - 17, cx + 18):
                top = cy + 2 + round(1.6 * math.sin(a / 3.2 + turn))
                for b in range(top, cy + 18):
                    if inside(a, b):
                        s.dot(a, b, "white" if b == top else "blue" if (a + b) % 2 or b > top + 4 else "aqua")
        for k, col in enumerate(("red", "yellow", "white", "green")):
            a = -turn + k * math.pi / 2 + m
            px, py = round(cx + 9 * math.cos(a)), round(cy + 2 + 9 * math.sin(a))
            qx, qy = px + (4 if k % 2 else -4), py + (3 if k < 2 else -3)                      # a crumpled piece of clothing
            s.disc(px, py, 5, 4, "black", clip=inside); s.disc(qx, qy, 4, 3, "black", clip=inside)
            s.disc(px, py, 4, 3, col, clip=inside); s.disc(qx, qy, 3, 2, col, clip=inside)
        for k in range(9):
            s.dot(cx - 13 + k, cy - 5 - k, "white"); s.dot(cx - 12 + k, cy - 5 - k, "white")
        s.box(x + 5, 75, 11, 4, "black"); s.box(x + 6, 76, 9, 1, "silver")
        s.box(x + 3, 82, 6, 2, "black"); s.box(x + 49, 82, 6, 2, "black")
    return s


def tvbox(w, h, f):
    """The moon over the sea, and a fin that swims by."""
    s, c = fit(w, h, "navy")
    s.sparse(0, 0, w, 70, "black"); s.box(0, 70, w, h - 70, "maroon"); s.box(0, 70, w, 1, "black"); s.box(0, 71, w, 1, "olive"); s.sparse(0, 74, w, h - 74, "black")
    x, y, tw, th = c - 56, 3, 112, 61
    s.box(x, y, tw, th, "black"); s.edge(x, y, tw, th, "gray", "black"); s.box(x + 3, y + 3, tw - 6, th - 7, "black")
    a0, b0, a1, sea, b1 = x + 3, y + 3, x + tw - 3, y + 31, y + th - 4
    s.box(a0, b0, a1 - a0, sea - b0, "navy"); s.box(a0, sea - 8, a1 - a0, 8, "navy", "teal")
    r = random.Random(8)
    for _ in range(26):
        s.dot(r.randrange(a0, a1), r.randrange(b0, sea - 8), r.choice(["white", "silver", "aqua"]))
    mx, my = c + 22, y + 15
    s.disc(mx, my, 9, 9, "yellow"); s.disc(mx - 1, my - 1, 7, 7, "white")
    for p, q in ((-3, -3), (-2, -3), (-3, -2), (3, 1), (2, 1), (3, 2), (-1, 4), (0, 4), (2, -5)):
        s.dot(mx + p, my + q, "silver")
    s.box(a0, sea, a1 - a0, b1 - sea, "navy", "blue"); s.box(a0, sea + 8, a1 - a0, b1 - sea - 8, "navy"); s.box(a0, sea, a1 - a0, 1, "aqua", "teal")
    p = f or 0
    for j in range(sea + 2, b1, 2):
        half = 3 + (j - sea) // 2
        for i in range(-half, half + 1):
            if (i * 7 + j * 5 + p * 3) % 5 < 2:
                s.dot(mx + i, j, "white" if abs(i) < half // 2 + 1 else "yellow")
    for k in range(16):
        i = a0 + (k * 29 + (k % 3) * p) % (a1 - a0 - 5)
        s.box(i, sea + 4 + k % 9 * 2 + k % 2, 4, 1, "teal")
    fx = c - 40 + (p * 4 if f is not None else 16)
    fy = sea + 15
    for j in range(13):
        left, right = fx + 11 - round((j / 12) ** 1.7 * 11) + (0 if j else 1), fx + 13 + round(2.5 * math.sin(j / 12 * 3.1)) * -1 + j // 4
        s.box(left, fy - 12 + j, max(2, right - left), 1, "black"); s.dot(max(left + 1, right - 1), fy - 12 + j, "silver")
    s.box(fx - 5, fy + 1, 26, 1, "white", "aqua"); s.box(fx - 9, fy + 3, 20, 1, "aqua", "navy")
    s.box(c - 5, 64, 10, 5, "black"); s.box(c - 18, 68, 36, 3, "black"); s.box(c - 17, 68, 34, 1, "gray")
    s.box(c + 24, 69, 34, 11, "black"); s.box(c + 25, 70, 32, 9, "gray"); s.box(c + 25, 70, 32, 1, "white"); s.box(c + 25, 74, 32, 5, "black", "gray"); s.box(c + 28, 76, 12, 1, "black")
    s.box(c + 51, 75, 3, 2, "lime" if p % 4 < 2 else "green")
    s.box(c - 50, 75, 26, 6, "black"); s.box(c - 49, 75, 24, 1, "silver"); s.box(c - 47, 77, 2, 2, "red")
    for k in range(4):
        s.dot(c - 42 + k * 3, 77, "white"); s.dot(c - 42 + k * 3, 79, "silver")
    return s


def coin(s, cx, cy, f):
    """A turning coin: it gets narrow, shows its edge and comes round again."""
    turn = math.cos((f or 0) * math.pi / 6)
    rx = max(3, round(21 * abs(turn)))
    s.disc(cx + 3, cy + 23, max(8, rx), 2, "gray")
    s.disc(cx + 2, cy, rx + 1, 22, "black"); s.disc(cx + 2, cy, rx, 21, "olive"); s.disc(cx, cy, rx + 1, 22, "black"); s.disc(cx, cy, rx, 21, "yellow")
    if rx < 6:
        s.box(cx - 1, cy - 18, 1, 36, "white"); return
    ring = max(2, round(17 * abs(turn)))
    s.disc(cx, cy, ring + 1, 18, "olive"); s.disc(cx, cy, ring, 17, "yellow")
    face = ["..##.##...", "..##.##...", "#########.", "##########", ".###...###", ".###...###", ".###...###", ".#######..", ".########.", ".###...###", ".###...###", ".###...###", "##########", "#########.", "..##.##...", "..##.##..."]
    k = abs(turn)
    for j, row in enumerate(face):
        for i in range(round(20 * k)):
            if row[min(9, int(i / (20 * k) * 10))] == "#":
                s.box(cx - round(10 * k) + i, cy - 14 + round(j * 1.75), 1, 2, "black")
    if k > .8:
        for j in range(9):
            s.dot(cx - 15 + j // 3, cy - 5 - j, "white"); s.dot(cx - 14 + j // 3, cy - 5 - j, "white")
