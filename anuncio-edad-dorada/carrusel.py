"""Carrusel 4:5 (1080x1350) del anuncio Edad Dorada, hecho con el mismo material que el vídeo."""
import os
from PIL import Image, ImageDraw, ImageFilter
import montar_anuncio as M

OUT = f"{M.HERE}/carrusel"; os.makedirs(OUT, exist_ok=True)
CW, CH = 1080, 1350
YEL = (255, 225, 0); WHITE = (255, 255, 255)

def cover(path, ax=0.5, ay=0.35):
    im = Image.open(path).convert("RGB"); s = max(CW / im.width, CH / im.height)
    im = im.resize((int(im.width * s + .5), int(im.height * s + .5)), Image.LANCZOS)
    x, y = int((im.width - CW) * ax), int((im.height - CH) * ay)
    return im.crop((x, y, x + CW, y + CH)).convert("RGBA")

def rich_lines(parts, f, maxw):
    """parts: [(texto, color)] -> líneas de palabras con color, ajustadas al ancho."""
    words = [(w, c) for t, c in parts for w in t.split()]
    lines, cur, cw = [], [], 0; sp = f.getlength(" ")
    for w, c in words:
        wl = f.getlength(w)
        if cur and cw + sp + wl > maxw: lines.append(cur); cur, cw = [], 0
        cw += (sp if cur else 0) + wl; cur.append((w, c))
    if cur: lines.append(cur)
    return lines

def draw_rich(im, parts, f, y, maxw=920, lh=1.18, stroke=0, center=True):
    d = ImageDraw.Draw(im); sp = f.getlength(" ")
    for line in rich_lines(parts, f, maxw):
        tw = sum(f.getlength(w) for w, _ in line) + sp * (len(line) - 1)
        x = (CW - tw) / 2 if center else 80
        for w, c in line:
            d.text((x, y), w, font=f, fill=c, stroke_width=stroke, stroke_fill=(0, 0, 0)); x += f.getlength(w) + sp
        y += int(f.size * lh)
    return y

def photo_slide(img, parts, n, swipe=False, ax=0.5, ay=0.35, top=False):
    im = cover(f"{M.IMG}/{img}", ax, ay)
    if top:
        g = Image.new("L", (1, CH)); [g.putpixel((0, y), int(190 * max(0, 1 - y / (CH * .5)) ** 1.3)) for y in range(CH)]
        shade = Image.new("RGBA", (CW, CH), (20, 12, 6, 255)); shade.putalpha(g.resize((CW, CH))); im.alpha_composite(shade)
        draw_rich(im, parts, M.font("ExtraBold", 76), 110, stroke=3)
        im.alpha_composite(M.paw(46, (255, 255, 255, 230)), (70, CH - 112))
        im.convert("RGB").save(f"{OUT}/{n:02d}.jpg", quality=95); return
    g = Image.new("L", (1, CH)); [g.putpixel((0, y), int(200 * max(0, (y - CH * .42) / (CH * .58)) ** 1.3)) for y in range(CH)]
    shade = Image.new("RGBA", (CW, CH), (20, 12, 6, 255)); shade.putalpha(g.resize((CW, CH))); im.alpha_composite(shade)
    f = M.font("ExtraBold", 76)
    h = len(rich_lines(parts, f, 920)) * int(76 * 1.18)
    draw_rich(im, parts, f, CH - 150 - h, stroke=3)
    d = ImageDraw.Draw(im)
    if swipe:
        d.text((CW - 70, CH - 70), "Desliza  →", font=M.font("Bold", 38), fill=WHITE, anchor="rs", stroke_width=2, stroke_fill=(0, 0, 0))
    paw = M.paw(46, (255, 255, 255, 230)); im.alpha_composite(paw, (70, CH - 112))
    im.convert("RGB").save(f"{OUT}/{n:02d}.jpg", quality=95)

def gfx_crop(name, t_voice, y0, scale=1.0, top=0):
    k = [i for i, s in enumerate(M.SEG) if s[3] == name][0]
    t0, t1 = M.bounds(k)
    fr = M.GFX[name]((t0, t1))(M.T(t_voice) - t0)
    reg = fr.crop((0, y0, M.W, y0 + int(CH / scale)))
    if scale != 1.0: reg = reg.resize((int(reg.width * scale), int(reg.height * scale)), Image.LANCZOS)
    base = M.cream_bg().crop((0, 0, CW, CH)); base.alpha_composite(reg, ((CW - reg.width) // 2, top))
    return base

# 1-3: fotos
photo_slide("01_gancho_hocico_perro.png", [("Si tu compañero ya tiene el", WHITE), ("hocico blanco…", YEL)], 1, swipe=True)
photo_slide("02_gato_dormido.png", [("Duerme más. Ya no corre igual. Y te entra", WHITE), ("miedo.", YEL)], 2)
photo_slide("05_mujer_gato.png", [("No es el final. Es la etapa en la que", WHITE), ("más te necesita.", YEL)], 3, ax=0.75, ay=1.0, top=True)

# 4: lista de momentos
im = gfx_crop("lista", 46.9, 110, 0.80, 330)
y = draw_rich(im, [("Lo que casi nadie hace:", M.BROWN)], M.font("Black", 66), 90)
draw_rich(im, [("apuntar los momentos… y", M.BROWN), ("vivirlos.", M.GOLD)], M.font("ExtraBold", 54), y + 8)
im.convert("RGB").save(f"{OUT}/04.jpg", quality=95)

# 5: el eBook en el móvil
im = gfx_crop("movil", 37.0, 110, 1.0, 0)
draw_rich(im, [("Tu eBook, al momento", M.BROWN), ("en tu móvil.", M.GOLD)], M.font("ExtraBold", 56), 1200, maxw=950)
im.convert("RGB").save(f"{OUT}/05.jpg", quality=95)

# 6: regalo
im = M.cream_bg().crop((0, 0, CW, CH))
cart = M.CARTAS.resize((520, int(520 * M.CARTAS.height / M.CARTAS.width)), Image.LANCZOS).convert("RGBA")
cart, pad = M.shadowed(M.rounded(cart, 14), 26, (0, 20), 120)
im.alpha_composite(cart, ((CW - cart.width) // 2, 300 - pad))
d = ImageDraw.Draw(im)
d.rounded_rectangle((CW / 2 - 200, 110, CW / 2 + 200, 200), 45, fill=M.GOLD)
d.text((CW / 2, 155), "DE REGALO", font=M.font("Black", 50), fill="white", anchor="mm")
y = 300 + cart.height - 2 * pad + 50
d.text((CW / 2, y), "Cartas de conexión", font=M.font("Black", 70), fill=M.BROWN, anchor="mt")
d.text((CW / 2, y + 95), "incluidas con tu eBook", font=M.font("SemiBold", 46), fill=M.SOFT, anchor="mt")
im.convert("RGB").save(f"{OUT}/06.jpg", quality=95)

# 7: producto + precio
im = gfx_crop("precio", 70.0, 40, 1.0, 0)
d = ImageDraw.Draw(im)
d.text((CW / 2, 1285), "Descárgalo hoy y haz que cada día cuente", font=M.font("ExtraBold", 44), fill=M.BROWN, anchor="ms")
im.convert("RGB").save(f"{OUT}/07.jpg", quality=95)

# 8: pack completo
im = M.cream_bg().crop((0, 0, CW, CH))
pack = Image.open(f"{M.IMG}/producto_pack.jpg").convert("RGB").crop((0, 200, 1080, 930))
pack = pack.resize((CW, int(CW * pack.height / pack.width)), Image.LANCZOS).convert("RGBA")
m = Image.new("L", pack.size, 255); md = ImageDraw.Draw(m)
for i in range(90):
    md.line((0, pack.height - 1 - i, CW, pack.height - 1 - i), fill=int(255 * i / 90)); md.line((0, i, CW, i), fill=int(255 * i / 90))
pack.putalpha(m); im.alpha_composite(pack, (0, 170))
d = ImageDraw.Draw(im)
d.text((CW / 2, 70), "¿Quieres ir más allá?", font=M.font("Black", 66), fill=M.BROWN, anchor="mt")
d.text((CW / 2, 150), "Pack Completo: la colección entera", font=M.font("SemiBold", 42), fill=M.SOFT, anchor="mt")
y = 170 + pack.height + 10
for txt in ("20 Momentos para vivir juntos", "Diario de Bienestar Senior y Plan de 8 semanas", "Nutrición Dorada: recetas y ejercicios"):
    d.text((95, y), "+", font=M.font("Black", 46), fill=M.GOLD, anchor="lt")
    d.text((140, y + 2), txt, font=M.font("SemiBold", 40), fill=M.BROWN, anchor="lt"); y += 62
pr = Image.new("RGBA", (560, 120), (0, 0, 0, 0)); pd = ImageDraw.Draw(pr)
pd.rounded_rectangle((0, 0, 559, 119), 60, fill=(201, 87, 63, 255))
pd.text((280, 60), "44,90 €", font=M.font("Black", 76), fill="white", anchor="mm")
pr, pp = M.shadowed(pr, 18, (0, 10), 110); im.alpha_composite(pr, (int(CW / 2 - pr.width / 2), y + 25 - pp))
im.convert("RGB").save(f"{OUT}/08.jpg", quality=95)

sheet = Image.new("RGB", (8 * 300, 375), "white")
for i in range(8): sheet.paste(Image.open(f"{OUT}/{i+1:02d}.jpg").resize((300, 375)), (i * 300, 0))
sheet.save(f"{M.BUILD}/carrusel_sheet.jpg"); print("OK")
