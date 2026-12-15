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

eio=lambda x:(lambda x:4*x**3 if x<.5 else 1-(-2*x+2)**3/2)(min(1,max(0,x)))
S=C['stops']
def cups(t):
    if t<=S[0][0]: return 1
    for a,b in zip(S,S[1:]):
        if t<b[0]: return np.exp(np.log(a[1])+(np.log(b[1])-np.log(a[1]))*eio((t-a[0])/(b[0]-a[0])))
    return 260
# music: 104 bpm swingy cafe groove, jazzy chords with soft keys and a walking bass (new bed, not the fees one)
BPM=104;B=60/BPM
ch=[[261.6,329.6,392,493.9],[220,261.6,329.6,392],[293.7,349.2,440,523.3],[196,246.9,349.2,440]]
bass=[[65.4,82.4,98,110],[110,98,82.4,77.8],[73.4,87.3,110,87.3],[98,87.3,77.8,73.4]]
mus=np.zeros(N)
def madd(s,t,g=1.0):
    i=int(t*SR)
    if 0<=i<N: s=s[:N-i]*g; mus[i:i+len(s)]+=s
def keys(fs,d=.5):
    n=int(d*SR);t=np.arange(n)/SR;return sum(np.sin(2*np.pi*f*t+1.2*np.sin(2*np.pi*f*t)*np.exp(-t*9)) for f in fs)*np.exp(-t*4.5)*np.minimum(1,t/.004)/len(fs)
def brush(d=.12): n=int(d*SR); return bp(rng.standard_normal(n),2500,9000)*env(n,.015,d,5)*.5
b=0;t=0.0
while t<T:
    bar=(b//4)%4
    madd(lp(tone(bass[bar][b%4],B*.85,'tri'),500)*env(int(B*.85*SR),.006,B*.85,2.5),t,.75)
    if b%4==0: madd(keys(ch[bar],.9),t,.4)
    if b%4==1: madd(keys(ch[bar],.35),t+B*.66,.35)
    if b%4==3: madd(keys([f*1.0 for f in ch[bar]],.3),t,.28)
    if t>.3:
        madd(kick(),t,.45 if b%2==0 else 0); 
        if b%2==1: madd(brush(),t,.55)
        madd(hat(.04),t,.3);madd(hat(.03),t+B*.66,.22)
    t+=B;b+=1
lvl=np.ones(N)
def seg(a,b,v): lvl[int(a*SR):int(b*SR)]=v
seg(C['zoom']+.2,C['wipe'],0.12);seg(C['lock'],C['lock']+.25,.4);seg(T-.35,T,.6)
# sfx
add(boom(.7)[:int(.7*SR)],0,.8);add(pop(300),.02,.5)
add(whoosh(.4),1.6,.5);add(pop(700),1.8,.4);add(pop(900),2.3,.35)
add(pluck(1046,.4),C['price'],.35);add(pluck(1568,.4),C['price']+.09,.3)
# clink per cup while the stack grows (pitch climbs with height)
last=1;lt=0;t=1.75
while t<11.4:
    n=int(cups(t)+.001)
    if n>last and t-lt>.034:
        k=np.log(n)/np.log(260);add(pop(420+900*k),t,.28,((n*37)%11/5-1)*.5);last=n;lt=t
    t+=1/240
for a,b in zip(S,S[1:]):
    if b[1]>a[1]: add(whoosh(b[0]-a[0]+.15,False),a[0],.5);add(kick(),b[0]-.04,.55)
for i,tt in enumerate([3.9,5.55,7.4,9.05,11.15]): add(pop(520+i*60),tt+.05,.5)
add(tone(np.linspace(240,170,int(.35*SR)),.35,'saw')*env(int(.35*SR),.05,.35,3)*.25,7.75,.5)  # giraffe hum
add(boom(1.0),C['lock'],.8)
for j,f in enumerate([1046.5,1318.5,1568,2093]): add(chime(f),C['lock']+j*.06,.2)
add(whoosh(.5),C['zoom']-.1,.9);add(scratch(),C['wait']-.1,.45);add(boom(.8),C['wait'],.7)
for i in range(7): add(pluck(620+(i%2)*60,.1),C['wait']+.7+i*.1,.16)
add(whoosh(.6),C['wipe']-.1,.8);add(pop(500),C['wipe']+.35,.4)
for i in range(4): add(hat(.03),C['snip']-.45+i*.13,1.1);add(hp(tone(2600,.04),1500)*env(int(.04*SR),.001,.04),C['snip']-.45+i*.13,.2)
add(snare(),C['snip'],.8);add(whoosh(.6,False),C['snip']+.05,.5)
st=(C['mlock']-.15-C['months']-.2)/12
for i in range(12): add(pluck(523.25*2**([0,2,4,5,7,9,11,12,14,16,17,19][i]/12),.3),C['months']+.2+i*st,.35,(i%4-1.5)/2)
add(boom(.9),C['mlock'],.7)
for j,f in enumerate([1046.5,1318.5,1568,2093]): add(chime(f),C['mlock']+j*.05,.2)
add(whoosh(.5),C['split']-.05,.8)
for i in range(0,260,9): add(pop(500+i),C['split']+.25+i*.0045,.12,(i%26)/13-1)
add(boom(.7)[:int(.6*SR)],C['split']+.35,.6);add(chime(1568),C['split']+.6,.25);add(pop(400),C['split']+1.35,.5)
add(whoosh(.45),C['keep']-.05,.7)
for j,f in enumerate([784,987.8,1174.7]): add(pluck(f,.5),C['keep']+.25+j*.08,.35)
V=np.zeros(N)
for i,s in enumerate(C['vo']):
    v,sr=sf.read(f'vo/{i}.wav');v=resample_poly(v,SR,sr);a=int(s*SR);b=min(N,a+len(v));V[a:b]+=v[:b-a]
act=(np.abs(V)>.01).astype(float);w=int(.15*SR);act=np.clip(np.convolve(act,np.ones(w)/w,'same')*3,0,1)
mix=np.stack([L,R],1)*(1-.4*act)[:,None]*.8+(mus*lvl*(1-.7*act)*.75)[:,None]+(V*1.8)[:,None]
mix=np.tanh(mix*1.1);mix/=np.abs(mix).max()*1.05
wavfile.write('audio.wav',SR,(mix*32767).astype(np.int16));print('ok',last)
