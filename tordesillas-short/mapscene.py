"""Why Brazil Speaks Portuguese (Treaty of Tordesillas, 1494) - 9:16 vertical map animation.
One engraved Atlantic-centred map, a keyframed camera, collage pieces pinned to places."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import math
import numpy as np, cv2
from lib import *
import figures as fg
import atlas
import scene as base

cue, STARTS, DUR = base.cue, base.STARTS, base.DUR
SFX = []


def sfx(name, at, vol=1.0):
    SFX.append((name, int(at), vol))


A = atlas
MIPS = YA = YA_TORD = YA_WEST = YS = None
PAPER = SPECKS = None
P = base.P

# Historical places (lon, lat)
LIS = (-9.14, 38.72)
TORD = (-5.00, 41.50)
PALOS = (-6.89, 37.23)
ROME = (12.50, 41.90)
CV = (-23.51, 14.93)
BAH = (-74.53, 24.05)
PORTO = (-39.06, -16.45)
MAD = (-3.70, 40.42)
BRA_C = (-51.0, -11.5)

# Meridians
LON_100 = -30.0     # ~100 leagues west of Cape Verde (1493 Inter caetera)
LON_370 = -46.5     # ~370 leagues west of Cape Verde (~46°30' W, 1494 Tordesillas)


# ------------------------------------------------------------------ camera
def C(lon, lat, z):
    x, y = A.M(lon, lat)
    return (x, y, z)


BR0 = C(-53.0, -10.5, 0.49)
BR1 = C(-53.0, -10.5, 0.55)
ATL_WIDE = C(-40.5, 12.0, 0.34)
MID_IB = C(-22.0, 28.0, 0.55)
IBERIA = C(-6.5, 39.2, 1.25)
ROME_ATL = C(-10.5, 25.0, 0.43)
ATL_SPLIT = C(-34.0, 10.0, 0.39)
LISBON = C(-19.5, 26.5, 0.66)
TORD_CAM = C(-5.5, 40.2, 1.30)
ATL_370 = C(-35.0, 10.0, 0.41)
BRA_SLICE = C(-43.0, -10.5, 0.68)
PORTO_CAM = C(-42.5, -15.5, 0.96)
BRA_EXP = C(-52.0, -11.5, 0.54)
PAYOFF = C(-36.5, 4.0, 0.345)
PAYOFF2 = C(-36.5, 4.0, 0.365)

KEYS = [
    (0, BR0),
    (STARTS[1] - 4, BR1),
    (STARTS[1] + 24, ATL_WIDE),
    (STARTS[2] - 4, ATL_WIDE),
    (STARTS[2] + 12, MID_IB),
    (STARTS[2] + 26, IBERIA),
    (STARTS[3] - 2, IBERIA),
    (STARTS[3] + 18, ROME_ATL),
    (STARTS[4] - 2, ROME_ATL),
    (STARTS[4] + 18, ATL_SPLIT),
    (STARTS[5] - 2, ATL_SPLIT),
    (STARTS[5] + 20, LISBON),
    (STARTS[6] - 2, LISBON),
    (STARTS[6] + 22, TORD_CAM),
    (STARTS[7] - 2, TORD_CAM),
    (STARTS[7] + 18, ATL_370),
    (STARTS[8] - 2, ATL_370),
    (STARTS[8] + 24, BRA_SLICE),
    (STARTS[9] - 2, BRA_SLICE),
    (STARTS[9] + 20, PORTO_CAM),
    (STARTS[10] - 2, PORTO_CAM),
    (STARTS[10] + 18, BRA_EXP),
    (STARTS[11] - 2, BRA_EXP),
    (STARTS[11] + 26, PAYOFF),
    (DUR, PAYOFF2),
]


def cam(f):
    for (f0, a), (f1, b) in zip(KEYS, KEYS[1:]):
        if f0 <= f <= f1:
            t = ease((f - f0) / max(1, f1 - f0))
            z = math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * t)
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z)
    return KEYS[-1][1]


def S(lon, lat, c, dx=0, dy=0):
    x, y = A.M(lon, lat)
    return ((x - c[0]) * c[2] + W / 2 + dx, (y - c[1]) * c[2] + H / 2 + dy)


def _paint_yellow(cv, c, mask, clip_fn=None):
    cx, cy, z = c
    My = np.float32([[z * 2, 0, W / 2 - cx * z], [0, z * 2, H / 2 - cy * z]])
    a = cv2.warpAffine(mask, My, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
    if a.max() <= 0.005:
        return
    sh = cv2.warpAffine(YS, My, (W, H), flags=cv2.INTER_LINEAR, borderValue=1)
    if clip_fn is not None:
        a = a * clip_fn(cx, cy, z)
    a = (a * 0.9)[..., None]
    col = YEL[None, None] / 255 * sh[..., None]
    cv[:] = cv * (1 - a) + cv * col * a


def draw_map(cv, c, f):
    cx, cy, z = c
    L = int(min(3, max(0, math.floor(math.log2(1 / z) + 0.15))))
    sL = 0.5 ** L
    Az = z / sL
    Mx = np.float32([[Az, 0, W / 2 - cx * z], [0, Az, H / 2 - cy * z]])
    g = cv2.warpAffine(MIPS[L], Mx, (W, H), flags=cv2.INTER_LINEAR, borderValue=255).astype(np.float32) / 255
    cv[:] = BOARD[None, None] * g[..., None] + INK[None, None] * (1 - g[..., None])

    # Beat 0 hook: Brazil paints yellow S -> N, then clears on flashback to 1492
    t_hook = cue(0, "brazil", -2)
    t_flashback = STARTS[1] + 6
    if t_hook <= f < t_flashback:
        p = min(1.0, (f - t_hook) / 16.0)
        if p < 1.0:
            y_lo = A.M(-50, -34.0)[1]
            y_hi = A.M(-50, 5.5)[1]
            thr = y_lo + (y_hi - y_lo) * p
            def clip_sn(cx_, cy_, z_):
                ys = (np.arange(H, dtype=np.float32) - H / 2) / z_ + cy_
                return np.clip((ys[:, None] - thr) / 40 + 0.5, 0, 1)
            _paint_yellow(cv, c, YA, clip_sn)
        else:
            _paint_yellow(cv, c, YA)
        return

    # Beat 8+: Eastern Tordesillas slice paints yellow S -> N when 1494 line slices South America
    t_slice = cue(8, "sliced", -2)
    if f >= t_slice:
        p = min(1.0, (f - t_slice) / 14.0)
        if p < 1.0:
            y_lo = A.M(-42, -31.0)[1]
            y_hi = A.M(-42, 1.0)[1]
            thr = y_lo + (y_hi - y_lo) * p
            def clip_sn2(cx_, cy_, z_):
                ys = (np.arange(H, dtype=np.float32) - H / 2) / z_ + cy_
                return np.clip((ys[:, None] - thr) / 40 + 0.5, 0, 1)
            _paint_yellow(cv, c, YA_TORD, clip_sn2)
        else:
            _paint_yellow(cv, c, YA_TORD)

    # Beat 10+: Settlers push west past the 1494 line -> western Brazil sweeps E -> W
    t_push = cue(10, "pushed", -2)
    if f >= t_push:
        p = min(1.0, (f - t_push) / 18.0)
        if p < 1.0:
            x_e = A.M(LON_370, 0)[0]
            x_w = A.M(-74.0, 0)[0]
            thr_x = x_e + (x_w - x_e) * p
            def clip_ew(cx_, cy_, z_):
                xs = (np.arange(W, dtype=np.float32) - W / 2) / z_ + cx_
                return np.clip((xs[None, :] - thr_x) / 40 + 0.5, 0, 1)
            _paint_yellow(cv, c, YA_WEST, clip_ew)
        else:
            _paint_yellow(cv, c, YA_WEST)


# ------------------------------------------------------------------ elements
def E(kind, at, **k):
    k.update(kind=kind, at=int(at))
    return k


def anchor(el, c):
    if "ll" in el:
        return S(*el["ll"], c, el.get("dx", 0), el.get("dy", 0))
    return el["x"], el["y"]


def bez_point(pts, t):
    sp = spline(pts, 30)
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(sp, axis=0).T))])
    s = t * L[-1]
    i = int(np.clip(np.searchsorted(L, s), 1, len(sp) - 1))
    k = (s - L[i - 1]) / max(1e-6, L[i] - L[i - 1])
    p = sp[i - 1] + (sp[i] - sp[i - 1]) * k
    d = sp[i] - sp[i - 1]
    return p, math.degrees(math.atan2(-d[1], d[0]))


def draw_el(el, cv, f, c):
    at = el["at"]
    if f < at or f >= el.get("until", 10 ** 9):
        return
    t = f - at
    key = el["id"]
    bx, by, br = boil(key, f, el.get("boil", 1.3))
    k = el["kind"]
    if k in ("piece", "sheet", "fig", "clip"):
        x, y = anchor(el, c)
        if x < -500 or x > W + 500 or y < -500 or y > H + 500:
            return
        if k == "piece":
            img = P[el["name"]]["img"]
        elif k == "sheet":
            img = base.plain_sheet(el["w"], el["h"], el.get("seed", 3), el.get("color", "beige"))
        elif k == "clip":
            img = base.clipping(el["head"], el["dek"], el["body"], el.get("w", 400), el.get("seed", 4))
        else:
            img = base.fig_tag(el["text"], el.get("size", 24))
        sc = (slap(t) if el.get("slap", True) else 1.0) * el.get("scale", 1.0)
        place(cv, img, x + bx, y + by, el.get("ang", 0) + br, sc)
    elif k == "mover":
        pts = [S(lo, la, c) for lo, la in el["path"]]
        p = ease((f - at) / max(1, el["end"] - at))
        pos, ang = bez_point(pts, min(1, p))
        img = P[el["name"]]["img"]
        rot = 0 if el.get("upright") else ang
        place(cv, img, pos[0] + bx, pos[1] + by, el.get("ang", 0) + rot + math.sin(t / 3) * 3, slap(t))
    elif k == "title":
        x, y = anchor(el, c)
        n = int(t * el.get("cps", 1.0)) + 1
        draw_text(cv, el["text"], x, y, el.get("font", "serif"), el["size"], n=n, spacing=el.get("sp", 0), anchor=el.get("anchor", "lt"))
    elif k == "note":
        x, y = anchor(el, c)
        lines = el["text"].split("\n")
        n = int(t * 1.3) + 1
        for i, l in enumerate(lines):
            draw_text(cv, l, x + bx * .5, y + i * el["size"] * 1.05 + by * .5, "marker", el["size"], n=n, ang=el.get("ang", 0))
            n -= len(l)
            if n <= 0:
                break
    elif k == "ink":
        dur = el.get("dur", 12)
        frac = min(1.0, (t + 1) / dur)
        if "path" in el:
            pts = [S(lo, la, c) for lo, la in el["path"]]
            st = [spline(pts, 30)]
            if el.get("arrow"):
                st = arrow_strokes(st[0], el.get("head", 26))
        elif "circle" in el:
            x, y = S(*el["circle"], c, el.get("dx", 0), el.get("dy", 0))
            rx, ry = el["r"]
            st = [ellipse_pts(x, y, rx, ry, seed=el.get("seed", 1))]
        elif "cross" in el:
            x, y = S(*el["cross"], c)
            r = el.get("r", 22)
            st = [np.array([(x - r, y - r), (x + r, y + r)]), np.array([(x + r, y - r), (x - r, y + r)])]
        else:
            st = [spline(el["pts"], 20)]
        ink(cv, st, frac, f, weight=el.get("w", 5), key=key, color=el.get("color", INK), kind=el.get("style", "marker"), dashed=el.get("dashed", False))
    elif k == "ransom":
        x, y = anchor(el, c)
        ransom(cv, el["text"], x, y, el["size"], f, at, seed=el.get("seed", 3), every=el.get("every", 3))


def card(b, lines, until, h=None, note=None, fig=None):
    """9:16 top-left title card positioned safely below YouTube Shorts status bar."""
    s = STARTS[b]
    h = h or (84 + len(lines) * 72 + (88 if note else 0))
    els = [
        E("sheet", s, x=315, y=140 + h / 2, w=540, h=h, seed=80 + b, ang=-1.2, until=until),
        E("fig", s + 2, x=112, y=172, text=fig or f"FIG. {b + 1:02d}", until=until),
    ]
    for i, (text, at) in enumerate(lines):
        els.append(E("title", at, x=76, y=200 + i * 72, text=text, size=58, until=until))
    if note:
        els.append(E("note", note[1], x=88, y=200 + len(lines) * 72 + 4, text=note[0], size=62, ang=-3, until=until))
    return els


def build():
    global MIPS, YA, YA_TORD, YA_WEST, YS
    base.build_pieces()
    for name, pic, sc, kw in [
        ("king_smug", fg.king("smug"), 0.30, {}),
        ("king_sad", fg.king("sad"), 0.32, {}),
        ("king_pt", fg.king("sad"), 0.30, {}),
        ("crown_m", fg.crown(), 0.42, {}),
        ("caravel_w", fg.caravel("west"), 0.34, {}),
        ("caravel_w_lg", fg.caravel("west"), 0.42, {}),
        ("scroll_m", fg.papal_scroll(), 0.42, {}),
        ("scroll_xs", fg.papal_scroll(), 0.24, {}),
        ("treaty_m", fg.declaration(), 0.28, dict(ht=False, tint=CREAM)),
        ("quill_m", fg.quill(), 0.38, {}),
        ("divider_m", fg.compass_divider(), 0.48, {}),
        ("flag_pt", fg.banner_flag(), 0.38, {}),
    ]:
        P[name] = base.piece_from(pic, sc, **kw)

    MIPS, YA, YS = atlas.build()
    x_cut = int(round(A.M(LON_370, 0)[0] * 0.5))
    YA_TORD = YA.copy()
    YA_TORD[:, :x_cut] = 0
    YA_WEST = YA.copy()
    YA_WEST[:, x_cut:] = 0

    els = []

    # ---- Beat 0: Brazil speaks Portuguese. Its neighbors speak Spanish.
    e0 = STARTS[1]
    els += card(0, [("Brazil speaks", 4), ("Portuguese.", cue(0, "portuguese", -4))], e0)
    els += [
        E("ink", cue(0, "portuguese", 8), pts=[(74, 326), (250, 322), (390, 328)], w=26, color=YEL, style="highlight", dur=8, until=e0),
        E("ink", cue(0, "neighbors", 0), path=[(-64, -18), (-69, -15), (-73, -10)], arrow=True, head=22, w=5, dur=10, until=e0),
        E("note", cue(0, "spanish", -4), ll=(-72, -14), dx=0, dy=-30, text="spanish.", size=58, ang=-4, until=e0),
        E("note", cue(0, "spanish", -2), ll=(-39, -2), dx=10, dy=-35, text="why?", size=68, ang=5, until=e0),
    ]

    # ---- Beat 1: The story starts in 1492, when Columbus sailed west for Spain.
    e1 = STARTS[2]; s1 = STARTS[1]
    voyage = [PALOS, (-22, 30), (-45, 25), BAH]
    els += card(1, [("1492:", s1 + 4), ("Columbus sails.", cue(1, "columbus", -4))], e1)
    els += [
        E("ransom", cue(1, "1492", -4), x=540, y=1320, text="1492", size=112, seed=5, every=4, until=e1),
        E("ink", cue(1, "sailed", -4), path=voyage, dashed=True, w=5, dur=cue(1, "spain", 2) - cue(1, "sailed", -4), arrow=True, until=e1),
        E("mover", cue(1, "sailed", -4), end=cue(1, "spain", 2), name="caravel_w", path=voyage, upright=True, until=e1),
        E("fig", cue(1, "spain", -4), ll=BAH, dx=110, dy=-80, text="1492 LANDFALL", size=22, until=e1),
        E("note", cue(1, "spain", 0), ll=BAH, dx=90, dy=40, text="land!", size=66, ang=-5, until=e1),
    ]

    # ---- Beat 2: Spain and Portugal argued over who owned the new lands.
    e2 = STARTS[3]; s2 = STARTS[2]
    els += card(2, [("The dispute:", s2 + 4), ("who owns it?", cue(2, "owned", -4))], e2)
    els += [
        E("piece", cue(2, "spain", -2), name="king_smug", ll=MAD, dx=160, dy=60, ang=4, until=e2),
        E("fig", cue(2, "spain", 2), ll=MAD, dx=160, dy=-70, text="SPAIN", size=24, until=e2),
        E("piece", cue(2, "portugal", -2), name="king_pt", ll=LIS, dx=-150, dy=150, ang=-4, until=e2),
        E("fig", cue(2, "portugal", 2), ll=LIS, dx=-150, dy=20, text="PORTUGAL", size=24, until=e2),
        E("ink", cue(2, "argued", -2), path=[(-8.5, 39.0), (-6.8, 39.8), (-4.5, 40.0)], arrow=True, head=20, w=5, dur=8, until=e2),
        E("ink", cue(2, "argued", 2), path=[(-4.0, 39.2), (-6.2, 38.6), (-8.2, 38.8)], arrow=True, head=20, w=5, dur=8, until=e2),
        E("note", cue(2, "argued", 6), ll=(-6.2, 36.8), dx=-60, dy=110, text="mine!", size=70, ang=-5, until=e2),
    ]

    # ---- Beat 3: In 1493, the Pope drew a line 100 leagues west of Cape Verde.
    e3 = STARTS[4]; s3 = STARTS[3]
    line_100 = [(LON_100, 48.0), (LON_100, -35.0)]
    els += card(3, [("May 1493:", s3 + 4), ("100 leagues.", cue(3, "100", -4))], e3)
    els += [
        E("ink", cue(3, "pope", -2), circle=ROME, r=(36, 28), seed=4, w=5, dur=8, until=e3),
        E("fig", cue(3, "pope", 2), ll=ROME, dx=-40, dy=52, text="ROME", size=22, until=e3),
        E("mover", cue(3, "pope", 2), end=cue(3, "drew", 6), name="scroll_xs", path=[ROME, (-5, 30), CV], upright=True, until=cue(3, "drew", 8)),
        E("ink", cue(3, "cape", -4), circle=CV, r=(38, 30), seed=6, w=5, dur=8, until=STARTS[6]),
        E("fig", cue(3, "cape", 0), ll=CV, dx=110, dy=40, text="CAPE VERDE", size=22, until=STARTS[6]),
        E("ink", cue(3, "line", -2), path=line_100, dashed=True, w=6, dur=14, until=STARTS[6]),
        E("fig", cue(3, "100", 2), ll=(LON_100, 26.0), dx=155, dy=-25, text="100 LEAGUES (1493)", size=22, until=STARTS[4]),
    ]

    # ---- Beat 4: Spain got the west. Portugal got the east.
    e4 = STARTS[5]; s4 = STARTS[4]
    els += card(4, [("The split:", s4 + 4), ("east vs. west.", cue(4, "east", -8))], e4)
    els += [
        E("ink", cue(4, "west", -4), path=[(LON_100 - 2, 18), (-42, 19), (-54, 18)], arrow=True, head=28, w=6, dur=10, until=e4),
        E("fig", cue(4, "west", -2), ll=(-48, 22), dx=0, dy=-34, text="SPAIN (WEST)", size=24, until=e4),
        E("ink", cue(4, "east", -6), path=[(LON_100 + 2, 18), (-18, 19), (-6, 18)], arrow=True, head=28, w=6, dur=10, until=e4),
        E("fig", cue(4, "east", -4), ll=(-14, 18), dx=0, dy=-42, text="PORTUGAL (EAST)", size=24, until=e4),
    ]

    # ---- Beat 5: Portugal's king hated it, wanting more Atlantic room.
    e5 = STARTS[6]; s5 = STARTS[5]
    els += card(5, [("Portugal:", s5 + 4), ("not happy.", cue(5, "hated", -2))], e5)
    els += [
        E("piece", cue(5, "king", -4), name="king_pt", ll=LIS, dx=-20, dy=-40, ang=-3, until=e5),
        E("ink", cue(5, "hated", -2), cross=(LON_100, 22.0), r=28, w=8, dur=6, until=e5),
        E("note", cue(5, "wanting", 0), ll=(LON_100, 14.0), dx=110, dy=40, text="too close!", size=66, ang=-5, until=e5),
    ]

    # ---- Beat 6: So in June 1494, in Tordesillas, they moved it.
    e6 = STARTS[7]; s6 = STARTS[6]
    els += card(6, [("Tordesillas,", cue(6, "tordesillas", -6)), ("June 7, 1494.", cue(6, "1494", -6))], e6)
    els += [
        E("ink", cue(6, "tordesillas", -2), circle=TORD, r=(48, 36), seed=11, w=5, dur=10, until=e6),
        E("fig", cue(6, "tordesillas", 2), ll=TORD, dx=0, dy=-66, text="TORDESILLAS", size=24, until=e6),
        E("piece", cue(6, "moved", -6), name="treaty_m", ll=TORD, dx=-60, dy=170, ang=-5, until=e6),
        E("piece", cue(6, "moved", -2), name="quill_m", ll=TORD, dx=30, dy=240, ang=16, until=e6),
        E("note", cue(6, "moved", 0), ll=TORD, dx=-110, dy=330, text="moved.", size=70, ang=-4, until=e6),
    ]

    # ---- Beat 7: 370 leagues west of Cape Verde.
    e7 = STARTS[8]; s7 = STARTS[7]
    line_370 = [(LON_370, 52.0), (LON_370, -48.0)]
    els += [
        E("ink", cue(7, "leagues", 0), path=line_370, w=7, dur=14, until=STARTS[11]),
        E("ink", cue(7, "cape", -2), path=[(LON_370, 38.0), (LON_370, -38.0)], w=26, color=YEL, style="highlight", dur=12, until=STARTS[11]),
    ]
    els += card(7, [("The new line:", s7 + 4)], e7)
    els += [
        E("ink", cue(7, "370", -4), path=[CV, (-35, 16.5), (LON_370, 15.0)], dashed=True, arrow=True, head=22, w=5, dur=12, until=e7),
        E("piece", cue(7, "370", 0), name="divider_m", ll=(-35, 22), dx=0, dy=0, ang=8, until=e7),
        E("sheet", cue(7, "370", -2), x=540, y=1215, w=760, h=175, seed=55, ang=1.0, until=e7),
        E("ransom", cue(7, "370", 0), x=540, y=1215, text="370 LEAGUES", size=72, seed=4, every=2, until=e7),
        E("fig", cue(7, "west", 0), x=540, y=1360, text="~2,100 KM WEST", size=24, until=e7),
    ]

    # ---- Beat 8: Neither kingdom knew that line sliced straight through South America.
    e8 = STARTS[9]; s8 = STARTS[8]
    els += [
        E("ink", cue(8, "sliced", -2), path=[(LON_370, 4.0), (LON_370, -28.0)], w=7, dur=12, until=STARTS[11]),
        E("fig", cue(8, "sliced", 4), ll=(LON_370, -3.5), dx=115, dy=-30, text="1494 MERIDIAN", size=24, until=STARTS[11]),
        E("note", cue(8, "south", -2), ll=(-36, -12), dx=15, dy=20, text="surprise!", size=66, ang=-5, until=e8),
    ]
    els += card(8, [("One catch:", s8 + 4), ("South America.", cue(8, "line", -4))], e8)

    # ---- Beat 9: In 1500, Portuguese ships reached Brazil and claimed the coast.
    e9 = STARTS[10]; s9 = STARTS[9]
    ship_in = [(-26, -13), (-33, -15), PORTO]
    els += [
        E("mover", s9 + 6, end=cue(9, "reached", 2), name="caravel_w_lg", path=ship_in, upright=True, until=cue(9, "reached", 6)),
        E("ink", cue(9, "reached", -2), cross=PORTO, r=20, w=7, dur=6, until=e9),
        E("fig", cue(9, "reached", 2), ll=PORTO, dx=20, dy=58, text="PORTO SEGURO 1500", size=22, until=e9),
        E("piece", cue(9, "claimed", -2), name="flag_pt", ll=PORTO, dx=90, dy=-100, ang=4, until=e9),
    ]
    els += card(9, [("April 22, 1500:", cue(9, "1500", -4)), ("Porto Seguro.", cue(9, "portuguese", -4))], e9)

    # ---- Beat 10: Settlers later pushed past that line.
    e10 = STARTS[11]; s10 = STARTS[10]
    els += [
        E("ink", cue(10, "pushed", -2), path=[(-44, -6), (-53, -5), (-63, -4)], arrow=True, head=24, w=6, dur=12, until=e10),
        E("ink", cue(10, "pushed", 2), path=[(-45, -14), (-54, -14), (-62, -13)], arrow=True, head=24, w=6, dur=12, until=e10),
        E("ink", cue(10, "past", 0), path=[(-46, -22), (-52, -21), (-57, -19)], arrow=True, head=22, w=6, dur=10, until=e10),
        E("note", cue(10, "past", 2), ll=(-58, -10), dx=-40, dy=-120, text="way past!", size=66, ang=-5, until=e10),
    ]
    els += card(10, [("17th-18th c.:", s10 + 4), ("pushing west.", cue(10, "pushed", -4))], e10)

    # ---- Beat 11: Payoff — And that 1494 line is why Brazil speaks Portuguese.
    s11 = STARTS[11]
    els += [
        E("ink", cue(11, "1494", -2), path=[(LON_370, 48.0), (LON_370, -42.0)], w=7, dur=12),
        E("ink", cue(11, "brazil", -2), circle=BRA_C, r=(230, 210), seed=21, w=6, dur=12),
        E("piece", cue(11, "why", -2), name="king_sad", ll=MAD, dx=-150, dy=110, ang=-3),
        E("note", cue(11, "why", 4), ll=MAD, dx=-355, dy=-20, text="oops.", size=62, ang=-6),
        E("sheet", cue(11, "speaks", -4), x=540, y=1345, w=800, h=220, seed=90, ang=0.8),
        E("title", cue(11, "speaks", -2), x=540, y=1254, text="BRAZIL SPEAKS", size=46, font="serifb", cps=1.4, anchor="mt"),
        E("ransom", cue(11, "portuguese", -2), x=540, y=1380, text="PORTUGUESE.", size=60, seed=6, every=2),
        E("ink", cue(11, "portuguese", 12), pts=[(210, 1430), (540, 1424), (870, 1432)], w=20, color=YEL, style="highlight", dur=10),
    ]
    els += card(11, [("One line,", s11 + 4), ("500 years later.", cue(11, "1494", -2))], DUR + 1)

    els = [e for e in els if e.get("until", 1) > 0]
    for i, e in enumerate(els):
        e["id"] = ("m", i)

    for e in els:
        k, at = e["kind"], e["at"]
        if e.get("silent"):
            continue
        if k in ("piece", "clip") and e.get("slap", True):
            sfx("slap", at, 0.45)
        elif k in ("sheet", "fig"):
            sfx("slap", at, 0.35)
        elif k == "title":
            sfx("type", at, 0.45)
        elif k == "note":
            sfx("marker", at, 0.55)
        elif k == "ink":
            sfx("scribble" if e.get("style") == "highlight" else "marker", at, 0.35 if e.get("style") == "highlight" else 0.45)
        elif k == "mover":
            sfx("slide", at, 0.5)
        elif k == "ransom":
            for i, ch in enumerate(e["text"]):
                if ch not in " .,":
                    sfx("slap", at + i * e.get("every", 3), 0.38)
    for (f0, a), (f1, b) in zip(KEYS, KEYS[1:]):
        if a != b and f1 - f0 < 40:
            sfx("slide", f0, 0.35)
    sfx("scribble", cue(0, "brazil", -2), 0.4)
    return els


ELS = []


def frame(f):
    global PAPER, SPECKS, ELS
    if PAPER is None:
        PAPER = make_paper()
        SPECKS = [make_specks(s) for s in (1, 2, 3)]
    sf = (f // 2) * 2
    c = cam(sf)
    cv = np.empty((H, W, 3), np.float32)
    draw_map(cv, c, sf)
    for el in ELS:
        draw_el(el, cv, sf, c)
    cv *= PAPER[..., None]
    cv *= SPECKS[(f // 8) % 3][..., None] * 0.35 + 0.65
    return np.clip(cv, 0, 255).astype(np.uint8)


def setup():
    global ELS
    ELS = build()
