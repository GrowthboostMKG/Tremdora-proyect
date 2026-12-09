"""Post único 4:5 con perro y gato juntos: mismo diseño que post.py, solo cambia la foto y se añade la etiqueta."""
from PIL import Image, ImageDraw
import montar_anuncio as M
import carrusel as C

CW, CH = 1080, 1350
im = Image.new("RGBA", (CW, CH), M.CREAM + (255,))
from PIL import ImageEnhance, ImageFilter
src = Image.open(f"{M.IMG}/06_sofa_mujer_perro_gato.png").convert("RGB")
src = src.resize((CW, int(CW * src.height / src.width)), Image.LANCZOS)
# tono cálido dorado, como el resto de piezas de Edad Dorada
import numpy as np
a = np.asarray(src).astype(float) / 255
# curvas cálidas tipo "golden hour": más rojo/amarillo, menos azul, sombras ambar
a[..., 0] = a[..., 0] ** 0.86
a[..., 1] = a[..., 1] ** 1.02
a[..., 2] = a[..., 2] ** 1.45
h, w = a.shape[:2]
yy, xx = np.mgrid[0:h, 0:w]
# luz de ventana entrando desde arriba a la izquierda
glow = np.clip(1 - np.sqrt(((xx - w * 0.05) / w) ** 2 + ((yy - h * 0.18) / h) ** 2) * 1.5, 0, 1)[..., None] ** 1.6
a = 1 - (1 - a) * (1 - glow * np.array([0.55, 0.36, 0.10]))
# viñeta suave
vig = 1 - 0.30 * np.clip(np.sqrt(((xx - w / 2) / w) ** 2 + ((yy - h * 0.45) / h) ** 2) * 1.6 - 0.35, 0, 1)[..., None]
a = a * vig
src = Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8))
src = ImageEnhance.Color(src).enhance(1.30)
src = ImageEnhance.Contrast(src).enhance(1.16)
src = ImageEnhance.Brightness(src).enhance(0.95)
TOP = 110  # bajamos la foto para que el titular no tape la cara; arriba, la pared/cortina difuminada
photo = Image.new("RGB", (CW, CH)); photo.paste(src, (0, TOP))
ext = src.crop((0, 0, CW, 40)).resize((CW, TOP + 40)).filter(ImageFilter.GaussianBlur(18))
photo.paste(ext.crop((0, 0, CW, TOP)), (0, 0))
im.alpha_composite(photo.convert("RGBA"), (0, 0))

# degradado oscuro arriba para el titular
g = Image.new("L", (1, CH)); [g.putpixel((0, y), int(200 * max(0, 1 - y / 380) ** 1.3)) for y in range(CH)]
sh = Image.new("RGBA", (CW, CH), (20, 12, 6, 255)); sh.putalpha(g.resize((CW, CH))); im.alpha_composite(sh)
y = C.draw_rich(im, [("No es el final. Es la etapa en la que", C.WHITE), ("más te necesita.", C.YEL)],
            M.font("ExtraBold", 66), 40, maxw=960, stroke=3)
tag = "Para tu mascota mayor"; ft = M.font("ExtraBold", 38); tw = ft.getlength(tag)
pill = Image.new("RGBA", (int(tw + 104), 68), (0, 0, 0, 0)); pd = ImageDraw.Draw(pill)
pd.rounded_rectangle((0, 0, pill.width - 1, 67), 34, fill=(255, 252, 245, 235))
pill.alpha_composite(M.paw(36, M.GOLD + (255,)), (22, 16)); pd.text((72, 34), tag, font=ft, fill=M.BROWN, anchor="lm")
im.alpha_composite(pill, ((CW - pill.width) // 2, y + 6))

# panel crema inferior con fundido
PY = 930
m = Image.new("L", (1, CH)); [m.putpixel((0, y), 0 if y < PY - 110 else min(255, int(255 * (y - PY + 110) / 110))) for y in range(CH)]
panel = Image.new("RGBA", (CW, CH), M.CREAM + (255,)); panel.putalpha(m.resize((CW, CH))); im.alpha_composite(panel)

books = M.PROD.crop((150, 600, 1060, 1300))
books = books.resize((440, int(440 * books.height / books.width)), Image.LANCZOS).convert("RGBA")
bm = Image.new("L", books.size, 0); ImageDraw.Draw(bm).rounded_rectangle((0, 0, books.width - 1, books.height - 1), 22, fill=255)
books.putalpha(bm); books, bp = M.shadowed(books, 20, (0, 14), 100)
im.alpha_composite(books, (40 - bp, PY + 30 - bp))

d = ImageDraw.Draw(im); X = 520
d.text((X, PY + 30), "Edad Dorada", font=M.font("Black", 66), fill=M.BROWN)
d.text((X, PY + 115), "eBook + Cartas de conexión", font=M.font("SemiBold", 34), fill=M.SOFT)
d.text((X, PY + 158), "de regalo · descarga inmediata", font=M.font("SemiBold", 34), fill=M.SOFT)
d.rounded_rectangle((X, PY + 225, X + 330, PY + 335), 55, fill=(201, 87, 63))
d.text((X + 165, PY + 280), "19,90 €", font=M.font("Black", 70), fill="white", anchor="mm")
f1, f2 = M.font("SemiBold", 32), M.font("ExtraBold", 34)
d.text((X, PY + 360), "o Pack Completo ", font=f1, fill=M.BROWN)
d.text((X + f1.getlength("o Pack Completo "), PY + 359), "44,90 €", font=f2, fill=(201, 87, 63))
im.alpha_composite(M.paw(40, M.GOLD + (255,)), (CW - 80, CH - 70))

im.convert("RGB").save(f"{M.HERE}/post_perro_y_gato.jpg", quality=95)
print("OK")
