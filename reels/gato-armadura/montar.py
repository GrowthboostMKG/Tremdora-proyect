"""Montaje del reel 'La armadura de tu gato' (Tremdora). Solo voz, sin música, a velocidad natural.
Uso: python3 montar.py --all | --voz --segs [--only 1,2] --ass --final"""
import subprocess, json, os, re, sys, glob
from concurrent.futures import ThreadPoolExecutor
W = os.path.dirname(os.path.abspath(__file__))
U = glob.glob("/root/.claude/uploads/0dedfee1*")[0]
TMP = "/tmp/claude-0/s/549682867655/scratchpad/build"; os.makedirs(f"{TMP}/seg", exist_ok=True); os.makedirs(f"{TMP}/fotos", exist_ok=True)
SRC = glob.glob(f"{U}/12d7e079*")[0]; FPS = 30; TAIL = .29; BIG, SMALL = .55, .28; ALL = "--all" in sys.argv
def run(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    if r.returncode or r.stderr.strip(): print(r.stderr[-1200:])
    return r
def dur(p): return float(run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 '{p}'").stdout)
DUR0 = dur(SRC); SILS = [tuple(map(float, l.split())) for l in open(f"{W}/silencios.txt")]
KEEP = []; t = 0.0
for a, b in SILS:
    k = min(BIG if b - a >= .5 else SMALL if b - a > .3 else 9, b - a)
    if b >= DUR0 - .05: KEEP.append((t, a + .12)); t = None; break
    KEEP.append((t, a + k / 2)); t = b - k / 2
if t is not None: KEEP.append((t, DUR0))
def remap(x):
    acc = 0.0
    for a, b in KEEP:
        if x < a: return acc
        if x <= b: return acc + x - a
        acc += b - a
    return acc
VDUR = remap(DUR0); END = round((VDUR + TAIL) * FPS) / FPS; VOZ = f"{TMP}/voz.wav"; print(f"voz {VDUR:.2f}s vídeo {END:.2f}s")
if "--voz" in sys.argv or ALL:
    P = "".join(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={b-a-.008:.3f}:d=0.008[p{i}];" for i, (a, b) in enumerate(KEEP))
    run(f"ffmpeg -v error -y -i '{SRC}' -filter_complex \"{P}{''.join(f'[p{i}]' for i in range(len(KEEP)))}concat=n={len(KEEP)}:v=0:a=1[a]\" -map \"[a]\" -ar 44100 -ac 1 {VOZ}")
RAW = json.load(open(f"{W}/palabras.json")); del RAW[114]       # whisper duplicó un «no»
def snap(a, b):      # la palabra empieza donde suena la voz, no dentro del silencio previo
    for s, e in SILS:
        if e - s > .25 and s - .25 <= a < e and b > e - .02: return e
    return a
WT = [[remap(snap(a, b)), remap(b), w] for a, b, w in RAW]
TXT = """¿A tu gato / le baila la barriguita / al caminar? / No lo pongas / a dieta todavía. / Puede que eso / no sea grasa… / sino un escudo. /
Tiene una función / sorprendente. / Y hay una forma / muy fácil de saber / si es eso, / o si le sobra peso. /
Se llama / bolsa primordial, / y es completamente / normal. / La tienen machos / y hembras, / esterilizados / o no. / Hasta los tigres / la llevan. /
Pero lo más curioso / no es que la tengan. / Es para qué la usan. / Cuando dos gatos / pelean en serio, / se abrazan / y patean con / las patas traseras, / directo a la barriga. /
Se cree que esa / piel suelta / recibe los arañazos, / y protege / lo que hay dentro. / Y no solo sirve / para pelear. / Al correr y saltar, / esa piel se estira, / y le ayudaría / a dar zancadas / más largas. /
Pero ojo… / ¿y si lo de tu gato / sí es sobrepeso? / La bolsa cuelga atrás, / entre las patas, / y se balancea. / El sobrepeso redondea / toda la barriga, / y le borra / la cintura. /
Haz esta prueba: / acaricia sus costados. / Si notas las costillas / sin apretar, / buena señal. / Si te cuesta / encontrarlas, / consulta con / tu veterinario. /
Así que, / si solo le baila / la bolsita, / no es un defecto. / Es su armadura. / ¿Y tu gato, / tiene armadura? / Déjame su nombre, / y un SÍ o un NO, / en los comentarios. / Y envíale este vídeo / a quien siempre / le dice gordo."""
CH = []; pos = 0; norm = lambda s: re.sub(r"[^\wáéíóúñü]", "", s.lower())
for c in [x.split() for x in TXT.replace("\n", " ").split("/")]:
    for w in c:
        if norm(w) != norm(WT[pos][2]): print("aviso", pos, w, WT[pos][2])
        WT[pos][2] = w; pos += 1
    CH.append(range(pos - len(c), pos))
assert pos == len(WT), (pos, len(WT))
NW = [norm(w[2]) for w in WT]; HL = [False] * len(WT)
def at(ph, frm=0):
    k = [norm(x) for x in ph.split()]
    return next(i for i in range(frm, len(NW)) if NW[i:i + len(k)] == k)
for ph in ["barriguita", "escudo", "función sorprendente", "sobra peso", "bolsa primordial", "normal", "tigres", "para qué la usan", "patas traseras", "arañazos", "protege", "se estira", "zancadas", "más largas", "sobrepeso", "cuelga atrás", "se balancea", "cintura", "costillas", "buena señal", "veterinario", "bolsita", "armadura", "su nombre", "sí o un no", "envíale"]:
    k = [norm(x) for x in ph.split()]
    for i in range(len(NW)):
        if NW[i:i + len(k)] == k:
            for j in range(i, i + len(k)): HL[j] = NW[j] not in ("o", "un")
si = at("sí es sobrepeso"); 
# (frase en la que entra, archivo, tipo, opciones)
SEG = [
 ("a tu gato", "9645800b", "vid", {"ss": .95, "zoom": 1.42, "x": .42, "cy": 1}), ("no lo pongas", "0022a926", "vid", {"x": .45, "zoom": 1.15, "cy": 1}), ("puede que", "escudo", "gfx", {}),
 ("tiene una función", "e91182c4", "vid", {}), ("y hay una", "5f974857", "vid", {"x": .4}), ("o si le sobra", "a11793f1", "img", {}),
 ("se llama", "bolsa", "gfx", {}), ("la tienen", "1180bec4", "vid", {}), ("esterilizados", "f59abb3d", "vid", {"ss": 1.9}), ("hasta los tigres", "f3792376", "img", {}),
 ("pero lo más", "0e58cabe", "vid", {}), ("es para qué", "0b35317b", "vid", {}), ("cuando dos", "46413148", "vid", {"x": .5}), ("y patean", "ea811ff5", "vid", {"ss": 1.35, "x": .5}), ("directo a", "02d4cba6", "vid", {"ss": .5, "to": 1.75}),
 ("se cree", "pelea", "gfx", {}), ("y no solo", "f4746cac", "vid", {"x": 1}), ("al correr", "d974f972", "vid", {"to": 3.4, "x": .6}), ("esa piel se", "2749ce99", "vid", {"ss": .75, "to": 1.6, "x": .4}), ("y le ayudaría", "zancada", "gfx", {}),
 ("pero ojo", "b4bc0e9f", "vid", {}), ("y si lo de", "6a996ac5", "vid", {"zoom": 1.3, "x": .25, "cy": 0}), ("la bolsa cuelga", "6518b65d", "vid", {"x": .7}), ("el sobrepeso", "compara", "gfx", {}),
 ("haz esta", "683c5eae", "vid", {}), ("si notas", "costillas", "gfx", {}), ("consulta con", "91a9ff78", "img", {"x": .45}),
 ("así que", "72a2af49", "img", {}), ("no es un defecto", "c5311f42", "vid", {}), ("es su armadura", "c207e07e", "img", {"glow": 1}),
 ("y tu gato", "b2196ac6", "vid", {}), ("déjame su", "21519f83", "vid", {}), ("y un sí", "3aa25e41", "vid", {"chips": 1}), ("y envíale", "a707f439", "vid", {"to": 2.6}), ("a quien", "194de0d4", "vid", {"ss": 1.2}),
]
assert len({s[1] for s in SEG}) == len(SEG)
IDX = [];
for s in SEG: IDX.append(at(s[0], (IDX[-1] + 1) if IDX else 0))
B = [0] + [round(max(0, WT[i][0] - .07) * FPS) for i in IDX[1:]] + [round(END * FPS)]
EV = {"escudo": {"grasa": "grasa", "escudo": "escudo"}, "bolsa": {"bolsa": "bolsa", "normal": "normal"}, "pelea": {"piel": "piel", "ara": "arañazos", "prot": "protege"},
      "zancada": {"zan": "zancadas"}, "compara": {"red": "redondea", "bar": "barriga", "borra": "borra", "cin": "cintura"}, "costillas": {"buena": "buena", "cuesta": "cuesta"}}
JOBS = [dict(name=s[1], frames=B[k+1]-B[k], dur=(B[k+1]-B[k])/FPS, ev={n: WT[at(w, IDX[k])][0] - B[k]/FPS for n, w in EV[s[1]].items()}, out=f"{TMP}/seg/{s[1]}.mp4") for k, s in enumerate(SEG) if s[2] == "gfx"]
json.dump(JOBS, open(f"{TMP}/jobs.json", "w"))
for k, s in enumerate(SEG): print(k, s[1], s[2], f"{B[k]/FPS:.2f} {(B[k+1]-B[k])/FPS:.2f}s", " ".join(w[2] for w in WT[IDX[k]:(IDX[k+1] if k+1 < len(SEG) else None)]))
GR = "eq=saturation=1.05:contrast=1.03,colorbalance=rm=.03:bm=-.03:rh=.015:bh=-.02"; OUTC = "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1"
def seg(k):
    _, f, kind, o = SEG[k]; n = B[k+1] - B[k]; d = n / FPS; out = f"{TMP}/seg/{f}.mp4"
    if kind == "gfx": return
    p = (glob.glob(f"{TMP}/fotos/{f}.png") or glob.glob(f"{U}/{f}*"))[0]; x, y, Z = o.get("x", .5), o.get("y", .5), o.get("zoom", 1); extra = ""
    zp = lambda a, b: f"scale=2160:3840,zoompan=z='{a}+({b}-{a})*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps={FPS}"
    cw, ch = round(1080 * Z / 2) * 2, round(1920 * Z / 2) * 2; y = o.get("cy", y)
    cov = f"scale={cw}:{ch}:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920:(iw-1080)*{x}:(ih-1920)*{y}" + (",unsharp=5:5:.5" if Z > 1 else "")
    if kind == "vid":
        ss = o.get("ss", 0); L = o.get("to", dur(p)) - ss - .05; sl = max(1, d / L); extra = f"x{sl:.2f}"
        base = f"setpts={sl:.4f}*(PTS-STARTPTS)" + (",minterpolate=fps=30:mi_mode=blend" if sl > 2 else f",fps={FPS}")
        inp = f"-ss {ss} -t {L:.3f} -i '{p}'"; vf = f"{base},{cov},{zp(1.0, 1.05)},{GR},tpad=stop_mode=clone:stop=30"
    else: inp = f"-loop 1 -framerate {FPS} -i '{p}'"; vf = f"{cov},{zp(*((1.0, 1.08) if k % 2 else (1.08, 1.0)))},{GR}"
    fc = f"[0:v]{vf}[b]"; last = "b"
    if o.get("glow"): t0 = WT[at("armadura", IDX[k])][0] - B[k]/FPS - .1; inp += f" -loop 1 -framerate {FPS} -i {TMP}/fotos/glow.png"; fc += f";[1:v]format=rgba,fade=t=in:st={t0:.2f}:d=0.5:alpha=1[g];[b][g]overlay=0:0:shortest=0[c]"; last = "c"
    if o.get("chips"):
        for j, (q, w) in enumerate((("si", "sí"), ("no", "no"))):
            t0 = WT[at(w, IDX[k])][0] - B[k]/FPS - .05; inp += f" -loop 1 -framerate {FPS} -i {TMP}/fotos/{q}.png"
            fc += f";[{j+1}:v]format=rgba,fade=t=in:st={t0:.2f}:d=0.18:alpha=1[g{j}];[{last}][g{j}]overlay=x={(90, 570)[j]}:y='130+30*pow(max(0,1-(t-{t0:.2f})/.3),2)'[c{j}]"; last = f"c{j}"
    q = run(f"ffmpeg -v error -y {inp} -filter_complex \"{fc};[{last}]{OUTC}[v]\" -map \"[v]\" -frames:v {n} -r {FPS} -an -c:v libx264 -preset veryfast -crf 15 -colorspace bt709 -color_primaries bt709 -color_trc bt709 {out}")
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
        ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Sub,,0,0,0,,{' '.join(('{\\c&H00E1FF&}' + WT[i][2] + '{\\c&HFFFFFF&}') if HL[i] else WT[i][2] for i in ix)}")
        if b - a < .4: print("corto", WT[ix[0]][2], round(b - a, 2))
    open(f"{TMP}/subs.ass", "w").write(H + "\n".join(ev) + "\n")
if "--final" in sys.argv or ALL:
    open(f"{TMP}/list.txt", "w").write("".join(f"file 'seg/{s[1]}.mp4'\n" for s in SEG)); OUT = f"{W}/reel_gato_armadura.mp4"
    run(f"ffmpeg -v error -y -f concat -safe 0 -i {TMP}/list.txt -i {VOZ} -filter_complex \"[1:a]aformat=channel_layouts=stereo,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=44100,apad[a];[0:v]ass={TMP}/subs.ass,format=yuv420p,setsar=1[v]\" -map \"[v]\" -map \"[a]\" -t {END:.3f} "
        f"-c:v libx264 -preset fast -crf 19 -r {FPS} -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart {OUT}"); print(OUT, dur(OUT))
