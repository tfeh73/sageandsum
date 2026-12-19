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



# music: 116 bpm cosy swing, upright bass, celesta, brushes, sleigh bells (new bed, minor-to-major)
B=60/116;mus=np.zeros(N)
def madd(s,t,g=1.0):
    i=int(t*SR)
    if 0<=i<N: s=s[:N-i]*g; mus[i:i+len(s)]+=s
def cel(f,d=.5): n=int(d*SR);x=tone(f,d)*.6+tone(4*f,d)*.18+tone(6.1*f,d)*.05;return x*env(n,.002,d,6)
ch=[[349.2,440,523.3],[293.7,349.2,440],[233.1,293.7,349.2],[261.6,329.6,466.2]];walk=[[87.3,110,130.8,146.8],[73.4,87.3,110,98],[58.3,73.4,87.3,92.5],[65.4,82.4,98,82.4]]
mel=[2,None,1,2,None,0,1,None,2,1,None,0,None,1,0,None]
e=0;t=0.
while t<T:
    bar=(e//8)%4;k_=e%8;sw=B*.16 if e%2 else 0
    if k_%2==0: madd(lp(tone(walk[bar][k_//2],B*.85,'tri'),650)*env(int(B*.85*SR),.005,B*.85,3.2),t,.95)
    if k_ in(2,6): madd(lp(snare(),3800),t,.2)
    if k_ in(0,): madd(kick(),t,.4)
    madd(hp(rng.standard_normal(int(.07*SR)),8500)*env(int(.07*SR),.001,.07,5)*.3,t+sw,.7 if e%2==0 else .4)
    m=mel[e%16]
    if m is not None: madd(cel(ch[bar][m]*2),t+sw,.28)
    if k_ in(3,7):
        for f in ch[bar]: madd(pluck(f,.16),t+sw,.12)
    t+=B/2;e+=1
lvl=np.ones(N)
def seg(a,b,v): lvl[int(a*SR):int(b*SR)]=v
seg(C['macro'],C['pull'],.5);seg(C['knit']-.2,C['lapse'],.35);seg(C['lock'],C['lock']+.35,.2);seg(C['redo'],C['redo']+.5,.15);seg(C['paid'],C['paid']+.3,.2);seg(C['chill'],C['loop'],.4)
lvl=np.convolve(lvl,np.ones(1500)/1500,'same')
def click_(f=2300): n=int(.035*SR);return (tone(f,.035)*.5+tone(f*1.7,.035)*.3)*env(n,.0005,.035,7)
def clicks(a,b,r=14,g=.5):
    t=a;i=0
    while t<b: add(click_(2100+500*(i%2)),t,g,.4*(1 if i%2 else -1));t+=1/r;i+=1
def zip_(d): n=int(d*SR);t=np.linspace(0,1,n);return bp(rng.standard_normal(n),700,3500)*(.5+.5*np.sign(np.sin(2*np.pi*30*t*d)))*np.sin(np.pi*np.minimum(1,t*1.02))*.5
def moo(f=180,d=.35): n=int(d*SR);t=np.linspace(0,1,n);return lp(tone(f*(1+.25*np.sin(np.pi*t)),d,'saw'),900)*np.sin(np.pi*t)*.6
add(boom(1.1),0,.95);add(chime(1046.5),.02,.2);add(boom(.8),.75,.7);add(moo(150,.45),1.5,.3)
add(whoosh(.5),C['gifts']-.25,.7);clicks(C['gifts']-.1,C['gifts']+.4,18)
for i in range(6): add(pop(330+i*60),C['gifts']+.7+i*.24,.5,(-1)**i*.4);add(boom(.4),C['gifts']+.7+i*.24,.35)
clicks(C['gifts']+.5,C['gifts']+2.1,14,.3);add(chime(1568),C['gifts']+2.1,.3);add(boom(.8),C['gifts']+2.1,.7);add(pop(500),C['gifts']+1.75,.4)
for c_ in (C['macro'],C['lapse'],C['chill']): add(whoosh(.5),c_-.25,.9)
for i in range(30): add(pop(380+i*22),C['pull']+(i+1)/30*(C['pull2']-C['pull']),.3,.5*(1-2*i/30));
add(zip_(C['pull2']-C['pull']),C['pull'],.35)
for i in range(13): a=C['knit']+(i+1)/13*(C['knit2']-C['knit']);add(click_(1900),a,.7);add(pluck(330*2**(-i/24),.2),a,.3)
add(boom(1),C['knit2'],.7);add(moo(120,.4),C['knit2']+.1,.4)
def stp(S,t):
    if t<=S[0][0]: return S[0][1]
    for a,b in zip(S,S[1:]):
        if t<b[0]: return a[1]+(b[1]-a[1])*(t-a[0])/(b[0]-a[0])
    return S[-1][1]
for S,e0 in ((C['m1'],C['lock']),(C['m2'],C['paid'])):
    last=0;t=S[0][0]
    while t<e0+.1:
        n=int(stp(S,t)+1e-6)
        if n>last: add(click_(1500+n*25),t,.55);add(pluck(392*2**(n/18 if S is C['m2'] else -n/60),.2),t,.28,((n%5)/2-1)*.5);last=n
        t+=1/240
    add(zip_(e0-S[0][0]),S[0][0],.18)
add(chime(1318.5),13.0,.2);add(moo(140,.4),13.2,.3);add(moo(420,.3),14.75,.45);add(boom(.8),14.7,.7)
add(riser(1.5),C['lock']-1.5,.5);add(boom(1.2),C['lock'],1)
for j,f in enumerate([392,370,349.2,311.1]): add(pluck(f,.5),C['lock']+.5+j*.18,.45)
add(pop(420),C['lock']+1.25,.45)
add(scratch(),C['redo']-.1,.5);clicks(C['redo'],C['redo']+.55,18);add(pop(640),C['redo']+.45,.5)
add(riser(1.4),C['paid']-1.4,.6);add(boom(1.2),C['paid'],1)
for j,f in enumerate([1046.5,1318.5,1568,2093]): add(chime(f),C['paid']+j*.06,.24)
add(pop(520),C['paid']+.55,.45)
t=C['chill']+.2
while t<C['loop']: add(click_(900),t,.16);t+=.055
add(chime(1568),C['chill']+.95,.25);clicks(C['loop'],T,20);add(riser(.6),T-.62,.5)
V=np.zeros(N)
for i,s in enumerate(C['vo']):
    v,sr=sf.read(f'vo/{i}.wav');v=resample_poly(v,SR,sr);a=int(s*SR);b=min(N,a+len(v));V[a:b]+=v[:b-a]
act=(np.abs(V)>.01).astype(float);w=int(.15*SR);act=np.clip(np.convolve(act,np.ones(w)/w,'same')*3,0,1)
mix=np.stack([L,R],1)*(1-.45*act)[:,None]*.75+(mus*lvl*(1-.7*act)*.7)[:,None]+(V*1.9)[:,None]
mix=np.tanh(mix*1.1);mix/=np.abs(mix).max()*1.05
wavfile.write('audio.wav',SR,(mix*32767).astype(np.int16));print('ok')
