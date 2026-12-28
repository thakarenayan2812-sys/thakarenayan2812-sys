"""The little pixel Nayan. Each letter in the maps below is one coloured square."""

INK = {
    "K": "#1c1815", "h": "#43372f",                    # hair
    "S": "#c08a60", "s": "#9c6a45", "b": "#2a201a",    # skin, brows
    "e": "#17120f", "w": "#ffffff", "m": "#6e3a2c",    # eyes, mouth
    "J": "#25272c", "j": "#454952",                    # jacket
    "T": "#168a84", "t": "#0f6865", "N": "#e6eaec",    # t-shirt, pendant
    "P": "#3d4350", "p": "#2d323c",                    # trousers
    "W": "#f3f0e8", "g": "#b9b4a6",                    # shoes
    "B": "#15161a", "c": "#5a5f69",                    # backpack
    "D": "#b5532f", "d": "#8f3f22", "M": "#c3c7c9", "L": "#f4f0e4",  # floppy disk
}
EDGE = "#efe6cf"  # sticker outline, so he shows up in dark mode too

HEAD = """
....KKKKKKK....
..KKKhhKKKKKK..
.KKhhKKKKhhKKK.
.KhKKKKKKKKhKKK
KKKKKKhKKKKKKKK
KKKKKKKKKKKKKKK
KKKKKKKKKKSKKKK
.KKSKKSKKSSSKK.
.KSSSSSSSSSSSK.
.SSSbbSSSbbSSS.
.SSSeSSSSSeSSS.
.sSSeSSSSSeSSs.
..SSSSSsSSSSS..
..SSSmSSSmSSS..
...SSSmmmSSS...
....SSSSSSS....
......sss......
"""
TORSO = """
...JJJTTTJJJ...
.JJJJjTTTjJJJJ.
JJJJJjNTNjJJJJJ
JJJJJjTNTjJJJJJ
JJJJJjTNTjJJJJJ
.JJJJjTTTjJJJJ.
.JJJJjTTTjJJJJ.
.JJJJjTTTjJJJJ.
.JJJJjTTTjJJJJ.
.JJJJjtttjJJJJ.
"""
LEGS = """
...PPPPPPPPP...
...PPPPpPPPP...
...PPPP.PPPP...
...PPPP.PPPP...
...PPPP.PPPP...
...PPPP.PPPP...
...pppp.pppp...
..WWWWW.WWWWW..
..ggggg.ggggg..
"""
LAP = """
..PPPPPpPPPPP..
..PPPPPpPPPPP..
..ppppp.ppppp..
"""
SHIN = """
PPPP.
PPPP.
PPPP.
pppp.
WWWWW
ggggg
"""
ARM = """
JJ.
JJ.
JJ.
JJJ
JJJ
SSS
.S.
"""
WAVE1 = """
.S.SS
SSSSS
.SSS.
.JJJ.
.JJJ.
.JJJ.
JJJJ.
JJJ..
JJ...
"""
WAVE2 = """
...S.SS
..SSSSS
...SSS.
..JJJ..
..JJJ..
.JJJ...
JJJJ...
JJJ....
JJ.....
"""
SIDE = """
.....KKKKKKK....
...KKKhhKKKKK...
..KKhhKKKhKKKK..
..KKKKKKKKKKKKK.
.KKKKKKKKKKKKKK.
.KKKKKKKKKKSKSK.
.KKKKKKKKSSSSS..
.KKKKKKSSSbbSS..
..KKKSSSSSSSSS..
..KKKsSSSSSeSS..
...KSSSSSSSeSSS.
...SSSSSSSSSSS..
....SSSSSSSSmS..
.....SSSSSSmm...
.......sss......
"""
SIDE_BODY = """
..BB.JJJJJj.....
.BBBBJJJJJjT....
BBBBBJJJJJjTT...
BcccBJJJJJjTT...
BBBBBJJJJJjTT...
BBBBBJJJJJjTT...
BBBBBJJJJJjTT...
BcccBJJJJJjTT...
.BBBBJJJJJjtt...
.....JJJJJjt....
"""
CARRY = """
......DDMMMMD.
......DDMMdMDD
JJ....DDMMdMDD
JJJ...DDDDDDDD
JJJJJ.DLLLLLLD
.JJJJJSLLLLLLD
...JJSSLLLLLLD
......DLLLLLLD
"""
STEP = ["""
...PPPPPPPP....
...PPPPPPPPP...
..PPPPpPPPPP...
..PPPP..PPPPP..
.PPPP....PPPP..
.pppp....pppp..
WWWWW....WWWWW.
ggggg....ggggg.
""", """
...PPPPPPPP....
...PPPPPPPP....
...PPPPpPPP....
...pppPPPPP....
...pp.PPPPP....
..ppp.PPPP.....
.WWW..pppp.....
.gg...WWWWW....
......ggggg....
"""]


def put(cells, art, x, y):
    for r, row in enumerate(art.strip("\n").split("\n")):
        for c, ch in enumerate(row):
            if ch != ".":
                cells[(x + c, y + r)] = INK[ch]
    return cells


def draw(cells, px, edge=True):
    """Turn squares into SVG. Neighbours of the same colour are merged."""
    def runs(points):
        out, seen = [], set()
        for (x, y) in sorted(points, key=lambda p: (p[1], p[0])):
            if (x, y) in seen:
                continue
            n = 1
            while (x + n, y) in points and points[(x + n, y)] == points[(x, y)]:
                n += 1
            seen.update((x + i, y) for i in range(n))
            out.append((points[(x, y)], x, y, n))
        return out

    layers = []
    if edge:
        rim = {(x + a, y + b): EDGE for (x, y) in cells for a in (-1, 0, 1) for b in (-1, 0, 1)}
        layers.append(rim)
    layers.append(cells)
    svg = []
    for layer in layers:
        by = {}
        for col, x, y, n in runs(layer):
            by.setdefault(col, []).append(f"M{x * px:g} {y * px:g}h{n * px:g}v{px:g}h{-n * px:g}z")
        svg += [f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in by.items()]
    return f'<g shape-rendering="crispEdges">{"".join(svg)}</g>'


def blink(px, x=0, y=0, side=False):
    spots = [(11, 9)] if side else [(4, 10), (10, 10)]  # hide the top half of each eye
    return '<g class="shut">' + "".join(
        f'<rect x="{(x + a) * px:g}" y="{(y + b) * px:g}" width="{px:g}" height="{px:g}" fill="{INK["S"]}"/>' for a, b in spots) + "</g>"


def waving(px, lower):
    """Front view with a waving arm. `lower` is 'sit' or 'stand'. The seat or feet end at a known row."""
    body = {}
    if lower == "sit":
        put(body, LAP, 0, 26)
    else:
        put(body, LEGS, 0, 26)
    put(body, TORSO, 0, 17)
    put(body, ARM, -1, 19)
    put(body, HEAD, 0, 0)
    parts = [draw(body, px)]
    parts.append('<g class="w1">' + draw(put({}, WAVE1, 14, 10), px) + '</g><g class="w2">' + draw(put({}, WAVE2, 14, 10), px) + "</g>")
    parts.append(draw(put(put({}, TORSO, 0, 17), HEAD, 0, 0), px, edge=False) + blink(px))
    if lower == "sit":
        parts.append('<g class="l1">' + draw(put({}, SHIN, 2, 29), px) + '</g><g class="l2">' + draw(put({}, SHIN, 8, 29), px) + "</g>")
        parts.append(draw(put({}, LAP, 0, 26), px, edge=False))
    return "".join(parts)


def walking(px):
    frames = []
    for i, legs in enumerate(STEP):
        c = put({}, legs, 1, 25 - i)
        put(c, SIDE_BODY, 0, 15 - i)
        put(c, SIDE, 1, 0 - i)
        put(c, CARRY, 7, 17 - i)
        frames.append(f'<g class="f{i + 1}">{draw(c, px)}</g>')
    return "".join(frames)


CSS = """.w1,.f1{animation:a .5s step-end infinite}.w2,.f2{animation:b .5s step-end infinite}@keyframes a{0%{opacity:1}50%{opacity:0}}@keyframes b{0%{opacity:0}50%{opacity:1}}
.shut{opacity:0;animation:shut 4.3s step-end infinite}@keyframes shut{0%{opacity:0}94%{opacity:1}98%{opacity:0}}
.l1{animation:kick 1.3s step-end infinite}.l2{animation:kick 1.3s step-end -.65s infinite}@keyframes kick{0%{transform:translateY(0)}50%{transform:translateY(-5px)}}"""
STILL = ".w2,.f2,.shut{opacity:0}"  # when the viewer has animations turned off
