"""Calm explanatory graphics for the Tremdora reel (cream/gold palette)."""
import subprocess, math, sys, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 2                      # supersampling
W, H = 1080, 1920
FPS = 30
F = "/usr/share/fonts/opentype/inter/Inter-{}.otf"
BG = (251, 244, 232); INK = (58, 42, 31); GOLD = (212, 154, 42); RED = (201, 87, 63)
GREY = (190, 176, 158); SOFT = (240, 226, 200)

def font(w, size): return ImageFont.truetype(F.format(w), int(size * S))
def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def prog(t, a, d): return ease((t - a) / d) if d > 0 else (1.0 if t >= a else 0.0)
def mix(c, a): return tuple(int(BG[i] + (c[i] - BG[i]) * a) for i in range(3))

def background():
    im = Image.new("RGB", (W * S, H * S), BG)
    glow = Image.new("RGB", (W * S, H * S), BG)
    d = ImageDraw.Draw(glow)
    d.ellipse([-300 * S, -200 * S, (W + 300) * S, 1300 * S], fill=(255, 249, 238))
    return Image.blend(im, glow.filter(ImageFilter.GaussianBlur(160 * S)), 1.0)

BGIMG = None
def canvas():
    global BGIMG
    if BGIMG is None: BGIMG = background()
    im = BGIMG.copy(); return im, ImageDraw.Draw(im)

def ctext(d, x, y, s, f, col, anchor="mm"):
    d.text((x * S, y * S), s, font=f, fill=col, anchor=anchor)

def paw(d, x, y, r, col):
    s = S
    d.ellipse([(x - r) * s, (y - r * .6) * s, (x + r) * s, (y + r * 1.1) * s], fill=col)
    for dx, dy in ((-1.05, -1.1), (-0.38, -1.6), (0.38, -1.6), (1.05, -1.1)):
        rr = r * .42
        d.ellipse([(x + dx * r - rr) * s, (y + dy * r - rr) * s, (x + dx * r + rr) * s, (y + dy * r + rr) * s], fill=col)

def polyline_partial(d, pts, frac, col, width, dashed=False):
    if frac <= 0: return
    L = [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]; tot = sum(L); left = tot * frac
    out = [pts[0]]
    for i, l in enumerate(L):
        if left >= l: out.append(pts[i + 1]); left -= l
        else:
            a, b = pts[i], pts[i + 1]; r = left / l
            out.append((a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r)); break
    sp = [(x * S, y * S) for x, y in out]
    if not dashed:
        d.line(sp, fill=col, width=int(width * S), joint="curve")
        for p in (sp[0], sp[-1]):
            r = width * S / 2; d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=col)
    else:
        for i in range(len(sp) - 1):
            a, b = sp[i], sp[i + 1]; l = math.dist(a, b); n = int(l / (26 * S)) + 1
            for k in range(n):
                t0, t1 = k / n, min(1, k / n + 0.55 / n)
                d.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0),
                        (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], fill=col, width=int(width * S))

# ---------------- graphic 1: real curve vs x7 rule ----------------
def g_curve(t, ev):
    im, d = canvas()
    a = prog(t, 0, .5)
    ctext(d, 540, 250, "Edad de tu gato en años humanos", font("ExtraBold", 50), mix(INK, a))
    X0, X1, Y0, Y1 = 150, 960, 1250, 420          # plot box
    px = lambda v: X0 + (X1 - X0) * v / 20
    py = lambda v: Y0 - (Y0 - Y1) * v / 140
    # grid + axes
    for v in (0, 35, 70, 105, 140):
        d.line([(X0 * S, py(v) * S), (X1 * S, py(v) * S)], fill=mix(SOFT, a), width=2 * S)
        ctext(d, X0 - 22, py(v), str(v), font("SemiBold", 30), mix(GREY, a), "rm")
    for v in (0, 5, 10, 15, 20):
        ctext(d, px(v), Y0 + 38, str(v), font("SemiBold", 30), mix(GREY, a))
    ctext(d, (X0 + X1) / 2, Y0 + 92, "años de tu gato", font("Medium", 30), mix(GREY, a))
    # x7 rule (dashed red), fades when "es un error"
    fx7 = prog(t, ev["x7"], ev["err"] - ev["x7"] + .2)
    dim = 1 - .55 * prog(t, ev["err"], .6)
    polyline_partial(d, [(px(0), py(0)), (px(20), py(140))], fx7, mix(RED, dim), 7, dashed=True)
    if t > ev["x7"] + .3:
        al = prog(t, ev["x7"] + .3, .5) * dim
        ctext(d, px(13.2), py(118), "regla del ×7", font("Bold", 34), mix(RED, al), "rm")
    if t > ev["err"]:
        al = prog(t, ev["err"], .4)
        ctext(d, px(13.6), py(118), "  ✗", ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44 * S), mix(RED, al), "lm")
    # real curve (gold): fast at first, then brakes
    real = [(0, 0), (.5, 10), (1, 15), (2, 24), (5, 36), (10, 56), (15, 76), (20, 96)]
    pts = [(px(x), py(y)) for x, y in real]
    lin = lambda a_, d_: max(0.0, min(1.0, (t - a_) / d_))
    # steep part (0-2 años) during "a toda velocidad al principio", flat part during "pisan el freno"
    fc = 0.22 * lin(ev["curve"], ev["brake"] - ev["curve"]) + 0.78 * lin(ev["brake"], 1.8)
    polyline_partial(d, pts, fc, GOLD, 11)
    if fc > 0.12:
        al = prog(t, ev["curve"] + .5, .5)
        ctext(d, px(2.6), py(9), "1 año = 15", font("ExtraBold", 36), mix(INK, al), "lm")
    if t > ev["brake"]:
        al = prog(t, ev["brake"], .6)
        ctext(d, px(19.6), py(42), "luego se frena:", font("Bold", 34), mix(GOLD, al), "rm")
        ctext(d, px(19.6), py(42) + 44, "+4 por año", font("Bold", 34), mix(GOLD, al), "rm")
    # legend
    ly = 1430 - 1080 + 1000 - 0  # 1350
    return im

# ---------------- graphic 2: when to neuter (timeline 0-12 months) ----------------
def g_timeline(t, ev):
    im, d = canvas()
    a = prog(t, 0, .5)
    ctext(d, 540, 330, "¿Cuándo castrar?", font("Black", 72), mix(INK, a))
    ctext(d, 540, 420, "consulta siempre a tu veterinario", font("Medium", 34), mix(GREY, a))
    X0, X1, Y = 110, 970, 860
    pm = lambda m: X0 + (X1 - X0) * m / 12
    # band 4-6 months
    fb = prog(t, ev["band"], .8)
    if fb > 0:
        d.rounded_rectangle([pm(4) * S, (Y - 120) * S, (pm(4) + (pm(6) - pm(4)) * fb) * S, (Y + 120) * S],
                            radius=26 * S, fill=mix((246, 223, 170), fb))
    d.line([(X0 * S, Y * S), (X1 * S, Y * S)], fill=mix(INK, a), width=6 * S)
    for m in range(13):
        h = 26 if m % 3 == 0 else 14
        d.line([(pm(m) * S, (Y - h) * S), (pm(m) * S, (Y + h) * S)], fill=mix(INK, a), width=4 * S)
        if m % 3 == 0 or m in (4, 6):
            ctext(d, pm(m), Y + 70, str(m), font("Bold", 38), mix(INK, a))
    ctext(d, pm(12), Y + 120, "meses", font("Medium", 30), mix(GREY, a), "rm")
    if t > ev["band"]:
        al = prog(t, ev["band"] + .2, .6)
        ctext(d, pm(5), Y - 190, "4–6 meses", font("Black", 64), mix(GOLD, al))
        ctext(d, pm(5), Y - 140, "momento ideal", font("SemiBold", 32), mix(INK, al))
    # kitten marker walking along the line until 6 months
    km = min(6, 12 * prog(t, 0.2, ev["band"] + 1.5) * .5 + 0)
    paw(d, pm(km), Y - 0, 16, mix(INK, a))
    if t > ev["celo"]:
        al = prog(t, ev["celo"], .6)
        x = pm(6.6)
        d.line([(x * S, (Y + 30) * S), (x * S, (Y + 230) * S)], fill=mix(RED, al), width=4 * S)
        ctext(d, x + 18, Y + 250, "1.er celo", font("Bold", 38), mix(RED, al), "lm")
        ctext(d, x + 18, Y + 296, "a partir de ~6 meses", font("Medium", 30), mix(RED, al), "lm")
    return im

# ---------------- graphic 3: age ladder ----------------
def g_ladder(t, ev):
    im, d = canvas()
    a = prog(t, 0, .5)
    ctext(d, 540, 300, "Edad del gato  →  edad humana", font("ExtraBold", 50), mix(INK, a))
    rows = [("1 año", 15, -1), ("2 años", 24, ev["r2"]), ("5 años", 36, ev["r5"]), ("10 años", 56, ev["r10"])]
    y = 470
    for label, val, at in rows:
        al = a * (0.45 if at < 0 else 1) if at < 0 else prog(t, at, .6)
        if al <= 0: y += 190; continue
        dy = (1 - al) * 30
        d.rounded_rectangle([140 * S, (y + dy) * S, 940 * S, (y + dy + 150) * S], radius=34 * S,
                            fill=mix((255, 251, 243), al), outline=mix(SOFT, al), width=3 * S)
        paw(d, 205, y + dy + 82, 17, mix(GOLD, al))
        ctext(d, 255, y + dy + 75, label, font("Bold", 50), mix(INK, al), "lm")
        ctext(d, 610, y + dy + 75, "→", font("Bold", 50), mix(GREY, al))
        shown = val if at < 0 else int(round(val * min(1, prog(t, at, .9))))
        ctext(d, 880, y + dy + 75, str(shown), font("Black", 76), mix(GOLD, al), "rm")
        y += 190
    if t > ev["plus4"]:
        al = prog(t, ev["plus4"], .6)
        ctext(d, 540, 1290, "desde los 2 años: +4 por cada cumpleaños", font("SemiBold", 34), mix(INK, al))
    return im

GFX = {"curve": g_curve, "timeline": g_timeline, "ladder": g_ladder}

def render(name, dur, ev, out):
    n = int(round(dur * FPS))
    p = subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - "
                         f"-c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p {out}", shell=True, stdin=subprocess.PIPE)
    fn = GFX[name]
    for i in range(n):
        im = fn(i / FPS, ev).resize((W, H), Image.LANCZOS)
        p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()
    return p.returncode

if __name__ == "__main__":
    name, dur, ev, out = sys.argv[1], float(sys.argv[2]), json.loads(sys.argv[3]), sys.argv[4]
    sys.exit(render(name, dur, ev, out))
