"""Reel de lista o ranking sin voz: fotogramas con zoom lento, número, título y una línea por película. Música con musica.py.
Uso: python3 reel_lista.py spec.json
spec: {"out": "x.mp4", "ficha": "NOCHEVIEJA EN EL CINE",
       "intro": {"img", "fx", "titulo", "sub"},
       "items": [{"img", "fx", "n", "titulo", "datos", "texto"}],
       "cierre": {"img", "fx", "titulo", "sub"}}
Sin voz: el texto se lee solo. Ningún final ni giro en los textos."""
import sys, json, subprocess, os, tempfile
from plantillas import *
FPS=30; T_IN=3.0; T_IT=3.8; T_OUT=3.2; FADE=.4
def base(img,fx,seed):
    im=photo(img,int(SW*1.1),int(SH*1.1),fx,.45,bottom=.92,start=.35,seed=seed); return im
def zoom(im,t):
    z=1+.08*t; ww,hh=im.width/z,im.height/z; cx,cy=im.width/2,im.height/2
    return im.crop((int(cx-ww/2),int(cy-hh/2),int(cx+ww/2),int(cy+hh/2))).resize((SW,SH),Image.BILINEAR)
def capa(kind,s,F):
    L=Image.new('RGBA',(SW,SH),(0,0,0,0)); d=ImageDraw.Draw(L)
    f=mono(28); track(d,(SW-twidth(F,f,3))/2,SAFE_T+60,F,f,A,3)
    if kind=='item':
        fn=inter(190,700); d.text(((SW-fn.getlength(str(s['n'])))/2,880),str(s['n']),font=fn,fill=A)
        ft=serif(84,600); TL=balanced(s['titulo'],ft,SW-200); y=centered(d,1110,TL,ft,C,92)
        fd=mono(28); y+=10; track(d,(SW-twidth(s['datos'],fd,2))/2,y,s['datos'],fd,G,2); y+=64
        fb=inter(44,500); centered(d,y,balanced(s['texto'],fb,SW-220),fb,C,58)
    else:
        ft=inter(96,650); TL=balanced(s['titulo'],ft,SW-180); y=centered(d,1560-len(TL)*108-80,TL,ft,C,108)
        if s.get('sub'): centered(d,y+14,[s['sub']],ital(56),G,62)
    return L
def main(S):
    F=S.get('ficha','')
    segs=[('intro',S['intro'],T_IN)]+[('item',i,T_IT) for i in S['items']]+[('cierre',S['cierre'],T_OUT)]
    prep=[(base(s['img'],s.get('fx',.5),k+3),capa(kind,s,F),D) for k,(kind,s,D) in enumerate(segs)]
    tmp=tempfile.mktemp('.mp4')
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{SW}x{SH}','-r',str(FPS),'-i','-',
        '-f','lavfi','-i','anullsrc=r=44100:cl=stereo','-shortest','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac',tmp],stdin=subprocess.PIPE)
    shade=Image.new('RGBA',(SW,SH),(0,0,0,0)); g=Image.linear_gradient('L').resize((SW,SH)).point(lambda v:int(max(0,v-90)*1.25))
    shade.paste(Image.new('RGBA',(SW,SH),(11,11,11,255)),(0,0),g)
    def frame(k,t):
        bg,cap,D=prep[k]; im=zoom(bg,t/D).convert('RGBA'); im=Image.alpha_composite(im,shade)
        a=min(1,t/.5); c=cap.copy(); c.putalpha(c.getchannel('A').point(lambda v:int(v*a)))
        im=Image.alpha_composite(im,c); shade_top(im,560,.6); return im.convert('RGB')
    for k,(_,_,D) in enumerate(prep):
        n=int(D*FPS)
        for i in range(n):
            t=i/FPS; im=frame(k,t)
            if k+1<len(prep) and t>D-FADE: im=Image.blend(im,frame(k+1,0),(t-(D-FADE))/FADE*.5)
            p.stdin.write(im.tobytes())
    p.stdin.close(); p.wait()
    subprocess.run(['python3',os.path.join(os.path.dirname(os.path.abspath(__file__)),'musica.py'),tmp,S['out'],S.get('animo','calido'),str(S.get('semilla',3))],check=True); os.remove(tmp)
if __name__=='__main__': main(json.load(open(sys.argv[1])))
