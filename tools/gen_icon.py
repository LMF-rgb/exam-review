# -*- coding: utf-8 -*-
"""生成 PWA 图标（蓝渐变圆角方块 + 复）"""
import pathlib
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).parent.parent
FONT = r"C:\Windows\Fonts\msyhbd.ttc"
if not pathlib.Path(FONT).exists():
    FONT = r"C:\Windows\Fonts\msyh.ttc"


def make(size):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()
    c1, c2 = (26, 108, 255), (106, 168, 255)
    for y in range(size):
        for x in range(size):
            t = (x + y) / (2 * size)
            px[x, y] = (
                int(c1[0] + (c2[0] - c1[0]) * t),
                int(c1[1] + (c2[1] - c1[1]) * t),
                int(c1[2] + (c2[2] - c1[2]) * t),
                255,
            )
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, size - 1, size - 1], radius=int(size * 0.23), fill=255)
    img.putalpha(mask)
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT, int(size * 0.56))
    bbox = d.textbbox((0, 0), "复", font=f)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((size - w) / 2 - bbox[0], (size - h) / 2 - bbox[1]), "复", font=f, fill="white")
    return img


for s in (180, 192, 512):
    make(s).save(ROOT / f"icon-{s}.png")
print("icons ok")