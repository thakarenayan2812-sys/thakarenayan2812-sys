"""Draws the retro computer artwork for the profile README.

    python scripts/generate.py            # redraw everything
    python scripts/generate.py --daily    # only the printout (what the daily Action runs)

Standard library only. Edit the settings below to change the text.
"""
import calendar
import json
import os
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

import character

USER = "thakarenayan2812-sys"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
IST = timezone(timedelta(hours=5, minutes=30))

# ---------------------------------------------------------------- settings
PROMPT = "nayan@pune:~$ "
SESSION = [  # (command, output lines, text size)
    ("whoami", ["Nayan Thakare"], 72),
    ("cat about.txt", ["Computer Engineering student at VIT Pune.",
                       "I build mobile apps, web apps and hardware."], 32),
    ("ls clubs", ["GDG   MLSC   C-Cube"], 32),
    ("cat looking_for.txt", ["Internships, hackathon teams and people",
                             "who like building things."], 32),
]
BUBBLES = ["Hi there!", "Pick a disk below"]  # what the character says, in turn
KEYBOARD = [["Python", "C", "Dart", "JavaScript", "SQL"],
            ["Flutter", "Flask", "Firebase", "MySQL"],
            ["HTML", "CSS", "Supabase", "ESP32", "Git"]]
DISKS = [  # file, name, two lines, built with, body, shade, sticker stripe
    ("arbora", "ARBORA", ("Keeps track of the", "health of city trees"), "Flask, MySQL", "#2f6f5e", "#235548"),
    ("skypointer", "SkyPointer", ("Guides a telescope to", "stars and planets"), "Flutter, ESP32", "#2c4a7c", "#20385f"),
    ("hobbyhub", "HobbyHub AI", ("Swaps screen time for", "a real hobby"), "Flutter, team of 4", "#b5532f", "#8f3f22"),
    ("surat-aur-sur", "Surat aur Sur", ("Plays music to match", "the mood on your face"), "Flask, Spotify", "#7b3b57", "#5d2b41"),
    ("traceline", "Traceline", ("Finds people indoors", "with a few anchors"), "JavaScript, team of 4", "#3d3f45", "#2b2d32"),
    ("portfolio", "Portfolio App", ("My work, in bold", "Bauhaus shapes"), "Flutter", "#c08a1e", "#987015"),
]
KEYS = [("linkedin", "LinkedIn", 214), ("email", "Email", 164)]
HIDE = {USER, "PersonnelCare", "KHANA-KHABAR-WEB", "khana_khabar_app", "Traceline-Workstream-D"}
NAMES = {"hobby_hubv2": "HobbyHub AI", "sky_pointer": "SkyPointer", "portfolio_app": "Portfolio App",
         "surat-aur-sur": "Surat aur Sur", "traceline": "Traceline", "KHANA-KHABAR": "Khana Khabar",
         "hobbyhub-ai-website": "HobbyHub AI website"}
TIPS = [  # one per day, in order
    "git commit before you try the clever idea.",
    "Read the error message twice. It is usually right.",
    "If it works and you do not know why, find out why.",
    "Print the value. Do not guess the value.",
    "Name it properly now or explain it forever.",
    "Keep passwords and keys out of your code.",
    "Small commits are easy to undo.",
    "Check the wiring before you blame the code.",
    "Test it on a real phone.",
    "Explain the bug out loud. It often fixes itself.",
    "Delete code you do not need. Git remembers it.",
    "Take a break. The bug will still be there.",
]

# ---------------------------------------------------------------- text as shapes
FONT = json.loads((Path(__file__).parent / "glyphs.json").read_text(encoding="utf8"))
GLYPHS, ADV = FONT["glyphs"], FONT["advance"] / 1000


class Text:
    """Draws letters as shapes, so the pixel font shows on every device."""

    def __init__(self):
        self.used = set()

    def line(self, s, x, y, size, attrs="", each=None):
        k, out = size / 1000, []
        for i, ch in enumerate(s):
            if ch == " ":
                continue
            if ch not in GLYPHS:
                ch = "?"
            self.used.add(ch)
            extra = each(i) if each else ""
            out.append(f'<use href="#g{ord(ch)}" x="{i * 400}"{extra}/>')
        return f'<g transform="translate({x:g} {y:g}) scale({k:g} {-k:g})" {attrs}>{"".join(out)}</g>'

    def defs(self):
        return "".join(f'<path id="g{ord(c)}" d="{GLYPHS[c]}"/>' for c in sorted(self.used))


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def save(name, w, h, label, body, defs="", css=""):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
           f'aria-label="{esc(label)}"><title>{esc(label)}</title>'
           f'{"<style>" + css + "</style>" if css else ""}<defs>{defs}</defs>{body}</svg>\n')
    OUT.mkdir(exist_ok=True)
    (OUT / name).write_text(svg, encoding="utf8")


# ---------------------------------------------------------------- the computer
def keyboard(t, presses):
    """Skill keys. `presses` are the moments a letter is typed, shared out between the keys."""
    top, left, width, gap, out, n = 872, 62, 776, 8, [], 0
    total = sum(len(r) for r in KEYBOARD)

    def cap(x, y, w, word="", when=(), h=44, top_col="#ece4cf", side="#a5987a"):
        anim = f' class="kp" style="animation:{",".join(f"press .13s {a:.2f}s" for a in when)}"' if when else ""
        label = t.line(word, x + (w - len(word) * 28 * ADV) / 2, y + 28, 28, 'fill="#3b3426"') if word else ""
        return (f'<rect x="{x:g}" y="{y + 4}" width="{w:g}" height="{h}" rx="6" fill="{side}"/>'
                f'<g{anim}><rect x="{x:g}" y="{y}" width="{w:g}" height="{h - 3}" rx="6" fill="#cbbf9f"/>'
                f'<rect x="{x + 4:g}" y="{y + 1}" width="{w - 8:g}" height="{h - 11}" rx="5" fill="{top_col}"/>{label}</g>')

    for i in range(12):  # small function keys, the first one orange
        w = (width - 11 * gap) / 12
        out.append(cap(left + i * (w + gap), top, w, h=26, **({"top_col": "#e58b3a", "side": "#8f5420"} if i == 0 else {"top_col": "#d6ccb2"})))
    y = top + 38
    for r, row in enumerate(KEYBOARD):
        side = 44 + r * 14  # blank keys at both ends, wider on each row like a real keyboard
        need = [len(w) * 28 * ADV + 30 for w in row]
        grow = (width - 2 * side - gap * (len(row) + 1) - sum(need)) / len(row)
        out.append(cap(left, y, side, top_col="#d6ccb2"))
        x = left + side + gap
        for w, word in zip(need, row):
            out.append(cap(x, y, w + grow, word, presses[(n * 5) % total::total]))
            x += w + grow + gap
            n += 1
        out.append(cap(x, y, side, top_col="#d6ccb2"))
        y += 54
    out.append(cap(left + 190, y, width - 380, top_col="#ece4cf"))
    return (f'<path d="M50 850H850a16 16 0 0 1 16 14l22 252a18 18 0 0 1-18 20H30a18 18 0 0 1-18-20L34 864a16 16 0 0 1 16-14Z" fill="#a99c7b"/>'
            f'<path d="M50 846H850a16 16 0 0 1 16 14l22 246a18 18 0 0 1-18 20H30a18 18 0 0 1-18-20L34 860a16 16 0 0 1 16-14Z" fill="#dfd5bc" stroke="#8c8064" stroke-width="2"/>'
            f'<rect x="50" y="862" width="800" height="250" rx="12" fill="#8f8367"/>{"".join(out)}')


def computer():
    t, body, presses, clock, y = Text(), [], [], 1.4, 122
    x0, size = 104, 32
    cw = size * ADV

    def prompt(at, y):
        return t.line(PROMPT, x0, y, size, f'class="o dim" style="animation-delay:{at:.2f}s"')

    for cmd, lines, big in SESSION:
        body.append(prompt(clock, y))
        clock += 0.45
        start, px = clock, x0 + len(PROMPT) * cw
        body.append(t.line(cmd, px, y, size, each=lambda i, s=start: f' class="o" style="animation-delay:{s + i * .085:.2f}s"'))
        for i in range(len(cmd)):  # the cursor runs ahead of the typing
            presses.append(start + i * .085)
            body.append(f'<rect class="k" x="{px + (i + 1) * cw:g}" y="{y - 23}" width="{cw - 1:g}" height="27" style="animation-delay:{start + i * .085:.2f}s"/>')
        clock += len(cmd) * .085 + .3
        y += 58 if big > size else 36
        for ln in lines:
            body.append(t.line(ln, x0, y, big, f'class="o hot" style="animation-delay:{clock:.2f}s"'))
            clock += .12
            y += 34
        y += 18
        clock += .45
    body.append(prompt(clock, y))
    body.append(f'<g class="o" style="animation-delay:{clock:.2f}s"><rect class="b" x="{x0 + len(PROMPT) * cw:g}" y="{y - 23}" width="{cw - 1:g}" height="27"/></g>')

    screen = "M88 62 Q450 46 812 62 Q832 64 834 84 Q846 330 834 576 Q832 596 812 598 Q450 614 88 598 Q68 596 66 576 Q54 330 66 84 Q68 64 88 62Z"
    badge = t.line("DYNAMO", 84, 668, 36, 'fill="#5b5142"')
    vents = "".join(f'<rect x="{560 + i * 15}" y="648" width="6" height="26" rx="3" fill="#8f8367"/>' for i in range(10))

    # speech bubble: text swaps every few seconds
    bub, bw = [], max(len(b) for b in BUBBLES) * 30 * ADV + 40
    for i, words in enumerate(BUBBLES):
        bub.append(f'<g class="say{i + 1}">' + t.line(words, 640 - bw + (bw - len(words) * 30 * ADV) / 2, 78, 30, 'fill="#29241c"') + "</g>")
    bx = 640 - bw
    bubble = (f'<g class="o" style="animation-delay:.8s"><path d="M{bx + 10:g} 44H630a10 10 0 0 1 10 10v12l22 12-22 6v4a10 10 0 0 1-10 10H{bx + 10:g}a10 10 0 0 1-10-10V54a10 10 0 0 1 10-10Z" '
              f'fill="#f4f0e4" stroke="#8c8064" stroke-width="2"/>{"".join(bub)}</g>')
    person = f'<g transform="translate(680 26)">{character.waving(5, "sit")}</g>'

    keys_art = keyboard(t, presses)
    defs = f"""{t.defs()}<linearGradient id="case" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e0d6bd"/><stop offset=".85" stop-color="#cbbf9f"/><stop offset="1" stop-color="#a99c7b"/></linearGradient>
<radialGradient id="tube" cx=".5" cy=".45" r=".75"><stop offset="0" stop-color="#3a2208"/><stop offset=".6" stop-color="#1f1204"/><stop offset="1" stop-color="#0c0601"/></radialGradient>
<linearGradient id="glare" x1="0" y1="0" x2=".6" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".13"/><stop offset=".45" stop-color="#fff" stop-opacity="0"/></linearGradient>
<linearGradient id="sweep" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffb648" stop-opacity="0"/><stop offset=".7" stop-color="#ffb648" stop-opacity=".08"/><stop offset="1" stop-color="#ffb648" stop-opacity="0"/></linearGradient>
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1.5" fill="#000" opacity=".28"/></pattern>
<clipPath id="glass"><path d="{screen}"/></clipPath>"""
    css = """.o{animation:on .01s linear backwards}@keyframes on{from{opacity:0}to{opacity:1}}
.k{opacity:0;animation:tick .085s step-end}@keyframes tick{from{opacity:1}to{opacity:0}}
.b{animation:blink 1.1s step-end infinite}@keyframes blink{50%{opacity:0}}
.s{animation:roll 7s linear infinite}@keyframes roll{from{transform:translateY(-160px)}to{transform:translateY(620px)}}
.p{animation:warm .8s ease-out backwards}@keyframes warm{from{opacity:0}to{opacity:1}}
@keyframes press{0%,60%{transform:translateY(5px)}}
.say1{opacity:0;animation:a1 8s step-end infinite}.say2{animation:a2 8s step-end infinite}@keyframes a1{0%{opacity:1}45%{opacity:0}}@keyframes a2{0%{opacity:0}45%{opacity:1}}
.ink{fill:#ffb648;stroke:#ff8a1c;stroke-opacity:.28;stroke-width:46;paint-order:stroke}.ink rect{stroke:none}.dim{fill:#d08a2e}.hot{fill:#ffd58a}
""" + character.CSS + "@media (prefers-reduced-motion:reduce){*{animation:none!important}.s{display:none}" + character.STILL + "}"
    art = f"""<g transform="translate(0 162)"><path d="M150 700h600l22 34H128z" fill="#9c9072"/><rect x="104" y="730" width="692" height="16" rx="8" fill="#b9ad8c"/>
<rect x="14" y="10" width="872" height="696" rx="30" fill="url(#case)"/><rect x="14" y="10" width="872" height="696" rx="30" fill="none" stroke="#8c8064" stroke-width="2"/>
<rect x="40" y="32" width="820" height="596" rx="34" fill="#b3a683"/><rect x="48" y="40" width="804" height="580" rx="30" fill="#554b38"/>
<path d="{screen}" fill="url(#tube)" stroke="#120b03" stroke-width="5"/>
<g clip-path="url(#glass)"><g class="ink p">{"".join(body)}</g><rect class="s" y="0" width="900" height="150" fill="url(#sweep)"/><rect width="900" height="660" fill="url(#scan)"/><path d="{screen}" fill="url(#glare)"/></g>
{badge}{vents}<circle cx="800" cy="661" r="20" fill="#a99c7b" stroke="#8c8064" stroke-width="2"/><rect x="797" y="644" width="6" height="16" rx="3" fill="#5b5142"/>
<circle cx="746" cy="661" r="9" fill="#ff9d2e" opacity=".3"/><circle cx="746" cy="661" r="5" fill="#ffa93f"/></g>
<g transform="translate(0 82)">{keys_art}</g>{bubble}{person}"""
    label = ("A pixel Nayan waves from the top of an old amber computer. The screen reads: "
             + " ".join(" ".join(" ".join(l).split()) for _, l, _ in SESSION)
             + " The keyboard shows his skills: " + ", ".join(k for r in KEYBOARD for k in r) + ".")
    save("computer.svg", 900, 1226, label, art, defs, css)


def walker():
    css = (character.CSS + ".go{animation:go 15s linear -4s infinite}@keyframes go{from{transform:translateX(-120px)}to{transform:translateX(900px)}}"
           "@media (prefers-reduced-motion:reduce){*{animation:none!important}.go{transform:translateX(380px)}" + character.STILL + "}")
    art = (f'<path d="M10 143H850" stroke="#8c8064" stroke-width="4" stroke-dasharray="4 8"/>'
           f'<g class="go"><g transform="translate(0 10)">{character.walking(4)}</g></g>')
    save("walk.svg", 860, 150, "Pixel Nayan walks past carrying a floppy disk", art, "", css)


def wave():
    css = character.CSS + "@media (prefers-reduced-motion:reduce){*{animation:none!important}" + character.STILL + "}"
    save("wave.svg", 92, 146, "Pixel Nayan waving goodbye", f'<g transform="translate(9 5)">{character.waving(4, "stand")}</g>', "", css)


# ---------------------------------------------------------------- floppy disks
def disks():
    for file, name, about, tech, body, shade in DISKS:
        t = Text()
        words = (t.line(name, 38, 184, 40) + t.line(about[0], 38, 216, 25) + t.line(about[1], 38, 240, 25)
                 + t.line(tech, 38, 274, 25, 'fill="#7a6d58"'))
        lines = "".join(f'<path d="M38 {y}H262" stroke="#b9c7cc" stroke-width="1"/>' for y in (192, 222, 246, 280))
        art = f"""<path d="M14 6H270L294 30V286a8 8 0 0 1-8 8H14a8 8 0 0 1-8-8V14a8 8 0 0 1 8-8Z" fill="{body}"/>
<path d="M6 284v2a8 8 0 0 0 8 8h272a8 8 0 0 0 8-8v-2a8 8 0 0 1-8 8H14a8 8 0 0 1-8-8Z" fill="{shade}"/>
<path d="M66 6h160v98a6 6 0 0 1-6 6H72a6 6 0 0 1-6-6Z" fill="{shade}"/>
<path d="M84 6h132v92a5 5 0 0 1-5 5H89a5 5 0 0 1-5-5Z" fill="#c3c7c9"/><path d="M84 6h132v8H84Z" fill="#e3e6e7"/>
<rect x="170" y="22" width="30" height="64" rx="3" fill="{shade}"/>
<path d="M26 134a6 6 0 0 1 6-6h236a6 6 0 0 1 6 6V294H26Z" fill="#f4f0e4"/><path d="M26 134a6 6 0 0 1 6-6h236a6 6 0 0 1 6 6v12H26Z" fill="{body}" opacity=".75"/>
<rect x="12" y="262" width="9" height="12" fill="{shade}"/><rect x="279" y="262" width="9" height="12" fill="{shade}"/>{lines}<g fill="#29241c">{words}</g>"""
        save(f"disk-{file}.svg", 300, 300, f"{name}: {about[0]} {about[1]}. Built with {tech}.", art, t.defs())


# ---------------------------------------------------------------- keyboard keys
def keys():
    for file, text, w in KEYS:
        t = Text()
        word = t.line(text, (w - len(text) * 38 * ADV) / 2, 44, 38, 'fill="#3b3426"')
        save(f"key-{file}.svg", w, 76, text,
             f'<rect x="2" y="4" width="{w - 4}" height="70" rx="9" fill="#a5987a"/><rect x="2" y="2" width="{w - 4}" height="64" rx="9" fill="#cbbf9f"/>'
             f'<rect x="10" y="4" width="{w - 20}" height="54" rx="7" fill="#ece4cf"/>{word}', t.defs())


# ---------------------------------------------------------------- daily printout
def latest_work():
    req = urllib.request.Request(f"https://api.github.com/users/{USER}/repos?per_page=100&sort=pushed&type=owner",
                                 headers={"Accept": "application/vnd.github+json", "User-Agent": USER})
    if os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(req, timeout=30) as r:
        repos = json.load(r)
    rows = [(NAMES.get(x["name"], x["name"]), datetime.fromisoformat(x["pushed_at"].replace("Z", "+00:00")).astimezone(IST))
            for x in repos if not (x["private"] or x["fork"] or x["archived"] or x["name"] in HIDE or not x["size"])]
    return sorted(rows, key=lambda r: r[1], reverse=True)[:5]


def printout(rows, now):
    t, W, H, g = Text(), 860, 340, []
    stripes = "".join(f'<rect x="44" y="{y}" width="772" height="32" fill="#dcebdc"/>' for y in range(26, H - 20, 64))
    holes = "".join(f'<circle cx="{x}" cy="{y}" r="6.5"/>' for x in (22, W - 22) for y in range(26, H - 10, 32))
    tear = "M0 6 " + " ".join(f"L{x + 5} 0 L{x + 10} 6" for x in range(0, W, 10)) + f" V{H - 6} " + " ".join(
        f"L{x - 5} {H} L{x - 10} {H - 6}" for x in range(W, 0, -10)) + "Z"
    y0, step = 50, 32
    g.append(t.line("Latest work", 70, y0, 34))
    for i, (name, when) in enumerate(rows):
        date = f"{when.day:>2} {when:%b}"
        name = name if len(name) <= 26 else name[:23] + "..."
        dots = "." * (29 - len(name))
        g.append(t.line(name, 70, y0 + step * (i + 2), 30))
        g.append(t.line(dots, 70 + (len(name) + .5) * 12, y0 + step * (i + 2), 30, 'fill="#a3a79c"'))
        g.append(t.line(date, 70 + 30.5 * 12, y0 + step * (i + 2), 30))
    cx, cw = 548, 34
    g.append(t.line(f"{now:%B %Y}", cx, y0, 34))
    for i, d in enumerate(("Mo", "Tu", "We", "Th", "Fr", "Sa", "Su")):
        g.append(t.line(d, cx + i * cw, y0 + step, 28, 'fill="#7d8278"'))
    for r, week in enumerate(calendar.Calendar().monthdayscalendar(now.year, now.month)):
        for c, d in enumerate(week):
            if not d:
                continue
            x, y = cx + c * cw, y0 + step * (r + 2)
            if d == now.day:
                g.append(f'<rect x="{x - 5}" y="{y - 22}" width="33" height="29" rx="2" fill="#2d2f33"/>' + t.line(f"{d:>2}", x, y, 28, 'fill="#fff"'))
            else:
                g.append(t.line(f"{d:>2}", x, y, 28))
    tip = TIPS[now.toordinal() % len(TIPS)]
    g.append(t.line("Tip of the day: " + tip, 70, y0 + step * 8, 28))
    art = (f'<path d="{tear}" fill="#fbfaf4"/><g clip-path="url(#paper)">{stripes}</g><g fill="#8b8f86" opacity=".55">{holes}</g>'
           f'<path d="M44 6V{H - 6}M{W - 44} 6V{H - 6}" stroke="#c9ccc2" stroke-dasharray="3 5"/>'
           f'<path d="{tear}" fill="none" stroke="#c9ccc2"/><g fill="#2d2f33">{"".join(g)}</g>')
    label = (f"Printout for {now.day} {now:%B %Y}. Latest work: " + ", ".join(f"{n} on {w.day} {w:%b}" for n, w in rows) + f". Tip of the day: {tip}")
    save("printout.svg", W, H, label, art, t.defs() + f'<clipPath id="paper"><path d="{tear}"/></clipPath>')


if __name__ == "__main__":
    if "--daily" not in sys.argv:
        computer()
        walker()
        disks()
        keys()
        wave()
    if "--no-network" not in sys.argv:
        printout(latest_work(), datetime.now(IST))
