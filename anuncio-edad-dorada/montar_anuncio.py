"""Montaje del anuncio Edad Dorada (formato híbrido Tremdora).

Uso:
  python3 montar_anuncio.py            # todo (segmentos, subtítulos, música, dos versiones)
  python3 montar_anuncio.py --frame 50 # guarda un fotograma de prueba del segundo 50
"""
import os, sys, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = f"{HERE}/imagenes"
BUILD = os.environ.get("BUILD", "/tmp/claude-0/s/738443209043/scratchpad/build")
VOZ_SRC = os.environ.get("VOZ", f"{HERE}/audio/narracion_elevenlabs.mp3")
os.makedirs(BUILD, exist_ok=True)
W, H, FPS = 1080, 1920, 30
VOFF = 0.15                     # la voz empieza un poco después del primer fotograma
VOICE_END = 73.33
# Se quita la frase de contenidos (20 momentos, ritual, alimentación y ejercicios: son del pack completo)
CUT = (46.95, 57.85)
CUT_D = CUT[1] - CUT[0]
def V(t):  # tiempo en la narración original -> tiempo en la narración recortada
    return t if t <= CUT[0] else max(CUT[0], t - CUT_D)
END = VOFF + V(VOICE_END) + 1.9    # cola tranquila al final

CREAM = (251, 244, 232); BROWN = (58, 42, 31); GOLD = (212, 154, 42); SOFT = (120, 98, 80)
F = "/usr/share/fonts/opentype/inter/"
def font(w, s): return ImageFont.truetype(f"{F}Inter-{w}.otf", s)
SYM = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", s)

def run(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1500:]); raise SystemExit(1)
    return r

# ---------------------------------------------------------------- planos
# (inicio, fin, tipo, fuente, zoom)
SEG = [
    (0.00,  5.20, "img", "01_gancho_hocico_perro.png", "in"),
    (5.20, 10.40, "img", "02_gato_dormido.png", "in"),
    (10.40, 16.30, "img", "03_perro_ventana.png", "out"),
    (16.30, 22.75, "img", "05_mujer_gato.png", "in"),
    (22.75, 28.70, "img", "04_ojos.png", "slow"),
    (28.70, 37.50, "gfx", "movil", None),
    (37.50, 46.95, "gfx", "lista", None),
    (57.85, 61.30, "gfx", "regalo", None),
    (61.30, END,   "gfx", "precio", None),
]
T = lambda t: V(t) + VOFF  # tiempo de la voz original -> tiempo del vídeo

# ---------------------------------------------------------------- utilidades de dibujo
def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

def with_alpha(sprite, a):
    if a >= 0.999: return sprite
    s = sprite.copy(); s.putalpha(sprite.getchannel("A").point(lambda v: int(v * a))); return s

def appear(base, sprite, xy, t, t0, dur=0.45, dy=36):
    """Aparece suave subiendo un poco, cuando la voz lo dice."""
    if t < t0: return
    k = ease((t - t0) / dur)
    base.alpha_composite(with_alpha(sprite, k), (int(xy[0]), int(xy[1] + dy * (1 - k))))

def pop(base, sprite, center, t, t0, dur=0.35):
    if t < t0: return
    x = (t - t0) / dur
    sc = 0.6 + 0.55 * ease(x) - 0.15 * ease((x - 0.6) / 0.4) if x < 1 else 1.0
    s = sprite.resize((max(1, int(sprite.width * sc)), max(1, int(sprite.height * sc))), Image.LANCZOS)
    base.alpha_composite(with_alpha(s, ease(x * 1.6)), (int(center[0] - s.width / 2), int(center[1] - s.height / 2)))

def text_sprite(txt, f, fill, pad=4):
    b = f.getbbox(txt); w, h = b[2] - b[0] + pad * 2, b[3] - b[1] + pad * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), txt, font=f, fill=fill)
    return im

def shadowed(sprite, radius=28, off=(0, 18), alpha=110, rr=None):
    pad = radius * 3
    sh = Image.new("RGBA", (sprite.width + pad * 2, sprite.height + pad * 2), (0, 0, 0, 0))
    m = sprite.getchannel("A").point(lambda v: alpha if v > 0 else 0)
    blk = Image.new("RGBA", sprite.size, (60, 35, 15, 255)); blk.putalpha(m)
    sh.alpha_composite(blk, (pad + off[0], pad + off[1])); sh = sh.filter(ImageFilter.GaussianBlur(radius))
    sh.alpha_composite(sprite, (pad, pad)); return sh, pad

def rounded(im, r):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    out = im.convert("RGBA"); out.putalpha(m); return out

def cream_bg():
    """Fondo crema con luz cálida suave (arriba a la derecha)."""
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - 820) / W) ** 2 + ((yy - 300) / H) ** 2)
    glow = np.clip(1 - d * 1.6, 0, 1)[..., None]
    base = np.array(CREAM, float) * (1 - 0.05 * (yy / H))[..., None]
    col = base * (1 - 0.35 * glow) + np.array((255, 236, 200), float) * 0.35 * glow
    return Image.fromarray(col.clip(0, 255).astype(np.uint8)).convert("RGBA")

def paw(size, col):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = size
    d.ellipse((s*.28, s*.45, s*.72, s*.85), fill=col)
    for cx, cy in ((.2, .38), (.4, .22), (.6, .22), (.8, .38)):
        d.ellipse((s*(cx-.1), s*(cy-.12), s*(cx+.1), s*(cy+.12)), fill=col)
    return im

def icon_circle(size, glyph):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, size - 1, size - 1), fill=GOLD + (255,))
    if glyph == "paw":
        p = paw(int(size * .56), (255, 255, 255, 255)); im.alpha_composite(p, ((size - p.width) // 2, (size - p.height) // 2))
    elif glyph == "clock":
        c = size / 2; r = size * .26
        d.ellipse((c - r, c - r, c + r, c + r), outline="white", width=int(size * .06))
        d.line((c, c, c, c - r * .7), fill="white", width=int(size * .06))
        d.line((c, c, c + r * .55, c), fill="white", width=int(size * .06))
    else:
        g = SYM(int(size * .5)); b = g.getbbox(glyph)
        d.text(((size - (b[2] - b[0])) / 2 - b[0], (size - (b[3] - b[1])) / 2 - b[1]), glyph, font=g, fill="white")
    return im

# ---------------------------------------------------------------- material de producto
PROD = Image.open(f"{IMG}/producto_ebook_cartas.png").convert("RGB")
EBOOK = PROD.crop((150, 600, 640, 1290))         # portada del eBook
CARTAS = PROD.crop((625, 722, 1042, 1300))        # Cartas de conexión (regalo)
PROD_ART = PROD.crop((0, 362, 1206, 1318))        # título + libros, sin subtítulos

# ---------------------------------------------------------------- gráficos
def gfx_movil(d):
    bg = cream_bg()
    pw, ph = 530, 1090
    phone = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); dd = ImageDraw.Draw(phone)
    dd.rounded_rectangle((0, 0, pw - 1, ph - 1), 64, fill=(43, 33, 27, 255))
    sw, sh_ = pw - 36, ph - 36
    screen = Image.new("RGB", (sw, sh_), CREAM); sd = ImageDraw.Draw(screen)
    cov = EBOOK.resize((sw - 60, int((sw - 60) * EBOOK.height / EBOOK.width)), Image.LANCZOS)
    screen.paste(cov, (30, 90))
    y = 90 + cov.height + 34
    t1 = font("ExtraBold", 40); sd.text((sw / 2, y), "Edad Dorada", font=t1, fill=BROWN, anchor="mt")
    sd.text((sw / 2, y + 54), "eBook + Cartas de conexión", font=font("SemiBold", 24), fill=SOFT, anchor="mt")
    sd.rounded_rectangle((50, y + 110, sw - 50, y + 180), 35, fill=GOLD)
    sd.text((sw / 2, y + 145), "Descargar", font=font("ExtraBold", 32), fill="white", anchor="mm")
    phone.alpha_composite(rounded(screen, 48), (18, 18))
    dd.rounded_rectangle((pw / 2 - 60, 30, pw / 2 + 60, 52), 11, fill=(43, 33, 27, 255))
    phone, pad = shadowed(phone, 30, (0, 24), 120)
    pills = []
    for txt in ("más calma", "más conexión", "menos culpa"):
        p = Image.new("RGBA", (440, 120), (0, 0, 0, 0)); pd = ImageDraw.Draw(p)
        pd.rounded_rectangle((0, 0, 439, 119), 60, fill=(255, 252, 245, 255), outline=GOLD + (255,), width=4)
        pd.ellipse((22, 26, 90, 94), fill=GOLD); pd.text((56, 60), "✓", font=SYM(42), fill="white", anchor="mm")
        pd.text((112, 60), txt, font=font("ExtraBold", 44), fill=BROWN, anchor="lm")
        pills.append(shadowed(p, 16, (0, 8), 60))
    times = [T(33.62) - d[0], T(34.66) - d[0], T(36.10) - d[0]]
    def frame(t):
        im = bg.copy()
        k = ease(t / 0.8); x0, y0 = 45 - pad, 140 - pad + int(160 * (1 - k))
        im.alpha_composite(with_alpha(phone, k), (x0, y0))
        for i, ((p, pp), t0) in enumerate(zip(pills, times)):
            appear(im, p, (605 - pp, 420 + i * 200 - pp), t, t0)
        return im
    return frame

def gfx_lista(d):
    bg = cream_bg()
    card = Image.new("RGBA", (920, 1130), (0, 0, 0, 0)); cd = ImageDraw.Draw(card)
    cd.rounded_rectangle((0, 0, 919, 1129), 36, fill=(255, 253, 248, 255))
    for i in range(9): cd.line((60, 300 + i * 100, 860, 300 + i * 100), fill=(236, 224, 205, 255), width=3)
    cd.line((110, 40, 110, 1090), fill=(232, 190, 170, 255), width=3)
    cd.text((150, 95), "Momentos con él", font=font("Black", 68), fill=BROWN)
    p = paw(70, GOLD + (255,)); card.alpha_composite(p, (790, 92))
    card, pad = shadowed(card, 26, (0, 18), 90)
    items = ["Paseo al atardecer", "Su comida favorita", "Una foto juntos", "Tarde de mimos"]
    rows = []
    for txt in items:
        r = Image.new("RGBA", (760, 90), (0, 0, 0, 0)); rd = ImageDraw.Draw(r)
        rd.rounded_rectangle((0, 8, 70, 78), 14, outline=BROWN + (255,), width=6)
        rd.text((105, 45), txt, font=font("SemiBold", 54), fill=BROWN, anchor="lm")
        rows.append(r)
    t_items = [T(40.12), T(40.96), T(41.62), T(42.20)]
    t_checks = [T(43.58), T(44.30), T(45.10), T(45.80)]
    CX, CY = 80, 400
    def frame(t):
        tt = t + d[0]
        im = bg.copy(); k = ease(t / 0.7)
        im.alpha_composite(with_alpha(card, k), (CX - pad, CY - 260 - pad + int(80 * (1 - k))))
        dr = ImageDraw.Draw(im)
        for i, (r, ti, tc) in enumerate(zip(rows, t_items, t_checks)):
            y = CY + 100 * 0 + i * 200 - 60
            appear(im, r, (CX + 90, y), tt, ti)
            if tt > tc:  # visto dorado que se dibuja
                q = ease((tt - tc) / 0.35)
                a = (CX + 90 + 12, y + 45); b = (CX + 90 + 32, y + 68); c = (CX + 90 + 78, y + 8)
                pts = [a, b] if q < 0.4 else [a, b, (b[0] + (c[0] - b[0]) * (q - .4) / .6, b[1] + (c[1] - b[1]) * (q - .4) / .6)]
                if q < 0.4: pts = [a, (a[0] + (b[0] - a[0]) * q / .4, a[1] + (b[1] - a[1]) * q / .4)]
                dr.line(pts, fill=GOLD, width=13, joint="curve")
        return im
    return frame

def gfx_contenido(d):
    bg = cream_bg()
    head = text_sprite("Dentro del eBook", font("Black", 76), BROWN)
    rows = []
    for g, a, b in (("paw", "20 momentos", "para vivir juntos"), ("clock", "Ritual diario", "de 10 minutos"),
                    ("✿", "Alimentación y ejercicios", "adaptados a su edad")):
        r = Image.new("RGBA", (930, 150), (0, 0, 0, 0)); rd = ImageDraw.Draw(r)
        r.alpha_composite(icon_circle(124, g), (0, 13))
        rd.text((156, 30), a, font=font("ExtraBold", 54), fill=BROWN)
        rd.text((156, 94), b, font=font("SemiBold", 40), fill=SOFT)
        rows.append(r)
    t_rows = [T(48.36), T(50.92), T(53.00)]
    cart = CARTAS.resize((300, int(300 * CARTAS.height / CARTAS.width)), Image.LANCZOS).convert("RGBA")
    cart, cpad = shadowed(rounded(cart, 10), 20, (0, 14), 110)
    gift = Image.new("RGBA", (520, 230), (0, 0, 0, 0)); gd = ImageDraw.Draw(gift)
    gd.rounded_rectangle((0, 0, 330, 74), 37, fill=GOLD); gd.text((165, 37), "DE REGALO", font=font("Black", 40), fill="white", anchor="mm")
    gd.text((4, 104), "Cartas de", font=font("ExtraBold", 56), fill=BROWN)
    gd.text((4, 166), "conexión", font=font("ExtraBold", 56), fill=BROWN)
    t_gift = T(58.16)
    def frame(t):
        tt = t + d[0]; im = bg.copy()
        appear(im, head, (W / 2 - head.width / 2, 130), t, 0.0)
        ImageDraw.Draw(im).rounded_rectangle((W / 2 - 70, 250, W / 2 - 70 + 140 * ease(t / 0.6), 258), 4, fill=GOLD)
        for i, (r, t0) in enumerate(zip(rows, t_rows)):
            appear(im, r, (90, 320 + i * 185), tt, t0)
        if tt > t_gift:
            pop(im, cart, (90 + 150, 1090), tt, t_gift, 0.45)
            appear(im, gift, (450, 975), tt, t_gift + 0.25)
        return im
    return frame

def gfx_precio(d):
    art = PROD_ART.resize((W, int(W * PROD_ART.height / PROD_ART.width)), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", art.size, 255); md = ImageDraw.Draw(m)
    for i in range(140):  # bordes arriba y abajo fundidos con el fondo
        md.line((0, art.height - 1 - i, W, art.height - 1 - i), fill=int(255 * i / 140))
        md.line((0, i, W, i), fill=min(255, int(255 * i / 60)))
    art.putalpha(m)
    base = cream_bg(); base.alpha_composite(art, (0, 90))
    price = Image.new("RGBA", (520, 156), (0, 0, 0, 0)); pd = ImageDraw.Draw(price)
    pd.rounded_rectangle((0, 0, 519, 155), 78, fill=(201, 87, 63, 255))
    pd.text((260, 78), "19,90 €", font=font("Black", 96), fill="white", anchor="mm")
    price, ppad = shadowed(price, 20, (0, 12), 120)
    sub = text_sprite("eBook + Cartas de regalo · descarga inmediata", font("SemiBold", 40), SOFT)
    t_price = T(65.34); t_sub = T(62.68); t_pack = T(68.02)
    pk = Image.new("RGBA", (760, 92), (0, 0, 0, 0)); kd = ImageDraw.Draw(pk)
    kd.rounded_rectangle((0, 0, 759, 91), 46, fill=(255, 252, 245, 255), outline=GOLD + (255,), width=4)
    f1, f2 = font("SemiBold", 40), font("ExtraBold", 42)
    a_, b_ = "o el Pack Completo por ", "44,90 €"
    x_ = (760 - f1.getlength(a_) - f2.getlength(b_)) / 2
    kd.text((x_, 46), a_, font=f1, fill=BROWN, anchor="lm"); kd.text((x_ + f1.getlength(a_), 46), b_, font=f2, fill=(201, 87, 63), anchor="lm")
    n = END - d[0]
    def frame(t):
        tt = t + d[0]
        z = 1.0 + 0.05 * (t / n)
        im = base.resize((int(W * z), int(H * z)), Image.BILINEAR)
        ox, oy = (im.width - W) // 2, int((im.height - H) * 0.25)
        im = im.crop((ox, oy, ox + W, oy + H))
        appear(im, sub, (W / 2 - sub.width / 2, 1225), tt, t_sub)
        pop(im, price, (W / 2, 1105), tt, t_price, 0.45)
        appear(im, pk, (W / 2 - pk.width / 2, 1290), tt, t_pack, 0.6)
        return im
    return frame

def gfx_regalo(d):
    bg = cream_bg()
    cart = CARTAS.resize((470, int(470 * CARTAS.height / CARTAS.width)), Image.LANCZOS).convert("RGBA")
    cart, cpad = shadowed(rounded(cart, 12), 26, (0, 20), 120)
    pill = Image.new("RGBA", (420, 96), (0, 0, 0, 0)); pd = ImageDraw.Draw(pill)
    pd.rounded_rectangle((0, 0, 419, 95), 48, fill=GOLD + (255,)); pd.text((210, 48), "DE REGALO", font=font("Black", 52), fill="white", anchor="mm")
    title = text_sprite("Cartas de conexión", font("Black", 76), BROWN)
    sub = text_sprite("incluidas con tu eBook", font("SemiBold", 46), SOFT)
    cy = 300 + (cart.height - 2 * cpad) / 2
    def frame(t):
        im = bg.copy()
        pop(im, pill, (W / 2, 190), t, 0.0, 0.4)
        pop(im, cart, (W / 2, cy + 20), t, 0.15, 0.5)
        y = 300 + cart.height - 2 * cpad + 60
        appear(im, title, (W / 2 - title.width / 2, y), t, 0.9)
        appear(im, sub, (W / 2 - sub.width / 2, y + 110), t, 1.3)
        return im
    return frame

GFX = {"movil": gfx_movil, "lista": gfx_lista, "contenido": gfx_contenido, "regalo": gfx_regalo, "precio": gfx_precio}

def render_gfx(name, d, out):
    s, e = T(d[0]) if d[0] > 0 else 0.0, T(d[1]) if d[1] < END else END
    fr = GFX[name]((s, e)); n = int(round((e - s) * FPS))
    p = subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - "
                         f"-c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p {out}", shell=True, stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(fr(i / FPS).convert("RGB").tobytes())
    p.stdin.close(); p.wait()

def zexpr(kind, n):
    return {"in": f"1.0+0.10*on/{n}", "out": f"1.10-0.10*on/{n}", "slow": f"1.0+0.06*on/{n}"}[kind]

def bounds(k):
    s, e = SEG[k][0], SEG[k][1]
    return (0.0 if k == 0 else T(s)), (END if e >= END else T(e))

XF = 0.35
def render_segments():
    files = []
    for k, (s, e, kind, src, zm) in enumerate(SEG):
        out = f"{BUILD}/s{k:02d}.mp4"; files.append(out)
        if kind == "gfx":
            t0, t1 = bounds(k)
            fr = GFX[src]((t0, t1)); n = int(round((t1 - t0 + (XF if k < len(SEG) - 1 else 0)) * FPS))
            p = subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - "
                                 f"-c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p {out}", shell=True, stdin=subprocess.PIPE)
            for i in range(n): p.stdin.write(fr(i / FPS).convert("RGB").tobytes())
            p.stdin.close(); p.wait(); print(k, src, f"{t1-t0:.2f}s gfx"); continue
        t0, t1 = bounds(k); n = int(round((t1 - t0 + XF) * FPS))
        vf = (f"scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,"
              f"zoompan=z='{zexpr(zm, n)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
              f"eq=saturation=1.05:contrast=1.02,setsar=1")
        run(f"ffmpeg -v error -y -loop 1 -framerate {FPS} -i '{IMG}/{src}' -vf \"{vf}\" -frames:v {n} "
            f"-c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p {out}")
        print(k, src, f"{t1-t0:.2f}s")
    # fundidos cruzados suaves de 0,35 s
    # fundidos cruzados suaves: cada plano se alarga XF para que los cortes caigan en su sitio
    ins = " ".join(f"-i {f}" for f in files); fc = ""; prev = "[0:v]"
    for k in range(1, len(files)):
        fc += f"{prev}[{k}:v]xfade=transition=fade:duration={XF}:offset={bounds(k)[0]:.3f}[x{k}];"; prev = f"[x{k}]"
    run(f"ffmpeg -v error -y {ins} -filter_complex \"{fc[:-len(prev)-1]}[v]\" "
        f"-map \"[v]\" -c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p {BUILD}/video.mp4")

# ---------------------------------------------------------------- subtítulos
# (texto, inicio en la voz, fin opcional, palabras resaltadas)
SUBS = [
    ("Si tu compañero", 0.00, None, []), ("ya tiene el hocico blanco,", 0.96, None, ["hocico blanco"]),
    ("este vídeo es para ti.", 2.86, 5.0, ["para ti"]),
    ("Un día te das cuenta", 5.48, None, []), ("de que ya no corre igual,", 6.70, None, ["no corre igual"]),
    ("de que duerme más…", 8.54, 9.9, ["duerme más"]),
    ("Y te entra miedo", 10.68, None, ["miedo"]), ("de que el tiempo se acabe.", 11.62, 13.3, ["tiempo"]),
    ("Pero esta etapa", 13.62, None, []), ("no es el final.", 14.70, 16.2, ["no es el final"]),
    ("Es la etapa en la que", 16.58, None, []), ("más te necesita…", 18.12, 19.6, ["más te necesita"]),
    ("y en la que más podéis", 20.04, None, []), ("disfrutar juntos.", 21.04, 22.4, ["disfrutar juntos"]),
    ("Hay una cosa que", 23.00, None, []), ("casi nadie hace", 24.02, None, ["casi nadie"]),
    ("con su abuelito", 24.98, None, ["abuelito"]), ("de cuatro patas…", 25.88, None, []),
    ("y lo cambia todo.", 26.86, 28.6, ["cambia todo"]),
    ("Por eso creé", 28.95, None, []), ("Edad Dorada:", 30.08, None, ["Edad Dorada"]),
    ("un eBook para", 31.48, None, ["eBook"]), ("acompañarle", 32.60, None, []),
    ("con más calma,", 33.38, None, ["calma"]), ("más conexión", 34.66, None, ["conexión"]),
    ("y menos culpa.", 35.66, 37.2, ["menos culpa"]),
    ("¿Lo que casi nadie hace?", 37.84, 39.6, ["casi nadie"]),
    ("Apuntar los momentos", 40.12, None, ["momentos"]), ("que quieres vivir con él…", 41.36, None, []),
    ("y vivirlos,", 42.76, None, ["vivirlos"]), ("uno a uno,", 44.30, None, []), ("sin esperar.", 45.48, 46.9, ["sin esperar"]),
    ("Dentro tienes", 47.62, None, []), ("20 momentos", 48.36, None, ["20 momentos"]),
    ("para vivir juntos,", 49.28, None, []), ("un ritual diario", 50.92, None, ["ritual diario"]),
    ("de 10 minutos,", 52.04, None, ["10 minutos"]), ("y alimentación", 53.00, None, ["alimentación"]),
    ("y ejercicios", 54.70, None, ["ejercicios"]), ("adaptados a su edad.", 55.86, 57.6, ["a su edad"]),
    ("Y de regalo,", 58.16, None, ["regalo"]), ("las Cartas de conexión.", 59.26, 61.2, ["Cartas de conexión"]),
    ("Toca el botón", 61.66, None, ["botón"]), ("y descárgalo al momento", 62.68, None, ["al momento"]),
    ("por solo 19,90 €.", 64.38, 67.5, ["19,90 €"]),
    ("Él no sabe", 68.02, None, []), ("cuánto tiempo queda…", 68.82, None, ["cuánto tiempo"]),
    ("pero tú puedes hacer", 70.68, None, []), ("que cada día cuente.", 71.78, 74.6, ["cada día cuente"]),
]
GFX_SPANS = [(28.70, 999)]   # sobre gráficos: marrón con dorado

def ts(t):
    return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"

def write_ass():
    hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Inter ExtraBold,88,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,5.5,3,2,50,50,420,1
Style: SubDark,Inter ExtraBold,88,&H001F2A3A,&H001F2A3A,&H00E8F4FB,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,2,50,50,420,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    subs = [x for x in SUBS if not (CUT[0] < x[1] < CUT[1])]
    for i, (txt, s, e, hls) in enumerate(subs):
        nxt = subs[i + 1][1] if i + 1 < len(subs) else None
        e = e if e is not None else nxt
        dark = any(a <= s < b for a, b in GFX_SPANS)
        hc, nc = ("&H1E8FC8&", "&H1F2A3A&") if dark else ("&H00E1FF&", "&HFFFFFF&")
        for w in hls: txt = txt.replace(w, "{\\c" + hc + "}" + w + "{\\c" + nc + "}", 1)
        ev.append(f"Dialogue: 1,{ts(T(s))},{ts(T(e))},{'SubDark' if dark else 'Sub'},,0,0,0,,{txt}")
    open(f"{BUILD}/subs.ass", "w").write(hdr + "\n".join(ev) + "\n")

# ---------------------------------------------------------------- música suave (generada, sin créditos)
def make_music(out):
    sr = 44100; n = int(sr * (END + 1)); x = np.zeros(n)
    bpm = 66; beat = 60 / bpm
    def hz(m): return 440 * 2 ** ((m - 69) / 12)
    chords = [[48, 55, 64, 67, 71], [45, 52, 60, 64, 67], [41, 48, 57, 60, 64], [43, 50, 59, 62, 67]]  # Cmaj7 Am7 Fmaj7 G
    t_note = np.arange(int(sr * 4.5)) / sr
    def note(m, amp, dec=1.6):
        f = hz(m)
        w = (np.sin(2*np.pi*f*t_note) + 0.35*np.sin(2*np.pi*2*f*t_note) + 0.12*np.sin(2*np.pi*3*f*t_note))
        env = np.minimum(1, t_note / 0.012) * np.exp(-t_note / dec)
        return amp * w * env
    t = 0.0; ci = 0
    while t < END:
        ch = chords[ci % 4]
        i0 = int(t * sr); pad = note(ch[0] - 12, 0.22, 3.0) + note(ch[1], 0.10, 3.0)
        x[i0:i0 + len(pad)] += pad[: n - i0]
        for b, m in enumerate([ch[2], ch[3], ch[4], ch[3], ch[2], ch[3], ch[4], ch[3] + 12]):
            j = int((t + b * beat / 1) * sr)
            if j >= n: break
            s_ = note(m, 0.07 if b % 2 else 0.09, 1.2); x[j:j + len(s_)] += s_[: n - j]
        t += 8 * beat; ci += 1
    x /= np.max(np.abs(x)) + 1e-9
    (x * 0.8 * 32767).astype(np.int16).tofile(f"{BUILD}/music_raw.pcm")
    run(f"ffmpeg -v error -y -f s16le -ar {sr} -ac 1 -i {BUILD}/music_raw.pcm "
        f"-af \"aecho=0.8:0.7:60|130|240:0.35|0.25|0.18,lowpass=f=5200,aformat=channel_layouts=stereo,"
        f"afade=t=in:d=1.5,afade=t=out:st={END-2.5:.2f}:d=2.5,loudnorm=I=-29:TP=-3\" -ar 44100 {out}")

# ---------------------------------------------------------------- final
def final():
    run(f"ffmpeg -v error -y -i '{VOZ_SRC}' -filter_complex \"[0:a]atrim=0:{CUT[0]},afade=t=out:st={CUT[0]-0.03}:d=0.03,asetpts=PTS-STARTPTS[a];"
        f"[0:a]atrim={CUT[1]},asetpts=PTS-STARTPTS,afade=t=in:d=0.03[b];[a][b]concat=n=2:v=0:a=1[o]\" -map \"[o]\" {BUILD}/voz_recortada.wav")
    run(f"ffmpeg -v error -y -i {BUILD}/voz_recortada.wav -af \"loudnorm=I=-15:TP=-1.5:LRA=11,aformat=channel_layouts=stereo,"
        f"adelay={int(VOFF*1000)}|{int(VOFF*1000)},apad\" -ar 44100 -t {END:.2f} {BUILD}/voz.wav")
    make_music(f"{BUILD}/musica.wav")
    vf = f"ass={BUILD}/subs.ass"
    out_dir = f"{HERE}/video"; os.makedirs(out_dir, exist_ok=True)
    run(f"ffmpeg -v error -y -i {BUILD}/video.mp4 -i {BUILD}/voz.wav -vf \"{vf}\" -map 0:v -map 1:a -t {END:.2f} "
        f"-c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -r {FPS} -c:a aac -b:a 192k -movflags +faststart "
        f"{out_dir}/anuncio_edad_dorada_solo_voz.mp4")
    run(f"ffmpeg -v error -y -i {BUILD}/video.mp4 -i {BUILD}/voz.wav -i {BUILD}/musica.wav -filter_complex "
        f"\"[2:a][1:a]sidechaincompress=threshold=0.08:ratio=2:attack=40:release=500[m];[1:a][m]amix=inputs=2:normalize=0,"
        f"alimiter=limit=0.95[a];[0:v]{vf}[v]\" -map \"[v]\" -map \"[a]\" -t {END:.2f} "
        f"-c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -r {FPS} -c:a aac -b:a 192k -movflags +faststart "
        f"{out_dir}/anuncio_edad_dorada_con_musica.mp4")
    print("OK", out_dir)

if __name__ == "__main__":
    if "--frame" in sys.argv:
        t = float(sys.argv[sys.argv.index("--frame") + 1])
        for k in range(len(SEG)):
            t0, t1 = bounds(k)
            if t0 <= t < t1 and SEG[k][2] == "gfx":
                GFX[SEG[k][3]]((t0, t1))(t - t0).convert("RGB").save(f"{BUILD}/frame_{t:.1f}.jpg"); print("saved")
        raise SystemExit
    if "--final" not in sys.argv: render_segments()
    write_ass(); final()
