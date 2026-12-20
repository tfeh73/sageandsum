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



# music: 124 bpm disco-funk, four on the floor, octave bass, clavinet stabs, brass hits (new bed)
B=60/124;mus=np.zeros(N)
def madd(s,t,g=1.0):
    i=int(t*SR)
    if 0<=i<N: s=s[:N-i]*g; mus[i:i+len(s)]+=s
def clav(f,d=.13): n=int(d*SR);return lp(tone(f,d,'saw')*.5+tone(2*f,d,'saw')*.25,3200)*env(n,.001,d,5)
def brass(fs,d=.28): n=int(d*SR);return lp(sum(tone(f*(1+x),d,'saw') for f in fs for x in(-.003,.003)),2600)*env(n,.012,d,3)/len(fs)
root=[55,55,73.4,65.4];ch=[[220,261.6,329.6],[220,261.6,392],[293.7,349.2,440],[261.6,329.6,392]]
pat=[1,0,0,1,0,1,0,0,1,0,1,0,0,1,0,1]
e=0;t=0.
while t<T:
    bar=(e//16)%4;k_=e%16
    if k_%4==0: madd(kick(),t,.8)
    if k_ in(4,12): madd(snare(),t,.5)
    if k_%4==2: madd(hat(.09),t,.8)
    else: madd(hat(.03),t,.35)
    if k_%2==0: madd(lp(tone(root[bar]*(2 if k_%4 else 1),B*.42,'saw'),700)*env(int(B*.42*SR),.003,B*.42,3),t,.75)
    if pat[k_]: madd(clav(ch[bar][(e*2)%3]*2),t,.28)
    if k_ in(0,) and bar%2==0: madd(brass(ch[bar]),t,.4)
    if k_==6 and bar==3: madd(brass([f*1.122 for f in ch[bar]]),t,.4)
    t+=B/4;e+=1
lvl=np.ones(N)
def seg(a,b,v): lvl[int(a*SR):int(b*SR)]=v
A=C['acts'];seg(C['dive'],C['dive']+.55,.15);seg(3.25,A[0][0]-.1,.5);seg(C['you']-.15,C['you']+.2,.1);seg(C['you']+.2,C['kick'],.45);seg(C['kick'],C['back']-.05,.2);seg(C['ny']-.15,C['ny']+.1,.1);seg(C['loop']-.1,C['loop']+.3,.15)
lvl=np.convolve(lvl,np.ones(1500)/1500,'same')
def growl(f=95,d=.45): n=int(d*SR);t=np.linspace(0,1,n);return lp(tone(f*(1.2-.4*t)*(1+.12*np.sin(2*np.pi*27*t*d)),d,'saw'),850)*np.sin(np.pi*t)**.6*.8
def slap(f): return np.pad(pop(f),(0,0))*.7
def squeal(f=700,d=.6): n=int(d*SR);t=np.linspace(0,1,n);return tone(f*(1+.6*np.sin(np.pi*t))*(1-.4*t),d,'tri')*np.sin(np.pi*t)*.35
add(boom(1.2),0,1);add(growl(80,.6),.05,.9);add(chime(784),.02,.15)
for i in range(7): add(pop(260),.35+i*.33,.35,.3)
add(scratch(),C['dive'],.7)
for i in range(16): add(pop(900-i*40),C['dive']+i*.03,.25,(-1)**i*.5)
add(whoosh(.7),C['dive'],.9)
for i in range(6): add(chime(1046.5*2**([0,2,4,5,7,9][i]/12)),3.5+(i+1)/6*1.25,.3,-.5+i*.2)
add(whoosh(.5,False),4.65,.8)
E_=[6]+C['ends']
for k,(a,b) in enumerate(A):
    add(whoosh(.45),a-.5,.6,.6);add(boom(.8),a,.7,.3);add(growl([78,150,110,190,230][k],.4),a-.1,.75,.4)
    n0,n1=E_[k],E_[k+1];step=max(1,round((n1-n0)/((b-a)*17)));m=n0
    while m<n1: u=(m-n0)/(n1-n0);add(slap(300+k*70+u*420),a+u*(b-a),.42,-.7+1.3*(m%31)/31);m+=step
    add(boom(.6),b,.5);add(chime([523,659,784,880,988][k]),b,.22)
add(chime(1568),13.95,.1);add(pop(380),14.1,.4);add(pop(380),14.25,.4)
y=C['you'];add(whoosh(.7),y-.1,.8)
for i in range(29): add(chime(523*2**([0,2,4,7,9][i%5]/12+i//5*.25)),y+.25+1.35*i/29,.13,-.7+1.4*i/29)
add(boom(.9),y+1.6,.7)
for f in(784,988,1175,1568): add(chime(f),y+1.6,.2)
for i in range(5): add(pop(500+(i%2)*120),21.55+i*.11,.45,.5-.1*i)
k=C['kick'];add(whoosh(.3),k-.12,.9);add(boom(1.2),k+.2,1);add(snare(),k+.2,.9);add(squeal(),k+.28,.8,.4);add(whoosh(1.0,False),k+.4,.5,.6)
for i in range(7): add(chime(784*2**([0,2,4,7,9,12,14][i]/12)),C['back']+i*.1,.3,.6-.1*i)
add(boom(.8),C['back']+.75,.6);add(pop(620),25.0,.5)
add(riser(.8),C['ny']-.8,.5);add(boom(1.2),C['ny'],.9)
for i in range(7):
    t0=C['ny']+i*.16;add(bp(rng.standard_normal(int(.5*SR)),400,5000)*env(int(.5*SR),.002,.5,6),t0,.45,(rnd_:=((i*37)%10/5-1)*.8))
    for q in range(8): add(hp(rng.standard_normal(int(.02*SR)),5000)*env(int(.02*SR),.001,.02),t0+.2+q*.05,.2,-rnd_)
add(scratch(),C['loop']-.12,.6);add(boom(1.3),C['loop']+.2,1);add(growl(70,.8),C['loop']+.2,1)
for i in range(22): add(slap(300+i*22),C['loop']+.35+(T-.15-C['loop']-.35)*i/22,.4,-.7+(i%6)*.25)
add(riser(.7),T-.72,.55)
V=np.zeros(N)
for i,s in enumerate(C['vo']):
    v,sr=sf.read(f'vo/{i}.wav');v=resample_poly(v,SR,sr);a=int(s*SR);b=min(N,a+len(v));V[a:b]+=v[:b-a]
act=(np.abs(V)>.01).astype(float);w=int(.15*SR);act=np.clip(np.convolve(act,np.ones(w)/w,'same')*3,0,1)
mix=np.stack([L,R],1)*(1-.45*act)[:,None]*.75+(mus*lvl*(1-.7*act)*.7)[:,None]+(V*1.9)[:,None]
mix=np.tanh(mix*1.1);mix/=np.abs(mix).max()*1.05
wavfile.write('audio.wav',SR,(mix*32767).astype(np.int16));print('ok')
