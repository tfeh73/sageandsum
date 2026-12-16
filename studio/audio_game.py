import numpy as np, json
import soundfile as sf
from scipy.signal import resample_poly
from scipy.signal import lfilter, butter
from scipy.io import wavfile
C=json.load(open('config.json')); SR=44100; T=C['T']; N=int(SR*T)
L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7)
def add(sig,t,gain=1.0,pan=0.0):
    i=int(t*SR); 
    if i>=N: return
    s=sig[:N-i]*gain; L[i:i+len(s)]+=s*(1-pan)**.5*1.0; R[i:i+len(s)]+=s*(1+pan)**.5*1.0
def env(n,a=.002,d=None,curve=6):
    t=np.arange(n)/SR; e=np.minimum(1,t/a) if a>0 else np.ones(n)
    return e*np.exp(-curve*t/(d or n/SR))
def tone(f,dur,typ='sine'):
    t=np.arange(int(dur*SR))/SR; ph=2*np.pi*np.cumsum(np.broadcast_to(f,t.shape))/SR if np.ndim(f) else 2*np.pi*f*t
    if typ=='sine': return np.sin(ph)
    if typ=='saw': return 2*((ph/(2*np.pi))%1)-1
    if typ=='tri': return 2*np.abs(2*((ph/(2*np.pi))%1)-1)-1
def lp(x,fc,o=2): b,a=butter(o,fc/(SR/2)); return lfilter(b,a,x)
def hp(x,fc,o=2): b,a=butter(o,fc/(SR/2),'high'); return lfilter(b,a,x)
def bp(x,lo,hi): b,a=butter(2,[lo/(SR/2),hi/(SR/2)],'band'); return lfilter(b,a,x)
# ---- instruments
def kick(g=1):
    n=int(.45*SR); t=np.arange(n)/SR; f=45+110*np.exp(-t*28); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*7)*g
def hat(d=.05): n=int(d*SR); return hp(rng.standard_normal(n),7000)*env(n,.001,d)*.35
def snare(): n=int(.25*SR); return (bp(rng.standard_normal(n),1500,6000)*.6+tone(190,.25)*.4)*env(n,.001,.25,8)
def pop(f=600):
    n=int(.12*SR); t=np.arange(n)/SR; ff=f*(1+1.2*np.exp(-t*60)); return np.sin(2*np.pi*np.cumsum(ff)/SR)*np.exp(-t*40)
def pluck(f,d=.35):
    n=int(d*SR); x=tone(f,d,'tri')*.6+tone(2*f,d)*.25+tone(3*f,d)*.1; return x*env(n,.002,d,7)
def whoosh(d=.6,up=True):
    n=int(d*SR); x=rng.standard_normal(n); t=np.linspace(0,1,n)
    out=np.zeros(n); seg=2048
    for s in range(0,n,seg):
        k=t[s]; fc=(300+4000*k) if up else (4300-4000*k); out[s:s+seg]=bp(x[s:s+seg],max(100,fc*.6),min(18000,fc*1.4))
    return out*np.sin(np.pi*t)**2*.9
def boom(g=1):
    n=int(1.6*SR); t=np.arange(n)/SR; f=38+70*np.exp(-t*10)
    return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*2.2)*1.1 + lp(rng.standard_normal(n),900)*np.exp(-t*9)*.7)*g
def scratch():
    n=int(.45*SR); t=np.arange(n)/SR; f=900*np.exp(-t*7)+60
    return (tone(f,.45,'saw')*.4+bp(rng.standard_normal(n),800,3000)*.4)*np.exp(-t*3)*np.minimum(1,t/.01)
def chime(f): n=int(.9*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.76*t)+.25*np.sin(2*np.pi*f*5.4*t))*np.exp(-t*5)*np.minimum(1,t/.002)
def riser(d):
    n=int(d*SR); t=np.linspace(0,1,n); f=200*2**(t*3)
    return (tone(f,d,'saw')*.15+hp(rng.standard_normal(n),2000)*.25*t)*t**2
def heartbeat(): return lp(kick(),200)*1.4
def pad(freqs,d):
    n=int(d*SR); x=sum(tone(f*(1+det),d,'saw') for f in freqs for det in (-.004,.004))
    x=lp(x,1200); t=np.arange(n)/SR; e=np.minimum(1,t/.4)*np.minimum(1,(d-t)/.4); return x*e/len(freqs)/2
import soundfile as sf
from scipy.signal import resample_poly


# Episode 5: chiptune bed (original), square lead + triangle bass + noise drums, changes per level
BPM=150;B=60/BPM
mus=np.zeros(N)
def sq(f,d,duty=.5,a=.003,k=5):
    n=int(d*SR);t=np.arange(n)/SR;f=np.broadcast_to(f,t.shape);p=(np.cumsum(f)/SR)%1
    return lp(np.where(p<duty,1.,-1.),7500)*np.minimum(1,t/a)*np.exp(-k*t/d*.6)*np.minimum(1,(d-t)/.004)
def madd(s,t,g=1.0):
    i=int(t*SR)
    if 0<=i<N: s=s[:N-i]*g; mus[i:i+len(s)]+=s
m=lambda n:440*2**((n-69)/12)
def bar(t0,t1,chords,mel,g=1,drums=True,dens=1,tr=0):
    b=0;t=t0
    while t<t1-.02:
        ch=chords[(b//8)%len(chords)]
        madd(tone(m(ch[0]-12+tr+(12 if b%4==2 else 0)),B*.46,'tri')*env(int(B*.46*SR),.003,B*.46,1.5),t,.55*g)
        if dens>0: madd(sq(m(ch[b%len(ch)]+12+tr),B*.22,.125),t,.10*g);madd(sq(m(ch[(b+1)%len(ch)]+12+tr),B*.22,.125),t+B*.25,.08*g)
        n=mel[b%len(mel)]
        if n: madd(sq(m(n+tr),B*.48,.25,k=3),t,.17*g)
        if drums:
            if b%4==0: madd(kick(),t,.6*g)
            if b%4==2: madd(snare(),t,.4*g)
            madd(hat(.03),t,.35*g)
        t+=B/2;b+=1
C1=[[60,64,67,72],[57,60,64,69],[65,69,72,77],[67,71,74,79]]
M1=[79,0,76,79,84,0,83,81,0,76,0,81,79,0,76,0,77,0,81,84,0,81,77,0,79,0,74,79,83,0,0,0]
C2=[[57,60,64,69],[53,57,60,65],[52,56,59,64],[52,56,59,64]]
M2=[69,0,0,72,76,0,75,76,0,72,0,69,65,0,64,0,68,0,71,0,76,0,74,71,68,0,0,0,64,0,0,0]
bar(0,C['l1'],C1,M1,1)
bar(C['l1'],C['punch'],C2,M2,1)
bar(C['punch']+.1,C['r1'][0]-.1,C2,[0],.6,False,0)
bar(C['r1'][0],C['over']-.05,C2,M2[16:]+M2[:16],1.05,tr=3)
bar(C['retry'],C['chest']-.3,C1,M1,.9)
bar(C['chest']+.5,C['cap']-.15,C1,[0],.6,False,1,tr=2)
bar(C['r2'][0],C['clear'],C1,M1,1.1,tr=2)
bar(C['score']+.3,C['end'],C1,M1[16:]+M1[:16],.8,tr=5)
bar(C['end']+.1,T,C1,M1,1)
def coin(t,g=.3): add(sq(988,.07,.5,k=1),t,g);add(sq(1319,.32,.5),t+.07,g)
def slide(a,b,d,duty=.5): return sq(np.geomspace(a,b,int(d*SR)),d,duty,k=2)
def crunch(d,fc=2500): n=int(d*SR);h=np.repeat(rng.choice([-1.,1.],n//14+1),14)[:n];return lp(h,fc)*env(n,.001,d,5)
for t in (.02,1.02,2.02): add(slide(330,880,.16),t,.22)
for i in range(7): coin(.25+i*.34,.10)
add(whoosh(.4),C['l1']-.2,.6)
# level 1 hits
add(slide(90,55,.8,.3),C['hits'][0]-.8,.25)
for i,h in enumerate(C['hits']):
    add(crunch(.45 if i==0 else .22),h,.6 if i==0 else .4);add(slide(700-i*60,110,.28),h,.28);add(boom(1.1 if i==0 else .5)[:int(.8*SR)],h,.8)
add(boom(1)[:SR],C['punch']+.1,.6)
for t in (C['punch']+.5,C['punch']+1.2,C['punch']+1.9): add(heartbeat(),t,.7);add(heartbeat(),t+.17,.5)
# run 1
for i in range(23):
    h=C['r1'][0]-.1+(i+1)*.148;add(slide(620-i*14,200,.08),h,.2,((i%3)-1)*.5);add(crunch(.06,4000),h,.22)
for i in range(6): add(sq(1245 if i%2 else 932,.07,.5,k=1),C['over']-.72+i*.12,.16)
# game over
add(boom(1.2),C['over'],.9);add(crunch(.5,1800),C['over'],.6)
for i,n in enumerate([72,67,64,60]): add(sq(m(n),.2,.5,k=3),C['over']+.12+i*.15,.22)
for i in range(3): add(sq(660,.06,.5,k=1),C['over']+.55+i*.28,.16)
# retry
add(whoosh(.35),C['retry']-.15,.7);coin(C['retry']+.02,.3)
for i,h in enumerate(C['hits2']): add(crunch(.14),h,.35);add(slide(600,200,.1),h,.2)
for i,n in enumerate([60,64,67,72,76,79,84]): add(sq(m(n),.1,.25),C['chest']-.1+i*.06,.2)
add(crunch(.08,900),C['chest'],.5)
for i in range(9): coin(C['chest']+.3+i*.055,.08)
add(whoosh(.4),C['cap']-.35,.7);add(boom(.9)[:SR],C['cap'],.8)
for i in range(10): add(sq(m(60+i*3),.06,.25,k=1),C['cap']+.05+i*.035,.17)
# run 2: shield pings
for i in range(int((C['clear']-.25-C['r2'][0]+.1)/.2)):
    h=C['r2'][0]-.1+(i+1)*.2;add(pop(700+i*55),h,.4,((i%3)-1)*.5);add(sq(m([72,74,76,79,81,84][i%6]+12),.09,.125),h,.14)
for t in (20.2,20.9,21.6): add(slide(330,880,.14),t,.2)
for i,(n,d) in enumerate([(72,.1),(72,.1),(72,.1),(76,.28),(74,.12),(76,.12),(79,.6)]):
    tt=C['clear']+[0,.1,.2,.3,.6,.72,.84][i]
    for q,g in ((0,.22),(-5,.13),(-12,.15)): add(sq(m(n+q),d,.25,k=2),tt,g)
for b in range(6): add(crunch(.3,3000),C['clear']+b*.25,.22,((b%3)-1)*.6);
add(whoosh(.4),C['score']+.1,.6)
for i in range(12): add(sq(m([60,62,64,65,67,69,71,72,74,76,77,79][i]+12),.09,.25),C['score']+.45+i*.115,.2,(i/6-1)*.6);add(pop(500+i*40),C['score']+.5+i*.115,.25)
L0=C['score']+.45+12*.115
add(boom(.8)[:SR],L0,.7)
for j,f in enumerate([1046.5,1318.5,1568,2093]): add(chime(f),L0+j*.05,.2)
add(whoosh(.35),C['end']-.05,.6)
for i in range(14): add(sq(m(60+i*2),.05,.25,k=1),C['end']+.2+i*.05,.12)
coin(C['end']+.95,.22)
V=np.zeros(N)
for i,s in enumerate(C['vo']):
    v,sr=sf.read(f'vo/{i}.wav');v=resample_poly(v,SR,sr);a=int(s*SR);b=min(N,a+len(v));V[a:b]+=v[:b-a]
act=(np.abs(V)>.01).astype(float);w=int(.15*SR);act=np.clip(np.convolve(act,np.ones(w)/w,'same')*3,0,1)
mix=np.stack([L,R],1)*(1-.45*act)[:,None]*.8+(mus*(1-.7*act)*.8)[:,None]+(V*1.8)[:,None]
mix=np.tanh(mix*1.1);mix/=np.abs(mix).max()*1.05
wavfile.write('audio.wav',SR,(mix*32767).astype(np.int16));print('ok')
