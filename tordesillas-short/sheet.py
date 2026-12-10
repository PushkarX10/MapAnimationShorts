import sys, numpy as np, cv2, mapscene as ms
ms.setup()
fr = [int(x) for x in sys.argv[1].split(",")]
tiles = []
for f in fr:
    im = cv2.cvtColor(ms.frame(f), cv2.COLOR_RGB2BGR)
    im = cv2.resize(im, (360, 640), interpolation=cv2.INTER_AREA)
    cv2.putText(im, str(f), (10, 628), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (0, 0, 220), 2)
    tiles.append(im)
cols = 4 if len(tiles) >= 4 else len(tiles)
while len(tiles) % cols:
    tiles.append(np.full_like(tiles[0], 240))
rows = [np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]
cv2.imwrite(sys.argv[2], np.vstack(rows))
