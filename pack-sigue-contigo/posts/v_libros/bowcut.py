import cv2,numpy as np
from PIL import Image
o=Image.open('../v_ejemplo/col.jpg').convert('RGB')
x0,y0,x1,y1=470,528,700,670; S=4
c=np.asarray(o.crop((x0,y0,x1,y1)).resize(((x1-x0)*S,(y1-y0)*S),Image.LANCZOS))
r,g,b=[c[...,i].astype(int) for i in range(3)]
hsv=cv2.cvtColor(c,cv2.COLOR_RGB2HSV); h,sat,v=hsv[...,0].astype(int),hsv[...,1].astype(int),hsv[...,2].astype(int)
m=np.full(r.shape,cv2.GC_PR_BGD,np.uint8)
prf=(sat>110)&(h>=14)&(h<=30)&(v>120)
m[prf]=cv2.GC_PR_FGD
strong=(sat>150)&(h>=16)&(h<=28)&(v>150)
er=cv2.erode(strong.astype(np.uint8),np.ones((9,9),np.uint8)).astype(bool)
m[er]=cv2.GC_FGD
m[(sat<70)]=cv2.GC_BGD
bg=np.zeros((1,65),np.float64); fg=np.zeros((1,65),np.float64)
cv2.grabCut(c[...,::-1].copy(),m,None,bg,fg,6,cv2.GC_INIT_WITH_MASK)
fgm=((m==1)|(m==3)).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(fgm,8)
i=1+np.argmax(st[1:,4]); k=(lab==i).astype(np.uint8)
k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))
ff=k*255; pad=np.zeros((k.shape[0]+2,k.shape[1]+2),np.uint8); cv2.floodFill(ff,pad,(0,0),128); k[ff==0]=1
k=cv2.morphologyEx(k,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
a=cv2.GaussianBlur(k.astype(float),(0,0),1.6)
np.save('bowmask.npy',a)
vis=c.copy(); vis[k==0]=(vis[k==0]*0.25+np.array([0,90,200])*0.75).astype(np.uint8)
Image.fromarray(vis).resize((690,426)).save('zbowmask.png')
P=[(300,108),(245,65),(165,35),(100,38),(70,80),(60,150),(75,180),(200,192),(90,272),(165,352),(240,280),(300,205),(390,200),(440,250),(520,345),(548,354),(565,320),(614,288),(520,240),(455,208),(600,196),(634,170),(627,120),(587,58),(525,22),(465,33),(400,92),(385,108)]
pm=np.zeros(k.shape,np.uint8)
cv2.fillPoly(pm,[np.array([(int(x*4/3),int(y*4/3)) for x,y in P],np.int32)],1)
pm=cv2.dilate(pm,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
k2=k&pm
k2=cv2.morphologyEx(k2,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
a=cv2.GaussianBlur(k2.astype(float),(0,0),1.4)
np.save('bowmask.npy',a)
vis=c.copy(); vis[k2==0]=(vis[k2==0]*0.25+np.array([0,90,200])*0.75).astype(np.uint8)
Image.fromarray(vis).resize((690,426)).save('zbowmask.png')
