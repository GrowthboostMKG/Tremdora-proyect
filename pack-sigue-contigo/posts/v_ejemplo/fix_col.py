from PIL import Image, ImageDraw, ImageFilter
import numpy as np, math
im=Image.open('col_new.png').convert('RGB'); a=np.asarray(im).astype(float).copy()
# borrar punto de la i (x726-733, y1010-1018) con fondo de filas superiores
for y in range(1010,1019):
  for x in range(726,734):
    a[y,x]=a[y-9,x]
im=Image.fromarray(a.astype('uint8'))
txt=(250,232,215)
cap=tuple(int(v) for v in np.asarray(im)[1095:1097,766:768].reshape(-1,3).max(0))
print(txt,cap)
S=8
ov=Image.new('L',(im.width*0+60*S,40*S),0); d=ImageDraw.Draw(ov)
# acento: (726,1018)->(732,1011), origen 710,1000
d.line([((726-710)*S,(1018-1000)*S),((732.5-710)*S,(1011-1000)*S)],fill=255,width=int(2.3*S))
m=ov.resize((60,40),Image.LANCZOS)
im.paste(Image.new('RGB',m.size,txt),(710,1000),m)
# tilde sobre N: centro x770.5, y~1089.5
ov=Image.new('L',(30*S,20*S),0); d=ImageDraw.Draw(ov)
pts=[((760+ (i/40)*11 - 755)*S, (1089.6 - 1.4*math.sin((i/40)*2*math.pi) -1080)*S) for i in range(41)]
pts=[(765-755+ (i/40)*11, 1089.6-1.4*math.sin((i/40)*2*math.pi)-1080) for i in range(41)]
d.line([(x*S,y*S) for x,y in pts],fill=255,width=int(1.8*S),joint='curve')
m=ov.resize((30,20),Image.LANCZOS)
im.paste(Image.new('RGB',m.size,cap),(755,1080),m)
im.save('col_fix.png')
