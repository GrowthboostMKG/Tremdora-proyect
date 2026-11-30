"""Genera los 4 anuncios (post 1080x1350) de la Colección Código como HTML listos para capturar."""
import math, os, random

OUT = os.path.dirname(os.path.abspath(__file__))

# ---------- Gráficos de portada (mismos que en los eBooks) ----------

def neural_svg(seed=7):
    rnd = random.Random(seed)
    W, H = 432, 648
    pts = [(rnd.uniform(-10, W + 10), rnd.uniform(-10, H * 0.78)) for _ in range(70)]
    out = ['<svg viewBox="0 0 432 648" xmlns="http://www.w3.org/2000/svg" class="art">',
           '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#6a2c8a"/><stop offset="1" stop-color="#d1306f"/></linearGradient></defs>']
    for a in range(len(pts)):
        for b in range(a + 1, len(pts)):
            (x1, y1), (x2, y2) = pts[a], pts[b]
            d = math.hypot(x1 - x2, y1 - y2)
            if d < 78:
                out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="url(#g)" stroke-width="1" opacity="{0.55 * (1 - d / 78) + 0.08:.2f}"/>')
    for x, y in pts:
        r = rnd.choice([2, 2.5, 3, 4, 6])
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{"#d1306f" if r >= 4 else "#6a2c8a"}" opacity="0.9"/>')
        if r == 6:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="12" fill="none" stroke="#d1306f" stroke-width="1" opacity="0.5"/>')
    out.append('</svg>')
    return "".join(out)


def lattice_svg():
    W, H, cx, cy, step = 432, 648, 216, 250, 24
    out = ['<svg viewBox="0 0 432 648" xmlns="http://www.w3.org/2000/svg" class="art">',
           '<defs><radialGradient id="glow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#3fd0c4" stop-opacity="0.55"/><stop offset="1" stop-color="#3fd0c4" stop-opacity="0"/></radialGradient></defs>']
    rows = int(H / (step * 0.866)) + 2
    pts = {}
    for r in range(rows):
        for c in range(-1, int(W / step) + 2):
            x = c * step + (step / 2 if r % 2 else 0)
            y = r * step * 0.866
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy) + 1e-6
            pull = 26 * math.exp(-(d / 120) ** 2)
            pts[(r, c)] = (x - dx / d * pull, y - dy / d * pull)
    for (r, c), (x, y) in pts.items():
        for n in [(r, c + 1), (r + 1, c + (r % 2)), (r + 1, c - 1 + (r % 2))]:
            if n in pts:
                x2, y2 = pts[n]
                d = math.hypot((x + x2) / 2 - cx, (y + y2) / 2 - cy)
                out.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#3fd0c4" stroke-width="0.6" opacity="{max(0.07, 0.42 * math.exp(-(d / 210) ** 2)):.2f}"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="110" fill="url(#glow)"/>')
    for k, rr in enumerate([18, 36, 58, 84, 114, 148]):
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="none" stroke="{"#e2a1a8" if k % 2 else "#3fd0c4"}" stroke-width="{1.2 if k < 3 else 0.8}" opacity="{0.85 - k * 0.11:.2f}"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="6" fill="#f6f3ee"/></svg>')
    return "".join(out)


def mandala_svg():
    cx, cy = 216, 262
    ivory, rose, soft = "#f1c4b8", "#c47f74", "#e9b9ae"
    out = ['<svg viewBox="0 0 432 648" xmlns="http://www.w3.org/2000/svg" class="art">']
    for r, col, w, op in [(178, soft, .6, .35), (150, ivory, .9, .7), (118, rose, .8, .8), (86, ivory, .9, .8), (52, rose, 1, .9), (22, ivory, 1.2, .95)]:
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-width="{w}" opacity="{op}"/>')
    for k in range(16):
        a = 2 * math.pi * k / 16
        a1, a2 = a - math.pi / 16, a + math.pi / 16
        p0 = (cx + 86 * math.cos(a1), cy + 86 * math.sin(a1))
        p1 = (cx + 150 * math.cos(a), cy + 150 * math.sin(a))
        p2 = (cx + 86 * math.cos(a2), cy + 86 * math.sin(a2))
        c1 = (cx + 132 * math.cos(a1 - .05), cy + 132 * math.sin(a1 - .05))
        c2 = (cx + 132 * math.cos(a2 + .05), cy + 132 * math.sin(a2 + .05))
        out.append(f'<path d="M{p0[0]:.1f},{p0[1]:.1f} Q{c1[0]:.1f},{c1[1]:.1f} {p1[0]:.1f},{p1[1]:.1f} Q{c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}" fill="none" stroke="{ivory}" stroke-width=".8" opacity=".75"/>')
    s2 = 118 / math.sqrt(2)
    for rot in ("", f' transform="rotate(45 {cx} {cy})"'):
        out.append(f'<rect x="{cx - s2:.1f}" y="{cy - s2:.1f}" width="{2 * s2:.1f}" height="{2 * s2:.1f}" fill="none" stroke="{rose}" stroke-width=".9" opacity=".8"{rot}/>')
    out.append(f'<line x1="{cx - 52}" y1="{cy}" x2="{cx + 52}" y2="{cy}" stroke="{ivory}" stroke-width=".9" opacity=".85"/>')
    out.append(f'<line x1="{cx}" y1="{cy - 52}" x2="{cx}" y2="{cy + 52}" stroke="{ivory}" stroke-width=".9" opacity=".85"/>')
    for k in range(32):
        a = 2 * math.pi * k / 32
        out.append(f'<circle cx="{cx + 164 * math.cos(a):.1f}" cy="{cy + 164 * math.sin(a):.1f}" r="{1.8 if k % 2 else 3}" fill="{ivory}" opacity=".7"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="7" fill="{ivory}"/></svg>')
    return "".join(out)


def steps_html():
    return '<div class="steps"><i></i><i></i><i></i><i></i><i></i></div><div class="arrow"></div>'

# ---------- Datos de cada anuncio ----------

PRECIO = "14,90 €"          # precio de lanzamiento (cámbialo aquí)
PRECIO_DESPUES = "29 €"     # precio tras el lanzamiento (cámbialo aquí)

ADS = [
  dict(slug="1-alto-rendimiento", fonts="Playfair+Display:ital,wght@0,700;0,800;1,700&family=Source+Sans+3:wght@400;600;700;800",
       bg="#173a2d", ink="#ffffff", sub="#cfe1d7", accent="#e8603c", accent_ink="#ffffff", panel="rgba(255,255,255,.07)",
       display="'Playfair Display',Georgia,serif", body="'Source Sans 3',Arial,sans-serif",
       kicker="Para quien sabe lo que tiene que hacer… pero no lo hace",
       hook='Deja de postergar <em>la vida que quieres</em>',
       bullets=["Cómete tu «sapo» cada mañana y termina lo importante",
                "Metas claras en 12 pasos y un plan de 90 días",
                "+60 ejercicios prácticos que puedes hacer hoy"],
       specs="eBook PDF · 143 páginas · Acceso inmediato", halo="rgba(232,96,60,.30)", chipb="rgba(255,255,255,.35)", chips=["16 capítulos","+60 ejercicios","Plan de 90 días","Plantillas"],
       cover=dict(bg="#173a2d", n="1", art=steps_html(), title='El Código<br>del Alto<br><span>Rendimiento</span>',
                  tfont="'Playfair Display',Georgia,serif", tcol="#ffffff", scol="#e8603c", talign="left", tsize=34, italic=True)),
  dict(slug="2-cerebro", fonts="IBM+Plex+Sans:wght@400;600;700&family=IBM+Plex+Mono:wght@500",
       bg="#ffffff", ink="#2a1238", sub="#6d6476", accent="#d1306f", accent_ink="#ffffff", panel="#f6eff8",
       display="'IBM Plex Sans',Arial,sans-serif", body="'IBM Plex Sans',Arial,sans-serif",
       kicker="Neurociencia práctica para la vida diaria",
       hook='Tu cerebro no está roto. <em>Está mal entrenado.</em>',
       bullets=["Duerme mejor y despierta con energía",
                "Recupera la concentración en un mundo de distracciones",
                "Cambia hábitos con lo que la ciencia sabe que funciona"],
       specs="eBook PDF · 124 páginas · 51 ejercicios · Acceso inmediato", halo="rgba(209,48,111,.16)", chipb="rgba(59,20,80,.25)", chips=["+35 estudios explicados","51 ejercicios","Plan de 30 días","Mitos desmontados"],
       cover=dict(bg="#ffffff", n="2", art=neural_svg(), title='El Código<br>del <span>Cerebro</span>',
                  tfont="'IBM Plex Sans',Arial,sans-serif", tcol="#3b1450", scol="#d1306f", talign="left", tsize=36, italic=False, panel=True)),
  dict(slug="3-conciencia", fonts="Cormorant+Garamond:ital,wght@0,600;1,600&family=Josefin+Sans:wght@400;600&family=Spectral:wght@400",
       bg="#101618", ink="#f6f3ee", sub="#b9c9c7", accent="#3fd0c4", accent_ink="#101618", panel="rgba(63,208,196,.08)",
       display="'Cormorant Garamond',Georgia,serif", body="'Josefin Sans',Arial,sans-serif",
       kicker="Jacobo Grinberg, explicado con rigor",
       hook='¿Y si la realidad que vives <em>la crea tu mente?</em>',
       bullets=["La teoría sintérgica y sus experimentos, sin humo",
                "Meditación autoalusiva: observa al observador",
                "Prácticas de 5 minutos para vivir con más presencia"],
       specs="eBook PDF · 82 páginas · 36 prácticas · Acceso inmediato", halo="rgba(63,208,196,.30)", chipb="rgba(63,208,196,.45)", chips=["12 capítulos","36 prácticas","Lo que dice la ciencia","Plan de 30 días"],
       cover=dict(bg="#101618", n="3", art=lattice_svg(), title='El Código de la<span>Conciencia</span>',
                  tfont="'Cormorant Garamond',Georgia,serif", tcol="#f6f3ee", scol="#3fd0c4", talign="center", tsize=34, italic=True, block=True)),
  dict(slug="4-inconsciente", fonts="Marcellus&family=Work+Sans:wght@400;500;600&family=Crimson+Pro:ital@1",
       bg="#5b1420", ink="#faf6ef", sub="#ead7d2", accent="#f1c4b8", accent_ink="#5b1420", panel="rgba(250,246,239,.07)",
       display="'Marcellus',Georgia,serif", body="'Work Sans',Arial,sans-serif",
       kicker="Lo esencial de Carl Jung, convertido en práctica",
       hook='Lo que te irrita de los demás <em>habla de ti</em>',
       bullets=["Descubre tus máscaras y abraza tu sombra",
                "Entiende tus sueños con un método sencillo",
                "39 ejercicios para conocerte de verdad"],
       specs="eBook PDF · 95 páginas · Acceso inmediato", halo="rgba(241,196,184,.30)", chipb="rgba(241,196,184,.45)", chips=["13 capítulos","39 ejercicios","Diario de sueños","Plan de 30 días"],
       cover=dict(bg="#5b1420", n="4", art=mandala_svg(), title='El Código del<span>Inconsciente</span>',
                  tfont="'Marcellus',Georgia,serif", tcol="#faf6ef", scol="#f1c4b8", talign="center", tsize=30, italic=False, block=True)),
]

TEMPLATE = """<!doctype html><html lang="es"><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={fonts}&display=swap">
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1080px;height:1350px;overflow:hidden}}
body{{background:{bg};color:{ink};font-family:{body};position:relative}}
.wrap{{position:absolute;inset:0;padding:64px 70px 58px;display:flex;flex-direction:column}}
.kicker{{font-size:22px;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:{accent}}}
.hook{{font-family:{display};font-size:76px;line-height:1.02;margin-top:20px;letter-spacing:-.01em;text-wrap:balance;max-width:940px}}
.hook em{{color:{accent};font-style:{hook_style}}}
.mid{{display:flex;gap:46px;align-items:center;margin-top:36px;flex:1}}
.bookwrap{{position:relative;flex:none}}
.bookwrap::before{{content:"";position:absolute;left:-90px;top:-80px;width:560px;height:720px;background:radial-gradient(closest-side,{halo},transparent);z-index:0}}
.chips{{display:flex;flex-wrap:wrap;gap:12px;margin:6px 0 26px}}
.chips span{{font-size:21px;font-weight:600;padding:10px 18px;border-radius:999px;border:1.5px solid {chipb};color:{ink}}}
/* Libro 3D */
.book{{position:relative;z-index:1;flex:none;width:372px;height:558px;position:relative;transform:perspective(1600px) rotateY(-16deg) rotateX(3deg);transform-style:preserve-3d;filter:drop-shadow(26px 34px 34px rgba(0,0,0,.42))}}
.book .spine{{position:absolute;left:-22px;top:0;width:22px;height:100%;background:{cbg};filter:brightness(.7);transform:rotateY(-90deg);transform-origin:right}}
.cover{{position:absolute;inset:0;background:{cbg};overflow:hidden;border-radius:2px 6px 6px 2px;box-shadow:inset 6px 0 10px rgba(0,0,0,.25),inset -1px 0 0 rgba(255,255,255,.15)}}
.cover .art{{position:absolute;inset:0;width:100%;height:100%}}
.cover .ctop{{position:absolute;top:30px;left:0;right:0;text-align:{ctalign};padding:0 30px;font-family:{body};font-size:11px;letter-spacing:.24em;text-transform:uppercase;color:{cscol};font-weight:600}}
.cover .ctitle{{position:absolute;left:28px;right:28px;bottom:64px;font-family:{ctfont};font-size:{ctsize}px;line-height:1.02;color:{ctcol};text-align:{ctalign};{cpanel}}}
.cover .ctitle span{{color:{cscol};{cspan}}}
.steps{{position:absolute;right:0;bottom:0;display:flex;align-items:flex-end;gap:5px}}
.steps i{{display:block;width:34px;background:#24533f}}
.steps i:nth-child(1){{height:44px}}.steps i:nth-child(2){{height:78px}}.steps i:nth-child(3){{height:112px}}.steps i:nth-child(4){{height:150px}}.steps i:nth-child(5){{height:190px;background:#e8603c}}
.arrow{{position:absolute;right:7px;bottom:200px;border-left:10px solid transparent;border-right:10px solid transparent;border-bottom:14px solid #e8603c}}
.benefits{{list-style:none;display:flex;flex-direction:column;gap:26px}}
.benefits li{{display:flex;gap:16px;font-size:31px;line-height:1.25;font-weight:600}}
.benefits li::before{{content:"";flex:none;width:34px;height:34px;margin-top:2px;border-radius:50%;background:{accent} url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'><path d='M6 12.5l4 4 8-9' fill='none' stroke='{check}' stroke-width='3' stroke-linecap='round' stroke-linejoin='round'/></svg>") center/22px no-repeat}}
.offer{{display:flex;align-items:center;justify-content:space-between;gap:30px;background:{panel};border-radius:22px;padding:28px 34px}}
.price small{{display:block;font-size:20px;letter-spacing:.12em;text-transform:uppercase;color:{sub};font-weight:600}}
.price b{{display:block;font-family:{display};font-size:78px;line-height:1;color:{ink};margin-top:6px}}
.price span{{display:block;font-size:21px;color:{sub};margin-top:8px}}
.cta{{background:{accent};color:{accent_ink};font-size:33px;font-weight:700;padding:28px 38px;border-radius:999px;white-space:nowrap;box-shadow:0 10px 24px rgba(0,0,0,.18)}}
.specs{{margin-top:22px;text-align:center;font-size:21px;letter-spacing:.06em;color:{sub}}}
.ribbon{{position:absolute;top:56px;right:-64px;transform:rotate(35deg);background:{accent};color:{accent_ink};font-weight:700;font-size:20px;letter-spacing:.14em;text-transform:uppercase;padding:12px 90px}}
</style></head><body>
<div class="ribbon">Lanzamiento</div>
<div class="wrap">
  <div class="kicker">{kicker}</div>
  <h1 class="hook">{hook}</h1>
  <div class="mid">
    <div class="bookwrap"><div class="book"><div class="spine"></div><div class="cover">{art}<div class="ctop">Colección Código · N.º {n}</div><div class="ctitle">{ctitle}</div></div></div></div>
    <ul class="benefits">{bullets}</ul>
  </div>
  <div class="chips">{chips}</div>
  <div class="offer">
    <div class="price"><small>Precio de lanzamiento</small><b>{precio}</b><span>Después: {despues} · Por tiempo limitado</span></div>
    <div class="cta">Descárgalo ahora →</div>
  </div>
  <div class="specs">{specs}</div>
</div></body></html>"""

for ad in ADS:
    c = ad["cover"]
    cpanel = ""
    if c.get("panel"):
        cpanel = "background:rgba(255,255,255,.9);border-left:4px solid #d1306f;padding:12px 14px"
    html = TEMPLATE.format(
        fonts=ad["fonts"], bg=ad["bg"], ink=ad["ink"], sub=ad["sub"], accent=ad["accent"], accent_ink=ad["accent_ink"],
        panel=ad["panel"], halo=ad["halo"], chipb=ad["chipb"], chips="".join(f"<span>{x}</span>" for x in ad["chips"]), display=ad["display"], body=ad["body"], kicker=ad["kicker"], hook=ad["hook"],
        hook_style="italic" if c.get("italic") else "normal",
        bullets="".join(f"<li>{b}</li>" for b in ad["bullets"]), specs=ad["specs"],
        precio=PRECIO, despues=PRECIO_DESPUES,
        check=ad["accent_ink"].replace("#", "%23"),
        cbg=c["bg"], n=c["n"], art=c["art"], ctitle=c["title"], ctfont=c["tfont"], ctcol=c["tcol"], cscol=c["scol"],
        ctalign=c["talign"], ctsize=c["tsize"], cpanel=cpanel,
        cspan=("display:block;font-style:italic" if c.get("italic") and c.get("block") else
               "display:block" if c.get("block") else ("font-style:italic" if c.get("italic") else "")),
    )
    open(os.path.join(OUT, ad["slug"] + ".html"), "w", encoding="utf-8").write(html)
print("ok")
