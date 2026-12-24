#!/usr/bin/env python3
"""Draws the page as one computer screen, cut into strips so that each part can be its own link.

    python3 draw.py

Every strip comes in a wide version and a narrow one for phones, moving and still.
"""
import pathlib
import subprocess
import tempfile
import scenes
from pixels import Screen

OUT = pathlib.Path(__file__).parent / "images"
SCALE = {423: 4, 200: 5}                       # dots are enlarged evenly, so they stay sharp on fine screens

HEAD = "Decloud your home"
HELLO = ["The things you buy shouldn't need somebody else's server to work. These free projects move them onto your own network, and each one has a guide.",
         "Pick one and try it at home. You can always go back to the way it was. If you get stuck, open an issue on GitHub."]
ME = ["Tyler Feldstein", "Cybersecurity architect,", "open to new work"]
ASK, ASK_SHORT = "What would you like to decloud?", "Decloud what?"
GITHUB = "https://github.com/tylerfeldstein/"
PROJECTS = [("grinder", "Your coffee grinder", "Give a Mahlkönig E64 WS its own Linux, new screens and a web app. It installs over Wi-Fi and takes an afternoon.", "Set up your grinder", "e64ws-open-firmware", 250),
            ("laundry", "Your washer and dryer", "See LG machines live in Home Assistant, without LG's cloud or an account. Setup takes about 15 minutes.", "Set up your laundry", "lg-laundry-local", 180),
            ("tvbox", "Your TV box", "Play your own films from Jellyfin in 4K and Dolby Vision. Made for the Ugoos AM9 Pro with CoreELEC.", "Set up your TV box", "moonfin-coreelec", 200)]
TIP = "These projects are free for everyone. If one of them helped you, you can leave a tip in Bitcoin. Pick an amount and scan the code with any wallet."
TIP_BUTTON = "Donate Bitcoin"


def deleting(s, x, y, w, f):
    """The dialog that throws the cloud away. Without a frame number it is almost done."""
    s.window(x, y, w, 88, "Deleting...")
    left, right, top = x + 14, x + w - 46, y + 23
    s.shape(left, top - 1, scenes.FOLDER)
    last = 15
    done = (f if f is not None else 11) / last
    for k in range(3):
        t = ((f if f is not None else 5) / 16 + k / 3) % 1
        cx = left + 30 + t * (right - left - 40)
        s.shape(round(cx), round(top + 12 - 44 * t * (1 - t)), scenes.CLOUD)
    s.shape(right, top - 1, scenes.BIN)
    s.text(x + 12, y + 53, "cloud, from “Your home”")
    s.sunken(x + 12, y + 69, w - 24, 12)
    for k in range(round(done * ((w - 28) // 8))):
        s.box(x + 15 + k * 8, y + 72, 6, 6, "navy")


def welcome(W, f):
    wide = W > 300
    x, w, pad = 6, W - 12, 12
    body = w - 2 * pad - 6
    probe = Screen(1, 1)
    size = 38 if wide else 30
    rows = [probe.wrap(p, body) for p in HELLO]
    text_h = sum(len(r) * 14 + 6 for r in rows)
    top = 8 + 20 + 6
    name_h = 50 if wide else 68
    dialog_h = 88
    h = top + name_h + text_h + 4 + (dialog_h + 6 if wide else dialog_h + 84) + 8
    s = Screen(W, h + 8)
    s.window(x, 8, w, h - 8, "Welcome")
    for k, line in enumerate([HEAD] if wide else HEAD.split(" ", 1)):
        s.text(x + pad + 2, top - 4 + k * 32, line, "black", size, True)
    y = top + name_h
    for r in rows:
        for line in r:
            s.text(x + pad + 3, y, line)
            y += 14
        y += 6
    for k, line in enumerate(ME):
        s.text(x + pad + 3, y + 4 + k * 14, line, bold=k == 0)
    if wide:
        dw = 236
        s.button(x + pad + 3, y + 60, 134, "About me", 24, True)
        deleting(s, x + w - dw - 10, y, dw, f)
    else:
        s.button(x + pad + 3, y + 52, body, "About me", 24, True)
        deleting(s, x + 7, y + 84, w - 14, f)
    return s


def project(i, W, f):
    """One row of the window with the projects. The first has its title bar, the last its lower edge."""
    wide = W > 300
    key, name, words, action = PROJECTS[i][:4]
    first, last = i == 0, i == len(PROJECTS) - 1
    x, w = 6, W - 12
    pw = 144 if wide else w - 22
    tx, tw = (x + 11 + pw + 14, w - pw - 38) if wide else (x + 13, w - 26)
    rows = Screen(1, 1).wrap(words, tw)
    row_h = 104 if wide else 92 + 8 + 16 + len(rows) * 14 + 38
    head = 25 if first else 0
    foot = 29 if last else 0
    s = Screen(W, head + row_h + foot)
    s.window(x, 0 if first else -30, w, (s.h - 8 if last else s.h + 10) + (0 if first else 30), ASK if wide else ASK_SHORT)
    s.box(x + 2, head if first else 0, w - 4, 4, "silver")
    s.box(x + 5, head - 2 if first else 0, w - 10, row_h + 2, "white")          # the white field runs through all rows
    s.line((x + 5, head - 2 if first else 0, x + 5, head + row_h - 1), "gray"); s.line((x + 6, head - 2 if first else 0, x + 6, head + row_h - 1), "black")
    s.line((x + w - 6, head - 2 if first else 0, x + w - 6, head + row_h - 1), "white"); s.line((x + w - 7, head - 2 if first else 0, x + w - 7, head + row_h - 1), "silver")
    if first:
        s.line((x + 5, head - 2, x + w - 6, head - 2), "gray"); s.line((x + 6, head - 1, x + w - 7, head - 1), "black")
    else:
        for i_ in range(x + 11, x + w - 11, 2):
            s.dot(i_, 0, "gray")
    y = head + 7
    s.box(x + 11, y, pw, 90, "black")
    s.im.paste(getattr(scenes, key)(pw - 2, 88, f).im, (x + 12, y + 1))
    ty = y + 1 if wide else y + 97
    s.text(tx, ty, name, bold=True)
    ty += 17
    for r in rows:
        s.text(tx, ty, r)
        ty += 14
    s.button(tx, y + 69 if wide else ty + 6, s.width(action) + 22 if wide else tw, action)
    if last:
        s.line((x + 5, head + row_h, x + w - 6, head + row_h), "white")
        s.edge(x + 5, head + row_h + 3, w - 10, 14, "gray", "white")
        s.box(x + 6, head + row_h + 4, w - 12, 12, "silver")
        s.text(x + 10, head + row_h + 3, "3 projects, 0 clouds")
    return s


def tip(W, f):
    wide = W > 300
    x, w = 6, W - 12
    tw = 190 if wide else w - 26
    rows = Screen(1, 1).wrap(TIP, tw if wide else tw)
    h = 23 + max(62, len(rows) * 14 + 14) + 6 if wide else 23 + 62 + len(rows) * 14 + 44
    s = Screen(W, h + 10 + 24)
    s.window(x, 0, w, h, "Bitcoin tip jar")
    if wide:
        scenes.coin(s, x + 42, 24 + (h - 26) // 2 - 1, f)
        ty = 23 + (h - 26 - len(rows) * 14) // 2
        for r in rows:
            s.text(x + 82, ty, r); ty += 14
        s.button(x + w - 119, 23 + (h - 26 - 28) // 2, 104, TIP_BUTTON, 28, True)
    else:
        scenes.coin(s, W // 2, 51, f)
        ty = 83
        for r in rows:
            s.text(x + 13, ty, r); ty += 14
        s.button(x + 13, ty + 6, tw, TIP_BUTTON, 26, True)
    b = s.h - 24                                                     # the taskbar
    s.box(0, b, W, 24, "silver"); s.line((0, b + 1, W, b + 1), "white")
    s.raised(3, b + 4, 50, 18)
    for i, c in enumerate(("teal", "red", "yellow", "blue")):
        s.box(8 + i % 2 * 5, b + 8 + i // 2 * 5, 4, 4, c)
    s.text(21, b + 6, "Start", bold=True)
    if wide:
        for i, t in enumerate(("Welcome", "What would...", "Bitcoin tip jar")):
            s.raised(58 + i * 92, b + 4, 89, 18); s.text(64 + i * 92, b + 6, t)
    cw = 58
    s.edge(W - cw - 3, b + 4, cw, 18, "gray", "white"); s.text(W - 3 - cw // 2, b + 6, "10:30 AM", middle=True)
    return s


def readme():
    """Writes README.md. The words in the pictures are repeated for people who cannot see them."""
    strips = [("welcome", "https://tylerfeldstein.us", " ".join([HEAD + ".", *HELLO, ME[0] + ".", ME[1], ME[2] + ". About me."]))]
    strips += [(key, GITHUB + repo, f"{name}. {words} {action}.") for key, name, words, action, repo, _ in PROJECTS]
    strips.append(("tip", "https://tylerfeldstein.us/?tip=1", f"Bitcoin tip jar. {TIP} {TIP_BUTTON}."))
    rows = [f'<a href="{url}"><picture><source media="(max-width: 600px) and (prefers-reduced-motion: reduce)" srcset="images/{n}-phone-still.png">'
            f'<source media="(max-width: 600px)" srcset="images/{n}-phone.webp"><source media="(prefers-reduced-motion: reduce)" srcset="images/{n}-still.png">'
            f'<img src="images/{n}.webp" width="100%" align="top" alt="{alt}"></picture></a>' for n, url, alt in strips]
    (OUT.parent / "README.md").write_text("<p>\n" + "\n".join(rows) + "\n</p>\n")


def save(name, draw, W, frames, ms, rest):
    small = "" if W > 300 else "-phone"
    k = SCALE[W]
    big = lambda s: s.im.resize((s.w * k, s.h * k), 0)
    size = draw(W, None).im.size
    big(draw(W, rest)).quantize(16).save(OUT / f"{name}{small}-still.png", optimize=True)
    with tempfile.TemporaryDirectory() as tmp:
        files = []
        for f in range(frames):
            big(draw(W, f)).save(f"{tmp}/{f:03}.png")
            files.append(f"{tmp}/{f:03}.png")
        subprocess.run(["img2webp", "-loop", "0", "-lossless", "-m", "4", "-d", str(ms), *files, "-o", str(OUT / f"{name}{small}.webp")], check=True, stdout=subprocess.DEVNULL)
    return name + small, size


if __name__ == "__main__":
    readme()
    from concurrent.futures import ThreadPoolExecutor
    jobs = []
    for W in SCALE:
        jobs.append(("welcome", welcome, W, 16, 140, None))
        for i, p in enumerate(PROJECTS):
            jobs.append((p[0], lambda W, f, i=i: project(i, W, f), W, {"grinder": 16, "laundry": 8, "tvbox": 16}[p[0]], p[5], {"grinder": None, "laundry": 1, "tvbox": 4}[p[0]]))
        jobs.append(("tip", tip, W, 12, 130, None))
    with ThreadPoolExecutor(5) as pool:
        for name, size in pool.map(lambda j: save(*j), jobs):
            print(name, size)
