import subprocess, re, os, json, sys

W = os.path.dirname(os.path.abspath(__file__))
U = "/root/.claude/uploads/d5eba29c-e845-53e8-a830-7c82491f7ee7"
VOICE = f"{W}/voz.wav"
MUSIC = f"{W}/silencio.wav" if "--nomusic" in sys.argv else f"{W}/musica.wav"
VOFF = 0.15      # voice offset in the video
TAIL = 2.2       # seconds after the voice ends
FPS = 30

CH = ["¿Tu gato acaba de", "cumplir un año?", "Y no, no tiene", "siete años humanos.", "Tiene quince.",
      "Multiplicar por siete", "es un error.", "Los gatos envejecen", "a toda velocidad", "al principio",
      "y luego pisan el freno.", "Con solo seis meses", "ya tiene unos", "diez años humanos.",
      "Y ahí empieza el lío:", "entra en la pubertad.", "¿Cómo sabes si", "ya ha llegado?",
      "Fíjate en estas señales.", "Si es macho:", "marca con pis", "de olor muy fuerte", "y se pasa el día",
      "intentando escaparse.", "Si es hembra:", "maúlla día y noche,", "se revuelca por el suelo",
      "y levanta la cola.", "Si ves esto,", "toca hablar con", "tu veterinario", "sobre la castración.",
      "Lo habitual es hacerla", "entre los cuatro", "y los seis meses,", "antes del primer celo.",
      "Te ahorras marcajes,", "fugas y", "camadas sorpresa.", "Con dos años", "tendrá veinticuatro.",
      "Después, cuatro", "por cada cumpleaños:", "con cinco, treinta y seis.", "Con diez,", "cincuenta y seis.",
      "Y con veinte…", "¡noventa y seis!", "Con la regla del siete", "serían ciento cuarenta.",
      "Comenta MUESTRA", "y te envío gratis", "una muestra de", "Edad Dorada."]

# ---------- timing from pauses ----------
def run(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True)

EL0 = f"{U}/4f512422-Cumplean_os_gatuno_.mp3"
NEWEND = f"{U}/483b6452-Trozo_cumplean_os_.mp3"
EL = f"{W}/voz_combinada.wav"
if not os.path.exists(EL) or "--voice" in sys.argv:
    run(f"ffmpeg -v error -y -i '{EL0}' -i '{NEWEND}' -filter_complex \"[0:a]atrim=0:72.2,asetpts=PTS-STARTPTS[a];[1:a]asplit[x1][x2];[x1]atrim=13.1:16.69,asetpts=PTS-STARTPTS,afade=t=out:st=3.575:d=0.015,apad=pad_dur=0.04,volume=1.9dB[b];[x2]atrim=10.92:12.05,asetpts=PTS-STARTPTS,afade=t=in:d=0.012,apad=pad_dur=0.25,volume=1.9dB[c];[a][b][c]concat=n=3:v=0:a=1[o]\" -map \"[o]\" -ar 44100 -ac 1 {EL}")
def probe_dur(p): return float(run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 '{p}'").stdout)
def sildet(p, n=-35, d=0.25):
    o = run(f"ffmpeg -i '{p}' -af silencedetect=n={n}dB:d={d} -f null -").stderr
    return list(zip([float(x) for x in re.findall(r"silence_start: ([0-9.]+)", o)],
                    [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", o)]))
dur0 = probe_dur(EL)
P = [(a, b) for a, b in sildet(EL) if b < dur0 - 0.05]
SP = []; t = 0.0
for a, b in P:
    SP.append((t, a)); t = b
SP.append((t, dur0 - 0.0))
tot_sp = sum(b - a for a, b in SP)
def weight(s): return len(re.sub(r"[^\wáéíóúñü]", "", s, flags=re.I)) + 1.5 * s.count(" ")
ws = [weight(c) for c in CH]; W_ALL = sum(ws)
GROUPS = [(0,1),(2,3),(4,4),(5,6),(7,10),(11,13),(14,15),(16,17),(18,18),(19,23),(24,27),(28,31),(32,35),
          (36,38),(39,40),(41,43),(44,45),(46,46),(47,47),(48,49),(50,53)]
def sp2real(x):
    for a, b in SP:
        if x <= b - a: return a + x
        x -= b - a
    return dur0
exp = []; cw = 0
for g in GROUPS[:-1]:
    cw += sum(ws[g[0]:g[1]+1]); exp.append(sp2real(cw / W_ALL * tot_sp))
# DP: pick len(exp) pauses in order, cost = distance - bonus for long pauses
import math
K, M = len(exp), len(P)
INF = 1e9; dp = [[INF]*M for _ in range(K)]; bk = [[-1]*M for _ in range(K)]
cost = lambda k, m: abs((P[m][0]) - exp[k]) - 0.9 * min(P[m][1]-P[m][0], 1.2)
for m in range(M): dp[0][m] = cost(0, m)
for k in range(1, K):
    best = INF; bi = -1
    for m in range(M):
        if m-1 >= 0 and dp[k-1][m-1] < best: best = dp[k-1][m-1]; bi = m-1
        if bi >= 0: dp[k][m] = best + cost(k, m); bk[k][m] = bi
m = min(range(M), key=lambda j: dp[K-1][j]); pick = [0]*K
for k in range(K-1, -1, -1): pick[k] = m; m = bk[k][m]
pick[0] = 0  # 1.1 s pause after "¿...cumplir un año?"
KNOWN_ENDS = [1.86,5.54,6.72,9.58,14.65,18.65,22.29,24.38,26.72,33.04,39.51,44.48,50.06,54.26,58.41,63.92,65.34,
              66.57,68.22,71.73]
pick = [min(range(M), key=lambda m: abs(P[m][0]-e)) for e in KNOWN_ENDS]
BND = set(pick)
SENT0 = []
for k, g in enumerate(GROUPS):
    s = 0.0 if k == 0 else P[pick[k-1]][1]
    e = SP[-1][1] if k == len(GROUPS)-1 else P[pick[k]][0]
    SENT0.append((g, s, e))
# ---- tighten pauses + light tempo so it fits <= ~1:12 ----
newp = [min(b-a, 0.65) if i in BND else min(b-a, 0.32) for i, (a, b) in enumerate(P)]
raw = sum(b-a for a, b in SP) + sum(newp)
TEMPO = 1.0
nst = []; acc = 0.0
for i, (a, b) in enumerate(SP):
    nst.append(acc); acc += (b - a) + (newp[i] if i < len(newp) else 0)
def remap(t):
    for i, (a, b) in enumerate(SP):
        if t <= b or i == len(SP)-1:
            return (nst[i] + max(0.0, min(t, b) - a)) / TEMPO
        if i+1 < len(SP) and t < SP[i+1][0]:
            return (nst[i] + (b - a) + min(t - b, newp[i])) / TEMPO
VOICE = f"{W}/voz_eleven.wav"
if not os.path.exists(VOICE) or "--voice" in sys.argv:
    parts = "".join(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,apad=pad_dur={(newp[i] if i < len(newp) else 0):.3f}[p{i}];" for i, (a, b) in enumerate(SP))
    r = run(f"ffmpeg -v error -y -i '{EL}' -filter_complex \"{parts}{''.join(f'[p{i}]' for i in range(len(SP)))}concat=n={len(SP)}:v=0:a=1,atempo={TEMPO:.4f}[a]\" -map \"[a]\" -ar 44100 {VOICE}")
    if r.returncode: print(r.stderr[-800:])
dur = probe_dur(VOICE)
starts = [0.0]*len(CH)
for (a, b), s, e in SENT0:
    tt = sum(ws[a:b+1]); c = 0
    for i in range(a, b+1):
        to = s + (e - s) * c / tt
        if i > a:
            near = [pb for k, (pa, pb) in enumerate(P) if k not in BND and s < pb < e and abs(pb - to) < 0.7]
            if near: to = min(near, key=lambda x: abs(x - to))
        starts[i] = remap(to); c += ws[i]
SENT = [((a, b), remap(s), remap(e)) for (a, b), s, e in SENT0]
if "--debug" in sys.argv:
    for (g, s, e) in SENT0: print(g, f"{s:.2f}-{e:.2f}", CH[g[0]], "...", CH[g[1]])
    print("TEMPO", TEMPO, "dur", dur)
starts = [s + VOFF for s in starts]
# measured on the waveform (spliced CTA): exact starts of the last subtitles
for _i, _t in {52: 70.45, 53: 71.57}.items(): starts[_i] = _t
END = VOFF + dur + TAIL
ends = starts[1:] + [VOFF + dur]
json.dump({"starts": starts, "end": END}, open(f"{W}/timing_g.json", "w"), indent=1)
for i, c in enumerate(CH): print(f"{i:2d} {starts[i]:6.2f} {c}")
print("END", END)

# ---------- segments ----------
def U_(p): 
    import glob; return glob.glob(f"{U}/{p}*")[0]
# (start_chunk, file, kind, src_start, crop, zoom)
SEG = [
 (0,  "2a9af9e7", "img", 0,   None,                 "in"),
 (2,  "10a715e3", "vid", 2.6, "902:1604:40:0",      "in"),
 (4,  "9296f3f4", "vid", 0.6, None,                 "in"),
 (5,  "curve",    "gfx", 0,   None,                 "in"),
 (11, "1df6f9f7", "vid", 0.0, None,                 "in"),
 (14, "5adc3878", "vid", 0.0, "1206:2358:0:240",    "in"),
 (16, "d5e79270", "vid", 0.0, "1206:2000:0:120",    "in"),
 (19, "fb315862", "fit", 0,   None,                 "in"),
 (22, "b24f1df9", "vid", 0.8, None,                 "in"),
 (24, "46b1fc95", "vid", 0.0, None,                 "in"),
 (26, "0900c67a", "vid", 2.0, "1206:2142:0:240",    "out"),
 (28, "b32b952b", "vid", 0.0, None,                 "in"),
 (32, "timeline", "gfx", 0,   None,                 "in"),
 (36, "c4627023", "vid", 0.0, None,                 "in"),
 (39, "ladder",   "gfx", 0,   None,                 "in"),
 (46, "f44a32c0", "img", 0,   None,                 "slowin"),
 (48, "fee1e1e6", "img", 0,   None,                 "in"),
 (50, "33f51ac5", "fit", 0,   None,                 "slowin"),
]
os.makedirs(f"{W}/seg_g", exist_ok=True)
import graficos as GF

def zexpr(kind, n):
    if kind == "punch": return f"if(lt(on,7),1.22-0.03*on,1.01+0.0012*(on-7))"
    if kind == "out":   return f"1.14-0.14*on/{n}"
    if kind == "slowin":return f"1.0+0.15*on/{n}"
    if kind == "gentle":return f"1.0+0.05*on/{n}"
    return f"1.0+0.12*on/{n}"

def srcdur(p):
    return float(run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 '{p}'").stdout)

if "--segs" in sys.argv or "--all" in sys.argv:
    for k, (c, f, kind, ss, crop, zm) in enumerate(SEG):
        t0 = 0.0 if k == 0 else starts[c]
        t1 = starts[SEG[k+1][0]] if k+1 < len(SEG) else END
        d = t1 - t0; n = int(round(d * FPS))
        if kind == "gfx":
            rel = lambda c_: starts[c_] - t0
            EVS = {"curve": {"x7": 0.0, "err": rel(6), "curve": rel(7), "brake": rel(10)},
                   "timeline": {"band": rel(33), "celo": rel(35)},
                   "ladder": {"r2": rel(40), "plus4": rel(41), "r5": rel(43), "r10": rel(44)}}
            rc = GF.render(f, d, EVS[f], f"{W}/seg_g/s{k:02d}.mp4")
            print(k, f, f"{d:.2f}s", "OK" if rc == 0 else "FAIL"); continue
        p = U_(f)
        cov = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"
        zp = f"zoompan=z='{zexpr(zm,n)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps={FPS}"
        grade = "eq=saturation=1.12:contrast=1.03:brightness=0.01"
        if kind == "vid":
            sd = srcdur(p) - ss
            lim = {("bd4c5ce8", 0.0): 1.7}.get((f, ss))
            if lim: sd = lim
            slow = max(1.0, d / max(sd - 0.05, 0.1))
            pre = (f"crop={crop}," if crop else "") + f"setpts={slow:.4f}*(PTS-STARTPTS),fps={FPS},{cov}"
            inp = f"-ss {ss} " + (f"-t {lim} " if lim else "") + f"-i '{p}'"
            vf = f"{pre},{zp},{grade},setsar=1"
        elif kind == "img":
            inp = f"-loop 1 -framerate {FPS} -i '{p}'"
            vf = f"{cov},{zp},{grade},setsar=1"
        else:  # fit on blurred background
            inp = f"-loop 1 -framerate {FPS} -i '{p}'"
            vf = (f"crop={crop}," if crop else "") + (f"split[a][b];[a]{cov},boxblur=30:3,eq=brightness=-0.05[bg];" +
                  (f"[b]scale=820:-2[fg];[bg][fg]overlay=(W-w)/2:400," if (f=="33f51ac5" and not crop) else f"[b]scale=900:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2-60,")+f"{zp},{grade},setsar=1")
        cmd = (f"ffmpeg -v error -y {inp} -filter_complex \"[0:v]{vf}[v]\" -map \"[v]\" -frames:v {n} "
               f"-an -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p {W}/seg_g/s{k:02d}.mp4")
        r = run(cmd)
        print(k, f, f"{d:.2f}s", "OK" if r.returncode == 0 else r.stderr[-400:])
    with open(f"{W}/seg_g/list.txt", "w") as fh:
        for k in range(len(SEG)): fh.write(f"file 's{k:02d}.mp4'\n")

# ---------- subtitles + overlays (ASS) ----------
def ts(t):
    h=int(t//3600); m=int(t%3600//60); s=t%60
    return f"{h}:{m:02d}:{s:05.2f}"
RED="&H3C3CFF&"; GRN="&H6BE05A&"; YEL="&H2ED6FF&"; PINK="&HB46EFF&"
G = lambda ch, col: "{\\fnDejaVu Sans\\b1\\c"+col+"}"+ch+"{\\r}"
POP = "{\\fscx35\\fscy35\\t(0,130,\\fscx112\\fscy112)\\t(130,230,\\fscx100\\fscy100)}"
OV = [  # (from chunk, to chunk or None=end, text, style)
 (2, 4,  "7 AÑOS "+G("✗",RED), "Big"),
 (4, 5,  "¡15! "+G("✓",GRN), "Huge"),
 (5, 7,  "×7 = "+G("✗",RED), "Big"),
 (11,14, "6 meses = 10 años", "Mid"),
 (14,16, G("⚠",YEL)+" PUBERTAD", "Big"),
 (16,19, "SEÑALES", "Big"),
 (19,24, "MACHO\\N{\\fs62}marca con pis · se escapa", "Big"),
 (24,28, "HEMBRA\\N{\\fs62}maúlla · se revuelca · cola", "Big"),
 (32,36, G("✓",GRN)+" 4-6 MESES\\N{\\fs56}consulta a tu veterinario", "Big"),
 (40,41, "24", "Huge"),
 (43,44, "36", "Huge"),
 (45,46, "56", "Huge"),
 (47,48, "96 "+G("♥",PINK), "Huge"),
 (49,50, "140 "+G("✗",RED), "Huge"),
 (50,55, "GUÁRDALO · COMPÁRTELO", "Mid"),
 (55,None,"SÍGUENOS  "+G("+",YEL)+"\\N{\\fs54}Link en bio", "Top"),
]
OV = [(50, None, "Comenta {\\c&H00E1FF&}MUESTRA{\\c&HFFFFFF&} "+G("↓",YEL)+"\\N{\\fs58}y recibe GRATIS una muestra\\N{\\fs58}del eBook Edad Dorada", "Top")]

YEL_HL = "{\\c&H00E1FF&}"
HL = {1:["un año"],3:["siete años"],4:["quince"],5:["por siete"],6:["error"],8:["toda velocidad"],10:["pisan el freno"],
      11:["seis meses"],13:["diez años"],15:["pubertad"],18:["señales"],19:["macho"],20:["marca con pis"],21:["muy fuerte"],23:["escaparse"],
      24:["hembra"],25:["maúlla"],26:["se revuelca"],27:["levanta la cola"],30:["veterinario"],31:["castración"],
      33:["cuatro"],34:["seis meses"],35:["primer celo"],36:["marcajes"],37:["fugas"],38:["camadas sorpresa"],39:["dos años"],
      40:["veinticuatro"],43:["cinco","treinta y seis"],44:["diez"],45:["cincuenta y seis"],46:["veinte"],47:["noventa y seis"],
      48:["regla del siete"],49:["ciento cuarenta"],50:["MUESTRA"],51:["gratis"],53:["Edad Dorada"]}
def hl(c, i):
    for w in HL.get(i, []):
        c = c.replace(w, YEL_HL + w + "{\\c&HFFFFFF&}", 1)
    return c
if "--ass" in sys.argv or "--all" in sys.argv:
    hdr = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Inter ExtraBold,88,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,5.5,3,2,50,50,420,1
Style: SubDark,Inter ExtraBold,88,&H001F2A3A,&H001F2A3A,&H00E8F4FB,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,2,50,50,420,1
Style: Big,Inter Black,112,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,6,4,8,50,50,330,1
Style: Mid,Inter Black,88,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,5,4,8,50,50,340,1
Style: Huge,Inter Black,230,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,9,5,8,50,50,300,1
Style: Top,Inter Black,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,-1,0,0,0,100,100,0,0,1,5,3,8,50,50,110,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    sent_end = {}
    for (a,b),s_,e_ in SENT: sent_end[b] = e_ + VOFF
    ev = []
    for i,c in enumerate(CH):
        t0 = starts[i]
        t1 = starts[i+1] if i+1 < len(CH) else VOFF + dur + 0.3
        if i in sent_end: t1 = min(t1, sent_end[i] + 0.25) if i+1 < len(CH) else t1
        GFXCH = set(range(5, 11)) | set(range(32, 36)) | set(range(39, 46))
        if i in GFXCH:
            ev.append(f"Dialogue: 1,{ts(t0)},{ts(t1)},SubDark,,0,0,0,,{hl(c, i).replace('&H00E1FF&', '&H1E8FC8&').replace('&HFFFFFF&', '&H1F2A3A&')}")
        else:
            ev.append(f"Dialogue: 1,{ts(t0)},{ts(t1)},Sub,,0,0,0,,{hl(c, i)}")
    for a,b,txt,sty in OV:
        t0 = starts[a]; t1 = starts[b] if b is not None else END
        ev.append(f"Dialogue: 2,{ts(t0)},{ts(t1)},{sty},,0,0,0,,{POP}{txt}")
    open(f"{W}/subs_g.ass","w").write(hdr + "\n".join(ev) + "\n")
    json.dump([starts[a] for a,_,_,_ in OV], open(f"{W}/pops_g.json","w"))
    print("ASS ok", len(ev))

# ---------- audio + final ----------
OUTNAME = "reel_graficos_sin_musica.mp4" if "--nomusic" in sys.argv else "reel_graficos.mp4"
if "--final" in sys.argv or "--all" in sys.argv:
    pops = json.load(open(f"{W}/pops_g.json"))
    # synthesize pop sfx
    run(f"ffmpeg -v error -y -f lavfi -i \"sine=f=880:d=0.12\" -af \"asetrate=44100*1.0,afade=t=out:st=0:d=0.12,volume=0.5\" -ar 44100 -ac 2 {W}/pop.wav")
    n = len(pops)
    ins = f"-i {W}/seg_g/v.mp4 -i {VOICE} -stream_loop -1 -i '{MUSIC}' " + " ".join([f"-i {W}/pop.wav"]*n)
    pf = "".join([f"[{3+k}:a]adelay={int(t*1000)}|{int(t*1000)},volume=0.35[p{k}];" for k,t in enumerate(pops)])
    fc = (f"[1:a]aresample=44100,aformat=channel_layouts=stereo,loudnorm=I=-15:TP=-1.5:LRA=11,adelay={int(VOFF*1000)}|{int(VOFF*1000)},apad[vo];"
          f"[vo]asplit[vo1][vo2];"
          f"[2:a]aresample=44100,aformat=channel_layouts=stereo,volume=-1dB,atrim=0:{END:.2f},afade=t=in:d=0.3,afade=t=out:st={END-1.4:.2f}:d=1.4[mu];"
          f"[mu][vo2]sidechaincompress=threshold=0.1:ratio=1.8:attack=40:release=400:makeup=1[duck];"
          + pf +
          f"[vo1][duck]" + "".join(f"[p{k}]" for k in range(n)) +
          f"amix=inputs={2+n}:normalize=0:duration=longest,atrim=0:{END:.2f},alimiter=limit=0.95[a];"
          f"[0:v]ass={W}/subs_g.ass[v]")
    cmd = (f"ffmpeg -v error -y {ins} -filter_complex \"{fc}\" -map \"[v]\" -map \"[a]\" -t {END:.2f} "
           f"-c:v libx264 -preset medium -crf 19 -pix_fmt yuv420p -r {FPS} -c:a aac -b:a 192k -movflags +faststart {W}/{OUTNAME}")
    r = run(cmd); print("final", r.returncode, r.stderr[-1500:])
