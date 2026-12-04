#!/usr/bin/env python3
"""Make a system-card style bar chart (one panel or a grid of small multiples) as SVG.
No dependencies beyond Python 3.

Usage:
    python3 bar_chart.py spec.json out.svg

spec.json:
{
  "title": "Automated audit scores",          # optional, big centred title
  "series": ["X 1.3", "X 1.4", "X 2.0"],     # entities, in a FIXED order for the whole report
  "colors": ["#2f6fde", "#f0a30a", "#ec6a3f"],# optional; default palette below, same order every chart
  "y_label": "Score (↓ better)",              # put the direction in the label
  "columns": 3,                               # panels per row
  "decimals": 2,
  "panels": [
    {"title": "Fraud", "values": [1.12, 1.09, 1.10], "errors": [0.02, 0.02, 0.03],
     "y_min": 1.0, "y_max": 1.15,             # y range optional (default 0 .. 1.15*max)
     "y_step": 0.05}                          # optional tick step (use whole numbers for counts)
  ]
}
"""
import json, math, sys
from html import escape

PALETTE = ["#2f6fde", "#f0a30a", "#1aa57a", "#ec6a3f", "#8b62d9", "#7f8a96"]
FONT = "Poppins, Helvetica, Arial, sans-serif"


def nice_ticks(lo, hi, n=5):
    span = hi - lo or 1
    raw = span / n
    mag = 10 ** math.floor(math.log10(raw))
    step = min((s * mag for s in (1, 2, 2.5, 5, 10) if s * mag >= raw), default=mag * 10)
    t = math.ceil(lo / step) * step
    out = []
    while t <= hi + 1e-9:
        out.append(round(t, 10))
        t += step
    return out, step


def fmt(v, d):
    return f"{v:.{d}f}"


def panel(p, x0, y0, w, h, colors, y_label, decimals, show_ylabel, title_rows=1):
    vals = p["values"]
    errs = p.get("errors") or [0] * len(vals)
    top = max(v + e for v, e in zip(vals, errs))
    lo = p.get("y_min", 0)
    hi = p.get("y_max", top * 1.15 if top > 0 else 1)
    if p.get("y_step"):
        step = p["y_step"]
        ticks = [round(lo + i * step, 10) for i in range(int(round((hi - lo) / step)) + 1)]
    else:
        ticks, step = nice_ticks(lo, hi)
    hi = max(hi, ticks[-1])
    frac = f"{step:.6f}".rstrip("0").split(".")[1] if "." in f"{step:.6f}".rstrip("0") else ""
    tdec = len(frac)
    s = []
    title_lines = wrap(p.get("title", ""), title_chars(w))
    title_h = 8 + 10 * max(1, title_rows)
    left = 40
    ph = h - title_h - 6
    pw = w - left - 6
    px, py = x0 + left, y0 + title_h
    yv = lambda v: py + ph - (v - lo) / (hi - lo) * ph
    for line_i, line in enumerate(title_lines):
        s.append(f'<text x="{x0 + left + pw/2:.1f}" y="{y0 + 10 + line_i*10}" text-anchor="middle" '
                 f'font-size="8.5" fill="#5f6368">{escape(line)}</text>')
    for t in ticks:
        y = yv(t)
        s.append(f'<line x1="{px}" x2="{px+pw}" y1="{y:.1f}" y2="{y:.1f}" stroke="#e3e3e3" stroke-width="0.6"/>')
        s.append(f'<text x="{px-4}" y="{y+2.5:.1f}" text-anchor="end" font-size="6.5" fill="#444">{fmt(t, tdec)}</text>')
    s.append(f'<line x1="{px}" x2="{px}" y1="{py}" y2="{py+ph}" stroke="#999" stroke-width="0.6"/>')
    if show_ylabel and y_label:
        cy = py + ph / 2
        s.append(f'<text transform="translate({x0+9},{cy:.1f}) rotate(-90)" text-anchor="middle" '
                 f'font-size="6.5" fill="#444">{escape(y_label)}</text>')
    n = len(vals)
    slot = pw / n
    bw = slot * 0.62
    for i, (v, e) in enumerate(zip(vals, errs)):
        cx = px + slot * (i + 0.5)
        yb = yv(max(v, lo))
        s.append(f'<rect x="{cx-bw/2:.1f}" y="{yb:.1f}" width="{bw:.1f}" height="{py+ph-yb:.1f}" '
                 f'fill="{colors[i % len(colors)]}"/>')
        if e:
            y1, y2 = yv(min(v + e, hi)), yv(max(v - e, lo))
            s.append(f'<line x1="{cx}" x2="{cx}" y1="{y1:.1f}" y2="{y2:.1f}" stroke="#222" stroke-width="0.7"/>')
            for yy in (y1, y2):
                s.append(f'<line x1="{cx-3}" x2="{cx+3}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="#222" stroke-width="0.7"/>')
        ylab = yv(min(v + e, hi)) - 3
        s.append(f'<text x="{cx:.1f}" y="{ylab:.1f}" text-anchor="middle" font-size="6.3" fill="#222">{fmt(v, decimals)}</text>')
    return s


def title_chars(w):
    return max(8, int((w - 46) / 4.6))


def wrap(text, width):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        if len(cur) + len(w_) + 1 > width and cur:
            lines.append(cur)
            cur = w_
        else:
            cur = (cur + " " + w_).strip()
    if cur:
        lines.append(cur)
    return lines[:3]


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    series = spec["series"]
    colors = spec.get("colors") or PALETTE
    cols = max(1, min(spec.get("columns", 3), len(spec["panels"])))
    rows = math.ceil(len(spec["panels"]) / cols)
    W = 480
    pw, ph = W / cols, 140 if cols > 1 else 230
    head = 0
    s = []
    if spec.get("title"):
        s.append(f'<text x="{W/2}" y="18" text-anchor="middle" font-size="14" font-weight="500" fill="#141413">'
                 f'{escape(spec["title"])}</text>')
        head += 26
    # legend
    item_w = [len(n) * 4.6 + 22 for n in series]
    lx = (W - sum(item_w)) / 2
    for i, name in enumerate(series):
        s.append(f'<rect x="{lx:.1f}" y="{head+4}" width="8" height="8" fill="{colors[i % len(colors)]}"/>')
        s.append(f'<text x="{lx+11:.1f}" y="{head+11}" font-size="7.5" fill="#222">{escape(name)}</text>')
        lx += item_w[i]
    head += 20
    rows_t = max(len(wrap(p.get("title", ""), title_chars(pw))) for p in spec["panels"])
    for k, p in enumerate(spec["panels"]):
        r, c = divmod(k, cols)
        s += panel(p, c * pw, head + r * ph, pw, ph, colors, spec.get("y_label", ""),
                   spec.get("decimals", 2), c == 0, rows_t)
    H = head + rows * ph + 4
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H:.0f}" width="{W}" height="{H:.0f}" '
           f'font-family="{FONT}">\n<rect width="100%" height="100%" fill="#fff"/>\n' + "\n".join(s) + "\n</svg>\n")
    open(sys.argv[2], "w", encoding="utf-8").write(svg)
    print(f"OK: {sys.argv[2]} ({len(spec['panels'])} panels)")


if __name__ == "__main__":
    main()
