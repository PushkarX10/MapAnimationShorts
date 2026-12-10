"""Word timings from pause detection: each speech span gets its words, spread by syllable weight."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import json, re

FPS = 30
# speech spans (seconds) from ffmpeg silencedetect on vo.mp3
SPANS = [
    (0.07, 1.51, "Brazil speaks Portuguese."),                                  # 0
    (1.94, 3.27, "Its neighbors speak Spanish."),                               # 1
    (3.69, 5.69, "The story starts in 1492,"),                                  # 2
    (5.84, 7.56, "when Columbus sailed west for Spain."),                       # 3
    (8.00, 10.67, "Spain and Portugal argued over who owned the new lands."),   # 4
    (11.10, 12.31, "In 1493,"),                                                 # 5
    (12.56, 15.37, "the Pope drew a line 100 leagues west of Cape Verde."),     # 6
    (15.80, 16.77, "Spain got the west."),                                      # 7
    (17.20, 18.33, "Portugal got the east."),                                   # 8
    (18.77, 19.89, "Portugal's king hated it,"),                                # 9
    (20.10, 21.45, "wanting more Atlantic room."),                              # 10
    (21.88, 23.66, "So in June 1494,"),                                         # 11
    (23.92, 24.65, "in Tordesillas,"),                                          # 12
    (24.83, 25.50, "they moved it."),                                           # 13
    (25.92, 28.34, "370 leagues west of Cape Verde."),                          # 14
    (28.78, 31.76, "Neither kingdom knew that line sliced straight through South America."),  # 15
    (32.20, 33.07, "In 1500,"),                                                 # 16
    (33.25, 35.74, "Portuguese ships reached Brazil and claimed the coast."),   # 17
    (36.17, 37.92, "Settlers later pushed past that line."),                    # 18
    (38.37, 41.92, "And that 1494 line is why Brazil speaks Portuguese."),      # 19
]
# span index where each of the 12 beats starts
BEATS = [0, 2, 4, 5, 7, 9, 11, 14, 15, 16, 18, 19]

SYL = {
    "1492": 6, "1493": 6, "1494": 6, "1500": 4, "100": 3, "370": 6,
    "brazil": 2, "portuguese": 3, "portugal": 3, "portugals": 3, "spanish": 2,
    "neighbors": 2, "columbus": 3, "argued": 2, "atlantic": 3, "tordesillas": 4,
    "neither": 2, "kingdom": 2, "america": 4, "settlers": 2, "claimed": 1,
    "leagues": 1, "cape": 1, "verde": 2, "sliced": 1, "pushed": 1, "moved": 1,
    "hated": 2, "wanting": 2, "story": 2, "sailed": 1, "owned": 1,
}


def syl(w):
    w = re.sub(r"[^a-z0-9\-]", "", w.lower())
    if w in SYL:
        return SYL[w]
    return max(1, len(re.findall(r"[aeiouy]+", w)) - (1 if w.endswith("e") and len(w) > 3 else 0))


words = []
for i, (a, b, text) in enumerate(SPANS):
    ws = text.split()
    wt = [syl(w) for w in ws]
    tot = sum(wt)
    t = a
    for w, k in zip(ws, wt):
        words.append({"w": re.sub(r"[^a-z0-9]", "", w.lower()), "raw": w, "t": round(t, 3), "f": round(t * FPS), "span": i})
        t += (b - a) * k / tot

json.dump({"words": words, "beats": BEATS, "spans": SPANS, "duration": 42.00}, open(os.path.join(HERE, "timing.json"), "w"), indent=1)
if __name__ == "__main__":
    for w in words:
        print(f'{w["f"]:4d} {w["raw"]}')
