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



def week(t):
    S=C['weeks']
    if t<=S[0][0]: return 1
    for a,b in zip(S,S[1:]):
        if t<b[0]: return a[1]+(b[1]-a[1])*(t-a[0])/(b[0]-a[0])
    return 52
# music: 132 bpm alpine romp: oom-pah bass, plucked strings, sleigh bells (new bed)
B=60/132;mus=np.zeros(N)
def madd(s,t,g=1.0):
    i=int(t*SR)
    if 0<=i<N: s=s[:N-i]*g; mus[i:i+len(s)]+=s
ch=[[392,493.9,587.3],[329.6,392,493.9],[261.6,329.6,392],[293.7,370,440]];bs=[98,82.4,65.4,73.4]
mel=[2,0,1,2,None,1,0,None,1,2,1,0,None,2,None,0]
bell=lambda g=1:hp(rng.standard_normal(int(.09*SR)),8500)*env(int(.09*SR),.001,.09,5)*.3*g
e=0;t=0.
while t<T:
    b=(e//8)%4;k=e%8
    if k in(0,4): madd(lp(tone(bs[b]*(1.5 if k==4 else 1),B*.7,'tri'),500)*env(int(B*.7*SR),.004,B*.7,4),t,1.0);madd(kick(),t,.45)
    if k in(2,6):
        for f in ch[b]: madd(pluck(f,.18),t,.16)
        madd(lp(snare(),4500),t,.22)
    m=mel[e%16]
    if m is not None: madd(pluck(ch[b][m]*2,.3),t,.3)
    madd(bell(1.2 if e%2==0 else .7),t,.5)
    t+=B/2;e+=1
lvl=np.ones(N)
def seg(a,b,v): lvl[int(a*SR):int(b*SR)]=v
seg(2.75,5.2,.45);seg(C['lock'],C['lock']+.35,.3);seg(C['dec'],C['flip']-.1,.6);seg(C['flip'],C['flip']+.75,.12);seg(C['end'],C['end']+1.8,.45);seg(C['end']+1.8,C['end']+2.2,.1)
lvl=np.convolve(lvl,np.ones(1500)/1500,'same')
def rumble(d,g=1): n=int(d*SR);t=np.arange(n)/SR;return lp(rng.standard_normal(n),260)*(1+.5*np.sin(2*np.pi*7*t))*np.minimum(1,t/.15)*np.minimum(1,(d-t)/.2)*g*1.6
def squawk(f=700,d=.16): n=int(d*SR);t=np.linspace(0,1,n);return (tone(f*(1+.35*np.sin(np.pi*t)),d,'saw')*.4+tone(f*1.5*(1+.3*np.sin(np.pi*t)),d,'tri')*.4)*np.sin(np.pi*t)
def swish(d=.5): n=int(d*SR);t=np.linspace(0,1,n);return bp(rng.standard_normal(n),2500,9000)*np.sin(np.pi*t)*.6
def crunch(): n=int(.07*SR);return bp(rng.standard_normal(n),900,4200)*env(n,.001,.07,5)
# cold open
add(boom(1.1),0,.95);add(rumble(2.3),0,.8);add(squawk(820,.2),.25,.4);add(squawk(950,.16),.5,.35);add(pop(560),.75,.55)
n_=int(.6*SR);tt_=np.linspace(0,1,n_);add(tone(300+1500*tt_**2,.6,'saw')*.16*np.sin(np.pi*tt_)+bp(rng.standard_normal(n_),900,5000)*.25*np.sin(np.pi*tt_),2.2,.9);add(pop(700),2.76,.7)
add(chime(1568),3.1,.25);add(squawk(300,.22),4.95,.35);add(whoosh(.5),5.15,.6);add(pop(620),5.7,.5)
# weeks tick: coin pings rising with the week number
last=1;t=2.8;lt=0
while t<C['lock']:
    w=int(week(t)+.001)
    if w>last and t-lt>.035:
        add(chime(700*2**(w/26)),t,.11,((w*7)%9/4-1)*.7);add(crunch(),t,.25);last=w;lt=t
    t+=1/240
add(rumble(C['chart']-6),6,.55)
for x in (6.9,9.5): add(chime(1046.5),x,.25);add(chime(1568),x+.07,.2)
add(boom(1),C['snowman'],.9);add(crunch(),C['snowman'],.9);add(squawk(900,.2),C['snowman']+.1,.45);add(whoosh(.5),C['snowman']+.05,.5);add(pop(450),C['snowman']+.12,.4)
add(riser(1.7),C['lock']-1.7,.7);add(boom(1.2),C['lock'],1)
for j,f in enumerate([783.99,987.8,1174.7,1568]): add(chime(f),C['lock']+j*.06,.22)
for c_ in (C['chart'],C['same'],C['end']): add(whoosh(.55),c_-.25,.9)
for i in range(0,52,2): add(pop(300+i*16),C['chart']+i*.016+.08,.16,i/26-1)
for i in range(9): add(crunch(),C['chart']+.8+i*.24,.35)
add(boom(1),C['dec'],.85);add(squawk(260,.3),C['dec']+.5,.3)
for j,f in enumerate([392,370,349.2,311.1]): add(pluck(f,.5),C['dec']+1.2+j*.2,.45)
add(whoosh(.8),C['flip']-.02,1);add(boom(.9),C['flip']+.45,.8);add(pop(640),C['flip']+.5,.5)
add(swish(2.3),C['ski'],.55);add(whoosh(.8),21.55,.6);add(squawk(1000,.18),21.8,.35);add(crunch(),22.4,.9);add(pop(520),C['ski']+.15,.4);add(pop(720),C['ski']+1.1,.4)
add(swish(.6),C['dec2']+.35,.8)
for j,f in enumerate([1046.5,1318.5,1568,2093]): add(chime(f),C['dec2']+.1+j*.06,.2)
add(boom(.9),C['same']+.4,.8)
for j,f in enumerate([783.99,987.8,1174.7]): add(chime(f),C['same']+.45+j*.05,.2)
add(pop(420),C['end']+.15,.5);add(squawk(420,.18),C['end']+1.2,.25);add(boom(.7),C['end']+1.85,.7);add(squawk(700,.14),C['end']+2.05,.4);add(rumble(.6),T-.6,1);add(riser(.5),T-.5,.5)
V=np.zeros(N)
for i,s in enumerate(C['vo']):
    v,sr=sf.read(f'vo/{i}.wav');v=resample_poly(v,SR,sr);a=int(s*SR);b=min(N,a+len(v));V[a:b]+=v[:b-a]
act=(np.abs(V)>.01).astype(float);w=int(.15*SR);act=np.clip(np.convolve(act,np.ones(w)/w,'same')*3,0,1)
mix=np.stack([L,R],1)*(1-.45*act)[:,None]*.75+(mus*lvl*(1-.7*act)*.7)[:,None]+(V*1.9)[:,None]
mix=np.tanh(mix*1.1);mix/=np.abs(mix).max()*1.05
wavfile.write('audio.wav',SR,(mix*32767).astype(np.int16));print('ok')
