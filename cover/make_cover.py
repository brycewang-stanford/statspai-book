"""Draw the book cover (cover.svg) and render cover.png with rsvg-convert.

`python cover/make_cover.py` also draws the Chinese cover, cover-zh.svg and
cover-zh.png, from the same layout with the strings in ZH.

Top half: the StatsPAI mark and wordmark, then the title, on cream. Bottom half: a dark "agent console". A research
question goes in, the agent's StatsPAI tool calls run in order, and an
event-study plot comes out: flat, noisy estimates before treatment and a clear
jump after it. The numbers are illustrative, not from any dataset.
"""

from __future__ import annotations

import base64
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
W, H = 1600, 2400
CREAM, INK, MUTED, VERM = "#f4efe4", "#1c2333", "#8b8f99", "#c8452c"
PANEL2, DIM, VERM_L = "#283147", "#7d8497", "#e8664a"   # tones on the dark panel
SANS = "'Helvetica Neue', Helvetica, Arial, 'PingFang SC', 'Hiragino Sans GB', 'Noto Sans CJK SC', sans-serif"
MONO = "Menlo, 'JetBrains Mono', monospace"

# each title line is a list of (text, colour) runs
TITLE = [[("Causal Inference", INK)], [("with ", INK), ("AI Agents", VERM)]]
TITLE_LEAD, TITLE_TRACK = 170, -4      # baseline step and letter-spacing of the title
SUBTITLE = "Empirical Analysis in Python with StatsPAI"
TAGLINE = ("One import, every design", "Checked against Stata and R")
AUTHORS = ["Bryce Wang", "Scott Rozelle"]
PROMPT = "Did the policy work? Check the design, then estimate."
TREATMENT = "treatment"

# Chinese cover: the same picture with these strings in place of the English ones
ZH = dict(
    TITLE=[[("用 ", INK), ("AI 智能体", VERM)], [("做因果推断", INK)]],
    TITLE_LEAD=182, TITLE_TRACK=2,
    SUBTITLE="Python 实证分析与 StatsPAI 应用",
    TAGLINE=("一行导入，覆盖每种研究设计", "与 Stata 和 R 交叉核验"),
    PROMPT="这项政策有效吗？先检查研究设计，再做估计。",
    TREATMENT="处理",
)
TRACE = ["detect_design", "preflight ✓", "callaway_santanna", "honest_did ✓"]
# (logo file in cover/logos, fill colour or None to keep the file's own, name)
AGENTS = [("claude.svg", None, "Claude Code"), ("openai.svg", CREAM, "Codex")]
LOGO = 150          # logo height on the cover, px
# the StatsPAI mark, cut from StatsPAI Inc.'s cream avatar (avatar_A) onto transparency
MARK, MARK_H = "statspai.png", 124      # file in cover/logos; height on the cover, px

PANEL_TOP = 1010

# event time -6..6; reference period -1 is fixed at zero
EST = {-6: 0.04, -5: -0.06, -4: 0.03, -3: -0.02, -2: 0.05, -1: 0.0,
       0: 0.42, 1: 0.71, 2: 0.88, 3: 1.02, 4: 1.08, 5: 1.15, 6: 1.18}
HALF = {k: (0.0 if k == -1 else 0.13 + 0.025 * abs(k)) for k in EST}

# plot box
X0, X1, Y0, Y1 = 170, 1430, 1600, 2040      # Y0 top, Y1 bottom
VMIN, VMAX = -0.35, 1.55


def px(k: float) -> float:
    return X0 + (k + 6.5) / 13 * (X1 - X0)


def py(v: float) -> float:
    return Y1 - (v - VMIN) / (VMAX - VMIN) * (Y1 - Y0)


def mark(x: float, y: float, h: float) -> str:
    """Embed the StatsPAI mark (a PNG) at height h, keeping its aspect ratio."""
    data = (HERE / "logos" / MARK).read_bytes()
    w, hh = int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
    uri = "data:image/png;base64," + base64.b64encode(data).decode()
    return (f'<image x="{x}" y="{y}" width="{h * w / hh:.1f}" height="{h}" '
            f'href="{uri}" xlink:href="{uri}"/>')


def header(s: list[str]) -> None:
    # lockup: the mark, then the wordmark with its rule, centred on the mark
    s.append(mark(132, 92, MARK_H))
    s.append(f'<text x="310" y="168" font-family="{SANS}" font-size="40" '
             f'letter-spacing="10" font-weight="700" fill="{INK}">STATSPAI</text>')
    s.append(f'<rect x="312" y="192" width="120" height="6" fill="{VERM}"/>')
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
    # prompt bubble
    s.append(f'<rect x="140" y="1300" width="1320" height="104" rx="52" fill="{PANEL2}"/>')
    s.append(f'<text x="190" y="1366" font-family="{SANS}" font-size="38" fill="{CREAM}">'
             f'<tspan fill="{VERM_L}" font-weight="700">›</tspan>'
             f'<tspan dx="20">{PROMPT}</tspan></text>')
    # agent trace: tool calls joined by arrows
    parts = []
    for i, step in enumerate(TRACE):
        if i:
            parts.append(f'<tspan dx="14" fill="{DIM}">→</tspan><tspan dx="14">')
        else:
            parts.append('<tspan>')
        parts.append(step.replace("✓", f'</tspan><tspan fill="{VERM_L}">✓</tspan><tspan>')
                     + '</tspan>')
    s.append(f'<text x="190" y="1478" font-family="{MONO}" font-size="28" '
             f'fill="#c9ccd4">{"".join(parts)}</text>')


def plot(s: list[str]) -> None:
    s.append(f'<line x1="{X0}" y1="{py(0):.1f}" x2="{X1}" y2="{py(0):.1f}" '
             f'stroke="{CREAM}" stroke-width="3" opacity="0.35"/>')
    xt = (px(-1) + px(0)) / 2
    s.append(f'<line x1="{xt:.1f}" y1="{Y0 - 50}" x2="{xt:.1f}" y2="{Y1 + 20}" '
             f'stroke="{CREAM}" stroke-width="3" stroke-dasharray="14 12" opacity="0.35"/>')
    s.append(f'<text x="{xt + 22:.1f}" y="{Y0 - 20}" font-family="{SANS}" '
             f'font-size="30" font-style="italic" fill="{DIM}">{TREATMENT}</text>')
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
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" '
         f'xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" '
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
