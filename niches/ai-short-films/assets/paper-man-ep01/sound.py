import numpy as np,wave
R=44100;N=int(R*33);t=np.arange(N)/R;o=np.zeros(N);g=np.random.default_rng(3)
def bp(x,lo,hi):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/R);return np.fft.irfft(F*np.exp(-((np.log2(np.maximum(f,1))-np.log2((lo*hi)**.5))/np.log2(hi/lo)*1.6)**2),len(x))
def put(s,x,a):
    i=int(s*R);n=min(len(x),N-i);o[i:i+n]+=a*x[:n]
def rustle(s,d,a,lo=1500,hi=7000):
    n=int(d*R);u=np.linspace(0,1,n);x=bp(g.normal(size=n),lo,hi);gr=np.interp(np.arange(n),np.arange(0,n+400,400),g.random(n//400+2)**3);x=x*gr*np.sin(np.pi*u)**.5;put(s,x/np.abs(x).max(),a)
def snap(s,a):
    n=int(.09*R);x=bp(g.normal(size=n),900,5000)*np.exp(-np.arange(n)/R*55);put(s,x/np.abs(x).max(),a)

def env(pts):x,y=zip(*pts);return np.interp(t,x,y)
def room(a,pts):
    x=bp(g.normal(size=N),60,500);return x/np.abs(x).max()*a*env(pts)
def thud(s,a,f=62):
    q=np.arange(int(.7*R))/R;put(s,np.sin(2*np.pi*f*q*(1-.25*q))*np.exp(-q*7),a);snap(s,a*.6)
def tone(s,f,a,d=2.4,k=2.2):
    q=np.arange(int(d*R))/R;put(s,sum(np.sin(2*np.pi*f*h*q)/h**2 for h in(1,2,3))*np.exp(-q*k)*np.minimum(1,q*200),a)
def drip(s,a):
    q=np.arange(int(.16*R))/R;put(s,np.sin(2*np.pi*(700*q+2600*q*q))*np.exp(-q*26),a)
def laugh(s0,s1,vol):
    for f0,ph in((150,0),(215,.12)):
        s=s0+ph
        while s<s1:
            for k in range(5):
                n=int(.1*R);q=np.arange(n)/R;f=f0*(1.15-.05*k);x=sum(np.sin(2*np.pi*f*h*q)/h*(1+2*np.exp(-((f*h-750)/300)**2)) for h in range(1,14))+.4*g.normal(size=n)
                x=bp(x,250,1700)*np.sin(np.pi*np.linspace(0,1,n))**1.5
                if s+k*.16<s1:put(s+k*.16,x/np.abs(x).max(),vol*(1-.12*k))
            s+=1.0+.13*(f0>200)
# office: room tone, cup, pour, recoil, laughter
o+=room(.03,[(0,1),(6.15,1),(6.2,0),(25.7,0),(25.8,1),(33,1)])
snap(.02,.6);tone(.03,1900,.16,.4,12);snap(.33,.45);tone(.34,1500,.12,.4,14)
n=int(1.5*R);x=bp(g.normal(size=n),500,3000)*np.linspace(1,0,n)**1.5;put(.12,x/np.abs(x).max(),.22)
rustle(.1,.4,.35);laugh(.65,5.9,.15);[drip(q,.1) for q in(2.2,2.9,3.7,4.6,5.5)]
# lift: motor hum, dings, jolt, silence
hum=np.sin(2*np.pi*55*t)+.5*np.sin(2*np.pi*110.4*t)+.2*np.sin(2*np.pi*221*t)
o+=hum*.045*env([(0,0),(6.19,0),(6.2,1),(7.45,1),(7.6,.0),(33,0)])
o+=np.sin(2*np.pi*100*t)*.018*env([(0,0),(7.7,0),(7.8,1),(13.9,1),(14.05,0),(33,0)])
tone(6.9,1046,.08,1);laugh(6.3,7.5,.12);thud(7.5,.8);thud(7.85,.4,50)
E=6.0  # sample-time offset: film = sample + 6
rustle(8.5,.3,.12);rustle(E+3.7,.6,.3);rustle(E+4.2,.8,.35)
for s,a in((4.0,.35),(4.45,.4),(4.95,.6),(5.5,.45),(5.82,.65),(6.2,.45),(6.58,.7)):snap(E+s,a)
rustle(E+5.1,.7,.35);rustle(E+5.85,.7,.35);rustle(E+6.5,.5,.18)
n=int(1.5*R);u=np.linspace(0,1,n);w=bp(g.normal(size=n),400,2500)*np.sin(np.pi*u)**2;put(E+7.1,w/np.abs(w).max(),.4)
# corridor: land, unfold, failed press, pleat, press
H=14.05;o+=room(.02,[(0,0),(H,0),(H+.1,1),(20,1),(20.2,0),(33,0)])
rustle(H+1.05,.7,.35);snap(H+1.45,.5);snap(H+1.85,.5);rustle(H+1.9,.7,.3)
rustle(H+3.2,.35,.3);tone(H+3.3,110,.12,.5,8)
for i in range(6):snap(H+4.35+i*.095,.35)
snap(H+5.18,.8);thud(H+5.2,.35,90)
for f,a in((1046.5,.2),(1568,.15)):tone(H+5.45,f,a,2,2.6)
n=int(1.2*R);u=np.linspace(0,1,n);x=bp(g.normal(size=n),70,260)*np.sin(np.pi*u);put(20.15,x/np.abs(x).max(),.3)
# music: pulse while they are stuck, a warm chord on the doors, a small melody at the desk
for i in range(12):tone(8.6+i*.95,(110,110,130.8,98)[i%4],.10,.9,4)
for i,f in enumerate((261.6,329.6,392,523.3)):tone(20.8+i*.2,f,.13,3,1.3)
for s,f in((23.0,220),(23.6,261.6),(24.3,329.6),(26.0,261.6),(26.6,329.6),(27.2,392),(28.3,523.3),(28.8,493.9),(29.3,392)):tone(s,f,.10,2.6,1.6)
for i in range(4):snap(24.05+i*.33,.12)
tone(26.4,1500,.03,.3,14);tone(27.85,1300,.07,.3,16);snap(27.85,.15)
drip(29.79,.4);drip(31.34,.45);drip(32.04,.5)
for i,f in enumerate((220,277.2,329.6)):tone(31.5,f,.07,1.5,1.5)
o*=env([(0,1),(32.6,1),(33,0)]);o=np.tanh(o*1.3)*.85
w_=wave.open('s.wav','wb');w_.setparams((1,2,R,0,'NONE',''));w_.writeframes((o*32767).astype('<i2').tobytes())
