"""The Line That Split a Continent (Treaty of Tordesillas 1494 & Zaragoza 1529) - 16:9 2.2-min map documentary."""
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
ZAR = (-0.88, 41.65)
SEV = (-5.98, 37.39)
MAD = (-3.70, 40.42)
ROME = (12.50, 41.90)
CV = (-23.51, 14.93)
BAH = (-74.53, 24.05)
PORTO = (-39.06, -16.45)
STRAIT = (-70.90, -53.16)
CEBU_W = (123.89 - 360.0, 10.32)
MOL_W = (127.38 - 360.0, 0.79)
MOL_E = (127.38, 0.79)
CEBU_E = (123.89, 10.32)
HOPE = (18.47, -34.36)
COL_SAC = (-57.84, -34.47)
CUSCO = (-71.97, -13.53)
MEX = (-99.13, 19.43)
BRA_C = (-51.0, -11.5)

# Meridians
LON_100 = -30.0     # 1493 Inter caetera (~100 leagues west of Cape Verde)
LON_370 = -46.5     # 1494 Tordesillas (~370 leagues west of Cape Verde)
LON_ZAR = 144.4     # 1529 Zaragoza (~17 deg / 297.5 leagues east of Moluccas)


# ------------------------------------------------------------------ camera
def C(lon, lat, z):
    x, y = A.M(lon, lat)
    return (x, y, z)


BR0 = C(-57.0, -12.0, 0.72)
BR1 = C(-57.0, -12.0, 0.78)
ATL_WIDE = C(-40.0, 22.0, 0.56)
AFR_ROUTE = C(-6.0, 24.0, 0.58)
ROME_ATL = C(-6.0, 26.0, 0.72)
ATL_SPLIT = C(-30.0, 16.0, 0.60)
LISBON = C(-13.0, 22.0, 0.76)
TORD_CAM = C(-5.5, 39.8, 1.65)
ATL_370 = C(-35.0, 14.0, 0.62)
BRA_SLICE = C(-44.0, -11.0, 1.00)
PORTO_CAM = C(-38.0, -15.5, 1.25)
COAST_CAM = C(-46.0, -14.0, 0.92)
SEV_OUT = C(-38.0, 12.0, 0.45)
STRAIT_CAM = C(-72.0, -42.0, 0.78)
PAC_WIDE = C(-152.0, -6.0, 0.38)
CEBU_W_CAM = C(-228.0, 8.0, 0.88)
MOL_W_CAM = C(-226.0, 4.0, 0.90)
IND_WIDE = C(54.0, -2.0, 0.38)
MOL_E_CAM = C(132.0, 4.0, 0.82)
ZAR_CAM = C(-2.0, 40.5, 1.55)
ZAR_LINE_CAM = C(130.0, 6.0, 0.76)
BRA_EXP = C(-54.0, -12.0, 0.78)
MADRID_WIDE = C(-26.0, 16.0, 0.46)
MADRID_CAM = C(-5.0, 39.8, 1.45)
S_AMER_1750 = C(-56.0, -16.0, 0.74)
URUGUAY_CAM = C(-56.0, -24.0, 0.84)
EMPIRES_CAM = C(-84.0, 8.0, 0.44)
FINAL_WIDE = C(-40.0, 6.0, 0.46)
FINAL_WIDE2 = C(-40.0, 6.0, 0.49)

KEYS = [
    (0, BR0),
    (STARTS[1] - 6, BR1),
    (STARTS[1] + 22, ATL_WIDE),
    (STARTS[2] - 4, ATL_WIDE),
    (STARTS[2] + 20, AFR_ROUTE),
    (STARTS[3] - 4, AFR_ROUTE),
    (STARTS[3] + 18, ROME_ATL),
    (STARTS[4] - 4, ROME_ATL),
    (STARTS[4] + 18, ATL_SPLIT),
    (STARTS[5] - 4, ATL_SPLIT),
    (STARTS[5] + 18, LISBON),
    (STARTS[6] - 4, LISBON),
    (STARTS[6] + 22, TORD_CAM),
    (STARTS[7] - 4, TORD_CAM),
    (STARTS[7] + 20, ATL_370),
    (STARTS[8] - 4, ATL_370),
    (STARTS[8] + 22, BRA_SLICE),
    (STARTS[9] - 4, BRA_SLICE),
    (STARTS[9] + 18, PORTO_CAM),
    (STARTS[10] - 4, PORTO_CAM),
    (STARTS[10] + 16, COAST_CAM),
    (STARTS[11] - 4, COAST_CAM),
    (STARTS[11] + 22, SEV_OUT),
    (STARTS[12] - 4, SEV_OUT),
    (STARTS[12] + 24, STRAIT_CAM),
    (cue(12, "pacific", -4), PAC_WIDE),
    (STARTS[13] - 6, CEBU_W_CAM),
    (cue(13, "moluccas", -8), MOL_W_CAM),
    (cue(13, "returned", -8), IND_WIDE),
    (STARTS[14] - 2, SEV_OUT),
    (STARTS[14] + 12, IND_WIDE),
    (STARTS[14] + 28, MOL_E_CAM),
    (STARTS[15] - 4, MOL_E_CAM),
    (STARTS[15] + 16, IND_WIDE),
    (STARTS[15] + 34, ZAR_CAM),
    (cue(15, "second", -6), IND_WIDE),
    (cue(15, "2975", -4), ZAR_LINE_CAM),
    (STARTS[17] - 4, ZAR_LINE_CAM),
    (STARTS[17] + 20, IND_WIDE),
    (STARTS[17] + 40, BRA_EXP),
    (STARTS[18] - 4, BRA_EXP),
    (STARTS[18] + 20, MADRID_WIDE),
    (cue(18, "madrid", -6), MADRID_CAM),
    (STARTS[19] - 4, MADRID_CAM),
    (STARTS[19] + 22, S_AMER_1750),
    (STARTS[20] - 4, S_AMER_1750),
    (STARTS[20] + 18, URUGUAY_CAM),
    (STARTS[21] - 4, URUGUAY_CAM),
    (STARTS[21] + 20, EMPIRES_CAM),
    (STARTS[22] - 4, EMPIRES_CAM),
    (STARTS[22] + 24, FINAL_WIDE),
    (DUR, FINAL_WIDE2),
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

    # Beat 0 hook: Brazil paints yellow S -> N, clears at Beat 1 flashback
    t_hook = cue(0, "brazil", -2)
    t_flash = STARTS[1] + 8
    if t_hook <= f < t_flash:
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

    # Beat 8+: Eastern Tordesillas slice paints yellow S -> N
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

    # Beat 17+: Expeditions push west -> western Brazil sweeps E -> W
    t_push = cue(17, "pushed", -2)
    if f >= t_push:
        p = min(1.0, (f - t_push) / 20.0)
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
        if x < -600 or x > W + 600 or y < -600 or y > H + 600:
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
    """16:9 top-left title card matching the reference collage."""
    s = STARTS[b]
    h = h or (90 + len(lines) * 78 + (95 if note else 0))
    els = [
        E("sheet", s, x=330, y=40 + h / 2, w=560, h=h, seed=80 + b, ang=-1.2, until=until),
        E("fig", s + 2, x=110, y=72, text=fig or f"FIG. {b + 1:02d}", until=until),
    ]
    for i, (text, at) in enumerate(lines):
        els.append(E("title", at, x=78, y=100 + i * 78, text=text, size=68, until=until))
    if note:
        els.append(E("note", note[1], x=90, y=100 + len(lines) * 78 + 4, text=note[0], size=70, ang=-3, until=until))
    return els


def build():
    global MIPS, YA, YA_TORD, YA_WEST, YS
    base.build_pieces()
    for name, pic, sc, kw in [
        ("king_smug", fg.king("smug"), 0.34, {}),
        ("king_sad", fg.king("sad"), 0.36, {}),
        ("king_pt", fg.king("sad"), 0.34, {}),
        ("crown_m", fg.crown(), 0.48, {}),
        ("bag_full", fg.money_bag(False), 0.56, {}),
        ("caravel_w", fg.caravel("west"), 0.34, {}),
        ("caravel_e", fg.caravel("east"), 0.34, {}),
        ("caravel_lg", fg.caravel("west"), 0.42, {}),
        ("scroll_xs", fg.papal_scroll(), 0.25, {}),
        ("treaty_m", fg.declaration(), 0.30, dict(ht=False, tint=CREAM)),
        ("treaty_xs", fg.declaration(), 0.18, dict(ht=False, tint=CREAM)),
        ("quill_m", fg.quill(), 0.42, {}),
        ("divider_m", fg.compass_divider(), 0.52, {}),
        ("flag_pt", fg.banner_flag(), 0.42, {}),
    ]:
        P[name] = base.piece_from(pic, sc, **kw)

    MIPS, YA, YS = atlas.build()
    x_cut = int(round(A.M(LON_370, 0)[0] * 0.5))
    YA_TORD = YA.copy()
    YA_TORD[:, :x_cut] = 0
    YA_WEST = YA.copy()
    YA_WEST[:, x_cut:] = 0

    els = []

    # ---- Beat 0: Brazil speaks Portuguese. Almost every other country in South America speaks Spanish.
    e0 = STARTS[1]
    els += [
        E("ink", cue(0, "almost", 0), path=[(-62, -16), (-68, -17), (-73, -15)], arrow=True, head=22, w=5, dur=10, until=e0),
        E("note", cue(0, "speaks", 0, nth=1), ll=(-74, -22), dx=-10, dy=45, text="spanish.", size=62, ang=-4, until=e0),
        E("note", cue(0, "spanish", -4), ll=(-36, -8), dx=60, dy=-20, text="why?", size=74, ang=5, until=e0),
    ]
    els += card(0, [("Brazil speaks", 4), ("Portuguese.", cue(0, "portuguese", -4))], e0)
    els += [
        E("ink", cue(0, "portuguese", 8), pts=[(76, 248), (280, 244), (440, 250)], w=28, color=YEL, style="highlight", dur=8, until=e0),
    ]

    # ---- Beat 1: The reason starts in 1492, when Christopher Columbus sailed west for Spain.
    e1 = STARTS[2]; s1 = STARTS[1]
    voyage_col = [(SEV[0], SEV[1]), (-22, 30), (-48, 25), BAH]
    els += [
        E("ransom", cue(1, "1492", -4), x=1420, y=830, text="1492", size=124, seed=5, every=4, until=e1),
        E("ink", cue(1, "sailed", -4), path=voyage_col, dashed=True, w=5, dur=cue(1, "spain", 2) - cue(1, "sailed", -4), arrow=True, until=e1),
        E("mover", cue(1, "sailed", -4), end=cue(1, "spain", 2), name="caravel_w", path=voyage_col, upright=True, until=e1),
        E("fig", cue(1, "spain", -4), ll=BAH, dx=110, dy=-70, text="1492 LANDFALL", size=24, until=e1),
        E("note", cue(1, "spain", 2), ll=BAH, dx=120, dy=40, text="land!", size=72, ang=-5, until=e1),
    ]
    els += card(1, [("1492:", s1 + 4), ("Columbus sails.", cue(1, "columbus", -4))], e1)

    # ---- Beat 2: Portugal had already spent decades exploring Africa's coast, and both kingdoms claimed the new Atlantic routes.
    e2 = STARTS[3]; s2 = STARTS[2]
    afr_route = [LIS, (-18, 28), (-19, 14), (-8, 3), (6, -2)]
    els += [
        E("ink", cue(2, "exploring", -4), path=afr_route, dashed=True, w=5, dur=16, arrow=True, until=e2),
        E("piece", cue(2, "portugal", -2), name="king_pt", ll=LIS, dx=-200, dy=20, ang=-4, until=e2),
        E("fig", cue(2, "portugal", 2), ll=LIS, dx=-200, dy=170, text="PORTUGAL", size=24, until=e2),
        E("piece", cue(2, "claimed", -2), name="king_smug", ll=MAD, dx=210, dy=20, ang=4, until=e2),
        E("fig", cue(2, "claimed", 2), ll=MAD, dx=210, dy=170, text="SPAIN", size=24, until=e2),
        E("note", cue(2, "atlantic", -2), ll=(-18, 26), dx=-80, dy=-20, text="ours!", size=72, ang=-4, until=e2),
    ]
    els += card(2, [("Two rivals,", s2 + 4), ("one ocean.", cue(2, "claimed", -4))], e2)

    # ---- Beat 3: In May 1493, Pope Alexander VI tried to settle it, drawing a line 100 leagues west of Cape Verde.
    e3 = STARTS[4]; s3 = STARTS[3]
    line_100 = [(LON_100, 54.0), (LON_100, -40.0)]
    els += [
        E("ink", cue(3, "pope", -2), circle=ROME, r=(40, 30), seed=4, w=5, dur=8, until=e3),
        E("fig", cue(3, "pope", 2), ll=ROME, dx=0, dy=60, text="ROME", size=24, until=e3),
        E("mover", cue(3, "settle", -2), end=cue(3, "drawing", 4), name="scroll_xs", path=[ROME, (-5, 30), CV], upright=True, until=cue(3, "drawing", 6)),
        E("ink", cue(3, "cape", -4), circle=CV, r=(38, 30), seed=6, w=5, dur=8, until=STARTS[6]),
        E("fig", cue(3, "cape", 0), ll=CV, dx=130, dy=40, text="CAPE VERDE", size=24, until=STARTS[6]),
        E("ink", cue(3, "line", -2), path=line_100, dashed=True, w=6, dur=14, until=STARTS[6]),
        E("fig", cue(3, "100", 0), ll=(LON_100, 32.0), dx=165, dy=0, text="100 LEAGUES (1493)", size=24, until=STARTS[5]),
    ]
    els += card(3, [("May 1493:", s3 + 4), ("100 leagues.", cue(3, "100", -4))], e3)

    # ---- Beat 4: Spain got everything west of that line. Portugal got the east.
    e4 = STARTS[5]; s4 = STARTS[4]
    els += [
        E("ink", cue(4, "west", -4), path=[(LON_100 - 2, 18), (-44, 19), (-58, 18)], arrow=True, head=28, w=6, dur=10, until=e4),
        E("fig", cue(4, "west", 0), ll=(-48, 22), dx=0, dy=-36, text="SPAIN (WEST)", size=26, until=e4),
        E("ink", cue(4, "east", -4), path=[(LON_100 + 2, 18), (-16, 19), (-3, 18)], arrow=True, head=28, w=6, dur=10, until=e4),
        E("fig", cue(4, "east", 0), ll=(-13, 22), dx=0, dy=-36, text="PORTUGAL (EAST)", size=26, until=e4),
    ]
    els += card(4, [("The split:", s4 + 4), ("east vs. west.", cue(4, "east", -6))], e4)

    # ---- Beat 5: Portugal's King John II hated the deal, wanting more ocean room to round Africa.
    e5 = STARTS[6]; s5 = STARTS[5]
    els += [
        E("piece", cue(5, "king", -4), name="king_pt", ll=LIS, dx=160, dy=40, ang=-3, until=e5),
        E("ink", cue(5, "hated", -2), cross=(LON_100, 22.0), r=28, w=8, dur=6, until=e5),
        E("note", cue(5, "hated", 4), ll=(LON_100, 14.0), dx=130, dy=30, text="too close!", size=68, ang=-5, until=e5),
        E("ink", cue(5, "round", -2), path=[LIS, (-18, 20), (-18, 0), (-5, -18)], arrow=True, head=24, w=5, dur=12, until=e5),
    ]
    els += card(5, [("John II:", s5 + 4), ("not enough room.", cue(5, "room", -4))], e5)

    # ---- Beat 6: On June 7, 1494, diplomats met in Tordesillas, Spain, and pushed the line further west.
    e6 = STARTS[7]; s6 = STARTS[6]
    els += [
        E("ink", cue(6, "tordesillas", -2), circle=TORD, r=(52, 38), seed=11, w=5, dur=10, until=e6),
        E("fig", cue(6, "tordesillas", 2), ll=TORD, dx=0, dy=-66, text="TORDESILLAS", size=24, until=e6),
        E("piece", cue(6, "pushed", -6), name="treaty_m", ll=TORD, dx=270, dy=40, ang=-5, until=e6),
        E("piece", cue(6, "pushed", -2), name="quill_m", ll=TORD, dx=370, dy=120, ang=16, until=e6),
        E("note", cue(6, "pushed", 2), ll=TORD, dx=230, dy=230, text="moved!", size=72, ang=-4, until=e6),
    ]
    els += card(6, [("Tordesillas,", s6 + 4), ("June 7, 1494.", cue(6, "1494", -4))], e6)

    # ---- Beat 7: The new boundary sat 370 leagues west of Cape Verde, roughly 2,100 kilometers into the Atlantic.
    e7 = STARTS[8]; s7 = STARTS[7]
    line_370 = [(LON_370, 56.0), (LON_370, -52.0)]
    els += [
        E("ink", cue(7, "370", 0), path=line_370, w=7, dur=14, until=STARTS[17]),
        E("ink", cue(7, "west", 0), path=[(LON_370, 44.0), (LON_370, -44.0)], w=26, color=YEL, style="highlight", dur=12, until=STARTS[17]),
        E("ink", cue(7, "370", -4), path=[CV, (-35, 16.5), (LON_370, 15.0)], dashed=True, arrow=True, head=22, w=5, dur=12, until=e7),
        E("piece", cue(7, "370", 0), name="divider_m", ll=(-35, 22), dx=0, dy=0, ang=8, until=e7),
        E("sheet", cue(7, "370", -2), x=1290, y=790, w=880, h=200, seed=55, ang=1.0, until=e7),
        E("ransom", cue(7, "370", 0), x=1290, y=790, text="370 LEAGUES", size=90, seed=4, every=2, until=e7),
        E("fig", cue(7, "2100", -2), x=1290, y=940, text="~2,100 KM WEST (APPROX. 46.5 W)", size=24, until=e7),
    ]
    els += card(7, [("The new line:", s7 + 4)], e7)

    # ---- Beat 8: Neither kingdom realized that shifted meridian sliced straight through the eastern bulge of South America.
    e8 = STARTS[9]; s8 = STARTS[8]
    els += [
        E("fig", cue(8, "sliced", 2), ll=(LON_370, -3.5), dx=130, dy=-30, text="1494 MERIDIAN", size=24, until=STARTS[11]),
        E("note", cue(8, "south", -2), ll=(-35, -12), dx=30, dy=10, text="surprise!", size=72, ang=-5, until=e8),
    ]
    els += card(8, [("One catch:", s8 + 4), ("South America.", cue(8, "south", -4))], e8)

    # ---- Beat 9: Six years later, on April 22, 1500, Pedro Alvares Cabral reached Porto Seguro and claimed the coast for Portugal.
    e9 = STARTS[10]; s9 = STARTS[9]
    ship_in = [(-22, -12), (-30, -14), PORTO]
    els += [
        E("mover", s9 + 8, end=cue(9, "reached", 2), name="caravel_lg", path=ship_in, upright=True, until=cue(9, "reached", 6)),
        E("ink", cue(9, "reached", -2), cross=PORTO, r=20, w=7, dur=6, until=e9),
        E("fig", cue(9, "reached", 2), ll=PORTO, dx=110, dy=52, text="PORTO SEGURO 1500", size=24, until=e9),
        E("piece", cue(9, "claimed", -2), name="flag_pt", ll=PORTO, dx=100, dy=-110, ang=4, until=e9),
    ]
    els += card(9, [("April 22, 1500:", cue(9, "april", -4)), ("Cabral lands.", cue(9, "cabral", -4))], e9)

    # ---- Beat 10: Early settlements clung to the shore, because everything west of that line legally belonged to Spain.
    e10 = STARTS[11]; s10 = STARTS[10]
    els += [
        E("fig", cue(10, "shore", -2), ll=(-38, -12), dx=110, dy=0, text="PORTUGUESE COAST", size=24, until=e10),
        E("fig", cue(10, "spain", -2), ll=(-58, -14), dx=0, dy=0, text="SPANISH CLAIM", size=24, until=e10),
        E("note", cue(10, "legally", -2), ll=(LON_370, -18), dx=130, dy=40, text="stay east!", size=68, ang=-4, until=e10),
    ]
    els += card(10, [("The border:", s10 + 4), ("coast only.", cue(10, "shore", -4))], e10)

    # ---- Beat 11: Then in 1519, Ferdinand Magellan sailed west from Seville to find a back door to Asia's Spice Islands.
    e11 = STARTS[12]; s11 = STARTS[11]
    mag_1 = [SEV, (-22, 20), (-34, -8), (-55, -36)]
    els += [
        E("ink", cue(11, "seville", -2), circle=SEV, r=(42, 32), seed=15, w=5, dur=8, until=e11),
        E("fig", cue(11, "seville", 2), ll=SEV, dx=120, dy=55, text="SEVILLE 1519", size=24, until=e11),
        E("ink", cue(11, "sailed", -2), path=mag_1, dashed=True, w=5, dur=24, arrow=True, until=STARTS[14]),
        E("mover", cue(11, "sailed", -2), end=e11 - 2, name="caravel_w", path=mag_1, upright=True, until=e11),
    ]
    els += card(11, [("1519:", s11 + 4), ("Magellan sails west.", cue(11, "magellan", -4))], e11)

    # ---- Beat 12: His fleet threaded South America's southern strait in 1520, crossed the Pacific, and reached the Philippines in 1521.
    e12 = STARTS[13]; s12 = STARTS[12]
    mag_pac = [(-55, -36), STRAIT, (-95, -42), (-145, -14), (-195, 4), CEBU_W]
    els += [
        E("ink", cue(12, "strait", -4), cross=STRAIT, r=20, w=7, dur=6, until=e12),
        E("fig", cue(12, "1520", -2), ll=STRAIT, dx=170, dy=20, text="STRAIT OF MAGELLAN 1520", size=22, until=e12),
        E("ink", cue(12, "pacific", -6), path=mag_pac, dashed=True, w=5, dur=cue(12, "1521", 0) - cue(12, "pacific", -6), arrow=True, until=STARTS[14]),
        E("mover", cue(12, "pacific", -6), end=cue(12, "1521", 2), name="caravel_w", path=mag_pac, upright=True, until=e12),
        E("ink", cue(12, "philippines", -2), circle=CEBU_W, r=(42, 34), seed=19, w=5, dur=8, until=STARTS[14]),
        E("fig", cue(12, "1521", -2), ll=CEBU_W, dx=120, dy=-55, text="PHILIPPINES 1521", size=24, until=STARTS[14]),
    ]
    els += card(12, [("1520-1521:", s12 + 4), ("across the Pacific.", cue(12, "pacific", -6))], e12)

    # ---- Beat 13: Magellan was killed there, yet one surviving ship, the Victoria, reached the Moluccas and returned to Spain in 1522.
    e13 = STARTS[14]; s13 = STARTS[13]
    vic_ret = [CEBU_E, MOL_E, (82, -16), HOPE, (-16, 4), SEV]
    els += [
        E("ink", cue(13, "killed", -2), cross=CEBU_W, r=24, w=7, dur=6, until=cue(13, "victoria", -2)),
        E("note", cue(13, "killed", 4), ll=CEBU_W, dx=100, dy=40, text="killed.", size=68, ang=-4, until=cue(13, "victoria", -2)),
        E("ink", cue(13, "moluccas", -4), circle=MOL_W, r=(46, 36), seed=23, w=5, dur=8, until=cue(13, "returned", -8)),
        E("fig", cue(13, "moluccas", 0), ll=MOL_W, dx=140, dy=45, text="MOLUCCAS", size=24, until=cue(13, "returned", -8)),
        E("ink", cue(13, "returned", -10), path=vic_ret, dashed=True, w=5, dur=cue(13, "1522", 0) - cue(13, "returned", -10), arrow=True, until=e13),
        E("mover", cue(13, "returned", -10), end=cue(13, "1522", 2), name="caravel_w", path=vic_ret, upright=True, until=e13),
        E("fig", cue(13, "1522", -2), ll=SEV, dx=-120, dy=60, text="VICTORIA RETURNS 1522", size=24, until=e13),
    ]
    els += card(13, [("1522:", s13 + 4), ("first circumnavigation.", cue(13, "victoria", -4))], e13)

    # ---- Beat 14: Now Spain and Portugal collided on the opposite side of the globe, both claiming the Moluccas.
    e14 = STARTS[15]; s14 = STARTS[14]
    els += [
        E("ink", cue(14, "collided", -4), circle=MOL_E, r=(48, 38), seed=25, w=6, dur=10, until=STARTS[17]),
        E("fig", cue(14, "moluccas", -4), ll=MOL_E, dx=0, dy=135, text="SPICE ISLANDS (MOLUCCAS)", size=24, until=STARTS[17]),
        E("piece", cue(14, "collided", 0), name="king_smug", ll=MOL_E, dx=-240, dy=-30, ang=-4, until=e14),
        E("piece", cue(14, "claiming", -4), name="king_pt", ll=MOL_E, dx=240, dy=-30, ang=4, until=e14),
        E("clip", cue(14, "opposite", -2), x=1540, y=260, w=420, seed=71, ang=2.5, scale=1.08,
          head="Clove Clash", dek="Two crowns claim the Spice Islands",
          body="After Magellan's expedition reached the Moluccas, Castile and Portugal argued over where the 1494 meridian fell on the far side of the world.",
          until=e14),
        E("note", cue(14, "claiming", 2), ll=MOL_E, dx=-60, dy=-220, text="ours!", size=72, ang=-5, until=e14),
    ]
    els += card(14, [("The reaction:", s14 + 4)], e14, h=300, note=("both claimed it.", cue(14, "both", -2)))

    # ---- Beat 15: On April 22, 1529, they signed the Treaty of Zaragoza, drawing a second line 297.5 leagues east of the islands.
    e15 = STARTS[16]; s15 = STARTS[15]
    line_zar = [(LON_ZAR, 48.0), (LON_ZAR, -44.0)]
    els += [
        E("ink", cue(15, "zaragoza", -4), circle=ZAR, r=(46, 34), seed=27, w=5, dur=8, until=cue(15, "second", -6)),
        E("fig", cue(15, "zaragoza", 0), ll=ZAR, dx=0, dy=-60, text="ZARAGOZA 1529", size=24, until=cue(15, "second", -6)),
        E("piece", cue(15, "signed", -4), name="treaty_m", ll=ZAR, dx=260, dy=40, ang=-4, until=cue(15, "second", -6)),
        E("piece", cue(15, "signed", 0), name="quill_m", ll=ZAR, dx=350, dy=110, ang=16, until=cue(15, "second", -6)),
        E("ink", cue(15, "2975", -4), path=line_zar, w=7, dur=12, until=STARTS[17]),
        E("ink", cue(15, "leagues", 0), path=[(LON_ZAR, 38.0), (LON_ZAR, -38.0)], w=26, color=YEL, style="highlight", dur=10, until=STARTS[17]),
        E("fig", cue(15, "east", 0), ll=(LON_ZAR, 12.0), dx=170, dy=0, text="297.5 LEAGUES EAST (1529)", size=24, until=e15),
    ]
    els += card(15, [("April 22, 1529:", cue(15, "april", -4)), ("Treaty of Zaragoza.", cue(15, "zaragoza", -4))], e15)

    # ---- Beat 16: Portugal paid Spain 350,000 gold ducats to keep the Spice Islands.
    e16 = STARTS[17]; s16 = STARTS[16]
    els += [
        E("piece", cue(16, "paid", -2), name="bag_full", ll=MOL_E, dx=220, dy=-120, ang=6, until=e16),
        E("sheet", cue(16, "350000", -4), x=1140, y=820, w=880, h=200, seed=58, ang=1.0, until=e16),
        E("ransom", cue(16, "350000", 0), x=1140, y=820, text="350,000 DUCATS", size=78, seed=7, every=2, until=e16),
        E("ink", cue(16, "ducats", 4), pts=[(760, 890), (1140, 884), (1520, 892)], w=24, color=YEL, style="highlight", dur=10, until=e16),
        E("note", cue(16, "keep", -2), ll=MOL_E, dx=350, dy=-220, text="sold!", size=72, ang=-5, until=e16),
    ]
    els += card(16, [("The price:", s16 + 4)], e16)

    # ---- Beat 17: Back in South America, Portuguese expeditions pushed far west of the 1494 line into the Amazon and interior.
    e17 = STARTS[18]; s17 = STARTS[17]
    els += [
        E("ink", cue(17, "pushed", -4), path=[(-44, -5), (-54, -4), (-66, -3)], arrow=True, head=24, w=6, dur=12, until=STARTS[19]),
        E("ink", cue(17, "west", -2), path=[(-45, -13), (-55, -13), (-64, -12)], arrow=True, head=24, w=6, dur=12, until=STARTS[19]),
        E("ink", cue(17, "amazon", -2), path=[(-46, -21), (-53, -20), (-58, -18)], arrow=True, head=22, w=6, dur=10, until=STARTS[19]),
        E("note", cue(17, "interior", -4), ll=(-60, -9), dx=-60, dy=-90, text="way past!", size=70, ang=-5, until=e17),
    ]
    els += card(17, [("17th-18th c.:", s17 + 4), ("pushing west.", cue(17, "pushed", -4))], e17)

    # ---- Beat 18: In 1749, diplomat Alexandre de Gusmao brought a detailed map to Madrid to prove settlers already lived there.
    e18 = STARTS[19]; s18 = STARTS[18]
    map_flight = [(-48, -14), (-28, 12), MAD]
    els += [
        E("mover", cue(18, "brought", -4), end=cue(18, "madrid", 2), name="treaty_xs", path=map_flight, upright=True, until=cue(18, "madrid", 4)),
        E("ink", cue(18, "brought", -4), path=map_flight, dashed=True, w=4, dur=24, until=e18),
        E("ink", cue(18, "madrid", -2), circle=MAD, r=(46, 34), seed=31, w=5, dur=8, until=e18),
        E("fig", cue(18, "madrid", 2), ll=MAD, dx=0, dy=-60, text="MADRID 1749", size=24, until=e18),
        E("piece", cue(18, "map", -2), name="treaty_m", ll=MAD, dx=260, dy=40, ang=-4, until=e18),
        E("fig", cue(18, "gusmao", -2), ll=MAD, dx=260, dy=200, text="MAP OF THE COURTS", size=22, until=e18),
    ]
    els += card(18, [("1749:", s18 + 4), ("Map of the Courts.", cue(18, "map", -4))], e18)

    # ---- Beat 19: Under the 1750 Treaty of Madrid, actual settlement replaced the old meridian.
    e19 = STARTS[20]; s19 = STARTS[19]
    els += [
        E("ink", cue(19, "replaced", -4), path=[(LON_370, 8.0), (LON_370, -34.0)], dashed=True, w=5, dur=10, until=e19),
        E("ink", cue(19, "replaced", 0), cross=(LON_370, -10.0), r=26, w=8, dur=6, until=e19),
        E("ink", cue(19, "old", -2), cross=(LON_370, -22.0), r=26, w=8, dur=6, until=e19),
        E("clip", cue(19, "actual", -4), x=1450, y=380, w=420, seed=79, ang=2.0, scale=1.22,
          head="Treaty of Madrid", dek="Settlement replaces the 1494 line",
          body="Signed in 1750, the treaty applied the principle of effective possession, recognizing Portuguese control across the Amazon and western Brazil.",
          until=e19),
    ]
    els += card(19, [("1750 Treaty:", s19 + 4), ("line erased.", cue(19, "replaced", -4))], e19)

    # ---- Beat 20: Portugal gave up a coastal outpost in Uruguay, and Spain recognized Portugal's vast interior.
    e20 = STARTS[21]; s20 = STARTS[20]
    els += [
        E("ink", cue(20, "uruguay", -4), cross=COL_SAC, r=22, w=7, dur=6, until=e20),
        E("fig", cue(20, "uruguay", 0), ll=COL_SAC, dx=160, dy=20, text="COLONIA DO SACRAMENTO", size=22, until=e20),
        E("ink", cue(20, "interior", -4), circle=BRA_C, r=(190, 170), seed=33, w=6, dur=12, until=e20),
        E("note", cue(20, "interior", 2), ll=BRA_C, dx=10, dy=0, text="kept!", size=74, ang=-5, until=e20),
    ]
    els += card(20, [("The swap:", s20 + 4), ("1 outpost for Brazil.", cue(20, "interior", -4))], e20)

    # ---- Beat 21: Spain kept the silver lands of Peru and Mexico. Portugal kept half a continent.
    e21 = STARTS[22]; s21 = STARTS[21]
    els += [
        E("ink", cue(21, "peru", -2), cross=CUSCO, r=20, w=7, dur=6, until=e21),
        E("fig", cue(21, "peru", 2), ll=CUSCO, dx=-110, dy=0, text="PERU", size=24, until=e21),
        E("ink", cue(21, "mexico", -2), cross=MEX, r=20, w=7, dur=6, until=e21),
        E("fig", cue(21, "mexico", 2), ll=MEX, dx=110, dy=0, text="MEXICO", size=24, until=e21),
        E("ink", cue(21, "continent", -4), circle=BRA_C, r=(170, 150), seed=37, w=6, dur=12, until=e21),
        E("fig", cue(21, "continent", 0), ll=BRA_C, dx=190, dy=0, text="PORTUGUESE BRAZIL", size=24, until=e21),
    ]
    els += card(21, [("The result:", s21 + 4), ("a divided continent.", cue(21, "continent", -4))], e21)

    # ---- Beat 22: Payoff — All because two kingdoms drew one line across an ocean they had barely mapped.
    s22 = STARTS[22]
    els += [
        E("ink", cue(22, "one", -4), path=[(LON_370, 48.0), (LON_370, -44.0)], w=7, dur=12),
        E("ink", cue(22, "line", -2), circle=BRA_C, r=(175, 160), seed=41, w=6, dur=12),
        E("piece", cue(22, "two", -2), name="king_sad", ll=MAD, dx=80, dy=70, ang=-3),
        E("note", cue(22, "barely", -2), ll=MAD, dx=-150, dy=-20, text="oops.", size=70, ang=-6),
        E("sheet", cue(22, "ocean", -6), x=1140, y=890, w=940, h=240, seed=90, ang=0.8),
        E("title", cue(22, "ocean", -2), x=1140, y=795, text="ONE LINE SPLIT", size=54, font="serifb", cps=1.4, anchor="mt"),
        E("ransom", cue(22, "mapped", -8), x=1140, y=920, text="HALF A CONTINENT.", size=68, seed=6, every=2),
        E("ink", cue(22, "mapped", 8), pts=[(740, 978), (1140, 972), (1540, 980)], w=22, color=YEL, style="highlight", dur=10),
    ]
    els += card(22, [("1494:", s22 + 4), ("the line that stuck.", cue(22, "line", -4))], DUR + 1)

    els = [e for e in els if e.get("until", 1) > 0]
    for i, e in enumerate(els):
        e["id"] = ("m", i)

    # Clean, sparse SFX assignments (no noise spam!)
    for e in els:
        k, at = e["kind"], e["at"]
        if e.get("silent"):
            continue
        if k in ("piece", "clip") and e.get("slap", True):
            sfx("slap", at, 0.45)
        elif k in ("sheet", "fig"):
            sfx("slap", at, 0.30)
        elif k == "title":
            sfx("type", at, 0.35)
        elif k == "note":
            sfx("marker", at, 0.45)
        elif k == "ink":
            sfx("scribble" if e.get("style") == "highlight" else "marker", at, 0.30 if e.get("style") == "highlight" else 0.38)
        elif k == "mover":
            sfx("slide", at, 0.42)
        elif k == "ransom":
            for i, ch in enumerate(e["text"]):
                if i % 2 == 0 and ch not in " .,":
                    sfx("slap", at + i * e.get("every", 3), 0.32)
    for (f0, a), (f1, b) in zip(KEYS, KEYS[1:]):
        if a != b and f1 - f0 < 28:
            sfx("slide", f0, 0.28)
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
