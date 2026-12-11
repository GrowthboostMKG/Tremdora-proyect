from PIL import Image, ImageDraw, ImageFilter
import numpy as np
S=2
E='../v_ejemplo/'
fix=Image.open(E+'col_fix.png').convert('RGB')
orig=Image.open(E+'col.jpg').convert('RGB')
W,H=fix.size
base=fix.resize((W*S,H*S),Image.LANCZOS)
fixS=base.copy(); origS=orig.resize((W*S,H*S),Image.LANCZOS)
a=np.asarray(base).astype(float)
# ---- fondo: relleno suave push-pull desde el fondo circundante
import cv2
reg=np.zeros((H*S,W*S),bool)
reg[186*S:984*S,6*S:1200*S]=True
def pushpull(img,known):
  if min(img.shape[:2])<4:
    m=known[...,None].astype(float); s=(img*m).sum((0,1))/max(m.sum(),1)
    return np.where(known[...,None],img,s)
  h,w=known.shape; k=known.astype(float)
  wi=cv2.resize(img*k[...,None],(w//2,h//2),interpolation=cv2.INTER_AREA)
  wk=cv2.resize(k,(w//2,h//2),interpolation=cv2.INTER_AREA)
  small=wi/np.maximum(wk,1e-6)[...,None]; sk=wk>0.01
  small=pushpull(small,sk)
  up=cv2.resize(small,(w,h),interpolation=cv2.INTER_LINEAR)
  return np.where(known[...,None],img,up)
small=cv2.resize(a,(W//2,H//2),interpolation=cv2.INTER_AREA)
sreg=cv2.resize(reg.astype(np.uint8),(W//2,H//2),interpolation=cv2.INTER_NEAREST).astype(bool)
sreg=cv2.dilate(sreg.astype(np.uint8),np.ones((5,5),np.uint8)).astype(bool)
lum=small.mean(2)
f=pushpull(small,(~sreg)&(lum>185))
f=cv2.GaussianBlur(f,(0,0),3)
f=cv2.resize(f,(W*S,H*S),interpolation=cv2.INTER_CUBIC)
mm=cv2.GaussianBlur(reg.astype(float),(0,0),4*S)
mm=np.maximum(mm,reg)[...,None]
a=a*(1-mm)+f*mm
base=Image.fromarray(np.clip(a,0,255).astype('uint8')).convert('RGBA')
# ---- libros
def load(f,h):
  im=Image.open(f); im=im.crop(im.getbbox()); w=round(im.width*h/im.height)
  return im.resize((w,round(h)),Image.LANCZOS)
def shadow(img,x,y,strength=.42):
  w,h=img.size; sh=Image.new('RGBA',base.size,(0,0,0,0)); d=ImageDraw.Draw(sh)
  d.ellipse([x-6*S,y+h-14*S,x+w+18*S,y+h+12*S],fill=(70,45,30,int(255*strength)))
  sh=sh.filter(ImageFilter.GaussianBlur(9*S))
  # sombra proyectada suave detrás
  m=img.split()[3].point(lambda v: int(v*.22))
  s2=Image.new('RGBA',img.size,(70,45,30,0)); s2.putalpha(m)
  big=Image.new('RGBA',base.size,(0,0,0,0)); big.alpha_composite(s2,(x+10*S,y+6*S))
  big=big.filter(ImageFilter.GaussianBlur(14*S))
  base.alpha_composite(big); base.alpha_composite(sh)
specs=[('b_sigue.png',486),('b_diario.png',470),('b_30.png',470),('b_hist.png',470)]
books=[load(f,h*S) for f,h in specs]
bottom=680*S
tot=sum(b.width for b in books); left=10*S; right=1196*S
gap=(right-left-tot)/3
x=left
for b in books:
  y=bottom-b.height; shadow(b,int(x),y); base.alpha_composite(b,(int(x),y)); x+=b.width+gap
cu=load('b_cuento.png',400*S)
cx=672*S-cu.width; cy=990*S-cu.height
shadow(cu,cx,cy,.5); base.alpha_composite(cu,(cx,cy))
out=base.convert('RGB')
# ---- restaurar elementos de la composición original
def poly(pts):
  m=Image.new('L',out.size,0); ImageDraw.Draw(m).polygon([(px*S,py*S) for px,py in pts],fill=255); return m
o=np.asarray(origS).astype(int); r,g,bb=o[...,0],o[...,1],o[...,2]
gold=((r-bb)>60)&(r>140)&(g>90)
def boxm(x0,y0,x1,y1,cond):
  m=np.zeros(cond.shape,bool); m[y0*S:y1*S,x0*S:x1*S]=cond[y0*S:y1*S,x0*S:x1*S]; return m
def paste_mask(src,m,blur=0.6):
  M=Image.fromarray((m*255).astype('uint8')) if isinstance(m,np.ndarray) else m
  if blur: M=M.filter(ImageFilter.GaussianBlur(blur*S))
  out.paste(src,(0,0),M)

def clean(m,minarea,close=4):
  m=m.astype(np.uint8)
  n,lab,st,_=cv2.connectedComponentsWithStats(m,8)
  k=np.zeros_like(m)
  for i in range(1,n):
    if st[i,4]>minarea: k[lab==i]=1
  k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(close*S+1,close*S+1)))
  # rellenar agujeros
  h,w=k.shape; ff=k.copy()*255; pad=np.zeros((h+2,w+2),np.uint8)
  cv2.floodFill(ff,pad,(0,0),128)
  k[ff==0]=1
  k=cv2.morphologyEx(k,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*S+1,2*S+1)))
  return k.astype(bool)
# tarjeta Frecuencia (de fix)
paste_mask(fixS,poly([(651,617),(890,623),(906,650),(906,968),(651,972)]),0.4)
# rayos
fx=np.asarray(fixS).astype(int); ray=((fx[...,0]-fx[...,2])>95)&(fx[...,0]>170)
paste_mask(fixS,clean(boxm(215,690,305,850,ray),60*S*S,2),0.6); paste_mask(fixS,clean(boxm(900,690,1000,850,ray),60*S*S,2),0.6)
# lazo y banda con máscaras recortadas (grabcut)
def paste_crop(src,npy,x0,y0,x1,y1,shadow=0):
  m=np.load(npy); w,h=(x1-x0)*S,(y1-y0)*S
  M=Image.fromarray((np.clip(m,0,1)*255).astype('uint8')).resize((w,h),Image.LANCZOS)
  if shadow:
    sh=Image.new('L',out.size,0); sh.paste(M,(x0*S+3*S,y0*S+5*S))
    sh=sh.filter(ImageFilter.GaussianBlur(5*S)).point(lambda v:int(v*shadow))
    out.paste(Image.new('RGB',out.size,(80,55,35)),(0,0),sh)
  out.paste(src.crop((x0*S,y0*S,x1*S,y1*S)),(x0*S,y0*S),M)
paste_crop(origS,'bowmask.npy',470,528,700,670,shadow=.35)
paste_crop(fixS,'bandmask.npy',360,895,846,1006)
out.save('col_libros.png')
out.resize((W,H),Image.LANCZOS).save('col_libros_1x.png')
