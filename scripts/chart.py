#!/usr/bin/env python3
"""More system-card style charts as SVG: grouped bars with conditions, diverging bars,
overlapping or stacked bars, horizontal bars and line charts. Python 3 standard library only.
For plain bars with one value per entity, bar_chart.py is simpler.

Usage:
    python3 chart.py spec.json out.svg

Keys every type shares:
  "type":     "bars" | "stacked" | "hbar" | "line"
  "title":    big centred title (optional)
  "series":   entity names, in the report's FIXED order; "colors" optional (same palette as bar_chart.py)
  "y_label", "x_label", "decimals", "columns" (panels per row)
  "ref_line": {"value": 4, "label": "Neutral"}   dashed horizontal line (bars, stacked, line)
  "panels":   list of panels; each may set "title", "y_min", "y_max", "y_step" ("x_min"/"x_max" for line)

type "bars": values[s] per entity, or values[s][c] with "conditions": ["API", "App"] and
  "condition_style": "hatch" (default) or "light". "errors" has the same shape.
  Negative values grow down from 0; "signed": true prints +0.20 / -0.04.
  "y_break": true draws a break mark when the axis does not start at 0.
type "stacked": "layers": ["k=1", "k=10", "k=15"], values[layer][s].
  "mode": "overlap" (layers are cumulative, e.g. attack success at k attempts; default) or "stack" (parts add up).
type "hbar": rows of long labels. Panel keys: "labels": [...], values[s][row] (or a flat list for one series),
  optional "errors" (same shape), "overlay": [...] a darker subset drawn over series 0, with "overlay_label" at top level.
  "sort": "desc" orders rows by series 0. Axis keys are "x_min"/"x_max"/"x_step"; "x_label" names the axis.
type "line": panel key "lines": [{"series": "X 2.0", "x": [...], "y": [...],
  "err": [...] (error bars) or "lo"/"hi": [...] (shaded band), "labels": ["Low", "High", ...] (point labels),
  "dash": true}]. "x_log": true for cost, tokens or latency axes; "markers": true adds point markers.
"""
import json, math, sys
from html import escape

PALETTE = ["#2f6fde", "#f0a30a", "#1aa57a", "#ec6a3f", "#8b62d9", "#7f8a96"]
FONT = "Poppins, Helvetica, Arial, sans-serif"
W = 480
GRID, AXIS, INK, SUB = "#e3e3e3", "#999", "#222", "#5f6368"


# ---------- helpers ----------
def nice_ticks(lo, hi, n=5):
    span = hi - lo or 1
    raw = span / n
    mag = 10 ** math.floor(math.log10(raw))
    step = min((s * mag for s in (1, 2, 2.5, 5, 10) if s * mag >= raw), default=mag * 10)
    t = math.floor(lo / step + 1e-9) * step
    out = []
    while t <= hi + step * 1e-6:
        if t >= lo - step * 1e-6:
            out.append(round(t, 10))
        t += step
    return out, step


def ticks_for(lo, hi, step=None):
    if step:
        n = int(round((hi - lo) / step))
        return [round(lo + i * step, 10) for i in range(n + 1)], step
    return nice_ticks(lo, hi)


def tick_dec(step):
    s = f"{step:.6f}".rstrip("0").rstrip(".")
    return len(s.split(".")[1]) if "." in s else 0


def fmt(v, d, signed=False):
    s = f"{v:.{d}f}"
    return ("+" + s) if signed and v > 0 else s


def short_num(v):
    for div, suf in ((1e9, "B"), (1e6, "M"), (1e3, "k")):
        if abs(v) >= div:
            x = v / div
            return (f"{x:.0f}" if x == int(x) else f"{x:.1f}") + suf
    return f"{v:g}"


def mix(hex_color, t):
    """Blend a colour with white; t=0 keeps it, t=1 is white."""
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02x%02x%02x" % tuple(round(c + (255 - c) * t) for c in (r, g, b))


def wrap(text, width, max_lines=3):
    words, lines, cur = str(text).split(), [], ""
    for w_ in words:
        if len(cur) + len(w_) + 1 > width and cur:
            lines.append(cur)
            cur = w_
        else:
            cur = (cur + " " + w_).strip()
    if cur:
        lines.append(cur)
    return lines[:max_lines]


def color_of(spec, name_or_idx):
    colors = spec.get("colors") or PALETTE
    if isinstance(name_or_idx, int):
        return colors[name_or_idx % len(colors)]
    if name_or_idx in spec["series"]:
        return colors[spec["series"].index(name_or_idx) % len(colors)]
    return "#7f8a96"


def hatch_defs(colors):
    out = []
    for i, c in enumerate(colors):
        out.append(f'<pattern id="h{i}" patternUnits="userSpaceOnUse" width="3.2" height="3.2" '
                   f'patternTransform="rotate(45)"><rect width="3.2" height="3.2" fill="{mix(c, 0.55)}"/>'
                   f'<line x1="0" y1="0" x2="0" y2="3.2" stroke="{c}" stroke-width="1.5"/></pattern>')
    out.append('<pattern id="hg" patternUnits="userSpaceOnUse" width="3.2" height="3.2" patternTransform="rotate(45)">'
               '<rect width="3.2" height="3.2" fill="#d7d7d7"/><line x1="0" y1="0" x2="0" y2="3.2" '
               'stroke="#7f8a96" stroke-width="1.5"/></pattern>')
    return "<defs>" + "".join(out) + "</defs>"


def legend(items, y):
    """items: list of (label, swatch_fill, kind) where kind is 'box' or 'line'."""
    s = []
    widths = [len(lbl) * 4.6 + 22 for lbl, _, _ in items]
    lines, cur, cur_w = [], [], 0
    for it, w_ in zip(items, widths):
        if cur and cur_w + w_ > W - 20:
            lines.append((cur, cur_w))
            cur, cur_w = [], 0
        cur.append((it, w_))
        cur_w += w_
    if cur:
        lines.append((cur, cur_w))
    for li, (row, row_w) in enumerate(lines):
        lx = (W - row_w) / 2
        yy = y + li * 13
        for (lbl, fill, kind), w_ in row:
            if kind == "line":
                s.append(f'<line x1="{lx:.1f}" x2="{lx+10:.1f}" y1="{yy+8}" y2="{yy+8}" stroke="{fill}" stroke-width="1.6"/>')
                s.append(f'<circle cx="{lx+5:.1f}" cy="{yy+8}" r="1.8" fill="{fill}"/>')
            else:
                s.append(f'<rect x="{lx:.1f}" y="{yy+4}" width="8" height="8" fill="{fill}"/>')
            s.append(f'<text x="{lx+13:.1f}" y="{yy+11}" font-size="7.5" fill="{INK}">{escape(lbl)}</text>')
            lx += w_
    return s, len(lines) * 13 + 6


def y_axis(s, px, py, pw, ph, lo, hi, ticks, step, label, show_label, x0, ref=None, y_break=False):
    yv = lambda v: py + ph - (v - lo) / (hi - lo) * ph
    d = tick_dec(step)
    for t in ticks:
        y = yv(t)
        s.append(f'<line x1="{px}" x2="{px+pw}" y1="{y:.1f}" y2="{y:.1f}" stroke="{GRID}" stroke-width="0.6"/>')
        s.append(f'<text x="{px-4}" y="{y+2.5:.1f}" text-anchor="end" font-size="6.5" fill="#444">{fmt(t, d)}</text>')
    s.append(f'<line x1="{px}" x2="{px}" y1="{py}" y2="{py+ph}" stroke="{AXIS}" stroke-width="0.6"/>')
    if lo < 0 < hi:
        s.append(f'<line x1="{px}" x2="{px+pw}" y1="{yv(0):.1f}" y2="{yv(0):.1f}" stroke="#666" stroke-width="0.8"/>')
    if y_break and lo > 0:
        yb = py + ph - 6
        s.append(f'<rect x="{px-3}" y="{yb-3}" width="6" height="6" fill="#fff"/>')
        for dy in (-2, 2):
            s.append(f'<line x1="{px-4}" x2="{px+4}" y1="{yb+dy+1.5:.1f}" y2="{yb+dy-1.5:.1f}" stroke="{AXIS}" stroke-width="0.7"/>')
    if show_label and label:
        s.append(f'<text transform="translate({x0+9},{py+ph/2:.1f}) rotate(-90)" text-anchor="middle" '
                 f'font-size="6.5" fill="#444">{escape(label)}</text>')
    return yv


def draw_ref(s, spec, px, pw, yv, lo, hi):
    ref = spec.get("ref_line")
    if ref is not None and lo <= ref["value"] <= hi:
        y = yv(ref["value"])
        s.append(f'<line x1="{px}" x2="{px+pw}" y1="{y:.1f}" y2="{y:.1f}" stroke="#555" stroke-width="0.7" stroke-dasharray="3 2"/>')
        if ref.get("label"):
            s.append(f'<text x="{px+pw-2:.1f}" y="{y-2.5:.1f}" text-anchor="end" font-size="6" fill="#555" '
                     f'stroke="#fff" stroke-width="2" paint-order="stroke">{escape(ref["label"])}</text>')


def panel_title(s, p, cx, y0, w, rows):
    for i, line in enumerate(wrap(p.get("title", ""), max(8, int(w / 4.6)))):
        s.append(f'<text x="{cx:.1f}" y="{y0 + 10 + i*10}" text-anchor="middle" font-size="8.5" fill="{SUB}">{escape(line)}</text>')
    return 8 + 10 * rows if rows else 4


def err_bar(s, cx, y1, y2):
    s.append(f'<line x1="{cx:.1f}" x2="{cx:.1f}" y1="{y1:.1f}" y2="{y2:.1f}" stroke="{INK}" stroke-width="0.7"/>')
    for yy in (y1, y2):
        s.append(f'<line x1="{cx-2.5:.1f}" x2="{cx+2.5:.1f}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="{INK}" stroke-width="0.7"/>')


def x_names(s, spec, px, py, ph, slot, n, names):
    for i, name in enumerate(names[:n]):
        cx = px + slot * (i + 0.5)
        for j, line in enumerate(wrap(name, max(6, int(slot / 3.6)), 2)):
            s.append(f'<text x="{cx:.1f}" y="{py+ph+9+j*7.5:.1f}" text-anchor="middle" font-size="6.3" fill="#444">{escape(line)}</text>')


# ---------- bars (grouped, diverging) ----------
def panel_bars(spec, p, x0, y0, w, h, show_ylabel, trows):
    s = []
    nser = len(spec["series"])
    conds = spec.get("conditions") or [None]
    nc = len(conds)
    vals = p["values"]
    errs = p.get("errors")
    grid = [[v] if not isinstance(v, list) else v for v in vals]
    egrid = [[e] if not isinstance(e, list) else e for e in errs] if errs else [[0] * nc for _ in grid]
    flat = [(v, e) for row, erow in zip(grid, egrid) for v, e in zip(row, erow) if v is not None]
    top = max(v + e for v, e in flat)
    bot = min(v - e for v, e in flat)
    lo = p.get("y_min", min(0, bot * 1.15))
    hi = p.get("y_max", top * 1.15 if top > 0 else 0)
    ticks, step = ticks_for(lo, hi, p.get("y_step"))
    lo, hi = min(lo, ticks[0]), max(hi, ticks[-1])
    th = panel_title(s, p, x0 + 40 + (w - 46) / 2, y0, w - 46, trows)
    names_h = 18
    px, py, pw, ph = x0 + 40, y0 + th, w - 46, h - th - 6 - names_h
    yv = y_axis(s, px, py, pw, ph, lo, hi, ticks, step, spec.get("y_label", ""), show_ylabel, x0,
                spec.get("ref_line"), spec.get("y_break"))
    slot = pw / nser
    bw = slot * 0.66 / nc
    d = spec.get("decimals", 2)
    style = spec.get("condition_style", "hatch")
    for i in range(nser):
        for c in range(nc):
            v = grid[i][c] if c < len(grid[i]) else None
            if v is None:
                continue
            e = egrid[i][c] if c < len(egrid[i]) else 0
            cx = px + slot * i + slot * 0.17 + bw * (c + 0.5)
            col = color_of(spec, i)
            fill = col if c == 0 else (f"url(#h{i % len(spec.get('colors') or PALETTE)})" if style == "hatch" else mix(col, 0.5))
            base = yv(max(0, lo)) if lo >= 0 else yv(0)
            yt = yv(min(max(v, lo), hi))
            y_top, y_bot = min(base, yt), max(base, yt)
            s.append(f'<rect x="{cx-bw/2+0.3:.1f}" y="{y_top:.1f}" width="{bw-0.6:.1f}" height="{max(0.4, y_bot-y_top):.1f}" fill="{fill}"/>')
            if e:
                err_bar(s, cx, yv(min(v + e, hi)), yv(max(v - e, lo)))
            if v >= 0:
                ly = yv(min(v + e, hi)) - 3
            else:
                ly = yv(max(v - e, lo)) + 8
            fs = 6.3 if nc == 1 else 5.6
            s.append(f'<text x="{cx:.1f}" y="{ly:.1f}" text-anchor="middle" font-size="{fs}" fill="{INK}">'
                     f'{fmt(v, d, spec.get("signed"))}</text>')
    draw_ref(s, spec, px, pw, yv, lo, hi)
    if spec.get("x_names", True):
        x_names(s, spec, px, py, ph, slot, nser, spec["series"])
    return s


# ---------- stacked / overlapping ----------
def panel_stacked(spec, p, x0, y0, w, h, show_ylabel, trows):
    s = []
    nser = len(spec["series"])
    layers = spec["layers"]
    vals = p["values"]  # [layer][series]
    mode = spec.get("mode", "overlap")
    if mode == "stack":
        tops = [sum((vals[l][i] or 0) for l in range(len(layers))) for i in range(nser)]
    else:
        tops = [max((vals[l][i] or 0) for l in range(len(layers))) for i in range(nser)]
    lo = p.get("y_min", 0)
    hi = p.get("y_max", max(tops) * 1.15 or 1)
    ticks, step = ticks_for(lo, hi, p.get("y_step"))
    hi = max(hi, ticks[-1])
    th = panel_title(s, p, x0 + 40 + (w - 46) / 2, y0, w - 46, trows)
    names_h = 18
    px, py, pw, ph = x0 + 40, y0 + th, w - 46, h - th - 6 - names_h
    yv = y_axis(s, px, py, pw, ph, lo, hi, ticks, step, spec.get("y_label", ""), show_ylabel, x0, spec.get("ref_line"))
    slot = pw / nser
    bw = slot * 0.62
    d = spec.get("decimals", 1)
    nl = len(layers)
    for i in range(nser):
        cx = px + slot * (i + 0.5)
        col = color_of(spec, i)
        shade = lambda l: mix(col, 0.62 * l / max(1, nl - 1))
        if mode == "stack":
            acc = 0
            for l in range(nl):
                v = vals[l][i] or 0
                y1, y2 = yv(acc + v), yv(acc)
                s.append(f'<rect x="{cx-bw/2:.1f}" y="{y1:.1f}" width="{bw:.1f}" height="{y2-y1:.1f}" fill="{shade(l)}"/>')
                if y2 - y1 > 8:
                    s.append(f'<text x="{cx:.1f}" y="{(y1+y2)/2+2:.1f}" text-anchor="middle" font-size="5.6" fill="#fff">{fmt(v, d)}</text>')
                acc += v
            s.append(f'<text x="{cx:.1f}" y="{yv(acc)-3:.1f}" text-anchor="middle" font-size="6.3" fill="{INK}">{fmt(acc, d)}</text>')
        else:
            order = sorted(range(nl), key=lambda l: -(vals[l][i] or 0))
            prev_y = None
            for l in order:
                v = vals[l][i] or 0
                y1 = yv(v)
                s.append(f'<rect x="{cx-bw/2:.1f}" y="{y1:.1f}" width="{bw:.1f}" height="{yv(lo)-y1:.1f}" fill="{shade(l)}"/>')
                if prev_y is None or prev_y - y1 < -7 or prev_y - y1 > 7:
                    s.append(f'<text x="{cx:.1f}" y="{y1-2:.1f}" text-anchor="middle" font-size="5.6" fill="{INK}">{fmt(v, d)}</text>')
                    prev_y = y1
    draw_ref(s, spec, px, pw, yv, lo, hi)
    x_names(s, spec, px, py, ph, slot, nser, spec["series"])
    return s


# ---------- horizontal bars ----------
def panel_hbar(spec, p, x0, y0, w, h, show_ylabel, trows):
    s = []
    labels = list(p["labels"])
    vals = p["values"]
    multi = isinstance(vals[0], list)
    grid = vals if multi else [vals]
    errs = p.get("errors")
    egrid = (errs if multi else [errs]) if errs else [[0] * len(labels) for _ in grid]
    overlay = p.get("overlay")
    order = list(range(len(labels)))
    if spec.get("sort") == "desc":
        order.sort(key=lambda r: -(grid[0][r] or 0))
    ns = len(grid)
    lab_w = min(w * 0.42, max(len(l) for l in labels) * 3.4 + 8) if p.get("show_labels", True) else 6
    lab_chars = max(10, int((lab_w - 6) / 3.3))
    th = panel_title(s, p, x0 + lab_w + (w - lab_w - 8) / 2, y0, w - lab_w - 8, trows)
    px, py, pw = x0 + lab_w, y0 + th, w - lab_w - 14
    row_h = max(11, 4 + ns * 6.5)
    ph = row_h * len(labels)
    allv = [v + e for row, er in zip(grid, egrid) for v, e in zip(row, er) if v is not None]
    lo = p.get("x_min", 0)
    hi = p.get("x_max", max(allv) * 1.12)
    ticks, step = ticks_for(lo, hi, p.get("x_step"))
    hi = max(hi, ticks[-1])
    xv = lambda v: px + (v - lo) / (hi - lo) * pw
    td = tick_dec(step)
    for t in ticks:
        x = xv(t)
        s.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{py}" y2="{py+ph}" stroke="{GRID}" stroke-width="0.6"/>')
        s.append(f'<text x="{x:.1f}" y="{py+ph+8}" text-anchor="middle" font-size="6.3" fill="#444">{fmt(t, td)}</text>')
    s.append(f'<line x1="{px}" x2="{px}" y1="{py}" y2="{py+ph}" stroke="{AXIS}" stroke-width="0.6"/>')
    if spec.get("x_label"):
        s.append(f'<text x="{px+pw/2:.1f}" y="{py+ph+17}" text-anchor="middle" font-size="6.5" fill="#444">{escape(spec["x_label"])}</text>')
    d = spec.get("decimals", 2)
    bh = (row_h - 4) / ns
    for k, r in enumerate(order):
        ry = py + k * row_h + 2
        if p.get("show_labels", True):
            lines = wrap(labels[r], lab_chars, 2)
            for j, line in enumerate(lines):
                yy = ry + row_h / 2 + 2 - (len(lines) - 1) * 3.4 + j * 6.8
                s.append(f'<text x="{px-4:.1f}" y="{yy:.1f}" text-anchor="end" font-size="6" fill="{INK}">{escape(line)}</text>')
        for si in range(ns):
            v = grid[si][r]
            if v is None:
                continue
            e = egrid[si][r] or 0
            by = ry + si * bh
            col = "#c9c9c9" if overlay and ns == 1 else color_of(spec, si if multi else p.get("series", 0))
            s.append(f'<rect x="{px:.1f}" y="{by:.1f}" width="{max(0.4, xv(v)-px):.1f}" height="{bh-0.8:.1f}" fill="{col}"/>')
            if e:
                x1, x2 = xv(max(lo, v - e)), xv(min(hi, v + e))
                cy = by + (bh - 0.8) / 2
                s.append(f'<line x1="{x1:.1f}" x2="{x2:.1f}" y1="{cy:.1f}" y2="{cy:.1f}" stroke="{INK}" stroke-width="0.6"/>')
            if spec.get("value_labels", ns == 1):
                s.append(f'<text x="{xv(v+e)+2:.1f}" y="{by+bh/2+1.8:.1f}" font-size="5.6" fill="{INK}">{fmt(v, d)}</text>')
        if overlay and overlay[r] is not None:
            s.append(f'<rect x="{px:.1f}" y="{ry+bh*0.18:.1f}" width="{max(0.4, xv(overlay[r])-px):.1f}" height="{bh*0.64-0.8:.1f}" fill="#141413"/>')
    return s, th + ph + 22


# ---------- lines ----------
def panel_line(spec, p, x0, y0, w, h, show_ylabel, trows):
    s = []
    lines = p["lines"]
    xs = [x for ln in lines for x in ln["x"]]
    ys = [y for ln in lines for y in (ln.get("hi") or ln["y"])]
    ys_lo = [y for ln in lines for y in (ln.get("lo") or ln["y"])]
    errs = [e for ln in lines for e in (ln.get("err") or [])]
    log = spec.get("x_log")
    xmin, xmax = p.get("x_min", min(xs)), p.get("x_max", max(xs))
    lo = p.get("y_min", min(0, min(ys_lo)))
    hi = p.get("y_max", max(ys) + (max(errs) if errs else 0))
    hi = hi * 1.08 if "y_max" not in p and hi > 0 else hi
    ticks, step = ticks_for(lo, hi, p.get("y_step"))
    lo, hi = min(lo, ticks[0]), max(hi, ticks[-1])
    th = panel_title(s, p, x0 + 40 + (w - 50) / 2, y0, w - 50, trows)
    px, py, pw, ph = x0 + 40, y0 + th, w - 50, h - th - 6 - (22 if spec.get("x_label") else 14)
    yv = y_axis(s, px, py, pw, ph, lo, hi, ticks, step, spec.get("y_label", ""), show_ylabel, x0, spec.get("ref_line"))
    if log:
        lx0, lx1 = math.log10(xmin), math.log10(xmax)
        xv = lambda x: px + (math.log10(x) - lx0) / (lx1 - lx0 or 1) * pw
        xt = []
        for e in range(math.floor(lx0), math.ceil(lx1) + 1):
            for m in (1, 2, 5):
                v = m * 10 ** e
                if xmin <= v <= xmax:
                    xt.append(v)
        xlab = [short_num(v) for v in xt]
    else:
        xv = lambda x: px + (x - xmin) / ((xmax - xmin) or 1) * pw
        xt, xstep = ticks_for(xmin, xmax, p.get("x_step"))
        xlab = [fmt(v, tick_dec(xstep)) for v in xt]
    s.append(f'<line x1="{px}" x2="{px+pw}" y1="{py+ph}" y2="{py+ph}" stroke="{AXIS}" stroke-width="0.6"/>')
    for v, lbl in zip(xt, xlab):
        x = xv(v)
        s.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{py+ph}" y2="{py+ph+2.5}" stroke="{AXIS}" stroke-width="0.6"/>')
        s.append(f'<text x="{x:.1f}" y="{py+ph+9}" text-anchor="middle" font-size="6.3" fill="#444">{escape(lbl)}</text>')
    if spec.get("x_label"):
        s.append(f'<text x="{px+pw/2:.1f}" y="{py+ph+18}" text-anchor="middle" font-size="6.5" fill="#444">{escape(spec["x_label"])}</text>')
    for ln in lines:
        col = color_of(spec, ln.get("series", 0))
        pts = [(xv(x), yv(y)) for x, y in zip(ln["x"], ln["y"]) if y is not None]
        if ln.get("lo") and ln.get("hi"):
            up = [(xv(x), yv(y)) for x, y in zip(ln["x"], ln["hi"])]
            dn = [(xv(x), yv(y)) for x, y in zip(ln["x"], ln["lo"])][::-1]
            poly = " ".join(f"{a:.1f},{b:.1f}" for a, b in up + dn)
            s.append(f'<polygon points="{poly}" fill="{col}" fill-opacity="0.18" stroke="none"/>')
        dash = ' stroke-dasharray="4 2"' if ln.get("dash") else ""
        path = " ".join(f"{a:.1f},{b:.1f}" for a, b in pts)
        s.append(f'<polyline points="{path}" fill="none" stroke="{col}" stroke-width="1.3"{dash}/>')
        for k, (a, b) in enumerate(pts):
            if ln.get("err"):
                e = ln["err"][k]
                if e:
                    err_bar(s, a, yv(min(hi, ln["y"][k] + e)), yv(max(lo, ln["y"][k] - e)))
            if spec.get("markers") or ln.get("labels"):
                s.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="1.9" fill="{col}"/>')
            if ln.get("labels") and k < len(ln["labels"]) and ln["labels"][k]:
                s.append(f'<text x="{a:.1f}" y="{b-4:.1f}" text-anchor="middle" font-size="5.8" fill="{INK}">{escape(ln["labels"][k])}</text>')
    draw_ref(s, spec, px, pw, yv, lo, hi)
    return s


# ---------- main ----------
def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    spec = json.load(open(sys.argv[1], encoding="utf-8"))
    kind = spec.get("type", "bars")
    series = spec["series"]
    colors = spec.get("colors") or PALETTE
    panels = spec["panels"]
    cols = max(1, min(spec.get("columns", 3 if kind != "hbar" else 1), len(panels)))
    rows = math.ceil(len(panels) / cols)
    s = [hatch_defs(colors)]
    head = 0
    if spec.get("title"):
        for i, line in enumerate(wrap(spec["title"], 60, 2)):
            s.append(f'<text x="{W/2}" y="{18 + i*17}" text-anchor="middle" font-size="14" font-weight="500" fill="#141413">{escape(line)}</text>')
        head += 26 + 17 * (len(wrap(spec["title"], 60, 2)) - 1)
    items = []
    if kind == "stacked":
        nl = len(spec["layers"])
        items = [(lbl, mix("#555555", 0.62 * l / max(1, nl - 1)), "box") for l, lbl in enumerate(spec["layers"])]
    elif kind == "hbar" and not isinstance(panels[0]["values"][0], list):
        if panels[0].get("overlay"):
            items = [(spec.get("series_label", series[0]), "#c9c9c9", "box"), (spec.get("overlay_label", "Subset"), "#141413", "box")]
    else:
        items = [(n, colors[i % len(colors)], "line" if kind == "line" else "box") for i, n in enumerate(series)]
    if kind == "bars" and spec.get("conditions") and len(spec["conditions"]) > 1:
        style = spec.get("condition_style", "hatch")
        items += [(spec["conditions"][0], "#7f8a96", "box"),
                  (spec["conditions"][1], "url(#hg)" if style == "hatch" else "#c5cad0", "box")]
    if items:
        leg, lh = legend(items, head)
        s += leg
        head += lh
    pw = W / cols
    if kind == "hbar":
        y = head
        heights = []
        for r in range(rows):
            row_h = 0
            for c in range(cols):
                k = r * cols + c
                if k >= len(panels):
                    break
                part, hh = panel_hbar(spec, panels[k], c * pw, y, pw, 0, c == 0, 1 if any(q.get("title") for q in panels) else 0)
                s += part
                row_h = max(row_h, hh)
            y += row_h + 4
        H = y + 2
    else:
        ph = spec.get("panel_height", 150 if cols > 1 else 230)
        trows = max(len(wrap(p.get("title", ""), max(8, int((pw - 46) / 4.6)))) if p.get("title") else 0 for p in panels)
        fn = {"bars": panel_bars, "stacked": panel_stacked, "line": panel_line}[kind]
        for k, p in enumerate(panels):
            r, c = divmod(k, cols)
            s += fn(spec, p, c * pw, head + r * ph, pw, ph, c == 0, trows)
        H = head + rows * ph + 4
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H:.0f}" width="{W}" height="{H:.0f}" '
           f'font-family="{FONT}">\n<rect width="100%" height="100%" fill="#fff"/>\n' + "\n".join(s) + "\n</svg>\n")
    open(sys.argv[2], "w", encoding="utf-8").write(svg)
    print(f"OK: {sys.argv[2]} ({kind}, {len(panels)} panels)")


if __name__ == "__main__":
    main()
