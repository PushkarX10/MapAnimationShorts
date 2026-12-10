"""Word timings from pause detection for the 2.2-min 16:9 Tordesillas & Zaragoza documentary."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
import json, re

FPS = 30
SPANS = [
    # Beat 0
    (0.05, 1.46, "Brazil speaks Portuguese."),                                                        # 0
    (1.92, 4.57, "Almost every other country in South America speaks Spanish."),                      # 1
    # Beat 1
    (5.03, 6.99, "The reason starts in 1492,"),                                                       # 2
    (7.14, 9.26, "when Christopher Columbus sailed west for Spain."),                                 # 3
    # Beat 2
    (9.73, 12.50, "Portugal had already spent decades exploring Africa's coast,"),                    # 4
    (12.71, 14.88, "and both kingdoms claimed the new Atlantic routes."),                             # 5
    # Beat 3
    (15.34, 16.80, "In May 1493,"),                                                                   # 6
    (16.95, 18.76, "Pope Alexander VI tried to settle it,"),                                          # 7
    (19.02, 21.60, "drawing a line 100 leagues west of Cape Verde."),                                 # 8
    # Beat 4
    (22.07, 23.75, "Spain got everything west of that line."),                                        # 9
    (24.22, 25.34, "Portugal got the east."),                                                         # 10
    # Beat 5
    (25.80, 27.92, "Portugal's King John II hated the deal,"),                                        # 11
    (28.11, 30.13, "wanting more ocean room to round Africa."),                                       # 12
    # Beat 6
    (30.59, 31.37, "On June 7,"),                                                                     # 13
    (31.62, 32.72, "1494,"),                                                                          # 14
    (32.86, 34.35, "diplomats met in Tordesillas,"),                                                  # 15
    (34.49, 34.87, "Spain,"),                                                                         # 16
    (35.08, 36.63, "and pushed the line further west."),                                              # 17
    # Beat 7
    (37.09, 40.42, "The new boundary sat 370 leagues west of Cape Verde,"),                           # 18
    (40.63, 43.48, "roughly 2,100 kilometers into the Atlantic."),                                    # 19
    # Beat 8
    (43.94, 48.55, "Neither kingdom realized that shifted meridian sliced straight through the eastern bulge of South America."),  # 20
    # Beat 9
    (49.02, 51.09, "Six years later,"),                                                               # 21
    (51.31, 52.01, "on April 22,"),                                                                   # 22
    (52.25, 55.98, "1500, Pedro Alvares Cabral reached Porto Seguro and claimed the coast for Portugal."),  # 23
    # Beat 10
    (56.44, 57.94, "Early settlements clung to the shore,"),                                          # 24
    (58.13, 60.68, "because everything west of that line legally belonged to Spain."),                # 25
    # Beat 11
    (61.14, 62.45, "Then in 1519,"),                                                                  # 26
    (62.62, 66.85, "Ferdinand Magellan sailed west from Seville to find a back door to Asia's Spice Islands."),  # 27
    # Beat 12
    (67.31, 70.36, "His fleet threaded South America's southern strait in 1520,"),                    # 28
    (70.56, 71.35, "crossed the Pacific,"),                                                           # 29
    (71.58, 73.90, "and reached the Philippines in 1521."),                                           # 30
    # Beat 13
    (74.36, 76.88, "Magellan was killed there,"),                                                     # 31
    (77.12, 80.78, "yet one surviving ship, the Victoria, reached the Moluccas and returned to Spain in 1522."),  # 32
    # Beat 14
    (81.24, 85.47, "Now Spain and Portugal collided on the opposite side of the globe, both claiming the Moluccas."),  # 33
    # Beat 15
    (85.93, 87.06, "On April 22,"),                                                                   # 34
    (87.23, 94.19, "1529, they signed the Treaty of Zaragoza, drawing a second line 297.5 leagues east of the islands."),  # 35
    # Beat 16
    (94.65, 98.79, "Portugal paid Spain 350,000 gold ducats to keep the Spice Islands."),             # 36
    # Beat 17
    (99.25, 105.13, "Back in South America, Portuguese expeditions pushed far west of the 1494 line into the Amazon and interior."),  # 37
    # Beat 18
    (105.60, 111.70, "In 1749, diplomat Alexandre de Gusmao brought a detailed map to Madrid to prove settlers already lived there."),  # 38
    # Beat 19
    (112.17, 114.05, "Under the 1750 Treaty of Madrid,"),                                             # 39
    (114.25, 116.13, "actual settlement replaced the old meridian."),                                 # 40
    # Beat 20
    (116.62, 119.03, "Portugal gave up a coastal outpost in Uruguay,"),                               # 41
    (119.25, 121.50, "and Spain recognized Portugal's vast interior."),                               # 42
    # Beat 21
    (121.96, 124.47, "Spain kept the silver lands of Peru and Mexico."),                              # 43
    (124.93, 126.40, "Portugal kept half a continent."),                                              # 44
    # Beat 22
    (126.86, 130.37, "All because two kingdoms drew one line across an ocean they had barely mapped."),  # 45
]

BEATS = [0, 2, 4, 6, 9, 11, 13, 18, 20, 21, 24, 26, 28, 31, 33, 34, 36, 37, 38, 39, 41, 43, 45]

SYL = {
    "1492": 6, "1493": 6, "1494": 6, "1500": 4, "1519": 6, "1520": 5, "1521": 6, "1522": 6,
    "1529": 6, "1749": 6, "1750": 5, "100": 3, "370": 6, "2100": 6, "2975": 8, "350000": 7,
    "brazil": 2, "portuguese": 3, "portugal": 3, "portugals": 3, "spanish": 2, "america": 4,
    "christopher": 3, "columbus": 3, "alexander": 4, "tordesillas": 4, "kilometers": 4,
    "cabral": 2, "seguro": 3, "ferdinand": 3, "magellan": 3, "philippines": 3, "victoria": 4,
    "moluccas": 3, "zaragoza": 4, "alexandre": 3, "gusmao": 2, "uruguay": 3, "continent": 3,
    "expeditions": 4, "interior": 4, "recognized": 3, "meridian": 4, "diplomats": 3,
    "settlements": 3, "atlantic": 3, "pacific": 3, "opposite": 3, "kilometres": 4,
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

json.dump({"words": words, "beats": BEATS, "spans": SPANS, "duration": 130.44}, open(os.path.join(HERE, "timing.json"), "w"), indent=1)
if __name__ == "__main__":
    print("Total words:", len(words), "Total beats:", len(BEATS), "Duration: 130.44s")
