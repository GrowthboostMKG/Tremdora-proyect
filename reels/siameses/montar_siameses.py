"""Reel "Siameses pintados por el frío" (Tremdora).

Narration only (the user's ElevenLabs voice, natural speed, NO music).
White bottom subtitles with yellow highlights; 4 explanatory graphics + CTA card.

python3 montar_siameses.py            -> builds everything
"""
import json, os, re, subprocess, sys, math
from PIL import Image
import graficos_siameses as GF

HERE = os.path.dirname(os.path.abspath(__file__))
U = "/root/.claude/uploads/b608256f-7c2f-55a0-8843-664cc59df07d"
WORK = os.environ.get("WORK", "/tmp/claude-0/s/013199164417/scratchpad/siameses")
os.makedirs(f"{WORK}/seg", exist_ok=True)
VOICE_SRC = f"{U}/b6c54679-Siameses_.mp3"
WORDS = json.load(open(os.environ.get("WORDS", f"{os.path.dirname(os.path.abspath(__file__))}/tiempos_palabras.json")))
FPS = 30
VOFF = 0.10                     # voice starts 0.1 s into the video
VEND = WORDS[-1][1]
END = VOFF + VEND + 0.35
def T(a): return a + VOFF       # audio time -> video time
def run(c): return subprocess.run(c, shell=True, capture_output=True, text=True)
def up(prefix):
    import glob; return glob.glob(f"{U}/{prefix}*")[0]

# ---------------- subtitle chunks (must match the narration word count) ----------------
CH = ["Los siameses vienen", "al mundo totalmente blancos,", "y es el frío", "el que les dibuja", "el color.",
      "Y hay personas", "con ese mismo truco.",
      "En la barriga", "de su madre", "está calentito,", "por eso nacen", "blancos como la nieve.",
      "Su color,", "la melanina,", "solo se enciende", "en las zonas frías", "del cuerpo.",
      "Y lo más frío", "de un gato son", "las orejas,", "el hocico,", "las patas", "y la cola.",
      "Pero espera,", "que aquí se pone raro:", "si le rapas", "la espalda,", "el pelo le vuelve", "a crecer oscuro.",
      "En Moscú,", "a uno le pusieron", "un abriguito…", "y el pelo", "le salió blanco.",
      "En Tailandia", "lo llamaban", "«diamante de la luna»,", "y era el gato", "de los reyes.",
      "Dicen que se le", "cruzaron los ojos", "de tanto vigilar", "la copa del rey…", "pero en realidad", "es el mismo gen.",
      "Y sí:", "es uno de los", "gatos más bonitos", "en el mundo.",
      "¿Y las personas?", "Hay quienes tienen", "blanco el pelo", "de la cabeza", "pero oscuro", "el de los brazos.",
      "Si tu gato", "ya peina canas,", "comenta MUESTRA", "y te envío gratis", "una muestra", "de mi eBook", "«Edad Dorada».",
      "Y lo más", "increíble es que…"]
HL = ["blancos", "frío", "color", "personas", "calentito", "nieve", "melanina", "zonas frías", "orejas", "hocico", "patas",
      "cola", "raro", "rapas", "oscuro", "Moscú", "abriguito", "blanco", "Tailandia", "diamante de la luna", "reyes",
      "ojos", "mismo gen", "más bonitos", "cabeza", "brazos", "canas", "MUESTRA", "gratis", "Edad Dorada", "increíble"]

nw = [len(c.split()) for c in CH]
assert sum(nw) == len(WORDS), (sum(nw), len(WORDS))
CS, CE = [], []; k = 0
for n in nw:
    CS.append(WORDS[k][0]); CE.append(WORDS[k + n - 1][1]); k += n
def word_t(i): return WORDS[i][0]
def find(word, after=0.0):
    for a, b, w in WORDS:
        if a >= after - 0.01 and re.sub(r"\W", "", w.lower()) == word: return a
    raise KeyError(word)

# ---------------- shot list (audio time of cut, source, kind, options) ----------------
I = {  # images
    "hoodie": "8c2d0ec3", "manuscrito": "0f84ed1b", "pintura": "02e7f852", "ilustracion": "372f21a4",
    "bizco_sentado": "67343992", "sofa_patas": "0a3bbb2d", "ojazos": "8e1fe99d", "bizco_arriba": "82f72350",
    "medio_ojo": "bcec5c4c", "madre_cria": "90e12f73", "sol_cara": "4daab947"}
SHOTS = [
 (0.00,  "b634e255", "vid", dict(ss=0.0, zoom="in")),                 # gatito blanco
 (3.44,  "c7c47f8d", "vid", dict(ss=0.0, zoom="punch")),              # cara oscura: el frío le pinta
 (6.74,  "1296681b", "vid", dict(ss=0.0, zoom="punch")),              # ¿personas? cara de sorpresa
 (9.94,  I["madre_cria"], "img", dict(zoom="slowin")),                 # barriga de su madre
 (12.98, "05d35270", "vid", dict(ss=0.6, zoom="in")),                 # blancos como la nieve (gatito blanco)
 (15.88, "melanina", "gfx", dict(ev=lambda t0: {"frias": T(19.66) - t0})),
 (21.86, I["sofa_patas"], "zones", {}),                                # zoom orejas, hocico, patas, cola
 (28.93, "763394f1", "vid", dict(ss=0.0, zoom="punch")),              # pero espera... raro
 (32.20, "95d14542", "vid", dict(ss=0.0, zoom="in")),                 # la espalda
 (34.12, "rapado", "gfx", dict(ev=lambda t0: {"arrow": 0.3, "after": T(35.1) - t0})),
 (36.80, "ceca4739", "vid", dict(ss=0.0, zoom="in")),                 # Moscú (invierno en la ventana)
 (38.40, I["hoodie"], "img", dict(zoom="in", focus=(0.45, 0.30))),    # abriguito
 (40.18, "a8e1f803", "vid", dict(ss=1.2, zoom="in")),                 # pelo blanco (gato blanco)
 (42.98, "90d2e901", "vid", dict(ss=0.0, zoom="in")),                 # Tailandia
 (44.52, I["manuscrito"], "img", dict(zoom="slowin", fit=True)),       # diamante de la luna
 (46.48, "ff20a616", "vid", dict(ss=1.6, zoom="in")),                 # oro de los reyes
 (47.62, I["pintura"], "img", dict(zoom="slowin", focus=(0.6, 0.35))), # gato de los reyes
 (48.94, I["sol_cara"], "img", dict(zoom="punch", focus=(0.5, 0.45))),      # se le cruzaron los ojos
 (51.40, I["bizco_sentado"], "img", dict(zoom="in", focus=(0.5, 0.3))),      # vigilar la copa del rey
 (53.92, "gen", "gfx", dict(ev=lambda t0: {"x": 0.25, "ciencia": T(54.36) - t0, "gen": T(55.76) - t0})),
 (57.42, I["medio_ojo"], "img", dict(zoom="slowin")),                  # Y sí...
 (59.80, I["ojazos"], "img", dict(zoom="slowin", focus=(0.5, 0.35))),  # gatos más bonitos
 (62.58, "personas", "gfx", dict(ev=lambda t0: {"cabeza": T(65.44) - t0, "brazos": T(67.64) - t0})),
 (69.92, I["bizco_arriba"], "img", dict(zoom="slowin", focus=(0.45, 0.35))),# peina canas (gato mayor)
 (72.04, "cta", "gfx", dict(ev=lambda t0: {})),                       # tarjeta comenta MUESTRA
 (74.60, "ebookcrop", "img", dict(zoom="slowin", fit=True, fitw=820, fity=90)),  # portada eBook Edad Dorada
 (77.74, "c27409e8", "vid", dict(ss=1.3, zoom="punch", crop="1206:2150:0:0")),  # lo más increíble...
]
GFX_RANGES = []

def zexpr(kind, n):
    if kind == "punch":  return f"if(lt(on,8),1.20-0.025*on,1.0+0.0015*(on-8))"
    if kind == "slowin": return f"1.0+0.10*on/{n}"
    if kind == "out":    return f"1.12-0.12*on/{n}"
    return f"1.0+0.07*on/{n}"

def srcdur(p): return float(run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 '{p}'").stdout)
COV = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
GRADE = "eq=saturation=1.10:contrast=1.04"

# ---- zones shot: camera visits ears, nose, paws, tail on one photo ----
def render_zones(path, t0, d, out):
    im = Image.open(path).convert("RGB"); iw, ih = im.size
    n = int(round(d * FPS))
    # (video time, centre x, centre y (fraction), zoom)
    base = (0.5, 0.5, 1.0)
    keys = [(t0, *base), (T(23.36), *base),
            (T(23.98), 0.46, 0.17, 2.1), (T(25.0), 0.46, 0.17, 2.1),       # orejas
            (T(25.26), 0.45, 0.27, 2.6), (T(26.35), 0.45, 0.27, 2.6),      # hocico
            (T(26.58), 0.42, 0.57, 1.7), (T(27.55), 0.42, 0.57, 1.7),      # patas
            (T(27.78), 0.68, 0.86, 1.9), (t0 + d, 0.70, 0.88, 2.05)]       # cola
    def at(t):
        for (ta, xa, ya, za), (tb, xb, yb, zb) in zip(keys, keys[1:]):
            if t <= tb:
                u = 0 if tb == ta else max(0.0, min(1.0, (t - ta) / (tb - ta)))
                u = u * u * (3 - 2 * u)
                return xa + (xb - xa) * u, ya + (yb - ya) * u, za + (zb - za) * u
        return keys[-1][1:]
    ch = ih; cw = ih * 1080 / 1920
    if cw > iw: cw = iw; ch = iw * 1920 / 1080
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920",
                          "-r", str(FPS), "-i", "-", "-vf", GRADE, "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
                          "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(n):
        x, y, z = at(t0 + i / FPS)
        w, h = cw / z, ch / z
        cx = min(max(x * iw, w / 2), iw - w / 2); cy = min(max(y * ih, h / 2), ih - h / 2)
        fr = im.resize((1080, 1920), Image.LANCZOS, box=(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
        p.stdin.write(fr.tobytes())
    p.stdin.close(); return p.wait()

def build_segments():
    for k, (a, src, kind, o) in enumerate(SHOTS):
        t0 = 0.0 if k == 0 else T(a)
        t1 = T(SHOTS[k + 1][0]) if k + 1 < len(SHOTS) else END
        d = t1 - t0; n = int(round(d * FPS)); out = f"{WORK}/seg/s{k:02d}.mp4"
        if kind == "gfx":
            GFX_RANGES.append((t0, t1))
            rc = GF.render(src, d, o["ev"](t0), out); print(k, src, f"{d:.2f}s", rc); continue
        if kind == "zones":
            rc = render_zones(up(src), t0, d, out); print(k, "zones", f"{d:.2f}s", rc); continue
        p = up(src); zm = o.get("zoom", "in")
        fx, fy = o.get("focus", (0.5, 0.5))
        zp = (f"zoompan=z='{zexpr(zm, n)}':x='max(0,min(iw-iw/zoom,iw*{fx}-iw/zoom/2))':"
              f"y='max(0,min(ih-ih/zoom,ih*{fy}-ih/zoom/2))':d=1:s=1080x1920:fps={FPS}")
        if kind == "vid":
            ss = o.get("ss", 0.0); sd = srcdur(p) - ss - 0.05
            slow = max(1.0, d / sd)
            pre = (f"crop={o['crop']}," if o.get("crop") else "") + f"setpts={slow:.4f}*(PTS-STARTPTS),fps={FPS},{COV},scale=1620:2880"
            cmd = f"ffmpeg -v error -y -ss {ss} -i '{p}' -filter_complex \"[0:v]{pre},{zp},{GRADE},setsar=1[v]\""
        else:
            if o.get("fit"):  # wide image on blurred copy of itself
                vf = (f"split[a][b];[a]{COV},boxblur=30:3,eq=brightness=-0.06[bg];[b]scale={o.get('fitw', 1040)}:-2[fg];"
                      f"[bg][fg]overlay=(W-w)/2:(H-h)/2-{o.get('fity', 180)},scale=1620:2880,{zp},{GRADE},setsar=1")
            else:
                vf = f"{COV},scale=1620:2880,{zp},{GRADE},setsar=1"
            cmd = f"ffmpeg -v error -y -loop 1 -framerate {FPS} -i '{p}' -filter_complex \"[0:v]{vf}[v]\""
        cmd += f" -map \"[v]\" -frames:v {n} -an -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p {out}"
        r = run(cmd); print(k, src, f"{d:.2f}s", "OK" if r.returncode == 0 else r.stderr[-600:])
    with open(f"{WORK}/seg/list.txt", "w") as fh:
        for k in range(len(SHOTS)): fh.write(f"file 's{k:02d}.mp4'\n")
    run(f"ffmpeg -v error -y -f concat -safe 0 -i {WORK}/seg/list.txt -c copy {WORK}/seg/v.mp4")
    json.dump(GFX_RANGES, open(f"{WORK}/gfx_ranges.json", "w"))

# ---------------- subtitles (ASS) ----------------
def ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"
YEL = "{\\c&H00E1FF&}"; WHT = "{\\c&HFFFFFF&}"
POP = "{\\fscx88\\fscy88\\t(0,110,\\fscx104\\fscy104)\\t(110,190,\\fscx100\\fscy100)}"
def hl(c):
    out = c
    for w in sorted(HL, key=len, reverse=True):
        m = re.search(r"(?<![\w{])" + re.escape(w) + r"(?!\w)", out)
        if m and YEL not in out[max(0, m.start() - 14):m.start()]:
            out = out[:m.start()] + YEL + w + WHT + out[m.end():]
    return out

def build_ass():
    gfx = json.load(open(f"{WORK}/gfx_ranges.json"))
    hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Inter ExtraBold,86,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,6,3,2,60,60,430,1
Style: SubBox,Inter ExtraBold,86,&H00FFFFFF,&H00FFFFFF,&H00201810,&H00201810,-1,0,0,0,100,100,0,0,3,18,0,2,60,60,430,1
Style: Top,Inter Black,70,&H00FFFFFF,&H00FFFFFF,&H00000000,&H90000000,-1,0,0,0,100,100,0,0,1,5,3,8,60,60,150,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for i, c in enumerate(CH):
        t0 = T(CS[i]) - 0.04
        nxt = T(CS[i + 1]) - 0.04 if i + 1 < len(CH) else END
        t1 = min(nxt, T(CE[i]) + 0.45)
        mid = (t0 + t1) / 2
        sty = "SubBox" if any(a <= mid < b for a, b in gfx) else "Sub"
        ev.append(f"Dialogue: 1,{ts(t0)},{ts(t1)},{sty},,0,0,0,,{POP}{hl(c)}")
    # small top reminder over the photo right before the CTA card
    ev.append(f"Dialogue: 2,{ts(T(74.60))},{ts(T(77.74))},Top,,0,0,0,,{POP}Comenta {YEL}MUESTRA{WHT} ↓")
    open(f"{WORK}/subs.ass", "w").write(hdr + "\n".join(ev) + "\n")

# ---------------- final (voice only) ----------------
def build_final(out):
    fc = (f"[1:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-15:TP=-1.5:LRA=11,"
          f"adelay={int(VOFF*1000)}|{int(VOFF*1000)},apad,atrim=0:{END:.3f}[a];"
          f"[0:v]ass={WORK}/subs.ass,fade=t=in:st=0:d=0.15[v]")
    r = run(f"ffmpeg -v error -y -i {WORK}/seg/v.mp4 -i '{VOICE_SRC}' -filter_complex \"{fc}\" -map \"[v]\" -map \"[a]\" "
            f"-t {END:.3f} -c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -r {FPS} -c:a aac -b:a 192k "
            f"-movflags +faststart '{out}'")
    print("final", r.returncode, r.stderr[-1200:])

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else f"{HERE}/reel_siameses_solo_voz.mp4"
    if "--ass-only" not in sys.argv: build_segments()
    build_ass(); build_final(out)
