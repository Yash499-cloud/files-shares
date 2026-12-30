#!/usr/bin/env python3
"""Build the comparison sheet for COASTAL OPEN WORLD vehicles (runs on Colab VM)."""
import os
from PIL import Image, ImageDraw, ImageFont

R = "/content/vivo/build/renders"
OUT = os.path.join(R, "comparison_sheet.png")
W, H = 1800, 860
BG = (14, 16, 20)
sheet = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(sheet)


def font(size, bold=True):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


F_TITLE = font(46)
F_SUB = font(24, False)
F_NAME = font(30)
F_SMALL = font(19, False)

d.text((40, 26), "COASTAL OPEN WORLD  -  VEHICLE COMPARISON SHEET", fill=(240, 240, 240), font=F_TITLE)
d.text((42, 84), "Agent VIVO  |  Godot 4.8 / Android  |  Blender 4.2.3 LTS  |  LOD0 renders (Cycles, Tesla T4)", fill=(150, 160, 175), font=F_SUB)

col_w = (W - 120) // 2  # 840
img_h = int(col_w * 9 / 16)  # 472

cars = [
    ("car_01", "CAR 01  -  VORTEXA V1", "Red / Yellow Exotic Supercar", (215, 40, 40)),
    ("car_02", "CAR 02  -  OBSIDIAN GT", "Black / Blue Track Coupe", (60, 130, 255)),
]
for i, (pre, name, sub, accent) in enumerate(cars):
    x = 40 + i * (col_w + 40)
    y = 140
    d.rounded_rectangle([x - 4, y - 4, x + col_w + 4, y + img_h + 4], radius=12, fill=accent)
    im = Image.open(os.path.join(R, pre + "_front34.png")).convert("RGB").resize((col_w, img_h), Image.LANCZOS)
    sheet.paste(im, (x, y))
    d.text((x, y + img_h + 18), name, fill=(245, 245, 245), font=F_NAME)
    d.text((x, y + img_h + 58), sub, fill=accent, font=F_SUB)

# bottom row: side + wheel + interior thumbnails
tw = (W - 80 - 3 * 20) // 6  # 6 thumbs
th = int(tw * 9 / 16)
names = ["car_01_side.png", "car_01_wheel.png", "car_01_interior.png",
         "car_02_side.png", "car_02_wheel.png", "car_02_interior.png"]
labels = ["CAR 01 - SIDE", "CAR 01 - WHEEL", "CAR 01 - INTERIOR",
          "CAR 02 - SIDE", "CAR 02 - WHEEL", "CAR 02 - INTERIOR"]
ty = 140 + img_h + 110
for i, (n, lb) in enumerate(zip(names, labels)):
    x = 40 + i * (tw + 20)
    im = Image.open(os.path.join(R, n)).convert("RGB")
    im.thumbnail((tw, th), Image.LANCZOS)
    d.rectangle([x - 2, ty - 2, x + tw + 2, ty + th + 2], outline=(70, 78, 90))
    sheet.paste(im, (x + (tw - im.size[0]) // 2, ty + (th - im.size[1]) // 2))
    d.text((x, ty + th + 8), lb, fill=(170, 178, 190), font=F_SMALL)

sheet.save(OUT, optimize=True)
print("saved", OUT, os.path.getsize(OUT))
