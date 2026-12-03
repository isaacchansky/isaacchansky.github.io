"""Isometric technical illustrations -> SVG. Dark strokes, transparent ground, no text.

Scenes are built from convex solids (extruded polygons). Each solid draws only the edges of
faces turned toward the viewer, heavier on its silhouette. Solids hide each other by painting
back to front: a ray test decides which of two overlapping solids is in front, and each solid
paints its outline in the paper colour before its lines. Wire segments are slotted into the
same order. No SVG masks, so animating a layer costs no re-rasterizing.

    python3 _tools/iso.py backstory _includes/art/backstory.svg
"""
import math, sys

C, S = math.cos(math.radians(30)), 0.5
VIEW = (1.0, 1.0, 1.0)            # toward the viewer; x+y+z grows toward the eye
W = {"sil": 1.1, "crease": 0.65, "mark": 0.45, "fine": 0.3}


def proj(p):
    x, y, z = p
    return ((x - y) * C, (x + y) * S - z)


def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def mul(a, k): return (a[0] * k, a[1] * k, a[2] * k)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def unit(a):
    n = math.sqrt(dot(a, a)) or 1.0
    return mul(a, 1 / n)
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


class Frame:
    """Local coordinates: point(a, b, c) = o + a*u + b*v + c*w."""

    def __init__(self, o=(0, 0, 0), u=(1, 0, 0), v=(0, 1, 0), w=(0, 0, 1)):
        self.o, self.u, self.v, self.w = o, u, v, w

    def at(self, a, b, c=0.0):
        return add(add(add(self.o, mul(self.u, a)), mul(self.v, b)), mul(self.w, c))

    def moved(self, a, b, c=0.0):
        return Frame(self.at(a, b, c), self.u, self.v, self.w)


GROUND = Frame()


# --- 2D outlines ----------------------------------------------------------------

def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rrect(x0, y0, x1, y1, r, n=5):
    if r <= 0:
        return rect(x0, y0, x1, y1)
    pts = []
    for cx, cy, a0 in [(x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)]:
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def circle(cx, cy, r, n=24):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


# --- solids ---------------------------------------------------------------------

class Solid:
    def __init__(self, verts, faces, crease=20.0):
        self.verts, self.faces, self.marks = verts, faces, []
        c = mul(sum_pts(verts), 1 / len(verts))
        self.normals, self.planes = [], []
        for f in faces:
            n = newell([verts[i] for i in f])
            fc = mul(sum_pts([verts[i] for i in f]), 1 / len(f))
            if dot(n, sub(fc, c)) < 0:
                f.reverse(); n = mul(n, -1)
            n = unit(n)
            self.normals.append(n)
            self.planes.append((n, dot(n, verts[f[0]])))
        self.crease = math.cos(math.radians(crease))
        self.hull = convex_hull([proj(v) for v in verts])
        xs = [p[0] for p in self.hull]; ys = [p[1] for p in self.hull]
        self.bbox = (min(xs), min(ys), max(xs), max(ys))
        self.centroid = c

    def visible(self, k):
        return dot(self.normals[k], VIEW) > 1e-6

    def mark(self, pts, normal, kind="mark", close=False):
        """A line on the surface; shown only when the face with this outward normal is visible."""
        self.marks.append((pts, unit(normal), kind, close))
        return self

    def front(self, p0):
        """Distance along VIEW to where the ray through p0 leaves this solid toward the eye, or None."""
        d = VIEW
        t0, t1 = -1e9, 1e9
        for n, k in self.planes:
            nd, s = dot(n, d), k - dot(n, p0)
            if abs(nd) < 1e-12:
                if s < 0:
                    return None
                continue
            t = s / nd
            if nd > 0:
                t1 = min(t1, t)
            else:
                t0 = max(t0, t)
        return t1 if t0 <= t1 else None

    def edges(self):
        """Drawn edges as (kind, a, b) with 3D endpoints."""
        owner = {}
        for fi, f in enumerate(self.faces):
            for a, b in zip(f, f[1:] + f[:1]):
                owner.setdefault((min(a, b), max(a, b)), []).append(fi)
        out = []
        for (a, b), fs in owner.items():
            vis = [self.visible(fi) for fi in fs]
            if not any(vis):
                continue
            if len(fs) == 1 or not all(vis):
                out.append(("sil", a, b))
            elif dot(self.normals[fs[0]], self.normals[fs[1]]) < self.crease:
                out.append(("crease", a, b))
        return out


def sum_pts(ps):
    x = y = z = 0.0
    for p in ps:
        x += p[0]; y += p[1]; z += p[2]
    return (x, y, z)


def newell(ps):
    n = [0.0, 0.0, 0.0]
    for a, b in zip(ps, ps[1:] + ps[:1]):
        n[0] += (a[1] - b[1]) * (a[2] + b[2])
        n[1] += (a[2] - b[2]) * (a[0] + b[0])
        n[2] += (a[0] - b[0]) * (a[1] + b[1])
    return tuple(n)


def prism(poly, h, frame=GROUND, crease=20.0):
    """Extrude a convex 2D outline (in the frame's u, v) by h along w."""
    n = len(poly)
    verts = [frame.at(a, b, 0) for a, b in poly] + [frame.at(a, b, h) for a, b in poly]
    faces = [list(range(n)), list(range(n, 2 * n))]
    faces += [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    return Solid(verts, faces, crease)


def box(x0, y0, z0, x1, y1, z1):
    return prism(rect(x0, y0, x1, y1), z1 - z0, GROUND.moved(0, 0, z0))


# --- 2D geometry for ordering --------------------------------------------

def convex_hull(pts):
    pts = sorted(set((round(x, 4), round(y, 4)) for x, y in pts))
    if len(pts) < 3:
        return pts
    def half(seq):
        h = []
        for p in seq:
            while len(h) >= 2 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h
    lo, hi = half(pts), half(reversed(pts))
    return lo[:-1] + hi[:-1]


def clip(subject, clipper):
    """Sutherland-Hodgman: subject polygon clipped by a convex counter-clockwise clipper."""
    out = subject
    for a, b in zip(clipper, clipper[1:] + clipper[:1]):
        inp, out = out, []
        if not inp:
            break
        inside = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= 0
        def meet(p, q):
            dx1, dy1 = q[0] - p[0], q[1] - p[1]
            dx2, dy2 = b[0] - a[0], b[1] - a[1]
            den = dx1 * dy2 - dy1 * dx2
            t = ((a[0] - p[0]) * dy2 - (a[1] - p[1]) * dx2) / den
            return (p[0] + t * dx1, p[1] + t * dy1)
        for i, q in enumerate(inp):
            p = inp[i - 1]
            if inside(q):
                if not inside(p):
                    out.append(meet(p, q))
                out.append(q)
            elif inside(p):
                out.append(meet(p, q))
    return out


def area(poly):
    return 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1]))


def unproj(sx, sy):
    """A 3D point (z = 0) that projects to (sx, sy)."""
    d, s = sx / C, 2 * sy
    return ((s + d) / 2, (s - d) / 2, 0.0)


def overlap(a, b):
    return a.bbox[0] < b.bbox[2] and b.bbox[0] < a.bbox[2] and a.bbox[1] < b.bbox[3] and b.bbox[1] < a.bbox[3]


def in_front(a, b):
    """True if solid a is in front of solid b where their outlines overlap; None if they don't."""
    if not overlap(a, b):
        return None
    region = clip(a.hull, b.hull)
    if len(region) < 3 or abs(area(region)) < 0.5:
        return None
    cx = sum(p[0] for p in region) / len(region); cy = sum(p[1] for p in region) / len(region)
    p0 = unproj(cx, cy)
    ta, tb = a.front(p0), b.front(p0)
    if ta is None or tb is None:
        return None
    return ta > tb


# --- wires -------------------------------------------------------------------------

class Wire:
    """A polyline in space (leader line or guide). Masked per segment by solids in front of it."""

    def __init__(self, pts, kind="mark", dash=None, ends=()):
        self.pts, self.kind, self.dash, self.ends = pts, kind, dash, ends


# --- render ------------------------------------------------------------------------

def fmt(pts, close=False):
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + (" Z" if close else "")


def chain(segs):
    """Join 2D segments that share endpoints into polylines."""
    key = lambda p: (round(p[0], 1), round(p[1], 1))
    adj = {}
    for i, (a, b) in enumerate(segs):
        adj.setdefault(key(a), []).append(i); adj.setdefault(key(b), []).append(i)
    used, out = set(), []
    for i in range(len(segs)):
        if i in used:
            continue
        used.add(i)
        line = [segs[i][0], segs[i][1]]
        for end in (1, 0):
            while True:
                tip = line[-1] if end else line[0]
                nxt = [j for j in adj[key(tip)] if j not in used]
                if not nxt:
                    break
                j = nxt[0]; used.add(j)
                a, b = segs[j]
                p = b if key(a) == key(tip) else a
                if end:
                    line.append(p)
                else:
                    line.insert(0, p)
        out.append(line)
    return out


def lift_levels(solids, min_z=40.0, max_thick=3.0, min_span=40.0):
    """Lift level per solid for the hover animation: 0 stays put, 1.. are the exploded layers from the
    bottom up. A layer is a thin, wide plate floating above the ground; solids standing on a layer
    (inside its footprint, bottom at its top) ride with it. A solid can set .lift to override."""
    info = []
    for s in solids:
        xs = [v[0] for v in s.verts]; ys = [v[1] for v in s.verts]; zs = [v[2] for v in s.verts]
        info.append((min(xs), min(ys), min(zs), max(xs), max(ys), max(zs)))
    sheets = [i for i, (x0, y0, z0, x1, y1, z1) in enumerate(info)
              if z0 >= min_z and z1 - z0 <= max_thick and x1 - x0 >= min_span and y1 - y0 >= min_span]
    heights = sorted({round(info[i][2]) for i in sheets})
    level = [0] * len(solids)
    for i in sheets:
        level[i] = heights.index(round(info[i][2])) + 1
    changed = True
    while changed:   # whatever stands on a lifted solid rides with it, recursively
        changed = False
        for i, (x0, y0, z0, x1, y1, z1) in enumerate(info):
            if level[i]:
                continue
            for j, a in enumerate(info):
                if level[j] and abs(z0 - a[5]) < 0.8 and x0 >= a[0] - 1 and y0 >= a[1] - 1 and x1 <= a[3] + 1 and y1 <= a[4] + 1:
                    level[i] = level[j]; changed = True
                    break
    for i, s in enumerate(solids):
        if getattr(s, "lift", None) is not None:
            level[i] = s.lift
    return level


def paint_order(solids, infront):
    """Back to front: a solid comes after every solid it is in front of. Ties and cycles fall back
    to depth (x + y + z of the centroid)."""
    N = len(solids)
    depth = [sum(s.centroid) for s in solids]
    behind = [set() for _ in range(N)]          # behind[j]: solids that must be drawn before j
    for i in range(N):
        for j in infront[i]:
            behind[j].add(i)
    done, order = set(), []
    while len(order) < N:
        ready = [i for i in range(N) if i not in done and behind[i] <= done]
        pick = min(ready or [i for i in range(N) if i not in done], key=lambda i: depth[i])
        done.add(pick); order.append(pick)
    return order


def render(name, solids, wires=(), pad=10, aspect=16 / 9):
    n = lambda k: f"{name}-{k}"
    N = len(solids)
    # who hides whom
    infront = [set() for _ in range(N)]   # infront[i]: solids in front of i
    for i in range(N):
        for j in range(i + 1, N):
            r = in_front(solids[i], solids[j])
            if r is True:
                infront[j].add(i)
            elif r is False:
                infront[i].add(j)
    lift = lift_levels(solids)
    print(name, "solids per lift level:", {k: lift.count(k) for k in sorted(set(lift))}, file=sys.stderr)
    order = paint_order(solids, infront)
    pos = {i: k for k, i in enumerate(order)}

    def lifted(k):
        return f' class="art__lift" style="--k: {k}"' if k else ""

    # Painter's order, back to front. Each solid first paints its outline in the paper colour, which hides
    # whatever was drawn behind it, then its own lines. No masks: they cost a re-raster every animated frame.
    # The face is padded a little so lines behind stop short of the solid instead of touching it.
    face = 'class="art__face" fill="#EDEDE5" stroke="#EDEDE5" stroke-width="1.2"'
    slots = [[] for _ in range(N + 1)]   # wire segments drawn just before the solid at that position
    for w in wires:
        for a, b in zip(w.pts, w.pts[1:]):
            pa, pb = proj(a), proj(b)
            hide = []
            for j, s in enumerate(solids):
                if not (s.bbox[0] - 1 < max(pa[0], pb[0]) and min(pa[0], pb[0]) < s.bbox[2] + 1 and
                        s.bbox[1] - 1 < max(pa[1], pb[1]) and min(pa[1], pb[1]) < s.bbox[3] + 1):
                    continue
                # sample along the segment; the solid hides the wire if it is in front anywhere it covers
                for t in (0.1, 0.3, 0.5, 0.7, 0.9):
                    q = add(mul(a, 1 - t), mul(b, t))
                    q0 = unproj(*proj(q))
                    tf = s.front(q0)
                    if tf is not None and tf > dot(sub(q, q0), VIEW) / dot(VIEW, VIEW) + 0.01:
                        hide.append(j); break
            dash = f' stroke-dasharray="{w.dash}"' if w.dash else ""
            at = min((pos[j] for j in hide), default=N)
            slots[at].append(f'<path d="{fmt([pa, pb])}" stroke-width="{W[w.kind]}"{dash}/>')
    dots = []
    for w in wires:
        for e in w.ends:
            x, y = proj(e)
            r = 2.2
            dots.append(f'<path d="M{x - r * C:.1f} {y:.1f} L{x:.1f} {y - r * S:.1f} L{x + r * C:.1f} {y:.1f} L{x:.1f} {y + r * S:.1f} Z" fill="currentColor" stroke="none"/>')

    body = []
    for k_, i in enumerate(order):
        body += slots[k_]
        s = solids[i]
        by = {"sil": [], "crease": []}
        for kind, a, b in s.edges():
            by[kind].append((proj(s.verts[a]), proj(s.verts[b])))
        parts = [f'<path {face} d="{fmt(s.hull, True)}"/>']
        for kind in ("crease", "sil"):
            if by[kind]:
                d = " ".join(fmt(l) for l in chain(by[kind]))
                parts.append(f'<path d="{d}" stroke-width="{W[kind]}"/>')
        marks = {}
        for pts, normal, kind, close in s.marks:
            if dot(normal, VIEW) > 1e-6:
                marks.setdefault(kind, []).append(fmt([proj(p) for p in pts], close))
        for kind, ds in marks.items():
            parts.append(f'<path d="{" ".join(ds)}" stroke-width="{W[kind]}"/>')
        k = lift[i]
        body.append(f'<g{lifted(k)}>{"".join(parts)}</g>' if k else "".join(parts))
    body += slots[N] + dots

    xs, ys = [], []
    for s in solids:
        xs += [p[0] for p in s.hull]; ys += [p[1] for p in s.hull]
    for w in wires:
        for p in w.pts:
            x, y = proj(p); xs.append(x); ys.append(y)
    x0, y0, x1, y1 = min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad
    wd, ht = x1 - x0, y1 - y0
    if wd / ht < aspect:
        g = ht * aspect - wd; x0 -= g / 2; wd += g
    else:
        g = wd / aspect - ht; y0 -= g / 2; ht += g
    return (f'<svg class="art art--iso" xmlns="http://www.w3.org/2000/svg" viewBox="{x0:.1f} {y0:.1f} {wd:.1f} {ht:.1f}" '
            f'aria-hidden="true" focusable="false" fill="none" stroke="currentColor" '
            f'stroke-linecap="round" stroke-linejoin="round">'
            f'<g class="art__base">{"".join(body)}</g></svg>\n')


# --- objects -------------------------------------------------------------------------

def phone(o):
    """A phone lying face up; long side along x. Returns solids and the screen frame."""
    L, Wd, T, R = 150, 72, 7.5, 11
    out = []
    body = prism(rrect(0, 0, L, Wd, R, 6), T, GROUND.moved(*o))
    top = GROUND.moved(o[0], o[1], o[2] + T)
    body.mark([top.at(*p) for p in rrect(3, 3, L - 3, Wd - 3, R - 3, 6)], (0, 0, 1), "mark", True)   # screen edge
    body.mark([top.at(*p) for p in rrect(L - 14, Wd / 2 - 9, L - 8, Wd / 2 + 9, 3, 3)], (0, 0, 1), "mark", True)  # island
    mid = GROUND.moved(o[0], o[1], o[2] + T / 2)
    body.mark([mid.at(R, Wd), mid.at(L - R, Wd)], (0, 1, 0), "fine")     # frame seam
    body.mark([mid.at(L, R), mid.at(L, Wd - R)], (1, 0, 0), "fine")
    out.append(body)
    for a, b in ((L - 40, L - 56), (L - 64, L - 80)):  # volume buttons on the near long side
        out.append(prism(rect(b, Wd, a, Wd + 1.2), 2.4, GROUND.moved(o[0], o[1], o[2] + T / 2 - 1.2)))
    return out


def sheet(o, L, Wd, R=8, t=1.2):
    s = prism(rrect(0, 0, L, Wd, R, 5), t, GROUND.moved(*o))
    return s, GROUND.moved(o[0], o[1], o[2] + t)


def text_lines(s, f, x0, y0, x1, rows, gap=4.2, short=(), kind="mark"):
    for k in range(rows):
        e = x1 - (x1 - x0) * 0.35 if k in short else x1
        s.mark([f.at(x0 + k * gap, y0), f.at(x0 + k * gap, e)] if False else [f.at(y0, x0 + k * gap), f.at(e, x0 + k * gap)], (0, 0, 1), kind)


def table_scene(o):
    """A negotiating table with chairs around it: the key players."""
    ox, oy, oz = o
    out = []
    TL, TW, TH = 96, 40, 30
    top = prism(rrect(0, 0, TL, TW, 16, 6), 2.5, GROUND.moved(ox, oy, oz + TH))
    out.append(top)
    for cx in (22, TL - 22):   # two pedestal legs with feet
        out.append(prism(circle(cx, TW / 2, 3, 12), TH - 0.4, GROUND.moved(ox, oy, oz), crease=40))
        out.append(prism(rrect(cx - 4, TW / 2 - 14, cx + 4, TW / 2 + 14, 2, 3), 2, GROUND.moved(ox, oy, oz)))
    def chair(cx, cy, facing):
        # facing: unit (dx, dy) toward the table
        dx, dy = facing
        f = Frame((ox + cx, oy + cy, oz), (dy, -dx, 0) if dy else (0, 1, 0), (dx, dy, 0))
        # local: a across the chair, b toward the table
        res = []
        res.append(prism(circle(0, 0, 1.6, 10), 16, f, crease=40))                      # post
        res.append(prism(rrect(-9, -6, 9, 6, 2, 3), 1.5, f))                           # base
        seat = prism(rrect(-9, -8, 9, 9, 3, 3), 3, f.moved(0, 0, 16))
        res.append(seat)
        back = Frame(f.at(0, -9, 19), f.u, f.w, mul(f.v, 1))                          # back plane
        res.append(prism(rrect(-9, 0, 9, 17, 3, 3), 2.5, back))
        return res
    for cx in (18, 48, 78):
        out += chair(cx, -13, (0, 1))
        out += chair(cx, TW + 13, (0, -1))
    out += chair(TL + 15, TW / 2, (-1, 0))
    return out


def bill(o, wires):
    """A thick printed bill held with a binder clip: the legislation."""
    ox, oy, oz = o
    L, Wd, H = 70, 52, 14
    stack = prism(rect(0, 0, L, Wd), H, GROUND.moved(ox, oy, oz))
    for z in range(2, int(H), 2):       # page edges
        stack.mark([(ox + L, oy, oz + z), (ox + L, oy + Wd, oz + z)], (1, 0, 0), "fine")
        stack.mark([(ox, oy + Wd, oz + z), (ox + L, oy + Wd, oz + z)], (0, 1, 0), "fine")
    top = GROUND.moved(ox, oy, oz + H)
    stack.mark([top.at(16, 12), top.at(16, 40)], (0, 0, 1), "crease")                 # title block
    stack.mark([top.at(21, 16), top.at(21, 36)], (0, 0, 1), "mark")
    for k in range(7):
        x = 30 + k * 5
        stack.mark([top.at(x, 8), top.at(x, 44 - (14 if k in (3, 6) else 0))], (0, 0, 1), "fine")
    out = [stack]
    # spiral binding along the far short edge (x = 0): coils wrap the edge, half hidden by the pages
    r = H / 2 + 2.2
    for y in range(4, int(Wd) - 2, 4):
        ring = [(ox + 3.5 + r * math.cos(t), oy + y + 0.9 * math.sin(t) * 0, oz + H / 2 + r * math.sin(t))
                for t in [2 * math.pi * k / 16 for k in range(17)]]
        wires.append(Wire(ring, "crease"))
        stack.mark([top.at(3.5, y), top.at(3.5, y)], (0, 0, 1), "mark")
    return out


def archive(o):
    """An open archive box of file folders, lid leaning against it: the history."""
    ox, oy, oz = o
    L, Wd, H, t = 62, 42, 30, 1.6
    f = GROUND.moved(ox, oy, oz)
    out = [prism(rect(0, 0, L, Wd), t, f)]
    out.append(prism(rect(0, 0, L, t), H, f))            # far wall (y = 0)
    out.append(prism(rect(0, 0, t, Wd), H, f))            # far wall (x = 0)
    near_y = prism(rect(0, Wd - t, L, Wd), H, f)          # near long wall
    near_x = prism(rect(L - t, 0, L, Wd), H, f)           # near short wall
    # hand holes and a label frame on the near walls
    fy = Frame((ox, oy + Wd, oz), (1, 0, 0), (0, 0, 1), (0, 1, 0))
    near_y.mark([fy.at(*p) for p in rrect(L / 2 - 14, 6, L / 2 + 14, 16, 1.5, 2)], (0, 1, 0), "mark", True)
    fx = Frame((ox + L, oy, oz), (0, 1, 0), (0, 0, 1), (1, 0, 0))
    near_x.mark([fx.at(*p) for p in rrect(Wd / 2 - 8, H - 9, Wd / 2 + 8, H - 5, 2, 3)], (1, 0, 0), "mark", True)
    near_x.mark([fx.at(*p) for p in rect(Wd / 2 - 9, 6, Wd / 2 + 9, 17)], (1, 0, 0), "mark", True)
    out += [near_y, near_x]
    # folders standing in the box, tabs staggered
    for k, x in enumerate(range(8, int(L) - 4, 7)):
        tab = 4 + (k % 3) * 11
        ff = Frame((ox + x, oy, oz + t), (0, 1, 0), (0, 0, 1), (1, 0, 0))
        out.append(prism(rect(t + 1, 0, Wd - t - 1, H + 3), 0.6, ff))
        out.append(prism([(tab - 2, H + 3), (tab + 10, H + 3), (tab + 8, H + 7), (tab, H + 7)], 0.6, ff))
    # lid leaning against the far short side
    lid = Frame((ox - 14, oy - 2, oz), (0, 1, 0), (math.sin(math.radians(15)), 0, math.cos(math.radians(15))), (-math.cos(math.radians(15)), 0, math.sin(math.radians(15))))
    out.append(prism(rect(0, 0, Wd + 4, 36), 4, lid))
    return out


def cards(o):
    """A context card: a thick tile with a source well, a heading and summary lines."""
    ox, oy, oz = o
    L, Wd, T = 24, 90, 9
    s = prism(rrect(0, 0, L, Wd, 4, 4), T, GROUND.moved(ox, oy, oz))
    top = GROUND.moved(ox, oy, oz + T)
    s.mark([top.at(*p) for p in rrect(4, 6, L - 4, 22, 2, 3)], (0, 0, 1), "mark", True)   # source well
    s.mark([top.at(*p) for p in rrect(8, 10, L - 8, 18, 1, 2)], (0, 0, 1), "fine", True)
    s.mark([top.at(8, 30), top.at(8, Wd - 8)], (0, 0, 1), "crease")                       # heading
    for x, e in ((13, Wd - 10), (17, Wd - 26)):
        s.mark([top.at(x, 30), top.at(x, e)], (0, 0, 1), "fine")
    return [s]


# --- scenes --------------------------------------------------------------------------

def backstory():
    solids, wires = [], []
    PL, PW = 150, 72
    solids += phone((0, 0, 0))
    layers = []
    for k, z in enumerate((48, 92, 136)):
        s, f = sheet((4, 4, z), PL - 8, PW - 8)
        layers.append((s, f, z))
        solids.append(s)
    # layer 1: the article
    s, f, z = layers[0]
    s.mark([f.at(10, 8), f.at(10, 50)], (0, 0, 1), "crease")
    s.mark([f.at(16, 8), f.at(16, 38)], (0, 0, 1), "crease")
    s.mark([f.at(*p) for p in rect(24, 8, 60, 56)], (0, 0, 1), "mark", True)
    s.mark([f.at(*p) for p in [(56, 12), (44, 24), (50, 30), (38, 44), (56, 54)]], (0, 0, 1), "fine")
    for k in range(9):
        x = 68 + k * 7
        s.mark([f.at(x, 8), f.at(x, 56 - (18 if k in (4, 8) else 0))], (0, 0, 1), "fine")
    # layer 2: what the article mentions: people, laws, events, pulled out as marked spans
    s, f, z = layers[1]
    spans = [(24, 10, 30), (52, 20, 46), (88, 6, 26), (110, 30, 54)]
    for x, a, b in spans:
        s.mark([f.at(*p) for p in rrect(x - 3, a, x + 3, b, 2.5, 3)], (0, 0, 1), "mark", True)
    for k in range(16):
        x = 10 + k * 7.5
        if any(abs(x - sx) < 4 for sx, _, _ in spans):
            continue
        s.mark([f.at(x, 8), f.at(x, 56)], (0, 0, 1), "fine")
    # layer 3: the sidebar of context cards
    s, f, z = layers[2]
    for k in range(3):
        x0 = 8 + k * 42
        s.mark([f.at(*p) for p in rrect(x0, 8, x0 + 36, 56, 3, 3)], (0, 0, 1), "mark", True)
        s.mark([f.at(x0 + 6, 14), f.at(x0 + 6, 40)], (0, 0, 1), "crease")
        for xx in (12, 17, 22):
            s.mark([f.at(x0 + xx, 14), f.at(x0 + xx, 50 - (12 if xx == 22 else 0))], (0, 0, 1), "fine")
        s.mark([f.at(*p) for p in rect(x0 + 27, 42, x0 + 31, 50)], (0, 0, 1), "fine", True)
    # explode guides from the phone's corners up through the layers
    for x, y in ((4, 4), (PL - 4, 4), (PL - 4, PW - 4), (4, PW - 4)):
        wires.append(Wire([(x, y, 7.5), (x, y, 160)], "fine", dash="2 2.5"))
    # the world the article lives in, on the ground in front, wired to the phone
    solids += table_scene((-60, 120, 0))
    solids += archive((-40, 205, 0))
    solids += bill((-10, 285, 0), wires)
    wires.append(Wire([(48, 140, 0), (60, 140, 0), (60, PW + 10, 0), (60, PW, 0)], ends=[(48, 140, 0), (60, PW, 0)]))
    wires.append(Wire([(24, 226, 0), (95, 226, 0), (95, PW, 0)], ends=[(24, 226, 0), (95, PW, 0)]))
    wires.append(Wire([(62, 311, 0), (130, 311, 0), (130, PW, 0)], ends=[(62, 311, 0), (130, PW, 0)]))
    # sources: context cards off to the right, each level with a layer and wired to it
    for k, (lz, ly) in enumerate(((136, 12), (92, 30), (48, 48))):
        ox, oy, oz = 178 + k * 34, -100 - k * 8, lz - 3
        solids += cards((ox, oy, oz))
        zz = lz + 1.2
        near = oy + 90
        wires.append(Wire([(PL - 4, ly, zz), (ox + 12, ly, zz), (ox + 12, near, zz)], ends=[(PL - 4, ly, zz), (ox + 12, near, zz)]))
    return render("backstory", solids, wires)


SCENES = {"backstory": backstory}

if __name__ == "__main__":
    svg = SCENES[sys.argv[1]]()
    assert "<text" not in svg
    open(sys.argv[2], "w").write(svg)
    print(len(svg), "bytes")
