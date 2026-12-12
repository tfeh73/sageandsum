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
# ---- music bed (120 bpm)
B=.5; chords=[[220,261.6,329.6],[174.6,220,261.6],[261.6,329.6,392],[196,246.9,293.7]]; bass=[55,43.65,65.41,49]
def music_level(t):
    if t<4: return .55
    if 13.45<=t<13.6: return 0
    if t>=24.0: return .35
    return 1
bar_t=0.0; ci=0
while bar_t<T:
    lvl=music_level(bar_t+.01)
    if lvl>0: add(pad(chords[ci%4],2.0),bar_t,.32*(.6 if bar_t<4 or bar_t>=19 else 1))
    if 4<=bar_t<19 or bar_t>=19.5 and bar_t<24:
        add(lp(tone(bass[ci%4],2.0,'saw'),300)*env(int(2*SR),.01,2,1.5),bar_t,.45)
    bar_t+=2.0; ci+=1
t=0.0
while t<T-.01:
    lvl=music_level(t); b=round(t/B)
    if lvl>0:
        if t<4: add(hat(.03),t,.5)                           # ticking clock in hook
        else:
            busy=4<=t<19
            if b%2==0 and (busy or t>=19.5): add(kick(),t,.8*lvl)
            if b%2==1 and busy: add(snare(),t,.35*lvl)
            add(hat(),t+B/2,.5*lvl)
            if 11<=t<15.5: add(hat(),t+B/4,.35); add(hat(),t+3*B/4,.35)
    t+=B/2 if t<4 else B
# ---- sfx
for k,tp in enumerate([C['pops'][0],C['pops'][0]+.08,C['pops'][1],C['pops'][1]+.08,C['pops'][1]+.16]): add(pop(500+k*90),tp,.5)
add(whoosh(.5),C['cardsIn'],.5,-.6); add(whoosh(.5),C['cardsIn']+.12,.5,.6)
add(boom(.5)[:int(.5*SR)],C['vs'],.6); add(pop(900),C['vs'],.4)
add(pluck(523.3),C['easy'],.35); add(pluck(659.3),C['easy']+.12,.35)
add(whoosh(.7),2.9,.8); add(boom(.6),3.55,.5)
for d,td in enumerate(C['days'],start=1):
    add(pop(330*2**((d-1)/12)),td,.38 if d<28 else .5)
add(scratch(),C['st10'],.5); add(scratch(),C['st20'],.5)
for hb in np.arange(12.2,13.5,.55): add(heartbeat(),hb,.6); add(heartbeat(),hb+.18,.4)
add(riser(1.5),12.05,.7)
add(boom(1.2),C['days'][27],1.0); add(chime(1318.5),C['days'][27],.25)
add(whoosh(.6),C['days'][28]-.1,.6); add(whoosh(.6),C['days'][29]-.1,.7)
add(whoosh(.5,False),C['reveal'],.6)
for tt in np.arange(C['reveal']+.1,C['lock'],.05): add(hat(.02),tt,.6)
add(boom(1.3),C['lock'],1.0)
for k in range(28):
    tt=C['lock']+rng.random()*1.6; add(chime(1000+rng.random()*2200),tt,.12*(1-(tt-C['lock'])/2),rng.uniform(-.8,.8))
add(pop(700),C['line1'],.4); add(pop(800),C['line2'],.4)
add(whoosh(.6),C['wipe'],.7)
for k in range(12): add(hat(.02),C['pct']+k*.05,.5)
add(kick(),C['last3'],.8); add(pop(1000),C['last3'],.4)
scale=[261.6,293.7,329.6,392,440]
for i in range(30):
    f=scale[i%5]*2**(i//5); f=min(f,2400)
    add(pluck(f,.25),C['bars'][0]+i*(C['bars'][1]-C['bars'][0])/30,.18+.15*(i>=27))
for i in range(6): add(pop(500+i*60),C['lesson']+i*.13,.25)
add(pop(600),C['question']+.1,.5); add(riser(.9)[::-1]*.0+riser(.9),C['T']-.9,.25)
# ---- master
mix=np.stack([L,R],1); mix=np.tanh(mix*1.2); mix/=np.max(np.abs(mix))*1.12
wavfile.write('audio.wav',SR,(mix*32767).astype(np.int16)); print('ok',mix.shape)
