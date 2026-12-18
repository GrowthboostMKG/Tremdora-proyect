"""Gráficos animados del reel 'Qué hacer si tu perro se escapa'.
Estilo nuevo: plano visto desde arriba, línea fina, fondo crema, marrón, dorado (bien) y rojo suave (error)."""
import subprocess, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 2
W, H = 1080, 1920
FPS = 30
F = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
BG = (250, 243, 231); INK = (58, 42, 31); GOLD = (205, 150, 45); RED = (199, 86, 66)
GREY = (176, 160, 140); SOFT = (236, 222, 196); BROWN = (128, 90, 58); CARD = (255, 250, 242)
GRASS = (231, 233, 208)

def font(w, size): return ImageFont.truetype(F.format(w), int(size * S))
def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def inout(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def prog(t, a, d): return ease((t - a) / d) if d > 0 else (1.0 if t >= a else 0.0)
def mix(c, a, base=BG): return tuple(int(base[i] + (c[i] - base[i]) * a) for i in range(3))

_BG = None
def canvas():
    global _BG
    if _BG is None:
        im = Image.new("RGB", (W * S, H * S), BG)
        glow = Image.new("RGB", (W * S, H * S), BG)
        ImageDraw.Draw(glow).ellipse([-250 * S, 100 * S, (W + 250) * S, 1500 * S], fill=(255, 250, 241))
        _BG = glow.filter(ImageFilter.GaussianBlur(150 * S))
    im = _BG.copy(); return im, ImageDraw.Draw(im)

def P(*v): return [x * S for x in v]
def ctext(d, x, y, s, f, col, anchor="mm"): d.text((x * S, y * S), s, font=f, fill=col, anchor=anchor)
def rrect(d, box, r, **kw): d.rounded_rectangle(P(*box), radius=r * S, **kw)
def circle(d, x, y, r, **kw): d.ellipse(P(x - r, y - r, x + r, y + r), **kw)

def header(d, t, txt, col=BROWN, y=250):
    a = prog(t, 0.0, 0.5)
    ctext(d, 540, y + 20 * (1 - a), txt, font("Bold", 40), mix(col, a))
    w = 70 * a
    d.line(P(540 - w, y + 42, 540 + w, y + 42), fill=mix(GOLD, a), width=3 * S)

def check(d, x, y, s, col, a=1.0):
    if a <= 0: return
    pts = [(x - s, y), (x - s * .3, y + s * .7), (x + s, y - s * .8)]
    seg1 = min(1, a * 2); seg2 = max(0, a * 2 - 1)
    d.line(P(*pts[0], pts[0][0] + (pts[1][0] - pts[0][0]) * seg1, pts[0][1] + (pts[1][1] - pts[0][1]) * seg1), fill=col, width=int(s * .32 * S))
    if seg2 > 0:
        d.line(P(*pts[1], pts[1][0] + (pts[2][0] - pts[1][0]) * seg2, pts[1][1] + (pts[2][1] - pts[1][1]) * seg2), fill=col, width=int(s * .32 * S))

def cross(d, x, y, s, col, a=1.0):
    if a <= 0: return
    a1 = min(1, a * 2); a2 = max(0, a * 2 - 1)
    d.line(P(x - s, y - s, x - s + 2 * s * a1, y - s + 2 * s * a1), fill=col, width=int(s * .3 * S))
    if a2 > 0: d.line(P(x + s, y - s, x + s - 2 * s * a2, y - s + 2 * s * a2), fill=col, width=int(s * .3 * S))

def dog(d, x, y, s, col, face=1, tail=0.0):
    """Perro de perfil, silueta simple. face=1 mira a la derecha, -1 a la izquierda."""
    f = face
    def X(v): return x + v * s * f
    def Y(v): return y + v * s
    # patas
    for lx in (-0.55, -0.3, 0.35, 0.6):
        d.line(P(X(lx), Y(0.15), X(lx), Y(0.62)), fill=col, width=int(0.14 * s * S))
    d.rounded_rectangle(P(min(X(-0.8), X(0.8)), Y(-0.28), max(X(-0.8), X(0.8)), Y(0.3)), radius=0.28 * s * S, fill=col)
    # cola
    tw = math.sin(tail * 9) * 0.12
    d.line(P(X(-0.75), Y(-0.1), X(-1.1), Y(-0.48 + tw)), fill=col, width=int(0.13 * s * S))
    # cuello + cabeza
    d.polygon(P(X(0.45), Y(-0.2), X(0.85), Y(-0.6), X(1.0), Y(-0.35), X(0.75), Y(0.1)), fill=col)
    circle(d, X(0.98), Y(-0.62), 0.3 * s, fill=col)
    d.rounded_rectangle(P(min(X(1.05), X(1.42)), Y(-0.66), max(X(1.05), X(1.42)), Y(-0.42)), radius=0.1 * s * S, fill=col)
    d.polygon(P(X(0.82), Y(-0.78), X(0.78), Y(-0.38), X(0.98), Y(-0.6)), fill=mix(col, 0.75, (60, 40, 28)))

def person(d, x, y, s, col, ring=None, side=False):
    """Persona de pie, silueta simple (cabeza + cuerpo). side=True: de perfil."""
    bw = 0.36 if side else 0.58
    d.rounded_rectangle(P(x - bw * s, y - 0.45 * s, x + bw * s, y + 0.85 * s), radius=0.34 * s * S, fill=col)
    hx = x + (0.08 * s if side else 0)
    circle(d, hx, y - 0.88 * s, 0.36 * s, fill=col)
    if side: d.polygon(P(hx + 0.3 * s, y - 0.95 * s, hx + 0.46 * s, y - 0.82 * s, hx + 0.3 * s, y - 0.75 * s), fill=col)

def dashed(d, pts, upto, col, w=5, dash=18, gap=14):
    """Polilínea discontinua dibujada hasta la fracción 'upto' de su longitud. Devuelve el punto final."""
    segs = list(zip(pts[:-1], pts[1:])); L = [math.dist(a, b) for a, b in segs]; tot = sum(L)
    lim = tot * max(0, min(1, upto)); run = 0; end = pts[0]; on = True; acc = 0
    for (a, b), l in zip(segs, L):
        pos = 0
        while pos < l and run < lim:
            step = min((dash if on else gap) - acc, l - pos, lim - run)
            p0 = (a[0] + (b[0] - a[0]) * pos / l, a[1] + (b[1] - a[1]) * pos / l)
            p1 = (a[0] + (b[0] - a[0]) * (pos + step) / l, a[1] + (b[1] - a[1]) * (pos + step) / l)
            if on: d.line(P(*p0, *p1), fill=col, width=w * S)
            pos += step; run += step; acc += step; end = p1
            if acc >= (dash if on else gap) - 1e-6: on = not on; acc = 0
    return end

def along(pts, u):
    segs = list(zip(pts[:-1], pts[1:])); L = [math.dist(a, b) for a, b in segs]; tot = sum(L); r = tot * max(0, min(1, u))
    for (a, b), l in zip(segs, L):
        if r <= l: return (a[0] + (b[0] - a[0]) * r / l, a[1] + (b[1] - a[1]) * r / l)
        r -= l
    return pts[-1]

def arrowhead(d, p, q, col, s=22):
    ang = math.atan2(q[1] - p[1], q[0] - p[0])
    pts = [q, (q[0] - s * math.cos(ang - .5), q[1] - s * math.sin(ang - .5)), (q[0] - s * math.cos(ang + .5), q[1] - s * math.sin(ang + .5))]
    d.polygon(P(*[c for pt in pts for c in pt]), fill=col)

def pill(d, cx, cy, txt, col, a, fsize=50, icon=None):
    if a <= 0: return
    f = font("ExtraBold", fsize); tw = d.textlength(txt, font=f) / S
    extra = 70 if icon else 0
    w = tw + 90 + extra; h = fsize * 1.9
    sc = 0.85 + 0.15 * a
    box = (cx - w / 2 * sc, cy - h / 2 * sc, cx + w / 2 * sc, cy + h / 2 * sc)
    rrect(d, box, h / 2 * sc, fill=mix(col, a, BG))
    tx = cx + extra / 2
    ctext(d, tx, cy, txt, f, mix(CARD, a, BG))
    if icon == "x": cross(d, cx - w / 2 + 62, cy, 16, CARD, a)
    if icon == "v": check(d, cx - w / 2 + 62, cy, 18, CARD, a)

# ---------------------------------------------------------------- G1: los primeros diez segundos
def g_diez(t, ev):
    im, d = canvas(); a = prog(t, 0, 0.45)
    ctext(d, 540, 330 + 20 * (1 - a), "LOS PRIMEROS", font("Bold", 46), mix(BROWN, a))
    cx, cy, r = 540, 800, 300
    d.ellipse(P(cx - r, cy - r, cx + r, cy + r), outline=mix(SOFT, a), width=26 * S)
    T = ev["dur"] - 0.5
    u = max(0.0, min(1.0, (t - 0.25) / T))           # 0..1 se vacía
    left = 1 - u
    if left > 0:
        d.arc(P(cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * left, fill=mix(GOLD if u < .7 else RED, a), width=26 * S)
        ang = math.radians(-90 + 360 * left)
        circle(d, cx + r * math.cos(ang), cy + r * math.sin(ang), 22, fill=mix(GOLD if u < .7 else RED, a))
    n = max(0, math.ceil(10 * left - 1e-6))
    pulse = 1 + 0.05 * math.exp(-((10 * left) % 1) * 6) if n > 0 else 1
    ctext(d, cx, cy - 10, str(n), font("Black", int(300 * pulse)), mix(INK, a))
    ctext(d, cx, cy + 175, "segundos", font("SemiBold", 44), mix(BROWN, a))
    b = prog(t, ev["todo"], 0.5)
    ctext(d, 540, 1250 + 20 * (1 - b), "lo deciden todo", font("ExtraBold", 66), mix(INK, b))
    return im

# ---------------------------------------------------------------- G2: correr detrás = juego hacia la carretera
def g_persecucion(t, ev):
    im, d = canvas(); header(d, t, "PRIMER ERROR", RED)
    a = prog(t, 0.1, 0.5)
    # carretera arriba
    rrect(d, (-20, 380, 1100, 530), 0, fill=mix((205, 196, 184), a))
    for i in range(9):
        x = i * 140 - (t * 120) % 140
        d.line(P(x, 455, x + 70, 455), fill=mix(CARD, a, (205, 196, 184)), width=6 * S)
    ctext(d, 540, 590, "CARRETERA", font("Bold", 30), mix(GREY, a))
    # parque
    path = [(300, 1200), (420, 1080), (330, 980), (560, 860), (760, 760), (640, 640), (700, 520)]
    u = inout((t - 0.5) / max(0.1, ev["road"] - 0.5))
    end = dashed(d, path, u, mix(RED, a), w=5)
    # perro va delante en el camino, dueño detrás
    du = min(1, u + 0.12)
    dp = along(path, du); op = along(path, max(0, u - 0.18))
    nxt = along(path, min(1, du + 0.02)); face = 1 if nxt[0] >= dp[0] else -1
    bounce = abs(math.sin(t * 11)) * 8
    dog(d, dp[0], dp[1] - 30 - bounce, 60, mix(INK, a), face, t)
    person(d, op[0], op[1] - 30, 56, mix(BROWN, a))
    # "¡Es un juego!" bocadillo
    g = prog(t, ev["juego"], 0.4)
    if g > 0 and t < ev["road"] + 0.2:
        bx, by = dp[0] + 40, dp[1] - 150
        rrect(d, (bx - 170, by - 46, bx + 170, by + 46), 46, fill=mix(GOLD, g))
        ctext(d, bx, by, "¡Qué divertido!", font("ExtraBold", 36), mix(CARD, g, BG))
    # peligro
    k = prog(t, ev["road"], 0.4)
    if k > 0:
        circle(d, 700, 455, 90 + 30 * k, outline=mix(RED, k * .6), width=5 * S)
    pill(d, 540, 1290, "Correr detrás", RED, prog(t, ev["road"] + 0.2, 0.4), icon="x")
    return im

# ---------------------------------------------------------------- G3: volver = castigo
def g_castigo(t, ev):
    im, d = canvas(); header(d, t, "SEGUNDO ERROR", RED)
    a = prog(t, 0.15, 0.5)
    rrect(d, (90, 400, 990, 820), 40, fill=mix(CARD, a), outline=mix(SOFT, a), width=3 * S)
    dog(d, 215, 640, 62, mix(INK, a), 1, t)
    b = prog(t, 0.5, 0.6)
    if b > 0:
        d.line(P(330, 600, 330 + 190 * b, 600), fill=mix(BROWN, b), width=6 * S)
        if b > .95: arrowhead(d, (480, 600), (530, 600), mix(BROWN, b))
    person(d, 620, 610, 62, mix(BROWN, prog(t, 0.7, 0.4)))
    c = prog(t, ev["castigo"], 0.4)
    ctext(d, 740, 600, "=", font("Black", 80), mix(INK, c))
    if c > 0:  # rayo
        bx, by, s = 865, 600, 1.0 + 0.15 * (1 - c)
        pts = [(bx + 10, by - 95), (bx - 45, by + 10), (bx - 5, by + 10), (bx - 20, by + 95), (bx + 45, by - 15), (bx + 5, by - 15)]
        d.polygon(P(*[v for p in [(bx + (px - bx) * s, by + (py - by) * s) for px, py in pts] for v in p]), fill=mix(RED, c))
    ctext(d, 540, 760, "volver a ti  =  bronca", font("SemiBold", 40), mix(BROWN, c))
    # la próxima vez
    n = prog(t, ev["proxima"], 0.5)
    if n <= 0: return im
    rrect(d, (90, 900, 990, 1320), 40, fill=mix(CARD, n), outline=mix(SOFT, n), width=3 * S)
    ctext(d, 540, 975, "La próxima vez…", font("ExtraBold", 50), mix(INK, n))
    person(d, 280, 1180, 62, mix(BROWN, n))
    m = prog(t, ev["noacerca"], 0.8)
    dxp = 640 + 170 * m
    if n > 0:
        dashed(d, [(400, 1170), (dxp - 90, 1170)], 1.0, mix(RED, m), w=5)
        if m > 0.1: arrowhead(d, (dxp - 120, 1170), (dxp - 80, 1170), mix(RED, m))
        dog(d, dxp, 1190, 62, mix(INK, n), 1 if m > 0.05 else -1, t)
    return im

# ---------------------------------------------------------------- G4: 1 de cada 7
def g_siete(t, ev):
    im, d = canvas(); a = prog(t, 0, 0.5)
    ctext(d, 540, 470 + 30 * (1 - a), "1 de cada 7", font("Black", 130), mix(INK, a))
    ctext(d, 540, 590, "perros se pierde alguna vez", font("SemiBold", 44), mix(BROWN, a))
    xs = [120 + i * 138 for i in range(7)]
    lost = prog(t, ev["pierde"], 1.6)
    for i, x in enumerate(xs):
        e = prog(t, 0.25 + i * 0.09, 0.35)
        if e <= 0: continue
        y = 920 + 30 * (1 - e)
        if i == 3:
            col = mix(GOLD, e) if lost == 0 else GOLD
            dx, dy = 180 * lost, 300 * lost
            if lost > 0:
                dashed(d, [(x, y + 10), (x + dx * .6, y + 160 * lost), (x + dx, y + dy)], 1.0, mix(GOLD, 0.7), w=4, dash=10, gap=10)
            fade = 1 - 0.55 * lost
            dog(d, x + dx, y + dy, 50, mix(GOLD, e * fade), 1, t)
            circle(d, x, y - 10, 70, outline=mix(GOLD, e * (1 - lost) * 0.8), width=3 * S)
        else:
            dog(d, x, y, 50, mix(BROWN, e), 1, 0)
    q = prog(t, ev["apunta"], 0.5)
    pill(d, 540, 1290, "Apunta lo que funciona", GOLD, q, fsize=46, icon="v")
    return im

# ---------------------------------------------------------------- G5: corre en dirección contraria
def g_contraria(t, ev):
    im, d = canvas(); header(d, t, "SI NO VIENE")
    a = prog(t, 0.1, 0.5)
    rrect(d, (90, 360, 990, 1200), 46, fill=mix(GRASS, a * .55), outline=mix(SOFT, a), width=3 * S)
    start = (540, 760)
    u = inout((t - ev["corre"]) / 1.8)
    own = [(540, 720), (560, 900), (500, 1080)]
    dg = [(540, 470), (545, 680), (560, 830), (520, 930)]
    op = along(own, u)
    dashed(d, own, u, mix(GOLD, a), w=6)
    dv = inout((t - ev["corre"] - 0.5) / 2.0)
    dp = along(dg, dv)
    if dv > 0: dashed(d, dg, dv, mix(GOLD, .55), w=4, dash=10, gap=10)
    bounce = abs(math.sin(t * 10)) * 6 * (1 if 0 < dv < 1 else 0)
    dog(d, dp[0] + 30, dp[1] - bounce, 56, mix(INK, a), 1, t)
    person(d, op[0], op[1] + 20, 58, mix(BROWN, a))
    # flecha de "tú huyes" al principio
    r = prog(t, 0.4, 0.5) * (1 - prog(t, ev["corre"] + 0.3, 0.3))
    if r > 0:
        ctext(d, 760, 720, "tú", font("ExtraBold", 44), mix(BROWN, r))
        ctext(d, 760, 470, "tu perro", font("ExtraBold", 44), mix(BROWN, r))
    pill(d, 540, 1300, "El juego eres tú", GOLD, prog(t, ev["juego"], 0.45), icon="v")
    return im

# ---------------------------------------------------------------- G6: de frente = amenaza / de lado = invitación
def cone(d, x, y, ang, spread, length, col, a):
    if a <= 0: return
    lay = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    p1 = (x + length * math.cos(ang - spread), y + length * math.sin(ang - spread))
    p2 = (x + length * math.cos(ang + spread), y + length * math.sin(ang + spread))
    ld.polygon(P(x, y, *p1, *p2), fill=col + (int(90 * a),))
    return lay

def g_frente(t, ev):
    im, d = canvas(); header(d, t, "LO QUE CASI NADIE SABE", GOLD)
    a = prog(t, 0.1, 0.5); b = prog(t, ev["lado"], 0.55)
    L = (60, 380, 525, 1300); R = (555, 380, 1020, 1300)
    rrect(d, L, 40, fill=mix(CARD, a), outline=mix(SOFT, a), width=3 * S)
    if b > 0: rrect(d, R, 40, fill=mix(CARD, b), outline=mix(SOFT, b), width=3 * S)
    # izquierda: de frente, mirada fija, el perro se aleja
    ctext(d, 292, 450, "De frente", font("ExtraBold", 48), mix(INK, a))
    m = prog(t, ev["aleja"], 0.9)
    c = prog(t, ev["frente"], 0.5)
    lay = cone(d, 292, 1050, -math.pi / 2, 0.24, 300, RED, c)
    if lay: im.paste(lay, (0, 0), lay); d = ImageDraw.Draw(im)
    person(d, 292, 1100, 56, mix(BROWN, a))
    circle(d, 280, 1050, 6, fill=mix(CARD, a)); circle(d, 304, 1050, 6, fill=mix(CARD, a))
    dog(d, 292 - 10, 700 - 140 * m, 50, mix(INK, a * (1 - .35 * m)), -1 if m > 0.02 else 1, t)
    if m > 0.05:
        d.line(P(292, 760, 292, 760 - 130 * m), fill=mix(RED, m), width=5 * S)
        arrowhead(d, (292, 770 - 130 * m), (292, 735 - 130 * m), mix(RED, m))
    k = prog(t, ev["amenaza"], 0.45)
    if k > 0:
        rrect(d, (110, 1170, 475, 1255), 42, fill=mix(RED, k, CARD))
        ctext(d, 318, 1212, "Amenaza", font("ExtraBold", 40), mix(CARD, k, CARD))
        cross(d, 160, 1212, 14, mix(CARD, k, CARD), k)
    # derecha: de lado, mirada fuera, el perro viene solo
    if b > 0:
        ctext(d, 787, 450, "De lado", font("ExtraBold", 48), mix(INK, b))
        cc = cone(d, 830, 1050, 0.25, 0.22, 165, GOLD, b)
        if cc: im.paste(cc, (0, 0), cc); d = ImageDraw.Draw(im)
        person(d, 800, 1100, 56, mix(BROWN, b), side=True)
        v = prog(t, ev["vendra"], 1.2)
        dash_end = 700 + 260 * v
        if v > 0: dashed(d, [(745, 680), (745, dash_end)], 1.0, mix(GOLD, v), w=4, dash=10, gap=10)
        dog(d, 745, 690 + 260 * v - 60, 50, mix(INK, b), -1, t)
        rrect(d, (600, 1170, 975, 1255), 42, fill=mix(GOLD, b, CARD))
        ctext(d, 812, 1212, "Invitación", font("ExtraBold", 40), mix(CARD, b, CARD))
        check(d, 645, 1212, 15, mix(CARD, b, CARD), b)
    return im

GFX = {"diez": g_diez, "persecucion": g_persecucion, "castigo": g_castigo,
       "siete": g_siete, "contraria": g_contraria, "frente": g_frente}

def render(name, dur, ev, out):
    n = int(round(dur * FPS)); ev = dict(ev, dur=dur)
    p = subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - "
                         f"-c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p {out}", shell=True, stdin=subprocess.PIPE)
    for i in range(n):
        im = GFX[name](i / FPS, ev).resize((W, H), Image.LANCZOS)
        p.stdin.write(im.tobytes())
    p.stdin.close(); return p.wait()

if __name__ == "__main__":   # vista previa: un fotograma de cada gráfico
    import sys
    demo = {"diez": (2.4, {"todo": 1.4}), "persecucion": (5.6, {"juego": 2.0, "road": 4.4}),
            "castigo": (6.5, {"castigo": 2.5, "proxima": 4.0, "noacerca": 5.0}),
            "siete": (3.4, {"pierde": 1.2, "apunta": 2.4}), "contraria": (3.4, {"corre": 0.6, "juego": 2.6}),
            "frente": (9.0, {"frente": 1.0, "aleja": 3.6, "amenaza": 5.4, "lado": 7.2, "vendra": 7.8})}
    for k, (dur, ev) in demo.items():
        GFX[k](dur - 0.05, dict(ev, dur=dur)).resize((540, 960), Image.LANCZOS).save(f"{sys.argv[1]}/prev_{k}.png")
