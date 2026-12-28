"""Logo sobre los últimos segundos (reel_..._logo.mp4) y alternativa con cierre a pantalla completa (..._cierre.mp4)."""
import glob, subprocess, sys, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageOps, ImageFilter
O = sys.argv[1]; im = Image.open(glob.glob("/root/.claude/uploads/*/0f8cc56b*")[0]).convert("RGB").crop((0, 0, 1160, 1319))
g = np.array(im.convert("L").filter(ImageFilter.GaussianBlur(1.6))).astype(float); a = np.clip((185 - g) / 55, 0, 1); a[:285] = 0; a[1035:] = 0; a[:, :80] = 0; a[:, 1010:] = 0
A = Image.fromarray((a * 255).astype("uint8")).crop((80, 285, 1010, 1035)); w = 400; h = round(A.height * w / A.width); A = A.resize((w, h), Image.LANCZOS)
X, Y = 48, 96; L = Image.new("L", (1080, 1920), 0); L.paste(A, (X, Y)); sh = L.filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(255, int(v * 1.3)))
c = Image.new("RGBA", L.size, (20, 10, 5, 0)); c.putalpha(sh); f = Image.new("RGBA", L.size, (253, 243, 226, 0)); f.putalpha(L); Image.alpha_composite(c, f).save(f"{O}/logo_marca.png")
p = im.crop((0, 0, 1090, 1319)).resize((1080, 1307), Image.LANCZOS); y = (1920 - 1307) // 2 - 20; e = Image.new("RGB", (1080, 1920))   # logo centrado
up = ImageOps.flip(p.crop((0, 0, 1080, 290))); dn = ImageOps.flip(p.crop((0, 1055, 1080, 1307)))      # solo papel, sin logo
e.paste(ImageOps.flip(up), (0, y - 580)); e.paste(up, (0, y - 290)); e.paste(dn, (0, y + 1307)); e.paste(ImageOps.flip(dn), (0, y + 1307 + 252)); e.paste(p, (0, y))
e.save(f"{O}/logo_cierre.png")
C = "-c:v libx264 -preset veryfast -crf 18 -r 30 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart"; V = "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1"; T = 97.55; S = "reel_gato_armadura.mp4"
jobs = [f'ffmpeg -v error -y -i {S} -loop 1 -framerate 30 -t 100 -i {O}/logo_marca.png -filter_complex "[1:v]format=rgba,fade=t=in:st={T}:d=0.45:alpha=1[l];[0:v][l]overlay=0:0:enable=\'gte(t,{T})\',format=yuv420p[v]" -map "[v]" -map 0:a -c:a copy -t 100 {C.replace("-c:a aac -b:a 192k", "")} reel_gato_armadura_logo.mp4',
 f'ffmpeg -v error -y -i {S} -loop 1 -framerate 30 -t 2.4 -i {O}/logo_cierre.png -filter_complex "[1:v]scale=2160:3840,zoompan=z=\'1+0.03*on/72\':x=\'iw/2-iw/zoom/2\':y=\'ih/2-ih/zoom/2\':d=1:s=1080x1920:fps=30,{V},settb=1/30[c];[0:v]settb=1/30,setsar=1[u];[u][c]xfade=transition=fade:duration=0.35:offset=99.65[v];[0:a]apad[a]" -map "[v]" -map "[a]" -t 102 {C} reel_gato_armadura_cierre.mp4']
sel = [j for j, n in zip(jobs, ("marca", "cierre")) if len(sys.argv) < 3 or n in sys.argv[2:]]
list(ThreadPoolExecutor(2).map(lambda j: subprocess.run(j, shell=True, check=True), sel))
