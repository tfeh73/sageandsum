import numpy as np, json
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
# ---- coin done times (same maths as fees.html)
F=[[C['f1'],.5,.18],[C['f2'],.9,.65],[C['f3'],.9,.70],[C['f4'],.6,.3213]]
eo=lambda x:1-(1-min(1,max(0,x)))**3
def removed(t): return sum(a*eo((t-s)/d) for s,d,a in F)
done=[];k=0;t=C['f1']
while t<C['f4']+1:
    r=removed(t)*10
    while k<100 and r>=k+1: done.append(t);k+=1
    t+=1/240
# ---- music bed: 110 bpm, Dm7-Bbmaj7-F-C, plucked arps
BPM=110;B=60/BPM;bar=4*B
chords=[[146.8,174.6,220,261.6],[116.5,146.8,174.6,220],[174.6,220,261.6,329.6],[130.8,164.8,196,246.9]];bass=[73.4,58.3,87.3,65.4]
mus=np.zeros(N);musR=np.zeros(N)
def madd(sig,t,g=1.0):
    i=int(t*SR)
    if i>=N or i<0: return
    s=sig[:N-i]*g; mus[i:i+len(s)]+=s
bt=0.0;ci=0
while bt<T:
    ch=chords[ci%4]
    madd(pad(ch,bar),bt,.22)
    madd(lp(tone(bass[ci%4],bar*.9,'saw'),260)*env(int(bar*.9*SR),.01,bar,1.2),bt,.4)
    for s in range(8):
        madd(pluck(ch[(s*3)%4]*2,.3),bt+s*B/2,.09)
    bt+=bar;ci+=1
t=0.0;n=0
while t<T:
    if t>0.3:
        if n%2==0: madd(kick(),t,.7)
        else: madd(snare(),t,.25)
        madd(hat(),t+B/2,.35)
    t+=B;n+=1
# music level automation
lvl=np.ones(N)
def seg(a,b,v): lvl[int(a*SR):int(b*SR)]=v
seg(0,0.3,.6);seg(C['wait']-.15,C['wait']+.45,0.0);seg(C['lock'],C['lock']+.25,.4);seg(T-1.0,T,.5)
# ---- sfx
add(boom(.5)[:int(.6*SR)],0.0,.6);add(pop(420),0.02,.4)
for i in range(4): add(pop(520+i*70),0.27+i*.05,.3)
for i in range(3): add(pop(700+i*120),C['q']+.25+i*.12,.45,(i-1)*.5)
add(pluck(880,.4),C['q']+.9,.3);add(pluck(1175,.4),C['q']+1.0,.3)
add(whoosh(.6),C['dive']-.1,.8);add(boom(.8),C['dive']+.45,.7)
for i in range(0,100,4): add(hat(.02),C['dive']+.3+i*.006,.4)
for j,td in enumerate(done): add(pop(900-j*18),td,.35,(rnd:=((j*37)%11)/5-1)*.6)
for f in F: add(whoosh(.35),f[0]-.35,.45,.4); add(pop(300),f[0]-.05,.5)
add(scratch(),C['wait']-.1,.6);add(boom(1.0),C['wait'],.9)
add(boom(1.1),C['lock'],.8);add(chime(1318.5),C['lock'],.25);add(chime(1760),C['lock']+.1,.18)
for k in range(10): add(hat(.02),C['pct']+k*.03,.5)
add(kick(),C['pct'],.7)
add(whoosh(.7),C['wipe']-.1,.8)
add(whoosh(.5,False),C['wipe']+.25,.5)
tt=C['roll'];i=0
while tt<C['priceLock']: add(hat(.015),tt,.35);add(pop(500+i*9),tt,.08);tt+=0.06;i+=1
for j,f in enumerate([1046.5,1318.5,1568,2093]): add(chime(f),C['priceLock']+j*.06,.2)
add(boom(.6)[:int(.5*SR)],C['priceLock'],.5)
add(whoosh(.45),C['whip']-.05,.9)
for i,o in enumerate([0,.12,.24,.5,.62,1.1,1.2,1.3,1.4]): add(pop(600+i*50),C['lesson']+o,.3)
add(boom(.6)[:int(.6*SR)],C['drop20']+.35,.7);add(pluck(784,.5),C['drop20']+.5,.3);add(pluck(1046.5,.5),C['drop20']+.62,.3)
add(riser(1.0),T-1.05,.3)
# ---- voice
V=np.zeros(N)
for i,st in enumerate(C['vo']):
    v,sr=sf.read(f'/home/claude/vid/vo/{i}.wav')
    if v.ndim>1: v=v.mean(1)
    v=resample_poly(v,SR,sr)
    a=int(st*SR);b=min(N,a+len(v));V[a:b]+=v[:b-a]
# duck: envelope of voice activity, smoothed
act=(np.abs(V)>0.01).astype(float);win=int(.15*SR);act=np.convolve(act,np.ones(win)/win,'same');act=np.clip(act*3,0,1)
duck=1-0.7*act
M=mus*lvl*duck
sfx=np.stack([L,R],1)*(1-0.35*act)[:,None]
mix=sfx+np.stack([M,M],1)*.9+np.stack([V,V],1)*1.6
mix=np.tanh(mix*1.1);mix/=np.max(np.abs(mix))*1.05
wavfile.write('audio_fees.wav',SR,(mix*32767).astype(np.int16));print('ok',len(done),done[0],done[-1])
