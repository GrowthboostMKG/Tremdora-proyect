"""Prepara 3 fotos: funde los bordes de las horizontales y sube el atardecer para que el subtítulo no tape al perro."""
import glob, sys
from PIL import Image, ImageFilter, ImageOps, ImageChops, ImageEnhance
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
# mujer arrastrada por su perro: se ven los dos, con bordes fundidos y por encima del subtítulo
im = op("df0608d2").crop((2, 6, 985, 744)); fg = im.resize((1080, round(im.height * 1080 / im.width)), Image.LANCZOS)
c = ImageEnhance.Brightness(ImageOps.fit(im, (1080, 1920)).filter(ImageFilter.GaussianBlur(48))).enhance(.85)
c.paste(fg, (0, 440), fade(*fg.size, 110, 110)); c.save(f"{O}/df0608d2.png")
# cachorro con la correa tensa: foto entera arriba y la grava se prolonga hacia abajo
im = op("f3042fe3"); im = im.resize((1080, round(im.height * 1080 / im.width)), Image.LANCZOS); h = im.height
st = im.crop((0, h - 90, 1080, h - 4)).filter(ImageFilter.GaussianBlur(30)).resize((1080, 1920 - h + 140)).filter(ImageFilter.GaussianBlur(40))
grano = Image.effect_noise(st.size, 34).filter(ImageFilter.GaussianBlur(1.6)).convert("RGB")      # textura de grava suave, sin patrón
st = Image.blend(st, ImageChops.overlay(st, grano), .8)
c = Image.new("RGB", (1080, 1920)); c.paste(st, (0, h - 140)); c.paste(im, (0, 0), fade(1080, h, 0, 130)); c.save(f"{O}/f3042fe3.png")
