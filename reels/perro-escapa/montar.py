"""Montaje del reel 'Qué hacer si tu perro se escapa' (Tremdora).
Uso: python3 montar.py --all   (o --voz --segs --ass --final, --only 3,4)
Solo voz, sin música. Voz a velocidad natural: solo se acortan las pausas.
Vicky eligió mantener todo el audio (~1:36) en vez de quitar frases o acelerar (18/12/2026)."""
import subprocess, json, os, re, sys, glob

W = os.path.dirname(os.path.abspath(__file__))
U = "/root/.claude/uploads/698654cf-b2c9-5c86-8727-9a408c1d7923"
SRC = f"{U}/20cdd630-Perro_se_escapa_2.mp3"
TMP = "/tmp/claude-0/s/471525963444/scratchpad/escapa/build"
os.makedirs(f"{TMP}/seg", exist_ok=True)
FPS = 30
TAIL = 2.2
CAP_BIG, CAP_SMALL = 0.48, 0.18        # pausa entre frases / dentro de frase (tranquilo)
ALL = "--all" in sys.argv

def run(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    if r.returncode: print(r.stderr[-1500:])
    return r

# ---------------- voz: recortar pausas ----------------
DUR0 = float(run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 '{SRC}'").stdout)
SIL = [tuple(map(float, l.split())) for l in open(f"{W}/silencios.txt") if len(l.split()) == 2]
# Vicky quitó la escena "Cuando llegue," para acortar: se corta también esa frase del audio
CUT = (85.5386, 87.7766); DROP = {170, 171}
SIL = sorted([(a, b) for a, b in SIL if b <= CUT[0] or a >= CUT[1]] + [CUT])
cuts = []
for a, b in SIL:
    if a < 0.05: continue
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
WORDS = json.load(open(f"{W}/palabras.json"))
WT = [(remap(a), remap(b), w.strip()) for a, b, w in WORDS]
TXT = """Si tu perro / se escapa, / los primeros / diez segundos / lo deciden todo. /
Alguien se deja / la puerta abierta / y tu perro / sale disparado. / Esto es lo que / tienes que hacer… / y lo que nunca. /
Primer error: / correr detrás de él. / Para tu perro, / que le persigas / gritando su nombre, / es el mejor juego / del mundo. /
Y corre / más rápido. / Directo / a la carretera. /
Segundo error: / regañarle / cuando por fin / vuelve. / Lo que aprende / es que acercarse / a ti trae castigo. / Y la próxima vez… / no se acerca. /
Uno de cada siete / perros se pierde / alguna vez. / Así que apunta / lo que sí funciona. /
Para, y agáchate. / Llámale con voz / aguda y alegre, / y da palmas. /
Si no viene, / corre en dirección / contraria. / Ahora el juego / eres tú. /
Si llevas premios, / agita la bolsa. /
Pero lo que / casi nadie sabe / es esto: / si vas hacia él / de frente, / mirándole / a los ojos, / se aleja. / En su idioma, / eso es una amenaza. /
Ponte de lado, / no le mires… / y vendrá él solo. /
Cuando llegue, / no le agarres / del collar / de golpe. / Primero el premio, / luego la caricia, / y después / la correa. /
Y aunque te haya / dado el susto / de tu vida, / felicítale. /
Llegará jadeando, / se tumbará / a tus pies… / y te mirará / como si el perdido / fueras tú. /
¿Al tuyo se le ha / escapado / alguna vez? / Cuéntame / en comentarios / qué pasó."""
norm = lambda s: re.sub(r"[^\wáéíóúñü0-9]", "", s.lower())
CH = []; CHT = []; pos = 0
for c in [x.strip() for x in TXT.replace("\n", " ").split("/") if x.strip()]:
    n = len(c.split()); CH.append(list(range(pos, pos + n))); CHT.append(c.split()); pos += n
assert pos == len(WT), (pos, len(WT))
for idx, ws_ in zip(CH, CHT):
    for i, w in zip(idx, ws_):
        if norm(w) != norm(WT[i][2]): print("aviso:", w, "≠", WT[i][2])
        WT[i] = (WT[i][0], WT[i][1], w)
HLP = ["diez segundos", "nunca", "correr detrás", "carretera", "regañarle", "castigo", "no se acerca",
       "uno de cada siete", "agáchate", "voz aguda y alegre", "dirección contraria", "el juego eres tú",
       "agita la bolsa", "casi nadie sabe", "de frente", "amenaza", "de lado", "vendrá él solo",
       "premio", "caricia", "correa", "felicítale", "el perdido fueras tú", "cuéntame", "qué pasó"]
NW = [norm(w) for _, _, w in WT]
HLW = [False] * len(WT)
for ph in HLP:
    toks = [norm(x) for x in ph.split()]
    for i in range(len(NW) - len(toks) + 1):
        if NW[i:i + len(toks)] == toks:
            for j in range(i, i + len(toks)): HLW[j] = True

# ---------------- planos ----------------
# (índice de palabra donde empieza, archivo, tipo, desde, zoom, recorte)
SEG = [
 (0,   "e0c21bc3", "vid", 0,   "in",     None),               # perro corriendo hacia la cámara
 (7,   "diez",     "gfx", 0,   None,     None),               # G1 cuenta atrás
 (12,  "21a287b3", "vid", 0,   "in",     None),               # sale por la puerta
 (23,  "e2254279", "vid", 0,   "gentle", None),               # collie atento: "esto es lo que tienes que hacer"
 (34,  "d4c6d49e", "fitimg", 0, "in",    None),               # chico corriendo detrás del labrador
 (40,  "persecucion", "gfx", 0, None,    None),               # G2
 (55,  "206aeb56", "fitv", 0,  "in",     None),               # corre más rápido
 (59,  "a1ff9afb", "vid", 0,   "in",     None),               # directo a la carretera
 (63,  "e7e04b1e", "vid", 0,   "gentle", None),               # mujer regañando
 (70,  "castigo",  "gfx", 0,   None,     None),               # G3
 (80,  "03d3ff92", "vid", 0,   "in",     None),               # chihuahua asustado: no se acerca
 (87,  "siete",    "gfx", 0,   None,     None),               # G4 1 de cada 7
 (96,  "a845c69e", "vid", 0,   "gentle", None),               # collie se sienta: "apunta lo que funciona"
 (103, "aec671fe", "img", 0,   "in",     None),               # chica en cuclillas
 (106, "5990e78f", "vid", 0,   "in",     None),               # bichón feliz
 (112, "b21cc7c3", "vid", 0.3, "gentle", None),               # mujer y perro saltando: palmas
 (115, "contraria","gfx", 0,   None,     None),               # G5
 (122, "2eea4de8", "vid", 0,   "gentle", None),               # playa: el juego eres tú
 (127, "638710a3", "img", 0,   "in",     None),               # pitbull y premios
 (133, "636702b0", "vid", 0,   "in",     None),               # pinscher intrigado
 (141, "frente",   "gfx", 0,   None,     None),               # G6
 (163, "c191139a", "vid", 0,   "gentle", None),               # silueta de lado al atardecer
 (166, "f1fa9cae", "fitv", 0,  "in",     None),               # golden viene solo
 (172, "c6ce0408", "fitimg", 0, "in",    None),               # manos con la correa en el collar
 (179, "bade5cc3", "vid", 0,   "in",     None),               # premio
 (182, "ae6e4c27", "vid", 0,   "gentle", None),               # caricia
 (186, "a33c451a", "vid", 0,   "in",     None),               # correa
 (189, "ae34d2ba", "vid", 0,   "gentle", None),               # abrazo: felicítale
 (200, "3ecb1ac4", "vid", 0,   "in",     None),               # golden jadeando
 (202, "c10474a1", "vid", 0,   "slowin", None),               # perro tumbado a los pies, atardecer
 (207, "090f49c9", "vid", 0,   "slowin", None),               # te mirará...
 (216, "a545628a", "vid", 0,   "gentle", None),               # cachorro con correa suelta
 (224, "50196c01", "vid", 0,   "slowin", None),               # boyero sonriendo: CTA
]
def wstart(i): return 0.0 if i == 0 else max(0.0, WT[i][0] - 0.06)
GFX_SPANS = []
def zexpr(kind, n):
    return {"slowin": f"1.0+0.10*on/{n}", "gentle": f"1.0+0.05*on/{n}"}.get(kind, f"1.0+0.08*on/{n}")
def srcdur(p): return float(run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 '{p}'").stdout)
cov = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
grade = "eq=saturation=1.08:contrast=1.03:brightness=0.01"
sys.path.insert(0, W)
import graficos_escapa as GF
for k, (wi, f, kind, ss, zm, crop) in enumerate(SEG):
    t0 = wstart(wi); t1 = wstart(SEG[k + 1][0]) if k + 1 < len(SEG) else END
    if kind == "gfx": GFX_SPANS.append((t0, t1))
    if not ("--segs" in sys.argv or ALL): continue
    if "--only" in sys.argv and str(k) not in sys.argv[sys.argv.index("--only") + 1].split(","): continue
    d = t1 - t0; n = int(round(d * FPS)); out = f"{TMP}/seg/s{k:02d}.mp4"
    if kind == "gfx":
        r = lambda i: WT[i][0] - t0
        EV = {"diez": {"todo": r(9)},
              "persecucion": {"juego": r(51), "road": r(53)},
              "castigo": {"castigo": r(78), "proxima": 999, "noacerca": 999},
              "siete": {"pierde": r(92), "apunta": r(96) - 0.6},
              "contraria": {"corre": r(118), "juego": r(120) + 0.2},
              "frente": {"frente": r(145), "aleja": r(151), "amenaza": r(158), "lado": r(160), "vendra": r(160) + 0.6}}[f]
        print(k, f, f"{d:.2f}s", "OK" if GF.render(f, d, EV, out) == 0 else "FAIL"); continue
    p = glob.glob(f"{U}/{f}*")[0]
    zp = f"zoompan=z='{zexpr(zm, n)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps={FPS}"
    pre = f"crop={crop}," if crop else ""
    if kind in ("vid", "fitv"):
        sd = srcdur(p) - ss
        slow = max(1.0, d / max(sd - 0.04, 0.1))
        inp = f"-ss {ss} -i '{p}'"
        base = f"{pre}setpts={slow:.4f}*(PTS-STARTPTS),fps={FPS}"
        if slow > 1.0: base += ",minterpolate=fps=30:mi_mode=blend" if slow > 1.6 else ""
    else:
        inp = f"-loop 1 -framerate {FPS} -i '{p}'"; base = f"{pre}fps={FPS}"
    if kind in ("fitimg", "fitv"):
        vf = (f"{base},split[a][b];[a]{cov},boxblur=30:3,eq=brightness=-0.06[bg];[b]scale=1040:-2[fg];"
              f"[bg][fg]overlay=(W-w)/2:(H-h)/2-140,{zp},{grade},setsar=1")
    else:
        vf = f"{base},{cov},{zp},{grade},setsar=1"
    rr = run(f"ffmpeg -v error -y {inp} -filter_complex \"[0:v]{vf}[v]\" -map \"[v]\" -frames:v {n} -an "
             f"-c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p {out}")
    print(k, f, f"{d:.2f}s", f"x{slow:.2f}" if kind in ("vid", "fitv") else "", "OK" if rr.returncode == 0 else "FAIL")
if "--segs" in sys.argv or ALL:
    with open(f"{TMP}/seg/list.txt", "w") as fh:
        for k in range(len(SEG)): fh.write(f"file 's{k:02d}.mp4'\n")
    run(f"ffmpeg -v error -y -f concat -safe 0 -i {TMP}/seg/list.txt -c copy {TMP}/seg/v.mp4")

# ---------------- subtítulos (ASS) ----------------
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
YEL = "{\\c&H00E1FF&}"; WHT = "{\\c&HFFFFFF&}"; GLD = "{\\c&H2D96CD&}"; DRK = "{\\c&H1F2A3A&}"
if "--ass" in sys.argv or ALL:
    hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Inter ExtraBold,88,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,5.5,3,2,60,60,420,1
Style: SubDark,Inter ExtraBold,88,&H001F2A3A,&H001F2A3A,&H00E7F3FA,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,2,60,60,420,1
Style: Top,Inter Black,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,5,3,8,50,50,170,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    CHK = [c for c in CH if not set(c) & DROP]
    for ci, idx in enumerate(CHK):
        t0 = WT[idx[0]][0]
        t1 = WT[CHK[ci + 1][0]][0] if ci + 1 < len(CHK) else VDUR + 0.6
        t1 = min(t1, WT[idx[-1]][1] + 0.45)
        ongfx = any(a - 0.05 <= t0 < b for a, b in GFX_SPANS)
        hi, lo = (GLD, DRK) if ongfx else (YEL, WHT)
        words = []
        for j, i in enumerate(idx):
            w = WT[i][2]
            if j == len(idx) - 1: w = w.rstrip(",.:")
            words.append((hi + w + lo) if HLW[i] else w)
        ev.append(f"Dialogue: 1,{ts(t0)},{ts(t1)},{'SubDark' if ongfx else 'Sub'},,0,0,0,,{' '.join(words)}")
    tcta = WT[224][0]
    POP = "{\\fad(250,0)\\fscx80\\fscy80\\t(0,250,\\fscx100\\fscy100)}"
    ev.append(f"Dialogue: 2,{ts(tcta)},{ts(END)},Top,,0,0,0,,{POP}Cuéntame {YEL}qué pasó{WHT} {{\\fnDejaVu Sans}}↓")
    open(f"{TMP}/subs.ass", "w").write(hdr + "\n".join(ev) + "\n")
    print("ASS", len(ev))

# ---------------- final: solo voz + cierre con el logo ----------------
LOGO = f"{U}/72541704-image.jpg"     # logo Tremdora (se recorta la franja negra de la derecha)
LOGO_D, XF = 3.0, 0.5
if "--final" in sys.argv or ALL:
    OUT = f"{W}/reel_perro_se_escapa.mp4"
    TOT = END + LOGO_D - XF
    n = int(round(LOGO_D * FPS))
    logo = (f"color=c=0xF0E7DF:s=1080x1920:r={FPS}:d={LOGO_D}[bg];"
            f"[2:v]crop=1160:1319:0:0,scale=1080:-2,format=rgba,"
            f"geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='255*min(1,min(Y,H-Y)/140)'[fg];"
            f"[bg][fg]overlay=0:(H-h)/2-60:shortest=1,"
            f"zoompan=z='1.0+0.04*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1080x1920:fps={FPS},setsar=1,format=yuv420p[lg]")
    fc = (f"[1:a]aresample=44100,aformat=channel_layouts=stereo,loudnorm=I=-15:TP=-1.5:LRA=11,apad,atrim=0:{TOT:.2f}[a];"
          f"[0:v]ass={TMP}/subs.ass,fps={FPS},format=yuv420p,setsar=1[v0];{logo};"
          f"[v0][lg]xfade=transition=fade:duration={XF}:offset={END - XF:.2f}[v]")
    CMD = (f"ffmpeg -v error -y -i {TMP}/seg/v.mp4 -i {VOZ} -loop 1 -framerate {FPS} -t {LOGO_D} -i '{LOGO}' "
            f"-filter_complex \"{fc}\" -map \"[v]\" -map \"[a]\" -t {TOT:.2f} "
            f"-c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -r {FPS} -c:a aac -b:a 192k -movflags +faststart {OUT}")
    if "--debug" in sys.argv: print(CMD)
    r = run(CMD)
    print("final", r.returncode, OUT, f"{TOT:.2f}s")
