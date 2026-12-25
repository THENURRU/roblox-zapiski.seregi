import os, numpy as np, json, soundfile as sf
D=os.path.dirname(os.path.abspath(__file__))
SR=44100
TL=json.load(open(f'{D}/timeline.json'))
T=TL['total']+0.5
N=int(T*SR)
rng=np.random.default_rng(3)
def t_(d): return np.arange(int(d*SR))/SR
def env(n,a=0.005,r=0.1):
    e=np.ones(n);ai=int(a*SR);ri=int(r*SR)
    if ai>0:e[:ai]=np.linspace(0,1,ai)
    if ri>0 and ri<n:e[-ri:]*=np.linspace(1,0,ri)
    return e
def lp(x,k):  # simple one-pole lowpass, k in (0,1)
    y=np.zeros_like(x);acc=0.0
    for i in range(len(x)):
        acc+=k*(x[i]-acc);y[i]=acc
    return y
def lpf(x,cut):
    # FFT lowpass
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);X[f>cut]=0;return np.fft.irfft(X,len(x))
def bpf(x,lo,hi):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);X[(f<lo)|(f>hi)]=0;return np.fft.irfft(X,len(x))
def add(buf,s,at,g=1.0):
    i=int(at*SR)
    if i<0: s=s[-i:];i=0
    if i>=len(buf): return
    j=min(len(buf),i+len(s));buf[i:j]+=s[:j-i]*g

# ---------------- MUSIC ----------------
bpm=120;beat=60/bpm
mus=np.zeros(N)
def note(f,d,typ='pluck',g=0.3):
    t=t_(d)
    if typ=='pluck':
        s=(np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*2*f*t)+0.25*np.sin(2*np.pi*3*f*t))*np.exp(-t*7)
    elif typ=='bass':
        s=(np.sin(2*np.pi*f*t)+0.3*np.sign(np.sin(2*np.pi*f*t))*0.3)*np.exp(-t*3)
    elif typ=='bell':
        s=(np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*2.76*f*t))*np.exp(-t*4)
    return s*env(len(t),0.003,0.03)*g
def hz(m): return 440*2**((m-69)/12)
chords=[[60,64,67],[55,59,62],[57,60,64],[53,57,60]]  # C G Am F
bassn=[36,43,45,41]
melody=[72,76,79,76, 74,71,74,79, 76,72,76,81, 77,72,77,74]
nbars=int(T/(4*beat))+1
for bar in range(nbars):
    t0=bar*4*beat;c=chords[bar%4]
    # pluck arpeggio 8ths
    for k in range(8):
        add(mus,note(hz(c[k%3]+(12 if k%4==3 else 0)),0.35,'pluck',0.10),t0+k*beat/2)
    add(mus,note(hz(bassn[bar%4]),beat*1.8,'bass',0.28),t0);add(mus,note(hz(bassn[bar%4]),beat*1.8,'bass',0.22),t0+2*beat)
    if bar%2==1 or bar>=4:
        for k in range(4):
            m=melody[(bar*4+k)%16]
            add(mus,note(hz(m),0.4,'bell',0.07),t0+k*beat)
    # drums
    for k in range(4):
        tt=t_(0.18);kick=np.sin(2*np.pi*(55+90*np.exp(-tt*30))*tt)*np.exp(-tt*14)*0.55
        if k in (0,2): add(mus,kick,t0+k*beat)
        if k in (1,3):
            sn=bpf(rng.standard_normal(int(0.15*SR)),900,6000)*np.exp(-t_(0.15)*25)*0.25;add(mus,sn,t0+k*beat)
    for k in range(8):
        hh=bpf(rng.standard_normal(int(0.04*SR)),7000,14000)*np.exp(-t_(0.04)*90)*0.10;add(mus,hh,t0+k*beat/2)
# end fade
mus[-int(1.5*SR):]*=np.linspace(1,0,int(1.5*SR))

# ---------------- SFX ----------------
sfx=np.zeros(N)
S=TL['shots']
st=lambda i,lt: S[i]['start']+lt
def snap():
    t=t_(0.35)
    click=bpf(rng.standard_normal(len(t)),2000,9000)*np.exp(-t*80)*0.7
    thunk=np.sin(2*np.pi*(180+200*np.exp(-t*40))*t)*np.exp(-t*25)*0.6
    spark=(np.sin(2*np.pi*1568*t)+np.sin(2*np.pi*2093*t))*np.exp(-t*12)*0.12*(t>0.04)
    return click+thunk+spark
def rise(d=0.5):
    t=t_(d);f=400+900*(t/d)**2;ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*0.08*env(len(t),0.05,0.05)
def ratchet(d):
    out=np.zeros(int(d*SR))
    for k in np.arange(0,d,0.07):
        c=bpf(rng.standard_normal(int(0.03*SR)),1500,7000)*np.exp(-t_(0.03)*150)*0.35;add(out,c,k)
    return out
def whoosh(d=0.6,lo=300,hi=3000,g=0.4):
    n=rng.standard_normal(int(d*SR));t=t_(d)
    e=np.sin(np.pi*t/d)**2
    return bpf(n,lo,hi)*e*g
def roar(d,g=0.35):
    n=rng.standard_normal(int(d*SR));r=lpf(n,900)*1.5+bpf(n,900,3500)*0.4
    t=t_(d);r*=(1+0.15*np.sin(2*np.pi*31*t));return r*env(len(t),0.15,0.3)*g
def crash():
    t=t_(1.0);n=rng.standard_normal(len(t))
    s=bpf(n,200,6000)*np.exp(-t*6)*0.9+np.sin(2*np.pi*(70+60*np.exp(-t*20))*t)*np.exp(-t*8)*0.9
    for k in range(6):
        add(s,np.sin(2*np.pi*(500+k*90)*t_(0.08))*np.exp(-t_(0.08)*50)*0.4,0.05+k*0.09)
    return s
def boing(f0=180,d=0.5,g=0.5):
    t=t_(d);f=f0*(1+0.6*np.sin(2*np.pi*12*t)*np.exp(-t*5))*(1+t*1.5);ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-t*5)*g
def slide_down(d=0.7,g=0.3):
    t=t_(d);f=1400*np.exp(-t*2.5);ph=2*np.pi*np.cumsum(f)/SR;return np.sin(ph)*env(len(t),0.02,0.1)*g
def bell(f=1320,g=0.35):
    t=t_(1.0);return (np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*2.4*f*t))*np.exp(-t*4)*g
def sputter(d):
    out=np.zeros(int(d*SR))
    for k in np.arange(0,d,0.22):
        b=lpf(rng.standard_normal(int(0.12*SR)),500)*np.exp(-t_(0.12)*20)*1.5;add(out,b,k+rng.random()*0.04)
    return out
def fwoomp():
    t=t_(0.8);return lpf(rng.standard_normal(len(t)),600)*np.sin(np.pi*t/0.8)**1.5*1.2
def chime():
    out=np.zeros(int(1.2*SR))
    for k,m in enumerate([84,88,91,96]): add(out,note(hz(m),0.6,'bell',0.25),k*0.08)
    return out
def fanfare():
    out=np.zeros(int(2.2*SR))
    for k,m in enumerate([67,72,76]): add(out,note(hz(m),0.25,'pluck',0.35),k*0.12)
    for m in [72,76,79,84]: add(out,note(hz(m),1.6,'pluck',0.22)+note(hz(m),1.6,'bell',0.1),0.4)
    pop=bpf(rng.standard_normal(int(0.2*SR)),800,8000)*np.exp(-t_(0.2)*30)*0.8;add(out,pop,0.0)
    return out
def kaching():
    out=np.zeros(int(1.0*SR));t=t_(0.9)
    add(out,bpf(rng.standard_normal(int(0.1*SR)),2000,8000)*np.exp(-t_(0.1)*40)*0.5,0)
    add(out,(np.sin(2*np.pi*2637*t)+np.sin(2*np.pi*3520*t))*np.exp(-t*5)*0.25,0.08)
    return out
def wahwah():
    out=np.zeros(int(2.2*SR))
    for k,m in enumerate([58,57,56]):
        t=t_(0.45);f=hz(m);s=(np.sign(np.sin(2*np.pi*f*t))*0.3+np.sin(2*np.pi*f*t))*env(len(t),0.03,0.1);add(out,lpf(s,1500)*0.25,k*0.45)
    t=t_(1.0);f=hz(55)*(1+0.03*np.sin(2*np.pi*6*t));ph=2*np.pi*np.cumsum(f)/SR;s=(np.sin(ph)+0.3*np.sign(np.sin(ph)))*env(len(t),0.03,0.4)
    add(out,lpf(s,1500)*0.25,1.35);return out
def nom():
    out=np.zeros(int(0.6*SR))
    for k in range(3): add(out,boing(320+k*40,0.12,0.25),k*0.14)
    return out
def wind(d,g=0.18):
    n=rng.standard_normal(int(d*SR));t=t_(d);return bpf(n,300,1800)*(0.6+0.4*np.sin(2*np.pi*0.7*t))*env(len(t),0.2,0.3)*g

def honk():
    out=np.zeros(int(0.9*SR))
    for k,(st,d) in enumerate([(0,0.18),(0.25,0.5)]):
        t=t_(d);s=(np.sign(np.sin(2*np.pi*370*t))*0.5+np.sign(np.sin(2*np.pi*466*t))*0.5)*env(len(t),0.01,0.05);add(out,lpf(s,3000)*0.35,st)
    return out
def crowd(d,g=0.25):
    n=rng.standard_normal(int(d*SR));t=t_(d);return bpf(n,400,3000)*(0.7+0.3*np.sin(2*np.pi*1.3*t))*env(len(t),0.3,0.5)*g
def scrub(d):
    t=t_(d);n=rng.standard_normal(len(t));return bpf(n,1500,6000)*(0.5+0.5*np.sin(2*np.pi*4.5*t))**2*0.25
def crunch():
    t=t_(0.5);return bpf(rng.standard_normal(len(t)),150,4000)*np.exp(-t*9)*0.9+np.sin(2*np.pi*60*t)*np.exp(-t*10)*0.6
def blub(n=6,d=1.2):
    out=np.zeros(int(d*SR))
    for k in range(n):
        f0=300+rng.random()*500;t=t_(0.09);sw=np.sin(2*np.pi*(f0*t+f0*4*t*t))*env(len(t),0.005,0.04)*0.25;add(out,sw,rng.random()*(d-0.1))
    return out
def splash_s():
    t=t_(1.0);return lpf(rng.standard_normal(len(t)),2500)*np.exp(-t*4)*0.8
def ping():
    t=t_(1.2);return np.sin(2*np.pi*1150*t)*np.exp(-t*3.5)*0.35
def bonk():
    t=t_(0.6);return (np.sin(2*np.pi*190*t)+0.6*np.sin(2*np.pi*523*t))*np.exp(-t*7)*0.7
def blower(d):
    t=t_(d);n=rng.standard_normal(len(t));return bpf(n,300,4000)*0.35*env(len(t),0.1,0.2)+np.sin(2*np.pi*95*t)*0.12
def rain_s(d):
    t=t_(d);return bpf(rng.standard_normal(len(t)),1500,8000)*0.18*env(len(t),0.3,0.3)
def squeak(d):
    t=t_(d);return np.sin(2*np.pi*(1600+500*np.sin(2*np.pi*7*t))*t)*0.08*env(len(t),0.02,0.05)
def jet(d):
    t=t_(d);n=rng.standard_normal(len(t));return (bpf(n,200,6000)*0.5+np.sin(2*np.pi*(300+t*80)*t)*0.08)*env(len(t),0.3,0.3)
# hook
add(sfx,whoosh(0.5,500,5000,0.35),0.0)
snaps=[(0,1.8),(2,1.0),(2,1.9),(3,3.6),(4,3.0),(4,3.7),(5,3.4),(6,2.8),(7,2.4),(8,1.0),(8,2.9)]
for i,lt in snaps:
    add(sfx,rise(0.5),st(i,lt-0.55),0.8);add(sfx,snap(),st(i,lt),0.9)
add(sfx,ratchet(1.8),st(0,0.6),0.6);add(sfx,blower(S[0]['dur']-3.0),st(0,3.0));add(sfx,whoosh(1.0,300,3000,0.4),st(0,3.6))
# S1
add(sfx,blower(1.9),st(1,0));add(sfx,crash()*0.7,st(1,1.8));add(sfx,whoosh(0.8,300,3000,0.4),st(1,1.9))
for k in range(6): add(sfx,bpf(rng.standard_normal(int(0.15*SR)),500,4000)*0.3,st(1,2.6+k*0.07))
for k in range(3): add(sfx,bell(2600+k*300,0.08),st(1,3.4+k*0.3))
# S2
add(sfx,chime(),st(2,2.3),0.35)
# S3 wobble
for k in range(8): add(sfx,squeak(0.25),st(3,k*0.42))
add(sfx,boing(260,0.4,0.3),st(3,3.9))
# S4 mailboxes
add(sfx,blower(2.6),st(4,0),0.6)
for i in range(5): add(sfx,crunch()*0.6,st(4,(30+i*4.5-0.8-27)/9))
add(sfx,slide_down(0.5,0.3),st(4,2.6))
# S5 slow -> jet
add(sfx,blower(3.4),st(5,0),0.3);add(sfx,wahwah(),st(5,1.0),0.4);add(sfx,jet(S[5]['dur']-3.7),st(5,3.7));add(sfx,whoosh(1.0,200,4000,0.5),st(5,4.2))
# S6
add(sfx,jet(S[6]['dur']),st(6,0));add(sfx,whoosh(0.6,1500,6000,0.3),st(6,2.6))
# S7 rain
add(sfx,rain_s(S[7]['dur']),st(7,0))
for k in range(3): add(sfx,squeak(0.2)*0.8,st(7,2.9+k*0.45))
# S8
add(sfx,chime(),st(8,3.3),0.5)
# S9 congrats
add(sfx,fanfare(),st(9,0.1),0.9);add(sfx,crowd(S[9]['dur'],0.25),st(9,0));add(sfx,jet(S[9]['dur'])*0.6,st(9,0))
# S10 race
add(sfx,jet(S[10]['dur']),st(10,0))
for k in range(4): add(sfx,whoosh(0.4,600,5000,0.35),st(10,1.2+k*0.62))
add(sfx,crowd(2.5,0.35),st(10,3.4));add(sfx,fanfare(),st(10,3.5),0.7)
# S11
add(sfx,crowd(3.4,0.3),st(11,0));add(sfx,chime(),st(11,0.5),0.5);add(sfx,wahwah(),st(11,2.2),0.7);add(sfx,whoosh(0.5,300,3000,0.3),st(11,3.35));add(sfx,boing(160,0.4,0.3),st(11,3.6))
# S12
add(sfx,boing(300,0.4,0.35),st(12,0.2));add(sfx,chime(),st(12,0.6),0.4)
# soft whoosh on cuts
for s in S[1:]: add(sfx,whoosh(0.35,800,6000,0.12),s['start']-0.17)

# ---------------- VOICE ----------------
vo=np.zeros(N)
for s in S:
    v,sr=sf.read(f"{D}/vo/l{s['i']:02d}.wav")
    if v.ndim>1: v=v.mean(1)
    if sr!=SR:
        x=np.arange(len(v))/sr;xi=np.arange(int(len(v)*SR/sr))/SR;v=np.interp(xi,x,v)
    add(vo,v,s['vo'])
# duck music under voice
venv=np.abs(vo);k=int(0.15*SR);venv=np.convolve(venv,np.ones(k)/k,'same');duck=1-0.55*np.clip(venv*12,0,1)
def norm(x,peak): return x/ (np.max(np.abs(x))+1e-9)*peak
mix=norm(vo,0.9)*1.0+norm(mus,0.9)*0.22*duck+norm(sfx,0.9)*0.45
mix=np.tanh(mix*1.1)/1.1
sf.write(f'{D}/mix_raw.wav',mix.astype(np.float32),SR)
print('ok',len(mix)/SR)
