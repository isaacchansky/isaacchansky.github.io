"""Exploded-diagram illustrations -> SVG. Black strokes, transparent ground, no text.

A scene is a list of panels. Each panel is a rounded slab standing in a vertical
plane at some depth behind the front, offset within that plane, carrying a few
drawn marks. Panels hide whatever sits behind them through SVG masks, so the
image needs no fills and works on any background. The viewBox is padded to 16:9.

    python3 _tools/explode.py atria _includes/art/atria.svg   (backstory is drawn by _tools/iso.py)
"""
import math, sys

# Projection: panel width runs right and slightly down, height runs up,
# depth runs right and slightly up. Shallow angles give the wide 16:9 spread.
U = (math.cos(math.radians(18)), math.sin(math.radians(18)))
V = (0.0, -1.0)
D = (math.cos(math.radians(14)), -math.sin(math.radians(14)))
THICK = 3.0
ASPECT = 16 / 9

STROKE = {
    "edge": 'stroke-width="1.5"',
    "line": 'stroke-width="1"',
    "bar": 'stroke-width="2.4"',
    "hair": 'stroke-width="0.6"',
}


class Panel:
    """A slab at `depth`, its top-left at (ox, oy) in the shared panel plane."""

    def __init__(self, depth, ox, oy, w, h, r, slab=True, frame=True):
        self.depth, self.ox, self.oy, self.w, self.h, self.r, self.slab, self.frame = depth, ox, oy, w, h, r, slab, frame
        self.marks = []
        if not frame:  # ticks on two opposite corners stand in for the edge
            t = 7
            for x, y, dx, dy in [(0, 0, 1, 1), (w, h, -1, -1)]:
                self.poly("line", [(x + dx * t, y), (x, y), (x, y + dy * t)])

    def pt(self, x, yd, extra=0.0):
        """Local point (x from left, yd from top) -> screen."""
        lx, ly = self.ox + x, -(self.oy + yd)
        k = self.depth + extra
        return (lx * U[0] + ly * V[0] + k * D[0], lx * U[1] + ly * V[1] + k * D[1])

    def outline(self, extra=0.0, n=8):
        w, h, r = self.w, self.h, self.r
        pts = []
        for cx, cy, a0 in [(w - r, r, -90), (w - r, h - r, 0), (r, h - r, 90), (r, r, 180)]:
            for k in range(n + 1):
                a = math.radians(a0 + 90 * k / n)
                pts.append(self.pt(cx + r * math.cos(a), cy + r * math.sin(a), extra))
        return pts

    # marks, in local coordinates
    def line(self, kind, x0, y0, x1, y1):
        self.marks.append((kind, [self.pt(x0, y0), self.pt(x1, y1)], False))

    def poly(self, kind, pts, close=False):
        self.marks.append((kind, [self.pt(x, y) for x, y in pts], close))

    def circle(self, kind, cx, cy, r, n=28):
        self.poly(kind, [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)], True)

    def ellipse(self, kind, cx, cy, rx, ry, n=28):
        self.poly(kind, [(cx + rx * math.cos(2 * math.pi * k / n), cy + ry * math.sin(2 * math.pi * k / n)) for k in range(n)], True)

    def arc(self, kind, cx, cy, r, a0, a1, n=16):
        self.poly(kind, [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)])


def fmt(pts, close=False):
    return "M" + " L".join(f"{x:.2f} {y:.2f}" for x, y in pts) + (" Z" if close else "")


def silhouette(p):
    """Every outline the slab sweeps through its thickness, for masking. Frameless sheets are clear."""
    if not p.frame:
        return ""
    steps = (0, THICK / 3, 2 * THICK / 3, THICK) if p.slab else (0,)
    return "".join(f'<path d="{fmt(p.outline(e), True)}" fill="#000"/>' for e in steps)


def dashes(a, b, on=1.5, off=2.5):
    """A dashed line as separate subpaths, front to back, so a draw-in reveals it dash by dash."""
    length = math.hypot(b[0] - a[0], b[1] - a[1])
    out, t = [], 0.0
    while t < length:
        e = min(t + on, length)
        p0 = (a[0] + (b[0] - a[0]) * t / length, a[1] + (b[1] - a[1]) * t / length)
        p1 = (a[0] + (b[0] - a[0]) * e / length, a[1] + (b[1] - a[1]) * e / length)
        out.append(fmt([p0, p1]))
        t += on + off
    return " ".join(out)


def at(depth, x, yd):
    """A point in the shared panel plane at any depth."""
    return Panel(depth, 0, 0, 0, 0, 0).pt(x, yd)


def render(name, panels, guides=(), overshoot=0.0):
    """panels: any order. guides: (x, y) corners in the shared plane; each becomes a dashed
    alignment line through every layer depth, running `overshoot` past the first and last.

    Output is for inlining in the page. Everything sits in a pale base group; a second copy of
    everything lies on top as the ink copy, which the page draws in on hover.
    Every drawn path has pathLength="1", so one dash offset hides or reveals any line. Each layer
    group carries --i, its depth rank from the front, which the page turns into a delay; guide
    dashes are separate subpaths so they draw front to back, each segment with the frame it reaches.
    Ids are prefixed with `name`."""
    order = sorted(panels, key=lambda p: p.depth)          # front first
    n = lambda k: f"{name}-{k}"
    defs, guides_svg, lines = [], [], []
    big = 'maskUnits="userSpaceOnUse" x="-2000" y="-2000" width="5000" height="5000"'
    field = '<rect x="-2000" y="-2000" width="5000" height="5000" fill="#fff"/>'
    for i, p in enumerate(order):   # each silhouette is defined once, then reused by every mask behind it
        defs.append(f'<g id="{n(f"s{i}")}">{silhouette(p)}</g>')
    use = lambda js: "".join(f'<use href="#{n(f"s{j}")}"/>' for j in js)
    for i, p in enumerate(order):
        defs.append(f'<mask id="{n(f"m{i}")}" {big}>{field}{use(range(i))}</mask>')
        if p.slab:
            own = f'<path d="{fmt(p.outline(), True)}" fill="#000"/>'
            defs.append(f'<mask id="{n(f"t{i}")}" {big}>{field}{use(range(i))}{own}</mask>')
    # guide lines: one segment per gap between layer depths, hidden only by the frames in front of it
    depths = sorted({p.depth for p in order})
    stops = [depths[0] - overshoot] + depths + [depths[-1] + overshoot]
    guide_pts = []
    for k, (near, far) in enumerate(zip(stops, stops[1:])):
        front = [j for j, q in enumerate(order) if q.depth <= near]
        segs = "".join(f'<path pathLength="1" d="{dashes(at(near, x, y), at(far, x, y))}" {STROKE["hair"]}/>' for x, y in guides)
        mask = ""
        if front:
            defs.append(f'<mask id="{n(f"g{k}")}" {big}>{field}{use(front)}</mask>')
            mask = f' mask="url(#{n(f"g{k}")})"'
        # segment k runs up to the frame at depth rank k, so it draws alongside that frame
        guides_svg.append(f'<g class="art__layer" style="--i: {k}"{mask}>{segs}</g>')
    for x, y in guides:
        guide_pts += [at(stops[0], x, y), at(stops[-1], x, y)]
    drawn = lambda d, kind: f'<path pathLength="1" d="{d}" {STROKE[kind]}/>'
    for i in reversed(range(len(order))):
        p = order[i]
        g = []
        if p.frame:
            g.append(drawn(fmt(p.outline(), True), "edge" if p.slab else "line"))
        g += [drawn(fmt(pts, close), kind) for kind, pts, close in p.marks]
        part = f'<g mask="url(#{n(f"m{i}")})">{"".join(g)}</g>'
        if p.slab and p.frame:
            part += f'<path pathLength="1" mask="url(#{n(f"t{i}")})" d="{fmt(p.outline(THICK), True)}" {STROKE["line"]}/>'
        lines.append(f'<g class="art__layer" style="--i: {depths.index(p.depth)}">{part}</g>')
    xs, ys = [], []
    for p in order:
        for x, y in p.outline() + p.outline(THICK):
            xs.append(x); ys.append(y)
    for x, y in guide_pts:
        xs.append(x); ys.append(y)
    pad = 8
    x0, y0, x1, y1 = min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad
    w, h = x1 - x0, y1 - y0
    if w / h < ASPECT:   # widen
        grow = h * ASPECT - w; x0 -= grow / 2; w += grow
    else:                # heighten
        grow = w / ASPECT - h; y0 -= grow / 2; h += grow
    return (f'<svg class="art" xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.1f} {y0:.1f} {w:.1f} {h:.1f}" '
            f'aria-hidden="true" focusable="false" '
            f'fill="none" stroke="#000" stroke-linecap="round" stroke-linejoin="round">'
            f'<defs>{"".join(defs)}</defs>'
            f'<g class="art__base">{"".join(guides_svg)}{"".join(lines)}</g>'
            f'<g class="art__ink">{"".join(guides_svg)}{"".join(lines)}</g></svg>\n')


# --- glyphs for small context cards ------------------------------------------

def globe(p):
    cx, cy, r = p.w / 2, p.h / 2, min(p.w, p.h) * 0.28
    p.circle("line", cx, cy, r)
    p.ellipse("hair", cx, cy, r * 0.45, r)
    p.line("hair", cx - r, cy, cx + r, cy)

def timeline(p):
    y = p.h / 2
    p.line("line", p.w * 0.16, y, p.w * 0.84, y)
    for x in (0.28, 0.5, 0.72):
        p.circle("line", p.w * x, y, 2.4, 16)

def person(p):
    cx = p.w / 2
    p.circle("line", cx, p.h * 0.4, p.h * 0.15)
    p.arc("line", cx, p.h * 0.86, p.h * 0.27, 180, 360)


def check(p, x, y, done, s=8):
    """A checkbox with its top-left at (x, y); `done` adds a tick."""
    p.poly("line", [(x, y), (x + s, y), (x + s, y + s), (x, y + s)], True)
    if done:
        p.poly("line", [(x + 1.8, y + 4.2), (x + 3.6, y + 6), (x + 6.6, y + 2)])

def envelope(p, x, y, w=18, h=12):
    p.poly("line", [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], True)
    p.poly("line", [(x, y), (x + w / 2, y + h * 0.55), (x + w, y)])

def pill(p, kind, x, y, w, h):
    """A stadium (fully rounded rectangle), top-left at (x, y)."""
    r = h / 2
    pts = [(x + w - r + r * math.cos(math.radians(a)), y + r + r * math.sin(math.radians(a))) for a in range(-90, 91, 15)]
    pts += [(x + r + r * math.cos(math.radians(a)), y + r + r * math.sin(math.radians(a))) for a in range(90, 271, 15)]
    p.poly(kind, pts, True)

def leaf(p, x0, y0, x1, y1, bulge):
    """A leaf from base (x0, y0) to tip (x1, y1), `bulge` wide at its middle."""
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    n = 10
    side = lambda s: [(x0 + dx * k / n + s * nx * bulge * math.sin(math.pi * k / n), y0 + dy * k / n + s * ny * bulge * math.sin(math.pi * k / n)) for k in range(n + 1)]
    p.poly("line", side(1) + side(-1)[::-1][1:], True)

def sun(p, cx, cy, r, rays=8):
    p.circle("line", cx, cy, r)
    for k in range(rays):
        a = 2 * math.pi * k / rays
        p.line("line", cx + (r + 4) * math.cos(a), cy + (r + 4) * math.sin(a), cx + (r + 9) * math.cos(a), cy + (r + 9) * math.sin(a))

def waves(p, x0, x1, ys, amp=3.5, period=22):
    for y in ys:
        p.poly("line", [(x, y + amp * math.sin(2 * math.pi * (x - x0) / period)) for x in [x0 + (x1 - x0) * k / 40 for k in range(41)]])

def bento(depth, cols, rows, W, H, gut, r=7):
    """A cols x rows grid of equal tiles filling W x H."""
    tw, th = (W - gut * (cols - 1)) / cols, (H - gut * (rows - 1)) / rows
    return [Panel(depth, c * (tw + gut), k * (th + gut), tw, th, r) for k in range(rows) for c in range(cols)]


# --- scenes ------------------------------------------------------------------

# Every scene shares Backstory's panel size and total depth span (3 x 132), so all render at one scale.
W, H, R, GUT, SPAN = 170, 120, 10, 6, 396
GUIDES = [(0, 0), (W, 0), (W, H), (0, H)]

def backstory():
    """The article in front; behind it the context Backstory adds: a reference article, a timeline, the people.
    Single frames alternate with bento layers split into a few tiles."""
    W, H, GAP, R, GUT = 170, 120, 132, 10, 6

    art = Panel(0, 0, 0, W, H, R)
    art.line("bar", 14, 22, 128, 22)
    art.line("bar", 14, 31, 92, 31)
    for y, x1 in [(50, 156), (60, 148), (70, 156), (80, 120), (94, 156), (104, 138)]:
        art.line("hair", 14, y, x1, y)

    # reference: text tile, globe tile, info-box tile
    d = GAP
    text = Panel(d, 0, 0, 104, H, 7)
    text.line("bar", 12, 20, 76, 20)
    for y, x1 in [(36, 92), (46, 84), (56, 92), (66, 70), (80, 92), (90, 80)]:
        text.line("hair", 12, y, x1, y)
    side = W - 104 - GUT
    g = Panel(d, 104 + GUT, 0, side, 46, 7)
    globe(g)
    info = Panel(d, 104 + GUT, 46 + GUT, side, H - 46 - GUT, 7)
    info.circle("line", side / 2, 20, 7)
    info.arc("line", side / 2, 42, 13, 180, 360)
    for y in (52, 59):
        info.line("hair", 12, y, side - 12, y)

    time = Panel(2 * GAP, 0, 0, W, H, R)
    y = 60
    time.line("line", 14, y, 156, y)
    time.poly("line", [(150, y - 4), (156, y), (150, y + 4)])
    for x in range(22, 150, 9):
        time.line("hair", x, y - 2, x, y + 2)
    for k, x in enumerate((34, 70, 106, 136)):
        time.circle("line", x, y, 3, 16)
        up = k % 2 == 0
        time.line("hair", x, y - 3 if up else y + 3, x, y - 24 if up else y + 24)
        yy = y - 28 if up else y + 28
        time.line("bar", x - 10, yy, x + 10, yy)

    # people: one large portrait, two small
    d = 3 * GAP
    big_w = 84
    small_w, small_h = W - big_w - GUT, (H - GUT) / 2
    tiles = [Panel(d, 0, 0, big_w, H, 7), Panel(d, big_w + GUT, 0, small_w, small_h, 7), Panel(d, big_w + GUT, small_h + GUT, small_w, small_h, 7)]
    for t in tiles:
        u = min(t.w, t.h)
        t.circle("line", t.w / 2, t.h * 0.42, u * 0.14)
        t.arc("line", t.w / 2, t.h * 0.42 + u * 0.42, u * 0.24, 180, 360)

    panels = [art, text, g, info, time] + tiles
    return render("backstory", panels, guides=[(0, 0), (W, 0), (W, H), (0, H)], overshoot=28)


def atria():
    """Commitments surfaced from where they were made: the task list in front; behind it the people,
    the email they were made in, the chat they were made in."""
    GAP = SPAN / 3

    tasks = Panel(0, 0, 0, W, H, R)
    tasks.line("bar", 14, 20, 84, 20)
    for k, (y, x1) in enumerate([(38, 140), (58, 118), (78, 148), (98, 104)]):
        check(tasks, 14, y, k < 2)
        tasks.line("hair", 30, y + 4, x1, y + 4)

    people = bento(GAP, 3, 2, W, H, GUT)
    for t in people:
        person(t)

    mail = Panel(2 * GAP, 0, 0, W, H, R)
    for k, y in enumerate((18, 52, 86)):
        envelope(mail, 14, y)
        mail.line("line", 42, y + 2, 82 if k % 2 else 96, y + 2)
        mail.line("hair", 42, y + 10, 156 - 14 * k, y + 10)
        if k:
            mail.line("hair", 14, y - 8, 156, y - 8)

    # chat: channel list beside a message thread
    d, side = 3 * GAP, 46
    chans = Panel(d, 0, 0, side, H, 7)
    for k, y in enumerate((22, 36, 50, 64)):
        chans.circle("line", 12, y, 2, 12)
        chans.line("hair" if k else "line", 19, y, 34 - 4 * (k % 2), y)
    thread = Panel(d, side + GUT, 0, W - side - GUT, H, 7)
    tw = thread.w
    for y, x1 in [(24, 96), (58, 82), (92, 104)]:
        thread.circle("line", 16, y, 6)
        thread.line("line", 28, y - 4, 52, y - 4)
        thread.line("hair", 28, y + 4, x1, y + 4)

    return render("atria", [tasks] + people + [mail, chans, thread], guides=GUIDES, overshoot=28)


def iseechange():
    """A phone report in front; behind it the data it adds to; behind that the world it records."""
    GAP = SPAN / 2

    # phone, with a map and the report beside it
    pw = 62
    phone = Panel(0, 0, 0, pw, H, 12)
    pill(phone, "line", pw / 2 - 9, 6, 18, 5)
    vx0, vy0, vx1, vy1, c = 10, 20, pw - 10, 82, 6   # viewfinder corner brackets
    for x, y, sx, sy in [(vx0, vy0, 1, 1), (vx1, vy0, -1, 1), (vx1, vy1, -1, -1), (vx0, vy1, 1, -1)]:
        phone.poly("line", [(x + sx * c, y), (x, y), (x, y + sy * c)])
    leaf(phone, pw / 2 - 6, 66, pw / 2 + 8, 38, 7)
    phone.circle("line", pw / 2, 100, 8)
    phone.circle("hair", pw / 2, 100, 5.5)
    rw = W - pw - GUT
    mh = 64
    mp = Panel(0, pw + GUT, 0, rw, mh, 7)
    for k in range(3):
        mp.poly("hair", [(10, 18 + 14 * k + 6 * math.sin(k)), (36, 12 + 14 * k), (64, 22 + 14 * k), (rw - 10, 14 + 14 * k)])
    px, py = rw * 0.6, 34   # map pin
    mp.poly("line", [(px, py)] + [(px + 6 * math.cos(math.radians(a)), py - 12 + 6 * math.sin(math.radians(a))) for a in range(150, 391, 15)], True)
    mp.circle("line", px, py - 12, 2, 12)
    rep = Panel(0, pw + GUT, mh + GUT, rw, H - mh - GUT, 7)
    rep.line("bar", 12, 16, 60, 16)
    for y, x1 in [(28, rw - 12), (38, rw - 30)]:
        rep.line("hair", 12, y, x1, y)

    chart = Panel(GAP, 0, 0, W, H, R)
    chart.poly("line", [(18, 14), (18, 102), (156, 102)])
    for y in (36, 58, 80):
        chart.line("hair", 18, y, 156, y)
    pts = [(30, 88), (50, 80), (70, 84), (90, 66), (110, 60), (130, 42), (148, 30)]
    chart.poly("line", pts)
    for x, y in pts:
        chart.circle("line", x, y, 2.4, 16)

    # the world: a plant, the sun's heat, the sea
    d, bw = 2 * GAP, 74
    sw, sh = W - bw - GUT, (H - GUT) / 2
    plant = Panel(d, 0, 0, bw, H, 7)
    plant.line("hair", 12, 100, bw - 12, 100)
    plant.poly("line", [(bw / 2, 100), (bw / 2 - 1, 70), (bw / 2 + 2, 40)])
    leaf(plant, bw / 2 + 2, 40, bw / 2 + 4, 18, 6)
    leaf(plant, bw / 2 - 1, 72, bw / 2 - 22, 56, 7)
    leaf(plant, bw / 2, 58, bw / 2 + 22, 44, 7)
    heat = Panel(d, bw + GUT, 0, sw, sh, 7)
    sun(heat, sw / 2, sh / 2, 8)
    sea = Panel(d, bw + GUT, sh + GUT, sw, sh, 7)
    waves(sea, 12, sw - 12, (sh * 0.34, sh * 0.54, sh * 0.74), 3, 24)

    return render("iseechange", [phone, mp, rep, chart, plant, heat, sea], guides=GUIDES, overshoot=28)


def designx():
    """The built environment in front; behind it the data ventures read it with.
    Two layers, so they sit the whole depth span apart and the set keeps one scale; each carries more."""
    city = Panel(0, 0, 0, W, H, R)
    g = 102   # ground
    city.line("hair", 12, g, W - 12, g)
    city.poly("line", [(40, g), (40, 30), (64, 20), (64, g)])            # tower with a raked roof
    for y in range(40, 96, 9):
        city.line("hair", 44, y, 60, y)
    city.poly("line", [(70, g), (70, 50), (102, 50), (102, g)])          # block with a window grid
    for x in (80.67, 91.33):
        city.line("hair", x, 56, x, g - 6)
    for y in (62, 74, 86):
        city.line("hair", 74, y, 98, y)
    city.poly("line", [(108, g), (108, 70), (132, 60), (132, g)])        # low slab, shed roof
    city.line("hair", 112, 84, 128, 84)
    city.circle("line", 22, 66, 10)                                      # round tree
    city.line("line", 22, 76, 22, g)
    city.poly("line", [(141, 88), (149, 52), (157, 88)], True)           # conical tree
    city.line("line", 149, 88, 149, g)

    # data: a bar chart, a scatter, a share ring
    d, bw = SPAN, 100
    sw, sh = W - bw - GUT, (H - GUT) / 2
    bars = Panel(d, 0, 0, bw, H, 7)
    bars.line("line", 12, 102, bw - 12, 102)
    for x, h in zip(range(20, 90, 12), (24, 40, 32, 56, 48, 72)):
        bars.line("bar", x, 98, x, 98 - h)
    dots = Panel(d, bw + GUT, 0, sw, sh, 7)
    dots.poly("hair", [(10, 10), (10, sh - 10), (sw - 10, sh - 10)])
    for x, y in [(18, 38), (26, 32), (32, 36), (40, 24), (48, 20), (54, 14)]:
        dots.circle("line", x, y, 1.8, 12)
    ring = Panel(d, bw + GUT, sh + GUT, sw, sh, 7)
    ring.circle("line", sw / 2, sh / 2, 15)
    ring.circle("hair", sw / 2, sh / 2, 9)
    for a in (-90, 30, 150 + 40):
        ring.line("line", sw / 2 + 9 * math.cos(math.radians(a)), sh / 2 + 9 * math.sin(math.radians(a)), sw / 2 + 15 * math.cos(math.radians(a)), sh / 2 + 15 * math.sin(math.radians(a)))

    return render("designx", [city, bars, dots, ring], guides=GUIDES, overshoot=28)


def massgov():
    """The design system's parts in front; behind them the people it serves; behind them the State House."""
    GAP = SPAN / 2

    kit = Panel(0, 0, 0, W, H, R)
    pill(kit, "line", 14, 16, 46, 14)                     # button
    kit.line("hair", 26, 23, 48, 23)
    kit.poly("line", [(14, 44), (96, 44), (96, 60), (14, 60)], True)  # input
    kit.line("line", 20, 48, 20, 56)
    pill(kit, "line", 14, 74, 26, 13)                     # toggle, on
    kit.circle("line", 33.5, 80.5, 4.2)
    kit.circle("line", 20.5, 102, 6)                      # radio, chosen
    kit.circle("line", 20.5, 102, 2.4, 12)
    cx0, cy0, cx1, cy1 = 110, 16, 156, 104                # card: image, title, copy
    kit.poly("line", [(cx0, cy0), (cx1, cy0), (cx1, cy1), (cx0, cy1)], True)
    kit.line("line", cx0, 52, cx1, 52)
    kit.poly("hair", [(cx0 + 6, 46), (cx0 + 18, 30), (cx0 + 28, 40), (cx0 + 34, 34), (cx1 - 6, 46)])
    kit.line("bar", cx0 + 7, 64, cx1 - 14, 64)
    for y in (76, 84):
        kit.line("hair", cx0 + 7, y, cx1 - 7, y)

    people = bento(GAP, 4, 2, W, H, GUT)
    for t in people:
        person(t)

    # the State House: wings, columned portico and pediment, drum, dome, lantern
    sh = Panel(2 * GAP, 0, 0, W, H, R)
    cx, g = W / 2, 104
    sh.line("line", 18, g, W - 18, g)
    for s in (-1, 1):
        sh.poly("line", [(cx + s * 34, 82), (cx + s * 62, 82), (cx + s * 62, g)])
    sh.line("line", cx - 38, 74, cx + 38, 74)                # entablature
    sh.poly("line", [(cx - 38, 74), (cx, 60), (cx + 38, 74)])  # pediment
    for k in range(6):
        x = cx - 30 + 12 * k
        sh.line("line", x, 77, x, g)
    sh.line("hair", cx - 34, 77, cx + 34, 77)
    for s in (-1, 1):   # drum sides stop where they meet the pediment's slope
        x = cx + s * 16
        sh.line("line", x, 48, x, 74 - 14 * (38 - 16) / 38)
    sh.line("hair", cx - 16, 48, cx + 16, 48)
    sh.arc("line", cx, 48, 16, 180, 360)                     # dome
    sh.poly("line", [(cx - 3.5, 32), (cx - 3.5, 25), (cx + 3.5, 25), (cx + 3.5, 32)])  # lantern
    sh.arc("line", cx, 25, 3.5, 180, 360)
    sh.line("line", cx, 21.5, cx, 14)

    return render("massgov", [kit] + people + [sh], guides=GUIDES, overshoot=28)


SCENES = {"atria": atria, "iseechange": iseechange, "designx": designx, "massgov": massgov}

if __name__ == "__main__":
    svg = SCENES[sys.argv[1]]()
    assert "<text" not in svg
    open(sys.argv[2], "w").write(svg)
    print(len(svg), "bytes")
