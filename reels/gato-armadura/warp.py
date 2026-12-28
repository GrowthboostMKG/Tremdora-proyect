from PIL import Image; import numpy as np,cv2
for k in range(7):
    for l in('ink','wash'):
        a=np.array(Image.open(f'cut/atigrado_{l}.png')); h,w=a.shape[:2]; y,x=np.mgrid[0:h,0:w].astype(np.float32)
        cx,cy,rx,ry=745,640,470,430; dx,dy=(x-cx)/rx,(y-cy)/ry; r=np.sqrt(dx*dx+dy*dy); s=.62*k/6
        f=np.where(r<1,1-s*(1-r**2)**1.0,1).astype(np.float32)
        fy=np.where(dy<0,1-(1-f)*.45,f); fx=1-(1-f)*.35
        p=a.astype(np.float32); p[...,:3]*=p[...,3:]/255
        o=cv2.remap(p,cx+(x-cx)*fx.astype(np.float32),cy+(y-cy)*fy.astype(np.float32),cv2.INTER_CUBIC); A=np.clip(o[...,3:],0,255); o[...,:3]=np.where(A>1,o[...,:3]*255/np.maximum(A,1),a[...,:3]); o[...,3:]=A
        Image.fromarray(np.clip(o,0,255).astype(np.uint8)).resize((750,h//2),Image.LANCZOS).save(f'cut/gordo{k}_{l}.png')
