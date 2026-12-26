"""Montaje del reel '¿Por qué tu perro tira de la correa?' (Tremdora). Solo voz, sin música, a velocidad natural.
Uso: python3 montar.py --all | --jobs | --segs [--only 1,2] | --ass | --final"""
import subprocess, json, os, re, sys, glob
from concurrent.futures import ThreadPoolExecutor
W = os.path.dirname(os.path.abspath(__file__))
U = "/root/.claude/uploads/b574fa14-d4e0-5084-830a-02b90c023254"
TMP = "/tmp/claude-0/s/583016860370/scratchpad/build"; os.makedirs(f"{TMP}/seg", exist_ok=True)
SRC = glob.glob(f"{U}/a16aef7f*")[0]; FPS = 30; TAIL = 0.45; BIG, SMALL = 0.55, 0.26
ALL = "--all" in sys.argv
def run(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    if r.returncode or r.stderr.strip(): print(r.stderr[-1200:])
    return r
def dur(p): return float(run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 '{p}'").stdout)
DUR0 = dur(SRC)
KEEP = []; t = 0.0
for l in open(f"{W}/silencios.txt"):
    a, b = map(float, l.split())
    k = min(BIG if b - a >= .5 else SMALL if b - a > .3 else 9, b - a)
    if b >= DUR0 - .05: KEEP.append((t, a + .15)); t = None; break
    KEEP.append((t, a + k / 2)); t = b - k / 2
if t is not None: KEEP.append((t, DUR0))
def remap(x):
    acc = 0.0
    for a, b in KEEP:
        if x < a: return acc
        if x <= b: return acc + x - a
        acc += b - a
    return acc
VDUR = remap(DUR0); END = round((VDUR + TAIL) * FPS) / FPS; VOZ = f"{TMP}/voz.wav"
print(f"voz {VDUR:.2f}s vídeo {END:.2f}s")
if "--voz" in sys.argv or ALL:
    P = "".join(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={b-a-.008:.3f}:d=0.008[p{i}];" for i, (a, b) in enumerate(KEEP))
    run(f"ffmpeg -v error -y -i '{SRC}' -filter_complex \"{P}{''.join(f'[p{i}]' for i in range(len(KEEP)))}concat=n={len(KEEP)}:v=0:a=1[a]\" -map \"[a]\" -ar 44100 -ac 1 {VOZ}")
RAW = json.load(open(f"{W}/palabras.json"))
SILS = [tuple(map(float, l.split())) for l in open(f"{W}/silencios.txt")]
def snap(a, b):          # si whisper adelanta una palabra dentro de un silencio, empieza donde suena la voz
    for s, e in SILS:
        if s - .02 <= a < e and b > e: return e
    return a
WT = [[remap(snap(a, b)), remap(b), w] for a, b, w in RAW]
TXT = """Cada vez / que tu perro / tira de la correa, / tú le das / una recompensa. / No, / no hablo de comida. / La recompensa / es el paso / que das / detrás de él. /
Quédate y verás / cómo cambiarlo / con diez minutos / al día. / Para él, caminamos / a cámara lenta. / Y todo lo que / huele bien / está más adelante. /
Así que tira, / tú le sigues, / y aprende / que tirar funciona. / Pero lo que solemos / hacer entonces / lo empeora. / Tiramos nosotros / también. / Y empieza / el tira y afloja. /
En cuanto la correa / se tense, / párate. / Sin tirar. / Como así no llega / a ningún sitio, / acabará aflojando. / Y en ese instante, / das un paso / y le premias. /
Eso sí, / no lo practiques / con prisas / ni llegando tarde: / ahí es cuando / más tiramos nosotros. / Pero la correa / es solo la mitad. / La otra / casi nadie la mira. /
Un paseo / no son solo minutos: / es duración, / ritmo, / terreno / y frecuencia. / El ritmo, / que lo marque / su nariz: / pararse a oler / también es pasear. /
Y si le duelen / las articulaciones, / mejor que el paseo / sea por tierra / o hierba, / y varios / paseos cortos / en vez de / uno largo. / Tu perro / no es cabezón / ni quiere mandarte. / Repite lo que / le funciona. /
Guarda este vídeo, / practica diez minutos / al día / y sígueme / para entender mejor / a tu perro. / Y en el / próximo tirón… / ¿vas a dar / ese paso?"""
CH = []; pos = 0; norm = lambda s: re.sub(r"[^\wáéíóúñü]", "", s.lower())
for c in [x.split() for x in TXT.replace("\n", " ").split("/")]:
    for w in c:
        if norm(w) != norm(WT[pos][2]): print("aviso", pos, w, WT[pos][2])
        WT[pos][2] = w; pos += 1
    CH.append(range(pos - len(c), pos))
assert pos == len(WT), (pos, len(WT))
NW = [norm(w[2]) for w in WT]; HL = [False] * len(WT)
for ph in ["recompensa", "el paso", "diez minutos", "huele bien", "tirar funciona", "lo empeora", "el tira y afloja", "párate", "aflojando", "le premias", "prisas", "tarde", "la mitad", "duración", "terreno", "frecuencia", "ritmo", "nariz", "articulaciones", "tierra", "hierba", "paseos cortos", "no es cabezón", "le funciona", "guarda", "sígueme", "ese paso"]:
    k = ph.split()
    for i in range(len(NW)):
        if NW[i:i + len(k)] == k:
            for j in range(i, i + len(k)): HL[j] = True
# (primera palabra, archivo, tipo, opciones)
SEG = [
 (0, "0fd952e8", "vid", {}), (9, "83d43756", "img", {}), (14, "72785fda", "img", {}), (19, "paso", "gfx", {}),
 (29, "a877cbc0", "img", {}), (39, "cc42784a", "vid", {"to": 1.5}), (45, "8e27ebc1", "vid", {}), (51, "e0906013", "img", {"y": .75}),
 (54, "bucle", "gfx", {}), (65, "1ba9ef2d", "vid", {}), (73, "f3042fe3", "img", {}), (76, "df0608d2", "img", {"z": (1.0, 1.045)}),
 (82, "d099a618", "vid", {}), (88, "2fb30393", "img", {}), (91, "tension", "gfx", {}),
 (100, "df6b0bae", "vid", {"ss": 1.3, "y": 0}), (107, "91f42b39", "img", {}), (110, "2b8c9c29", "img", {}), (117, "c4298b6b", "img", {}),
 (120, "9d54d3c0", "img", {}), (126, "mitad", "gfx", {}), (133, "38007f68", "vid", {"ss": .6}), (139, "cuatro", "gfx", {}),
 (151, "37dbaac0", "img", {"y": 1}), (158, "e81ec231", "vid", {}), (164, "articula", "gfx", {}), (170, "371518fa", "vid", {}), (179, "cortos", "gfx", {}),
 (188, "b3034755", "vid", {}), (196, "09d990c8", "vid", {}), (201, "e6ed3c53", "img", {}), (204, "7f2b5998", "vid", {}), (209, "149cf41b", "vid", {}),
 (217, "ac8b34ce", "img", {}),
]
VARIANTE = "--ebook" in sys.argv      # alternativa con la promo del eBook en "para entender mejor a tu perro"
if VARIANTE: SEG.insert(-1, (212, "2dfb6b7c", "promo", {}))
assert len({s[1] for s in SEG}) == len(SEG)
SFX = "_e" if VARIANTE else ""
def fn(f): return f + (SFX if f in ("149cf41b", "2dfb6b7c") else "")
B = [0] + [round(max(0, WT[s[0]][0] - .07) * FPS) for s in SEG[1:]] + [round(END * FPS)]
def r(k, i): return WT[i][0] - B[k] / FPS
EVT = {"paso": dict(paso=23), "bucle": dict(tira=56, sigues=57, aprende=61, funciona=64), "tension": dict(afloja=98), "mitad": dict(correa=128, mitad=132),
       "cuatro": dict(solo=143, dur=146, ritmo=147, terreno=148, frec=150), "articula": dict(duelen=167), "cortos": dict(varios=180, vez=184, largo=187)}
JOBS = [dict(name=s[1], frames=B[k+1]-B[k], dur=(B[k+1]-B[k])/FPS, ev={n: r(k, i) for n, i in EVT[s[1]].items()}, out=f"{TMP}/seg/{s[1]}.mp4") for k, s in enumerate(SEG) if s[2] == "gfx"]
json.dump(JOBS, open(f"{TMP}/jobs.json", "w"))
for k, s in enumerate(SEG): print(k, s[1], s[2], f"{B[k]/FPS:.2f} {(B[k+1]-B[k])/FPS:.2f}s", " ".join(w[2] for w in WT[s[0]:(SEG[k+1][0] if k+1 < len(SEG) else None)]))
GR = "eq=saturation=1.05:contrast=1.03,colorbalance=rm=.035:bm=-.04:rh=.02:bh=-.03"
OUTC = "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1"
def seg(k):
    _, f, kind, o = SEG[k]; n = B[k+1] - B[k]; d = n / FPS; out = f"{TMP}/seg/{fn(f)}.mp4"
    if kind == "gfx": return
    p = (glob.glob(f"{TMP}/fotos/{f}.png") or glob.glob(f"{U}/{f}*"))[0]; y = o.get("y", .5)
    z0, z1 = (1.04, 1.13) if k % 2 == 0 else (1.13, 1.04); z0, z1 = o.get("z", (z0, z1))      # zoom suave, alternando
    zp = lambda a, b: f"scale=2160:3840,zoompan=z='{a}+({b}-{a})*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps={FPS}"
    cov = f"scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920:(iw-1080)/2:(ih-1920)*{y}"
    if kind == "vid":
        ss = o.get("ss", 0); L = o.get("to", dur(p)) - ss - .04; sl = max(1, d / L)
        base = f"setpts={sl:.4f}*(PTS-STARTPTS)" + (",minterpolate=fps=30:mi_mode=blend" if sl > 2 else f",fps={FPS}")
        inp = f"-ss {ss} -t {L:.3f} -i '{p}'"; vf = f"{base},{cov},{zp(1.02, 1.07)},{GR},tpad=stop_mode=clone:stop=30"; extra = f"x{sl:.2f}"
    else:
        inp = f"-loop 1 -framerate {FPS} -i '{p}'"; extra = ""
        if kind == "img": vf = f"{cov},{zp(z0, z1)},{GR}"
        else: vf = f"split[a][b];[a]{cov},gblur=40,eq=brightness=-.1[bg];[b]scale=1000:-2:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:110,{zp(1.0, 1.03)}"
    q = run(f"ffmpeg -v error -y {inp} -filter_complex \"[0:v]{vf},{OUTC}[v]\" -map \"[v]\" -frames:v {n} -r {FPS} -an -c:v libx264 -preset veryfast -crf 16 -colorspace bt709 -color_primaries bt709 -color_trc bt709 {out}")
    print(k, f, f"{d:.2f}", extra, "OK" if not q.returncode else "FAIL")
if "--segs" in sys.argv or ALL:
    ks = [int(x) for x in sys.argv[sys.argv.index("--only") + 1].split(",")] if "--only" in sys.argv else range(len(SEG))
    with ThreadPoolExecutor(3) as ex: list(ex.map(seg, ks))
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
if "--ass" in sys.argv or ALL:
    H = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Inter ExtraBold,88,&H00FFFFFF,&H00FFFFFF,&H00100A06,&H96000000,-1,0,0,0,100,100,0,0,1,5.5,3,2,70,70,400,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for c, ix in enumerate(CH):
        a = WT[ix[0]][0]; b = END if c + 1 == len(CH) else min(WT[CH[c+1][0]][0], WT[ix[-1]][1] + .45)
        w = [("{\\c&H00E1FF&}" + WT[i][2] + "{\\c&HFFFFFF&}") if HL[i] else WT[i][2] for i in ix]
        ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Sub,,0,0,0,,{' '.join(w)}")
    # icono de guardar, pequeño y discreto
    if True:
        a, b = WT[201][0], WT[204][0] - .07
        ev.append(f"Dialogue: 2,{ts(a)},{ts(b)},Sub,,0,0,0,,{{\\an5\\pos(930,330)\\fad(250,150)\\fscx70\\fscy70\\t(0,300,\\fscx100\\fscy100)\\bord0\\shad3\\p1}}m 0 0 l 84 0 l 84 118 l 42 84 l 0 118")
    open(f"{TMP}/subs.ass", "w").write(H + "\n".join(ev) + "\n")
CIERRE = 3.0 if "--cierre" in sys.argv else 0      # promo del eBook como cierre, en silencio, tras la última frase
if CIERRE:
    p = glob.glob(f"{U}/2dfb6b7c*")[0]; n = round(CIERRE * FPS)
    run(f"ffmpeg -v error -y -sseof -0.2 -i {TMP}/seg/ac8b34ce.mp4 -update 1 {TMP}/ultimo.png")
    run(f"ffmpeg -v error -y -loop 1 -framerate {FPS} -t {CIERRE} -i {TMP}/ultimo.png -loop 1 -framerate {FPS} -t {CIERRE} -i '{p}' -filter_complex "
        f"\"[1:v]split[a][b];[a]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=45,eq=brightness=-.18[bg];[b]scale=1040:-2:flags=lanczos[fg];"
        f"[bg][fg]overlay=(W-w)/2:(H-h)/2-60,scale=2160:3840,zoompan=z='1+.025*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps={FPS},setsar=1,format=yuv420p[c];"
        f"[0:v]setsar=1,format=yuv420p[u];[u][c]xfade=transition=fade:duration=0.45:offset=0,{OUTC}[v]\" -map \"[v]\" -frames:v {n} -c:v libx264 -preset veryfast -crf 16 -colorspace bt709 -color_primaries bt709 -color_trc bt709 {TMP}/seg/cierre.mp4")
    print("cierre", dur(f"{TMP}/seg/cierre.mp4"))
if "--final" in sys.argv or ALL:
    open(f"{TMP}/list{SFX}{'_c' if CIERRE else ''}.txt", "w").write("".join(f"file 'seg/{fn(s[1])}.mp4'\n" for s in SEG) + ("file 'seg/cierre.mp4'\n" if CIERRE else ""))
    OUT = f"{W}/reel_perro_correa{'_con_ebook' if VARIANTE else ''}{'_cierre_ebook' if CIERRE else ''}.mp4"
    run(f"ffmpeg -v error -y -f concat -safe 0 -i {TMP}/list{SFX}{'_c' if CIERRE else ''}.txt -i {VOZ} -filter_complex \"[1:a]aformat=channel_layouts=stereo,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=44100,apad[a];[0:v]ass={TMP}/subs.ass,format=yuv420p,setsar=1[v]\" -map \"[v]\" -map \"[a]\" -t {END + CIERRE:.3f} "
        f"-c:v libx264 -preset medium -crf 19 -r {FPS} -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart {OUT}")
    print(OUT, dur(OUT))
