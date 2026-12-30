"""Montaje del reel 'No te está mordiendo' (Tremdora). Solo voz, sin música, a velocidad natural.
Uso: python3 montar.py --all | --voz --segs [--only 1,2] --ass --final   (antes: node render.js build/jobs.json)"""
import subprocess, json, os, re, sys, glob
from concurrent.futures import ThreadPoolExecutor
W = os.path.dirname(os.path.abspath(__file__)); U = glob.glob("/root/.claude/uploads/*")[0]
TMP = os.environ.get("BUILD", "/tmp/claude-0/s/227736959794/scratchpad/build"); os.makedirs(f"{TMP}/seg", exist_ok=True)
SRC = glob.glob(f"{U}/d5fab0ec*")[0]; FPS = 30; TAIL = .3; BIG, SMALL = .62, .3; ALL = "--all" in sys.argv
def run(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True)
    if r.returncode or r.stderr.strip(): print(r.stderr[-1200:])
    return r
def dur(p): return float(run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 '{p}'").stdout)
DUR0 = dur(SRC); SILS = [tuple(map(float, l.split())) for l in open(f"{W}/silencios.txt")]
KEEP = []; t = 0.0
for a, b in SILS:
    k = min(.95 if 88 < a < 88.6 else BIG if b - a >= .5 else SMALL if b - a > .32 else 9, b - a)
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
VDUR = remap(DUR0); END = round((VDUR + TAIL) * FPS) / FPS; VOZ = f"{TMP}/voz.wav"; print(f"voz {VDUR:.2f}s vídeo {END:.2f}s")
if "--voz" in sys.argv or ALL:
    Pp = "".join(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={b-a-.008:.3f}:d=0.008[p{i}];" for i, (a, b) in enumerate(KEEP))
    run(f"ffmpeg -v error -y -i '{SRC}' -filter_complex \"{Pp}{''.join(f'[p{i}]' for i in range(len(KEEP)))}concat=n={len(KEEP)}:v=0:a=1[a]\" -map \"[a]\" -ar 44100 -ac 1 {VOZ}")
RAW = json.load(open(f"{W}/palabras.json"))
def snap(a, b):
    for s, e in SILS:
        if s - .25 <= a < e and b > e - .02: return e
    return a
WT = [[remap(snap(a, b)), remap(b), w] for a, b, w in RAW]
TXT = """Esto que te hace / tu perro / no es morder. / Es un mensaje. / Y cuando / lo entiendas, / no volverás / a apartar / la mano igual. /
Se llama cobbing: / mordisquea / con los dientes / de delante, / como si se comiera / una mazorca. / Pero lo más tierno / es de dónde viene. /
De cachorro, / su mamá / lo aseaba así, / a mordisquitos. / Después él lo repitió / con sus hermanos. / Y si apretaba de más, / el otro chillaba / y se acababa / el juego. /
¿Y sabes qué hace / hoy con esa lección? / La usa contigo. / Su mandíbula / puede romper / un hueso, / y en tu piel / apenas la cierra. / Además, / sabes un poquito / a sal, / y eso le encanta. /
Pero cuidado: / no todos / los mordisquitos / son cariño. / Si está rígido / o gruñe, / para / y dale espacio. / Y si juega / y aprieta de más, / un consejo: / no quites la mano / de golpe. /
Déjala quieta, / para el juego / unos segundos / y ofrécele / un juguete. / Ahora, / si está relajado / y mueve la cola / suavecito, / te está cuidando / como a uno / de los suyos. /
Igual que su mamá / lo cuidó a él. / Y si ese perro / que tanto te quiere / lo pasa mal / cuando te vas, / comenta MUESTRA / y te envío una / muestra gratis / de mi eBook / Hogar en Calma. /
Para ayudarlo / a quedarse tranquilo / en casa. / Y envíaselo / a quien siempre dice: / «¡Ay, que me muerde!»"""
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
for ph in ["mensaje", "cobbing", "mazorca", "más tierno", "su mamá", "hermanos", "chillaba", "hoy", "hueso", "apenas la cierra", "a sal", "cuidado", "rígido", "gruñe", "espacio", "un consejo", "de golpe", "déjala quieta", "unos segundos", "un juguete", "relajado", "la cola", "los suyos", "lo pasa mal", "comenta muestra", "gratis", "hogar en calma", "tranquilo", "envíaselo"]:
    k = [norm(x) for x in ph.split()]
    for i in range(len(NW)):
        if NW[i:i + len(k)] == k: HL[i:i + len(k)] = [True] * len(k)
# (frase en la que entra, archivo, tipo, opciones)
SEG = [
 ("esto que", "5b89e501", "vid", {"to": 1.62, "hook": 1}), ("es un mensaje", "9aaf7466", "vid", {}),
 ("y cuando lo", "c669561b", "vid", {"x": .5}), ("no volverás", "5503d4b7", "vid", {"y": .9}),
 ("se llama", "mazorca", "gfx", {}), ("pero lo más", "aaaf2bc4", "vid", {"z": (1.0, 1.1)}),
 ("de cachorro", "263ced1b", "vid", {"to": 2.35, "x": .35}), ("después él", "hermanos", "gfx", {}),
 ("y sabes qué", "65a4a8bc", "img", {"x": .55}), ("hoy con", "7501d255", "vid", {"x": .72, "fade": 1}),
 ("la usa", "c89aa2fa", "img", {"x": .9}), ("su mandíbula", "fuerza", "gfx", {}), ("además sabes", "84c8f7a8", "vid", {"to": 1.0}), ("y eso le", "c3f29482", "vid", {}),
 ("pero cuidado", "44b2fb76", "img", {"x": .45}), ("no todos", "438b5774", "vid", {"ss": 1.0, "to": 2.2, "x": .2, "pre": "crop=1206:2142:0:240,"}), ("los mordisquitos son", "1fef43e4", "vid", {"ss": .8, "x": .55}),
 ("si está rígido", "efd5cafd", "vid", {"y": 1}), ("para y dale", "espacio", "gfx", {}), ("y si juega", "d1c07683", "vid", {}), ("un consejo", "c0e0784b", "vid", {"x": .2}),
 ("déjala", "pasos", "gfx", {}), ("un juguete", "64d6da0f", "vid", {"ss": .75, "to": 2.1}),
 ("ahora", "fd7dae4a", "vid", {}), ("y mueve", "af0c9d24", "vid", {"to": 2.3}), ("te está cuidando", "9aa1d145", "vid", {"x": 1}), ("igual que", "corazon", "gfx", {}),
 ("y si ese", "a5b37cf8", "vid", {"x": .3}), ("que tanto", "469f6c8e", "vid", {"x": .5}), ("lo pasa mal", "5acdb437", "img", {"crop": "640:1138:200:290", "z": (1.0, 1.1)}),
 ("comenta", "muestra", "gfx", {}), ("para ayudarlo", "3e35ffea", "vid", {}), ("y envíaselo", "81d78507", "vid", {}), ("ay que", "3d9eae7e", "img", {"x": .42, "z": (1.0, 1.09)}),
]
assert len({s[1] for s in SEG}) == len(SEG)
IDX = []
for s in SEG: IDX.append(at(s[0], (IDX[-1] + 1) if IDX else 0))
B = [0] + [round(max(0, WT[i][0] - .08) * FPS) for i in IDX[1:]] + [round(END * FPS)]
EV = {"mazorca": {k: k for k in ("cobbing", "mordisquea", "dientes", "mazorca")}, "hermanos": {k: k for k in ("apretaba", "chillaba", "acababa")}, "fuerza": {k: k for k in ("romper", "hueso", "piel", "apenas", "cierra")},
      "espacio": {"dale": "dale"}, "pasos": {"dejala": "déjala", "para": "para", "ofrecele": "unos"}, "corazon": {"igual": "igual", "mama": "mamá", "cuido": "cuidó"}, "muestra": {"muestra": "muestra", "envio": "envío", "gratis": "gratis", "hogar": "hogar"}}
JOBS = [dict(name=s[1], frames=B[k+1]-B[k], dur=(B[k+1]-B[k])/FPS, ev={n: WT[at(w, IDX[k])][0] - B[k]/FPS for n, w in EV[s[1]].items()}, out=f"{TMP}/seg/{s[1]}.mp4") for k, s in enumerate(SEG) if s[2] == "gfx"]
for j in JOBS:
    if j["name"] == "pasos": j["ev"]["ofrecele"] = WT[at("y ofrécele")][0] - .25 - (WT[at("déjala")][0] - .08)
json.dump(JOBS, open(f"{TMP}/jobs.json", "w"))
for k, s in enumerate(SEG): print(k, s[1], s[2], f"{B[k]/FPS:.2f} {(B[k+1]-B[k])/FPS:.2f}s", " ".join(w[2] for w in WT[IDX[k]:(IDX[k+1] if k+1 < len(SEG) else None)]))
GR = "eq=saturation=1.05:contrast=1.03,colorbalance=rm=.02:bm=-.02"; OUTC = "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1"
def piece(xs, ys):      # interpolación lineal como expresión de ffmpeg
    e = str(ys[-1])
    for i in range(len(xs) - 2, -1, -1): e = f"if(lt(t,{xs[i+1]}),{ys[i]}+({ys[i+1]}-{ys[i]})*(t-{xs[i]})/{xs[i+1]-xs[i]:.3f},{e})"
    return e
def seg(k):
    _, f, kind, o = SEG[k]; n = B[k+1] - B[k]; d = n / FPS; out = f"{TMP}/seg/{f}.mp4"
    if kind == "gfx": return
    p = glob.glob(f"{U}/{f}*")[0]; x, y = o.get("x", .5), o.get("y", .5); extra = ""
    zp = lambda a, b: f"scale=2160:3840,zoompan=z='{a}+({b}-{a})*on/{n}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps={FPS}"
    cov = f"scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920:(iw-1080)*{x}:(ih-1920)*{y}"
    if kind == "vid":
        ss = o.get("ss", 0); L = min(o.get("to", 99), dur(p) - .05) - ss; sl = max(1, d / L); extra = f"x{sl:.2f}"
        base = f"setpts={sl:.4f}*(PTS-STARTPTS)" + (",minterpolate=fps=30:mi_mode=blend" if sl > 2.05 else f",fps={FPS}")
        pre = o.get("pre", "crop=iw-24:ih-60:12:30,")
        inp = f"-ss {ss} -t {L:.3f} -i '{p}'"
        if o.get("hook"):   # encuadre que sigue al cachorro; el mando que sujeta la mano queda desenfocado bajo los subtítulos
            q = 2086 / 728; ts_ = [0, .25, .5, .75, 1.0, 1.25, 1.5]
            top = [round(v * q) for v in (62, 52, 6, 30, 50, 50, 55)]; lef = [round(v * q) for v in (22, 22, 0, 18, 10, 25, 0)]
            fc0 = f"[0:v]setpts=PTS-STARTPTS,crop=1030:1831:'{piece(ts_, lef)}':'{piece(ts_, top)}',{base},scale=1080:1920:flags=lanczos,split[u][v];[v]gblur=sigma=34,eq=brightness=-.07[vb];[1:v]format=gray,scale=1080:1920[mk];[vb][mk]alphamerge[vm];[u][vm]overlay=shortest=1,{zp(1.0, 1.03)},{GR},tpad=stop_mode=clone:stop=30[b]"
            from PIL import Image
            m = Image.new("L", (1, 1920)); [m.putpixel((0, i), int(255 * min(1, max(0, (i - 1135) / 75)))) for i in range(1920)]; m.resize((1080, 1920)).save(f"{TMP}/mk.png")
            inp += f" -loop 1 -framerate 30 -i {TMP}/mk.png"; fc = fc0
        else: fc = f"[0:v]{base},{pre}{cov},{zp(*o.get('z', (1.0, 1.05)))},{GR},tpad=stop_mode=clone:stop=30[b]"
    else: inp = f"-loop 1 -framerate {FPS} -i '{p}'"; fc = f"[0:v]crop={o.get('crop', 'iw*.94:ih*.94')},{cov},unsharp=5:5:.4,{zp(*o.get('z', (1.0, 1.09) if k % 2 else (1.09, 1.0)))},{GR}[b]"
    last = "b"
    if o.get("fade"):       # fundido cachorro -> adulto
        prev = f"{TMP}/seg/{SEG[k-1][1]}.mp4"; run(f"ffmpeg -v error -y -sseof -0.05 -i {prev} -update 1 -frames:v 1 {TMP}/prev.png")
        i = inp.count(" -i ") ; inp += f" -loop 1 -framerate {FPS} -i {TMP}/prev.png"; fc += f";[{i}:v]scale=1080:1920,format=rgba,fade=t=out:st=0:d=0.55:alpha=1[pv];[b][pv]overlay=0:0:shortest=0[c]"; last = "c"
    q = run(f"ffmpeg -v error -y {inp} -filter_complex \"{fc};[{last}]{OUTC}[v]\" -map \"[v]\" -frames:v {n} -r {FPS} -an -c:v libx264 -preset veryfast -crf 15 -colorspace bt709 -color_primaries bt709 -color_trc bt709 {out}")
    print(k, f, f"{d:.2f}", extra, "OK" if not q.returncode else "FAIL")
if "--segs" in sys.argv or ALL:
    ks = [int(v) for v in sys.argv[sys.argv.index("--only") + 1].split(",")] if "--only" in sys.argv else range(len(SEG))
    with ThreadPoolExecutor(3) as ex: list(ex.map(seg, [k for k in ks if not SEG[k][3].get("fade")]))
    for k in ks:
        if SEG[k][3].get("fade"): seg(k)
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
if "--ass" in sys.argv or ALL:
    Hh = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Inter ExtraBold,86,&H00FFFFFF,&H00FFFFFF,&H00100A06,&H96000000,-1,0,0,0,100,100,0,0,1,5.5,3,2,80,80,372,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    for c, ix in enumerate(CH):
        a = WT[ix[0]][0]; b = END if c + 1 == len(CH) else min(WT[CH[c+1][0]][0], WT[ix[-1]][1] + .5)
        ev.append(f"Dialogue: 1,{ts(a)},{ts(b)},Sub,,0,0,0,,{' '.join(('{\\c&H00E1FF&}' + WT[i][2] + '{\\c&HFFFFFF&}') if HL[i] else WT[i][2] for i in ix)}")
        if b - a < .4: print("corto", WT[ix[0]][2], round(b - a, 2))
    open(f"{TMP}/subs.ass", "w").write(Hh + "\n".join(ev) + "\n")
if "--final" in sys.argv or ALL:
    open(f"{TMP}/list.txt", "w").write("".join(f"file 'seg/{s[1]}.mp4'\n" for s in SEG)); OUT = f"{W}/reel_no_te_esta_mordiendo.mp4"
    run(f"ffmpeg -v error -y -f concat -safe 0 -i {TMP}/list.txt -i {VOZ} -filter_complex \"[1:a]aformat=channel_layouts=stereo,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=44100,apad[a];[0:v]ass={TMP}/subs.ass,format=yuv420p,setsar=1[v]\" -map \"[v]\" -map \"[a]\" -t {END:.3f} "
        f"-c:v libx264 -preset veryfast -crf 19 -r {FPS} -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart {OUT}"); print(OUT, dur(OUT))
