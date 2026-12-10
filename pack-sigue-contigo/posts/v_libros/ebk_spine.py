import numpy as np, sys
from PIL import Image, ImageFilter
sys.path.insert(0,'../v_ejemplo'); from warp import coeffs
base=Image.open('../v_ejemplo/ebk_fix.png').convert('RGB')
W,H=base.size; S=2
big=base.resize((W*S,H*S),Image.LANCZOS)
sp=Image.open('spine.png').convert('RGBA')
# quad destino (1x): TL,TR,BL,BR
q=[(185,262),(229,265),(185,752),(229,762)]
qd=[(x*S,y*S) for x,y in q]
w,h=sp.size
c=coeffs(qd,[(0,0),(w,0),(0,h),(w,h)]) if False else None
