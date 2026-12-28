"""Fotos horizontales: se recortan alrededor del animal y el suelo se prolonga bajo el subtítulo. También el brillo y las etiquetas SÍ/NO."""
import glob, sys
from PIL import Image, ImageFilter, ImageOps, ImageDraw, ImageFont, ImageChops
U, O = sys.argv[1:3]; op = lambda n: Image.open(glob.glob(f"{U}/{n}*")[0]).convert("RGB")
def fade(w, h, top, bot):
    m = Image.new("L", (1, h), 255)
    for y in range(h):
        a = min(1, y / top if top else 1, (h - 1 - y) / bot if bot else 1); m.putpixel((0, y), int(255 * a * a * (3 - 2 * a)))
    return m.resize((w, h))
def tira(fg, y0, y1, alto):      # prolonga suelo o fondo con su propio color, muy suave y con grano
    st = fg.crop((0, y0, 1080, y1)).filter(ImageFilter.GaussianBlur(12)).resize((60, 1), Image.BOX).filter(ImageFilter.GaussianBlur(5)).resize((1080, alto), Image.BICUBIC)
    st = Image.blend(st, st.resize((1, 1), Image.BOX).resize(st.size), .8)
    return Image.blend(st, ImageChops.overlay(st, Image.effect_noise(st.size, 26).filter(ImageFilter.GaussianBlur(1.2)).convert("RGB")), .6)
def ext(n, x, w, y):
    im = op(n); im = im.crop((x, 0, x + w, im.height)); fg = im.resize((1080, round(im.height * 1080 / w)), Image.LANCZOS); h = fg.height; F = 120
    c = Image.new("RGB", (1080, 1920)); k = 1920 - y - h
    if k > 0: c.paste(tira(fg, h - 60, h, k + F), (0, y + h - F))
    if y > 0: c.paste(tira(fg, 0, 60, y + F), (0, 0))
    c.paste(fg, (0, y), fade(1080, h, F if y > 0 else 0, F if k > 0 else 0)); c.save(f"{O}/{n}.png")
ext("f3792376", 185, 610, 0)      # tigre: cara y bolsa
ext("72a2af49", 130, 640, 0)      # siamés: bolsa en primer plano
ext("c207e07e", 330, 520, 0)      # atigrado: bolsa en primer plano
ext("a11793f1", 20, 610, 0)       # báscula
# escudo de luz dorada sobre la bolsa
import math
def bez(p0, p1, p2, p3): return [tuple((1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t*t*c + t**3*d for a, b, c, d in zip(p0, p1, p2, p3)) for t in [i/40 for i in range(41)]]
P = bez((0,-150),(45,-118),(90,-108),(128,-108)) + bez((128,-108),(132,20),(92,108),(0,160)) + bez((0,160),(-92,108),(-132,20),(-128,-108)) + bez((-128,-108),(-90,-108),(-45,-118),(0,-150))
cx, cy = 640, 890; Q = lambda k: [(2*(cx + x*k), 2*(cy + y*k)) for x, y in P]; big = (2160, 3840)
L = Image.new("L", big, 0); d = ImageDraw.Draw(L); d.polygon(Q(1.5), fill=70); d.line(Q(1.5), fill=255, width=22, joint="curve"); d.line(Q(1.3), fill=150, width=7, joint="curve"); L = L.resize((1080, 1920), Image.LANCZOS)
halo = Image.new("L", big, 0); ImageDraw.Draw(halo).line(Q(1.5), fill=255, width=60, joint="curve"); halo = halo.resize((1080, 1920)).filter(ImageFilter.GaussianBlur(26))
a = Image.new("RGBA", (1080, 1920), (255, 214, 110, 0)); a.putalpha(ImageChops.lighter(L, halo.point(lambda v: int(v * .8)))); a.save(f"{O}/glow.png")
F = glob.glob("/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf")[0]
for q, s, c in (("si", "SÍ", (176, 122, 30)), ("no", "NO", (168, 62, 41))):
    m = Image.new("RGBA", (1260, 660), (0, 0, 0, 0)); sh = Image.new("RGBA", m.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((70, 90, 1190, 590), 240, fill=(30, 15, 8, 120)); m = Image.alpha_composite(m, sh.filter(ImageFilter.GaussianBlur(25)))
    d = ImageDraw.Draw(m); d.rounded_rectangle((60, 60, 1200, 560), 240, fill=(253, 247, 235, 255), outline=c, width=18); d.text((630, 310), s, font=ImageFont.truetype(F, 300), fill=c, anchor="mm"); m.resize((420, 220), Image.LANCZOS).save(f"{O}/{q}.png")
