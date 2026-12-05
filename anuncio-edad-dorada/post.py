"""Post único 4:5 (1080x1350) del anuncio Edad Dorada: la imagen más tierna + producto + precio."""
from PIL import Image, ImageDraw
import montar_anuncio as M
import carrusel as C

CW, CH = 1080, 1350
im = Image.new("RGBA", (CW, CH), M.CREAM + (255,))
photo = C.cover(f"{M.IMG}/05_mujer_gato.png", 0.75, 1.0)
im.alpha_composite(photo, (0, -290))

# degradado oscuro arriba para el titular
g = Image.new("L", (1, CH)); [g.putpixel((0, y), int(185 * max(0, 1 - y / 430) ** 1.4)) for y in range(CH)]
sh = Image.new("RGBA", (CW, CH), (20, 12, 6, 255)); sh.putalpha(g.resize((CW, CH))); im.alpha_composite(sh)
C.draw_rich(im, [("No es el final. Es la etapa en la que", C.WHITE), ("más te necesita.", C.YEL)],
            M.font("ExtraBold", 70), 80, maxw=940, stroke=3)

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

im.convert("RGB").save(f"{M.HERE}/post_edad_dorada.jpg", quality=95)
print("OK")
