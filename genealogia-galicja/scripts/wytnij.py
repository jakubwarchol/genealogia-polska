#!/usr/bin/env python3
"""Wycinek wpisu ze skanu: wytnij.py skan.jpg wynik.jpg x0 y0 x1 y1 [powiększenie]

Współrzędne to ułamki 0-1 szerokości i wysokości. Wymaga: pip install pillow
"""
import sys

from PIL import Image

if len(sys.argv) < 7:
    sys.exit(__doc__)
src, out = sys.argv[1:3]
x0, y0, x1, y1 = map(float, sys.argv[3:7])
im = Image.open(src).convert("RGB")
w, h = im.size
im = im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)))
if len(sys.argv) > 7:
    k = float(sys.argv[7])
    im = im.resize((int(im.width * k), int(im.height * k)))
im.save(out, quality=90)
print(out, im.size)
