"""Atria: promises made in Slack, Gmail and GitHub, gathered into one live todo list.

    python3 -I _tools/iso_atria.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from iso import *

UP = (0, 0, 1)
FRONT = (0, 1, 0)
TICK = [(-1.73, 1.73), (1.42, 2.58), (-0.69, -5.31)]   # a check mark on a flat face, in (x, y) offsets that project upright
PL, PW, PT = 150, 100, 5          # browser window


def browser(o):
    """A browser window lying flat. Its chrome runs along the near long edge (y = PW) so the stack doesn't hide it."""
    ox, oy, oz = o
    win = prism(rrect(0, 0, PL, PW, 6, 4), PT, GROUND.moved(ox, oy, oz))
    f = GROUND.moved(ox, oy, oz + PT)
    # c(along, depth): along the edge from the x = 0 end, depth in from the near edge
    def m(pts, kind="mark", close=False):
        win.mark([f.at(a, PW - d) for a, d in pts], UP, kind, close)
    for a in (7, 12.5, 18):                                             # traffic lights
        m(circle(a, 6.5, 1.9, 10), "mark", True)
    m([(3, 13), (26, 13), (29, 4), (62, 4), (65, 13), (PL - 3, 13)], "crease")   # active tab, open to the toolbar
    for a in (70, 100):
        m([(a, 6), (a, 11)], "fine")                                    # inactive tab dividers
    m([(34, 8.5), (54, 8.5)], "fine"); m([(74, 8.5), (92, 8.5)], "fine")
    m([(9, 16.5), (6.5, 19), (9, 21.5)])                                # back
    m([(15, 16.5), (17.5, 19), (15, 21.5)], "fine")                     # forward
    m(rrect(26, 15, PL - 16, 23, 4, 3), "mark", True)                   # address bar
    m(circle(31, 19, 1.6, 8), "fine", True)
    m([(36, 19), (80, 19)], "fine")
    for a in (PL - 9, PL - 7):
        m([(a, 18), (a, 20)], "fine")
    m([(3, 26), (PL - 3, 26)], "crease")                                # toolbar edge
    for k in range(5):                                                  # the page under it
        d = 34 + k * 12
        m([(12, d), (PL - 14 - (k * 23 % 40), d)], "fine")
    sd = GROUND.moved(ox, oy, oz + PT / 2)
    win.mark([sd.at(8, PW), sd.at(PL - 8, PW)], FRONT, "fine")
    return [win]


def panel(o, W, H, t=3):
    """An app window standing upright, facing +y. Returns the solid and m(pts) that marks its face,
    in (a across, d down from the top) coordinates."""
    ox, oy, oz = o
    s = prism(rrect(0, 0, W, H, 4, 3), t, Frame((ox, oy, oz), (1, 0, 0), (0, 0, 1), (0, 1, 0)))
    face = Frame((ox, oy + t, oz), (1, 0, 0), (0, 0, 1), (0, 1, 0))
    def m(pts, kind="mark", close=False, solid=s):
        solid.mark([face.at(a, H - d) for a, d in pts], FRONT, kind, close)
    return s, m, face


def slack(o):
    """Chat: workspace rail, a raised channel sidebar, threaded messages with avatars and reactions."""
    ox, oy, oz = o
    W, H = 96, 64
    s, m, face = panel(o, W, H)
    out = [s]
    side = prism(rrect(2, 2, 31, H - 2, 2.5, 2), 1.4, Frame((ox, oy + 3, oz), (1, 0, 0), (0, 0, 1), (0, 1, 0)))
    out.append(side)
    sf = Frame((ox, oy + 4.4, oz), (1, 0, 0), (0, 0, 1), (0, 1, 0))
    sm = lambda pts, kind="mark", close=False: side.mark([sf.at(a, H - d) for a, d in pts], FRONT, kind, close)
    chans = [(16 + 5 * k, 14, min(28, 21 + (k * 5 % 8))) for k in range(7)]
    gaps = [(d, 13, 27) for d in (7.5,)] + chans                        # text rows: (depth, from, to)
    gaps += [(d + j, 3.5, 8.5) for d in (7, 15, 23) for j in (0, 1, 2, 3, 4)]   # workspace icons
    d = 3.5
    while d < H - 3:
        segs, a0 = [], 3.5
        for gd, ga, gb in sorted((g for g in gaps if abs(g[0] - d) < 0.9), key=lambda g: g[1]):
            if ga > a0:
                segs.append((a0, ga))
            a0 = max(a0, gb)
        segs.append((a0, 29.5))
        for sa, sb in segs:
            if sb - sa > 0.6:
                sm([(sa, d), (sb, d)], "fine")
        d += 1.1
    sm(rrect(11.5, 29, 29.5, 33, 1.6, 2), "mark", True)                 # the open channel
    # messages
    for d, lines, react in ((8, 2, False), (25, 1, True), (39, 2, False)):
        m(rrect(35, d, 41, d + 6, 1.6, 2), "mark", True)                       # avatar
        m([(44, d + 1), (56, d + 1)], "crease")                                # name
        m([(58, d + 1), (62, d + 1)], "fine")                                  # time
        for j in range(lines):
            m([(44, d + 4 + j * 3), (90 - j * 18, d + 4 + j * 3)], "fine")
        if react:
            for a in (44, 53):
                m(rrect(a, d + 7, a + 7, d + 10.5, 1.7, 2), "fine", True)
    for a in (44, 47.5, 51):                                                    # thread replies
        m(rrect(a, 17, a + 3, 20, 0.8, 1), "fine", True)
    m([(56, 18.5), (70, 18.5)], "fine")
    m(rrect(35, 52, 93, 60, 2.5, 3), "mark", True)                              # composer
    m([(38, 56), (52, 56)], "fine")
    return out


def star(cx, cy, r):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def gmail(o):
    """Email: search bar, compose pill and folder nav, and an inbox of rows with checkbox, star, sender, subject, date."""
    W, H = 96, 64
    s, m, face = panel(o, W, H)
    m(rrect(28, 3, 82, 9, 3, 3), "mark", True)                                  # search
    m(rrect(4, 12, 22, 19, 3.5, 3), "mark", True)                               # compose
    m([(9, 15.5), (18, 15.5)], "fine")
    for k, d in enumerate(range(25, 51, 5)):                                    # folders
        if k == 0:
            m(rrect(3, d - 2, 23, d + 2, 2, 2), "mark", True)
        m([(7, d), (16 - (k * 3 % 5), d)], "fine")
        m([(20, d), (21, d)], "fine")
    m([(28, 13), (30.5, 13)], "fine")                                           # select-all and refresh
    for k, d in enumerate(range(18, 61, 6)):
        unread = k in (0, 1, 3)
        m(rect(28, d - 1.4, 30.8, d + 1.4), "fine", True)                       # checkbox
        m(star(34.5, d, 2), "fine", True)
        m([(38, d), (49 - (k * 5 % 6), d)], "crease" if unread else "fine")    # sender
        m([(53, d), (85 - (k * 7 % 14), d)], "mark" if unread else "fine")    # subject
        m([(89, d), (93, d)], "crease" if unread else "fine")                  # date
        if k:
            m([(27, d - 3), (94, d - 3)], "fine")
    return [s]


def pull_request(o):
    """A GitHub pull request: title and state, a diff with +/- gutters, reviewers, a branch joining main, the merge button."""
    W, H = 96, 64
    s, m, face = panel(o, W, H)
    m([(4, 6), (50, 6)], "crease")                                              # title
    m(rrect(4, 9, 14, 13, 2, 2), "mark", True)                                  # state
    m([(17, 11), (42, 11)], "fine")
    m([(4, 16.5), (92, 16.5)], "fine")                                          # tabs
    m([(40, 16.5), (52, 16.5)], "crease")
    m(rrect(4, 20, 62, 60, 2, 2), "mark", True)                                 # diff
    m([(4, 24.5), (62, 24.5)], "fine")
    m([(7, 22.3), (30, 22.3)], "fine")
    rows = " --++ +++ "
    for k, c in enumerate(rows):
        d = 27.5 + k * 3.2
        m([(6, d), (9, d)], "fine")                                             # line numbers
        if c == "+":
            m([(12, d), (15, d)], "mark"); m([(13.5, d - 1.5), (13.5, d + 1.5)], "mark")
            m(rect(4.6, d - 1.5, 61.4, d + 1.5), "fine", True)
        elif c == "-":
            m([(12, d), (15, d)], "mark")
        m([(18 + (k % 3) * 3, d), (52 - (k * 11 % 22), d)], "fine")
    for k in range(3):                                                          # reviewers
        cx = 70 + k * 7
        m(circle(cx, 25, 2.6, 12), "mark", True)
    m([(67, 30), (90, 30)], "fine")
    # branch graph: a feature branch leaves main and merges back
    m([(67, 42), (93, 42)], "mark")
    br = [(71, 42)] + [(73 + 2 * math.sin(t), 42 - 6 * (1 - math.cos(t))) for t in [math.pi / 2 * k / 4 for k in range(5)]]
    br += [(84, 36)] + [(84 + 4 * math.sin(t), 36 + 6 * (1 - math.cos(t))) for t in [math.pi / 2 * k / 4 for k in range(1, 5)]]
    m(br, "mark")
    for a, d in ((69, 42), (79, 36), (88, 42), (92, 42)):
        m(circle(a, d, 1.2, 8), "mark", True)
    m(rrect(66, 50, 93, 57, 1.8, 2), "mark", True)                              # merge button with its dropdown
    m([(87, 50), (87, 57)], "fine")
    m([(89, 53), (90, 54.3), (91, 53)], "fine")
    m([(70, 53.5), (82, 53.5)], "fine")
    return [s]


def todo_row(o, done):
    """One row of the kept list: a checkbox, the promise (struck when done), who it is for, when."""
    ox, oy, oz = o
    L, Wd, T = 22, 104, 6
    s = prism(rrect(0, 0, L, Wd, 3.5, 4), T, GROUND.moved(ox, oy, oz))
    top = GROUND.moved(ox, oy, oz + T)
    m = lambda pts, kind="mark", close=False: s.mark([top.at(*p) for p in pts], UP, kind, close)
    m(rrect(5, 6, 17, 18, 2, 2), "mark", True)
    if done:
        m([(11 + a * 1.25, 12 + b * 1.25) for a, b in TICK], "crease")
        m([(11, 26), (11, 74)], "fine")
        m([(11, 24), (11, 78)], "mark")                                          # struck through
    else:
        m([(11, 26), (11, 74 - (oz * 3 % 20))], "crease")
    m(circle(11, 86, 2.6, 12), "fine", True)                                     # who it's for
    m(rrect(8, Wd - 10, 14, Wd - 5, 2, 2), "fine", True)                         # due
    return s


def atria():
    solids, wires = [], []
    solids += browser((0, 0, 0))
    layers = []
    for z in (50, 94, 138):
        s, f = sheet((4, 4, z), PL - 8, PW - 8)
        layers.append((s, f))
        solids.append(s)
    LW = PW - 8
    # layer 1: everything that was said, from every tool; promises outlined where they occur
    s, f = layers[0]
    blocks = [(8, 8, 52, 40), (8, 48, 52, 84), (60, 8, 92, 52), (60, 60, 132, 84), (100, 8, 132, 52)]
    hits = [(20, 12, 34), (40, 56, 76), (76, 14, 40), (116, 18, 44), (72, 64, 80)]
    for x0, y0, x1, y1 in blocks:
        s.mark([f.at(*p) for p in rrect(x0, y0, x1, y1, 3, 3)], UP, "fine", True)
        for x in range(int(x0) + 6, int(x1) - 3, 5):
            if any(abs(x - hx) < 3 and y0 <= ha <= y1 for hx, ha, hb in hits):
                continue
            s.mark([f.at(x, y0 + 4), f.at(x, y1 - 4 - (x * 7 % 11))], UP, "fine")
    for hx, ha, hb in hits:
        s.mark([f.at(*p) for p in rrect(hx - 2.5, ha, hx + 2.5, hb, 2.2, 3)], UP, "mark", True)
    # layer 2: the people each promise is owed to
    s, f = layers[1]
    r2 = math.sqrt(0.5)
    for i in range(4):
        for j in range(3):
            cx, cy = 22 + i * 33, 18 + j * 28
            s.mark([f.at(*p) for p in rrect(cx - 13, cy - 11, cx + 13, cy + 11, 3, 3)], UP, "fine", True)
            s.mark([f.at(*p) for p in circle(cx, cy, 8.5, 24)], UP, "mark", True)
            # head over shoulders, "up" taken as screen-up (toward -x, -y) so it reads upright
            s.mark([f.at(*p) for p in circle(cx - 3 * r2, cy - 3 * r2, 3.2, 14)], UP, "mark", True)
            sh = []
            for t in [math.pi * (k / 10 - 0.5) for k in range(11)]:
                d, q = 1.5 + 4 * (1 - math.cos(t)), 5.5 * math.sin(t)
                sh.append(f.at(cx + (d + q) * r2, cy + (d - q) * r2))
            s.mark(sh, UP, "mark")
    # layer 3: one list
    s, f = layers[2]
    for k in range(6):
        x = 12 + k * 21
        s.mark([f.at(*p) for p in rrect(x - 4, 8, x + 4, 16, 1.5, 2)], UP, "mark", True)
        if k < 2:
            s.mark([f.at(x + a * 0.8, 12 + b * 0.8) for a, b in TICK], UP, "mark")
        e = LW - 22 - (k * 13 % 20)
        s.mark([f.at(x, 22), f.at(x, e)], UP, "crease" if k >= 2 else "fine")
        s.mark([f.at(x + 6, 22), f.at(x + 6, 46)], UP, "fine")
        s.mark([f.at(*p) for p in rrect(x - 3, LW - 14, x + 3, LW - 6, 2, 2)], UP, "fine", True)
        if k < 5:
            s.mark([f.at(x + 10.5, 8), f.at(x + 10.5, LW - 6)], UP, "fine")
    for x, y in ((4, 4), (PL - 4, 4), (PL - 4, PW - 4), (4, PW - 4)):
        wires.append(Wire([(x, y, PT), (x, y, 162)], "fine", dash="2 2.5"))
    # where the promises get made: three apps standing in front, wired to the browser
    for (ox, oy), make, xx in (((-118, 124), slack, 30), ((-84, 204), gmail, 75), ((-50, 284), pull_request, 120)):
        solids += make((ox, oy, 0))
        wires.append(Wire([(ox + 96, oy + 1.5, 0), (xx, oy + 1.5, 0), (xx, PW, 0)], ends=[(ox + 96, oy + 1.5, 0), (xx, PW, 0)]))
    # the todo list: one column of rows, each wired back to the stack's spine
    ox, oy = 190, -106
    for k, done in enumerate((False, True, False, True, True, False)):
        z = 150 - k * 22
        solids.append(todo_row((ox, oy, z), done))
        zz = z + 3
        wires.append(Wire([(PL - 4, 4, zz), (ox + 11, 4, zz), (ox + 11, oy + 104, zz)],
                          ends=[(PL - 4, 4, zz), (ox + 11, oy + 104, zz)]))
    return render("atria", solids, wires)


if __name__ == "__main__":
    svg = atria()
    assert "<text" not in svg
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "_includes", "art", "atria.svg")
    open(out, "w").write(svg)
    print(len(svg), "bytes")
