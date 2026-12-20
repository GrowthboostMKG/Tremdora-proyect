"""Gráficos animados del reel 'Perros y gatos con los fuegos artificiales' (Tremdora).
Estilo nuevo «Noche dorada»: fondo azul noche, chispas doradas lentas, tarjetas de cristal con borde dorado,
texto crema, cifras doradas, rojo suave solo para el mito. Distinto a los reels anteriores (crema / línea fina)."""
import subprocess, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 2
W, H = 1080, 1920
FPS = 30
TOP = (15, 26, 46); BOT = (28, 43, 71)
GOLD = (224, 180, 92); GOLD2 = (246, 214, 140); CREAM = (245, 236, 217); RED = (217, 119, 107)
MUTED = (150, 160, 182); NAVY = (15, 26, 46)
FI = "/usr/share/fonts/opentype/inter/{}.otf"
FSERIF = "/usr/share/fonts/truetype/crosextra/Caladea-{}.ttf"

def font(name, size): return ImageFont.truetype(FI.format(name), int(size * S))
def serif(style, size): return ImageFont.truetype(FSERIF.format(style), int(size * S))
def clamp(x): return max(0.0, min(1.0, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def inout(x): x = clamp(x); return x * x * (3 - 2 * x)
def back(x):
    x = clamp(x); c = 1.5
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def prog(t, a, d): return ease((t - a) / d) if d > 0 else (1.0 if t >= a else 0.0)
def P(*v): return [x * S for x in v]
def rgba(c, a): return (c[0], c[1], c[2], int(255 * clamp(a)))

# ---------- fondo: degradado azul noche + halo cálido + chispas ----------
_BG = None
def background():
    global _BG
    if _BG is None:
        im = Image.new("RGB", (W * S, H * S))
        d = ImageDraw.Draw(im)
        for y in range(H * S):
            k = y / (H * S)
            d.line([(0, y), (W * S, y)], fill=tuple(int(TOP[i] + (BOT[i] - TOP[i]) * k) for i in range(3)))
        glow = Image.new("L", (W * S, H * S), 0)
        ImageDraw.Draw(glow).ellipse(P(140, 380, 940, 1180), fill=70)
        glow = glow.filter(ImageFilter.GaussianBlur(200 * S))
        warm = Image.new("RGB", (W * S, H * S), (90, 70, 50))
        im = Image.composite(warm, im, glow)
        _BG = im
    return _BG

def _sprite(r, blur):
    pad = int((r + blur * 3) * S)
    im = Image.new("L", (pad * 2, pad * 2), 0)
    ImageDraw.Draw(im).ellipse([pad - r * S, pad - r * S, pad + r * S, pad + r * S], fill=255)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur * S))
    return im
random.seed(7)
SPARKS = [dict(x=random.uniform(0, W), y=random.uniform(-100, H), r=random.choice([2, 3, 3, 4, 6, 9]),
               v=random.uniform(8, 26), ph=random.uniform(0, 6.28), sp=random.uniform(0.6, 1.6),
               a=random.uniform(0.25, 0.75)) for _ in range(46)]
_SPR = {}
def sparks(im, t):
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    for s in SPARKS:
        r = s["r"]; blur = 1 if r <= 3 else r * 0.9
        key = (r, blur)
        if key not in _SPR: _SPR[key] = _sprite(r, blur)
        spr = _SPR[key]
        y = (s["y"] + s["v"] * t) % (H + 200) - 100
        x = s["x"] + 10 * math.sin(t * 0.5 + s["ph"])
        a = s["a"] * (0.55 + 0.45 * math.sin(t * s["sp"] * 2 + s["ph"]))
        col = Image.new("RGBA", spr.size, GOLD2 + (0,))
        col.putalpha(spr.point(lambda p, a=a: int(p * a)))
        lay.alpha_composite(col, (int(x * S - spr.size[0] / 2), int(y * S - spr.size[1] / 2)))
    im.alpha_composite(lay)

def frame(t):
    im = background().convert("RGBA"); sparks(im, t)
    return im

# ---------- utilidades de dibujo ----------
def layer(im): return Image.new("RGBA", im.size, (0, 0, 0, 0))
def card(im, box, a=1.0, r=44, border=GOLD, glowc=GOLD):
    """Tarjeta de cristal esmerilado con borde dorado fino y brillo cálido."""
    if a <= 0: return
    x0, y0, x1, y1 = [int(round(v)) for v in box]
    g = layer(im)
    ImageDraw.Draw(g).rounded_rectangle(P(x0, y0, x1, y1), radius=r * S, outline=rgba(glowc, 0.55 * a), width=10 * S)
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(18 * S)))
    base = im.crop(P(x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(14 * S))
    m = Image.new("L", base.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, base.size[0] - 1, base.size[1] - 1], radius=r * S, fill=int(255 * a))
    im.paste(base, P(x0, y0)[:2], m)
    c = layer(im); d = ImageDraw.Draw(c)
    d.rounded_rectangle(P(x0, y0, x1, y1), radius=r * S, fill=(255, 255, 255, int(20 * a)),
                        outline=rgba(border, 0.95 * a), width=int(2.5 * S))
    d.rounded_rectangle(P(x0 + 3, y0 + 3, x1 - 3, y0 + 90), radius=(r - 3) * S, fill=(255, 255, 255, int(10 * a)))
    im.alpha_composite(c)

def text(im, x, y, s, f, col, a=1.0, anchor="mm", glow=False):
    if a <= 0: return
    if glow:
        g = layer(im); ImageDraw.Draw(g).text((x * S, y * S), s, font=f, fill=rgba(col, 0.8 * a), anchor=anchor)
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(12 * S)))
    l = layer(im); ImageDraw.Draw(l).text((x * S, y * S), s, font=f, fill=rgba(col, a), anchor=anchor)
    im.alpha_composite(l)

def header(im, t, kicker, title, y=300):
    a = prog(t, 0.0, 0.45)
    text(im, 540, y - 70 + 14 * (1 - a), kicker, font("Inter-SemiBold", 30), GOLD, a)
    text(im, 540, y + 14 * (1 - a), title, serif("Italic", 84), CREAM, a)
    w = 90 * prog(t, 0.15, 0.6)
    l = layer(im); d = ImageDraw.Draw(l)
    d.line(P(540 - w, y + 70, 540 + w, y + 70), fill=rgba(GOLD, a), width=int(2 * S))
    d.ellipse(P(540 - 5, y + 65, 540 + 5, y + 75), fill=rgba(GOLD, a))
    im.alpha_composite(l)

def glowline(im, pts, col, width, a=1.0, glow=True):
    if a <= 0 or len(pts) < 2: return
    if glow:
        g = layer(im); ImageDraw.Draw(g).line([(x * S, y * S) for x, y in pts], fill=rgba(col, 0.6 * a), width=int((width + 8) * S), joint="curve")
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(10 * S)))
    l = layer(im); ImageDraw.Draw(l).line([(x * S, y * S) for x, y in pts], fill=rgba(col, a), width=int(width * S), joint="curve")
    im.alpha_composite(l)

def partial(pts, f):
    """Primeros f (0..1) de una polilínea, para líneas que se dibujan solas."""
    if f <= 0: return []
    L = [0.0]
    for i in range(1, len(pts)): L.append(L[-1] + math.dist(pts[i - 1], pts[i]))
    tgt = L[-1] * clamp(f); out = [pts[0]]
    for i in range(1, len(pts)):
        if L[i] <= tgt: out.append(pts[i])
        else:
            k = (tgt - L[i - 1]) / max(L[i] - L[i - 1], 1e-6)
            out.append((pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * k, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * k)); break
    return out

# ---------- iconos (siluetas sencillas) ----------
def ic_person(d, x, y, s, col):
    d.ellipse(P(x - .28 * s, y - 1.0 * s, x + .28 * s, y - .44 * s), fill=col)
    d.rounded_rectangle(P(x - .5 * s, y - .34 * s, x + .5 * s, y + .62 * s), radius=.4 * s * S, fill=col)
def ic_dog(d, x, y, s, col):
    d.ellipse(P(x - .45 * s, y - .55 * s, x + .45 * s, y + .3 * s), fill=col)                  # cabeza
    d.ellipse(P(x - .62 * s, y - .5 * s, x - .3 * s, y + .25 * s), fill=col)                   # oreja izq
    d.ellipse(P(x + .3 * s, y - .5 * s, x + .62 * s, y + .25 * s), fill=col)                   # oreja dcha
    d.ellipse(P(x - .26 * s, y - .02 * s, x + .26 * s, y + .48 * s), fill=col)                 # hocico
def ic_cat(d, x, y, s, col):
    d.ellipse(P(x - .48 * s, y - .42 * s, x + .48 * s, y + .45 * s), fill=col)
    d.polygon(P(x - .46 * s, y - .12 * s, x - .4 * s, y - .78 * s, x - .08 * s, y - .38 * s), fill=col)
    d.polygon(P(x + .46 * s, y - .12 * s, x + .4 * s, y - .78 * s, x + .08 * s, y - .38 * s), fill=col)
def ic_heart(d, x, y, s, col):
    d.ellipse(P(x - .5 * s, y - .42 * s, x + .02 * s, y + .1 * s), fill=col)
    d.ellipse(P(x - .02 * s, y - .42 * s, x + .5 * s, y + .1 * s), fill=col)
    d.polygon(P(x - .48 * s, y - .06 * s, x + .48 * s, y - .06 * s, x, y + .5 * s), fill=col)
def ic_burst(d, x, y, s, col, w=6):
    for k in range(12):
        an = k * math.pi / 6; r0 = .28 * s; r1 = (.62 if k % 2 == 0 else .46) * s
        d.line(P(x + r0 * math.cos(an), y + r0 * math.sin(an), x + r1 * math.cos(an), y + r1 * math.sin(an)), fill=col, width=int(w * S))
    d.ellipse(P(x - .12 * s, y - .12 * s, x + .12 * s, y + .12 * s), fill=col)
def ic_drum(d, x, y, s, col):
    """Muslito de pollo."""
    d.ellipse(P(x - .55 * s, y - .55 * s, x + .2 * s, y + .2 * s), fill=col)
    d.polygon(P(x - .05 * s, y + .05 * s, x + .12 * s, y - .12 * s, x + .42 * s, y + .3 * s, x + .3 * s, y + .42 * s), fill=col)
    for cx, cy in ((.42, .5), (.52, .36)): d.ellipse(P(x + (cx - .1) * s, y + (cy - .1) * s, x + (cx + .1) * s, y + (cy + .1) * s), fill=col)
def ic_house(d, x, y, s, col, w=5):
    d.line(P(x - .5 * s, y - .02 * s, x, y - .5 * s, x + .5 * s, y - .02 * s), fill=col, width=int(w * S), joint="curve")
    d.rounded_rectangle(P(x - .36 * s, y - .1 * s, x + .36 * s, y + .45 * s), radius=6 * S, outline=col, width=int(w * S))
    ic_heart(d, x, y + .15 * s, .32 * s, col)
def ic_shield(d, x, y, s, col, w=5):
    pts = [(x - .42 * s, y - .38 * s), (x, y - .52 * s), (x + .42 * s, y - .38 * s), (x + .38 * s, y + .1 * s), (x, y + .5 * s), (x - .38 * s, y + .1 * s), (x - .42 * s, y - .38 * s)]
    d.line([(a * S, b * S) for a, b in pts], fill=col, width=int(w * S), joint="curve")
def ic_tag(d, x, y, s, col, w=5):
    d.ellipse(P(x - .1 * s, y - .62 * s, x + .1 * s, y - .42 * s), outline=col, width=int(w * S))
    d.rounded_rectangle(P(x - .3 * s, y - .35 * s, x + .3 * s, y + .45 * s), radius=int(.3 * s * S), outline=col, width=int(w * S))
    d.line(P(x - .14 * s, y + .02 * s, x + .14 * s, y + .02 * s), fill=col, width=int(w * S))
    d.line(P(x - .14 * s, y + .17 * s, x + .08 * s, y + .17 * s), fill=col, width=int(w * S))
def ic_star(d, x, y, s, col):
    pts = []
    for k in range(10):
        r = (.5 if k % 2 == 0 else .21) * s; an = -math.pi / 2 + k * math.pi / 5
        pts += [x + r * math.cos(an), y + r * math.sin(an)]
    d.polygon(P(*pts), fill=col)
def ic_note(d, x, y, s, col):
    d.ellipse(P(x - .42 * s, y + .12 * s, x - .08 * s, y + .4 * s), fill=col)
    d.ellipse(P(x + .1 * s, y + .02 * s, x + .44 * s, y + .3 * s), fill=col)
    d.line(P(x - .1 * s, y + .26 * s, x - .1 * s, y - .42 * s), fill=col, width=int(.07 * s * S))
    d.line(P(x + .42 * s, y + .16 * s, x + .42 * s, y - .52 * s), fill=col, width=int(.07 * s * S))
    d.polygon(P(x - .13 * s, y - .42 * s, x + .45 * s, y - .56 * s, x + .45 * s, y - .38 * s, x - .13 * s, y - .24 * s), fill=col)

# ---------- G1 · Así oyen ellos ----------
def g_oido(t, d_, EV):
    im = frame(t); header(im, t, "EL OÍDO DE TU MASCOTA", "Así oyen ellos")
    card(im, (90, 400, 990, 1240), prog(t, 0.1, 0.5))
    base = 1020; maxh = 400
    bars = [(270, 20, 0.35, "Tú", MUTED, "", ic_person), (540, 45, EV["doble"], "Perro", GOLD, "×2", ic_dog),
            (810, 64, EV["triple"], "Gato", GOLD2, "×3", ic_cat)]
    l = layer(im); dd = ImageDraw.Draw(l)
    for x, khz, t0, lab, col, mult, ic in bars:
        p = prog(t, t0, 0.9)
        h = maxh * khz / 64 * p
        dd.rounded_rectangle(P(x - 62, base - maxh, x + 62, base), radius=30 * S, fill=(255, 255, 255, 14))
        if h > 2:
            dd.rounded_rectangle(P(x - 62, base - h, x + 62, base), radius=30 * S, fill=rgba(col, 0.92))
        ic(dd, x, base + 80, 56, rgba(CREAM, 0.9 * prog(t, 0.2, 0.5)))
    im.alpha_composite(l)
    for x, khz, t0, lab, col, mult, ic in bars:
        p = prog(t, t0, 0.9)
        h = maxh * khz / 64 * p
        if p > 0.02:
            text(im, x, base - h - 48, f"{int(round(khz * p))} kHz", font("InterDisplay-Bold", 40), col if col != MUTED else CREAM, p)
        if mult and p > 0.6:
            q = back((t - t0 - 0.6) / 0.4)
            text(im, x, base - maxh - 140 + (1 - q) * 20, mult, font("InterDisplay-Bold", 72), GOLD2, clamp(q), glow=True)
        text(im, x, base + 170, lab, font("Inter-SemiBold", 34), CREAM, prog(t, 0.2, 0.5))
    return im

# ---------- G2 · Su escudo ----------
def g_escudo(t, d_, EV):
    im = frame(t); header(im, t, "CORTINAS + SONIDO SUAVE", "Su escudo")
    a = prog(t, 0.05, 0.4)
    card(im, (80, 480, 520, 1180), a); card(im, (560, 480, 1000, 1180), a)
    close = inout((t - 0.35) / 0.8)
    l = layer(im); dd = ImageDraw.Draw(l)
    # ventana con destello que la cortina tapa
    cx, cy = 300, 790
    fl = 1 - close
    if fl > 0:
        g = layer(im); gd = ImageDraw.Draw(g)
        gd.ellipse(P(cx - 120, cy - 120, cx + 120, cy + 120), fill=rgba(GOLD2, 0.85 * fl * a))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(40 * S)))
        ic_burst(dd, cx, cy, 190, rgba(GOLD2, fl * a), w=5)
    dd.rounded_rectangle(P(cx - 150, cy - 200, cx + 150, cy + 200), radius=12 * S, outline=rgba(CREAM, a), width=int(5 * S))
    dd.line(P(cx, cy - 200, cx, cy + 200), fill=rgba(CREAM, a), width=int(4 * S))
    dd.line(P(cx - 150, cy, cx + 150, cy), fill=rgba(CREAM, a), width=int(4 * S))
    cw = 150 * close
    for side in (-1, 1):
        x0 = cx + side * 150; x1 = x0 - side * cw
        if cw > 1:
            dd.rectangle(P(min(x0, x1), cy - 206, max(x0, x1), cy + 206), fill=rgba((122, 92, 62), 0.97 * a))
            for k in range(1, 4):
                xx = x0 - side * cw * k / 4
                dd.line(P(xx, cy - 206, xx, cy + 206), fill=rgba((96, 72, 50), a), width=int(3 * S))
    dd.line(P(cx - 175, cy - 212, cx + 175, cy - 212), fill=rgba(GOLD, a), width=int(6 * S))
    # onda de sonido que se suaviza + nota musical
    wx, wy = 780, 790
    amp = 150 * (1 - 0.82 * close)
    pts = [(wx - 170 + i * 4, wy + amp * math.sin(i * 0.33 + t * 8) * (0.55 + 0.45 * math.sin(i * 0.07))) for i in range(86)]
    im.alpha_composite(l)
    glowline(im, pts, GOLD2 if close < 0.5 else GOLD, 6, a)
    n = layer(im); ic_note(ImageDraw.Draw(n), wx, wy - 185, 100, rgba(GOLD2, prog(t, 0.8, 0.5) * a)); im.alpha_composite(n)
    text(im, 300, 1090, "Tapa el destello", font("Inter-SemiBold", 34), CREAM, a)
    text(im, 780, 1090, "Disimula el ruido", font("Inter-SemiBold", 34), CREAM, a)
    return im

# ---------- G3 · Mito vs realidad ----------
def g_mito(t, d_, EV):
    im = frame(t); header(im, t, "LO QUE TE DIJERON", "Mito vs realidad")
    a = prog(t, 0.05, 0.45)
    flip = EV["flip"]
    k = clamp((t - flip) / 0.5)
    sx = abs(math.cos(k * math.pi))            # anchura de la tarjeta al girar
    real = k >= 0.5
    w2 = 420 * max(sx, 0.02)
    col = GOLD if real else RED
    card(im, (540 - w2, 560, 540 + w2, 1180), a, border=col, glowc=col)
    if sx > 0.25:
        aa = a * clamp((sx - 0.25) / 0.4)
        if not real:
            text(im, 540, 660, "MITO", font("Inter-ExtraBold", 40), RED, aa)
            text(im, 540, 820, "Consolarlo lo", serif("Italic", 66), CREAM, aa)
            text(im, 540, 905, "vuelve más", serif("Italic", 66), CREAM, aa)
            text(im, 540, 990, "miedoso", serif("Italic", 66), CREAM, aa)
            s = prog(t, EV["tacha"], 0.45)
            if s > 0:
                glowline(im, [(220, 1000), (220 + 640 * s, 790)], RED, 9, aa)
        else:
            text(im, 540, 660, "REALIDAD", font("Inter-ExtraBold", 40), GOLD, aa)
            text(im, 540, 840, "Tu calma", serif("Italic", 84), CREAM, aa, glow=False)
            text(im, 540, 945, "lo calma", serif("Italic", 84), GOLD2, aa, glow=True)
            h = layer(im); ic_heart(ImageDraw.Draw(h), 540, 1070, 70 * (0.8 + 0.2 * back((t - flip - 0.3) / 0.5)), rgba(GOLD2, aa)); im.alpha_composite(h)
    return im

# ---------- G4 · El ciclo del premio ----------
def g_ciclo(t, d_, EV):
    im = frame(t); header(im, t, "TRUCO DE ASOCIACIÓN", "El ciclo del premio")
    a = prog(t, 0.0, 0.4)
    cx, cy, R = 540, 800, 260
    ring = [(cx + R * math.cos(-math.pi / 2 + 2 * math.pi * i / 120), cy + R * math.sin(-math.pi / 2 + 2 * math.pi * i / 120)) for i in range(121)]
    glowline(im, ring, (90, 100, 130), 4, a, glow=False)
    beats = EV["beats"]                         # tiempos: estallido, pollo, estallido, pollo
    act = sum(1 for b in beats if t >= b - 0.05)
    # arco dorado que avanza con cada palabra
    f = 0.0
    for i, b in enumerate(beats):
        f = max(f, 0.5 * i + 0.5 * prog(t, b - 0.05, 0.6)) if t >= b - 0.05 else f
    seg = partial(ring, clamp(f / 2.0))
    glowline(im, seg, GOLD, 8, a)
    if seg:
        hx, hy = seg[-1]; h = layer(im); ImageDraw.Draw(h).ellipse(P(hx - 14, hy - 14, hx + 14, hy + 14), fill=rgba(GOLD2, a)); im.alpha_composite(h)
    nodes = [(cx, cy - R, "Estallido", ic_burst), (cx, cy + R, "Pollo", ic_drum)]
    for j, (x, y, lab, ic) in enumerate(nodes):
        on = act > 0 and ((act - 1) % 2 == j)
        pulse = 1.0
        if on:
            bt = beats[act - 1]; pulse = 1 + 0.18 * math.exp(-3 * (t - bt)) * (1 if t - bt < 1.5 else 0)
        rr = 105 * pulse
        g = layer(im); gd = ImageDraw.Draw(g)
        gd.ellipse(P(x - rr, y - rr, x + rr, y + rr), fill=rgba(NAVY, 0.95 * a), outline=rgba(GOLD2 if on else GOLD, a), width=int(4 * S))
        im.alpha_composite(g)
        if on:
            gl = layer(im); ImageDraw.Draw(gl).ellipse(P(x - rr - 10, y - rr - 10, x + rr + 10, y + rr + 10), outline=rgba(GOLD2, 0.7 * a), width=int(12 * S))
            im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(14 * S)))
        ic_l = layer(im)
        if ic is ic_burst: ic(ImageDraw.Draw(ic_l), x, y, 120 * pulse, rgba(GOLD2 if on else CREAM, a), w=5)
        else: ic(ImageDraw.Draw(ic_l), x, y, 120 * pulse, rgba(GOLD2 if on else CREAM, a))
        im.alpha_composite(ic_l)
        tx = x + 200
        text(im, tx, y, lab, serif("Italic", 56), GOLD2 if on else CREAM, a, anchor="lm")
    # en el centro: qué pollo (aparece con "sin hueso" y "sin sal")
    text(im, cx, cy - 40, "Pollo cocido", serif("Italic", 54), CREAM, prog(t, 0.2, 0.5))
    text(im, cx, cy + 22, "sin hueso", font("Inter-SemiBold", 32), GOLD2, prog(t, EV["hueso"], 0.4))
    text(im, cx, cy + 66, "sin sal", font("Inter-SemiBold", 32), GOLD2, prog(t, EV["sal"], 0.4))
    # flechas sobre el anillo
    for ang in (0, math.pi):
        ax = cx + R * math.cos(ang); ay = cy + R * math.sin(ang)
        dirn = 1 if ang == 0 else -1
        l = layer(im); ImageDraw.Draw(l).polygon(P(ax - 18, ay - 10 * dirn, ax + 18, ay - 10 * dirn, ax, ay + 18 * dirn), fill=rgba(GOLD, a))
        im.alpha_composite(l)
    return im

# ---------- G5 · Collecchio, Italia ----------
ITALIA = [(6.63,45.11),(7.04,45.93),(7.86,45.92),(8.44,46.46),(9.04,45.84),(9.28,46.5),(10.1,46.6),(10.45,46.9),(11.0,46.77),
 (12.15,47.08),(12.4,46.7),(13.7,46.52),(13.6,45.8),(13.0,45.65),(12.3,45.3),(12.4,44.9),(12.25,44.6),(12.6,44.1),(13.6,43.55),
 (14.0,42.7),(14.5,42.2),(15.2,41.95),(16.1,41.95),(15.9,41.6),(17.0,41.1),(18.0,40.6),(18.5,40.15),(18.3,39.85),(17.9,40.3),
 (17.2,40.45),(16.6,40.1),(16.5,39.6),(17.1,39.4),(17.15,38.95),(16.55,38.75),(16.1,38.0),(15.65,38.0),(15.9,38.5),(16.2,38.9),
 (15.7,39.9),(15.0,40.25),(14.9,40.6),(14.3,40.8),(13.9,41.2),(13.0,41.3),(12.2,41.7),(11.5,42.3),(11.1,42.6),(10.5,43.0),
 (10.25,43.9),(9.8,44.08),(8.9,44.4),(8.2,43.9),(7.5,43.78),(7.7,44.2),(6.9,44.4),(6.63,45.11)]
SICILIA = [(12.4,37.8),(13.3,38.2),(14.5,38.05),(15.55,38.3),(15.1,37.5),(15.2,37.0),(14.3,37.0),(12.6,37.6),(12.4,37.8)]
CERDENA = [(8.4,39.0),(8.2,40.0),(8.15,40.6),(8.5,40.95),(9.2,41.25),(9.8,40.6),(9.6,39.2),(9.0,39.1),(8.4,39.0)]
def proj(lon, lat, k=46, x0=270, y0=400): return (x0 + (lon - 6.5) * k, y0 + (47.2 - lat) * k * 1.3)
def g_collecchio(t, d_, EV):
    im = frame(t)
    text(im, 540, 250, "UN PUEBLO QUE LOS CUIDA", font("Inter-SemiBold", 30), GOLD, prog(t, 0, 0.45))
    f = inout(t / 1.3)
    for poly in (ITALIA, SICILIA, CERDENA):
        glowline(im, partial([proj(*p) for p in poly], f), GOLD, 4, 0.95)
    px, py = proj(10.22, 44.75)
    tp = EV["pin"]; q = prog(t, tp, 0.5)
    if q > 0:
        for k in range(2):
            ph = ((t - tp) * 0.8 + k * 0.5) % 1.0
            l = layer(im); r = 18 + 70 * ph
            ImageDraw.Draw(l).ellipse(P(px - r, py - r, px + r, py + r), outline=rgba(GOLD2, (1 - ph) * q), width=int(3 * S))
            im.alpha_composite(l)
        g = layer(im); ImageDraw.Draw(g).ellipse(P(px - 26, py - 26, px + 26, py + 26), fill=rgba(GOLD2, q))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(10 * S)))
        l = layer(im); ImageDraw.Draw(l).ellipse(P(px - 13, py - 13, px + 13, py + 13), fill=rgba(CREAM, q)); im.alpha_composite(l)
        glowline(im, [(px + 16, py - 12), (px + 16 + 190 * q, py - 130 * q)], GOLD2, 3, q, glow=False)
        text(im, px + 215, py - 140, "Collecchio", serif("Italic", 64), CREAM, q, anchor="lm", glow=True)
    # tarjeta inferior
    a2 = prog(t, EV["ruido"], 0.5)
    card(im, (150, 1060 + 30 * (1 - a2), 930, 1240 + 30 * (1 - a2)), a2)
    l = layer(im); ic_note(ImageDraw.Draw(l), 255, 1150 + 30 * (1 - a2), 80, rgba(GOLD2, a2)); im.alpha_composite(l)
    text(im, 320, 1120 + 30 * (1 - a2), "Fuegos de bajo ruido", font("Inter-SemiBold", 42), CREAM, a2, anchor="lm")
    text(im, 320, 1182 + 30 * (1 - a2), "por los animales", serif("Italic", 46), GOLD2, prog(t, EV["animales"], 0.5) * a2, anchor="lm")
    return im

# ---------- G6 · Las 5 claves ----------
def g_claves(t, d_, EV):
    im = frame(t); header(im, t, "PARA LA PRÓXIMA NOCHE DE FUEGOS", "Las 5 claves", y=330)
    items = [("Refugio", ic_house), ("Escudo", ic_shield), ("Protección", ic_tag), ("Compañía", ic_heart), ("Premio", ic_star)]
    pos = [(270, 640), (540, 640), (810, 640), (405, 960), (675, 960)]
    for i, ((lab, ic), (x, y)) in enumerate(zip(items, pos)):
        q = back((t - 0.25 - i * 0.22) / 0.5); a = clamp((t - 0.25 - i * 0.22) / 0.3)
        if a <= 0: continue
        r = 100 * (0.7 + 0.3 * q)
        g = layer(im); ImageDraw.Draw(g).ellipse(P(x - r - 8, y - r - 8, x + r + 8, y + r + 8), outline=rgba(GOLD, 0.6 * a), width=int(10 * S))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(14 * S)))
        l = layer(im); dd = ImageDraw.Draw(l)
        dd.ellipse(P(x - r, y - r, x + r, y + r), fill=(255, 255, 255, int(22 * a)), outline=rgba(GOLD, a), width=int(3 * S))
        s = 110 * (0.7 + 0.3 * q)
        if ic in (ic_heart, ic_star): ic(dd, x, y, s * (0.9 if ic is ic_heart else 1.05), rgba(GOLD2, a))
        else: ic(dd, x, y, s, rgba(GOLD2, a))
        im.alpha_composite(l)
        text(im, x, y + 150, lab, font("Inter-SemiBold", 36), CREAM, a)
    text(im, 540, 1170, "Tú sí puedes ayudarlos", serif("Italic", 60), GOLD2, prog(t, EV["ayudar"], 0.5), glow=True)
    return im

G = {"oido": g_oido, "escudo": g_escudo, "mito": g_mito, "ciclo": g_ciclo, "collecchio": g_collecchio, "claves": g_claves}

def render(name, dur, EV, out):
    n = int(round(dur * FPS))
    p = subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -frames:v {n} "
                         f"-c:v libx264 -preset veryfast -crf 16 -pix_fmt yuv420p {out}", shell=True, stdin=subprocess.PIPE)
    for i in range(n):
        t = i / FPS
        im = G[name](t, dur, EV).convert("RGB").resize((W, H), Image.LANCZOS)
        p.stdin.write(im.tobytes())
    p.stdin.close(); return p.wait()

if __name__ == "__main__":
    import sys
    name = sys.argv[1]; t = float(sys.argv[2])
    EV = {"doble": 0.6, "triple": 2.0, "flip": 1.6, "tacha": 0.9, "beats": [0.3, 1.0, 1.7, 2.4], "pin": 1.2, "ruido": 2.0,
          "animales": 3.0, "ayudar": 1.0, "hueso": 0.4, "sal": 0.8}
    G[name](t, 5, EV).convert("RGB").resize((540, 960), Image.LANCZOS).save(sys.argv[3])
