"""Mass.gov / Mayflower: a phone exploded into the design system's layers (the assembled page,
its components, its tokens), wired on the left to the places it serves (the State House, an RMV
service counter, a paper form) and on the right to component tiles.

    python3 -I _tools/iso_massgov.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from iso import *

UP = (0, 0, 1)


def revolve(cx, cy, z0, profile, n=24, crease=20.0):
    """A convex solid of revolution; profile is [(r, dz)] from bottom to top."""
    verts = []
    for r, dz in profile:
        verts += [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n), z0 + dz) for k in range(n)]
    m = len(profile)
    faces = [list(range(n)), list(range((m - 1) * n, m * n))]
    for j in range(m - 1):
        a, b = j * n, (j + 1) * n
        faces += [[a + i, a + (i + 1) % n, b + (i + 1) % n, b + i] for i in range(n)]
    return Solid(verts, faces, crease)


def cyl(cx, cy, z0, r, h, n=12):
    return prism(circle(cx, cy, r, n), h, GROUND.moved(0, 0, z0), crease=40)


# --- the world ------------------------------------------------------------------------

def state_house(o):
    """Bulfinch's State House: brick block, arcaded base, colonnade and pediment, drum, gilded dome, lantern."""
    ox, oy, oz = o
    L, D, H = 110, 52, 36
    cx = ox + L / 2
    out = []
    block = box(ox, oy, oz, ox + L, oy + D, oz + H)
    # windows: three storeys on the facade (+y), skipping the portico bay, and on the side (+x)
    for zr, wh in ((4, 7), (15, 9), (28, 5)):
        for x in list(range(6, 32, 8)) + list(range(L - 30, L - 4, 8)):
            block.mark([(ox + x + a, oy + D, oz + zr + b) for a, b in rect(0, 0, 3.6, wh)], (0, 1, 0), "mark", True)
        for y in range(6, int(D) - 4, 8):
            block.mark([(ox + L, oy + y + a, oz + zr + b) for a, b in rect(0, 0, 3.6, wh)], (1, 0, 0), "mark", True)
    for z in (12.5, 25.5):   # belt courses
        block.mark([(ox, oy + D, oz + z), (ox + L, oy + D, oz + z)], (0, 1, 0), "fine")
        block.mark([(ox + L, oy, oz + z), (ox + L, oy + D, oz + z)], (1, 0, 0), "fine")
    out.append(block)
    out.append(box(ox - 1, oy - 1, oz + H, ox + L + 1, oy + D + 1, oz + H + 1.5))     # cornice
    bal = box(ox + 2, oy + 2, oz + H + 1.5, ox + L - 2, oy + D - 2, oz + H + 4.5)      # balustrade
    for x in range(6, L - 3, 3):
        bal.mark([(ox + x, oy + D - 2, oz + H + 2), (ox + x, oy + D - 2, oz + H + 4)], (0, 1, 0), "fine")
    for y in range(5, D - 3, 3):
        bal.mark([(ox + L - 2, oy + y, oz + H + 2), (ox + L - 2, oy + y, oz + H + 4)], (1, 0, 0), "fine")
    out.append(bal)
    # portico: an arcade at the ground, a colonnade above it, entablature and pediment
    px0, px1, py = cx - 26, cx + 26, oy + D + 12
    arcade = box(px0, oy + D, oz, px1, py, oz + 12)
    for k in range(7):
        a = px0 + 3 + k * 6.75
        arch = [(a, 0), (a, 6)] + [(a + 2.4 - 2.4 * math.cos(math.pi * t / 6), 6 + 2.4 * math.sin(math.pi * t / 6)) for t in range(1, 7)] + [(a + 4.8, 0)]
        arcade.mark([(x, py, oz + z) for x, z in arch], (0, 1, 0), "mark")
    out.append(arcade)
    deck = oz + 12
    out.append(box(px0, oy + D, deck, px1, py, deck + 1.2))
    cols = [px0 + 2.5, px0 + 6.5] + [px0 + 13 + k * 6.5 for k in range(5)] + [px1 - 6.5, px1 - 2.5]
    for x in cols:
        out.append(cyl(x, py - 2.5, deck + 1.2, 1.4, 21.8))
    ent = box(px0 - 0.5, oy + D, deck + 23, px1 + 0.5, py + 0.5, deck + 26.5)
    out.append(ent)
    ped = prism([(0, 0), (px1 - px0 + 1, 0), ((px1 - px0 + 1) / 2, 11)], 16.5,
                Frame((px0 - 0.5, oy + D - 4, deck + 26.5), (1, 0, 0), (0, 0, 1), (0, 1, 0)))
    pe = py + 0.5   # oculus in the tympanum
    ped.mark([(cx + 2.6 * math.cos(t), pe, deck + 31 + 2.6 * math.sin(t)) for t in [2 * math.pi * k / 16 for k in range(17)]], (0, 1, 0), "fine")
    out.append(ped)
    # drum, dome, lantern, pine cone
    dcy = oy + D * 0.45
    zd = oz + H + 4.5
    drum = cyl(cx, dcy, zd, 19, 7, 24)
    for k in range(24):
        t = 2 * math.pi * (k + 0.5) / 24
        drum.mark([(cx + 19 * math.cos(t), dcy + 19 * math.sin(t), zd + 1.5), (cx + 19 * math.cos(t), dcy + 19 * math.sin(t), zd + 5.5)],
                  (math.cos(t), math.sin(t), 0), "fine")
    out.append(drum)
    zb = zd + 7
    prof = [(18, 0)] + [(18 * math.cos(math.radians(a)), 19 * math.sin(math.radians(a))) for a in range(12, 80, 11)] + [(4.2, 18.6)]
    dome = revolve(cx, dcy, zb, prof)
    for a in (30, 55):   # gilded seams
        r, z = 18 * math.cos(math.radians(a)), 19 * math.sin(math.radians(a))
        ring = [(cx + r * math.cos(t), dcy + r * math.sin(t), zb + z) for t in [2 * math.pi * k / 48 for k in range(49)]]
        for p, q in zip(ring, ring[1:]):
            dome.mark([p, q], unit(sub(p, (cx, dcy, zb))), "fine")
    out.append(dome)
    zl = zb + 18.6
    lan = cyl(cx, dcy, zl, 3.4, 7, 16)
    for k in range(8):
        t = 2 * math.pi * (k + 0.5) / 8
        lan.mark([(cx + 3.4 * math.cos(t), dcy + 3.4 * math.sin(t), zl + 1), (cx + 3.4 * math.cos(t), dcy + 3.4 * math.sin(t), zl + 6)],
                 (math.cos(t), math.sin(t), 0), "mark")
    out.append(lan)
    out.append(revolve(cx, dcy, zl + 7, [(4.2, 0), (4.2, 0.8), (3.4, 2.2), (1.6, 3.6), (0.6, 4)], 16))
    out.append(revolve(cx, dcy, zl + 11, [(0.9, 0), (1.3, 1.2), (0.9, 2.8), (0.2, 3.8)], 10))
    return out, (cx, oy + D * 0.5, oz)


def rmv_counter(o, wires):
    """A service counter: stations behind glass, a now-serving display, queue stanchions, a ticket kiosk."""
    ox, oy, oz = o
    L, D, H = 96, 14, 24
    out = []
    front = box(ox, oy, oz, ox + L, oy + D, oz + H)
    for k in range(1, 3):    # station divisions on the front
        front.mark([(ox + k * L / 3, oy + D, oz), (ox + k * L / 3, oy + D, oz + H)], (0, 1, 0), "fine")
    front.mark([(ox, oy + D, oz + 3), (ox + L, oy + D, oz + 3)], (0, 1, 0), "fine")   # kick plate
    out.append(front)
    out.append(box(ox - 1, oy - 1, oz + H, ox + L + 1, oy + D + 2, oz + H + 1.5))     # counter top
    zt = oz + H + 1.5
    # glass: a screen along the front with a pass-through slot, side fins between stations
    for k in range(3):
        x0, x1 = ox + k * L / 3 + 1, ox + (k + 1) * L / 3 - 1
        g = box(x0, oy + 5, zt + 4, x1, oy + 5.6, zt + 13)
        out.append(g)
        out.append(box(x0, oy + 5, zt, x0 + 1, oy + 5.6, zt + 4))
        out.append(box(x1 - 1, oy + 5, zt, x1, oy + 5.6, zt + 4))
        g.mark([(x1 - 8, oy + 5.6, zt + 8), (x1 - 4, oy + 5.6, zt + 12)], (0, 1, 0), "fine")   # glare
        g.mark([(x1 - 9, oy + 5.6, zt + 6), (x1 - 4.5, oy + 5.6, zt + 10.5)], (0, 1, 0), "fine")
        # monitor behind the glass, back to us, and a card reader on the ledge
        mx = (x0 + x1) / 2
        mon = box(mx - 7, oy + 0.6, zt + 12, mx + 7, oy + 1.8, zt + 22)
        mon.mark([(mx - 6, oy + 0.6, zt + 13), (mx + 6, oy + 0.6, zt + 13)], (0, -1, 0), "fine")
        out.append(mon)
        out.append(box(mx - 1.2, oy - 1, zt + 0.8, mx + 1.2, oy + 0.6, zt + 12))
        out.append(box(mx - 4, oy - 2, zt, mx + 4, oy + 1.5, zt + 0.8))
        pad = box(mx + 3, oy + 8, zt, mx + 9, oy + 12, zt + 1.2)
        pad.mark([(mx + 4, oy + 9, zt + 1.2), (mx + 8, oy + 9, zt + 1.2), (mx + 8, oy + 11, zt + 1.2), (mx + 4, oy + 11, zt + 1.2)], UP, "fine", True)
        out.append(pad)
    for k in range(4):
        x = ox + k * L / 3
        x = min(max(x, ox + 0.3), ox + L - 0.9)
        out.append(box(x, oy - 6, zt, x + 0.6, oy + 5, zt + 13))
    # now-serving display on a post at the near end
    px, py = ox + L + 8, oy + 2
    out.append(cyl(px, py, oz, 1.2, 52, 10))
    out.append(prism(circle(px, py, 5, 14), 1.5, GROUND.moved(0, 0, oz), crease=40))
    disp = box(px - 16, py + 1.2, oz + 50, px + 16, py + 4, oz + 66)
    disp.mark([(px + x, py + 4, oz + z) for x, z in rect(-14, 52, 14, 64)], (0, 1, 0), "mark", True)
    for x0 in (-11, 1):
        disp.mark([(px + x0 + a, py + 4, oz + z) for a, z in rect(0, 55, 10, 61)], (0, 1, 0), "crease", True)
    out.append(disp)
    # ticket kiosk: pedestal with a slanted screen and a ticket slot
    kx, ky = ox + 72, oy + 34
    out.append(box(kx - 2, ky - 1, oz, kx + 14, ky + 15, oz + 1.5))
    ped = box(kx + 1, ky + 1, oz + 1.5, kx + 11, ky + 13, oz + 30)
    ped.mark([(kx + 11, ky + 4 + a, oz + 24 + b) for a, b in rect(0, 0, 6, 1.4)], (1, 0, 0), "mark", True)
    out.append(ped)
    head = prism([(0, 0), (14, 0), (14, 7), (0, 12)], 14, Frame((kx - 1, ky, oz + 30), (1, 0, 0), (0, 0, 1), (0, 1, 0)))
    n = unit((5, 0, 14))
    head.mark([(kx + 0.5 + t * 11, ky + 2 + u, oz + 41.4 - t * 4) for t, u in ((0, 0), (1, 0), (1, 10), (0, 10))], n, "mark", True)
    out.append(head)
    # queue: stanchions with belts, customer side
    posts = [(ox + 60, oy + 30), (ox + 36, oy + 30), (ox + 12, oy + 30), (ox + 12, oy + 50), (ox + 36, oy + 50)]
    for x, y in posts:
        out.append(prism(circle(x, y, 4, 14), 1.2, GROUND.moved(0, 0, oz), crease=40))
        out.append(cyl(x, y, oz + 1.2, 0.9, 20, 8))
        out.append(cyl(x, y, oz + 21.2, 1.4, 1.5, 10))
    for (a, b), (c, d) in zip(posts, posts[1:]):
        wires.append(Wire([(a, b, oz + 19), (c, d, oz + 19)], "crease"))
        wires.append(Wire([(a, b, oz + 17), (c, d, oz + 17)], "crease"))
    return out


def clipboard(o):
    """A service form on a clipboard, with a pen: checkboxes, fields, a signature line."""
    ox, oy, oz = o
    L, Wd = 66, 48       # long side along x, clip at the far end
    out = []
    board = prism(rrect(0, 0, L, Wd, 3, 3), 1.6, GROUND.moved(ox, oy, oz))
    out.append(board)
    z = oz + 1.6
    paper, f = sheet((ox + 6, oy + 4, z), L - 9, Wd - 8, R=0.01, t=0.5)
    paper.mark([f.at(6, 5), f.at(6, 24)], UP, "crease")
    for k, x in enumerate((13, 19, 25)):          # fields: label and a boxed input
        paper.mark([f.at(*p) for p in rect(x, 5, x + 3.8, 34)], UP, "fine", True)
    for k, x in enumerate((33, 38, 43)):          # checkboxes with labels
        paper.mark([f.at(*p) for p in rect(x, 5, x + 3, 8)], UP, "mark", True)
        paper.mark([f.at(x + 1.5, 11), f.at(x + 1.5, 30 - 6 * (k % 2))], UP, "fine")
    paper.mark([f.at(x + 0.5, 5.6), f.at(x + 2.6, 6.5), f.at(x + 0.4, 7.6)], UP, "fine")
    paper.mark([f.at(52, 5), f.at(52, 22)], UP, "mark")      # signature line
    paper.mark([f.at(*p) for p in [(50.5, 7), (48.5, 9), (51, 11), (48, 14), (50.6, 17)]], UP, "fine")
    paper.mark([f.at(52, 27), f.at(52, 36)], UP, "mark")      # date line
    out.append(paper)
    # spring clip at the far end
    out.append(box(ox + 1.5, oy + Wd / 2 - 10, z, ox + 10, oy + Wd / 2 + 10, z + 2.6))
    out.append(prism(rrect(0, 0, 6, 14, 2, 2), 1.4, GROUND.moved(ox + 4, oy + Wd / 2 - 7, z + 2.6)))
    # pen lying across the board
    pf = Frame((ox + 30, oy + Wd + 4, z + 1.6), unit((1, -0.35, 0)), unit((0.35, 1, 0)), UP)
    pen = prism(circle(0, 0, 1.6, 10), 34, Frame(pf.o, pf.v, pf.w, pf.u), crease=40)
    out.append(pen)
    tip = Frame(pf.at(34, 0, 0), pf.v, pf.w, pf.u)
    out.append(Solid([tip.at(*p, 0) for p in circle(0, 0, 1.6, 10)] + [tip.at(0, 0, 4)],
                     [list(range(10))] + [[i, (i + 1) % 10, 10] for i in range(10)], 40))
    out.append(prism(rect(-0.3, 1.2, 0.3, 3.2), 10, Frame(pf.at(4, 0, 0), pf.v, pf.w, pf.u)))
    return out


# --- the design system ------------------------------------------------------------------

BL, BW, BT, BY = 136, 200, 4, -110    # browser window: page depth (x), width (y), thickness, y offset


def arc(cx, cy, r, a0=0, a1=360, n=16):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def page_at(z):
    """Page coordinates (a down the page from the window top, x left to right) -> 3D at height z above the glass."""
    return lambda a, x: (a, BY + BW - x, BT + z)


def marker(s, z):
    at = page_at(z)
    return lambda pts, kind="mark", close=False: s.mark([at(a, x) for a, x in pts], UP, kind, close)


def browser():
    """A browser window lying flat: tab strip with traffic lights, toolbar with arrows and address bar, the page."""
    s = prism(rrect(0, 0, BL, BW, 6, 4), BT, GROUND.moved(0, BY, 0))
    s.mark([(6, BY + BW, BT / 2), (BL - 6, BY + BW, BT / 2)], (0, 1, 0), "fine")
    s.mark([(BL, BY + 6, BT / 2), (BL, BY + BW - 6, BT / 2)], (1, 0, 0), "fine")
    m = marker(s, 0)
    for x in (7, 12.5, 18):
        m(arc(5.5, x, 1.8), "mark")
    m([(11, 26), (3, 29), (3, 68), (11, 71)], "mark")                  # active tab
    m([(5.5, 33), (5.5, 56)], "fine")
    m([(4, 76), (4, 108)], "fine"); m([(4, 109), (10, 109)], "fine")  # a second tab
    m([(5.5, 114), (5.5, 118)], "fine"); m([(3.5, 116), (7.5, 116)], "fine")
    m([(11, 0.5), (11, BW - 0.5)], "crease")
    for x, d in ((7, -1), (14, 1)):                                    # back, forward
        m([(17, x + 2 * d), (17, x - 2 * d)], "mark"); m([(15, x), (17, x - 2 * d), (19, x)], "mark")
    m(arc(17, 22, 2.2, 40, 330, 10), "mark")                           # reload
    m(rrect(13.5, 30, 20.5, 184, 3.5, 3), "mark", True)                # address bar
    m(rrect(15.5, 34, 18.5, 37, 0.6, 1), "fine", True)
    m([(17, 41), (17, 90)], "fine")
    for a in (14.5, 17, 19.5):
        m([(a, 192), (a, 192.4)], "mark")
    m([(23, 0.5), (23, BW - 0.5)], "crease")
    # the page under the components
    m(arc(31.5, 11, 4), "mark"); m(arc(31.5, 11, 2.4), "fine")         # header: seal, then navigation
    for x in (120, 138, 156):
        m([(31.5, x), (31.5, x + 12)], "fine")
    m(rrect(28.5, 182, 34.5, 188, 1, 2), "fine", True)
    m(rect(39, 6, 74, 194), "fine", True)                              # banner
    m([(46, 12), (46, 96)], "crease"); m([(52, 12), (52, 78)], "fine")
    m(rect(80, 152, 132, 194), "fine", True)                           # a second card, left in place
    m(rect(83, 155, 103, 191), "fine", True)
    m([(110, 156), (110, 182)], "mark"); m([(115, 156), (115, 176)], "fine")
    m([(126, 156), (126, 170)], "fine")
    return s


def lifted(a0, x0, a1, x1, z, t, r, wires, slot):
    """A chunky piece lifted z above its slot in the page, with dashed guides down to the slot's corners."""
    at0, atz = page_at(0), page_at(z)
    poly = [(a, BY + BW - x) for a, x in rrect(a0, x0, a1, x1, r, 4)]
    s = prism(poly, t, GROUND.moved(0, 0, BT + z))
    s.lift = 3 if z >= 90 else 2 if z >= 50 else 1     # higher pieces rise further on hover
    for a, x in ((a0, x0), (a1, x1)):
        wires.append(Wire([at0(a, x), atz(a, x)], "fine", dash="2 2.5", ends=[at0(a, x)]))
    slot(rrect(a0, x0, a1, x1, r, 4), "fine", True)
    return s, marker(s, z + t)


def components(slot, wires):
    out = []
    # buttons in the banner: primary, secondary (outlined), icon
    s, m = lifted(59, 12, 68, 44, 104, 6, 4.4, wires, slot)
    m([(63.5, 20), (63.5, 36)], "crease"); out.append(s)
    s, m = lifted(59, 50, 68, 82, 104, 6, 4.4, wires, slot)
    m(rrect(60.4, 51.4, 66.6, 80.6, 3, 3), "mark", True); m([(63.5, 58), (63.5, 74)], "fine"); out.append(s)
    s, m = lifted(59, 88, 68, 97, 104, 6, 2, wires, slot)
    m([(63.5, 90), (63.5, 95)], "mark"); m([(61.5, 93), (63.5, 95), (65.5, 93)], "mark"); out.append(s)
    # a card: image, heading, two lines, arrow link
    s, m = lifted(80, 104, 132, 146, 76, 5, 3, wires, slot)
    m(rect(83, 107, 103, 143), "mark", True)
    m([(103, 112)] + arc(103, 125, 8, 180, 360, 10)[1:-1] + [(103, 138)], "fine")   # a dome on the horizon
    m([(95, 125), (92, 125)], "fine")
    m([(109, 108), (109, 136)], "crease"); m([(114, 108), (114, 141)], "fine"); m([(119, 108), (119, 130)], "fine")
    m([(127, 108), (127, 121)], "mark"); m([(127, 124), (127, 129)], "mark"); m([(125, 127), (127, 129), (129, 127)], "mark")
    out.append(s)
    # form: label bar and text input
    s, m = lifted(80, 6, 83.5, 34, 62, 2.5, 1.5, wires, slot); out.append(s)
    s, m = lifted(86, 6, 96, 96, 56, 4, 2, wires, slot)
    m([(91, 10), (91, 40)], "fine"); m([(88.5, 42), (93.5, 42)], "mark"); out.append(s)
    # select with a chevron
    s, m = lifted(100, 6, 110, 96, 44, 4, 2, wires, slot)
    m([(105, 10), (105, 46)], "fine"); m([(103.5, 86), (106.5, 89), (103.5, 92)], "mark")
    m([(102, 82), (108, 82)], "fine"); out.append(s)
    # checkbox group and radios
    s, m = lifted(114, 6, 133, 34, 30, 3, 1.5, wires, slot)
    for k in range(3):
        a = 116.5 + k * 5.6
        m(rect(a, 9, a + 3.4, 12.4), "mark", True); m([(a + 1.7, 15), (a + 1.7, 30 - 5 * (k % 2))], "fine")
        if k < 2:
            m([(a + 1.8, 9.7), (a + 2.8, 10.6), (a + 0.6, 11.8)], "fine")
    out.append(s)
    s, m = lifted(114, 38, 133, 66, 30, 3, 1.5, wires, slot)
    for k in range(3):
        a = 118.2 + k * 5.6
        m(arc(a, 43, 1.8), "mark"); m([(a, 48), (a, 62 - 5 * (k % 2))], "fine")
    m(arc(118.2 + 5.6, 43, 0.8, n=8), "mark"); out.append(s)
    # toggle: track and a raised knob
    s, m = lifted(119, 72, 127, 88, 18, 3, 3.9, wires, slot); out.append(s)
    out.append(prism([(a, BY + BW - x) for a, x in arc(123, 84, 3, n=14)[:-1]], 2, GROUND.moved(0, 0, BT + 18 + 3)))
    slot([(123, 91), (123, 96)], "fine")
    return out


def massgov():
    solids, wires = [], []
    b = browser()
    solids.append(b)
    solids += components(marker(b, 0), wires)
    # the world mass.gov serves, wired to the browser
    sh, base = state_house((-200, 50, 0))
    solids += sh
    solids += rmv_counter((-100, 200, 0), wires)
    solids += clipboard((24, 256, 0))
    E = BY + BW
    wires.append(Wire([(-90, 80, 0), (20, 80, 0), (20, E, 0)], ends=[(-90, 80, 0), (20, E, 0)]))
    wires.append(Wire([(-4, 207, 0), (70, 207, 0), (70, E, 0)], ends=[(-4, 207, 0), (70, E, 0)]))
    wires.append(Wire([(90, 280, 0), (120, 280, 0), (120, E, 0)], ends=[(90, 280, 0), (120, E, 0)]))
    return render("massgov", solids, wires)


if __name__ == "__main__":
    svg = massgov()
    assert "<text" not in svg
    out = os.path.join(os.path.dirname(__file__), "..", "_includes", "art", "massgov.svg")
    open(out, "w").write(svg)
    print(len(svg), "bytes")
