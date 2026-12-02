"""ISeeChange: a phone whose report explodes into the post, the neighbourhood journal and the flood map,
wired to the street-level conditions people record (a flooded curb inlet, a rain gauge, a tide staff).

    python3 -I _tools/iso_iseechange.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from iso import *

OUT = os.path.join(os.path.dirname(__file__), "..", "_includes", "art", "iseechange.svg")
UP = (0, 0, 1)


def loft(cx, cy, z0, r0, z1, r1, n=20, frame=GROUND):
    """A frustum (convex) between two circles."""
    verts = [frame.at(cx + r0 * math.cos(2 * math.pi * k / n), cy + r0 * math.sin(2 * math.pi * k / n), z0) for k in range(n)]
    verts += [frame.at(cx + r1 * math.cos(2 * math.pi * k / n), cy + r1 * math.sin(2 * math.pi * k / n), z1) for k in range(n)]
    faces = [list(range(n)), list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    return Solid(verts, faces, 40)


def cyl(cx, cy, z0, r, h, n=20):
    return prism(circle(cx, cy, r, n), h, GROUND.moved(0, 0, z0), crease=40)


def ring_mark(s, cx, cy, z, r, kind="mark", n=24):
    """A line around a vertical cylinder; each piece shows only while its side faces the viewer."""
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        am = (a0 + a1) / 2
        s.mark([(cx + r * math.cos(a0), cy + r * math.sin(a0), z), (cx + r * math.cos(a1), cy + r * math.sin(a1), z)],
               (math.cos(am), math.sin(am), 0), kind)


def ellipse_wire(cx, cy, z, r, kind="fine", n=28, dash=None):
    return Wire([(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n), z) for k in range(n + 1)], kind, dash)


# --- the world: what people go out and record --------------------------------------------

def curb_inlet(o, wires):
    """A street corner in a flood: sidewalk and curb, a curb inlet with its grate, water standing
    in the gutter with a stain line on the curb, and a fire hydrant for scale."""
    ox, oy, oz = o
    L, SW, RW = 104, 26, 42
    out = []
    RH, SH = 5, 11
    side = box(ox, oy - SW, oz, ox + L, oy, oz + SH)         # sidewalk, curb face at y = oy looks at us
    road = box(ox, oy, oz, ox + L, oy + RW, oz + RH)
    # sidewalk joints
    for x in (26, 52, 78):
        side.mark([(ox + x, oy - SW, oz + SH), (ox + x, oy, oz + SH)], UP, "fine")
    side.mark([(ox, oy - 2.5, oz + SH), (ox + L, oy - 2.5, oz + SH)], UP, "fine")        # curb top edge
    # curb inlet opening and its throat bars, on the curb face
    f = Frame((ox, oy, oz), (1, 0, 0), (0, 0, 1), (0, 1, 0))
    side.mark([f.at(*p) for p in rect(46, RH + 0.8, 72, RH + 4.6)], (0, 1, 0), "mark", True)
    for x in range(50, 72, 4):
        side.mark([f.at(x, RH + 0.8), f.at(x, RH + 4.6)], (0, 1, 0), "fine")
    # flood stain on the curb face
    side.mark([f.at(2, RH + 3.2), f.at(45, RH + 3.2)], (0, 1, 0), "mark")
    side.mark([f.at(73, RH + 3.2), f.at(102, RH + 3.2)], (0, 1, 0), "mark")
    # grate in the gutter, bars running with the flow
    top = GROUND.moved(ox, oy, oz + RH)
    road.mark([top.at(*p) for p in rect(48, 2, 70, 11)], UP, "mark", True)
    for x in range(51, 70, 3):
        road.mark([top.at(x, 2.8), top.at(x, 10.2)], UP, "fine")
    # standing water: a ragged edge well out into the lane
    edge = [(2, 0), (5, 10), (14, 17), (26, 18), (36, 25), (50, 29), (64, 27), (76, 31), (88, 24), (97, 15), (102, 0)]
    road.mark([top.at(*p) for p in edge], UP, "mark")
    # ripples closing in on the inlet
    for r in (9, 14, 19):
        arc = [(59 + r * math.cos(t), 6.5 + r * 0.6 * math.sin(t)) for t in [math.pi * k / 14 for k in range(1, 14)]]
        road.mark([top.at(*p) for p in arc], UP, "fine")
    # wavelets across the surface
    for a, b, l in ((10, 6, 14), (22, 12, 12), (30, 4, 10), (80, 8, 14), (78, 18, 10), (88, 4, 8), (40, 18, 10), (66, 22, 8)):
        road.mark([top.at(a + t, b + 0.9 * math.sin(t * 1.3)) for t in [k * 0.7 for k in range(int(l / 0.7) + 1)]], UP, "fine")
    # the gutter pan joint, submerged: broken where water covers it
    for x in range(6, 98, 5):
        if 46 < x < 72:
            continue
        road.mark([top.at(x, 14), top.at(x + 2.5, 14)], UP, "fine")
    # lane line beyond the water
    road.mark([top.at(10, 36), top.at(40, 36)], UP, "mark")
    road.mark([top.at(60, 36), top.at(90, 36)], UP, "mark")
    out += [side, road]
    # fire hydrant on the sidewalk
    hx, hy, hz = ox + 20, oy - 12, oz + SH
    out.append(cyl(hx, hy, hz, 5, 1.6, 8))
    barrel = cyl(hx, hy, hz + 1.6, 3.6, 15)
    ring_mark(barrel, hx, hy, hz + 11, 3.6, "fine")
    out.append(barrel)
    out.append(cyl(hx, hy, hz + 16.6, 4.4, 1.6))                              # bonnet flange
    out.append(loft(hx, hy, hz + 18.2, 3.8, hz + 22, 1.6))                    # bonnet dome
    out.append(prism(circle(hx, hy, 1.2, 5), 1.6, GROUND.moved(0, 0, hz + 22)))  # operating nut
    pump = Frame((hx, hy + 3, hz + 11.5), (1, 0, 0), (0, 0, 1), (0, 1, 0))    # steamer nozzle toward the street
    out.append(prism(circle(0, 0, 2.2, 14), 3.2, pump, 40))
    out.append(prism(circle(0, 0, 2.6, 6), 1.4, pump.moved(0, 0, 3.2)))
    hose = Frame((hx + 3, hy, hz + 12), (0, 1, 0), (0, 0, 1), (1, 0, 0))     # hose nozzle along the curb
    out.append(prism(circle(0, 0, 1.4, 12), 2.6, hose, 40))
    out.append(prism(circle(0, 0, 1.8, 6), 1.2, hose.moved(0, 0, 2.6)))
    return out


def rain_gauge(o, K=1.35):
    """A manual rain gauge: funnel on top of a clear overflow cylinder with the graduated measuring
    tube inside, held off a wooden post by an aluminium bracket with two band clamps."""
    ox, oy, oz = o
    out = []
    out.append(box(ox - 2.5 * K, oy - 2.5 * K, oz, ox + 2.5 * K, oy + 2.5 * K, oz + 56 * K))      # post
    out.append(box(ox - 3.2 * K, oy - 3.2 * K, oz + 56 * K, ox + 3.2 * K, oy + 3.2 * K, oz + 57.2 * K))  # post cap
    gx, gy, R = ox, oy + 12 * K, 6 * K
    # bracket: a plate screwed to the post face, two arms out to the band clamps
    plate = box(ox - 2 * K, oy + 2.5 * K, oz + 22 * K, ox + 2 * K, oy + 3.1 * K, oz + 52 * K)
    for z in (24.5, 49.5):
        plate.mark([(ox + q[0], oy + 3.1 * K, oz + z * K + q[1]) for q in circle(0, 0, 0.5 * K, 6)], (0, 1, 0), "fine", True)
    out.append(plate)
    for z in (28, 44):
        out.append(box(ox - 1 * K, oy + 3.1 * K, oz + z * K, ox + 1 * K, gy - R, oz + (z + 2.5) * K))
        out.append(cyl(gx, gy, oz + (z - 0.5) * K, R + 0.5 * K, 3.5 * K))
    outer = cyl(gx, gy, oz + 16 * K, R, 40 * K)
    # the inner measuring tube seen through the clear overflow cylinder: walls, graduations, water
    c = (gx + R * 0.7071, gy + R * 0.7071)
    for dx in (-2.4 * K, 2.4 * K):
        outer.mark([(c[0] + dx * 0.7071, c[1] - dx * 0.7071, oz + 18 * K), (c[0] + dx * 0.7071, c[1] - dx * 0.7071, oz + 56 * K)], (1, 1, 0), "mark")
    for k in range(17):
        z = oz + (21 + k * 2) * K
        w = (2.0 if k % 5 == 0 else 1.0) * K
        outer.mark([(c[0] - w * 0.7071, c[1] + w * 0.7071, z), (c[0] + 0.2, c[1] - 0.2, z)], (1, 1, 0), "mark" if k % 5 == 0 else "fine")
    hw = 2.4 * K * 0.7071
    for dz in (0, 0.8):
        outer.mark([(c[0] - hw, c[1] + hw, oz + (33 + dz) * K), (c[0] + hw, c[1] - hw, oz + (33 + dz) * K)], (1, 1, 0), "mark")
    out.append(outer)
    # funnel: a sleeve over the cylinder, flaring to a knife rim; looking in you see the far wall and the throat
    out.append(cyl(gx, gy, oz + 56 * K, R + 0.5 * K, 2.5 * K))
    fz = oz + 58.5 * K
    fun = loft(gx, gy, fz, R + 0.5 * K, fz + 4 * K, R + 2 * K, 24)
    tf = GROUND.moved(0, 0, fz + 4 * K)
    fun.mark([tf.at(*p) for p in circle(gx, gy, R + 1.4 * K, 24)], UP, "mark", True)
    fun.mark([tf.at(*p) for p in circle(gx, gy, 1.3 * K, 10)], UP, "mark", True)
    for ang in (200, 225, 250):
        t = math.radians(ang)
        fun.mark([tf.at(gx + 1.5 * K * math.cos(t), gy + 1.5 * K * math.sin(t)), tf.at(gx + (R + 1.2 * K) * math.cos(t), gy + (R + 1.2 * K) * math.sin(t))], UP, "fine")
    out.append(fun)
    return out


def tide_staff(o, wires):
    """A sheet-pile seawall with a staff gauge bolted to its face, water standing against it,
    and a mooring piling out front. o is the bottom of the wall's water face at its left end."""
    ox, oy, oz = o
    out = []
    L, H, WL = 92, 44, oz + 15
    wall = box(ox, oy - 10, oz, ox + L, oy, oz + H)
    f = Frame((ox, oy, oz), (1, 0, 0), (0, 0, 1), (0, 1, 0))
    n = (0, 1, 0)
    for x in range(6, L, 6):          # corrugations of the sheet piling
        wall.mark([f.at(x, 0), f.at(x, H)], n, "fine")
    wall.mark([f.at(*p) for p in [(0, WL - oz)] + [(x, WL - oz + (0.8 if (x // 6) % 2 else -0.8)) for x in range(3, L, 6)] + [(L, WL - oz)]], n, "mark")
    wall.mark([f.at(0, WL - oz + 12), f.at(L, WL - oz + 12)], n, "fine")      # high-water stain
    out.append(wall)
    cap = box(ox - 2, oy - 12, oz + H, ox + L + 2, oy + 2, oz + H + 4)        # concrete cap
    out.append(cap)
    # mooring cleat on the cap
    out.append(box(ox + 54, oy - 6, oz + H + 4, ox + 58, oy - 4, oz + H + 7))
    out.append(box(ox + 50, oy - 6.5, oz + H + 7, ox + 62, oy - 3.5, oz + H + 9))
    # staff gauge plate on the face
    plate = Frame((ox + 18, oy + 0.2, oz + 2), (1, 0, 0), (0, 0, 1), (0, 1, 0))
    st = prism(rect(0, 0, 11, 40), 1, plate)
    face = plate.moved(0, 0, 1)
    for k in range(19):
        z = 1.5 + k * 2
        if k % 5 == 0:   # the E blocks of a staff gauge
            st.mark([face.at(*p) for p in rect(1.2, z, 6.5, z + 1)], n, "mark", True)
        else:
            st.mark([face.at(1.2, z), face.at(3.8, z)], n, "fine")
    st.mark([face.at(1.2, 1), face.at(1.2, 39)], n, "fine")
    for z in (5, 35):
        st.mark([face.at(*p) for p in circle(9, z, 0.7, 6)], n, "fine", True)   # bolts
    out.append(st)
    # mooring piling standing in the water
    px, py, R = ox + 76, oy + 18, 5
    pile = cyl(px, py, oz, R, H + 10, 16)
    ring_mark(pile, px, py, WL, R, "mark", 16)
    ring_mark(pile, px, py, WL + 12, R, "fine", 16)
    tf = GROUND.moved(0, 0, oz + H + 10)
    pile.mark([tf.at(*q) for q in circle(px, py, R * 0.55, 10)], UP, "fine", True)
    out.append(pile)
    wires.append(ellipse_wire(px, py, WL, R + 5, "fine"))
    return out


# --- scene -------------------------------------------------------------------------------

def iseechange():
    solids, wires = [], []
    PL, PW = 150, 72
    solids += phone((0, 0, 0))
    layers = []
    for z in (48, 92, 136):
        s, f = sheet((4, 4, z), PL - 8, PW - 8)
        layers.append((s, f))
        solids.append(s)
    # layer 1: the post, a photo of the flooded street with a note and tags
    s, f = layers[0]
    s.mark([f.at(*p) for p in rect(10, 8, 66, 56)], UP, "mark", True)
    s.mark([f.at(*p) for p in [(30, 8), (44, 56)]], UP, "fine")                         # curb in the photo
    s.mark([f.at(*p) for p in [(40, 8), (42, 18), (46, 26), (48, 38), (52, 46), (54, 56)]], UP, "fine")   # waterline
    for a, b in ((52, 14), (58, 24), (60, 40)):
        s.mark([f.at(a, b), f.at(a, b + 8)], UP, "fine")
    s.mark([f.at(76, 8), f.at(76, 44)], UP, "crease")
    for k in range(5):
        x = 84 + k * 6
        s.mark([f.at(x, 8), f.at(x, 56 - (20 if k == 4 else 0))], UP, "fine")
    for k in range(3):
        s.mark([f.at(*p) for p in rrect(118, 8 + k * 16, 126, 20 + k * 16, 3, 3)], UP, "mark", True)
    # layer 2: the journal, the neighbourhood's posts in order along a spine
    s, f = layers[1]
    s.mark([f.at(8, 12), f.at(134, 12)], UP, "mark")
    for k in range(4):
        x = 14 + k * 32
        s.mark([f.at(*p) for p in circle(x, 12, 2.4, 10)], UP, "mark", True)
        s.mark([f.at(*p) for p in rrect(x - 7, 18, x + 17, 58, 3, 3)], UP, "fine", True)
        s.mark([f.at(*p) for p in rect(x - 4, 21, x + 12, 34)], UP, "mark", True)
        s.mark([f.at(x - 4, 39), f.at(x - 4, 54)], UP, "fine")
        s.mark([f.at(x + 1, 39), f.at(x + 1, 50)], UP, "fine")
        s.mark([f.at(x + 6, 39), f.at(x + 6, 47 - (6 if k % 2 else 0))], UP, "fine")
    # layer 3: the map, blocks and a drainage canal, with reports clustered where water stands
    s, f = layers[2]
    blocks = [(8, 8, 36, 26), (8, 32, 36, 56), (42, 8, 70, 26), (42, 32, 70, 56), (76, 8, 104, 26), (76, 32, 104, 56)]
    for b in blocks:
        s.mark([f.at(*p) for p in rrect(*b, 2, 2)], UP, "fine", True)
    for a in (112, 122):    # drainage canal
        s.mark([f.at(a, 8), f.at(a, 56)], UP, "mark")
    s.mark([f.at(*p) for p in rect(110, 27, 124, 31)], UP, "fine", True)   # bridge
    s.mark([f.at(*p) for p in rrect(128, 8, 136, 56, 2, 2)], UP, "fine", True)
    for a, b in ((48, 28), (55, 30), (52, 22), (62, 29), (58, 36), (66, 40), (72, 28), (80, 30), (24, 46)):
        s.mark([f.at(*p) for p in circle(a, b, 1.8, 8)], UP, "mark", True)
    s.mark([f.at(*p) for p in rrect(43, 18, 86, 44, 10, 4)], UP, "fine", True)
    # explode guides
    for x, y in ((4, 4), (PL - 4, 4), (PL - 4, PW - 4), (4, PW - 4)):
        wires.append(Wire([(x, y, 7.5), (x, y, 160)], "fine", dash="2 2.5"))
    # the world, off to the right, wired back to the phone
    # the rain gauge reads into the journal: wired at the post layer's height
    G, K = (175, -100), 1.35
    solids += rain_gauge((G[0], G[1], 0))
    gz, gy = 48 + 1.2, G[1] + 12 * K + 6 * K
    wires.append(Wire([(PL - 4, 30, gz), (G[0], 30, gz), (G[0], gy, gz)], ends=[(PL - 4, 30, gz), (G[0], gy, gz)]))
    # street flooding and the seawall, wired to the phone on the ground
    solids += curb_inlet((80, -300, 0), wires)
    solids += tide_staff((284, -110, 0), wires)
    wires.append(Wire([(200, -258, 0), (200, 16, 0), (150, 16, 0)], ends=[(200, -258, 0), (150, 16, 0)]))
    wires.append(Wire([(296, -110, 0), (296, 56, 0), (150, 56, 0)], ends=[(296, -110, 0), (150, 56, 0)]))
    return render("iseechange", solids, wires)


if __name__ == "__main__":
    svg = iseechange()
    assert "<text" not in svg
    open(OUT, "w").write(svg)
    print(len(svg), "bytes")
