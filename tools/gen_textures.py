#!/usr/bin/env python3
"""Generate livery textures for the two COASTAL OPEN WORLD vehicles (VIVO)."""
import os, math, random
from PIL import Image, ImageDraw, ImageFont

OUT = "/content/vivo/build/textures"
os.makedirs(OUT, exist_ok=True)

S = 1024


def lerp(a, b, t):
    return a + (b - a) * t


def make_car1_livery():
    # UV: u = around body ring (0=right side, 0.25=top centre, 0.5=left side),
    #     v = along length (0=rear, 1=front) -> image rows inverted (v=1 at top row)
    img = Image.new("RGB", (S, S), (196, 14, 20))
    px = img.load()
    rnd = random.Random(7)
    for y in range(S):
        v = 1.0 - y / (S - 1)
        for x in range(S):
            u = x / (S - 1)
            r, g, b = 196.0, 14.0, 20.0
            # gentle vertical shading for depth
            shade = 0.86 + 0.14 * math.sin(v * math.pi)
            r, g, b = r * shade, g * shade, b * shade

            # twin yellow racing stripes over the top centre (u = 0.25)
            du = abs(u - 0.25)
            if v > 0.04 and v < 0.97:
                if 0.010 < du < 0.043:
                    r, g, b = 250, 196, 10
                elif 0.047 < du < 0.053:
                    r, g, b = 250, 196, 10
            # side blade stripes (right side u=0/1, left side u=0.5)
            dv = abs(v - 0.50)
            if 0.11 < v < 0.86:
                # tapered width: wider in the middle
                hw = 0.011 + 0.008 * math.cos((v - 0.5) * math.pi)
                du2 = min(abs(u - 0.5), abs(u), abs(1.0 - u))
                if du2 < hw:
                    r, g, b = 250, 196, 10
                elif hw + 0.004 < du2 < hw + 0.009:
                    r, g, b = 250, 196, 10

            # very light speckle to avoid flat colour banding
            n = (rnd.random() - 0.5) * 4.0
            px[x, y] = (
                int(max(0, min(255, r + n))),
                int(max(0, min(255, g + n))),
                int(max(0, min(255, b + n))),
            )
    # nose / tail cap accent bands (v range near ends)
    d = ImageDraw.Draw(img)
    img.save(os.path.join(OUT, "car_01_livery_red_yellow.png"))


def make_car2_livery():
    # glossy black with subtle carbon twill and thin electric-blue pinstripes
    img = Image.new("RGB", (S, S), (10, 10, 13))
    px = img.load()
    for y in range(S):
        v = 1.0 - y / (S - 1)
        for x in range(S):
            u = x / (S - 1)
            # diagonal carbon-like weave, very subtle
            w1 = ((x + y) // 8) % 2
            w2 = ((x - y) // 8) % 2
            base = 9.0 + 2.0 * w1 + 1.0 * w2
            r, g, b = base, base, base + 2.0

            du = abs(u - 0.25)
            if v > 0.03 and v < 0.98:
                if 0.008 < du < 0.020 or 0.030 < du < 0.042:
                    r, g, b = 22, 96, 255
            if 0.13 < v < 0.87:
                hw = 0.006 + 0.004 * math.cos((v - 0.5) * math.pi)
                du2 = min(abs(u - 0.5), abs(u), abs(1.0 - u))
                if du2 < hw:
                    r, g, b = 22, 96, 255
            px[x, y] = (
                int(max(0, min(255, r))),
                int(max(0, min(255, g))),
                int(max(0, min(255, b))),
            )
    img.save(os.path.join(OUT, "car_02_livery_black_blue.png"))


def make_screen():
    W, H = 512, 256
    img = Image.new("RGB", (W, H), (2, 4, 8))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([6, 6, W - 7, H - 7], radius=18, outline=(0, 120, 170), width=3)
    # left big gauge (tacho)
    d.arc([28, 40, 248, 260], 180, 360, fill=(0, 220, 255), width=10)
    d.arc([58, 70, 218, 230], 190, 340, fill=(255, 190, 20), width=8)
    d.line([138, 150, 190, 88], fill=(255, 255, 255), width=4)
    d.ellipse([128, 140, 148, 160], fill=(255, 255, 255))
    # right side bars
    for i in range(4):
        d.rectangle([288 + i * 50, 60 + i * 8, 320 + i * 50, 196], outline=(0, 170, 210), width=2)
        d.rectangle([292 + i * 50, 150 - i * 18, 316 + i * 50, 192], fill=(0, 200, 255))
    d.text((290, 210), "COASTAL EVO", fill=(255, 190, 20))
    img.save(os.path.join(OUT, "car_01_cluster_display.png"))

    img2 = Image.new("RGB", (W, H), (2, 3, 6))
    d = ImageDraw.Draw(img2)
    d.rounded_rectangle([6, 6, W - 7, H - 7], radius=16, outline=(30, 100, 255), width=3)
    d.arc([30, 40, 250, 260], 180, 360, fill=(40, 130, 255), width=10)
    d.arc([70, 80, 210, 220], 200, 330, fill=(220, 30, 30), width=8)
    d.line([140, 150, 186, 96], fill=(255, 255, 255), width=4)
    d.ellipse([130, 140, 150, 160], fill=(255, 255, 255))
    for i in range(3):
        d.rounded_rectangle([290 + i * 64, 70, 340 + i * 64, 150], radius=6, outline=(30, 100, 255), width=2)
        d.rounded_rectangle([294 + i * 64, 100 + i * 12, 336 + i * 64, 146], radius=4, fill=(30, 110, 255))
    d.text((290, 205), "OBSIDIAN GT", fill=(255, 255, 255))
    img2.save(os.path.join(OUT, "car_02_cluster_display.png"))


def make_placeholder():
    # tiny neutral fallback / rim normal-ish detail texture (not embedded, reference only)
    pass


if __name__ == "__main__":
    make_car1_livery()
    make_car2_livery()
    make_screen()
    print("textures written to", OUT)
    for f in sorted(os.listdir(OUT)):
        print(" ", f, os.path.getsize(os.path.join(OUT, f)))
