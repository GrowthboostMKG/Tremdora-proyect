import numpy as np, wave
SR=44100; BPM=96; b=60/BPM; DUR=76
rng=np.random.default_rng(3)
def ks(freq, dur, decay=0.996, bright=0.5):
    n=int(SR*dur); p=int(SR/freq); buf=rng.uniform(-1,1,p)*bright; out=np.zeros(n)
    for i in range(n):
        out[i]=buf[i%p]; buf[i%p]=decay*0.5*(buf[i%p]+buf[(i+1)%p])
    return out
def glock(freq, dur=1.2):
    t=np.linspace(0,dur,int(SR*dur),False)
    s=np.sin(2*np.pi*freq*t)+0.35*np.sin(2*np.pi*freq*2.76*t)*np.exp(-t*6)+0.15*np.sin(2*np.pi*freq*5.4*t)*np.exp(-t*12)
    return s*np.exp(-t*3.2)*np.minimum(1,t*400)
hz=lambda m:440*2**((m-69)/12)
cache={}
def pl(m,d=1.4):
    if (m,d) not in cache: cache[(m,d)]=ks(hz(m),d)
    return cache[(m,d)]
L=int(SR*DUR); mix=np.zeros(L)
def add(sig,t,g):
    i=int(t*SR)
    if i>=L: return
    j=min(L,i+len(sig)); mix[i:j]+=sig[:j-i]*g
G4,A4,B4,C5,D5,E5,F5,G5=67,69,71,72,74,76,77,79
# melody: (midi, beats) starting with pickup
mel=[(G4,.75),(G4,.25),(A4,1),(G4,1),(C5,1),(B4,2),(G4,.75),(G4,.25),(A4,1),(G4,1),(D5,1),(C5,2),
     (G4,.75),(G4,.25),(G5,1),(E5,1),(C5,1),(B4,1),(A4,2),(F5,.75),(F5,.25),(E5,1),(C5,1),(D5,1),(C5,3)]
# chords per bar (bar starts after 1-beat pickup)
CH={'C':[48,60,64,67],'G':[43,59,62,67],'F':[41,60,65,69],'G7':[43,59,65,67]}
bars=['C','G','G','C','C','F','G7','C']
loop_beats=1+8*3; t0=0.0; rep=0
while t0 < DUR:
    t=t0
    for m,d in mel:
        if rep%2==0: add(glock(hz(m+12)),t,0.20); add(pl(m),t,0.10)
        else: add(pl(m),t,0.26); add(glock(hz(m+12)),t,0.07)
        t+=d*b
    for k,c in enumerate(bars):
        bt=t0+(1+3*k)*b; ch=CH[c]
        add(pl(ch[0],2.0),bt,0.34)                 # oom
        for j in (1,2):                             # pah-pah
            for n in ch[1:]: add(pl(n,0.9),bt+j*b,0.07)
        nz=np.diff(rng.normal(0,1,int(0.04*SR))*np.exp(-np.linspace(0,9,int(0.04*SR))),prepend=0)
        for j in (1,2): add(nz,bt+j*b,0.06)
        tt=np.linspace(0,0.16,int(0.16*SR)); add(np.sin(2*np.pi*(55+80*np.exp(-tt*30))*tt)*np.exp(-tt*20),bt,0.3)
    t0+=loop_beats*b+ (0 if rep%2==0 else 0); rep+=1
mix=mix/np.max(np.abs(mix))*0.85
st=np.stack([mix,np.concatenate([np.zeros(250),mix[:-250]])],1)
with wave.open("musica.wav","wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes())
print("ok")
