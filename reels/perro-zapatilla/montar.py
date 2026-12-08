"""Montaje del reel 'Tu perro y la zapatilla' (Hogar en Calma).
Uso: python3 montar.py --voz --segs --ass --final   (o --all)
Solo voz, sin música. Voz a velocidad natural: solo se acortan las pausas
y se quita la frase del ascensor (decisión de Vicky, 08/12/2026)."""
import subprocess, json, os, re, sys, glob

W = os.path.dirname(os.path.abspath(__file__))
U = "/root/.claude/uploads/050b75a5-0d63-5c40-bcad-c7de9e1a8156"
SRC = f"{U}/b2f29cee-Perro_solo_en_casa_.mp3"
TMP = "/tmp/claude-0/s/761279191584/scratchpad/reel"
os.makedirs(f"{TMP}/seg", exist_ok=True)
FPS = 30
TAIL = 2.4
CAP_BIG, CAP_SMALL = 0.34, 0.12       # pausa máxima entre frases / dentro de frase
CUT = (36.33, 41.95)                   # "Va a la puerta. Se oye el ascensor. No eres tú."
ALL = "--all" in sys.argv

def run(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1200:])
    return r

# ---------------- voz: recortar pausas ----------------
DUR0 = float(run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 '{SRC}'").stdout)
SIL = [tuple(map(float, l.split())) for l in open(f"{W}/silencios.txt") if len(l.split()) == 2]
SIL = [(a, b) for a, b in SIL if b <= CUT[0] or a >= CUT[1]] + [CUT]
SIL.sort()
cuts = []                                           # (a, b, nueva duración)
for a, b in SIL:
    if b >= DUR0 - 0.05: b = DUR0
    keep = CAP_BIG if (b - a) >= 0.45 else CAP_SMALL
    keep = min(keep, b - a)
    cuts.append((a, b, keep))
KEEP = []; t = 0.0                                  # tramos que se conservan
for a, b, k in cuts:
    KEEP.append((t, a + k / 2)); t = b - k / 2
KEEP.append((t, DUR0))
KEEP = [(a, b) for a, b in KEEP if b - a > 0.01]
def remap(x):
    acc = 0.0
    for a, b in KEEP:
        if x < a: return acc
        if x <= b: return acc + (x - a)
        acc += b - a
    return acc
VDUR = remap(DUR0)
VOZ = f"{TMP}/voz.wav"
if "--voz" in sys.argv or ALL:
    parts = "".join(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={b-a-0.008:.3f}:d=0.008[p{i}];"
                    for i, (a, b) in enumerate(KEEP))
    run(f"ffmpeg -v error -y -i '{SRC}' -filter_complex \"{parts}{''.join(f'[p{i}]' for i in range(len(KEEP)))}"
        f"concat=n={len(KEEP)}:v=0:a=1[a]\" -map \"[a]\" -ar 44100 -ac 1 {VOZ}")
END = VDUR + TAIL
print(f"voz {VDUR:.2f}s  vídeo {END:.2f}s")

# ---------------- palabras ----------------
WORDS = [w for w in json.load(open(f"{W}/palabras.json")) if not (CUT[0] < w[0] < CUT[1] - 0.2)]
FIX = {"cuanto": "cuánto", "ebook": "eBook", "hogar": "Hogar", "calma": "Calma", "muestra": "MUESTRA"}
def clean(w):
    s = w.strip(); base = s.rstrip(",.")
    return FIX.get(base.lower(), base) + s[len(base):]
WT = [(remap(a), remap(b), clean(w)) for a, b, w in WORDS]
HLP = ["dos horas tarde", "nunca más", "olfato", "tu olor", "atasco", "hora de siempre", "rastro de ti",
       "zapatilla", "huele a ti", "su cama", "hocico", "casi todos hacemos mal", "regañas", "tenerte cerca",
       "Suecia", "2011", "dos horas solos", "mucha más fuerza", "media hora", "eternas", "no le regañes",
       "ponte a su altura", "ansiedad", "MUESTRA", "gratis", "Hogar en Calma", "tranquilo"]
norm = lambda s: re.sub(r"[^\wáéíóúñ0-9]", "", s.lower())
NW = [norm(w) for _, _, w in WT]
HLW = [False] * len(WT)
for ph in HLP:
    toks = [norm(x) for x in ph.split()]
    for i in range(len(NW) - len(toks) + 1):
        if NW[i:i + len(toks)] == toks:
            for j in range(i, i + len(toks)): HLW[j] = True

# subtítulos: bloques de 2-5 palabras, cortando en la puntuación y sin partir frases resaltadas
GLUE = {"a", "de", "tu", "la", "el", "en", "su", "que", "y", "mi", "le", "un", "se", "los", "las", "con", "por", "no", "si", "tras"}
HLID = [-1] * len(WT)
for pi, ph in enumerate(HLP):
    toks = [norm(x) for x in ph.split()]
    for i in range(len(NW) - len(toks) + 1):
        if NW[i:i + len(toks)] == toks:
            for j in range(i, i + len(toks)): HLID[j] = i
TXT = """Si un día llegas / dos horas tarde, / tu perro hará algo / que casi nadie entiende. /
y cuando sepas por qué, / nunca más / le vas a regañar. / Tu perro / no sabe leer la hora. /
Muchos expertos creen / que mide el tiempo / con el olfato: / por cuánto de tu olor / queda en casa. /
Cada hora / que pasas fuera, / tu olor se debilita / un poco. / y él aprende / cuánto queda / cuando tú cruzas / la puerta. /
Pero un día / te pilla un atasco. / Pasa tu hora de siempre. / Y en casa ya apenas / queda rastro de ti. /
Entonces coge / tu zapatilla, / la que más huele a ti, / se la lleva a su cama… / y mete el hocico dentro. /
Y aquí viene / lo que casi todos / hacemos mal. / Llegas, / ves la zapatilla / mordisqueada / y le regañas. /
Pero no la estaba / rompiendo. / Estaba intentando / tenerte cerca. / Un estudio en Suecia, / en 2011, / vio que, / tras dos horas solos, /
los perros saludaban / a su dueño / con mucha más fuerza / que tras media hora. / Para él, / esas dos horas / se le hacen eternas. /
Así que, / si encuentras / tu zapatilla / en su cama, / no le regañes. / Ponte a su altura. /
Y si a tu perro / le da ansiedad / que te vayas, / comenta MUESTRA / y descarga gratis / mi eBook / Hogar en Calma. /
Aprenderás a ayudarle / a esperarte tranquilo."""
CH = []; pos = 0; CHT = []
for c in [x.strip() for x in TXT.replace("\n", " ").split("/") if x.strip()]:
    n = len(c.split()); CH.append(list(range(pos, pos + n))); CHT.append(c.split()); pos += n
assert pos == len(WT), (pos, len(WT))
for idx, ws_ in zip(CH, CHT):
    for i, w in zip(idx, ws_):
        if norm(w) != norm(WT[i][2]): print("aviso:", w, "≠", WT[i][2])
        WT[i] = (WT[i][0], WT[i][1], w)
# evitar bloques de 1 palabra suelta pegados a la siguiente frase
# ---------------- planos ----------------
def at(orig):  # tiempo nuevo del comienzo de un plano (un pelín antes de la palabra)
    return max(0.0, remap(orig) - 0.06)
#   (inicio original, archivo, tipo, desde, zoom, recorte)
SEG = [
 (0.00,  "a782ca59", "img", 0,   "in",     None),            # cachorro frente a la puerta (gancho)
 (2.56,  "2a076cf3", "vid", 0,   "in",     None),            # perro blanco tumbado en la puerta
 (5.50,  "f6812325", "img", 0,   "slowin", None),            # perro de espaldas mirando la puerta
 (7.86,  "3f323b46", "vid", 0,   "in",     None),            # ojos del perro tricolor
 (10.60, "42095370", "fit", 0,   "in",     None),            # perro mirando el reloj de pared
 (13.32, "6f5826fe", "img", 0,   "in",     None),            # salchicha oliendo el despertador
 (15.96, "8fceb9b0", "vid", 0,   "in",     None),            # nariz del shiba
 (17.38, "eae3f47f", "vid", 0,   "in",     "1206:2142:0:240"),  # golden con luz cálida
 (20.22, "olor",     "gfx", 0,   None,     None),            # GRÁFICO 1
 (24.54, "02b325da", "vid", 0,   "gentle", None),            # dueño abre la puerta
 (28.72, "7e0d363f", "vid", 0,   "in",     None),            # atasco
 (29.82, "9be0353e", "fitv", 0,  "in",     "1152:678:54:646"),  # hombre agobiado en el coche
 (31.50, "hora",     "gfx", 0,   None,     None),            # GRÁFICO 2
 (41.86, "d3d36c80", "img", 0,   "in",     None),            # golden con la zapatilla en la boca
 (44.16, "0452406f", "img", 0,   "in",     None),            # hocico en la zapatilla
 (45.78, "719858c9", "img", 0,   "in",     None),            # cachorro en su cama con el zapato
 (47.84, "40803d1d", "img", 0,   "slowin", None),            # cachorro con la chancla
 (49.98, "3721a378", "img", 0,   "slowin", None),            # perro en la oscuridad (tensión)
 (52.92, "81fc5587", "img", 0,   "in",     None),            # zapatilla mordisqueada
 (55.50, "495fdcb0", "vid", 0.5, "gentle", None),            # golden castigado de cara a la pared
 (57.20, "143152c5", "img", 0,   "slowin", None),            # dormido sobre la ropa del dueño (clímax)
 (62.72, "suecia",   "gfx", 0,   None,     None),            # GRÁFICO 3
 (74.32, "3dbf5aac", "vid", 0,   "in",     "1206:1506:0:558"),  # golden en la ventana
 (78.52, "7bb61b84", "vid", 0,   "gentle", "1182:1682:12:0"),   # cachorro con la zapatilla
 (80.92, "2d2e6f5a", "img", 0,   "slowin", None),            # salchicha en su mantita
 (83.96, "7906cd03", "vid", 3.0, "gentle", "1204:1566:2:0"),    # dueño agachado abrazándolo
 (85.82, "c81e0fd1", "vid", 0,   "gentle", None),            # abrazo
 (88.74, "99ae4f3b", "vid", 0,   "gentle", None),            # chihuahua durmiendo
 (91.42, "635a8cae", "vid", 0,   "gentle", None),            # perro panza arriba en su cama
 (94.28, "EBOOK",    "ebook", 0, "slowin", None),            # portada del eBook Hogar en Calma
]
GFX_SPANS = []
def zexpr(kind, n):
    return {"out": f"1.12-0.12*on/{n}", "slowin": f"1.0+0.10*on/{n}", "gentle": f"1.0+0.05*on/{n}"}.get(kind, f"1.0+0.08*on/{n}")
def srcdur(p): return float(run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 '{p}'").stdout)
cov = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
grade = "eq=saturation=1.08:contrast=1.03:brightness=0.01"
import graficos_perro as GF
for k, (o, f, kind, ss, zm, crop) in enumerate(SEG):
    t0 = at(o); t1 = at(SEG[k + 1][0]) if k + 1 < len(SEG) else END
    if kind == "gfx": GFX_SPANS.append((t0, t1))
    if not ("--segs" in sys.argv or ALL): continue
    if "--only" in sys.argv and str(k) not in sys.argv[sys.argv.index("--only") + 1].split(","): continue
    d = t1 - t0; n = int(round(d * FPS)); out = f"{TMP}/seg/s{k:02d}.mp4"
    if kind == "gfx":
        r = lambda x: remap(x) - t0
        EV = {"olor": {"hours": [r(20.5), r(21.0), r(21.5), r(22.3)], "mark": r(22.6)},
              "hora": {"start": r(31.5), "late": r(33.68)},
              "suecia": {"labels": r(66.94), "b2h": r(68.78), "b30": r(72.32)}}[f]
        print(k, f, f"{d:.2f}s", "OK" if GF.render(f, d, EV, out) == 0 else "FAIL"); continue
    p = "/tmp/claude-0/s/761279191584/scratchpad/ebook_hogar_en_calma.png" if f == "EBOOK" else glob.glob(f"{U}/{f}*")[0]
    zp = f"zoompan=z='{zexpr(zm, n)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps={FPS}"
    pre = f"crop={crop}," if crop else ""
    if kind in ("vid", "fitv"):
        sd = srcdur(p) - ss
        slow = max(1.0, d / max(sd - 0.04, 0.1))
        inp = f"-ss {ss} -i '{p}'"
        base = f"{pre}setpts={slow:.4f}*(PTS-STARTPTS),fps={FPS}"
    else:
        inp = f"-loop 1 -framerate {FPS} -i '{p}'"; base = f"{pre}fps={FPS}"
    if kind == "ebook":
        vf = (f"{base},split[a][b];[a]{cov},boxblur=40:3,eq=brightness=-0.02[bg];[b]scale=930:-2[fg];"
              f"[bg][fg]overlay=(W-w)/2:430,{zp},{grade},setsar=1")
    elif kind in ("fit", "fitv"):
        vf = (f"{base},split[a][b];[a]{cov},boxblur=30:3,eq=brightness=-0.06[bg];[b]scale=1000:-2[fg];"
              f"[bg][fg]overlay=(W-w)/2:(H-h)/2-120,{zp},{grade},setsar=1")
    else:
        vf = f"{base},{cov},{zp},{grade},setsar=1"
    rr = run(f"ffmpeg -v error -y {inp} -filter_complex \"[0:v]{vf}[v]\" -map \"[v]\" -frames:v {n} -an "
             f"-c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p {out}")
    print(k, f, f"{d:.2f}s", "OK" if rr.returncode == 0 else "FAIL")
if "--segs" in sys.argv or ALL:
    with open(f"{TMP}/seg/list.txt", "w") as fh:
        for k in range(len(SEG)): fh.write(f"file 's{k:02d}.mp4'\n")
    run(f"ffmpeg -v error -y -f concat -safe 0 -i {TMP}/seg/list.txt -c copy {TMP}/seg/v.mp4")

# ---------------- subtítulos (ASS) ----------------
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
YEL = "{\\c&H00E1FF&}"; WHT = "{\\c&HFFFFFF&}"; GLD = "{\\c&H1E8FC8&}"; DRK = "{\\c&H1F2A3A&}"
if "--ass" in sys.argv or ALL:
    hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Inter ExtraBold,88,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,5.5,3,2,60,60,420,1
Style: SubDark,Inter ExtraBold,88,&H001F2A3A,&H001F2A3A,&H00E8F4FB,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,2,60,60,420,1
Style: Top,Inter Black,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,5,3,8,50,50,150,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for ci, idx in enumerate(CH):
        t0 = WT[idx[0]][0]
        t1 = WT[CH[ci + 1][0]][0] if ci + 1 < len(CH) else VDUR + 0.4
        t1 = min(t1, WT[idx[-1]][1] + 0.45)
        ongfx = any(a - 0.05 <= t0 < b for a, b in GFX_SPANS)
        hi, lo = (GLD, DRK) if ongfx else (YEL, WHT)
        words = []
        for j, i in enumerate(idx):
            w = WT[i][2]
            if j == len(idx) - 1: w = w.rstrip(",.:")
            words.append((hi + w + lo) if HLW[i] else w)
        ev.append(f"Dialogue: 1,{ts(t0)},{ts(t1)},{'SubDark' if ongfx else 'Sub'},,0,0,0,,{' '.join(words)}")
    # cierre: rótulo arriba
    tcta = remap(88.74)
    POP = "{\\fad(250,0)\\fscx80\\fscy80\\t(0,250,\\fscx100\\fscy100)}"
    ev.append(f"Dialogue: 2,{ts(tcta)},{ts(END)},Top,,0,0,0,,{POP}Comenta {YEL}MUESTRA{WHT} {{\\fnDejaVu Sans}}↓{{\\fnInter Black}}\\N{{\\fs60}}y descarga gratis el eBook\\N{{\\fs64}}{YEL}Hogar en Calma{WHT}")
    open(f"{TMP}/subs.ass", "w").write(hdr + "\n".join(ev) + "\n")
    print("ASS", len(ev))

# ---------------- final: solo voz ----------------
if "--final" in sys.argv or ALL:
    OUT = f"{W}/reel_perro_zapatilla.mp4"
    fc = (f"[1:a]aresample=44100,aformat=channel_layouts=stereo,loudnorm=I=-15:TP=-1.5:LRA=11,apad,atrim=0:{END:.2f}[a];"
          f"[0:v]ass={TMP}/subs.ass,fade=t=out:st={END-0.6:.2f}:d=0.6[v]")
    r = run(f"ffmpeg -v error -y -i {TMP}/seg/v.mp4 -i {VOZ} -filter_complex \"{fc}\" -map \"[v]\" -map \"[a]\" -t {END:.2f} "
            f"-c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -r {FPS} -c:a aac -b:a 192k -movflags +faststart {OUT}")
    print("final", r.returncode, OUT)
