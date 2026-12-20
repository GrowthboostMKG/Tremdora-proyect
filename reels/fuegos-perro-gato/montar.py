"""Montaje del reel 'Perros y gatos con los fuegos artificiales' (Tremdora).
Uso: python3 montar.py --all   (o --voz --segs --ass --final, --only 3,4)
Solo voz, SIN música. Voz a velocidad natural: solo se acortan las pausas (0,48 s entre frases, 0,18 s dentro).
El final empalma con el inicio ("Y no te creas eso de que…" -> "Si cierras la puerta…"), sin logo al final."""
import subprocess, json, os, re, sys, glob

W = os.path.dirname(os.path.abspath(__file__))
U = "/root/.claude/uploads/6342a625-df17-59ad-91cf-c370b1af83a9"
SRC = f"{U}/1db8eecc-Perro_gato_petardos_.mp3"
TMP = "/tmp/claude-0/s/624980814065/scratchpad/fuegos/build"
os.makedirs(f"{TMP}/seg", exist_ok=True)
FPS = 30
TAIL = 0.35                              # corto: el vídeo vuelve a empezar (bucle)
CAP_BIG, CAP_SMALL = 0.48, 0.18
ALL = "--all" in sys.argv

def run(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1500:])
    return r

# ---------------- voz: recortar pausas ----------------
DUR0 = float(run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 '{SRC}'").stdout)
SIL = [tuple(map(float, l.split())) for l in open(f"{W}/silencios.txt") if len(l.split()) == 2]
cuts = []
for a, b in SIL:
    if a < 0.05: cuts.append((0.0, b, 0.0)); continue          # silencio inicial: fuera
    if b >= DUR0 - 0.05: b = DUR0
    keep = min(CAP_BIG if (b - a) >= 0.5 else CAP_SMALL, b - a)
    cuts.append((a, b, keep))
KEEP = []; t = 0.0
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
RAW = json.load(open(f"{W}/palabras.json"))
i = next(k for k, (_, _, w) in enumerate(RAW) if w.strip() == "debajo" and k > 100)   # "de bajo ruido"
a, b, _ = RAW[i]; m = a + (b - a) * 0.35
RAW[i:i + 1] = [(a, m, " de"), (m, b, " bajo")]
WT = [(remap(a), remap(b), w.strip()) for a, b, w in RAW]
TXT = """Si cierras / la puerta / cuando truenan / los cohetes, / tu perro y tu gato / ya están tranquilos, / ¿verdad? /
Pero uno tiembla / tras el sofá / y el otro / no sale / de debajo de la cama. /
Y una de las claves / para calmarlos / está en tu nevera. /
No los saques / de su escondite: / ahí se sienten seguros. /
Ponles su manta. / Y al gato, / una caja / o un sitio alto. / Ese es su refugio. /
Pero eso no es / lo más loco. /
Tu perro oye sonidos / el doble de agudos / que tú. / Y tu gato, / casi el triple. /
Cierra ventanas / y cortinas, / y pon música suave. / Ese es su escudo. /
Y por si intentan / escapar, / que lleven su placa / con tu teléfono. / Esa es su protección. /
Pero lo que más / los ayuda / es justo lo que / te dijeron / que no hicieras. /
Si se te pegan, / no los ignores. / Consolarlos / no los vuelve / más miedosos. /
Quédate cerca / y háblales tranquilo. / Al gato, / deja que / se acerque él. / Esa es la compañía. /
Y tras cada estallido, / un trocito / de pollo cocido, / sin hueso / y sin sal. /
Estallido, pollo. / Estallido, pollo. / Así el ruido / empieza a anunciar / algo bueno. / Ese es el premio. /
En Collecchio, / un pueblo de Italia, / los fuegos deben ser / de bajo ruido / para no asustar / a los animales. /
Su miedo es real. / Pero tú sí / puedes ayudarlos. /
Si tu perro o tu gato / sufre con los ruidos, / comenta MUESTRA / y te envío gratis / una muestra / de mi eBook. /
Y no te creas / eso de que…"""
norm = lambda s: re.sub(r"[^\wáéíóúñü0-9]", "", s.lower())
CH = []; CHT = []; pos = 0
for c in [x.strip() for x in TXT.replace("\n", " ").split("/") if x.strip()]:
    n = len(c.split()); CH.append(list(range(pos, pos + n))); CHT.append(c.split()); pos += n
assert pos == len(WT), (pos, len(WT))
for idx, ws_ in zip(CH, CHT):
    for i, w in zip(idx, ws_):
        if norm(w) != norm(WT[i][2]): print("aviso:", w, "≠", WT[i][2])
        WT[i] = (WT[i][0], WT[i][1], w)
HLP = ["cohetes", "tranquilos", "tiembla", "nevera", "seguros", "refugio", "el doble", "el triple", "escudo", "escapar",
       "protección", "no hicieras", "no los ignores", "compañía", "pollo", "algo bueno", "premio", "collecchio",
       "bajo ruido", "real", "ayudarlos", "gratis"]
NW = [norm(w) for _, _, w in WT]
HLW = [False] * len(WT)
for ph in HLP:
    toks = [norm(x) for x in ph.split()]
    for i in range(len(NW) - len(toks) + 1):
        if NW[i:i + len(toks)] == toks:
            for j in range(i, i + len(toks)): HLW[j] = True
for i, (_, _, w) in enumerate(WT):
    if w == "MUESTRA": HLW[i] = True

# ---------------- planos ----------------
# (palabra donde empieza, archivo, tipo, zoom, filtro extra)
DIM = "eq=brightness=-0.13:saturation=0.72"
SEG = [
 (0,   "98575605", "vid",    "in",     None),   # perro en silueta mirando los fuegos (gancho)
 (8,   "ccea5b26", "fitimg", "gentle", None),   # perro y gato juntos en la ventana con fuegos
 (17,  "0b9092b6", "vid",    "gentle", None),   # perro asomándose tras el sofá
 (23,  "307c535d", "fitimg", "in",     None),   # gato debajo de la cama
 (33,  "c077faa4", "img",    "in",     None),   # nevera abierta de noche
 (44,  "e55c5799", "img",    "in",     None),   # perro bajo la mesa (escondite)
 (50,  "d2da6396", "vid",    "gentle", None),   # golden bajo la manta: seguro
 (54,  "a0ff1519", "img",    "in",     None),   # perro envuelto en su manta
 (57,  "6c69fe03", "fitimg", "in",     None),   # gato en la caja
 (62,  "18897a02", "vid",    "gentle", None),   # gato en lo alto del armario
 (66,  "c3d0d99b", "vid",    "gentle", None),   # salchicha en su cama cueva: refugio
 (70,  "870eff10", "vid",    "slowin", None),   # bucle 1: gato con ojos enormes
 (77,  "oido",     "gfx",    None,     None),   # G1 así oyen ellos
 (93,  "ce0ad730", "img",    "in",     None),   # perro y gato en la ventana con cortinas
 (97,  "385f95f1", "img",    "gentle", None),   # habitación de noche, lámpara cálida
 (101, "escudo",   "gfx",    None,     None),   # G2 su escudo
 (105, "54ab8f5d", "img",    "in",     None),   # siluetas junto a la puerta: escapar
 (110, "38cd72db", "img",    "in",     None),   # perrita con placa
 (114, "6266c8c2", "img",    "in",     None),   # gata con placa
 (117, "1132babe", "img",    "gentle", None),   # perro tranquilo junto a la puerta: protección
 (121, "49bd371e", "vid",    "in",     None),   # bucle 2: rottweiler mirando hacia arriba
 (128, "63a7883f", "vid",    "slowin", None),   # cachorro golden con la mano: lo que te dijeron
 (136, "35c39007", "vid",    "gentle", None),   # beagle que se pega a su dueño
 (140, "mito",     "gfx",    None,     None),   # G3 mito vs realidad
 (149, "c63770f8", "vid",    "gentle", None),   # quédate cerca y háblales tranquilo (mujer y su perro en el sofá)
 (154, "43a00014", "vid",    "gentle", None),   # gato que se acerca
 (157, "04869321", "vid",    "gentle", None),   # gato que se acerca solo y se acurruca
 (161, "4c34589b", "vid",    "gentle", None),   # gato abrazado: compañía
 (165, "4aa079f0", "vid",    "gentle", DIM),    # estallido (tenue)
 (169, "52723ae2", "vid",    "in",     None),   # pollo cocido desmenuzado
 (174, "ciclo",    "gfx",    None,     None),   # G4 sin hueso, sin sal + estallido/pollo
 (183, "2148ce02", "vid",    "gentle", None),   # perrito comiendo premio de la mano: algo bueno
 (191, "a2783fbf", "vid",    "gentle", None),   # perro relajado: el premio
 (195, "collecchio","gfx",   None,     None),   # G5 Collecchio
 (214, "ec6caae1", "vid",    "slowin", None),   # cachorros acurrucados: su miedo es real
 (218, "claves",   "gfx",    None,     None),   # G6 las 5 claves
 (223, "888966f9", "fitimg", "gentle", None),   # perro y gato en la ventana (sufren con los ruidos)
 (233, "67b16312", "img",    "in",     None),   # golden y gato dormidos juntos: comenta MUESTRA
 (235, "2cf8b6e6", "fitimg", "gentle", None),   # eBook Hogar en Calma
 (244, "0b41f90e", "img",    "slowin", None),   # gato de espaldas ante los fuegos: empalma con el inicio
]
def wstart(i): return 0.0 if i == 0 else max(0.0, WT[i][0] - 0.06)
GFX_SPANS = []
def zexpr(kind, n):
    return {"slowin": f"1.0+0.12*on/{n}", "gentle": f"1.0+0.05*on/{n}"}.get(kind, f"1.0+0.08*on/{n}")
def srcdur(p): return float(run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 '{p}'").stdout)
cov = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
grade = "eq=saturation=1.06:contrast=1.03"
sys.path.insert(0, W)
import graficos_fuegos as GF
for k, (wi, f, kind, zm, extra) in enumerate(SEG):
    t0 = wstart(wi); t1 = wstart(SEG[k + 1][0]) if k + 1 < len(SEG) else END
    if kind == "gfx": GFX_SPANS.append((t0, t1))
    if not ("--segs" in sys.argv or ALL): continue
    if "--only" in sys.argv and str(k) not in sys.argv[sys.argv.index("--only") + 1].split(","): continue
    d = t1 - t0; n = int(round(d * FPS)); out = f"{TMP}/seg/s{k:02d}.mp4"
    if kind == "gfx":
        r = lambda i: WT[i][0] - t0
        EV = {"oido": {"doble": r(82), "triple": r(92)},
              "escudo": {},
              "mito": {"tacha": r(146), "flip": r(148) + 0.35},
              "ciclo": {"hueso": r(175), "sal": r(178), "beats": [r(179), r(180), r(181), r(182)]},
              "collecchio": {"pin": r(196), "ruido": r(205), "animales": r(213)},
              "claves": {"ayudar": r(219)}}[f]
        print(k, f, f"{d:.2f}s", "OK" if GF.render(f, d, EV, out) == 0 else "FAIL"); continue
    p = glob.glob(f"{U}/{f}*")[0]
    zp = f"zoompan=z='{zexpr(zm, n)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps={FPS}"
    post = f",{extra}" if extra else ""
    if kind == "vid":
        sd = srcdur(p)
        slow = max(1.0, d / max(sd - 0.04, 0.1))
        inp = f"-i '{p}'"
        base = f"setpts={slow:.4f}*(PTS-STARTPTS),fps={FPS}"
        if slow > 1.6: base += ",minterpolate=fps=30:mi_mode=blend"
    else:
        inp = f"-loop 1 -framerate {FPS} -i '{p}'"; base = f"fps={FPS}"
    if kind == "fitimg":
        vf = (f"{base},split[a][b];[a]{cov},boxblur=30:3,eq=brightness=-0.10[bg];[b]scale=1040:-2[fg];"
              f"[bg][fg]overlay=(W-w)/2:(H-h)/2-140,{zp},{grade}{post},setsar=1")
    else:
        vf = f"{base},{cov},{zp},{grade}{post},setsar=1"
    rr = run(f"ffmpeg -v error -y {inp} -filter_complex \"[0:v]{vf}[v]\" -map \"[v]\" -frames:v {n} -an "
             f"-c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p {out}")
    print(k, f, f"{d:.2f}s", f"x{slow:.2f}" if kind == "vid" else "", "OK" if rr.returncode == 0 else "FAIL")
if "--segs" in sys.argv or ALL:
    with open(f"{TMP}/seg/list.txt", "w") as fh:
        for k in range(len(SEG)): fh.write(f"file 's{k:02d}.mp4'\n")
    run(f"ffmpeg -v error -y -f concat -safe 0 -i {TMP}/seg/list.txt -c copy {TMP}/seg/v.mp4")

# ---------------- subtítulos (ASS) ----------------
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
YEL = "{\\c&H00E1FF&}"; WHT = "{\\c&HFFFFFF&}"
if "--ass" in sys.argv or ALL:
    hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Inter ExtraBold,88,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,5.5,3,2,60,60,420,1
Style: Badge,Inter ExtraBold,54,&H002E1A0F,&H002E1A0F,&H005CB4E0,&H00000000,-1,0,0,0,100,100,1,0,3,16,0,2,60,60,640,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for ci, idx in enumerate(CH):
        t0 = WT[idx[0]][0]
        t1 = WT[CH[ci + 1][0]][0] if ci + 1 < len(CH) else END
        t1 = min(t1, WT[idx[-1]][1] + 0.45) if ci + 1 < len(CH) else END
        words = []
        for j, i in enumerate(idx):
            w = WT[i][2]
            if j == len(idx) - 1: w = w.rstrip(",.:")
            words.append((YEL + w + WHT) if HLW[i] else w)
        ev.append(f"Dialogue: 1,{ts(t0)},{ts(t1)},Sub,,0,0,0,,{' '.join(words)}")
    tcta = WT[233][0]                                   # "comenta"
    POP = "{\\fad(300,0)\\fscx80\\fscy80\\t(0,300,\\fscx100\\fscy100)}"
    ev.append(f"Dialogue: 2,{ts(tcta)},{ts(WT[243][1] + 0.3)},Badge,,0,0,0,,{POP}Comenta MUESTRA {{\\fnDejaVu Sans}}✦")
    open(f"{TMP}/subs.ass", "w").write(hdr + "\n".join(ev) + "\n")
    print("ASS", len(ev))

# ---------------- final: solo voz, sin música ----------------
if "--final" in sys.argv or ALL:
    OUT = f"{W}/reel_fuegos_perro_gato.mp4"
    fc = (f"[1:a]aresample=44100,aformat=channel_layouts=stereo,loudnorm=I=-15:TP=-1.5:LRA=11,apad,atrim=0:{END:.2f}[a];"
          f"[0:v]ass={TMP}/subs.ass,fps={FPS},format=yuv420p,setsar=1[v]")
    r = run(f"ffmpeg -v error -y -i {TMP}/seg/v.mp4 -i {VOZ} -filter_complex \"{fc}\" -map \"[v]\" -map \"[a]\" -t {END:.2f} "
            f"-c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -r {FPS} -c:a aac -b:a 192k -movflags +faststart {OUT}")
    print("final", r.returncode, OUT, f"{END:.2f}s")
