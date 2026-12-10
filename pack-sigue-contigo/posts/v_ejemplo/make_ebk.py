from warp import *
orig=Image.open('ebk.jpg').convert('RGB'); base=orig.copy()
put(base,'../../../ebook/portada/portada_final.png',[(250,250),(665,245),(248,850),(665,825)])
rays=lambda r,g,b:(r>190)&(g>110)&(g<200)&(b<110)&((r-b)>110)
restore(base,orig,mask=colormask(orig,(630,540,690,660),rays))
put(base,P+'cuento.png',[(715,455),(995,442),(712,865),(995,860)])
restore(base,orig,mask=colormask(orig,(676,398,866,566),gold))
restore(base,orig,(728,803,1016,886))
base.save('ebk_new.png')
