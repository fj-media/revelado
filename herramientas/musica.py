"""Música propia para reels con voz: colchón de acordes y piano suave, sin derechos de terceros.
Uso: python3 musica.py video_con_voz.mp4 salida.mp4 [animo: misterio|calido] [semilla]
Mide la duración del vídeo, compone la pista y la mezcla por debajo de la voz."""
import sys,subprocess,wave,tempfile,os,numpy as np
SR=44100
ACORDES={'misterio':[(45,52,57,60,64),(41,48,57,60,65),(38,50,57,62,65),(40,52,56,59,64)],
         'calido':[(48,55,60,64,67),(45,52,60,64,69),(41,53,60,65,69),(43,55,59,62,67)]}
def hz(m): return 440*2**((m-69)/12)
def suave(x,fc):
    F=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); return np.fft.irfft(F/(1+(f/fc)**4),len(x))
def nota(m,d,amp):
    t=np.arange(int(d*SR))/SR; f=hz(m); y=sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(1.3+.9*k))/k**1.7 for k in (1,2,3,4))
    y[:220]*=np.linspace(0,1,220); return y*amp
def componer(D,animo='misterio',seed=1):
    rng=np.random.default_rng(seed); n=int(D*SR)+SR; L=np.zeros(n); R=np.zeros(n); C=ACORDES[animo]; dur=4.0; k=0; t0=0.0
    while t0<D:
        ch=C[k%4]; m=int((dur+1.6)*SR); t=np.arange(m)/SR; env=np.clip(t/1.4,0,1)*np.clip((dur+1.6-t)/1.6,0,1)
        for lado,det in ((L,-.35),(R,.35)):
            y=np.zeros(m)
            for q in ch: y+=sum(np.sin(2*np.pi*(hz(q)+det*j)*t+rng.uniform(0,6))/(1+abs(j)) for j in (-1,0,1))+.3*np.sin(4*np.pi*hz(q)*t)
            i=int(t0*SR); s=min(m,n-i); lado[i:i+s]+=(y*env)[:s]*.05
        for j,q in enumerate((ch[2],ch[4],ch[3],ch[4]+(12 if k%2 else 0))):
            i=int((t0+j*1.0)*SR)
            if i>=n: break
            y=nota(q+12,3,.16); s=min(len(y),n-i); p=.35+.3*(j%2); L[i:i+s]+=y[:s]*(1-p); R[i:i+s]+=y[:s]*p
        t0+=dur; k+=1
    st=[]
    for x in (L,R):
        x=suave(x,2600); e=np.zeros_like(x)   # eco corto
        for d,g in ((.31,.35),(.62,.2),(1.05,.12)): s=int(d*SR); e[s:]+=x[:-s]*g
        st.append((x+e)[:int(D*SR)])
    st=np.stack(st,1); f=int(1.8*SR); st[-f:]*=np.linspace(1,0,f)[:,None]; a=int(.4*SR); st[:a]*=np.linspace(0,1,a)[:,None]
    return st/np.max(np.abs(st))*.8
if __name__=='__main__':
    v,out=sys.argv[1:3]; animo=sys.argv[3] if len(sys.argv)>3 else 'misterio'; seed=int(sys.argv[4]) if len(sys.argv)>4 else 1
    D=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',v],capture_output=True,text=True).stdout)
    w=tempfile.mktemp('.wav')
    with wave.open(w,'wb') as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((componer(D,animo,seed)*32767).astype(np.int16).tobytes())
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',v,'-i',w,'-filter_complex',
        '[0:a]aresample=44100,aformat=channel_layouts=stereo,asplit[v][k];[1:a]volume=0.42[m];[m][k]sidechaincompress=threshold=0.03:ratio=4:attack=60:release=500[md];[v][md]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]',
        '-map','0:v','-map','[a]','-c:v','libx264','-preset','medium','-crf','21','-maxrate','12M','-bufsize','24M','-pix_fmt','yuv420p','-c:a','aac','-ar','44100','-b:a','192k','-movflags','+faststart',out],check=True); os.remove(w)
