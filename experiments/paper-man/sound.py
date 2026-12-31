import numpy as np,wave
R=44100;N=int(R*11.5);t=np.arange(N)/R;o=np.zeros(N);g=np.random.default_rng(3)
def bp(x,lo,hi):
    F=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/R);return np.fft.irfft(F*np.exp(-((np.log2(np.maximum(f,1))-np.log2((lo*hi)**.5))/np.log2(hi/lo)*1.6)**2),len(x))
def put(s,x,a):
    i=int(s*R);n=min(len(x),N-i);o[i:i+n]+=a*x[:n]
def rustle(s,d,a,lo=1500,hi=7000):
    n=int(d*R);u=np.linspace(0,1,n);x=bp(g.normal(size=n),lo,hi);gr=np.interp(np.arange(n),np.arange(0,n+400,400),g.random(n//400+2)**3);x=x*gr*np.sin(np.pi*u)**.5;put(s,x/np.abs(x).max(),a)
def snap(s,a):
    n=int(.09*R);x=bp(g.normal(size=n),900,5000)*np.exp(-np.arange(n)/R*55);put(s,x/np.abs(x).max(),a)
hum=(np.sin(2*np.pi*55*t)+.5*np.sin(2*np.pi*110.4*t)+.2*np.sin(2*np.pi*221*t))*.035*np.interp(t,[0,.05,8.2,8.5,11.5],[1,1,1,0,0]);o+=hum
# muffled laughter: voiced bursts from two people
for f0,ph,a in((150,0,.13),(215,.09,.1)):
    s=ph
    while s<3.1:
        for k in range(5):
            n=int(.1*R);q=np.arange(n)/R;f=f0*(1.15-.05*k);x=sum(np.sin(2*np.pi*f*h*q)/h*(1+2*np.exp(-((f*h-750)/300)**2)) for h in range(1,14))+.4*g.normal(size=n)
            x=bp(x,250,1500)*np.sin(np.pi*np.linspace(0,1,n))**1.5;put(s+k*.16,x/np.abs(x).max(),a*(1-.12*k)*(1 if s<2.6 else .5))
        s+=1.0+.13*(f0>200)
rustle(1.05,.35,.12);rustle(2.45,.3,.12)
rustle(3.7,.6,.3);rustle(4.2,.8,.35)
for s,a in((4.0,.35),(4.45,.4),(4.95,.6),(5.5,.45),(5.82,.65),(6.2,.45),(6.58,.7)):snap(s,a)
rustle(5.1,.7,.35);rustle(5.85,.7,.35);rustle(6.5,.5,.18)
n=int(.9*R);u=np.linspace(0,1,n);w=bp(g.normal(size=n),400,2500)*np.sin(np.pi*u)**2;put(7.15,w/np.abs(w).max(),.4);snap(7.75,.3)
for f,a in((1046.5,.22),(1568,.16),(2093,.07)):put(8.55,np.sin(2*np.pi*f*t[:R*2])*np.exp(-t[:R*2]*2.6),a)
n=int(1.2*R);u=np.linspace(0,1,n);x=bp(g.normal(size=n),70,260)*np.sin(np.pi*u);put(8.7,x/np.abs(x).max(),.3)
for i,f in enumerate((261.6,329.6,392,523.3)):
    q=t[:int(2.2*R)];put(9.3+i*.22,sum(np.sin(2*np.pi*f*h*q)/h**2 for h in(1,2,3))*np.exp(-q*2.2),.13)
rustle(10.0,.3,.1);o*=np.interp(t,[0,.01,11,11.5],[0,1,1,0]);o=np.tanh(o*1.3)*.8
wave_=wave.open('s.wav','wb');wave_.setparams((1,2,R,0,'NONE',''));wave_.writeframes((o*32767).astype('<i2').tobytes())
