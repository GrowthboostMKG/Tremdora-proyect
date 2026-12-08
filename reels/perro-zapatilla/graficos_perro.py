"""Gráficos animados del reel 'Tu perro y la zapatilla' (paleta crema/dorado Tremdora)."""
import subprocess, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 2
W, H = 1080, 1920
FPS = 30
F = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
BG = (251, 244, 232); INK = (58, 42, 31); GOLD = (212, 154, 42); RED = (201, 87, 63)
GREY = (170, 155, 136); SOFT = (238, 224, 198); BROWN = (139, 98, 62)

def font(w, size): return ImageFont.truetype(F.format(w), int(size * S))
def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def prog(t, a, d): return ease((t - a) / d) if d > 0 else (1.0 if t >= a else 0.0)
def mix(c, a, base=BG): return tuple(int(base[i] + (c[i] - base[i]) * a) for i in range(3))
def lerpc(c1, c2, a): return tuple(int(c1[i] + (c2[i] - c1[i]) * a) for i in range(3))

_BG = None
def canvas():
    global _BG
    if _BG is None:
        im = Image.new("RGB", (W * S, H * S), BG)
        glow = Image.new("RGB", (W * S, H * S), BG)
        ImageDraw.Draw(glow).ellipse([-300 * S, -200 * S, (W + 300) * S, 1300 * S], fill=(255, 249, 238))
        _BG = Image.blend(im, glow.filter(ImageFilter.GaussianBlur(160 * S)), 1.0)
    im = _BG.copy(); return im, ImageDraw.Draw(im)

def ctext(d, x, y, s, f, col, anchor="mm"):
    d.text((x * S, y * S), s, font=f, fill=col, anchor=anchor)

def paw(d, x, y, r, col):
    d.ellipse([(x - r) * S, (y - r * .6) * S, (x + r) * S, (y + r * 1.1) * S], fill=col)
    for dx, dy in ((-1.05, -1.1), (-0.38, -1.6), (0.38, -1.6), (1.05, -1.1)):
        rr = r * .42
        d.ellipse([(x + dx * r - rr) * S, (y + dy * r - rr) * S, (x + dx * r + rr) * S, (y + dy * r + rr) * S], fill=col)

def rrect(d, box, r, **kw):
    d.rounded_rectangle([v * S for v in box], radius=r * S, **kw)

# ---------------------------------------------------------------- 1: tu olor se va apagando
def g_olor(t, ev):
    im, d = canvas()
    a = prog(t, 0, .5)
    paw(d, 540, 205, 22, mix(GOLD, a))
    ctext(d, 540, 300, "Tu olor en casa", font("Black", 76), mix(INK, a))
    ctext(d, 540, 385, "mientras estás fuera", font("Medium", 38), mix(GREY, a))
    # vaso
    X0, X1, Y0, Y1 = 380, 700, 520, 1280
    rrect(d, (X0, Y0, X1, Y1), 46, outline=mix(INK, a), width=7 * S, fill=mix((255, 252, 245), a))
    # nivel: baja hora a hora
    hrs = ev["hours"]                      # tiempos en los que cae cada hora
    lvl = 1.0
    for k, th in enumerate(hrs):
        lvl -= 0.17 * prog(t, th, .7)
    top = Y1 - 14 - (Y1 - Y0 - 28) * lvl
    if a > 0:
        col = lerpc(GOLD, (226, 186, 110), 1 - lvl)
        rrect(d, (X0 + 14, top, X1 - 14, Y1 - 14), 34, fill=mix(col, a))
    # escala de horas a la izquierda
    for k, th in enumerate(hrs):
        al = prog(t, th, .4)
        y = Y1 - 14 - (Y1 - Y0 - 28) * (1 - 0.17 * (k + 1))
        d.line([((X0 - 40) * S, y * S), ((X0 - 12) * S, y * S)], fill=mix(GREY, al), width=4 * S)
        ctext(d, X0 - 56, y, f"{k + 1} h", font("Bold", 40), mix(BROWN, al), "rm")
    # marca dorada: lo que queda cuando sueles llegar
    if t > ev["mark"]:
        al = prog(t, ev["mark"], .6)
        y = Y1 - 14 - (Y1 - Y0 - 28) * (1 - 0.17 * len(hrs))
        for x in range(X0 - 10, X1 + 30, 28):
            d.line([(x * S, y * S), ((x + 16) * S, y * S)], fill=mix(GOLD, al), width=6 * S)
        ctext(d, X1 + 44, y - 26, "cuando", font("ExtraBold", 40), mix(INK, al), "lm")
        ctext(d, X1 + 44, y + 24, "sueles llegar", font("ExtraBold", 40), mix(INK, al), "lm")
    return im

# ---------------------------------------------------------------- 2: se pasa tu hora de siempre
def g_hora(t, ev):
    im, d = canvas()
    a = prog(t, 0, .5)
    ctext(d, 540, 250, "Tu hora de siempre…", font("Black", 72), mix(INK, a))
    cx, cy, R = 540, 700, 300
    d.ellipse([(cx - R) * S, (cy - R) * S, (cx + R) * S, (cy + R) * S], fill=mix((255, 252, 245), a),
              outline=mix(INK, a), width=8 * S)
    ang = lambda h: math.radians(h * 30 - 90)
    # franja dorada = tu hora habitual (las 7)
    usual = 7
    d.pieslice([(cx - R + 16) * S, (cy - R + 16) * S, (cx + R - 16) * S, (cy + R - 16) * S],
               usual * 30 - 90 - 9, usual * 30 - 90 + 9, fill=mix((246, 214, 150), a))
    # franja roja creciente = el retraso
    hand_h = 6.2 + 3.0 * prog(t, ev["start"], ev["late"] - ev["start"] + 1.6)
    if hand_h > usual:
        d.pieslice([(cx - R + 16) * S, (cy - R + 16) * S, (cx + R - 16) * S, (cy + R - 16) * S],
                   usual * 30 - 90 + 9, hand_h * 30 - 90, fill=mix((240, 196, 182), a))
    for h in range(12):
        x0, y0 = cx + (R - 22) * math.cos(ang(h)), cy + (R - 22) * math.sin(ang(h))
        x1, y1 = cx + (R - 52) * math.cos(ang(h)), cy + (R - 52) * math.sin(ang(h))
        d.line([(x0 * S, y0 * S), (x1 * S, y1 * S)], fill=mix(INK, a), width=(7 if h % 3 == 0 else 4) * S)
    # aguja
    hx, hy = cx + (R - 90) * math.cos(ang(hand_h)), cy + (R - 90) * math.sin(ang(hand_h))
    d.line([(cx * S, cy * S), (hx * S, hy * S)], fill=mix(INK, a), width=14 * S)
    d.ellipse([(cx - 20) * S, (cy - 20) * S, (cx + 20) * S, (cy + 20) * S], fill=mix(GOLD, a))
    # etiqueta dorada
    lx, ly = cx + (R + 40) * math.cos(ang(usual)), cy + (R + 40) * math.sin(ang(usual))
    ctext(d, lx - 10, ly + 14, "tu hora", font("ExtraBold", 38), mix(GOLD, a), "rm")
    if hand_h > usual + 0.6:
        al = prog(t, ev["start"] + 1.0, .5)
        ctext(d, cx + 130, cy - 120, "+2 h", font("Black", 74), mix(RED, al), "mm")
    # barra de olor casi vacía
    if t > ev["late"]:
        al = prog(t, ev["late"], .5)
        ctext(d, 540, 1105, "tu olor en casa", font("Bold", 42), mix(INK, al))
        BX0, BX1, BY = 200, 880, 1195
        rrect(d, (BX0, BY - 34, BX1, BY + 34), 34, outline=mix(INK, al), width=6 * S, fill=mix((255, 252, 245), al))
        lvl = 0.32 - 0.24 * prog(t, ev["late"] + .3, 1.6)
        rrect(d, (BX0 + 10, BY - 24, BX0 + 10 + (BX1 - BX0 - 20) * lvl, BY + 24), 24, fill=mix(RED, al))
        if t > ev["late"] + 1.0:
            ctext(d, 540, 1300, "casi no queda nada de ti", font("ExtraBold", 44), mix(RED, prog(t, ev["late"] + 1.0, .5)))
    return im

# ---------------------------------------------------------------- 3: estudio de Suecia
def g_suecia(t, ev):
    im, d = canvas()
    a = prog(t, 0, .5)
    paw(d, 540, 175, 22, mix(GOLD, a))
    ctext(d, 540, 270, "Estudio · Suecia, 2011", font("Black", 70), mix(INK, a))
    ctext(d, 540, 350, "¿Con cuánta fuerza te saluda al volver?", font("Medium", 36), mix(GREY, a))
    BASE, TOP = 1250, 560
    d.line([(150 * S, BASE * S), (930 * S, BASE * S)], fill=mix(INK, a), width=6 * S)
    bars = [(330, "30 min", ev["b30"], 0.30, BROWN), (750, "2 horas", ev["b2h"], 0.95, GOLD)]
    for x, lab, tt, hgt, col in bars:
        al = prog(t, ev["labels"], .5)
        ctext(d, x, BASE + 60, lab, font("ExtraBold", 50), mix(INK, al))
        g = prog(t, tt, 1.3)
        if g > 0:
            top = BASE - (BASE - TOP) * hgt * g
            rrect(d, (x - 120, top, x + 120, BASE - 3), 26, fill=col)
    if t > ev["b2h"] + .8:
        pa = prog(t, ev["b2h"] + .8, .5)
        top = BASE - (BASE - TOP) * 0.95
        ctext(d, 750, top - 110, "¡mucha más", font("Black", 46), mix(GOLD, pa))
        ctext(d, 750, top - 56, "fuerza!", font("Black", 46), mix(GOLD, pa))
    ctext(d, 540, 1390, "Rehn y Keeling (2011), Applied Animal Behaviour Science", font("Medium", 26), mix(GREY, a))
    return im

GFX = {"olor": g_olor, "hora": g_hora, "suecia": g_suecia}

def render(name, dur, ev, out):
    n = int(round(dur * FPS))
    p = subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - "
                         f"-c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p {out}", shell=True, stdin=subprocess.PIPE)
    for i in range(n):
        im = GFX[name](i / FPS, ev).resize((W, H), Image.LANCZOS)
        p.stdin.write(im.tobytes())
    p.stdin.close(); return p.wait()
