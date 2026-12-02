"""DesignX: a venture's building, exploded floor by floor over its site model.

    python3 -I _tools/iso_designx.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from iso import *


def rod(a, b, r, n=6, kind_crease=40):
    """A thin round member from a to b."""
    w = unit(sub(b, a))
    u = unit(cross(w, (0, 0, 1) if abs(w[2]) < 0.9 else (1, 0, 0)))
    v = cross(w, u)
    L = math.sqrt(dot(sub(b, a), sub(b, a)))
    return prism(circle(0, 0, r, n), L, Frame(a, u, v, w), crease=kind_crease)


def cyl(cx, cy, z, r, h, n=20):
    return prism(circle(0, 0, r, n), h, GROUND.moved(cx, cy, z), crease=40)


# --- center: site model and floor plates ---------------------------------------------

PL, PW = 150, 72


def plinth(out):
    """The site model: a thick plinth with streets, curbs, the footprint and street trees."""
    H = 12
    s = prism(rect(0, 0, PL, PW), H)
    t = GROUND.moved(0, 0, H)
    s.mark([t.at(*p) for p in rect(20, 10, 130, 54)], (0, 0, 1), "crease", True)       # footprint
    s.mark([t.at(4, 60), t.at(PL - 4, 60)], (0, 0, 1), "mark")                           # curb
    s.mark([t.at(4, 64), t.at(PL - 4, 64)], (0, 0, 1), "fine")
    for x in range(10, PL - 4, 12):                                                        # crosswalk-free lane dashes
        s.mark([t.at(x, 68), t.at(x + 5, 68)], (0, 0, 1), "fine")
    s.mark([t.at(8, 4), t.at(8, 56)], (0, 0, 1), "fine")                                 # side lot line
    s.mark([t.at(142, 4), t.at(142, 56)], (0, 0, 1), "fine")
    for k in range(H // 3):                                                                # laminated board edge
        z = 3 * (k + 1)
        if z < H:
            s.mark([(0, PW, z), (PL, PW, z)], (0, 1, 0), "fine")
            s.mark([(PL, 0, z), (PL, PW, z)], (1, 0, 0), "fine")
    out.append(s)
    for x0, x1, h in ((2, 15, 20), (135, 148, 12)):                                       # neighbouring blocks, as plain massing
        n = box(x0, 4, H, x1, 56, H + h)
        for y in range(10, 52, 8):
            n.mark([(x1, y, H + 3), (x1, y, H + h - 3)], (1, 0, 0), "fine")
        out.append(n)


def plate(out, z, columns=True, core=True):
    """A floor slab with its column grid and stair/lift core."""
    x0, y0, x1, y1 = 20, 10, 130, 54
    s = prism(rect(x0, y0, x1, y1), 3, GROUND.moved(0, 0, z))
    out.append(s)
    top = z + 3
    f = GROUND.moved(0, 0, top)
    if columns:
        for x in (26, 52, 78, 104, 124):
            for y in (16, 48):
                out.append(box(x - 1.3, y - 1.3, top, x + 1.3, y + 1.3, top + 14))
    if core:
        c = box(60, 22, top, 80, 38, top + 14)
        ct = GROUND.moved(0, 0, top + 14)
        c.mark([ct.at(70, 22), ct.at(70, 38)], (0, 0, 1), "mark")                          # stair | lift
        for x in (62, 64.5, 67):
            c.mark([ct.at(x, 24), ct.at(x, 36)], (0, 0, 1), "fine")
        c.mark([(72, 38, top), (72, 38, top + 10), (78, 38, top + 10), (78, 38, top)], (0, 1, 0), "mark")  # lift door
        c.mark([(75, 38, top), (75, 38, top + 10)], (0, 1, 0), "fine")
        out.append(c)
    return s, f


def floors(out):
    plates = []
    # level 1: ground floor, columns, core and a glazed shopfront along the street
    s, f = plate(out, 48)
    for x in range(28, 128, 8):
        s.mark([f.at(x, 54), f.at(x, 52)], (0, 0, 1), "fine")
    s.mark([f.at(22, 52), f.at(128, 52)], (0, 0, 1), "mark")
    plates.append((s, f, 48))
    # level 2: typical floor with partitions
    s, f = plate(out, 92)
    for a, b in (((22, 30), (58, 30)), ((40, 12), (40, 30)), ((82, 30), (128, 30)), ((106, 12), (106, 30)), ((92, 30), (92, 52))):
        s.mark([f.at(*a), f.at(*b)], (0, 0, 1), "mark")
    plates.append((s, f, 92))
    # level 3: the roof: timber deck, planters, skylight
    s, f = plate(out, 136, columns=False, core=False)
    for x in range(24, 128, 4):
        s.mark([f.at(x, 14), f.at(x, 50)], (0, 0, 1), "fine")
    s.mark([f.at(*p) for p in rect(22, 12, 128, 52)], (0, 0, 1), "mark", True)
    plates.append((s, f, 136))
    top = 139
    out.append(box(84, 14, top, 124, 20, top + 5))                                          # planter
    for x in (90, 104, 118):
        out.append(cyl(x, 17, top + 5, 2.6, 3, 10))
    out.append(box(26, 44, top, 52, 50, top + 5))                                           # planter
    for x in (32, 46):
        out.append(cyl(x, 47, top + 5, 2.6, 3, 10))
    sk = box(60, 24, top, 80, 38, top + 4)                                                  # skylight over the core
    st = GROUND.moved(0, 0, top + 4)
    for x in (65, 70, 75):
        sk.mark([st.at(x, 24), st.at(x, 38)], (0, 0, 1), "fine")
    out.append(sk)
    return plates


# --- left: the world the ventures work in --------------------------------------------

def total_station(o, out):
    """A surveying total station on a tripod: the site survey."""
    ox, oy, oz = o
    head = (ox, oy, oz + 56.0)
    for a in (90, 210, 330):
        r = math.radians(a)
        foot = (ox + 21 * math.cos(r), oy + 21 * math.sin(r), oz)
        out.append(rod(foot, (ox + 3 * math.cos(r), oy + 3 * math.sin(r), oz + 54.0), 1.1, 5))
    out.append(prism(circle(0, 0, 7, 3 * 6), 2.5, GROUND.moved(ox, oy, oz + 54.0)))          # tripod head
    out.append(cyl(ox, oy, oz + 56.5, 5.5, 4, 16))                                           # tribrach
    base = box(ox - 6, oy - 6, oz + 60.5, ox + 6, oy + 6, oz + 64.0)                          # alidade base
    out.append(base)
    for dy in (-5.5, 3.5):                                                                   # yoke uprights
        u = box(ox - 3, oy + dy, oz + 64.0, ox + 3, oy + dy + 2, oz + 76.0)
        out.append(u)
    # the telescope between the uprights, tipped slightly
    tilt = math.radians(10)
    w = (math.cos(tilt), 0, math.sin(tilt))
    tf = Frame((ox - 8 * w[0], oy, oz + 71.0 - 8 * w[2]), (0, 1, 0), cross(w, (0, 1, 0)), w)
    tf = Frame(tf.o, (0, 1, 0), unit(cross(w, (0, 1, 0))), w)
    out.append(prism(circle(0, 0, 3.2, 14), 16, tf, crease=40))
    out.append(prism(circle(0, 0, 3.8, 14), 2, tf.moved(0, 0, 14), crease=40))              # objective rim
    # keypad on the near face of the base
    base.mark([(ox - 4, oy + 6, oz + 61.5), (ox + 4, oy + 6, oz + 61.5), (ox + 4, oy + 6, oz + 63.0), (ox - 4, oy + 6, oz + 63.0)], (0, 1, 0), "fine", True)


def sampler(o, out, wires):
    """An open manhole with a wastewater autosampler beside it: the city's sewers as data."""
    ox, oy, oz = o
    # the open frame, drawn as lines so the shaft shows through: rim, opening, far wall going down
    def arc(r, z, a0, a1, n=24):
        return [(ox + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), oy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n)), z) for k in range(n + 1)]
    wires.append(Wire(arc(15, oz, 0, 360, 24), "sil"))
    wires.append(Wire(arc(11, oz, 0, 360, 24), "crease"))
    def seen(pts, kind):
        """Keep only the runs of a polyline below ground that show through the opening."""
        dense = []
        for a, b in zip(pts, pts[1:]):
            dense += [add(mul(a, 1 - t / 8), mul(b, t / 8)) for t in range(8)]
        dense.append(pts[-1])
        def flush(run):
            if len(run) > 1:
                wires.append(Wire(run[::4] + ([run[-1]] if (len(run) - 1) % 4 else []), kind))
        run = []
        for q in dense:
            g = unproj(*proj(q))
            if math.hypot(g[0] - ox, g[1] - oy) < 10.6:
                run.append(q)
            else:
                flush(run)
                run = []
        flush(run)
    seen(arc(11, oz - 15, 120, 330, 40), "mark")                                             # floor of the shaft
    for z in (-4, -8, -12):                                                                   # precast ring joints
        seen(arc(11, oz + z, 120, 330, 40), "fine")
    for ang in (160, 290):
        r = math.radians(ang)
        seen([(ox + 11 * math.cos(r), oy + 11 * math.sin(r), oz), (ox + 11 * math.cos(r), oy + 11 * math.sin(r), oz - 15)], "fine")
    for z in (-2.5, -6, -9.5, -13):                                                           # ladder rungs on the far wall
        seen([(ox - 7.8 - 3.5, oy - 7.8 + 3.5, z), (ox - 7.8 + 3.5, oy - 7.8 - 3.5, z)], "mark")
    cover = prism(circle(0, 0, 11, 28), 1.6, GROUND.moved(ox + 30, oy - 14, oz))
    ct = GROUND.moved(ox + 30, oy - 14, oz + 1.6)
    cover.mark([ct.at(*p) for p in circle(0, 0, 8, 28)], (0, 0, 1), "mark", True)
    for k in range(-3, 4):
        h = math.sqrt(max(0, 64 - (k * 2.4) ** 2))
        cover.mark([ct.at(k * 2.4, -h * 0.85), ct.at(k * 2.4, h * 0.85)], (0, 0, 1), "fine")
    out.append(cover)
    # autosampler: a round base holding the bottles, a center section, a controller on top
    sx, sy = ox - 38, oy + 6
    base = cyl(sx, sy, oz, 12, 18, 24)
    out.append(base)
    mid = cyl(sx, sy, oz + 18, 11, 10, 24)
    out.append(mid)
    for ang in (20, 70):                                                                      # latches at the seam
        r = math.radians(ang)
        out.append(box(sx + 11.6 * math.cos(r) - 1.2, sy + 11.6 * math.sin(r) - 1.2, oz + 15, sx + 11.6 * math.cos(r) + 1.2, sy + 11.6 * math.sin(r) + 1.2, oz + 21))
    lid = cyl(sx, sy, oz + 28, 11.6, 2, 24)
    out.append(lid)
    ctl = box(sx - 6, sy - 5, oz + 30, sx + 6, sy + 5, oz + 35)                              # controller with keypad
    cf = GROUND.moved(0, 0, oz + 35)
    ctl.mark([cf.at(*p) for p in rect(sx - 4, sy - 3, sx + 1, sy + 3)], (0, 0, 1), "fine", True)
    for x in (sx + 2.5, sx + 4.5):
        ctl.mark([cf.at(x, sy - 3), cf.at(x, sy + 3)], (0, 0, 1), "fine")
    out.append(ctl)
    for dy in (-9, 7):                                                                        # carry handles on the lid
        out.append(box(sx - 4, sy + dy, oz + 30, sx + 4, sy + dy + 2, oz + 33))
    pump = rod((sx + 8, sy - 6, oz + 31), (sx + 8, sy - 6, oz + 34), 1.6, 8)                  # intake port
    out.append(pump)
    # intake hose from the port, over the rim, down the shaft
    wires.append(Wire([(sx + 8, sy - 6, oz + 34), (sx + 14, sy - 6, oz + 36), (ox - 16, oy - 2, oz + 14), (ox - 10, oy - 1, oz + 3), (ox - 7, oy, oz - 1), (ox - 6, oy, oz - 9)], "crease"))


def sensor_pole(o, out):
    """A street-pole environmental sensor with a louvred radiation shield: urban sensing."""
    ox, oy, oz = o
    out.append(box(ox - 5, oy - 5, oz, ox + 5, oy + 5, oz + 2))                               # base plate
    out.append(cyl(ox, oy, oz + 2, 1.8, 76, 10))                                             # pole
    out.append(cyl(ox, oy, oz + 78, 2.4, 1.5, 10))                                           # cap
    arm = box(ox - 1, oy, oz + 64, ox + 1, oy + 18, oz + 66)                                 # arm toward the viewer
    out.append(arm)
    # stacked louvre plates
    cx, cy = ox, oy + 20
    out.append(cyl(cx, cy, oz + 67, 7, 1.2, 18))
    for k in range(6):
        out.append(cyl(cx, cy, oz + 60 - k * 3.2, 7 - k * 0.15, 1, 18))
    out.append(cyl(cx, cy, oz + 42, 2.2, 1.2 + 59 - 42 - 2.4, 10))                           # center stem
    # electronics box and a small solar panel on the pole
    out.append(box(ox + 1.8, oy - 5, oz + 30, ox + 7, oy + 5, oz + 42))
    pv = Frame((ox - 2, oy - 12, oz + 72), (0, 1, 0), unit((-1, 0, 0.8)), unit((0.8, 0, 1)))
    s = prism(rect(0, 0, 24, 14), 1, pv)
    out.append(s)


# --- right: outputs -----------------------------------------------------------------

def curtain(s, x0, y0, x1, y1, z0, z1, bay=6, floor=4, lobby=0):
    """Mullions and floor lines on the two visible faces (+x and +y) of a block."""
    for y in frange(y0 + bay, y1, bay):
        s.mark([(x1, y, z0), (x1, y, z1)], (1, 0, 0), "fine")
    for x in frange(x0 + bay, x1, bay):
        s.mark([(x, y1, z0), (x, y1, z1)], (0, 1, 0), "fine")
    for z in frange(z0 + (lobby or floor), z1 - 0.5, floor):
        s.mark([(x1, y0, z), (x1, y1, z)], (1, 0, 0), "fine")
        s.mark([(x0, y1, z), (x1, y1, z)], (0, 1, 0), "fine")


def frange(a, b, step):
    out = []
    while a < b - 1e-6:
        out.append(a); a += step
    return out


def offices(out, wires, o):
    """A small office cluster on a plaza: a tower with a setback and crown, and two lower blocks."""
    ox, oy, oz = o
    plaza = box(ox, oy, oz, ox + 150, oy + 118, oz + 2)
    pt = GROUND.moved(0, 0, oz + 2)
    for x in frange(ox + 10, ox + 150, 10):
        plaza.mark([pt.at(x, oy + 100), pt.at(x, oy + 116)], (0, 0, 1), "fine")
    plaza.mark([pt.at(ox + 2, oy + 98), pt.at(ox + 148, oy + 98)], (0, 0, 1), "mark")
    out.append(plaza)
    z = oz + 2
    # tower: shaft, setback, mechanical crown and mast
    tx, ty = ox + 70, oy + 6
    shaft = box(tx, ty, z, tx + 44, ty + 44, z + 130)
    curtain(shaft, tx, ty, tx + 44, ty + 44, z, z + 130, bay=7.3, floor=6.5, lobby=12)
    out.append(shaft)
    up = box(tx + 5, ty + 5, z + 130, tx + 39, ty + 39, z + 168)
    curtain(up, tx + 5, ty + 5, tx + 39, ty + 39, z + 130, z + 168, bay=6.8, floor=6.5)
    out.append(up)
    crown = box(tx + 10, ty + 10, z + 168, tx + 34, ty + 34, z + 178)
    for k in frange(z + 170, z + 177, 2):                                                     # louvred screen
        crown.mark([(tx + 34, ty + 10, k), (tx + 34, ty + 34, k)], (1, 0, 0), "fine")
        crown.mark([(tx + 10, ty + 34, k), (tx + 34, ty + 34, k)], (0, 1, 0), "fine")
    out.append(crown)
    out.append(rod((tx + 22, ty + 22, z + 178), (tx + 22, ty + 22, z + 198), 0.9, 6))
    out.append(box(tx + 14, ty + 44, z + 12, tx + 30, ty + 52, z + 13.5))                    # entrance canopy
    for x in (tx + 15.5, tx + 28.5):
        out.append(box(x - 0.5, ty + 50.5, z, x + 0.5, ty + 51.5, z + 12))
    # mid-rise block, left
    bx, by = ox + 8, oy + 40
    b1 = box(bx, by, z, bx + 50, by + 40, z + 84)
    curtain(b1, bx, by, bx + 50, by + 40, z, z + 84, bay=6.25, floor=6, lobby=10)
    out.append(b1)
    b2 = box(bx, by, z + 84, bx + 34, by + 40, z + 112)
    curtain(b2, bx, by, bx + 34, by + 40, z + 84, z + 112, bay=6.8, floor=6)
    out.append(b2)
    out.append(box(bx + 6, by + 8, z + 112, bx + 24, by + 26, z + 119))                        # rooftop plant
    out.append(box(bx + 38, by + 6, z + 84, bx + 48, by + 16, z + 89))
    out.append(box(bx + 14, by + 40, z + 9, bx + 34, by + 46, z + 10.5))                     # canopy
    # low block, front right, banded windows
    cx, cy = ox + 120, oy + 56
    b3 = box(cx, cy, z, cx + 28, cy + 40, z + 56)
    for k in frange(z + 8, z + 55, 8):
        for d in (0, 3.2):
            b3.mark([(cx + 28, cy, k + d), (cx + 28, cy + 40, k + d)], (1, 0, 0), "fine")
            b3.mark([(cx, cy + 40, k + d), (cx + 28, cy + 40, k + d)], (0, 1, 0), "fine")
    for y in frange(cy + 6.6, cy + 40, 6.6):
        for k in frange(z + 8, z + 55, 8):
            b3.mark([(cx + 28, y, k + 3.2), (cx + 28, y, k + 8)], (1, 0, 0), "fine")
    out.append(b3)
    for x in (cx + 6, cx + 16):
        out.append(box(x, cy + 10, z + 56, x + 7, cy + 18, z + 60))
    # where each floor of the stack is wired in: the +y face of each building
    return {"tower": (tx + 30, ty + 44), "mid": (bx + 26, by + 40), "low": (cx + 14, cy + 40)}


# --- scene ----------------------------------------------------------------------------

def designx():
    solids, wires = [], []
    plinth(solids)
    plates = floors(solids)
    for x, y in ((20, 10), (130, 10), (130, 54), (20, 54)):
        wires.append(Wire([(x, y, 12), (x, y, 160)], "fine", dash="2 2.5"))
    # the world, in front on the left, wired to the site model
    sensor_pole((-130, 10, 0), solids)
    total_station((-20, 175, 0), solids)
    sampler((20, 270, 0), solids, wires)
    wires.append(Wire([(-130, 10, 0), (-130, 85, 0), (15, 85, 0), (15, PW, 0)], ends=[(-130, 10, 0), (15, PW, 0)]))
    wires.append(Wire([(-20, 175, 0), (60, 175, 0), (60, PW, 0)], ends=[(-20, 175, 0), (60, PW, 0)]))
    wires.append(Wire([(-18, 290, 0), (105, 290, 0), (105, PW, 0)], ends=[(-18, 290, 0), (105, PW, 0)]))
    # the city the building joins, on the right, each floor wired to a building at its height
    faces = offices(solids, wires, (170, -170, 0))
    for (s_, f, lz), key, ly in zip(reversed(plates), ("tower", "mid", "low"), (14, 30, 46)):
        x, y = faces[key]
        zz = lz + 1.5
        wires.append(Wire([(130, ly, zz), (x, ly, zz), (x, y, zz)], ends=[(130, ly, zz), (x, y, zz)]))
    return render("designx", solids, wires)


if __name__ == "__main__":
    svg = designx()
    assert "<text" not in svg
    out = os.path.join(os.path.dirname(__file__), "..", "_includes", "art", "designx.svg")
    open(out, "w").write(svg)
    print(len(svg), "bytes")
