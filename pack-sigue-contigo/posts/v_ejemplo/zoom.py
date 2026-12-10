import sys
from PIL import Image, ImageDraw, ImageFont
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',12)
def zoom(src,box,out,s=2,step=10):
  im=Image.open(src).convert('RGB').crop(box); im=im.resize((im.width*s,im.height*s))
  d=ImageDraw.Draw(im)
  for x in range((box[0]//step+1)*step,box[2],step):
    X=(x-box[0])*s; c=(255,0,0) if x%50==0 else (0,170,255); 
    if x%50==0 or s>=3: d.line((X,0,X,im.height),fill=c,width=1)
    if x%50==0: d.text((X+2,2),str(x),fill=(255,0,0),font=F)
  for y in range((box[1]//step+1)*step,box[3],step):
    Y=(y-box[1])*s; c=(255,0,0) if y%50==0 else (0,170,255)
    if y%50==0 or s>=3: d.line((0,Y,im.width,Y),fill=c,width=1)
    if y%50==0: d.text((2,Y+2),str(y),fill=(255,0,0),font=F)
  im.save(out)
if __name__=='__main__':
  a=sys.argv; zoom(a[1],tuple(map(int,a[2].split(','))),a[3],int(a[4]) if len(a)>4 else 2)
