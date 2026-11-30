"""Draw the book cover (cover.svg) and render cover.png with rsvg-convert.

The motif is an event-study plot: flat, noisy estimates before treatment and a
clear jump after it. The numbers are illustrative, not from any dataset.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
W, H = 1600, 2400
CREAM, INK, MUTED, VERM = "#f4efe4", "#1c2333", "#8b8f99", "#c8452c"
SANS = "'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "Menlo, 'JetBrains Mono', monospace"

# event time -6..6; reference period -1 is fixed at zero
EST = {-6: 0.04, -5: -0.06, -4: 0.03, -3: -0.02, -2: 0.05, -1: 0.0,
       0: 0.42, 1: 0.71, 2: 0.88, 3: 1.02, 4: 1.08, 5: 1.15, 6: 1.18}
HALF = {k: (0.0 if k == -1 else 0.13 + 0.025 * abs(k)) for k in EST}

# plot box
X0, X1, Y0, Y1 = 170, 1430, 1180, 1900      # Y0 top, Y1 bottom
VMIN, VMAX = -0.35, 1.55


def px(k: float) -> float:
    return X0 + (k + 6.5) / 13 * (X1 - X0)


def py(v: float) -> float:
    return Y1 - (v - VMIN) / (VMAX - VMIN) * (Y1 - Y0)


def main() -> None:
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
         f'viewBox="0 0 {W} {H}">',
         f'<rect width="{W}" height="{H}" fill="{CREAM}"/>',
         # spine-side band
         f'<rect x="0" y="0" width="34" height="{H}" fill="{INK}"/>']

    # header
    s.append(f'<text x="140" y="250" font-family="{SANS}" font-size="34" '
             f'letter-spacing="9" font-weight="700" fill="{VERM}">STATSPAI</text>')
    s.append(f'<rect x="140" y="285" width="120" height="6" fill="{VERM}"/>')
    for i, line in enumerate(["Causal Inference", "and Econometrics", "with Python (StatsPAI)"]):
        s.append(f'<text x="132" y="{470 + i * 140}" font-family="{SANS}" '
                 f'font-size="128" font-weight="800" letter-spacing="-3" '
                 f'fill="{INK}">{line}</text>')
    s.append(f'<text x="140" y="880" font-family="{SANS}" font-size="54" '
             f'font-weight="300" fill="{INK}">'
             f'<tspan fill="{VERM}" font-weight="400">Agent-native</tspan>'
             f'<tspan dx="22" fill="{MUTED}">·</tspan><tspan dx="22">One import, every design</tspan></text>')

    # plot: zero line, treatment line, CI bars, points
    s.append(f'<line x1="{X0}" y1="{py(0):.1f}" x2="{X1}" y2="{py(0):.1f}" '
             f'stroke="{INK}" stroke-width="3" opacity="0.55"/>')
    xt = (px(-1) + px(0)) / 2
    s.append(f'<line x1="{xt:.1f}" y1="{Y0 - 40}" x2="{xt:.1f}" y2="{Y1 + 20}" '
             f'stroke="{INK}" stroke-width="3" stroke-dasharray="14 12" opacity="0.55"/>')
    s.append(f'<text x="{xt + 22:.1f}" y="{Y0 - 10}" font-family="{SANS}" '
             f'font-size="30" font-style="italic" fill="{MUTED}">treatment</text>')
    # shaded post-period confidence ribbon
    post = [k for k in EST if k >= 0]
    top = " ".join(f"{px(k):.1f},{py(EST[k] + HALF[k]):.1f}" for k in post)
    bot = " ".join(f"{px(k):.1f},{py(EST[k] - HALF[k]):.1f}" for k in reversed(post))
    s.append(f'<polygon points="{top} {bot}" fill="{VERM}" opacity="0.12"/>')
    path = " ".join(f"{'M' if i == 0 else 'L'}{px(k):.1f},{py(EST[k]):.1f}"
                    for i, k in enumerate(post))
    s.append(f'<path d="{path}" fill="none" stroke="{VERM}" stroke-width="4" opacity="0.6"/>')
    for k, v in EST.items():
        col = VERM if k >= 0 else INK
        x = px(k)
        if HALF[k] > 0:
            s.append(f'<line x1="{x:.1f}" y1="{py(v + HALF[k]):.1f}" x2="{x:.1f}" '
                     f'y2="{py(v - HALF[k]):.1f}" stroke="{col}" stroke-width="5" '
                     f'stroke-linecap="round" opacity="{0.9 if k >= 0 else 0.45}"/>')
        if k == -1:
            s.append(f'<circle cx="{x:.1f}" cy="{py(v):.1f}" r="15" fill="{CREAM}" '
                     f'stroke="{INK}" stroke-width="5"/>')
        else:
            s.append(f'<circle cx="{x:.1f}" cy="{py(v):.1f}" r="17" fill="{col}"/>')
    # axis ticks
    for k in EST:
        s.append(f'<text x="{px(k):.1f}" y="{Y1 + 70}" text-anchor="middle" '
                 f'font-family="{MONO}" font-size="26" fill="{MUTED}">{k}</text>')

    # code pill
    s.append(f'<rect x="140" y="2175" width="610" height="84" rx="42" fill="{INK}"/>')
    s.append(f'<text x="182" y="2231" font-family="{MONO}" font-size="38" fill="{CREAM}">'
             f'<tspan fill="#ef8a73">import</tspan> statspai <tspan fill="#ef8a73">as</tspan> sp'
             f'</text>')
    # authors, stacked and right-aligned beside the code pill
    for i, name in enumerate(["Bryce Wang", "Scott Rozelle"]):
        s.append(f'<text x="1460" y="{2203 + i * 58}" text-anchor="end" '
                 f'font-family="{SANS}" font-size="44" font-weight="600" '
                 f'fill="{INK}">{name}</text>')
    s.append("</svg>")

    svg = HERE / "cover.svg"
    svg.write_text("\n".join(s), encoding="utf-8")
    subprocess.run(["rsvg-convert", "-w", "1200", str(svg), "-o", str(HERE / "cover.png")],
                   check=True)
    print("wrote", svg, HERE / "cover.png")


if __name__ == "__main__":
    main()
