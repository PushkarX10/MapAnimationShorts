"""Engraved world map (wrapping smoothly across 180 deg) for the Tordesillas & Zaragoza 16:9 story.
Coastlines come from Natural Earth 1:50m (public domain), so they are approximations at this scale."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import math, json
import numpy as np, cv2
from PIL import Image, ImageDraw
from lib import INK, BOARD, YEL, font

LON0, LON1, LAT0, LAT1 = -285.0, 175.0, -70.0, 74.0
COS = math.cos(math.radians(20))
K = 27.5                                              # ~47.1 MP total
MW = int(round((LON1 - LON0) * COS * K))
MH = int(round((LAT1 - LAT0) * K))
SEAM_W = (-180.0 - LON0) * COS * K


def wrap(lon):
    return lon


def M(lon, lat):
    return ((lon - LON0) * COS * K, (LAT1 - lat) * K)


CITIES = {
    "lisbon": (-9.14, 38.72),
    "tordesillas": (-5.00, 41.50),
    "zaragoza": (-0.88, 41.65),
    "seville": (-5.98, 37.39),
    "madrid": (-3.70, 40.42),
    "rome": (12.50, 41.90),
    "capeverde": (-23.51, 14.93),
    "bahamas": (-74.53, 24.05),
    "portoseguro": (-39.06, -16.45),
    "strait": (-70.90, -53.16),
    "cebu": (123.89 - 360.0, 10.32),
    "moluccas_w": (127.38 - 360.0, 0.79),
    "moluccas_e": (127.38, 0.79),
    "goodhope": (18.47, -34.36),
    "cusco": (-71.97, -13.53),
    "mexico": (-99.13, 19.43),
}


def _rings(holes=False):
    """Land rings in map px; eastern-hemisphere rings > 100E also tile at -360 for seamless Pacific crossing."""
    land = json.load(open(os.path.join(HERE, "geo/ne_50m_land.geojson")))
    out = []
    for ft in land["features"]:
        g = ft["geometry"]
        polys = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        for poly in polys:
            for ring in (poly[1:] if holes else poly[:1]):
                r0 = np.array(ring, np.float64)
                if r0[:, 1].max() < LAT0 - 4 or r0[:, 1].min() > LAT1 + 4:
                    continue
                shifts = [0.0]
                if r0[:, 0].max() > 100.0:
                    shifts.append(-360.0)
                for sh in shifts:
                    rr = r0.copy()
                    rr[:, 0] += sh
                    if rr[:, 0].max() < LON0 - 5 or rr[:, 0].min() > LON1 + 5:
                        continue
                    x = (rr[:, 0] - LON0) * COS * K
                    y = (LAT1 - rr[:, 1]) * K
                    out.append(np.stack([x, y], 1))
    return out


def _brazil():
    c = json.load(open(os.path.join(HERE, "geo/ne_50m_admin_0_countries.geojson")))
    br = [f for f in c["features"] if f["properties"]["ADMIN"] == "Brazil"][0]["geometry"]
    polys = [br["coordinates"]] if br["type"] == "Polygon" else br["coordinates"]
    out = []
    for poly in polys:
        ring = np.array(poly[0], np.float64)
        out.append(np.stack([(ring[:, 0] - LON0) * COS * K, (LAT1 - ring[:, 1]) * K], 1))
    return out


def _borders():
    """Only Iberian Peninsula borders (Portugal-Spain and Spain-France)."""
    b = json.load(open(os.path.join(HERE, "geo/ne_50m_admin_0_boundary_lines_land.geojson")))
    out = []
    for ft in b["features"]:
        g = ft["geometry"]
        lines = [g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]
        for ln in lines:
            a = np.array(ln, np.float64)
            if a[:, 0].min() >= -10.5 and a[:, 0].max() <= 5.0 and a[:, 1].min() >= 35.0 and a[:, 1].max() <= 44.5:
                out.append(np.stack([(a[:, 0] - LON0) * COS * K, (LAT1 - a[:, 1]) * K], 1))
    return out


def build(cache=None):
    cache = cache or os.path.join(HERE, "atlas_cache")
    os.makedirs(cache, exist_ok=True)
    f0 = f"{cache}/map0.png"
    if os.path.exists(f0):
        return load(cache)
    w, h = MW, MH
    rings = _rings()
    land = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(land)
    for r in rings:
        d.polygon([tuple(p) for p in r], fill=255)
    hl = _rings(True)
    for r in hl:
        d.polygon([tuple(p) for p in r], fill=0)
    land = np.asarray(land) > 127

    br = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(br)
    for r in _brazil():
        d.polygon([tuple(p) for p in r], fill=255)
    col = (np.asarray(br) > 127) & land

    inkm = np.zeros((h, w), np.float32)
    dist = cv2.distanceTransform((~land).astype(np.uint8), cv2.DIST_L2, 5)
    for d0, wd in [(6, 1.8), (14, 1.4), (24, 1.2), (36, 1.0)]:
        inkm = np.maximum(inkm, np.clip(1 - np.abs(dist - d0) / wd, 0, 1) * 0.85)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    wav = np.abs(((yy + 3.2 * np.sin(xx / 36)) % 18) - 9) < 0.9
    inkm = np.maximum(inkm, wav * (dist > 48) * 0.40)
    del wav, dist
    h1 = np.abs(((xx + yy) % 10) - 5.0) < 1.0
    inkm = np.maximum(inkm, col * h1 * 0.65)
    del h1
    h2 = np.abs(((xx - yy) % 10) - 5.0) < 0.9
    inkm = np.maximum(inkm, col * h2 * 0.40)
    del h2
    inkm = np.maximum(inkm, (land & ~col) * (np.abs(((xx + yy * 0.3) % 18) - 9) < 0.85) * 0.36)
    del xx, yy

    im = Image.fromarray((inkm * 255).astype(np.uint8))
    del inkm
    d = ImageDraw.Draw(im)

    def dash(q, wd, on_len=16, period=30):
        res = np.asarray(q, np.float64)
        seg = np.hypot(*np.diff(res, axis=0).T)
        L = np.concatenate([[0], np.cumsum(seg)])
        s = np.arange(0, L[-1], 2.0)
        px, py = np.interp(s, L, res[:, 0]), np.interp(s, L, res[:, 1])
        on = (s % period) < on_len
        for i in range(1, len(s)):
            if on[i]:
                d.line([(px[i - 1], py[i - 1]), (px[i], py[i])], fill=255, width=wd)

    # 10-degree graticule
    for lon in range(int(LON0), int(LON1) + 1, 10):
        dash([M(lon, LAT0), M(lon, LAT1)], 2)
    for lat in range(-60, 71, 10):
        dash([M(LON0, lat), M(LON1, lat)], 2)

    # coastlines, skipping artificial segments on the 180th meridian seam
    for r in rings + hl:
        if len(r) < 4:
            continue
        q = np.vstack([r, r[:1]])
        wd = 5 if np.ptp(r[:, 0]) > 45 else 3
        seam = np.abs(q[:, 0] - SEAM_W) < 1.5
        cut = seam[:-1] & seam[1:]
        run = [tuple(q[0])]
        for i in range(len(q) - 1):
            if cut[i]:
                if len(run) > 1:
                    d.line(run, fill=255, width=wd, joint="curve")
                run = [tuple(q[i + 1])]
            else:
                run.append(tuple(q[i + 1]))
        if len(run) > 1:
            d.line(run, fill=255, width=wd, joint="curve")

    for b in _borders():
        dash([tuple(p) for p in b], 3)

    for c in CITIES.values():
        x, y = M(*c)
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=255)

    # compass roses (Atlantic + Pacific)
    for rlon, rlat in [(-22, -26), (-152, -18)]:
        cx, cy = M(rlon, rlat)
        R = 115
        d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=255, width=3)
        d.ellipse([cx - R * .8, cy - R * .8, cx + R * .8, cy + R * .8], outline=255, width=2)
        for k in range(8):
            a = k * math.pi / 4 - math.pi / 2
            rr = R * (1.28 if k % 2 == 0 else 0.8)
            tip = (cx + math.cos(a) * rr, cy + math.sin(a) * rr)
            l = (cx + math.cos(a + 0.35) * R * .2, cy + math.sin(a + 0.35) * R * .2)
            r_ = (cx + math.cos(a - 0.35) * R * .2, cy + math.sin(a - 0.35) * R * .2)
            d.polygon([tip, l, (cx, cy)], fill=255)
            d.line([tip, r_, (cx, cy)], fill=255, width=2)

    def label(text, lon, lat, fname, size, sp):
        f = font(fname, size)
        x, y = M(lon, lat)
        tw = sum(f.getlength(c) for c in text) + sp * (len(text) - 1)
        x -= tw / 2
        for c in text:
            d.text((x, y), c, font=f, fill=235)
            x += f.getlength(c) + sp

    label("ATLANTIC  OCEAN", -37, 21, "italic", 74, 14)
    label("SOUTH  ATLANTIC", -23, -18, "italic", 60, 12)
    label("PACIFIC  OCEAN", -155, 8, "italic", 90, 18)
    label("INDIAN  OCEAN", 78, -16, "italic", 76, 14)
    label("BRAZIL", -50, -11.0, "serif", 56, 12)
    label("SOUTH  AMERICA", -61.5, -24.5, "serif", 32, 6)
    label("NORTH  AMERICA", -102, 42, "serif", 64, 14)
    label("CASTILE", -3.4, 39.6, "serif", 15, 2)
    label("PORTUGAL", -8.2, 40.4, "serif", 10, 1)
    label("AFRICA", 20, 14, "serif", 72, 16)
    label("EUROPE", 14, 50, "serif", 58, 12)
    label("ASIA", 95, 42, "serif", 80, 18)

    a = np.asarray(im, np.float32) / 255
    gray = (255 - a * 230).astype(np.uint8)
    cv2.imwrite(f0, gray)

    cm = cv2.resize(col.astype(np.uint8) * 255, (w // 2, h // 2), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    r = np.random.default_rng(5)
    st = cv2.blur(r.normal(0, 1, cm.shape).astype(np.float32), (61, 3))
    st /= st.std()
    rough = cv2.GaussianBlur(r.normal(0, 1, cm.shape).astype(np.float32), (0, 0), 4)
    am = np.clip(cv2.GaussianBlur(cm, (0, 0), 1.5) * 1.2 + rough * 0.25 - 0.1, 0, 1)
    am *= 1 - 0.35 * (cv2.GaussianBlur(r.normal(0, 1, cm.shape).astype(np.float32), (0, 0), 1.0) > 0.7)
    shade = np.clip(1 + 0.05 * st, 0.85, 1.1)
    np.save(f"{cache}/yel_a.npy", am.astype(np.float16))
    np.save(f"{cache}/yel_s.npy", shade.astype(np.float16))
    return load(cache)


def load(cache=None):
    cache = cache or os.path.join(HERE, "atlas_cache")
    g0 = cv2.imread(f"{cache}/map0.png", cv2.IMREAD_GRAYSCALE)
    mips = [g0]
    for _ in range(3):
        mips.append(cv2.resize(mips[-1], (mips[-1].shape[1] // 2, mips[-1].shape[0] // 2), interpolation=cv2.INTER_AREA))
    ya = np.load(f"{cache}/yel_a.npy").astype(np.float32)
    ys = np.load(f"{cache}/yel_s.npy").astype(np.float32)
    return mips, ya, ys


if __name__ == "__main__":
    import time
    t = time.time()
    mips, _, _ = build()
    print(MW, MH, time.time() - t)
    cv2.imwrite(os.path.join(HERE, "out_atlas_preview.png"), mips[3])
