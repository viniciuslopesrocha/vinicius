import json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
S='/tmp/claude-0/-home-user-vinicius/b8a44f5a-3c28-53c2-9f8c-53585d2e412f/scratchpad/build/'
C=json.load(open(S+'cues.json')); SR=48000; DUR=C['end']+0.6; N=int(DUR*SR)
rng=np.random.default_rng(7)
def lp(x,f,o=2): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def env_exp(n,tau): return np.exp(-np.arange(n)/(tau*SR))
def note(m): return 440*2**((m-69)/12)
def add(buf,x,t,g=1.0,pan=0.0):
    i=int(t*SR); 
    if i>=N: return
    x=x[:N-i]; l=np.sqrt(0.5*(1-pan)); r=np.sqrt(0.5*(1+pan))
    buf[i:i+len(x),0]+=x*g*l*1.41; buf[i:i+len(x),1]+=x*g*r*1.41
def saw(f,n,ph=0):
    t=np.arange(n)/SR; return 2*((t*f+ph)%1)-1
# ---------- instruments
def kick():
    n=int(0.45*SR); t=np.arange(n)/SR; f=45+80*np.exp(-t/0.035); ph=2*np.pi*np.cumsum(f)/SR
    x=np.sin(ph)*env_exp(n,0.16); x[:200]+=rng.standard_normal(200)*0.3*np.linspace(1,0,200); return np.tanh(1.6*x)*0.9
def clap():
    n=int(0.3*SR); x=bp(rng.standard_normal(n),900,3500)
    e=np.zeros(n)
    for d in [0,0.011,0.022]: i=int(d*SR); e[i:]+=env_exp(n-i,0.006 if d<0.02 else 0.08)
    return x*e*0.6
def hat(open_=False):
    n=int((0.18 if open_ else 0.05)*SR); return hp(rng.standard_normal(n),7000)*env_exp(n,0.05 if open_ else 0.012)*0.35
def supersaw(f,n,cut=1800):
    x=sum(saw(f*(1+d),n,rng.random()) for d in [-0.012,-0.006,0,0.006,0.012])/5
    return lp(x,cut,4)
def pad_chord(ms,n,cut=1500):
    x=sum(supersaw(note(m),n,cut) for m in ms)/len(ms)
    a=int(0.25*SR); e=np.ones(n); e[:a]=np.linspace(0,1,a); e[-a:]=np.linspace(1,0,a); return x*e
def pluck(m,dur=0.22):
    n=int(dur*SR); x=saw(note(m),n)*0.6+np.sin(2*np.pi*note(m)*2*np.arange(n)/SR)*0.3
    x=lp(x,3200)*env_exp(n,0.07); return x
def sub(m,n):
    t=np.arange(n)/SR; x=np.sin(2*np.pi*note(m)*t); a=int(0.01*SR); e=np.ones(n); e[:a]=np.linspace(0,1,a); e[-a:]=np.linspace(1,0,a); return x*e
# ---------- sfx
def whoosh(d=0.6,up=True):
    n=int(d*SR); x=rng.standard_normal(n); out=np.zeros(n); seg=int(0.02*SR)
    for i in range(0,n,seg):
        p=i/n; f=(300+5000*p) if up else (5000-4700*p)
        out[i:i+seg]=bp(x[max(0,i-2000):i+seg],max(80,f*0.6),min(20000,f*1.4))[-len(out[i:i+seg]):]
    e=np.sin(np.pi*np.linspace(0,1,n))**2; return out*e*0.9
def impact(big=True):
    n=int((2.2 if big else 0.9)*SR); t=np.arange(n)/SR
    f=30+90*np.exp(-t/0.08); b=np.sin(2*np.pi*np.cumsum(f)/SR)*env_exp(n,0.45 if big else 0.18)
    nz=lp(rng.standard_normal(n),2500)*env_exp(n,0.12)*0.5
    return np.tanh(1.8*(b+nz))*0.9
def riser(d=1.4):
    n=int(d*SR); t=np.arange(n)/SR; f=200*2**(t/d*3); s=np.sin(2*np.pi*np.cumsum(f)/SR)*0.25
    nz=hp(rng.standard_normal(n),2000)*0.3; e=(t/d)**2; return (s+nz)*e
def tick(f=2600,d=0.025): n=int(d*SR); return np.sin(2*np.pi*f*np.arange(n)/SR)*env_exp(n,0.006)*0.5
def pop(f=900):
    n=int(0.09*SR); t=np.arange(n)/SR; ff=f*(1+1.5*np.exp(-t/0.01)); return np.sin(2*np.pi*np.cumsum(ff)/SR)*env_exp(n,0.025)*0.6
def ding(m=88):
    n=int(0.9*SR); t=np.arange(n)/SR; x=(np.sin(2*np.pi*note(m)*t)+0.4*np.sin(2*np.pi*note(m+12)*t)+0.2*np.sin(2*np.pi*note(m+19)*t))*env_exp(n,0.22); return x*0.35
def glitch(d=0.35):
    n=int(d*SR); x=np.zeros(n); seg=int(0.03*SR)
    for i in range(0,n,seg): x[i:i+seg]=(rng.standard_normal(min(seg,n-i))*0.4 if rng.random()<0.5 else np.sign(np.sin(2*np.pi*rng.integers(80,900)*np.arange(min(seg,n-i))/SR))*0.25)
    return bp(x,200,6000)*0.8
def buzz(d=0.35):
    n=int(d*SR); x=np.sign(np.sin(2*np.pi*110*np.arange(n)/SR)); return lp(x,1200)*env_exp(n,0.2)*0.35
def type_clicks(t0,t1,buf,g=0.25):
    t=t0
    while t<t1: add(buf,hp(rng.standard_normal(int(0.012*SR)),3000)*env_exp(int(0.012*SR),0.003),t,g*rng.uniform(0.6,1)); t+=rng.uniform(0.05,0.1)
def tapestop(d=0.5):
    n=int(d*SR); t=np.arange(n)/SR; f=220*(1-t/d)**2+20; return lp(saw(1,1)*0+np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)),900)*(1-t/d)*0.3
# reverb IR
irn=int(1.6*SR); IR=rng.standard_normal((irn,2))*np.exp(-np.arange(irn)/(0.35*SR))[:,None]; IR[0]=1
def reverb(x,wet=0.2):
    y=np.stack([fftconvolve(x[:,c],IR[:,c])[:len(x)] for c in range(2)],1); y/=np.abs(y).max()+1e-9; return x*(1-wet)+y*wet*np.abs(x).max()
# ---------- arrangement
BPM=104; beat=60/BPM; bar=4*beat
mus=np.zeros((N,2)); sfx=np.zeros((N,2))
prog=[[57,60,64],[53,57,60],[48,55,64],[55,59,62]]  # Am F C G
roots=[33,29,36,31]
drop=C['caminho']; brk_start=C['collapse']; cta=C['cta']; end=C['end']
# hook section 0..brk_start: tension pulse (no full drums), 8th sub pulse + hats busier in chaos
t=0.0; i=0
while t<brk_start-0.1:
    b=int(t/bar)%4
    add(mus,sub(roots[b]+12,int(beat*0.45*SR))*env_exp(int(beat*0.45*SR),0.1),t,0.35)
    if t>=C['normal']: add(mus,hat(),t+beat/2,0.6,0.3); add(mus,hat(),t+beat/4,0.25,-0.3); add(mus,hat(),t+3*beat/4,0.25,-0.3)
    else: add(mus,hat(),t+beat/2,0.45,0.2)
    t+=beat/2 if t<C['normal'] else beat/2; i+=1
# chaos arps (dissonant) during L3-L4
t=C['normal']; k=0; arp=[69,72,76,75,70,73]
while t<brk_start-0.2: add(mus,pluck(arp[k%6]+(12 if k%5==0 else 0),0.15),t,0.22,(-0.6 if k%2 else 0.6)); t+=beat/4; k+=1
# pad drone in hook
n=int((brk_start)*SR); add(mus,lp(pad_chord([45,52,57],n,900),900),0,0.25)
# break: filtered pad only
n=int((drop-brk_start)*SR); add(mus,lp(pad_chord([53,57,60],n,700),600),brk_start,0.22)
# main groove from drop to end
t=drop; step=0
while t<end-0.9:
    b=int((t-drop)/bar)%4; inbar=((t-drop)%bar)/beat
    add(mus,kick(),t,0.85)
    if int(round(inbar))%2==1: add(mus,clap(),t,0.55)
    add(mus,hat(),t+beat/2,0.45,0.25); add(mus,hat(True) if step%4==3 else hat(),t+beat*0.75,0.2,-0.25)
    t+=beat; step+=1
t=drop; c=0
while t<end-0.9:
    n=int(bar*SR); add(mus,pad_chord(prog[c%4],n,2000 if t>cta else 1500),t,0.28)
    # sub with sidechain-ish envelope per beat
    sb=sub(roots[c%4],n); duck=np.ones(n)
    for q in range(4): s0=int(q*beat*SR); m=min(int(0.18*SR),n-s0); duck[s0:s0+m]=np.linspace(0.15,1,m)
    add(mus,sb*duck,t,0.5)
    # pluck arpeggio 8ths
    ms=prog[c%4]
    for q in range(8): add(mus,pluck(ms[q%3]+12+(12 if q in(3,7) else 0)),t+q*beat/2,0.16,(-0.4 if q%2 else 0.4))
    t+=bar; c+=1
# final hit + tail
add(mus,impact(),end-0.95,0.45)
mus=reverb(mus,0.18)
# ---------- SFX placement
add(sfx,impact(),0.0,0.7); add(sfx,whoosh(0.5,False),0.0,0.5)
for j in range(22): add(sfx,tick(2200+j*40),0.35+j*0.08,0.18,(-0.3 if j%2 else 0.3))
add(sfx,whoosh(0.7,False),C['q']-0.1,0.4)
type_clicks(C['q']+0.35,C['q']+1.5,sfx)
add(sfx,glitch(),C['passo'],0.55); add(sfx,tapestop(0.45),C['passo']+0.2,0.5)
for j,tc in enumerate(C['chips']): add(sfx,pop(700+j*120),tc,0.55,(-0.4+j*0.27))
for j in range(12): add(sfx,pop(rng.uniform(600,1500)),C['chaos']+j*0.11,0.3,rng.uniform(-0.8,0.8))
add(sfx,riser(0.8),C['info']-0.1,0.35); add(sfx,buzz(),C['nodir'],0.6)
add(sfx,whoosh(0.9,False),C['collapse'],0.45)
add(sfx,riser(1.3),C['caminho']-1.3,0.45); add(sfx,impact(),C['caminho'],0.85); add(sfx,whoosh(0.5),C['caminho']-0.25,0.35)
add(sfx,whoosh(0.6),C['brand']-0.2,0.4); add(sfx,ding(93),C['brand']+0.3,0.35)
add(sfx,tick(1800,0.04),C['zero'],0.5)
for k_,m in [('step1',86),('step2',88),('step3',91)]: add(sfx,whoosh(0.5),C[k_]-0.2,0.35); add(sfx,ding(m),C[k_]+0.05,0.4)
add(sfx,pop(1100),C['saas'],0.4); add(sfx,pop(1300),C['assin'],0.4)
type_clicks(C['step2']+0.5,C['step2']+1.9,sfx); add(sfx,riser(0.6),C['ia']-0.4,0.25); add(sfx,ding(95),C['semprog'],0.3)
for j in range(3): add(sfx,pop(900+j*200),C['lista']+0.1+j*0.18,0.45)
add(sfx,ding(91),C['afiliar'],0.35)
add(sfx,whoosh(0.6),C['phone']-0.2,0.45); add(sfx,pop(1000),C['celular'],0.45); add(sfx,pop(1250),C['imediato'],0.45)
add(sfx,whoosh(0.5),C['price']-0.15,0.35); add(sfx,ding(96),C['valor'],0.4); add(sfx,pop(1100),C['garantia'],0.45)
add(sfx,whoosh(0.6),C['cta']-0.2,0.4); type_clicks(C['cta']+0.6,C['cta']+1.8,sfx,0.2); add(sfx,tick(1500,0.05),C['conheca'],0.7); add(sfx,ding(93),C['conheca']+0.05,0.35)
add(sfx,whoosh(0.5),C['bio']-0.2,0.3)
for x,name in [(mus,'music'),(sfx,'sfx')]:
    x=x/ (np.abs(x).max()+1e-9)*0.89; sf.write(S+name+'.wav',x.astype(np.float32),SR)
print('ok',DUR)
