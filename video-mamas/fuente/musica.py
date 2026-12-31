import numpy as np,subprocess,glob,os,re
D=os.environ['D'];SR=48000;N=int(12.6*SR);rng=np.random.default_rng(4)
def load(f):
    a=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy()
    i=np.argmax(np.abs(a)>.03*np.abs(a).max());a=a[max(0,i-48):];return a/np.abs(a).max()
nm=['C','Cs','D','Ds','E','F','Fs','G','Gs','A','As','B']
def bank(p):
    return {nm.index(m[1])+12*int(m[2])+12:f for f in glob.glob(f'{D}/{p}/package/*.mp3') if (m:=re.match(r'([A-G]s?)(\d)\.mp3',os.path.basename(f)))}
B={k:bank(f'tonejs-instrument-{v}-mp3') for k,v in dict(g='guitar-acoustic',b='bass-electric',p='piano').items()};C={}
def note(k,n):
    if (k,n) not in C:
        m=min(B[k],key=lambda q:abs(q-n));a=load(B[k][m]);r=2**((n-m)/12)
        C[k,n]=np.interp(np.arange(0,len(a)-1,r),np.arange(len(a)),a)
    return C[k,n]
bus={k:np.zeros((N,2)) for k in 'gbps'}
def put(b,a,t,v,pan=0,dur=None):
    i=int(max(0,t)*SR);a=a[:N-i].copy()
    if dur:
        d=int(dur*SR)
        if len(a)>d: a=a[:d]; f=min(d,int(.05*SR)); a[-f:]*=np.linspace(1,0,f)
    bus[b][i:i+len(a),0]+=a*v*np.cos((pan+1)*np.pi/4);bus[b][i:i+len(a),1]+=a*v*np.sin((pan+1)*np.pi/4)
q=.6
ch=[([43,47,50,55,59,67],31),([40,47,52,55,59,64],28),([48,52,55,60,64],36),([50,57,62,66],38),([43,47,50,55,59,67],31)]
pat=[(0,1,1),(1,.75,1),(1.5,.55,-1),(2.5,.7,-1),(3,.85,1),(3.5,.55,-1)]
for bar,(c,root) in enumerate(ch):
    pp=pat if bar<4 else [(0,1,1)]
    for j,(bt,v,d) in enumerate(pp):
        nx=(pp[j+1][0] if j+1<len(pp) else 4 if bar<4 else 9)
        o=c if d>0 else c[::-1][:4]
        for side,pan in ((0,-.55),(.011,.55)):
            for i,n in enumerate(o): put('g',note('g',n),(bar*4+bt)*q+i*.011+side+rng.uniform(0,.004),v*.3*rng.uniform(.85,1),pan,(nx-bt)*q+.03)
    for bt,n in ([(0,root),(1.5,root),(2.5,root+7),(3,root)] if bar<4 else [(0,root)]): put('b',note('b',n),(bar*4+bt)*q,.8,0,.5 if bar<4 else 2.6)
# piano: acompaña lo que pasa en pantalla
for t,n,v in [(0,79,.5),(.3,74,.35),(.6,76,.35),(1.2,83,.6),(2.4,76,.45),(3.0,79,.5),(3.6,83,.6),(3.9,86,.45),(4.8,84,.6),(5.1,79,.5),(5.7,76,.35),(6.0,79,.4),(6.6,84,.45),
  (7.2,74,.5),(7.8,78,.45),(7.95,81,.45),(8.1,86,.5),(8.7,81,.5),(9.0,83,.5),(9.3,86,.5),(9.6,91,.6),(9.6,79,.45),(10.2,95,.45)]:
    put('p',note('p',n),t,v*.75,.15)
s=lambda f:load(f'{D}/supersonic-scsynth-samples/package/samples/{f}.flac')
sn,k,cy=s('perc_snap'),s('drum_bass_soft'),s('drum_splash_soft')
for b in range(16):
    if b%2: put('s',sn,b*q,.45,.2)
    if b%4==0 or b%4==2: put('s',k,b*q,.6)
put('s',k,9.6,.7);put('s',cy,4.8,.22,-.2);put('s',cy,9.6,.2,.2);put('s',sn,10.2,.4)
g={'g':.75,'b':.55,'p':.8,'s':.8}
for z in bus: print(z,np.sqrt((bus[z]**2).mean())*g[z])
dry=sum(bus[z]*g[z] for z in bus)
# sala chica
L=int(1.1*SR);ir=rng.normal(size=(L,2))*np.exp(-np.arange(L)/SR*6)[:,None];ir/=np.sqrt((ir**2).sum(0))
snd=bus['p']*.8+bus['g']*.5+bus['s']*.4;F=2**21
wet=np.fft.irfft(np.fft.rfft(snd,F,axis=0)*np.fft.rfft(ir,F,axis=0),F,axis=0)[:N]
m=(dry+.16*wet)[:12*SR];f=int(1.1*SR);m[-f:]*=(np.linspace(1,0,f)**1.5)[:,None]
m=np.tanh(m/np.abs(m).max()*1.6)*.8
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(SR),'-ac','2','-i','-','m.wav'],input=m.astype(np.float32).tobytes(),check=True)
