"""Draw paws.png: see-through pink paws, so it works over dark and light chats."""
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image

PAW, OUT = Path(sys.argv[1]), Path(__file__).parent.parent / "paws.png"
W, H = 1290, 2796

a = np.asarray(Image.open(PAW).convert("RGBA")).astype(int)
paw = Image.fromarray((((a[..., 0] - a[..., 1]) > 40) & (a[..., 3] > 128)).astype(np.uint8) * 255)
paw = paw.crop(paw.getbbox())
side = max(paw.size) + 8
mask = Image.new("L", (side, side))
mask.paste(paw, ((side - paw.width) // 2, (side - paw.height) // 2))

rnd, spots, alpha = random.Random(4), [], Image.new("L", (W, H))
for _ in range(20000):
    size, x, y = rnd.randint(70, 150), rnd.randrange(W), rnd.randrange(H)
    if len(spots) == 34:
        break
    if any(math.hypot(x - i, y - j) < 265 for i, j in spots):
        continue
    spots.append((x, y))
    p = mask.rotate(rnd.uniform(-30, 30), Image.BICUBIC, expand=True)
    p = p.resize((round(size * p.width / side),) * 2, Image.LANCZOS)
    strength = rnd.uniform(.10, .19)
    alpha.paste(p.point(lambda v: round(v * strength)), (x - p.width // 2, y - p.height // 2))
img = Image.new("RGBA", (W, H), (220, 154, 166, 0))
img.putalpha(alpha)
img.save(OUT, optimize=True)
print(len(spots), "paws", OUT.stat().st_size, "bytes")
