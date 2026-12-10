import numpy as np
from PIL import Image, ImageDraw, ImageFilter
P='../../portadas/'
def coeffs(dst,src):
    A=[];B=[]
    for (x,y),(u,v) in zip(dst,src):
        A.append([x,y,1,0,0,0,-u*x,-u*y]);B.append(u)
        A.append([0,0,0,x,y,1,-v*x,-v*y]);B.append(v)
    return np.linalg.solve(np.array(A,float),np.array(B,float)).tolist()
def shade(cov):
    w,h=cov.size
    g=np.ones((h,w),float)
    xs=np.linspace(0,1,w)[None,:]; ys=np.linspace(0,1,h)[:,None]
    g=1-0.07*xs-0.05*ys+0.04*(1-xs)*(1-ys)
    a=np.asarray(cov.convert('RGB'),float)*g[...,None]
    return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def put(base,cover,quad,shrink=1.5):
    cx=sum(p[0] for p in quad)/4; cy=sum(p[1] for p in quad)/4
    cov=shade(Image.open(cover)); W,H=cov.size
    S=4
    big=[(x*S,y*S) for x,y in quad]
    c=coeffs(big,[(0,0),(W,0),(0,H),(W,H)])
    warped=cov.transform((base.width*S,base.height*S),Image.PERSPECTIVE,c,Image.BICUBIC)
    m=Image.new('L',warped.size,0)
    tl,tr,bl,br=big
    q=[]
    for (x,y) in (tl,tr,br,bl):
        q.append((x+(cx*S-x)*shrink*S/ max(1,abs(cx*S-x)+1)*0 , y))
    ImageDraw.Draw(m).polygon([tl,tr,br,bl],255)
    warped=warped.resize(base.size,Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.5))
    m=m.resize(base.size,Image.LANCZOS)
    base.paste(warped,(0,0),m)
def restore(base,orig,box=None,mask=None):
    if mask is None:
        m=Image.new('L',base.size,0);ImageDraw.Draw(m).rectangle(box,255)
    else: m=mask
    base.paste(orig,(0,0),m)
def colormask(orig,box,fn):
    a=np.asarray(orig.convert('RGB'),int); m=np.zeros(a.shape[:2],'uint8')
    x0,y0,x1,y1=box; s=a[y0:y1,x0:x1]
    m[y0:y1,x0:x1]=np.where(fn(s[...,0],s[...,1],s[...,2]),255,0)
    return Image.fromarray(m).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
gold=lambda r,g,b:((r-b)>60)&(r>140)&(g>90)
