"""Draw the book cover (cover.svg) and render cover.png with rsvg-convert.

`python cover/make_cover.py` also draws the Chinese cover, cover-zh.svg and
cover-zh.png, from the same layout with the strings in ZH.

Top half: the StatsPAI mark and wordmark, then the title, on cream. Bottom
half, on dark: the Claude Code and Codex marks above an event-study plot with
flat, noisy estimates before treatment and a clear jump after it. The numbers are illustrative, not from any dataset.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
W, H = 1600, 2400
CREAM, INK, MUTED, VERM = "#f4efe4", "#1c2333", "#8b8f99", "#c8452c"
DIM, VERM_L = "#7d8497", "#e8664a"   # tones on the dark panel
SANS = "'Helvetica Neue', Helvetica, Arial, 'PingFang SC', 'Hiragino Sans GB', 'Noto Sans CJK SC', sans-serif"
MONO = "Menlo, 'JetBrains Mono', monospace"

# each title line is a list of (text, colour) runs
TITLE = [[("Causal Inference", INK)], [("with ", INK), ("AI Agents", VERM)]]
TITLE_LEAD, TITLE_TRACK = 170, -4      # baseline step and letter-spacing of the title
SUBTITLE = "Empirical Analysis in Python with StatsPAI"
TAGLINE = ("One import, every design", "Checked against Stata and R")
AUTHORS = ["Bryce Wang", "Scott Rozelle"]

# Chinese cover: the same picture with these strings in place of the English ones
ZH = dict(
    TITLE=[[("用 ", INK), ("AI 智能体", VERM)], [("做因果推断", INK)]],
    TITLE_LEAD=182, TITLE_TRACK=2,
    SUBTITLE="Python 实证分析与 StatsPAI 应用",
    TAGLINE=("一行导入，覆盖每种研究设计", "与 Stata 和 R 交叉核验"),
)
# (logo file in cover/logos, fill colour or None to keep the file's own, name)
AGENTS = [("claude.svg", None, "Claude Code"), ("openai.svg", CREAM, "Codex")]
LOGO = 150          # logo height on the cover, px
# The StatsPAI mark, redrawn as vectors from StatsPAI Inc.'s 1080px avatar (the
# coordinates are that file's pixels), in its own blue and black:
# seven nodes on a three-row grid, bars between them, a clear ring round each node.
MARK_DOTS = {"tl": (382.7, 315.5), "tr": (696.3, 315.5), "ml": (293.1, 539.5),
             "mc": (539.5, 539.5), "mr": (785.9, 539.5), "bl": (382.7, 763.5),
             "br": (696.3, 763.5)}
MARK_BARS = [("tl", "tr"), ("tl", "ml"), ("ml", "mc"), ("mc", "mr"), ("mr", "br"), ("bl", "br")]
MARK_R, MARK_GAP, MARK_BAR = 40.7, 57.3, 52      # node radius, clear ring, bar width
MARK_H = 112                                     # height on the cover, px
MARK_NODE, MARK_LINK = "#2340f5", "#15161a"     # brand blue nodes, near-black bars

PANEL_TOP = 1010

# event time -6..6; reference period -1 is fixed at zero
EST = {-6: 0.04, -5: -0.06, -4: 0.03, -3: -0.02, -2: 0.05, -1: 0.0,
       0: 0.42, 1: 0.71, 2: 0.88, 3: 1.02, 4: 1.08, 5: 1.15, 6: 1.18}
HALF = {k: (0.0 if k == -1 else 0.13 + 0.025 * abs(k)) for k in EST}

# plot box
X0, X1, Y0, Y1 = 170, 1430, 1390, 1990      # Y0 top, Y1 bottom
VMIN, VMAX = -0.35, 1.55


def px(k: float) -> float:
    return X0 + (k + 6.5) / 13 * (X1 - X0)


def py(v: float) -> float:
    return Y1 - (v - VMIN) / (VMAX - VMIN) * (Y1 - Y0)


def mark(x: float, y: float, h: float) -> tuple[str, float]:
    """The StatsPAI mark with its top-left corner at (x, y), h tall; returns (svg, width)."""
    xs = [cx for cx, _ in MARK_DOTS.values()]
    ys = [cy for _, cy in MARK_DOTS.values()]
    x0, y0 = min(xs) - MARK_R, min(ys) - MARK_R
    vw, vh = max(xs) + MARK_R - x0, max(ys) + MARK_R - y0
    w = h * vw / vh
    holes = "".join(f'<circle cx="{cx}" cy="{cy}" r="{MARK_GAP}"/>' for cx, cy in MARK_DOTS.values())
    bars = "".join(f'<line x1="{MARK_DOTS[a][0]}" y1="{MARK_DOTS[a][1]}" '
                   f'x2="{MARK_DOTS[b][0]}" y2="{MARK_DOTS[b][1]}"/>' for a, b in MARK_BARS)
    nodes = "".join(f'<circle cx="{cx}" cy="{cy}" r="{MARK_R}"/>' for cx, cy in MARK_DOTS.values())
    return (f'<svg x="{x}" y="{y}" width="{w:.1f}" height="{h}" viewBox="{x0} {y0} {vw} {vh}">'
            f'<mask id="mark-rings" maskUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1080">'
            f'<rect width="1080" height="1080" fill="#fff"/><g fill="#000">{holes}</g></mask>'
            f'<g mask="url(#mark-rings)" stroke="{MARK_LINK}" stroke-width="{MARK_BAR}">{bars}</g>'
            f'<g fill="{MARK_NODE}">{nodes}</g></svg>'), w


def header(s: list[str]) -> None:
    # lockup: the mark, then the wordmark, its capitals centred on the mark
    top = 96
    svg, w = mark(132, top, MARK_H)
    s.append(svg)
    s.append(f'<text x="{132 + w + 32:.0f}" y="{top + MARK_H / 2 + 22:.0f}" font-family="{SANS}" '
             f'font-size="62" font-weight="700" letter-spacing="-1" fill="{INK}">'
             f'StatsPAI</text>')
    for i, runs in enumerate(TITLE):
        body = "".join(f'<tspan fill="{col}">{txt}</tspan>' for txt, col in runs)
        s.append(f'<text x="128" y="{440 + i * TITLE_LEAD}" font-family="{SANS}" '
                 f'font-size="164" font-weight="800" letter-spacing="{TITLE_TRACK}" '
                 f'xml:space="preserve">{body}</text>')
    s.append(f'<text x="140" y="745" font-family="{SANS}" font-size="56" '
             f'font-weight="400" fill="{INK}">{SUBTITLE}</text>')
    a, b = TAGLINE
    s.append(f'<text x="140" y="850" font-family="{SANS}" font-size="38" '
             f'font-weight="300" fill="{MUTED}">{a}'
             f'<tspan dx="18">·</tspan><tspan dx="18">{b}</tspan></text>')


def logo(fname: str, x: float, y: float, size: float, fill: str | None) -> str:
    """Place a 24x24-viewBox logo file as a nested <svg>, optionally recoloured."""
    src = (HERE / "logos" / fname).read_text(encoding="utf-8")
    body = src[src.index(">", src.index("<svg")) + 1: src.rindex("</svg>")]
    body = re.sub(r"<title>.*?</title>", "", body)
    if fill:
        body = re.sub(r'\sfill="[^"]*"', "", body).replace("<path", f'<path fill="{fill}"')
    return (f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 24 24">'
            f'{body}</svg>')


def console(s: list[str]) -> None:
    s.append(f'<rect x="0" y="{PANEL_TOP}" width="{W}" height="{H - PANEL_TOP}" fill="{INK}"/>')
    # the agents the session stands for: official marks, large
    x, top = 150, 1080
    for fname, fill, name in AGENTS:
        s.append(logo(fname, x, top, LOGO, fill))
        s.append(f'<text x="{x + LOGO + 34}" y="{top + LOGO / 2 + 24:.0f}" font-family="{SANS}" '
                 f'font-size="68" font-weight="700" letter-spacing="-1" fill="{CREAM}">{name}</text>')
        x += 690


def plot(s: list[str]) -> None:
    s.append(f'<line x1="{X0}" y1="{py(0):.1f}" x2="{X1}" y2="{py(0):.1f}" '
             f'stroke="{CREAM}" stroke-width="3" opacity="0.35"/>')
    xt = (px(-1) + px(0)) / 2
    s.append(f'<line x1="{xt:.1f}" y1="{Y0 - 50}" x2="{xt:.1f}" y2="{Y1 + 20}" '
             f'stroke="{CREAM}" stroke-width="3" stroke-dasharray="14 12" opacity="0.35"/>')
    post = [k for k in EST if k >= 0]
    top = " ".join(f"{px(k):.1f},{py(EST[k] + HALF[k]):.1f}" for k in post)
    bot = " ".join(f"{px(k):.1f},{py(EST[k] - HALF[k]):.1f}" for k in reversed(post))
    s.append(f'<polygon points="{top} {bot}" fill="{VERM_L}" opacity="0.16"/>')
    path = " ".join(f"{'M' if i == 0 else 'L'}{px(k):.1f},{py(EST[k]):.1f}"
                    for i, k in enumerate(post))
    s.append(f'<path d="{path}" fill="none" stroke="{VERM_L}" stroke-width="4" opacity="0.6"/>')
    for k, v in EST.items():
        col = VERM_L if k >= 0 else CREAM
        x = px(k)
        if HALF[k] > 0:
            s.append(f'<line x1="{x:.1f}" y1="{py(v + HALF[k]):.1f}" x2="{x:.1f}" '
                     f'y2="{py(v - HALF[k]):.1f}" stroke="{col}" stroke-width="5" '
                     f'stroke-linecap="round" opacity="{0.9 if k >= 0 else 0.4}"/>')
        if k == -1:
            s.append(f'<circle cx="{x:.1f}" cy="{py(v):.1f}" r="15" fill="{INK}" '
                     f'stroke="{CREAM}" stroke-width="5"/>')
        else:
            s.append(f'<circle cx="{x:.1f}" cy="{py(v):.1f}" r="17" fill="{col}"/>')
    for k in EST:
        s.append(f'<text x="{px(k):.1f}" y="{Y1 + 66}" text-anchor="middle" '
                 f'font-family="{MONO}" font-size="26" fill="{DIM}">{k}</text>')


def footer(s: list[str]) -> None:
    s.append(f'<rect x="140" y="2180" width="610" height="84" rx="42" fill="{CREAM}"/>')
    s.append(f'<text x="182" y="2236" font-family="{MONO}" font-size="38" fill="{INK}">'
             f'<tspan fill="{VERM}">import</tspan> statspai <tspan fill="{VERM}">as</tspan> sp'
             f'</text>')
    for i, name in enumerate(AUTHORS):
        s.append(f'<text x="1460" y="{2208 + i * 58}" text-anchor="end" '
                 f'font-family="{SANS}" font-size="44" font-weight="600" '
                 f'fill="{CREAM}">{name}</text>')


def draw(stem: str) -> None:
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
         f'viewBox="0 0 {W} {H}">',
         f'<rect width="{W}" height="{H}" fill="{CREAM}"/>',
         f'<rect x="0" y="0" width="34" height="{H}" fill="{INK}"/>']   # spine-side band
    header(s)
    console(s)
    plot(s)
    footer(s)
    s.append("</svg>")

    svg, png = HERE / f"{stem}.svg", HERE / f"{stem}.png"
    svg.write_text("\n".join(s), encoding="utf-8")
    subprocess.run(["rsvg-convert", "-w", "1200", str(svg), "-o", str(png)], check=True)
    print("wrote", svg, png)


def main() -> None:
    draw("cover")
    globals().update(ZH)
    draw("cover-zh")


if __name__ == "__main__":
    main()
