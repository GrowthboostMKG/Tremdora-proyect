import cv2,numpy as np,sys
from rembg import remove,new_session
from PIL import Image
import glob
U=glob.glob('/root/.claude/uploads/*')[0]; s=new_session('isnet-general-use')
def ink(im,name,W=1400,mask=None):
    im=im.convert('RGB'); a=np.array(remove(im,session=s,only_mask=True)) if mask is None else mask
    k=W/im.width; im=im.resize((W,round(im.height*k)),Image.LANCZOS); a=cv2.resize(a,im.size,interpolation=cv2.INTER_CUBIC)
    a=cv2.GaussianBlur(a,(0,0),2.5); a=np.clip((a/255.-.35)/.3,0,1)
    rgb=np.array(im).astype(np.float32)/255; g=cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY)
    g=cv2.createCLAHE(2.0,(6,6)).apply((g*255).astype(np.uint8)).astype(np.float32)/255
    g=cv2.bilateralFilter(g,9,.12,7)
    g1=cv2.GaussianBlur(g,(0,0),1.5); g2=cv2.GaussianBlur(g,(0,0),2.6); D=g1-.0-.96*g2
    e=np.where(D>0.012,1,1+np.tanh(55*(D-0.012))); line=np.clip(1-e,0,1)
    ed=cv2.morphologyEx((a>.5).astype(np.uint8),cv2.MORPH_GRADIENT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))).astype(np.float32); ed=cv2.GaussianBlur(ed,(0,0),1.1)
    L=np.clip(np.maximum(line*a*.9,ed),0,1)
    ink_=np.array([74,44,28],np.float32)
    out=np.dstack([np.broadcast_to(ink_,L.shape+(3,)),L*255]).astype(np.uint8); Image.fromarray(out).save(f'cut/{name}_ink.png')
    # acuarela: tono en 4 aguadas terracota/arena
    t=cv2.GaussianBlur(cv2.bilateralFilter(g,15,.2,15),(0,0),5); rs=np.random.RandomState(3)
    n=cv2.GaussianBlur(rs.rand(*t.shape).astype(np.float32),(0,0),28); n=(n-n.min())/(n.max()-n.min())
    dark=np.array([176,98,62],np.float32); light=np.array([244,221,190],np.float32); u=np.clip((t-.12)/.62,0,1)[...,None]
    c=dark*(1-u)+light*u; A=a*(.80+.2*n)*255
    Image.fromarray(np.dstack([c,A]).astype(np.uint8)).save(f'cut/{name}_wash.png')
    bg=Image.new('RGBA',im.size,(250,243,230,255)); bg.alpha_composite(Image.open(f'cut/{name}_wash.png')); bg.alpha_composite(Image.open(f'cut/{name}_ink.png')); bg.convert('RGB').save(f'cut/{name}_prev.jpg'); return im.size
if __name__=='__main__':
    print(ink(Image.open(glob.glob(f'{U}/c207e07e*')[0]),'tabby'))
    f=Image.open('f_2.2.png'); w,h=f.size; f=f.crop((int(w*.1),int(h*.38),w,int(h*.84)))
    print(f.size,ink(f,'pelea'))
    g=Image.open(glob.glob(f'{U}/72a2af49*')[0]); print(ink(g,'siames'))
