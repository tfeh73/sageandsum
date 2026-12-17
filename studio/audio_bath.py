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


eio=lambda x:4*x**3 if x<.5 else 1-(-2*x+2)**3/2
D=C['D']
for k_ in ('full','flood','lock','split','tap','tapfull','lock2','refill','home'): C[k_]-=D
C['days']=[[a-D,b] for a,b in C['days']]
S=C['days']
def day(t):
    if t<=S[0][0]: return 1
    for a,b in zip(S,S[1:]):
        if t<b[0]: return a[1]+(b[1]-a[1])*(t-a[0])/(b[0]-a[0])
    return 365
# music: 118 bpm bouncy bossa-ish bathroom bounce: marimba ostinato, round bass, shaker (new bed)
BPM=118;B=60/BPM
ch=[[349.2,440,523.3],[293.7,349.2,440],[392,466.2,587.3],[261.6,329.6,466.2]]
bs=[87.3,73.4,98,65.4]
mus=np.zeros(N)
def madd(s,t,g=1.0):
    i=int(t*SR)
    if 0<=i<N: s=s[:N-i]*g; mus[i:i+len(s)]+=s
def mar(f,d=.4):
    n=int(d*SR);t=np.arange(n)/SR;return (np.sin(2*np.pi*f*t)*np.exp(-t*9)+.35*np.sin(2*np.pi*f*4*t)*np.exp(-t*28))*np.minimum(1,t/.002)
pat=[0,None,2,1,None,2,0,2]
e=0;t=0.0
while t<T:
    bar=(e//8)%4;k=e%8
    if pat[k] is not None: madd(mar(ch[bar][pat[k]]*(2 if k in(3,7) else 1)),t,.38)
    if k in(0,3,6): madd(lp(tone(bs[bar]*(1.5 if k==6 else 1),B*.8,'tri'),420)*env(int(B*.8*SR),.006,B*.8,3),t,.95)
    if k in(0,4): madd(kick(),t,.5)
    if k in(2,6): madd(lp(snare(),5000),t,.28)
    madd(hat(.03),t,.3 if e%2 else .18)
    t+=B/2;e+=1
lvl=np.ones(N)
def seg(a,b,v): lvl[int(a*SR):int(b*SR)]=v
seg(C['full'],C['flood'],.12);seg(C['lock'],C['lock']+.3,.4);seg(C['split'],C['tap'],.35);seg(T-.3,T,.6)
lvl=np.convolve(lvl,np.ones(900)/900,'same')
def pour(d,f=900):
    n=int(d*SR);x=rng.standard_normal(n);t=np.arange(n)/SR
    m=1+.5*np.sin(2*np.pi*7*t)+.3*np.sin(2*np.pi*11.3*t);return bp(x,f*.6,f*2.6)*m*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.08)*.5
def blip(f):  # water drop
    n=int(.09*SR);t=np.arange(n)/SR;return np.sin(2*np.pi*np.cumsum(f*(1+2.2*(t/.09)**2))/SR)*np.exp(-t*30)
def squeak(f=900,d=.16):
    n=int(d*SR);t=np.linspace(0,1,n);return tone(f*(1+.5*np.sin(np.pi*t)),d,'tri')*np.sin(np.pi*t)*.6
add(boom(1.0),0,.95);add(whoosh(1.4,False),0,.7);add(lp(pour(2.1,500),1600),0,.8)
for i in range(4): add(squeak(1050+60*(i%2),.1),.25+i*.14,.35)
add(pop(520),.9,.5)
n_=int(.6*SR);tt_=np.linspace(0,1,n_);add(tone(300+1500*tt_**2,.6,'saw')*.16*np.sin(np.pi*tt_)+bp(rng.standard_normal(n_),900,5000)*.25*np.sin(np.pi*tt_),2.15,.9);add(pop(700),2.73,.6)
last=1;lt=0;t=S[0][0]
while t<15.6-D:
    n=int(day(t)+.001)
    if n>last and t-lt>.04:
        add(blip(380+900*min(1,n/285)),t,.3,((n*37)%11/5-1)*.6);last=n;lt=t
        if n%3==0: add(bp(rng.standard_normal(int(.03*SR)),1800,5200)*env(int(.03*SR),.001,.03),t+.3,.28,((n*13)%9/4-1)*.8)
    t+=1/240
for a,b,f in [(8.75,10.05,900),(10.5,12.6,1300),(13.3,15.6,1700)]: add(pour(b-a+.2,f),a-D,.4)
for x in (4.8,7.65,10.0): add(pop(560),x-D,.45)
add(squeak(950),7.75-D,.35);add(squeak(1100),7.95-D,.3)
add(riser(2.0),10.6-D,.6)
add(boom(1.0),C['full'],.9)
for j,f in enumerate([1046.5,1318.5,1568]): add(chime(f),C['full']+j*.06,.16)
for i in range(3): add(blip(700+i*90),C['full']+.35+i*.12,.35)
add(whoosh(1.2,False),C['flood'],.9);add(boom(.7),C['flood']+.15,.7);add(lp(pour(5.6,500),1500),C['flood']+.2,.7)
for i in range(4): add(squeak(1050+60*(i%2),.1),C['flood']+.55+i*.14,.3)
add(boom(1.1),C['lock'],.95)
for j,f in enumerate([523.3,659.3,784,1046.5]): add(chime(f),C['lock']+j*.06,.2)
add(pop(500),C['lock']+.4,.4)
add(whoosh(.5),C['split']-.05,.9)
add(squeak(420,.2),C['tap']-.2,.35);add(pour(1.15,1200),C['tap']-.1,.8)
for i in range(10): add(blip(400+i*90),C['tap']+i*.1,.3)
add(boom(.9),C['lock2'],.8);add(chime(1568),C['lock2'],.35);add(chime(2093),C['lock2']+.09,.35)
add(whoosh(.5),C['refill']-.05,.8);add(pop(420),C['refill']+.2,.5);add(pop(620),C['refill']+.35,.4);add(pour(1.35,1000),C['refill']+.75,.5)
for i in range(8): add(blip(420+i*110),C['refill']+.9+i*.15,.3)
for x in (.62,.75,1.0): add(squeak(1000,.09),C['refill']+x,.3)
add(pop(700),C['refill']+1.5,.5)
add(whoosh(.45),C['home']-.05,.7);add(squeak(900),C['home']+.45,.4);add(squeak(1150),C['home']+.65,.4);add(whoosh(.5,False),T-.6,.6);add(pour(.5,700),T-.55,.6)
V=np.zeros(N)
for i,s in enumerate(C['vo']):
    v,sr=sf.read(f'vo/{i}.wav');v=resample_poly(v,SR,sr);a=int(s*SR);b=min(N,a+len(v));V[a:b]+=v[:b-a]
act=(np.abs(V)>.01).astype(float);w=int(.15*SR);act=np.clip(np.convolve(act,np.ones(w)/w,'same')*3,0,1)
mix=np.stack([L,R],1)*(1-.45*act)[:,None]*.75+(mus*lvl*(1-.7*act)*.7)[:,None]+(V*1.9)[:,None]
mix=np.tanh(mix*1.1);mix/=np.abs(mix).max()*1.05
wavfile.write('audio.wav',SR,(mix*32767).astype(np.int16));print('ok',last)
