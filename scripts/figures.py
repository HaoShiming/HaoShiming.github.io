# -*- coding: utf-8 -*-
"""Bespoke SVG figures for the Paper Companion pages.

Every figure is drawn from the numbers reported in the corresponding paper;
diagrams are editorial schematics. No external libraries or IDs are used, so
the same markup can safely appear twice (Chinese and English blocks).
"""
from html import escape

INK = "#171512"
INK2 = "#3A352E"
MUTED = "#716A5E"
PEACH = "#C9482F"
PEACH_SOFT = "#E96548"
PINE = "#153B33"
SAGE = "#7E9A83"
CREAM = "#F6F0E4"
LINE = "#D8D0C2"
GREEN_FILL = "#E3E9D8"
RED_FILL = "#F7DDD5"
SAND = "#EFE6D6"

MONO = "IBM Plex Mono, monospace"
SANS = "Manrope, PingFang SC, Microsoft YaHei, sans-serif"
SERIF = "Fraunces, Georgia, serif"
ZHSERIF = "Songti SC, Noto Serif SC, SimSun, serif"


def tx(x, y, s, size=11, fill=INK, anchor="start", font=MONO, weight=500,
       style="normal", spacing=None, opacity=None, extra=""):
    attrs = [
        f'x="{x:.1f}"', f'y="{y:.1f}"', f'fill="{fill}"',
        f'font-family="{font}"', f'font-size="{size}"', f'font-weight="{weight}"',
    ]
    if anchor != "start":
        attrs.append(f'text-anchor="{anchor}"')
    if style != "normal":
        attrs.append(f'font-style="{style}"')
    if spacing is not None:
        attrs.append(f'letter-spacing="{spacing}"')
    if opacity is not None:
        attrs.append(f'opacity="{opacity}"')
    if extra:
        attrs.append(extra)
    return f'<text {" ".join(attrs)}>{escape(str(s))}</text>'


def line(x1, y1, x2, y2, stroke=INK, sw=1.2, dash=None, opacity=None, cap="butt"):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' opacity="{opacity}"' if opacity is not None else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{stroke}" stroke-width="{sw}" stroke-linecap="{cap}"{d}{o}/>')


def rect(x, y, w, h, fill="none", stroke=INK, sw=1.2, rx=2, opacity=None, dash=None, extra=""):
    o = f' opacity="{opacity}"' if opacity is not None else ""
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{o}{d} {extra}/>')


def path(d, stroke=INK, sw=1.6, fill="none", dash=None, opacity=None, cap="round", join="round"):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' opacity="{opacity}"' if opacity is not None else ""
    return (f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
            f'stroke-linecap="{cap}" stroke-linejoin="{join}"{da}{o}/>')


def circle(cx, cy, r, fill=INK, stroke="none", sw=0, opacity=None):
    o = f' opacity="{opacity}"' if opacity is not None else ""
    return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"{o}/>')


def square(cx, cy, half, fill=PEACH, stroke="none", sw=0, opacity=None):
    return rect(cx - half, cy - half, half * 2, half * 2, fill=fill, stroke=stroke, sw=sw, rx=0, opacity=opacity)


def poly(points, fill=INK, opacity=None):
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    o = f' opacity="{opacity}"' if opacity is not None else ""
    return f'<polygon points="{p}" fill="{fill}"{o}/>'


def arrow(x1, y1, x2, y2, color=INK, sw=1.5, dash=None, op=None, head=8):
    """Straight arrow with a small solid arrowhead (no marker IDs)."""
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(ang), y2 - head * math.sin(ang)
    left = (bx - head * 0.55 * math.sin(ang), by + head * 0.55 * math.cos(ang))
    right = (bx + head * 0.55 * math.sin(ang), by - head * 0.55 * math.cos(ang))
    return (line(x1, y1, bx, by, stroke=color, sw=sw, dash=dash, opacity=op) +
            poly([(x2, y2), left, right], fill=color, opacity=op))


def arrowhead(x, y, ang_deg, color=INK, size=9, opacity=None):
    import math
    a = math.radians(ang_deg)
    bx, by = x - size * math.cos(a), y - size * math.sin(a)
    left = (bx - size * 0.55 * math.sin(a), by + size * 0.55 * math.cos(a))
    right = (bx + size * 0.55 * math.sin(a), by - size * 0.55 * math.cos(a))
    return poly([(x, y), left, right], fill=color, opacity=opacity)


def xmap(v, vmin, vmax, x0, x1):
    return x0 + (v - vmin) / (vmax - vmin) * (x1 - x0)


def ymap(v, vmin, vmax, y0, y1):
    """y0 = bottom pixel, y1 = top pixel."""
    return y0 - (v - vmin) / (vmax - vmin) * (y0 - y1)


def svg(w, h, body, label=""):
    return (f'<svg viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="{escape(label)}" '
            f'xmlns="http://www.w3.org/2000/svg" focusable="false">{body}</svg>')


# ---------------------------------------------------------------------------
# P01 — bias under long-range dependence
# ---------------------------------------------------------------------------
def fig_p01(lang):
    zh = lang == "zh"
    W, H = 860, 430
    L, R, T, B = 76, 42, 58, 66
    y0, y1 = B, T
    plot_b = H - B
    body = []
    # grid & y axis
    for v in [0, 0.5, 1.0, 1.5, 2.0]:
        yy = ymap(v, 0, 2.0, plot_b, T)
        body.append(line(L, yy, W - R, yy, stroke=LINE, sw=1, dash=None if v == 0 else "2 4"))
        body.append(tx(L - 10, yy + 3.5, f"{v:.1f}", 10, MUTED, anchor="end"))
    body.append(tx(21, (plot_b + T) / 2, "平均偏误" if zh else "Average bias", 11, MUTED,
                   anchor="middle", font=SANS, extra=f'transform="rotate(-90 21 {(plot_b + T) / 2:.1f})"'))
    xs = [150, 430, 710]
    for xx, lab in zip(xs, ["T = 100", "T = 300", "T = 500"]):
        body.append(tx(xx, plot_b + 28, lab, 10.5, MUTED, anchor="middle"))
    body.append(tx((L + W - R) / 2, H - 14, "样本长度 T" if zh else "Sample length T", 11, MUTED, anchor="middle", font=SANS))
    series = [
        ("TWFE", [1.874, 0.914, 0.843], MUTED, "diamond", "6 4", 2.0),
        ("交错 DID" if zh else "Staggered DID", [0.552, 0.494, 0.598], SAGE, "triangle", "2 3", 1.6),
        ("所提 θ_ATT,2" if zh else "Proposed θ_ATT,2", [0.585, 0.361, 0.140], PINE, "circle", None, 2.4),
        ("所提 θ_ATT,1" if zh else "Proposed θ_ATT,1", [0.428, 0.291, 0.142], PEACH, "square", None, 2.6),
    ]
    for name, vals, color, marker, dash, sw in series:
        pts = [(xx, ymap(v, 0, 2.0, plot_b, T)) for xx, v in zip(xs, vals)]
        d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        body.append(path(d, stroke=color, sw=sw, dash=dash))
        for (px, py), v in zip(pts, vals):
            if marker == "circle":
                body.append(circle(px, py, 5.2, fill=CREAM, stroke=color, sw=2.2))
            elif marker == "square":
                body.append(square(px, py, 4.8, fill=color))
            elif marker == "triangle":
                body.append(poly([(px, py - 5.6), (px - 5.4, py + 4.4), (px + 5.4, py + 4.4)], fill=color))
            else:
                body.append(poly([(px, py - 6), (px + 6, py), (px, py + 6), (px - 6, py)], fill=color))
        # end labels for clarity
    # callout for proposed theta at T=500
    px, py = xs[2], ymap(0.142, 0, 2.0, plot_b, T)
    body.append(line(px + 22, py - 24, px + 88, py - 52, stroke=PEACH, sw=1))
    body.append(tx(px + 94, py - 52, "θ_ATT,1: 0.142" if zh else "θ_ATT,1: 0.142", 11, PEACH, weight=600))
    body.append(tx(px + 94, py - 36, "vs TWFE 0.843", 10, MUTED))
    # legend
    lx = 92
    ly = 28
    for i, (name, vals, color, marker, dash, sw) in enumerate(series):
        xx = lx + i * (160 if not zh else 165)
        body.append(line(xx, ly, xx + 24, ly, stroke=color, sw=sw, dash=dash))
        body.append(circle(xx + 12, ly, 4, fill=color) if marker in ("circle", "square", "diamond") else poly([(xx + 12, ly - 4.5), (xx + 16, ly + 3.5), (xx + 8, ly + 3.5)], fill=color))
        body.append(tx(xx + 21 if i < 3 else xx + 30, ly + 4, name, 10.2, INK2, weight=550, font=SANS))
    return svg(W, H, "".join(body), "Average bias of estimators under long-range dependence")


# ---------------------------------------------------------------------------
# P02 — FFT vs dense scalability (log-log)
# ---------------------------------------------------------------------------
def fig_p02(lang):
    zh = lang == "zh"
    W, H = 860, 440
    body = []
    # plotting box
    px0, px1, py_top, py_bot = 92, 782, 64, 352
    import math
    nx = [256, 1024, 2304, 9216, 16384]
    def X(n):
        return xmap(math.log10(n), math.log10(200), math.log10(18000), px0, px1)
    def Y(ms):
        return ymap(math.log10(ms), -3, 1, py_bot, py_top)
    for exp, lab in [(-3, "0.001"), (-2, "0.01"), (-1, "0.1"), (0, "1"), (1, "10")]:
        yy = ymap(exp, -3, 1, py_bot, py_top)
        body.append(line(px0, yy, px1, yy, stroke=LINE, sw=1, dash="2 4"))
        body.append(tx(px0 - 10, yy + 3.5, lab, 10, MUTED, anchor="end"))
        body.append(tx(px1 + 10, yy + 3.5, lab, 9, MUTED, anchor="start", opacity=.75))
    body.append(tx(28, (py_top + py_bot) / 2, "每次算子应用的耗时（毫秒，对数）" if zh else "Time per operator application (ms, log)", 11, MUTED,
                   anchor="middle", font=SANS, extra=f'transform="rotate(-90 28 {(py_top + py_bot) / 2:.1f})"'))
    for n in nx:
        xx = X(n)
        body.append(line(xx, py_bot, xx, py_bot + 5, stroke=INK, sw=1))
        body.append(line(xx, py_top, xx, py_bot, stroke=LINE, sw=1, dash="2 4", opacity=.55))
        body.append(tx(xx, py_bot + 22, str(n), 10, INK2, anchor="middle"))
    body.append(tx((px0 + px1) / 2, py_bot + 44, "结构算子维度 N = m²（对数轴）" if zh else "Operator dimension N = m² (log scale)", 11, MUTED, anchor="middle", font=SANS))
    # memory strip
    mem = ["1 MB", "8 MB", "42 MB", "679 MB", "2.1 GB"]
    body.append(tx(px0, 402, "显式稠密矩阵内存" if zh else "Explicit dense-matrix memory", 9.5, MUTED, font=SANS))
    for n, m in zip(nx, mem):
        body.append(tx(X(n), 420, m, 9.5, MUTED, anchor="middle"))
    # series
    fft = [0.020, 0.026, 0.042, 0.113, 0.261]
    dense = [0.003, 0.074, 0.764]
    pts = [(X(n), Y(v)) for n, v in zip(nx, fft)]
    body.append(path("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts), stroke=PEACH, sw=2.6))
    for (x, y), v in zip(pts, fft):
        body.append(circle(x, y, 5.2, fill=PEACH))
    dpts = [(X(n), Y(v)) for n, v in zip(nx[:3], dense)]
    body.append(path("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in dpts), stroke=PINE, sw=2.2, dash="7 5"))
    for (x, y), v in zip(dpts, dense):
        body.append(square(x, y, 4.6, fill=PINE))
    # annotate 18x
    ax, ay = X(2304), Y(0.764)
    bx, by = X(2304), Y(0.042)
    body.append(tx(X(2304) + 14, (ay + by) / 2 + 18, "18×" if zh else "18× faster", 13, PEACH, weight=600, font=SERIF))
    body.append(tx(X(2304) + 14, (ay + by) / 2 + 33, "0.764 ms → 0.042 ms", 9.5, MUTED))
    # dense infeasible
    body.append(tx(X(6400), Y(0.05), "显式稠密矩阵不可行" if zh else "explicit dense matrix infeasible", 10, PINE, anchor="middle", font=SANS))
    body.append(tx(X(6400), Y(0.025), "N ≥ 4096 · 2.1 GB at N = 16384" if not zh else "N ≥ 4096 · N=16384 时需 2.1 GB", 9.2, MUTED, anchor="middle"))
    # legend
    body.append(line(px0, 34, px0 + 24, 34, stroke=PEACH, sw=2.6))
    body.append(circle(px0 + 12, 34, 4.2, fill=PEACH))
    body.append(tx(px0 + 32, 38, "结构 FFT 算子" if zh else "Structured FFT operator", 10.5, INK2, font=SANS, weight=600))
    body.append(line(px0 + 210, 34, px0 + 234, 34, stroke=PINE, sw=2.2, dash="7 5"))
    body.append(square(px0 + 222, 34, 4, fill=PINE))
    body.append(tx(px0 + 242, 38, "显式稠密矩阵" if zh else "Explicit dense matrix", 10.5, INK2, font=SANS, weight=600))
    return svg(W, H, "".join(body), "Log-log scaling of structured FFT operator versus explicit dense matrix")


# ---------------------------------------------------------------------------
# P03 — forest plot of indirect effects via social bonds
# ---------------------------------------------------------------------------
def fig_p03(lang):
    zh = lang == "zh"
    W, H = 860, 350
    body = []
    px0, px1, top = 300, 812, 58
    rows = [
        ("单亲留守" if zh else "One parent, left-behind", 0.219, 0.043, 0.395, "*"),
        ("祖辈/他人照护留守" if zh else "Grandparent/other caregiver, left-behind", 0.532, 0.225, 0.840, "**"),
        ("单亲家庭破损" if zh else "One parent, broken", 0.387, 0.048, 0.726, "*"),
        ("祖辈/他人照护破损" if zh else "Grandparent/other caregiver, broken", 0.928, 0.335, 1.521, "**"),
    ]
    lo, hi = -0.1, 1.6
    def X(v):
        return xmap(v, lo, hi, px0, px1)
    for v in [0.0, 0.4, 0.8, 1.2, 1.6]:
        xx = X(v)
        body.append(line(xx, 48, xx, 282, stroke=LINE, sw=1, dash="2 4"))
        body.append(tx(xx, 302, f"{v:.1f}", 10, MUTED, anchor="middle"))
    body.append(line(X(0), 48, X(0), 282, stroke=INK, sw=1.6))
    body.append(tx(X(0) + 4, 40, "0", 9.5, INK, anchor="middle"))
    for i, (label, est, a, b, stars) in enumerate(rows):
        yy = 84 + i * 54
        body.append(tx(px0 - 22, yy - 3, label, 12, INK, anchor="end", font=SANS, weight=650))
        body.append(tx(px0 - 22, yy + 14, f"{est:.3f} {stars}  [{a:.3f}, {b:.3f}]", 10.3, MUTED, anchor="end"))
        body.append(line(X(a), yy, X(b), yy, stroke=INK, sw=2.2, cap="round"))
        body.append(line(X(a), yy - 5, X(a), yy + 5, stroke=INK, sw=1.6))
        body.append(line(X(b), yy - 5, X(b), yy + 5, stroke=INK, sw=1.6))
        body.append(square(X(est), yy, 5.2, fill=PEACH))
    body.append(tx(px0, 330, "潜变量指数尺度 · 参照组：与双亲同住 · 95% 置信区间" if zh else "Latent-index scale · reference: living with both parents · 95% CI", 10, MUTED, font=SANS))
    body.append(tx(px1, 330, "普通自助法" if zh else "Ordinary bootstrap", 10, MUTED, anchor="end", font=SANS))
    body.append(tx(px0, 40, "经社会联结的间接效应" if zh else "Indirect effect via Social Bonds", 11, INK2, font=SANS, weight=650))
    return svg(W, H, "".join(body), "Forest plot of indirect effects via social bonds")


# ---------------------------------------------------------------------------
# P04 — current vs Ogden compensation (normalised schematic)
# ---------------------------------------------------------------------------
def fig_p04(lang):
    zh = lang == "zh"
    W, H = 860, 430
    body = []
    L, R, T, B = 76, 44, 58, 70
    pb = H - B
    def X(a):
        return xmap(a, 0, 1, L, W - R)
    def Y(v):
        return ymap(v, 0, 100, pb, T)

    def current(a):
        return 8 + 84 * a

    def ogden(a):
        return current(a) + 26 * __import__("math").exp(-((a - 0.73) / 0.24) ** 2) + 1.5
    import math
    for v in [0, 20, 40, 60, 80, 100]:
        yy = Y(v)
        body.append(line(L, yy, W - R, yy, stroke=LINE, sw=1, dash="2 4"))
        body.append(tx(L - 10, yy + 3.5, str(v), 10, MUTED, anchor="end"))
    for a in [0, 0.2, 0.4, 0.6, 0.73, 0.8, 1.0]:
        xx = X(a)
        body.append(tx(xx, pb + 24, f"{a:.2f}" if a != 0.73 else "0.73", 10, PEACH if a == 0.73 else MUTED, anchor="middle", weight=600 if a == 0.73 else 500))
    body.append(tx((L + W - R) / 2, H - 16, "伤残系数 α" if zh else "Disability coefficient α", 11, MUTED, anchor="middle", font=SANS))
    body.append(tx(22, (T + pb) / 2, "赔偿水平（归一化示意）" if zh else "Award level (normalised schematic)", 11, MUTED,
                   anchor="middle", font=SANS, extra=f'transform="rotate(-90 22 {(T + pb) / 2:.1f})"'))
    # shaded gap
    n = 60
    up = [(X(i / n), Y(ogden(i / n))) for i in range(n + 1)]
    dn = [(X(i / n), Y(current(i / n))) for i in range(n, -1, -1)]
    body.append(poly(up + dn, fill=PEACH, opacity=.12))
    for fn, color, sw in [(current, PINE, 2.6), (ogden, PEACH, 2.8)]:
        d = "M" + " L".join(f"{X(i / 50):.1f} {Y(fn(i / 50)):.1f}" for i in range(51))
        body.append(path(d, stroke=color, sw=sw))
    xx = X(0.73)
    body.append(line(xx, T + 8, xx, pb, stroke=PEACH, sw=1.3, dash="4 4"))
    body.append(tx(xx + 10, T + 26, "差额最大处 α = 0.73" if zh else "Largest gap at α = 0.73", 11, PEACH, weight=600, font=SANS))
    # labels
    body.append(tx(X(0.13), Y(ogden(0.13)) - 14, "奥格登差额法" if zh else "Ogden difference", 11.5, PEACH, weight=650, font=SANS))
    body.append(tx(X(0.06), Y(current(0.06)) + 24, "现行等额法" if zh else "Current equal-amount", 11.5, PINE, weight=650, font=SANS))
    body.append(tx(L, 32, "模拟赔偿曲线（1,000 次蒙特卡罗，r = 2.5%）" if zh else "Simulated awards (1,000 Monte Carlo draws, r = 2.5%)", 11, INK2, font=SANS, weight=600))
    body.append(tx(W - R, 32, "示意性归一化曲线" if zh else "Normalised schematic curves", 9.5, MUTED, anchor="end"))
    body.append(tx(L, pb + 46, "奥格登法在所有 α 上均高于现行法" if zh else "Ogden exceeds the current method at every α", 10.3, MUTED, font=SANS))
    return svg(W, H, "".join(body), "Schematic comparison of current and Ogden compensation methods")


# ---------------------------------------------------------------------------
# P05 — omitted-variable bias under kernel estimators
# ---------------------------------------------------------------------------
def fig_p05(lang):
    zh = lang == "zh"
    W, H = 860, 420
    L, R, T, B = 76, 46, 58, 64
    pb = H - B
    body = []
    nx = [50, 100, 150]
    xs = [170, 430, 690]
    def Y(v):
        return ymap(v, 0, 0.45, pb, T)
    for v in [0, 0.1, 0.2, 0.3, 0.4]:
        yy = Y(v)
        body.append(line(L, yy, W - R, yy, stroke=LINE, sw=1, dash="2 4"))
        body.append(tx(L - 10, yy + 3.5, f"{v:.1f}", 10, MUTED, anchor="end"))
    for xx, n in zip(xs, nx):
        body.append(line(xx, pb, xx, pb + 5, stroke=INK, sw=1))
        body.append(tx(xx, pb + 24, f"N = {n}", 10.5, MUTED, anchor="middle"))
    body.append(tx((L + W - R) / 2, H - 14, "样本量 N" if zh else "Sample size N", 11, MUTED, anchor="middle", font=SANS))
    body.append(tx(22, (T + pb) / 2, "基于熵的偏误 Sρ" if zh else "Entropy-based bias Sρ", 11, MUTED, anchor="middle", font=SANS,
                   extra=f'transform="rotate(-90 22 {(T + pb) / 2:.1f})"'))
    series = [
        ("Nadaraya–Watson", [0.4027, 0.4226, 0.3673], MUTED, "diamond", "5 4", 2.2),
        ("Gasser–Müller", [0.1070, 0.0790, 0.0592], PINE, "square", None, 2.4),
        ("局部线性" if zh else "Local linear", [0.1051, 0.0742, 0.0467], PEACH, "circle", None, 2.5),
    ]
    for name, vals, color, mk, dash, sw in series:
        pts = [(xx, Y(v)) for xx, v in zip(xs, vals)]
        body.append(path("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts), stroke=color, sw=sw, dash=dash))
        for x, y in pts:
            if mk == "circle":
                body.append(circle(x, y, 5.2, fill=CREAM, stroke=color, sw=2.2))
            elif mk == "square":
                body.append(square(x, y, 4.5, fill=color))
            else:
                body.append(poly([(x, y - 5.6), (x + 6, y), (x, y + 5.6), (x - 6, y)], fill=color))
    # values for LL/GM at N=50/150
    body.append(tx(xs[0] - 4, Y(0.105) - 14, "0.105", 10, PEACH, anchor="middle", weight=600))
    body.append(tx(xs[2] + 2, Y(0.0467) - 15, "0.047", 10, PEACH, anchor="middle", weight=600))
    body.append(tx(xs[2] - 4, Y(0.0592) - 24, "0.059", 10, PINE, anchor="middle", weight=600))
    body.append(tx(xs[2] + 4, Y(0.3673) - 17, "0.367", 10, MUTED, anchor="middle", weight=600))
    # legend
    lx, ly = L + 8, 30
    for i, (name, vals, color, mk, dash, sw) in enumerate(series):
        xx = lx + i * 178
        body.append(line(xx, ly, xx + 26, ly, stroke=color, sw=sw, dash=dash))
        body.append(circle(xx + 13, ly, 3.8, fill=color))
        body.append(tx(xx + 34, ly + 4, name, 10.4, INK2, font=SANS, weight=600))
    body.append(tx(L, pb + 46, "DGP：y = cos(x⁴) + z⁴ + q³ + ε；遗漏 z 与 q；1,000 次重复" if zh else "DGP: y = cos(x⁴) + z⁴ + q³ + ε; z and q omitted; 1,000 replications", 10, MUTED, font=SANS))
    return svg(W, H, "".join(body), "Entropy bias of kernel estimators under omitted variables")


# ---------------------------------------------------------------------------
# P06 — two-by-two marriage-threshold matrix
# ---------------------------------------------------------------------------
def fig_p06(lang):
    zh = lang == "zh"
    W, H = 860, 520
    body = []
    x0, colw, gap = 150, 332, 16
    y0, rowh, rgap = 86, 180, 14
    # column headers
    col_titles = [
        ("人身关系：宽松", "弱义务 · 自由离婚") if zh else ("Personal regime: Loose", "Weak duties · free divorce"),
        ("人身关系：严格", "强义务 · 限离婚与赔偿") if zh else ("Personal regime: Strict", "Strong duties · costly divorce"),
    ]
    for j, (a, b) in enumerate(col_titles):
        xx = x0 + j * (colw + gap)
        body.append(tx(xx + colw / 2, 42, a, 12.5, INK, anchor="middle", font=SANS, weight=700))
        body.append(tx(xx + colw / 2, 60, b, 10.3, MUTED, anchor="middle", font=SANS))
    rows = [
        (("财产关系：共同/混合", "共同财产制") if zh else ("Property: Common/mixed", "community property"), 0),
        (("财产关系：个人/明晰", "分别财产制") if zh else ("Property: Separate/clear", "separate property"), 1),
    ]
    for i, (a, b), j in []:
        pass
    # row labels rotated
    row_titles = [
        (("财产关系", "共同 / 混合财产"),) if zh else (("Property regime", "Common / mixed property"),),
        (("财产关系", "个人 / 明晰财产"),) if zh else (("Property regime", "Separate / clear property"),),
    ]
    for i, title_pair in enumerate(row_titles):
        yy = y0 + i * (rowh + rgap) + rowh / 2
        t1, t2 = title_pair[0]
        body.append(tx(92, yy - 4, t1, 11.5, INK, anchor="middle", font=SANS, weight=700,
                       extra=f'transform="rotate(-90 92 {yy - 4:.1f})"'))
        body.append(tx(74, yy - 4, t2, 10, MUTED, anchor="middle", font=SANS,
                       extra=f'transform="rotate(-90 74 {yy - 4:.1f})"'))
    cells = [
        # row, col, stable?, combo, title, arrows top/bottom, outcome
        dict(r=0, c=0, stable=True, combo="(1) + (3)",
             title=("反向抵消 → 门槛平衡", "Opposite effects offset → balanced") if zh else ("Opposite effects offset → balanced", ""),
             ar1=("优势方：入婚↑ 出婚↑", "劣势方：入婚↓ 出婚↓") if zh else ("Advantaged: entry ↑ exit ↑", "Disadvantaged: entry ↓ exit ↓"),
             out=("婚姻稳定", "Stable marriage") if zh else ("Stable marriage", "")),
        dict(r=0, c=1, stable=False, combo="(1) + (4)",
             title=("同向叠加 → 门槛失衡", "Same-direction accumulation → imbalanced") if zh else ("Same-direction accumulation → imbalanced", ""),
             ar1=("优势方：入婚↑ 出婚↑", "劣势方：入婚↓ 出婚↓") if zh else ("Advantaged: entry ↑ exit ↑", "Disadvantaged: entry ↓ exit ↓"),
             out=("婚姻不稳定", "Unstable marriage") if zh else ("Unstable marriage", "")),
        dict(r=1, c=0, stable=False, combo="(2) + (3)",
             title=("同向叠加 → 门槛失衡", "Same-direction accumulation → imbalanced") if zh else ("Same-direction accumulation → imbalanced", ""),
             ar1=("优势方：入婚↓ 出婚↓", "劣势方：入婚↑ 出婚↑") if zh else ("Advantaged: entry ↓ exit ↓", "Disadvantaged: entry ↑ exit ↑"),
             out=("司法解释三所处组合", "China’s Judicial Interpretation III") if zh else ("China’s Judicial Interpretation III", "")),
        dict(r=1, c=1, stable=True, combo="(2) + (4)",
             title=("反向抵消 → 门槛平衡", "Opposite effects offset → balanced") if zh else ("Opposite effects offset → balanced", ""),
             ar1=("优势方：入婚↓ 出婚↓", "劣势方：入婚↑ 出婚↑") if zh else ("Advantaged: entry ↓ exit ↓", "Disadvantaged: entry ↑ exit ↑"),
             out=("婚姻稳定", "Stable marriage · Civil Code follows this cell") if zh else ("Stable marriage · Civil Code follows this cell", "")),
    ]
    for cell in cells:
        xx = x0 + cell["c"] * (colw + gap)
        yy = y0 + cell["r"] * (rowh + rgap)
        bg = GREEN_FILL if cell["stable"] else RED_FILL
        bd = PINE if cell["stable"] else PEACH
        body.append(rect(xx, yy, colw, rowh, fill=bg, stroke=bd, sw=1.4, rx=3))
        body.append(tx(xx + 18, yy + 28, cell["combo"], 12, bd, weight=600))
        body.append(tx(xx + colw - 16, yy + 28, ("稳定" if cell["stable"] else "失衡") if zh else ("STABLE" if cell["stable"] else "UNSTABLE"), 9.5, bd, anchor="end", weight=600, spacing=".08em"))
        t1, t2 = cell["title"]
        body.append(tx(xx + 18, yy + 62, t1, 13.2, INK, font=SANS, weight=700))
        if t2:
            body.append(tx(xx + 18, yy + 82, t2, 11, MUTED, font=SANS))
        body.append(line(xx + 18, yy + 98, xx + colw - 18, yy + 98, stroke=bd, sw=1, opacity=.35))
        body.append(tx(xx + 18, yy + 124, cell["ar1"][0], 11.2, INK2, font=SANS, weight=600))
        body.append(tx(xx + 18, yy + 142, cell["ar1"][1], 11.2, INK2, font=SANS, weight=600))
        body.append(tx(xx + 18, yy + 166, ("→ " + cell["out"][0]) if zh else ("→ " + cell["out"][0]), 11.2, bd, font=SANS, weight=650))
    body.append(tx(x0, H - 12, "绿色 = 门槛摩擦平衡（稳定）；红色 = 门槛摩擦失衡（不稳定）。" if zh else "Green = balanced threshold frictions (stable); red = imbalanced (unstable).", 10, MUTED, font=SANS))
    return svg(W, H, "".join(body), "Two-by-two matrix of marriage threshold frictions")


# ---------------------------------------------------------------------------
# P07 — mechanism diagram for marriage-law change
# ---------------------------------------------------------------------------
def fig_p07(lang):
    zh = lang == "zh"
    W, H = 860, 480
    body = []
    def box(x, y, w, h, fill, stroke, title, lines, title_size=12.5, line_size=10.2):
        s = [rect(x, y, w, h, fill=fill, stroke=stroke, sw=1.3, rx=3)]
        s.append(tx(x + 16, y + 26, title, title_size, INK, font=SANS, weight=700))
        yy = y + 46
        for ln in lines:
            s.append(tx(x + 16, yy, ln, line_size, INK2, font=SANS))
            yy += 17
        return "".join(s)
    # left cause (dark card with light text)
    body.append(rect(28, 184, 196, 112, fill=PINE, stroke=PINE, sw=1.3, rx=3))
    body.append(tx(44, 210, "婚姻法司法解释三" if zh else "Judicial Interpretation III", 12.0, CREAM, font=SANS, weight=700))
    for i, ln in enumerate(["个人财产强化", "身份义务弱化", "离婚更为自由"] if zh else ["Stronger separate property", "Weaker status duties", "Freer divorce"]):
        body.append(tx(44, 233 + i * 17, ln, 10.3, CREAM, font=SANS))
    # center
    body.append(rect(280, 184, 196, 112, RED_FILL, PEACH, 1.4, 3))
    body.append(tx(296, 210, "门槛摩擦失衡" if zh else "Threshold-friction imbalance", 12.2, PEACH, font=SANS, weight=700))
    body.append(tx(296, 236, "离婚上升" if zh else "More divorce", 12, INK, font=SANS, weight=650))
    body.append(tx(296, 256, "家庭稳定性下降" if zh else "Weaker family stability", 12, INK, font=SANS, weight=650))
    body.append(tx(296, 278, "个人财产↑ × 身份义务↓" if zh else "property ↑ × status duties ↓", 9.6, MUTED, font=SANS))
    body.append(arrow(226, 240, 276, 240, color=INK, sw=1.5))
    rboxes = [
        (36, ("司法目标落空" if zh else "Judicial activism fails",
              ["一审离婚立案 +145,109 件", "二审 +140,160 件", "调解结案比 −64.52"] if zh else
              ["1st-instance divorce filings +145,109", "2nd-instance filings +140,160", "Mediation-to-judgment ratio −64.52"])),
        (190, ("彩礼被扭曲" if zh else "Bride price distorted",
               ["均值 +17,054 元", "彩礼嫁妆差额 +11,380 元", "差额变异 +42,176 元"] if zh else
               ["Mean bride price +17,054 yuan", "Bride-price–dowry gap +11,380", "Gap variation +42,176"])),
        (344, ("青少年犯罪上升" if zh else "Juvenile delinquency rises",
               ["解释二 +89,059 人；解释三 +97,400 人", "未满 18 岁 +50,713 人", "18–25 岁 +57,610 人"] if zh else
               ["JII +89,059; JIII +97,400 persons", "Under 18 +50,713", "Age 18–25 +57,610"])),
    ]
    for yy, (title, lines) in rboxes:
        body.append(box(548, yy, 284, 104, CREAM, LINE, title, lines, 12.3, 10.2))
        body.append(arrow(478, 240, 543, yy + 52, color=MUTED, sw=1.3, head=7))
    # small lag note
    body.append(tx(548, 464, "LATT 估计；处理组 1 个、控制组 50 个；3–10 年时滞" if zh else "LATT estimates; 1 treated unit, 50 controls; 3–10 year lag", 9.6, MUTED, font=SANS))
    return svg(W, H, "".join(body), "Mechanism diagram for marriage-law change and juvenile delinquency")


# ---------------------------------------------------------------------------
# P08 — appraisal-opinion chain (editorial schematic)
# ---------------------------------------------------------------------------
def fig_p08(lang):
    zh = lang == "zh"
    W, H = 860, 410
    body = []
    steps = [
        ("诊疗行为", "Diagnosis & treatment") if zh else ("Diagnosis & treatment", ""),
        ("患者损害", "Patient harm") if zh else ("Patient harm", ""),
        ("病历与鉴定材料", "Records & appraisal materials") if zh else ("Records & appraisal materials", ""),
        ("鉴定意见", "Appraisal: fault · causation · participation") if zh else ("Appraisal: fault · causation · participation", ""),
        ("质证与答复", "Cross-examination & reply") if zh else ("Cross-examination & reply", ""),
        ("采信与事实认定", "Admission & fact-finding") if zh else ("Admission & fact-finding", ""),
        ("责任比例与赔偿", "Liability share & compensation") if zh else ("Liability share & compensation", ""),
    ]
    # first row 4 steps, second row 3 steps right-to-left? simpler: 4 top, 3 bottom
    top_x = [26, 236, 446, 656]
    bw, bh = 178, 72
    y_top, y_bot = 92, 246
    for i in range(4):
        x = top_x[i]
        body.append(rect(x, y_top, bw, bh, fill=CREAM, stroke=INK, sw=1.2, rx=3))
        body.append(tx(x + 12, y_top + 22, f"0{i + 1}", 9.5, PEACH, weight=600))
        t = steps[i][0]
        if zh:
            body.append(tx(x + 12, y_top + 45, t, 12, INK, font=SANS, weight=650))
        else:
            # wrap two lines
            if i == 3:
                body.append(tx(x + 12, y_top + 41, "Appraisal: fault, causation", 10.4, INK, font=SANS, weight=650))
                body.append(tx(x + 12, y_top + 56, "and participation degree", 10.4, INK, font=SANS, weight=650))
            else:
                body.append(tx(x + 12, y_top + 45, t, 11.2, INK, font=SANS, weight=650))
        if i < 3:
            body.append(arrow(x + bw, y_top + bh / 2, top_x[i + 1] - 5, y_top + bh / 2, color=MUTED, sw=1.3, head=7))
    # bottom row (steps 5-7) placed starting at x=236
    bot_x = [130, 342, 554]
    for k, i in enumerate([4, 5, 6]):
        x = bot_x[k]
        body.append(rect(x, y_bot, 196 if i == 6 else bw, bh, fill=CREAM, stroke=INK, sw=1.2, rx=3))
        body.append(tx(x + 12, y_bot + 22, f"0{i + 1}", 9.5, PEACH, weight=600))
        if zh:
            body.append(tx(x + 12, y_bot + 45, steps[i][0], 12, INK, font=SANS, weight=650))
        else:
            body.append(tx(x + 12, y_bot + 45, steps[i][0], 10.4 if i == 6 else 11.2, INK, font=SANS, weight=650))
        if k < 2:
            body.append(arrow(x + (196 if i == 6 else bw), y_bot + bh / 2, bot_x[k + 1] - 5, y_bot + bh / 2, color=MUTED, sw=1.3, head=7))
    # connector from top last to bottom first (elbow)
    body.append(path("M 744 164 L 744 200 L 228 200 L 228 242", stroke=MUTED, sw=1.3))
    body.append(arrowhead(228, 244, 90, color=MUTED, size=7))
    # problem flags (red)
    body.append(line(542, 164, 542, 200, stroke=PEACH, sw=1.2, dash="3 3"))
    body.append(rect(496, 186, 122, 26, fill=RED_FILL, stroke=PEACH, sw=1, rx=13))
    body.append(tx(557, 203, "质证实质化不足" if zh else "Hollow cross-examination", 9.4, PEACH, anchor="middle", font=SANS, weight=650))
    body.append(rect(280, 200, 170, 26, fill=RED_FILL, stroke=PEACH, sw=1, rx=13))
    body.append(tx(365, 217, "参与度表述 → 决策差异" if zh else "Wording of participation → divergent decisions", 9.2, PEACH, anchor="middle", font=SANS, weight=650))
    body.append(tx(26, 42, "鉴定意见进入医疗损害责任认定的制度链条" if zh else "How appraisal opinions enter medical-damage liability", 13, INK, font=SANS, weight=700))
    body.append(tx(26, 62, "编辑示意，非论文中的实证估计" if zh else "Editorial schematic — not an empirical estimate from the paper", 9.8, PEACH, font=SANS, weight=600))
    body.append(tx(26, H - 22, "红色标注为论文摘要所指向的制度问题；样本与结论见正文。" if zh else "Red flags mark the institutional problems identified in the abstract; sample details in the essay.", 9.6, MUTED, font=SANS))
    return svg(W, H, "".join(body), "Schematic chain of appraisal opinions in medical damage liability")


# ---------------------------------------------------------------------------
# P09 — optimal patent term after raising demand sensitivity
# ---------------------------------------------------------------------------
def fig_p09(lang):
    zh = lang == "zh"
    W, H = 860, 440
    L, R, T, B = 76, 46, 58, 68
    pb = H - B
    body = []
    X1 = [13.6025, 14.3063, 15.9314, 16.2263, 18.2575, 18.7475, 20.5817, 21.0658, 23.6206]
    Y1 = [17.8474, 18.9124, 20.9411, 21.5816, 24.0320, 24.8755, 27.1270, 27.9589, 30.9591]
    def X(v):
        return xmap(v, 8, 26, L, W - R)
    def Y(v):
        return ymap(v, 12, 34, pb, T)
    for v in [12, 16, 20, 24, 28, 32]:
        yy = Y(v)
        body.append(line(L, yy, W - R, yy, stroke=LINE, sw=1, dash="2 4"))
        body.append(tx(L - 10, yy + 3.5, str(v), 10, MUTED, anchor="end"))
    for v in [10, 14, 18, 22, 26]:
        xx = X(v)
        body.append(line(xx, pb, xx, pb + 5, stroke=INK, sw=1))
        body.append(tx(xx, pb + 24, str(v), 10, MUTED, anchor="middle"))
    body.append(tx((L + W - R) / 2, H - 16, "提高 α₁ 之前的最优期限 X₁（年）" if zh else "Optimal term before raising α₁, X₁ (years)", 11, MUTED, anchor="middle", font=SANS))
    body.append(tx(22, (T + pb) / 2, "提高 α₁ 之后的最优期限 Y₁（年）" if zh else "Optimal term after raising α₁, Y₁ (years)", 11, MUTED, anchor="middle", font=SANS,
                   extra=f'transform="rotate(-90 22 {(T + pb) / 2:.1f})"'))
    # 45 degree line
    body.append(line(X(8), Y(8), X(34), Y(34), stroke=MUTED, sw=1.2, dash="4 5", opacity=.7))
    body.append(tx(X(24.5), Y(22.7), "Y = X", 9.5, MUTED, anchor="start"))
    # regression line between x=12 and 24
    def fit(x):
        return 1.314012 * x + 0.12084
    body.append(path(f"M {X(12):.1f} {Y(fit(12)):.1f} L {X(25):.1f} {Y(fit(25)):.1f}", stroke=PEACH, sw=2.4))
    for x, y in zip(X1, Y1):
        body.append(circle(X(x), Y(y), 5, fill=PEACH))
    body.append(tx(X(14.2), Y(26.2), "Y₁ = 1.314 X₁ + 0.121" if zh else "Y₁ = 1.314 X₁ + 0.121", 11.2, PEACH, weight=600))
    body.append(tx(X(14.2), Y(24.6), "R² = 0.9991 · F = 7783.3" if zh else "R² = 0.9991 · F = 7783.3", 10, MUTED))
    body.append(tx(L, 34, "α₁ 由 1 提至 2 后，最优专利期限整体延长" if zh else "Raising α₁ from 1 to 2 shifts optimal terms upward", 11, INK2, font=SANS, weight=650))
    body.append(tx(W - R, 34, "9 组 (P₁, P₀) 参数" if zh else "Nine (P₁, P₀) parameter pairs", 9.5, MUTED, anchor="end", font=SANS))
    return svg(W, H, "".join(body), "Scatter plot of optimal patent terms before and after raising demand sensitivity")


# ---------------------------------------------------------------------------
# P10 — urban income-gap elasticities across quantiles
# ---------------------------------------------------------------------------
def fig_p10(lang):
    zh = lang == "zh"
    W, H = 860, 420
    L, R, T, B = 76, 46, 58, 70
    pb = H - B
    body = []
    qs = [0.05, 0.10, 0.15, 0.20, 0.25, 0.50, 0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95]
    vals = [37.2398, 37.887, 29.935, 52.367, 59.684, 45.151, 10.787, 34.326, 36.4132, 47.975, 51.303, 56.657, 37.754, 59.865, 48.904]
    def X(i):
        return xmap(i, 0, len(qs) - 1, L + 10, W - R - 10)
    def Y(v):
        return ymap(v, 0, 70, pb, T)
    for v in [0, 20, 40, 60]:
        yy = Y(v)
        body.append(line(L, yy, W - R, yy, stroke=LINE, sw=1, dash="2 4"))
        body.append(tx(L - 10, yy + 3.5, str(v), 10, MUTED, anchor="end"))
    pts = [(X(i), Y(v)) for i, v in enumerate(vals)]
    body.append(path("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts), stroke=PINE, sw=1.9))
    for i, ((x, y), q, v) in enumerate(zip(pts, qs, vals)):
        hot = i in (4, 13)
        body.append(circle(x, y, 5.4 if hot else 4.2, fill=PEACH if hot else CREAM, stroke=PEACH if hot else PINE, sw=2.0))
        if i in (0, 4, 5, 10, 14):
            body.append(tx(x, pb + 24, f"{q:.2f}", 10, PEACH if hot else MUTED, anchor="middle", weight=600 if hot else 500))
    # peak labels
    body.append(line(pts[4][0], pts[4][1] - 10, pts[4][0], T + 8, stroke=PEACH, sw=1.2, dash="4 4"))
    body.append(tx(pts[4][0] + 8, T + 24, "0.25 分位：59.684" if zh else "0.25 quantile: 59.684", 11, PEACH, weight=650, font=SANS))
    body.append(line(pts[13][0], pts[13][1] - 10, pts[13][0], T + 40, stroke=PEACH, sw=1.1, dash="2 4"))
    body.append(tx(pts[13][0] - 6, T + 56, "0.90 分位：59.865" if zh else "0.90 quantile: 59.865", 10.2, PEACH, anchor="end", font=SANS, weight=600))
    body.append(tx((L + W - R) / 2, H - 16, "收入差距分位数 k（城镇）" if zh else "Income-gap quantile k (urban)", 11, MUTED, anchor="middle", font=SANS))
    body.append(tx(22, (T + pb) / 2, "弹性系数 αᶜₖ" if zh else "Elasticity αᶜₖ", 11, MUTED, anchor="middle", font=SANS,
                   extra=f'transform="rotate(-90 22 {(T + pb) / 2:.1f})"'))
    body.append(tx(L, 34, "农村对应最大值：0.15 分位 94.158；各分位弹性均为正" if zh else "Rural maximum: 94.158 at the 0.15 quantile; all coefficients are positive", 10.5, INK2, font=SANS, weight=600))
    body.append(tx(L, pb + 46, "注：E-G 检验显示部分分位回归为伪回归，结果需谨慎解读。" if zh else "Note: Engle–Granger tests flag several quantile regressions as spurious; interpret with caution.", 9.8, MUTED, font=SANS))
    return svg(W, H, "".join(body), "Urban income-gap elasticities across quantiles")


# ---------------------------------------------------------------------------
# P11 — thematic map of the Fourth Forum
# ---------------------------------------------------------------------------
def fig_p11(lang):
    zh = lang == "zh"
    W, H = 860, 500
    body = []
    # connectors behind boxes
    body.append(line(430, 250, 285, 150, stroke=LINE, sw=1.4))
    body.append(line(430, 250, 575, 150, stroke=LINE, sw=1.4))
    body.append(line(430, 250, 285, 350, stroke=LINE, sw=1.4))
    body.append(line(430, 250, 575, 350, stroke=LINE, sw=1.4))
    # center
    body.append(rect(318, 190, 224, 120, fill=PINE, stroke=PINE, sw=1.4, rx=4))
    body.append(tx(430, 222, "第四届论坛" if zh else "Fourth Forum", 13, CREAM, anchor="middle", font=SANS, weight=700))
    body.append(tx(430, 246, "数理—计量法学" if zh else "Jurimetrics & Quantitative Law", 11.5, CREAM, anchor="middle", font=SANS))
    body.append(tx(430, 274, "2017.04.22 · 长沙" if zh else "22 April 2017 · Changsha", 10, "rgba(246,240,228,.75)", anchor="middle", font=SANS))
    body.append(tx(430, 294, "4 个专题 · 8 篇报告" if zh else "4 themes · 8 reports", 10, "rgba(246,240,228,.75)", anchor="middle", font=SANS))
    boxes = [
        (28, 34, 292, 148, "01 量刑规范化" if zh else "01 Sentencing", [
            ("140,000+ 交通肇事判决；法定情节解释力 30% → 51%" if zh else "140,000+ traffic judgments; statutory factors 30% → 51%"),
            ("缓刑 Logistic 模型解释 96.4%" if zh else "Binary logistic for suspension: 96.4%"),
            ("醉驾量刑因素存在地区差异" if zh else "Drunk-driving sentencing factors vary by region"),
        ]),
        (540, 34, 292, 148, "02 司法改革与刑罚执行" if zh else "02 Courts & punishment", [
            ("审委会 93.3% 工作为讨论个案" if zh else "93.3% of committee work: individual cases"),
            ("死刑 99.5% 集中于暴力与毒品犯罪" if zh else "99.5% of death sentences: violent or drug crimes"),
            ("累犯从严：“轻轻重重”" if zh else "Recidivism: “light-light, heavy-heavy”"),
        ]),
        (28, 320, 292, 148, "03 部门法实证" if zh else "03 Doctrinal empirics", [
            ("京沪穗劳动合同裁判与“中国式法律联邦主义”" if zh else "Labour judgments in Beijing, Shanghai, Guangzhou"),
            ("108 例多重杀人案的类型编码" if zh else "108 multiple-murder cases coded into five types"),
            ("部门法中的因果问题需要经验检验" if zh else "Doctrinal claims need empirical testing"),
        ]),
        (540, 320, 292, 148, "04 大数据与统计分析" if zh else "04 Big data & statistics", [
            ("大数据尚非独立证据方法，但可作背景知识" if zh else "Big data is not yet an independent form of proof"),
            ("贝叶斯推理与统计模型选择" if zh else "Bayesian reasoning and model choice"),
            ("倡导法学与统计学者的合作" if zh else "Calls for collaboration with statisticians"),
        ]),
    ]
    for x, y, w, h, title, lines in boxes:
        body.append(rect(x, y, w, h, fill=CREAM, stroke=LINE, sw=1.2, rx=3))
        body.append(tx(x + 16, y + 28, title, 12.3, INK, font=SANS, weight=700))
        body.append(line(x + 16, y + 40, x + w - 16, y + 40, stroke=LINE, sw=1))
        yy = y + 62
        for ln in lines:
            # manual wrap for long English lines
            if len(ln) > 46 and not zh:
                words = ln.split()
                cur = ""
                chunks = []
                for wd in words:
                    if len(cur + " " + wd) > 44:
                        chunks.append(cur)
                        cur = wd
                    else:
                        cur = (cur + " " + wd).strip()
                if cur:
                    chunks.append(cur)
                for ch in chunks[:2]:
                    body.append(tx(x + 16, yy, ch, 10.2, INK2, font=SANS))
                    yy += 16
                yy += 4
            else:
                if len(ln) > 34 and zh:
                    # simple measure: split roughly in half at comma/semicolon if present
                    cut = len(ln) // 2
                    for sep in ("；", "，", "：", "→"):
                        pos = ln.rfind(sep, 0, 30)
                        if pos > 8:
                            cut = pos + 1
                            break
                    body.append(tx(x + 16, yy, ln[:cut], 10.2, INK2, font=SANS))
                    yy += 15
                    body.append(tx(x + 16, yy, ln[cut:], 10.2, INK2, font=SANS))
                    yy += 19
                else:
                    body.append(tx(x + 16, yy, ln, 10.2, INK2, font=SANS))
                    yy += 19
    body.append(tx(430, H - 8, "根据会议综述第 191–198 页整理 · 仅列代表性报告" if zh else "Compiled from the review, pp. 191–198 · representative reports only", 9.6, MUTED, anchor="middle", font=SANS))
    return svg(W, H, "".join(body), "Thematic map of the Fourth Forum on Jurimetrics and Quantitative Law")


# ---------------------------------------------------------------------------
# P12 — path model of property-crime arrests
# ---------------------------------------------------------------------------
def fig_p12(lang):
    zh = lang == "zh"
    W, H = 860, 430
    body = []
    body.append(tx(28, 32, "路径分析：失业、物价与财产类犯罪（1986—2010）" if zh else "Path model: unemployment, prices and property crime, 1986–2010", 12.5, INK, font=SANS, weight=700))
    body.append(tx(W - 28, 32, "非严格因果识别" if zh else "Not a strict causal identification", 9.5, PEACH, anchor="end", font=SANS, weight=600))

    def node(cx, cy, w, h, code, label, fill=CREAM, stroke=INK, tc=INK, sub=None):
        x, y = cx - w / 2, cy - h / 2
        s = [rect(x, y, w, h, fill=fill, stroke=stroke, sw=1.3, rx=3)]
        s.append(tx(cx, y + 23, code, 9.5, PEACH, anchor="middle", weight=600))
        s.append(tx(cx, y + 43, label, 11.4, tc, anchor="middle", font=SANS, weight=650))
        if sub:
            s.append(tx(cx, y + 58, sub, 9.2, MUTED, anchor="middle", font=SANS))
        return "".join(s)
    # curved side arrows first (behind boxes)
    body.append(path("M 130 82 C 56 150 60 290 338 358", stroke=PEACH, sw=1.8))
    body.append(arrowhead(342, 360, 18, color=PEACH, size=8))
    body.append(tx(64, 230, "0.327251***" if not zh else "0.327251***", 11, PEACH, weight=600,
                   extra=f'transform="rotate(-90 64 230)"'))
    body.append(path("M 730 82 C 804 150 800 290 522 358", stroke=PINE, sw=1.8))
    body.append(arrowhead(518, 360, 162, color=PINE, size=8))
    body.append(tx(792, 230, "0.010163**", 11, PINE, weight=600,
                   extra=f'transform="rotate(90 792 230)"'))
    # nodes
    body.append(node(130, 60, 180, 62, "X7", "城镇登记失业率" if zh else "Urban unemployment"))
    body.append(node(430, 60, 180, 62, "X9", "人均 GDP" if zh else "GDP per capita", sub=("外生 / exogenous") if zh else ("exogenous",)))
    body.append(node(730, 60, 180, 62, "X12", "消费者物价指数" if zh else "Consumer price index (CPI)"))
    body.append(node(430, 205, 200, 70, "X6", "城乡收入差距" if zh else "Urban–rural income gap"))
    body.append(node(430, 348, 210, 66, "y", "财产类犯罪人数" if zh else "Property-crime arrests", fill=PINE, stroke=PINE, tc=CREAM))
    # straight arrows
    body.append(arrow(118, 92, 385, 172, color=INK, sw=1.5))
    body.append(arrow(430, 92, 430, 168, color=INK, sw=1.5))
    body.append(arrow(742, 92, 475, 172, color=INK, sw=1.5))
    body.append(arrow(430, 242, 430, 313, color=INK, sw=1.5))
    body.append(tx(186, 126, "p₇₆" if zh else "p₇₆", 10.5, MUTED, style="italic", font=SERIF))
    body.append(tx(438, 132, "p₉₆", 10.5, MUTED, style="italic", font=SERIF))
    body.append(tx(614, 126, "p₁₂,₆" if zh else "p₁₂,₆", 10.5, MUTED, style="italic", font=SERIF))
    body.append(tx(438, 282, "p₆ᵧ" if zh else "p₆ᵧ", 10.5, MUTED, style="italic", font=SERIF))
    # bottom note
    body.append(tx(28, H - 12, "以 2010 年 404,584 人为基准：+1% 失业约 +1,324 人；+1% CPI 约 +41 人；调整 R² = 0.851" if zh else "At the 2010 level of 404,584: +1% unemployment ≈ +1,324 arrests; +1% CPI ≈ +41; adjusted R² = 0.851", 9.6, MUTED, font=SANS))
    return svg(W, H, "".join(body), "Path model of unemployment, prices, and property crime")


# ---------------------------------------------------------------------------
# P13 — ADF and 2011 ARMA forecast
# ---------------------------------------------------------------------------
def fig_p13(lang):
    zh = lang == "zh"
    W, H = 860, 400
    body = []
    # Panel A: ADF
    ax0, ay0, ay1, abase = 46, 66, 300, 326
    body.append(tx(28, 36, "A. ADF 单位根检验" if zh else "A. ADF unit-root tests", 12, INK, font=SANS, weight=700))
    # panel frame
    body.append(line(ax0, ay1, 400, ay1, stroke=INK, sw=1.2))
    def Y(t):
        return ymap(t, -4, 0, abase, ay0)
    for c, lab, col in [(-3.737853, "1%", MUTED), (-2.991878, "5%", PINE), (-2.635542, "10%", MUTED)]:
        yy = Y(c)
        body.append(line(ax0, yy, 398, yy, stroke=col, sw=1.1, dash="4 4", opacity=.8))
        body.append(tx(398, yy - 5, lab, 8.8, col, anchor="end"))
    # bars: level -2.7998 and lncrime -3.0119 as horizontal bars? use vertical bars
    bars = [(110, -2.799791, "level", PEACH), (210, -3.011850, "lncrime", PINE)]
    for x, v, lab, col in bars:
        y = Y(v)
        body.append(rect(x, y, 62, abase - y, fill=col, stroke=col, sw=0, rx=0, opacity=.86))
        body.append(tx(x + 31, y - 8, f"{v:.3f}", 10, col, anchor="middle", weight=600))
        body.append(tx(x + 31, abase + 18, lab, 10, MUTED, anchor="middle"))
        body.append(tx(x + 31, abase + 32, "p = 0.073" if lab == "level" else "p = 0.048", 9, MUTED, anchor="middle"))
    body.append(tx(398, 388, "临界值：" if zh else "Critical values: ", 9, MUTED, anchor="end", font=SANS))
    # Panel B: 2011 forecast interval
    bx0, bx1, by = 500, 820, 196
    body.append(tx(460, 36, "B. 2011 年财产类犯罪人数预测" if zh else "B. Forecast for 2011 property-crime arrests", 12, INK, font=SANS, weight=700))
    def X(v):
        return xmap(v, 300000, 470000, bx0, bx1)
    body.append(line(bx0, by, bx1, by, stroke=INK, sw=1.2))
    for v in [300000, 350000, 400000, 450000]:
        xx = X(v)
        body.append(line(xx, by, xx, by + 6, stroke=INK, sw=1))
        body.append(tx(xx, by + 24, f"{v // 10000}万" if zh else f"{v // 1000}k", 9.5, MUTED, anchor="middle"))
    # CI band
    lo, hi, pt = 334368.8, 451350.7, 387914.3
    body.append(rect(X(lo), by - 40, X(hi) - X(lo), 80, fill=PEACH, stroke="none", sw=0, rx=3, opacity=.12))
    body.append(line(X(lo), by, X(hi), by, stroke=PEACH, sw=7, opacity=.55, cap="round"))
    body.append(line(X(lo), by - 12, X(lo), by + 12, stroke=PEACH, sw=1.8))
    body.append(line(X(hi), by - 12, X(hi), by + 12, stroke=PEACH, sw=1.8))
    body.append(circle(X(pt), by, 8, fill=PEACH, stroke=CREAM, sw=2))
    body.append(tx(X(pt), by - 60, "387,914 人" if zh else "387,914 persons", 17, INK, anchor="middle", font=SERIF, weight=600))
    body.append(tx(X(pt), by - 42, "点预测" if zh else "point forecast", 9.5, MUTED, anchor="middle", font=SANS))
    body.append(tx(X(lo) - 2, by + 38, "334,369", 9.6, PEACH, anchor="end"))
    body.append(tx(X(hi) + 2, by + 38, "451,351", 9.6, PEACH, anchor="start"))
    body.append(tx((bx0 + bx1) / 2, by + 60, "95% 预测区间（±2 SE）；对数尺度 12.87 [12.72, 13.02]" if zh else "95% forecast interval (±2 SE); log scale 12.87 [12.72, 13.02]", 9.6, MUTED, anchor="middle", font=SANS))
    # stats strip bottom
    body.append(line(460, 342, 832, 342, stroke=LINE, sw=1))
    stats = [("ARMA(1,10)", ""), ("R²", "0.8563"), ("LM(1) p", "0.954"), ("LM(2) p", "0.945")]
    x = 470
    for k, v in stats:
        if v:
            body.append(tx(x, 362, k, 9, MUTED))
            body.append(tx(x, 378, v, 11, INK, weight=600))
        else:
            body.append(tx(x, 370, k, 11.5, INK, weight=600))
        x += 92 if k != "ARMA(1,10)" else 100
    body.append(tx(830, 44, "样本：1986—2010" if zh else "Sample: 1986–2010", 9.2, MUTED, anchor="end", font=SANS))
    return svg(W, H, "".join(body), "ADF tests and 2011 ARMA forecast interval")


# ---------------------------------------------------------------------------
# P14 — deterrence curves for the drunk-driving argument
# ---------------------------------------------------------------------------
def fig_p14(lang):
    zh = lang == "zh"
    W, H = 860, 390
    body = []
    # Panel A: payoff vs punishment probability
    def panel_A():
        s = []
        x0, x1, yb, yt = 64, 382, 300, 70
        s.append(tx(28, 36, "A. 处罚概率与行为收益" if zh else "A. Punishment probability and payoff", 11.5, INK, font=SANS, weight=700))
        s.append(line(x0, yb, x1, yb, stroke=INK, sw=1.2))
        s.append(line(x0, yb, x0, yt, stroke=INK, sw=1.2))
        s.append(arrow(x0, yb, x1 + 4, yb, color=INK, sw=1.2, head=6))
        # two lines r = a - b p from p=0..1
        s.append(line(x0, 104, x1, 250, stroke=PINE, sw=2.4))
        s.append(line(x0, 84, x1, 286, stroke=PEACH, sw=2.6))
        s.append(tx(x1 - 4, 240, "法规Ⅰ" if zh else "Statute I", 10.5, PINE, anchor="end", font=SANS, weight=650))
        s.append(tx(x1 - 4, 304, "法规Ⅱ" if zh else "Statute II", 10.5, PEACH, anchor="end", font=SANS, weight=650))
        s.append(tx(22, (yb + yt) / 2, "收益 r" if zh else "Payoff r", 10.5, MUTED, anchor="middle", font=SANS, extra=f'transform="rotate(-90 22 {(yb + yt) / 2:.1f})"'))
        s.append(tx((x0 + x1) / 2, yb + 30, "被罚概率 p" if zh else "Punishment probability p", 10.5, MUTED, anchor="middle", font=SANS))
        s.append(tx(x0, yb + 18, "0", 9.5, MUTED))
        s.append(tx(x1, yb + 18, "1", 9.5, MUTED, anchor="end"))
        # slope annotation
        s.append(tx(212, 100, "更陡的收益曲线 → 更大的 |ε|" if zh else "Steeper payoff curve → larger |ε|", 9.8, PEACH, font=SANS, weight=600, anchor="middle"))
        s.append(tx(212, 116, "同等执法成本下减少更多醉驾" if zh else "More deterrence at the same enforcement cost", 9.4, MUTED, font=SANS, anchor="middle"))
        return "".join(s)
    # Panel B: remaining offences vs enforcement input
    def panel_B():
        s = []
        x0, x1, yb, yt = 508, 826, 300, 70
        s.append(tx(472, 36, "B. 执法投入与剩余醉驾量" if zh else "B. Enforcement input and remaining offences", 11.5, INK, font=SANS, weight=700))
        s.append(line(x0, yb, x1, yb, stroke=INK, sw=1.2))
        s.append(line(x0, yb, x0, yt, stroke=INK, sw=1.2))
        s.append(arrow(x0, yb, x1 + 4, yb, color=INK, sw=1.2, head=6))
        s.append(path(f"M {x0} 112 C {x0 + 70} 130 {x1 - 80} 220 {x1} 262", stroke=PINE, sw=2.4))
        s.append(path(f"M {x0} 112 C {x0 + 70} 150 {x1 - 80} 250 {x1} 286", stroke=PEACH, sw=2.6))
        s.append(tx(x1 - 4, 258, "法规Ⅰ" if zh else "Statute I", 10.5, PINE, anchor="end", font=SANS, weight=650))
        s.append(tx(x1 - 4, 302, "法规Ⅱ" if zh else "Statute II", 10.5, PEACH, anchor="end", font=SANS, weight=650))
        s.append(tx(466, (yb + yt) / 2, "剩余醉驾量 Q" if zh else "Remaining offences Q", 10.5, MUTED, anchor="middle", font=SANS, extra=f'transform="rotate(-90 466 {(yb + yt) / 2:.1f})"'))
        s.append(tx((x0 + x1) / 2, yb + 30, "执法投入（成本）" if zh else "Enforcement input (cost)", 10.5, MUTED, anchor="middle", font=SANS))
        s.append(tx((x0 + x1) / 2, yb + 52, "等成本下，法规Ⅱ的曲线更低" if zh else "At equal cost, Statute II lies lower", 9.6, PEACH, font=SANS, anchor="middle", weight=600))
        return "".join(s)
    body.append(panel_A())
    body.append(panel_B())
    body.append(line(430, 64, 430, 356, stroke=LINE, sw=1, dash="2 4"))
    body.append(tx(28, H - 12, "概念示意图，不含具体数值；结论方向来自论文的弹性、博弈与期望弹性论证。" if zh else "Conceptual schematic without numerical data; directions follow the paper’s elasticity, game and expected-elasticity arguments.", 9.6, MUTED, font=SANS))
    return svg(W, H, "".join(body), "Schematic deterrence curves for criminalising drunk driving")


# ---------------------------------------------------------------------------
# P15 — cultural structure of modern Hunan (nested sets)
# ---------------------------------------------------------------------------
def fig_p15(lang):
    zh = lang == "zh"
    W, H = 860, 490
    body = []
    # outer HCS
    body.append(rect(26, 62, 566, 370, fill=CREAM, stroke=INK, sw=1.5, rx=4))
    body.append(tx(42, 86, "HCS · 湖南近现代文化结构" if zh else "HCS · Modern Hunan’s cultural structure", 11.5, INK, font=SANS, weight=700))
    # ICS panel
    body.append(rect(44, 102, 322, 312, fill=GREEN_FILL, stroke=PINE, sw=1.3, rx=3))
    body.append(tx(58, 124, "ICS · 内部结构" if zh else "ICS · Internal structure", 11, PINE, font=SANS, weight=700))
    # mc box
    body.append(rect(60, 140, 184, 170, fill=CREAM, stroke=PINE, sw=1.2, rx=3))
    body.append(tx(72, 160, "mc · 物质文化" if zh else "mc · material culture", 10.5, PINE, font=SANS, weight=650))
    body.append(rect(74, 174, 154, 54, fill=RED_FILL, stroke=PEACH, sw=1, rx=2))
    body.append(tx(84, 196, "自然性物质" if zh else "natural", 10.8, INK, font=SANS, weight=600))
    body.append(tx(84, 213, "nmc · 气候水土" if zh else "nmc · climate & rivers", 9.4, MUTED, font=SANS))
    body.append(rect(74, 238, 154, 54, fill=SAND, stroke=MUTED, sw=1, rx=2))
    body.append(tx(84, 260, "社会经济性物质" if zh else "socio-economic", 10.8, INK, font=SANS, weight=600))
    body.append(tx(84, 277, "emc · 稻作与自然经济" if zh else "emc · rice & natural economy", 9.4, MUTED, font=SANS))
    # nonmaterial box
    body.append(rect(258, 140, 94, 170, fill=CREAM, stroke=PINE, sw=1.2, rx=3))
    body.append(tx(269, 160, "非物质" if zh else "non-material", 10.5, PINE, font=SANS, weight=650))
    body.append(tx(269, 178, "文化" if zh else "culture", 10.5, PINE, font=SANS, weight=650))
    body.append(tx(269, 206, "nmc" if zh else "nmc", 9.6, PEACH, font=MONO, weight=600))
    for i, ln in enumerate(["湖湘文化", "学以致用", "贵实用", "强政治意识"] if zh else ["Huxiang", "learning:", "practical", "statecraft"]):
        body.append(tx(269, 228 + i * 16, ln, 9.4, INK2, font=SANS))
    body.append(tx(58, 336, "自然物质 → “心忧天下”" if zh else "Climate & rivers → concern for the realm", 9.6, PINE, font=SANS, weight=600))
    body.append(tx(58, 356, "稻作与封闭经济 → 敢于人先" if zh else "Rice & closed economy → boldness", 9.6, PINE, font=SANS, weight=600))
    body.append(tx(58, 376, "湖湘文化 → 经世致用" if zh else "Huxiang learning → practical statecraft", 9.6, PINE, font=SANS, weight=600))
    body.append(tx(58, 398, "注：原文以 nmc 兼指两类，图中按内外文脉区分。" if zh else "Note: the paper uses nmc for both; labels distinguish them here.", 8.8, MUTED, font=SANS))
    # ECS panel
    body.append(rect(382, 102, 190, 312, fill=RED_FILL, stroke=PEACH, sw=1.3, rx=3))
    body.append(tx(396, 124, "ECS · 外部结构" if zh else "ECS · External structure", 11, PEACH, font=SANS, weight=700))
    body.append(rect(398, 140, 158, 104, fill=CREAM, stroke=PEACH, sw=1, rx=3))
    body.append(tx(410, 162, "外来物质文化" if zh else "Imported material", 10.5, INK, font=SANS, weight=650))
    body.append(tx(410, 182, "emc" if zh else "emc", 9.4, PEACH, font=MONO, weight=600))
    body.append(tx(410, 204, "外资冲击 · 民族工业" if zh else "foreign capital;", 9.2, MUTED, font=SANS))
    body.append(tx(410, 220, "甲午前后兴起" if zh else "national industry", 9.2, MUTED, font=SANS))
    body.append(rect(398, 260, 158, 124, fill=CREAM, stroke=PEACH, sw=1, rx=3))
    body.append(tx(410, 282, "外来非物质文化" if zh else "Imported non-material", 10.5, INK, font=SANS, weight=650))
    body.append(tx(410, 302, "enmc" if zh else "enmc", 9.4, PEACH, font=MONO, weight=600))
    for i, ln in enumerate(["西学传播", "魏源 · 《湘报》", "与湖湘传统碰撞"] if zh else ["Western learning", "Wei Yuan; Xiangbao", "collision with tradition"]):
        body.append(tx(410, 324 + i * 16, ln, 9.2, MUTED, font=SANS))
    # arrow to outcome
    body.append(arrow(596, 246, 672, 246, color=INK, sw=1.8, head=9))
    body.append(tx(603, 230, "双重结构" if zh else "joint structure", 9.5, MUTED, font=SANS))
    body.append(rect(678, 168, 158, 154, fill=PINE, stroke=PINE, sw=1.3, rx=4))
    body.append(tx(757, 202, "名人集中涌现" if zh else "Emergence of", 13, CREAM, anchor="middle", font=SANS, weight=700))
    body.append(tx(757, 222, "近现代湖南" if zh else "notable figures", 13, CREAM, anchor="middle", font=SANS, weight=700))
    body.append(tx(757, 252, "十大元帅 3 位" if zh else "3 of 10 marshals", 10, "rgba(246,240,228,.78)", anchor="middle", font=SANS))
    body.append(tx(757, 270, "十员大将 6 位" if zh else "6 of 10 generals", 10, "rgba(246,240,228,.78)", anchor="middle", font=SANS))
    body.append(tx(757, 298, "1900s–1950s" if not zh else "近现代", 9.2, "rgba(246,240,228,.55)", anchor="middle"))
    body.append(tx(26, 44, "从文化结构到名人涌现：内部条件与外部输入的共同作用" if zh else "From cultural structure to eminence: internal conditions and external inputs", 12.3, INK, font=SANS, weight=700))
    body.append(tx(26, H - 14, "定性概念模型；箭头表示作者论述的关联，不是估计出的因果效应。" if zh else "Qualitative conceptual model; arrows are argued associations, not estimated causal effects.", 9.6, MUTED, font=SANS))
    return svg(W, H, "".join(body), "Nested-set diagram of modern Hunan's cultural structure")


FIGURES = {
    "P01": fig_p01, "P02": fig_p02, "P03": fig_p03, "P04": fig_p04, "P05": fig_p05,
    "P06": fig_p06, "P07": fig_p07, "P08": fig_p08, "P09": fig_p09, "P10": fig_p10,
    "P11": fig_p11, "P12": fig_p12, "P13": fig_p13, "P14": fig_p14, "P15": fig_p15,
}


def render_figure(pid, lang):
    return FIGURES[pid](lang)
