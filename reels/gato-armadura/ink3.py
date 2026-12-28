from ink import ink,s; from rembg import remove; from PIL import Image,ImageDraw; import numpy as np,re,cv2
P=eval(re.search(r'P=(\[.*\])',open('ink2.py').read()).group(1))
p=np.array(P,float)
for _ in range(4):
    q=np.roll(p,-1,0); p=np.stack([.75*p+.25*q,.25*p+.75*q],1).reshape(-1,2)
f=Image.open('pelea_src.png').convert('RGB'); m=Image.new('L',f.size); ImageDraw.Draw(m).polygon([tuple(x) for x in p],fill=255); m=np.array(m)
# afinar con GrabCut en una banda estrecha
g=np.full(m.shape,cv2.GC_BGD,np.uint8); k=np.ones((13,13),np.uint8); d=cv2.dilate(m,k); e=cv2.erode(m,k); g[d>0]=cv2.GC_PR_BGD; g[m>0]=cv2.GC_PR_FGD; g[e>0]=cv2.GC_FGD
cv2.grabCut(np.array(f)[...,::-1].copy(),g,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
g=((g==1)|(g==3)).astype(np.uint8)*255; g=cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((9,9),np.uint8)); g=cv2.GaussianBlur(g,(0,0),5); g=((g>127)*255).astype(np.uint8)
ink(f,'pelea',1500,g)
a=Image.open('fat.png'); ink(a.crop((0,300,a.width,1050)),'fat',1500)
for n in('j1','j2'): a=Image.open(n+'.png'); ink(a.crop((0,0,a.width,1200)),n,1400)
for n in('k1','k2'): a=Image.open(n+'.png'); ink(a.crop((0,300,a.width,1500)),n,1400)
