"""Dos posts únicos 4:5 (1080x1350): versión gato y versión perro, con la portada nueva."""
import os
from PIL import Image, ImageDraw
import montar_anuncio as M
from carrusel import cover, draw_rich, rich_lines, WHITE, YEL

CW, CH = 1080, 1350
NUEVA = f"{M.IMG}/portada_nueva_fuente.jpg"   # imagen del producto con la portada nueva
COVER = Image.open(NUEVA).convert("RGB").crop((20, 125, 500, 605))
RED = (201, 87, 63)

def make_post(photo, ax, ay, yoff, tag, out, head_size=70):
    im = Image.new("RGBA", (CW, CH), M.CREAM + (255,))
    im.alpha_composite(cover(f"{M.IMG}/{photo}", ax, ay), (0, yoff))

    g = Image.new("L", (1, CH)); [g.putpixel((0, y), int(190 * max(0, 1 - y / 440) ** 1.4)) for y in range(CH)]
    sh = Image.new("RGBA", (CW, CH), (20, 12, 6, 255)); sh.putalpha(g.resize((CW, CH))); im.alpha_composite(sh)
    parts = [("No es el final. Es la etapa en la que", WHITE), ("más te necesita.", YEL)]
    y = draw_rich(im, parts, M.font("ExtraBold", head_size), 60, maxw=960, stroke=3)

    # etiqueta "Para tu perro/gato mayor"
    f = M.font("ExtraBold", 40); tw = f.getlength(tag)
    pill = Image.new("RGBA", (int(tw + 110), 74), (0, 0, 0, 0)); pd = ImageDraw.Draw(pill)
    pd.rounded_rectangle((0, 0, pill.width - 1, 73), 37, fill=(255, 252, 245, 235))
    pill.alpha_composite(M.paw(38, M.GOLD + (255,)), (24, 17))
    pd.text((76, 37), tag, font=f, fill=M.BROWN, anchor="lm")
    im.alpha_composite(pill, ((CW - pill.width) // 2, y + 18))

    # panel crema inferior
    PY = 905
    m = Image.new("L", (1, CH)); [m.putpixel((0, yy), 0 if yy < PY - 110 else min(255, int(255 * (yy - PY + 110) / 110))) for yy in range(CH)]
    panel = Image.new("RGBA", (CW, CH), M.CREAM + (255,)); panel.putalpha(m.resize((CW, CH))); im.alpha_composite(panel)

    bk = COVER.resize((400, 400), Image.LANCZOS).convert("RGBA")
    bm = Image.new("L", bk.size, 0); ImageDraw.Draw(bm).rounded_rectangle((0, 0, 399, 399), 24, fill=255)
    bk.putalpha(bm); bk, bp = M.shadowed(bk, 20, (0, 14), 100)
    im.alpha_composite(bk, (50 - bp, PY + 15 - bp))

    d = ImageDraw.Draw(im); X = 495
    d.text((X, PY + 15), "Edad Dorada", font=M.font("Black", 68), fill=M.BROWN)
    d.text((X, PY + 100), "eBook + Cartas de conexión de regalo", font=M.font("SemiBold", 29), fill=M.SOFT)
    d.rounded_rectangle((X, PY + 150, X + 330, PY + 275), 40, fill=RED)
    d.text((X + 165, PY + 196), "19,90 €", font=M.font("Black", 70), fill="white", anchor="mm")
    d.text((X + 165, PY + 250), "pago único", font=M.font("Bold", 28), fill=(255, 235, 225), anchor="mm")
    d.text((X + 350, PY + 175), "Descarga", font=M.font("ExtraBold", 40), fill=M.GOLD)
    d.text((X + 350, PY + 222), "tu eBook ↓", font=M.font("ExtraBold", 40), fill=M.GOLD)
    f1, f2 = M.font("SemiBold", 32), M.font("ExtraBold", 34)
    d.text((X, PY + 300), "o Pack Completo ", font=f1, fill=M.BROWN)
    d.text((X + f1.getlength("o Pack Completo "), PY + 299), "44,90 €", font=f2, fill=RED)
    im.convert("RGB").save(out, quality=95); print("OK", out)

if __name__ == "__main__":
    make_post("05_mujer_gato.png", 0.75, 1.0, -290, "Para tu gato mayor", f"{M.HERE}/post_gato.jpg")
    make_post("03_perro_ventana.png", 0.5, 0.45, -60, "Para tu perro mayor", f"{M.HERE}/post_perro.jpg", 66)
