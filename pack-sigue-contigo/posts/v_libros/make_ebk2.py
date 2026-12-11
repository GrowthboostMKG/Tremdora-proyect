import sys; sys.path.insert(0,'../v_ejemplo')
from warp import coeffs, shade, colormask, gold
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
S=2; E='../v_ejemplo/'
orig=Image.open(E+'ebk.jpg').convert('RGB'); W,H=orig.size
oS=orig.resize((W*S,H*S),Image.LANCZOS); base=oS.copy()
def put(img,quad,do_shade=True):
    cov=shade(img) if do_shade else img.convert('RGB'); w,h=cov.size
    q=[(x*S,y*S) for x,y in quad]
    c=coeffs(q,[(0,0),(w,0),(0,h),(w,h)])
    A=4
    wa=cov.transform((W*S*A//2,H*S*A//2),Image.PERSPECTIVE,[v*(2/A) if i in (0,1,3,4,6,7) else v for i,v in enumerate(c)],Image.BICUBIC) if False else None
    warped=cov.transform((W*S,H*S),Image.PERSPECTIVE,c,Image.BICUBIC)
    m=Image.new('L',(W*S*4,H*S*4),0); tl,tr,bl,br=q
    ImageDraw.Draw(m).polygon([(x*4,y*4) for x,y in (tl,tr,br,bl)],255)
    m=m.resize((W*S,H*S),Image.LANCZOS)
    base.paste(warped,(0,0),m)
def maskS(box,fn):
    return colormask(orig,box,fn).resize((W*S,H*S),Image.LANCZOS)
cov=Image.open('../../../ebook/portada/portada_final.png')
# reducir antes (calidad): portada a ~2x del tamaño destino
put(cov.resize((900,1440),Image.LANCZOS),[(250,250),(665,245),(248,850),(665,825)])
rays=lambda r,g,b:(r>190)&(g>110)&(g<200)&(b<110)&((r-b)>110)
base.paste(oS,(0,0),maskS((630,540,690,660),rays))
put(Image.open('../../portadas/cuento_lazo.png').resize((640,1024),Image.LANCZOS),[(715,455),(995,442),(712,865),(995,860)])
bm=np.load('bow2mask.npy'); x0,y0,x1,y1=672,392,870,572
M=Image.fromarray((np.clip(bm,0,1)*255).astype('uint8')).resize(((x1-x0)*S,(y1-y0)*S),Image.LANCZOS)
sh=Image.new('L',base.size,0); sh.paste(M,(x0*S+3*S,y0*S+5*S)); sh=sh.filter(ImageFilter.GaussianBlur(5*S)).point(lambda v:int(v*.3))
base.paste(Image.new('RGB',base.size,(80,55,35)),(0,0),sh)
base.paste(oS.crop((x0*S,y0*S,x1*S,y1*S)),(x0*S,y0*S),M)
m=Image.new('L',base.size,0); ImageDraw.Draw(m).rectangle([728*S,803*S,1016*S,886*S],255); base.paste(oS,(0,0),m)
# lomo
sp=Image.open('spine.png').convert('RGBA'); w,h=sp.size
q=[(186*S,262*S),(228*S,265*S),(186*S,752*S),(228*S,762*S)]
c=coeffs(q,[(0,0),(w,0),(0,h),(w,h)])
ws=sp.transform(base.size,Image.PERSPECTIVE,c,Image.BICUBIC)
al=ws.split()[3].point(lambda v:int(v*.93))
base.paste(ws.convert('RGB'),(0,0),al)
# «Incluye» corregido (de ebk_fix)
fx=Image.open(E+'ebk_fix.png').convert('RGB').resize((W*S,H*S),Image.LANCZOS)
base.paste(fx.crop((150*S,1028*S,315*S,1072*S)),(150*S,1028*S))
base=base.crop((0,0,W*S,1497*S))
base.save('ebk_libros.png')
