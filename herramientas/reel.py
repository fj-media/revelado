import sys,json,subprocess,wave
from lib import *
W,H,FPS=1080,1920,30
def dur(p):
    with wave.open(p) as w: return w.getnframes()/w.getframerate()
def render(stills,wavs,texts,ficha_txt,out,gap=0.35,tail=1.2):
    durs=[dur(w)+gap for w in wavs]; durs[-1]+=tail
    # audio
    subprocess.run(['ffmpeg','-loglevel','error','-y']+sum([['-i',w] for w in wavs],[])+['-filter_complex',
        ''.join(f'[{i}]apad=pad_dur={gap + (tail if i==len(wavs)-1 else 0)}[a{i}];' for i in range(len(wavs)))+''.join(f'[a{i}]' for i in range(len(wavs)))+f'concat=n={len(wavs)}:v=0:a=1,loudnorm=I=-14[a]',
        '-map','[a]','/tmp/reel_a.wav'],check=True)
    S=1.10
    srcs=[]
    for p,fx in stills:
        img=fit(p,int(W*S),int(H*S),fx)
        img=grade(img,cy=.42,bottom=.75,start=.5).astype(np.uint8)
        # top shade for logo
        srcs.append(img)
    rng=np.random.default_rng(1)
    noise=[cv2.GaussianBlur(rng.normal(0,1,(H,W)).astype(np.float32),(0,0),.7)*15 for _ in range(6)]
    noise=[np.repeat(n[...,None],3,2) for n in noise]
    yy=np.mgrid[0:H,0:W][0].astype(np.float32)
    top=np.clip(1-yy/560,0,1)**1.3*0.85; topm=(1-top)[...,None]
    # overlays (logo, ficha, subtitles) as RGBA
    base=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(base)
    iso=logo('isotipo-crema.svg',48); base.paste(iso,((W-iso.width)//2,150),iso)
    f=mono(24); tw=twidth(ficha_txt,f,3); track(d,(W-tw)/2,222,ficha_txt,f,A,3)
    base=np.array(base).astype(np.float32)/255
    subs=[]
    fnt=inter(58,600)
    for t in texts:
        o=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(o)
        L=wrap(t,fnt,880)
        if len(L)>1:
            for mw in range(880,500,-20):
                L2=wrap(t,fnt,mw)
                if len(L2)>len(L): break
                L=L2
        y=1330-len(L)*70//2
        for l in L:
            w=fnt.getlength(l); d.text(((W-w)/2+2,y+3),l,font=fnt,fill=(0,0,0,150)); d.text(((W-w)/2,y),l,font=fnt,fill=C+(255,)); y+=70
        subs.append(np.array(o).astype(np.float32)/255)
    ff=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i','/tmp/reel_a.wav',
        '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
    starts=np.cumsum([0]+durs); total=starts[-1]; N=int(total*FPS); XF=0.45
    def frame_of(i,t):
        seg=durs[i]; p=(t-starts[i])/seg; s=1.0+0.07*p
        img=srcs[i]; h,w=img.shape[:2]
        M_=np.float32([[s,0,(W-w*s)/2],[0,s,(H-h*s)/2]])
        return cv2.warpAffine(img,M_,(W,H),flags=cv2.INTER_LINEAR)
    for n in range(N):
        t=n/FPS; i=min(int(np.searchsorted(starts,t,side='right')-1),len(srcs)-1)
        fr=frame_of(i,t).astype(np.float32)
        a=1.0
        if i+1<len(srcs) and t>starts[i+1]-XF:
            a=(starts[i+1]-t)/XF; fr=fr*a+frame_of(i+1,t).astype(np.float32)*(1-a)
        fr=fr*topm
        fr=fr+noise[n%6]
        if t>total-0.8: fr=fr*max(0,(total-t)/0.8)
        if t<0.3: fr=fr*(t/0.3)
        rgb=fr[...,::-1]
        ov=base
        rgb=rgb*(1-ov[...,3:])+ov[...,:3]*255*ov[...,3:]
        sb=subs[i]; sa=sb[...,3:]
        if i+1<len(srcs) and t>starts[i+1]-0.15: sa=sa*max(0,(starts[i+1]-t)/0.15)
        rgb=rgb*(1-sa)+sb[...,:3]*255*sa
        ff.stdin.write(np.clip(rgb[...,::-1],0,255).astype(np.uint8).tobytes())
    ff.stdin.close(); ff.wait()
if __name__=='__main__':
    cfg=json.load(open(sys.argv[1])); render([tuple(x) for x in cfg['stills']],cfg['wavs'],cfg['texts'],cfg['ficha'],cfg['out'])
