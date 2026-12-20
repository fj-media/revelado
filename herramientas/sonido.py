"""Banda sonora sintetizada para reels de juego (sin derechos de terceros).
Uso: python3 sonido.py duracion_total t_revelado salida.wav [semilla]"""
import sys,numpy as np,wave
SR=44100
def env(n,a,r):
    e=np.ones(n); a=int(a*SR); r=int(r*SR)
    if a: e[:a]=np.linspace(0,1,a)
    if r: e[-r:]*=np.linspace(1,0,r)
    return e
def lp(x,k):
    # paso bajo simple de un polo
    y=np.empty_like(x); acc=0.0
    for i in range(len(x)): acc+=k*(x[i]-acc); y[i]=acc
    return y
def saw(f,t): return 2*((t*f)%1)-1
def main(D,TR,out,seed=1):
    rng=np.random.default_rng(seed); n=int(D*SR); t=np.arange(n)/SR; mix=np.zeros(n)
    # 1) colchón grave: acorde menor con osciladores desafinados
    root=rng.choice([55.0,58.27,61.74,65.41])
    pad=np.zeros(n)
    for r in (1,1.189,1.498,2):
        for det in (-0.4,0,0.4): pad+=saw(root*r+det,t)
    pad=lp(pad/12,0.02)
    swell=np.clip(t/TR,0,1)**1.5
    mix+=pad*(0.25+0.35*swell)*env(n,1.5,2.0)
    # 2) tictac que acelera hasta el revelado
    tk=0.0; dt=0.75
    click=np.sin(2*np.pi*2400*np.arange(int(.03*SR))/SR)*np.exp(-np.arange(int(.03*SR))/(SR*.004))
    while tk<TR-0.05:
        i=int(tk*SR); mix[i:i+len(click)]+=click[:max(0,min(len(click),n-i))]*0.35
        tk+=dt; dt=max(0.22,dt*0.93)
    # 3) subida de ruido en los últimos 3 s
    m=(t>TR-3)&(t<TR); nz=lp(rng.standard_normal(n),0.08)
    mix[m]+=nz[m]*((t[m]-(TR-3))/3)**2*0.5
    # 4) golpe en el revelado: bombo grave + estela
    L=int(2.5*SR); tt=np.arange(L)/SR; f=45+80*np.exp(-tt*18)
    boom=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*2.2)
    i=int(TR*SR); seg=min(L,n-i); mix[i:i+seg]+=boom[:seg]*0.9
    shim=lp(rng.standard_normal(L),0.3)*np.exp(-tt*1.5)*0.12; mix[i:i+seg]+=shim[:seg]
    # 5) acorde mayor que resuelve tras la respuesta
    k=t>=TR; res=np.zeros(n)
    for r in (2,2.52,3,4): res+=np.sin(2*np.pi*root*r*t)
    mix+=res*k*np.clip((t-TR)/0.8,0,1)*0.06*env(n,0,1.5)
    mix=mix/np.max(np.abs(mix))*0.85
    st=np.stack([mix,np.roll(mix,int(.012*SR))],1)
    with wave.open(out,'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes())
if __name__=='__main__':
    a=sys.argv; main(float(a[1]),float(a[2]),a[3],int(a[4]) if len(a)>4 else 1)
