#!/usr/bin/env python3
"""Generate the graphics of the profile README.

Usage:
    python3 -m venv .venv && .venv/bin/pip install -r assets/requirements.txt
    .venv/bin/python assets/build.py            # write assets/*.svg
    .venv/bin/python assets/build.py --fetch    # refresh assets/data/stats.json first (needs gh)
    .venv/bin/python assets/build.py --preview  # also write assets/_render/preview.html

Every graphic is written four times: wide and narrow composition, light and
dark theme. Text is set in Fira Sans (assets/fonts, SIL OFL) and converted to
outlines, because GitHub serves README images without access to web fonts.
"""
from __future__ import annotations

import argparse
import base64
import datetime as dt
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ASSETS = Path(__file__).resolve().parent
FONTS = ASSETS / "fonts"
SRC = ASSETS / "src"
DATA = ASSETS / "data"
LOGIN = "arn0ld87"

# --------------------------------------------------------------------------
# Tokens
# --------------------------------------------------------------------------
THEMES = {
    "light": {
        "ground": "#FFFFFF",   # GitHub light canvas
        "ink": "#111827",
        "ink2": "#4B5565",
        "l1": "#0B63CE",       # Linie 1, Infrastruktur
        "l2": "#00875F",       # Linie 2, Lokal statt Cloud
        "l3": "#C8500A",       # Linie 3, Lernen
        "on_line": "#FFFFFF",  # numerals on line badges
    },
    "dark": {
        "ground": "#0D1117",   # GitHub dark canvas
        "ink": "#EEF0F5",
        "ink2": "#A3A9B8",
        "l1": "#4D9BFF",
        "l2": "#2BC48A",
        "l3": "#FF8552",
        "on_line": "#0D1117",
    },
}
NOTICE = "#FFD400"      # yellow notice plate, same in both themes
NOTICE_INK = "#111827"
CASE = "#070B14"        # photo case backing, matches the photo's own black
EASE = "cubic-bezier(.22,1,.36,1)"
STROKE = 10             # line weight
MONTHS = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli",
          "August", "September", "Oktober", "November", "Dezember"]


# --------------------------------------------------------------------------
# Type: shape with HarfBuzz, draw outlines with fontTools
# --------------------------------------------------------------------------
def num(v: float) -> str:
    return f"{v:.1f}".rstrip("0").rstrip(".")


class Face:
    def __init__(self, filename: str):
        path = FONTS / filename
        self.tt = TTFont(path)
        self.glyphs = self.tt.getGlyphSet()
        self.upem = self.tt["head"].unitsPerEm
        self.hb = hb.Font(hb.Face(path.read_bytes()))

    def shape(self, text: str, tnum: bool = False):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf, {"kern": True, "liga": True, "tnum": tnum})
        return [
            (self.tt.getGlyphName(info.codepoint), pos.x_advance, pos.x_offset, pos.y_offset)
            for info, pos in zip(buf.glyph_infos, buf.glyph_positions)
        ]

    def width(self, text: str, size: float, tnum: bool = False) -> float:
        return sum(g[1] for g in self.shape(text, tnum)) * size / self.upem

    def draw(self, text: str, x: float, y: float, size: float, fill: str,
             anchor: str = "start", tnum: bool = False, rotate: float | None = None) -> str:
        shaped = self.shape(text, tnum)
        k = size / self.upem
        width = sum(g[1] for g in shaped) * k
        ox = x - {"start": 0, "middle": width / 2, "end": width}[anchor]
        pen = SVGPathPen(self.glyphs, ntos=num)
        cursor = 0
        for name, advance, dx, dy in shaped:
            self.glyphs[name].draw(TransformPen(pen, (k, 0, 0, -k, ox + (cursor + dx) * k, y - dy * k)))
            cursor += advance
        turn = f' transform="rotate({num(rotate)} {num(x)} {num(y)})"' if rotate else ""
        return f'<path d="{pen.getCommands()}" fill="{fill}"{turn}/>'


SEMI = Face("FiraSans-SemiBold.ttf")
MED = Face("FiraSans-Medium.ttf")


# --------------------------------------------------------------------------
# Map primitives
# --------------------------------------------------------------------------
def _toward(a, b, dist):
    length = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
    t = min(dist / length, 0.5)
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def route(points, color: str, cls: str = "", radius: float = 18, width: float = STROKE) -> str:
    """A line as a polyline with filleted corners."""
    d = [f"M{num(points[0][0])} {num(points[0][1])}"]
    for i in range(1, len(points) - 1):
        a = _toward(points[i], points[i - 1], radius)
        b = _toward(points[i], points[i + 1], radius)
        d.append(f"L{num(a[0])} {num(a[1])}Q{num(points[i][0])} {num(points[i][1])} {num(b[0])} {num(b[1])}")
    d.append(f"L{num(points[-1][0])} {num(points[-1][1])}")
    # --l is the path length (polyline, an upper bound); without CSS variables the line stays solid
    length = sum(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5 for a, b in zip(points, points[1:]))
    shape = (f'<path d="{"".join(d)}" fill="none" stroke="{color}" stroke-width="{num(width)}" '
             f'stroke-linecap="round" stroke-linejoin="round"')
    if not cls:
        return shape + "/>"
    # a faint copy underneath keeps the whole map visible while the top copy draws
    return f'{shape} stroke-opacity=".35"/>{shape} class="ln {cls}" style="--l:{length:.0f}"/>'


def station(x, y, t, r: float = 7.5) -> str:
    return f'<circle cx="{num(x)}" cy="{num(y)}" r="{num(r)}" fill="{t["ground"]}" stroke="{t["ink"]}" stroke-width="4"/>'


def interchange(x, y, t, w: float = 22, h: float = 36) -> str:
    return (f'<rect x="{num(x - w / 2)}" y="{num(y - h / 2)}" width="{num(w)}" height="{num(h)}" rx="{num(w / 2)}" '
            f'fill="{t["ground"]}" stroke="{t["ink"]}" stroke-width="4"/>')


def badge(x, y, n: int, t, size: float = 40) -> str:
    """Line badge, the signature mark: a rounded square with the line number."""
    color = t[f"l{n}"]
    rect = f'<rect x="{num(x)}" y="{num(y)}" width="{num(size)}" height="{num(size)}" rx="{num(size * .2)}" fill="{color}"/>'
    digit = SEMI.draw(str(n), x + size / 2, y + size * .5 + size * .225, size * .65, t["on_line"], "middle")
    return rect + digit


def plate(x, y, text: str, size: float, anchor: str = "start", pad_x: float = 14, height: float | None = None) -> str:
    """Yellow notice plate with black type."""
    height = height or round(size * 2)
    width = SEMI.width(text, size) + 2 * pad_x
    left = x - {"start": 0, "end": width}[anchor]
    rect = f'<rect x="{num(left)}" y="{num(y)}" width="{num(width)}" height="{num(height)}" rx="6" fill="{NOTICE}"/>'
    return rect + SEMI.draw(text, left + pad_x, y + height / 2 + size * .345, size, NOTICE_INK)


def photo_case(x, y, w, h, image: Path, clip_id: str, radius: float = 14) -> str:
    data = base64.b64encode(image.read_bytes()).decode()
    return (f'<clipPath id="{clip_id}"><rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" rx="{radius}"/></clipPath>'
            f'<g clip-path="url(#{clip_id})"><rect x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" fill="{CASE}"/>'
            f'<image href="data:image/jpeg;base64,{data}" x="{num(x)}" y="{num(y)}" width="{num(w)}" height="{num(h)}" '
            f'preserveAspectRatio="xMidYMid slice"/></g>')


DRAW_CSS = (
    "<style>"
    f".ln{{stroke-dasharray:var(--l);animation:draw 1.1s {EASE} backwards}}"
    ".b{animation-delay:.12s}.c{animation-delay:.24s}"
    "@keyframes draw{from{stroke-dashoffset:var(--l)}}"
    "@media (prefers-reduced-motion:reduce){.ln{animation:none}}"
    "</style>"
)


def svg(w: int, h: int, label: str, body: str, css: str = "") -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{label}"><title>{label}</title>{css}{body}</svg>\n')


# --------------------------------------------------------------------------
# Hero: the network map
# --------------------------------------------------------------------------
HERO_LABEL = (
    "Liniennetz von Alexander Schneider, angehender Fachinformatiker für Systemintegration in Leipzig, "
    "offen für Angebote. Linie 1 Infrastruktur führt über homelab und Blog zu Arbeitgebern, "
    "Linie 2 Lokal statt Cloud über agora, harness-qwen, Chappe und Skill-Archiv zu Selbsthostern, "
    "Linie 3 Lernen über Linux-Krimi und AP1 zu Lernenden."
)


def hero_wide(t) -> str:
    W, H = 880, 512
    case_x = 668
    y1 = 334                      # backbone, line 1
    cx, bx = 300, 410             # interchange Leipzig, interchange Blog
    o = []
    o.append(SEMI.draw("Alexander Schneider", 0, 60, 54, t["ink"]))
    o.append(MED.draw("Angehender Fachinformatiker für Systemintegration", 1, 98, 22, t["ink2"]))
    o.append('<g transform="translate(0 -28)">')

    # lines: 2 and 3 first, the backbone on top
    o.append(route([(10, 486), (148, 486), (cx, y1), (400, 234), (540, 234)], t["l2"], "b"))
    o.append(route([(cx, 188), (cx, y1 + 12), (bx, y1 + 12), (bx, 504)], t["l3"], "c", radius=14))
    o.append(route([(10, y1), (632, y1)], t["l1"], "a"))

    # stations
    o.append(station(104, y1, t))
    o.append(station(40, 486, t))
    o.append(station(116, 486, t))
    o.append(station(224, 410, t))
    o.append(station(cx, 236, t))
    o.append(station(452, 234, t))
    o.append(station(bx, 430, t))
    o.append(interchange(cx, y1 + 6, t))
    o.append(interchange(bx, y1 + 6, t))

    # termini
    o.append(badge(612, y1 - 20, 1, t))
    o.append(badge(520, 214, 2, t))
    o.append(badge(bx - 20, 484, 3, t))

    # station names
    lab = lambda s, x, y, a="start": MED.draw(s, x, y, 21, t["ink"], a)
    o.append(lab("homelab", 104, y1 - 24, "middle"))
    o.append(lab("Leipzig", cx - 20, y1 - 24, "end"))
    o.append(lab("Blog", bx, y1 - 24, "middle"))
    o.append(lab("agora", 22, 460))
    o.append(lab("harness-qwen", 62, 522))
    o.append(lab("Chappe", 244, 426))
    o.append(lab("Skill-Archiv", 452, 264, "middle"))
    o.append(lab("Linux-Krimi", cx - 20, 243, "end"))
    o.append(lab("AP1", bx + 20, 437))

    # destinations
    dest = lambda s, x, y, a="start": SEMI.draw(s, x, y, 22, t["ink"], a)
    o.append(dest("Arbeitgeber", 600, y1 - 24, "end"))
    o.append(dest("Selbsthoster", 508, 208, "end"))
    o.append(dest("Lernende", bx + 34, 512))

    o.append(plate(652, y1 + 28, "Offen für Angebote", 20, "end"))
    o.append("</g>")
    o.append(photo_case(case_x, 0, W - case_x, H, SRC / "figure-case-wide.jpg", "case"))
    return svg(W, H, HERO_LABEL, "".join(o), DRAW_CSS)


def hero_narrow(t) -> str:
    W, H = 400, 644
    y1 = 400
    cx, bx = 176, 256
    o = []
    o.append(SEMI.draw("Alexander", 0, 50, 46, t["ink"]))
    o.append(SEMI.draw("Schneider", 0, 98, 46, t["ink"]))
    o.append(MED.draw("Angehender Fachinformatiker", 1, 134, 17, t["ink2"]))
    o.append(MED.draw("für Systemintegration", 1, 158, 17, t["ink2"]))
    o.append(plate(0, 182, "Offen für Angebote", 17, height=36, pad_x=12))
    o.append(photo_case(256, 0, 144, 218, SRC / "figure-case-narrow.jpg", "case", radius=12))

    o.append(route([(10, 566), (cx, y1), (256, 320), (372, 320)], t["l2"], "b"))
    o.append(route([(cx, 262), (cx, y1 + 12), (bx, y1 + 12), (bx, 610)], t["l3"], "c", radius=14))
    o.append(route([(10, y1), (372, y1)], t["l1"], "a"))

    o.append(station(58, y1, t, 7))
    o.append(station(40, 536, t, 7))
    o.append(station(88, 488, t, 7))
    o.append(station(132, 444, t, 7))
    o.append(station(cx, 300, t, 7))
    o.append(station(306, 320, t, 7))
    o.append(station(bx, 500, t, 7))
    o.append(interchange(cx, y1 + 6, t))
    o.append(interchange(bx, y1 + 6, t))

    o.append(badge(354, y1 - 18, 1, t, 36))
    o.append(badge(354, 302, 2, t, 36))
    o.append(badge(bx - 18, 592, 3, t, 36))

    lab = lambda s, x, y, a="start": MED.draw(s, x, y, 16, t["ink"], a)
    o.append(lab("homelab", 58, y1 - 20, "middle"))
    o.append(lab("Leipzig", cx - 18, y1 - 20, "end"))
    o.append(lab("Blog", bx, y1 - 20, "middle"))
    o.append(lab("agora", 56, 542))
    o.append(lab("harness-qwen", 104, 494))
    o.append(lab("Chappe", 148, 450))
    o.append(lab("Skill-Archiv", 306, 344, "middle"))
    o.append(lab("Linux-Krimi", cx - 18, 305, "end"))
    o.append(lab("AP1", bx + 18, 505))

    dest = lambda s, x, y, a="start": SEMI.draw(s, x, y, 17, t["ink"], a)
    o.append(dest("Arbeitgeber", 390, y1 + 44, "end"))
    o.append(dest("Selbsthoster", 344, 298, "end"))
    o.append(dest("Lernende", bx + 30, 616))
    return svg(W, H, HERO_LABEL, "".join(o), DRAW_CSS)


# --------------------------------------------------------------------------
# Line strips: one per section
# --------------------------------------------------------------------------
LINES = {
    1: {"name": "Infrastruktur", "stops": ["homelab", "alexle135.de", "Werkzeuge", "Arbeitsweise"], "end": "Kontakt"},
    2: {"name": "Lokal statt Cloud", "stops": ["agora", "harness-qwen", "Chappe", "Skill-Archiv"], "end": "Alle Repositories"},
    3: {"name": "Lernen", "stops": ["Linux-Krimi", "AP1-Vorbereitung"], "end": "Blog"},
}


def strip_label(n: int) -> str:
    line = LINES[n]
    return f'Linie {n}, {line["name"]}: {", ".join(line["stops"])}, Endstation {line["end"]}'


def strip_wide(n: int, t) -> str:
    W, H = 880, 76
    line = LINES[n]
    color = t[f"l{n}"]
    y = 20
    o = [route([(30, y), (870, y)], color)]
    xs = [116 + i * 524 / (len(line["stops"]) - 1) for i in range(len(line["stops"]))]
    for x, name in zip(xs, line["stops"]):
        o.append(station(x, y, t))
        o.append(MED.draw(name, x, 66, 20, t["ink"], "middle"))
    o.append(f'<rect x="866" y="6" width="8" height="28" rx="2" fill="{color}"/>')
    o.append(SEMI.draw(line["end"], 876, 66, 20, t["ink"], "end"))
    o.append(badge(0, 0, n, t))
    return svg(W, H, strip_label(n), "".join(o))


def strip_narrow(n: int, t) -> str:
    line = LINES[n]
    color = t[f"l{n}"]
    # the slanted names set the height: longest name at 45 degrees, plus room for the terminus below
    rise = max(MED.width(name, 16) for name in line["stops"]) * 0.7071
    y = round(rise) + 34
    W, H = 400, y + 44
    o = [route([(24, y), (392, y)], color)]
    xs = [66 + i * 204 / (len(line["stops"]) - 1) for i in range(len(line["stops"]))]
    for x, name in zip(xs, line["stops"]):
        o.append(station(x, y, t, 7))
        o.append(MED.draw(name, x + 6, y - 16, 16, t["ink"], rotate=-45))
    o.append(f'<rect x="388" y="{y - 13}" width="8" height="26" rx="2" fill="{color}"/>')
    o.append(SEMI.draw(line["end"], 396, y + 34, 17, t["ink"], "end"))
    o.append(badge(0, y - 18, n, t, 36))
    return svg(W, H, strip_label(n), "".join(o))


# --------------------------------------------------------------------------
# Operating figures: the yellow notice
# --------------------------------------------------------------------------
def de(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def load_stats() -> dict:
    return json.loads((DATA / "stats.json").read_text())


def stats_items(s: dict):
    return [
        (de(s["contributions"]), "Beiträge"),
        (de(s["commits"]), "Commits"),
        (de(s["pull_requests"]), "Pull Requests"),
        (de(s["issues"]), "Issues"),
        (de(s["repositories"]), "Aktive Repos"),
    ]


def stats_date(s: dict) -> str:
    d = dt.date.fromisoformat(s["date"])
    return f"Stand {d.day}. {MONTHS[d.month - 1]} {d.year}"


def stats_label(s: dict) -> str:
    parts = ", ".join(f"{v} {k}" for v, k in stats_items(s)[:-1])
    return (f"Zwölf Monate Betrieb: {parts}, {de(s['repositories'])} Repositories mit eigenen Commits. "
            f"{stats_date(s)}.")


def stats_wide(s: dict) -> str:
    W, H = 880, 172
    o = [f'<rect width="{W}" height="{H}" rx="14" fill="{NOTICE}"/>']
    o.append(SEMI.draw("Zwölf Monate Betrieb", 28, 48, 22, NOTICE_INK))
    o.append(MED.draw(stats_date(s), W - 28, 48, 20, NOTICE_INK, "end"))
    o.append(f'<rect x="28" y="66" width="{W - 56}" height="2" fill="{NOTICE_INK}"/>')
    for i, (value, name) in enumerate(stats_items(s)):
        x = 28 + i * 170
        o.append(SEMI.draw(value, x, 118, 44, NOTICE_INK, tnum=True))
        o.append(MED.draw(name, x + 1, 146, 20, NOTICE_INK))
    return svg(W, H, stats_label(s), "".join(o))


def stats_narrow(s: dict) -> str:
    W, H = 400, 344
    o = [f'<rect width="{W}" height="{H}" rx="12" fill="{NOTICE}"/>']
    o.append(SEMI.draw("Zwölf Monate Betrieb", 20, 40, 19, NOTICE_INK))
    o.append(f'<rect x="20" y="56" width="{W - 40}" height="2" fill="{NOTICE_INK}"/>')
    for i, (value, name) in enumerate(stats_items(s)):
        x = 20 + (i % 2) * 188
        y = 106 + (i // 2) * 76
        o.append(SEMI.draw(value, x, y, 36, NOTICE_INK, tnum=True))
        o.append(MED.draw(name, x + 1, y + 24, 16, NOTICE_INK))
    o.append(MED.draw(stats_date(s), 20, H - 20, 15, NOTICE_INK))
    return svg(W, H, stats_label(s), "".join(o))


def profile_calendar_total() -> int | None:
    """The one-year total exactly as the public profile shows it; None if the page changed."""
    request = urllib.request.Request(f"https://github.com/users/{LOGIN}/contributions",
                                     headers={"X-Requested-With": "XMLHttpRequest", "User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            page = " ".join(response.read().decode("utf-8", "replace").split())
    except OSError:
        return None
    found = re.search(r"([0-9][0-9,]*) contributions? in the last year", page)
    return int(found.group(1).replace(",", "")) if found else None


def fetch_stats() -> None:
    today = dt.date.today()
    start = today - dt.timedelta(days=365)
    query = (
        '{ user(login:"%s"){ contributionsCollection(from:"%sT00:00:00Z", to:"%sT23:59:59Z"){ '
        "contributionCalendar{ totalContributions } totalCommitContributions "
        "totalPullRequestContributions totalIssueContributions "
        "totalRepositoriesWithContributedCommits } } }" % (LOGIN, start, today)
    )
    out = subprocess.run(["gh", "api", "graphql", "-f", f"query={query}"], check=True, capture_output=True, text=True)
    c = json.loads(out.stdout)["data"]["user"]["contributionsCollection"]
    api_total = c["contributionCalendar"]["totalContributions"]
    shown = profile_calendar_total()
    DATA.mkdir(exist_ok=True)
    (DATA / "stats.json").write_text(json.dumps({
        "date": today.isoformat(),
        "source": "contributions: public profile calendar (falls back to the API total); "
                  "everything else: GitHub GraphQL API, contributionsCollection, last 365 days",
        "contributions": shown or api_total,
        "contributions_api": api_total,
        "commits": c["totalCommitContributions"],
        "pull_requests": c["totalPullRequestContributions"],
        "issues": c["totalIssueContributions"],
        "repositories": c["totalRepositoriesWithContributedCommits"],
    }, indent=2) + "\n")


# --------------------------------------------------------------------------
# Portrait
# --------------------------------------------------------------------------
def portrait() -> str:
    body = photo_case(0, 0, 240, 240, SRC / "portrait.jpg", "p", radius=28)
    return svg(240, 240, "Porträt von Alexander Schneider", body)


# --------------------------------------------------------------------------
# Checks and output
# --------------------------------------------------------------------------
def _lum(hex_color: str) -> float:
    def channel(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast(a: str, b: str) -> float:
    hi, lo = sorted((_lum(a), _lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def check_contrast() -> bool:
    ok = True
    rows = [("notice text", NOTICE_INK, NOTICE, 4.5)]
    for name, t in THEMES.items():
        rows += [(f"{name} text", t["ink"], t["ground"], 4.5), (f"{name} text 2", t["ink2"], t["ground"], 4.5)]
        for n in (1, 2, 3):
            rows.append((f"{name} line {n}", t[f"l{n}"], t["ground"], 3.0))
            rows.append((f"{name} badge {n}", t["on_line"], t[f"l{n}"], 4.5))
    for label, fg, bg, need in rows:
        ratio = contrast(fg, bg)
        ok &= ratio >= need
        print(f"  {'ok ' if ratio >= need else 'LOW'} {label:<16} {fg} on {bg}  {ratio:4.1f}:1 (min {need})")
    return ok


def sync_readme(stats: dict) -> None:
    """Keep the figures in the README alt text in step with the graphic."""
    readme = ASSETS.parent / "README.md"
    text = readme.read_text(encoding="utf-8")
    new = re.sub(r'alt="Zwölf Monate Betrieb: [^"]*"', f'alt="{stats_label(stats)}"', text)
    if new != text:
        readme.write_text(new, encoding="utf-8")


def write(name: str, content: str) -> None:
    (ASSETS / name).write_text(content, encoding="utf-8")


def build() -> list[str]:
    stats = load_stats()
    sync_readme(stats)
    written = []
    for theme, t in THEMES.items():
        files = {
            f"netz-breit-{theme}.svg": hero_wide(t),
            f"netz-schmal-{theme}.svg": hero_narrow(t),
        }
        for n in LINES:
            files[f"linie-{n}-breit-{theme}.svg"] = strip_wide(n, t)
            files[f"linie-{n}-schmal-{theme}.svg"] = strip_narrow(n, t)
        for name, content in files.items():
            write(name, content)
            written.append(name)
    for name, content in {
        "betrieb-breit.svg": stats_wide(stats),
        "betrieb-schmal.svg": stats_narrow(stats),
        "portrait.svg": portrait(),
    }.items():
        write(name, content)
        written.append(name)
    return written


def preview(files: list[str]) -> None:
    """Column mock-up of the README. Animated files are copied without motion, so a capture shows the end state."""
    out = ASSETS / "_render"
    out.mkdir(exist_ok=True)
    for name in files:
        (out / name).write_text((ASSETS / name).read_text(encoding="utf-8").replace(DRAW_CSS, ""), encoding="utf-8")
    cols = []
    for theme, t in THEMES.items():
        for kind, width in (("breit", 846), ("schmal", 324)):
            imgs = [f"netz-{kind}-{theme}.svg", f"linie-1-{kind}-{theme}.svg", f"linie-2-{kind}-{theme}.svg",
                    f"linie-3-{kind}-{theme}.svg", f"betrieb-{kind}.svg"]
            tags = "".join(f'<img src="{f}" style="width:100%;display:block;margin-bottom:32px">' for f in imgs)
            cols.append(f'<section style="background:{t["ground"]};padding:24px;width:{width + 48}px">{tags}</section>')
    (out / "preview.html").write_text(
        '<!doctype html><meta charset="utf-8"><title>Preview</title>'
        '<body style="margin:0;display:flex;flex-wrap:wrap;gap:24px;align-items:flex-start;background:#888">'
        + "".join(cols) + "</body>\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--fetch", action="store_true", help="refresh assets/data/stats.json via gh")
    parser.add_argument("--preview", action="store_true", help="write assets/_render/preview.html")
    args = parser.parse_args()
    if args.fetch:
        fetch_stats()
    print("contrast")
    if not check_contrast():
        print("contrast check failed", file=sys.stderr)
        return 1
    files = build()
    if args.preview:
        preview(files)
    total = sum((ASSETS / f).stat().st_size for f in files)
    print(f"wrote {len(files)} files, {total // 1024} KiB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
