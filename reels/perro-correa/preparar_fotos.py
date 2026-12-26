"""Prepara 3 fotos: funde los bordes de las horizontales y sube el atardecer para que el subtítulo no tape al perro."""
import glob, sys
from PIL import Image, ImageFilter, ImageOps, ImageDraw, ImageEnhance
U, O = sys.argv[1:3]
op = lambda n: Image.open(glob.glob(f"{U}/{n}*")[0]).convert("RGB")
def fade(w, h, top, bot):
    m = Image.new("L", (1, h), 255)
    for y in range(h):
        a = min(1, y / top if top else 1, (h - 1 - y) / bot if bot else 1); m.putpixel((0, y), int(255 * a * a * (3 - 2 * a)))
    return m.resize((w, h))
for n, x, w in (("2b8c9c29", 350, 610), ("c4298b6b", 385, 600)):
    im = op(n); im = im.crop((x, 0, min(im.width, x + w), im.height)); fg = im.resize((1080, round(im.height * 1080 / im.width)), Image.LANCZOS)
    bg = ImageEnhance.Brightness(ImageOps.fit(im, (1080, 1920)).filter(ImageFilter.GaussianBlur(45))).enhance(.85)
    y = 40; bg.paste(fg, (0, y), fade(*fg.size, 160, 330)); bg.save(f"{O}/{n}.png")
im = op("e0906013"); im = im.resize((round(im.width * 1920 / im.height), 1920), Image.LANCZOS); x = (im.width - 1080) // 2 - 40; im = im.crop((x, 0, x + 1080, 1920))
up = 290; strip = im.crop((0, 1735, 1080, 1920)); c = Image.new("RGB", (1080, 1920)); c.paste(im.crop((0, up, 1080, 1920)), (0, 0))
fl = ImageOps.flip(strip); c.paste(fl, (0, 1920 - up)); c.paste(strip, (0, 1920 - up + strip.height))       # prolonga el camino con su propia textura
soft = c.filter(ImageFilter.GaussianBlur(7)); m = fade(1080, 420, 200, 0); c.paste(soft.crop((0, 1500, 1080, 1920)), (0, 1500), m); c.save(f"{O}/e0906013.png")
