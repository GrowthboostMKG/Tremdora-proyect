"""Animated explanatory graphics for the Siamese reel (Tremdora palette).

Each graphic is drawn frame by frame with PIL and piped to ffmpeg.
Content stays above ~72 % of the height so the subtitles have room below.
"""
import math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
CREAM = (251, 244, 232); BROWN = (58, 42, 31); GOLD = (212, 154, 42)
RED = (201, 87, 63); WARM = (244, 178, 120); COLD = (120, 170, 220)
POINT = (70, 48, 36); FUR = (240, 226, 204); WHITE = (255, 255, 255)
FD = "/usr/share/fonts/opentype/inter/"
SYM = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_fc = {}
def F(w, s):
    k = (w, s)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(SYM if w == "sym" else f"{FD}Inter-{w}.otf", s)
    return _fc[k]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x):
    x = clamp(x); c = 1.70158
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * clamp(t)) for i in range(3))
def prog(t, t0, d=0.45): return ease((t - t0) / d)

def text(d, xy, s, font, fill, anchor="mm", alpha=1.0, bg=CREAM):
    if alpha <= 0: return
    d.text(xy, s, font=font, fill=mix(bg, fill, alpha), anchor=anchor)

def paw(d, cx, cy, r, col):
    d.ellipse([cx - r, cy - r * 0.6, cx + r, cy + r * 1.1], fill=col)
    for dx, dy in [(-1.05, -1.25), (-0.38, -1.75), (0.38, -1.75), (1.05, -1.25)]:
        rr = r * 0.42
        d.ellipse([cx + dx * r - rr, cy + dy * r - rr, cx + dx * r + rr, cy + dy * r + rr], fill=col)

def header(d, t, title, sub=None):
    a = prog(t, 0.0, 0.4)
    text(d, (W // 2, 210 - 30 * (1 - a)), title, F("Black", 88), BROWN, alpha=a)
    if sub:
        text(d, (W // 2, 300 - 30 * (1 - a)), sub, F("SemiBold", 46), GOLD, alpha=a)
    for i, x in enumerate([60, 1020]):
        paw(d, x, 200, 20, mix(CREAM, GOLD, a * 0.55))

# ---------------- cat silhouette (front, sitting) ----------------
def cat(d, cx, cy, s, cols):
    """cols: dict part->colour for body, ears, face, paws, tail."""
    # tail (behind body)
    tw = int(46 * s)
    pts = [(cx + 150 * s + 120 * s * math.sin(a / 20 * math.pi * 0.9),
            cy + 330 * s - 260 * s * a / 20) for a in range(21)]
    d.line(pts, fill=cols["tail"], width=tw, joint="curve")
    for p in (pts[0], pts[-1]):
        d.ellipse([p[0] - tw / 2, p[1] - tw / 2, p[0] + tw / 2, p[1] + tw / 2], fill=cols["tail"])
    # body
    d.ellipse([cx - 210 * s, cy - 40 * s, cx + 210 * s, cy + 420 * s], fill=cols["body"], outline=(214, 190, 160), width=6)
    # front legs + paws
    for sx in (-1, 1):
        x = cx + sx * 80 * s
        d.rounded_rectangle([x - 40 * s, cy + 250 * s, x + 40 * s, cy + 430 * s], radius=int(40 * s), fill=cols["paws"])
    # ears
    for sx in (-1, 1):
        d.polygon([(cx + sx * 60 * s, cy - 300 * s), (cx + sx * 175 * s, cy - 260 * s),
                   (cx + sx * 165 * s, cy - 450 * s)], fill=cols["ears"])
    # head
    d.ellipse([cx - 185 * s, cy - 380 * s, cx + 185 * s, cy - 40 * s], fill=cols["body"], outline=(214, 190, 160), width=6)
    # face mask
    d.ellipse([cx - 105 * s, cy - 285 * s, cx + 105 * s, cy - 60 * s], fill=cols["face"])
    # eyes
    for sx in (-1, 1):
        ex = cx + sx * 62 * s; ey = cy - 220 * s
        d.ellipse([ex - 30 * s, ey - 20 * s, ex + 30 * s, ey + 20 * s], fill=(110, 170, 230))
        d.ellipse([ex - 7 * s, ey - 17 * s, ex + 7 * s, ey + 17 * s], fill=(25, 20, 18))

def thermometer(d, x, y, hgt, level, col):
    d.rounded_rectangle([x - 22, y, x + 22, y + hgt], radius=22, outline=BROWN, width=6, fill=WHITE)
    d.ellipse([x - 42, y + hgt - 20, x + 42, y + hgt + 64], outline=BROWN, width=6, fill=col)
    lh = (hgt - 30) * level
    d.rounded_rectangle([x - 12, y + hgt - lh, x + 12, y + hgt + 10], radius=12, fill=col)

def g_melanina(t, ev):
    im = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(im)
    # body warmth glow
    cold_on = prog(t, ev["frias"], 0.5)
    parts = ["ears", "face", "paws", "tail"]
    cols = {"body": FUR}
    for i, p in enumerate(parts):
        c = mix(FUR, COLD, cold_on)
        dk = prog(t, ev["frias"] + 0.4 + 0.3 * i, 0.45)
        cols[p] = mix(c, POINT, dk)
    a = prog(t, 0.2, 0.5)
    glow = Image.new("RGB", (W, H), CREAM); gd = ImageDraw.Draw(glow)
    gd.ellipse([540 - 230, 760 - 30, 540 + 230, 760 + 430], fill=mix(CREAM, WARM, a * 0.9))
    glow = glow.filter(ImageFilter.GaussianBlur(60))
    im.paste(glow); d = ImageDraw.Draw(im)
    header(d, t, "MELANINA", "el pigmento que da color")
    cat(d, 540, 800, 1.0, cols)
    # labels
    text(d, (540, 900), "CALIENTE", F("Black", 46), RED, alpha=a, bg=FUR)
    text(d, (540, 955), "= sin color", F("SemiBold", 36), BROWN, alpha=a, bg=FUR)
    if cold_on > 0:
        for (x, y, s) in [(250, 400, "orejas"), (830, 500, "cara"), (300, 1215, "patas"), (880, 1080, "cola")]:
            text(d, (x, y), s.upper(), F("ExtraBold", 40), (60, 110, 170), alpha=cold_on)
        text(d, (540, 1325), "FRÍO  =  COLOR OSCURO", F("Black", 50), POINT, alpha=prog(t, ev["frias"] + 1.0))
    thermometer(d, 120, 640, 420, 0.2 + 0.7 * a, mix(RED, COLD, cold_on * 0.0))
    return im

# ---------------- before / after shaved back ----------------
def back_panel(d, cx, cy, patch_col, label, a, dotted=False):
    d.rounded_rectangle([cx - 230, cy - 240, cx + 230, cy + 240], radius=40, fill=WHITE, outline=mix(WHITE, GOLD, a), width=6)
    # cat seen from behind: body oval + head + ears + tail
    d.ellipse([cx - 120, cy - 120, cx + 120, cy + 190], fill=FUR)
    d.ellipse([cx - 80, cy - 210, cx + 80, cy - 70], fill=FUR)
    for sx in (-1, 1):
        d.polygon([(cx + sx * 30, cy - 190), (cx + sx * 85, cy - 160), (cx + sx * 80, cy - 250)], fill=POINT)
    d.line([(cx + 90, cy + 170), (cx + 170, cy + 120), (cx + 190, cy + 40)], fill=POINT, width=30, joint="curve")
    d.ellipse([cx - 60, cy - 30, cx + 60, cy + 100], fill=patch_col)
    if dotted:
        for k in range(24):
            an = k / 24 * 2 * math.pi
            x, y = cx + 64 * math.cos(an), cy + 35 + 69 * math.sin(an)
            d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=GOLD)
    text(d, (cx, cy + 280), label, F("Black", 52), BROWN, alpha=a)

def g_rapado(t, ev):
    im = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(im)
    header(d, t, "LOMO RAPADO")
    a1 = prog(t, 0.1); a2 = prog(t, ev["after"], 0.5)
    back_panel(d, 290, 760, mix(FUR, (250, 236, 220), 1), "ANTES", a1, dotted=True)
    text(d, (290, 470), "✂", F("sym", 90), GOLD, alpha=a1)
    # arrow
    ar = prog(t, ev["arrow"], 0.5)
    if ar > 0:
        x0, x1 = 300, 300 + 440 * ar
        d.line([(x0, 1150), (x1, 1150)], fill=GOLD, width=14)
        if ar > 0.95:
            d.polygon([(x1 + 34, 1150), (x1 - 6, 1122), (x1 - 6, 1178)], fill=GOLD)
        text(d, (540, 1225), "semanas después…", F("ExtraBold", 50), GOLD, alpha=ar)
    if a2 > 0:
        back_panel(d, 790, 760, mix(FUR, POINT, prog(t, ev["after"] + 0.3, 0.8)), "DESPUÉS", a2)
        text(d, (790, 470), "❄", F("sym", 80), (90, 150, 210), alpha=a2)
    text(d, (540, 1350), "piel fría  →  pelo OSCURO", F("Black", 52), POINT, alpha=prog(t, ev["after"] + 0.6))
    return im

# ---------------- legend vs science ----------------
def goblet(d, cx, cy, s, col):
    d.pieslice([cx - 80 * s, cy - 120 * s, cx + 80 * s, cy + 40 * s], 0, 180, fill=col)
    d.rectangle([cx - 80 * s, cy - 50 * s, cx + 80 * s, cy - 40 * s], fill=col)
    d.rectangle([cx - 12 * s, cy + 38 * s, cx + 12 * s, cy + 120 * s], fill=col)
    d.rounded_rectangle([cx - 60 * s, cy + 112 * s, cx + 60 * s, cy + 136 * s], radius=10, fill=col)

def dna(d, cx, cy, t, col):
    for k in range(0, 300, 6):
        y = cy - 150 + k
        ph = k / 300 * 3 * math.pi + t * 3
        x1 = cx + 70 * math.sin(ph); x2 = cx - 70 * math.sin(ph)
        if k % 30 == 0:
            d.line([(x1, y), (x2, y)], fill=mix(WHITE, col, 0.5), width=6)
        d.ellipse([x1 - 9, y - 9, x1 + 9, y + 9], fill=col)
        d.ellipse([x2 - 9, y - 9, x2 + 9, y + 9], fill=BROWN)

def g_gen(t, ev):
    im = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(im)
    header(d, t, "¿POR QUÉ BIZCOS?")
    a1 = prog(t, 0.1); a2 = prog(t, ev["ciencia"], 0.5)
    y1 = 560; y2 = 1030
    d.rounded_rectangle([110, y1 - 170, 970, y1 + 170], radius=40, fill=mix(CREAM, WHITE, a1), outline=mix(CREAM, RED, a1), width=6)
    goblet(d, 300, y1 - 10, 1.0, mix(CREAM, GOLD, a1))
    text(d, (640, y1 - 40), "LEYENDA", F("Black", 70), BROWN, alpha=a1, bg=WHITE)
    text(d, (640, y1 + 40), "vigilar la copa del rey", F("SemiBold", 40), BROWN, alpha=a1, bg=WHITE)
    x = prog(t, ev["x"], 0.3)
    if x > 0:
        text(d, (900, y1 - 110), "✗", F("sym", int(120 * back(x))), RED, bg=WHITE)
    if a2 > 0:
        d.rounded_rectangle([110, y2 - 170, 970, y2 + 170], radius=40, fill=mix(CREAM, WHITE, a2), outline=mix(CREAM, GOLD, a2), width=6)
        dna(d, 300, y2, t, mix(CREAM, GOLD, a2))
        text(d, (640, y2 - 40), "CIENCIA", F("Black", 70), BROWN, alpha=a2, bg=WHITE)
        text(d, (640, y2 + 40), "el MISMO GEN del color", F("SemiBold", 40), BROWN, alpha=a2, bg=WHITE)
        text(d, (640, y2 + 95), "conecta el ojo con el cerebro", F("SemiBold", 34), GOLD, alpha=prog(t, ev["gen"]), bg=WHITE)
        c = prog(t, ev["gen"], 0.3)
        if c > 0:
            text(d, (900, y2 - 110), "✓", F("sym", int(120 * back(c))), GOLD, bg=WHITE)
    return im

# ---------------- human silhouette ----------------
def g_personas(t, ev):
    im = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(im)
    a = prog(t, 0.15, 0.5)
    hc = prog(t, ev["cabeza"], 0.5); bc = prog(t, ev["brazos"], 0.5)
    skin = mix(CREAM, (233, 200, 170), a)
    cx = 540
    # warm glow on head, cold on arms
    glow = im.copy(); gd = ImageDraw.Draw(glow)
    gd.ellipse([cx - 220, 380, cx + 220, 800], fill=mix(CREAM, WARM, hc * 0.9))
    for sx in (-1, 1):
        gd.ellipse([cx + sx * 300 - 130, 840, cx + sx * 300 + 130, 1240], fill=mix(CREAM, COLD, bc * 0.7))
    im = glow.filter(ImageFilter.GaussianBlur(55)); d = ImageDraw.Draw(im)
    header(d, t, "¿Y LAS PERSONAS?", "el mismo truco")
    # torso
    d.rounded_rectangle([cx - 190, 830, cx + 190, 1255], radius=90, fill=mix(CREAM, (200, 190, 175), a))
    # arms
    for sx in (-1, 1):
        x = cx + sx * 255
        d.rounded_rectangle([x - 55, 845, x + 55, 1240], radius=55, fill=skin)
        # arm hair strokes
        for k in range(8):
            yy = 900 + k * 42
            d.line([(x - 25, yy), (x + 5, yy - 18)], fill=mix(skin, POINT, bc), width=7)
            d.line([(x + 5, yy + 14), (x + 30, yy - 4)], fill=mix(skin, POINT, bc), width=7)
    # neck + head
    d.rectangle([cx - 50, 740, cx + 50, 840], fill=skin)
    d.ellipse([cx - 130, 480, cx + 130, 770], fill=skin)
    # hair
    hair = mix(mix(CREAM, (200, 180, 160), a), WHITE, hc)
    d.chord([cx - 145, 440, cx + 145, 700], 180, 360, fill=hair)
    d.ellipse([cx - 150, 520, cx - 100, 640], fill=hair); d.ellipse([cx + 100, 520, cx + 150, 640], fill=hair)
    if hc > 0:
        text(d, (cx, 400), "CABEZA = calor  →  pelo BLANCO", F("Black", 44), RED, alpha=hc)
    if bc > 0:
        text(d, (cx, 1315), "BRAZOS = frío  →  pelo OSCURO", F("Black", 44), (60, 110, 170), alpha=bc)
    return im

# ---------------- CTA card ----------------
def g_cta(t, ev):
    im = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(im)
    a = prog(t, 0.0, 0.4)
    text(d, (540, 420), "Comenta", F("ExtraBold", 80), BROWN, alpha=a)
    s = back(clamp(t / 0.5))
    bw, bh = 380 * s, 95 * s
    d.rounded_rectangle([540 - bw, 600 - bh, 540 + bw, 600 + bh], radius=int(40 * s + 1), fill=GOLD)
    if s > 0.3:
        d.polygon([(400, 600 + bh - 5), (360, 600 + bh + 60), (470, 600 + bh - 5)], fill=GOLD)
        text(d, (540, 600), "MUESTRA", F("Black", int(118 * min(s, 1.05))), WHITE, bg=GOLD)
    b = prog(t, 0.6, 0.5)
    text(d, (540, 860), "y te envío GRATIS", F("ExtraBold", 62), BROWN, alpha=b)
    text(d, (540, 950), "una muestra de mi eBook", F("SemiBold", 54), BROWN, alpha=b)
    c = prog(t, 1.1, 0.5)
    text(d, (540, 1090), "Edad Dorada", F("Black", 104), GOLD, alpha=c)
    for i, x in enumerate([260, 400, 540, 680, 820]):
        paw(d, x, 1250, 20, mix(CREAM, GOLD, prog(t, 1.3 + 0.12 * i, 0.3) * 0.6))
    return im

GFX = {"melanina": g_melanina, "rapado": g_rapado, "gen": g_gen, "personas": g_personas, "cta": g_cta}

def render(name, dur, ev, out):
    n = int(round(dur * FPS))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-frames:v", str(n), "-c:v", "libx264", "-preset", "veryfast",
                          "-crf", "17", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    fn = GFX[name]
    for i in range(n):
        p.stdin.write(fn(i / FPS, ev).tobytes())
    p.stdin.close(); return p.wait()

if __name__ == "__main__":
    import sys
    name, t = sys.argv[1], float(sys.argv[2])
    EV = {"melanina": {"frias": 3.8}, "rapado": {"arrow": 0.6, "after": 1.2}, "gen": {"x": 0.5, "ciencia": 0.6, "gen": 1.9},
          "personas": {"cabeza": 2.9, "brazos": 5.1}, "cta": {}}
    GFX[name](t, EV[name]).save(sys.argv[3])
