import cv2,numpy as np
from PIL import Image
o=Image.open('../v_ejemplo/ebk.jpg').convert('RGB')
x0,y0,x1,y1=672,392,870,572; S=4
c=np.asarray(o.crop((x0,y0,x1,y1)).resize(((x1-x0)*S,(y1-y0)*S),Image.LANCZOS))
hsv=cv2.cvtColor(c,cv2.COLOR_RGB2HSV); h,sat,v=[hsv[...,i].astype(int) for i in range(3)]
m=np.full(h.shape,cv2.GC_PR_BGD,np.uint8)
m[(sat>90)&(h>=10)&(h<=30)]=cv2.GC_PR_FGD
strong=(sat>140)&(h>=12)&(h<=28)&(v>120)
m[cv2.erode(strong.astype(np.uint8),np.ones((9,9),np.uint8)).astype(bool)]=cv2.GC_FGD
m[sat<45]=cv2.GC_BGD
def R(a0,b0,a1,b1): m[(b0-y0)*S:(b1-y0)*S,(a0-x0)*S:(a1-x0)*S]=cv2.GC_BGD
R(672,392,706,486); R(672,530,712,572)
bg=np.zeros((1,65)); fg=np.zeros((1,65))
cv2.grabCut(c[...,::-1].copy(),m,None,bg,fg,6,cv2.GC_INIT_WITH_MASK)
k=((m==1)|(m==3)).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(k,8); i=1+np.argmax(st[1:,4]); k=(lab==i).astype(np.uint8)
k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))
ff=k*255; pad=np.zeros((k.shape[0]+2,k.shape[1]+2),np.uint8); cv2.floodFill(ff,pad,(0,0),128); k[ff==0]=1
k=cv2.morphologyEx(k,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
np.save('bow2mask.npy',cv2.GaussianBlur(k.astype(float),(0,0),1.4))
vis=c.copy(); vis[k==0]=(vis[k==0]*0.25+np.array([0,90,200])*0.75).astype(np.uint8)
Image.fromarray(vis).resize((594,540)).save('zbow2.png')
