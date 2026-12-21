"""Reel del juego «Revelado»: el fotograma se va desvelando con cuenta atrás y al final la respuesta. Sin voz.
Uso: python3 reel_juego.py spec.json  (img, fx, respuesta, datos, out)"""
import sys,json,subprocess
from plantillas import *
s=json.load(open(sys.argv[1])); FPS=30
base=photo(s['img'],SW,SH,s.get('fx',.5),.45,bottom=0,start=.9,seed=3)
fin=photo(s['img'],SW,SH,s.get('fx',.5),.45,bottom=.9,start=.45,seed=3); shade_top(fin,520,.7)
iso=logo('isotipo-crema.svg',56)
def overlay(im,txt_top,big=None,sub=None,alpha=255):
    shade_top(im,600,.75); d=ImageDraw.Draw(im)
    cabecera(d,'REVELADO · ¿QUÉ PELÍCULA ES?')
    if txt_top: centered(d,SAFE_T+70,balanced(txt_top,inter(72),SW-200),inter(72),C,86)
    if big: f=inter(300,700); d.text(((SW-f.getlength(big))/2,SH//2-200),big,font=f,fill=A)
    im.paste(iso,((SW-56)//2,SH-SAFE_B-56-28),iso); return im
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{SW}x{SH}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',s['out']],stdin=subprocess.PIPE)
T1=9.0  # desvelado
for i in range(int(T1*FPS)):
    t=i/(T1*FPS); b=int(110*(1-t)**2.2)+4
    im=pixelate(base,b) if b>4 else base.copy()
    z=1+0.06*t; w,h=int(SW*z),int(SH*z); im=im.resize((w,h)).crop(((w-SW)//2,(h-SH)//2,(w-SW)//2+SW,(h-SH)//2+SH))
    import math; seg=math.ceil(T1-i/FPS-1e-6); big=str(seg) if 1<=seg<=3 else None
    p.stdin.write(overlay(im,'¿La adivinas antes de que se vea?' if t<.5 else '¿Ya la tienes?',big).tobytes())
for i in range(int(3.5*FPS)):
    t=min(1,i/(0.6*FPS)); im=Image.blend(base,fin,t); d=ImageDraw.Draw(im); cabecera(d,'REVELADO · RESPUESTA')
    TL=balanced(s['respuesta'],inter(96),SW-200); a=int(255*t)
    y=centered(d,SH-SAFE_B-56-80-len(TL)*108-60,TL,inter(96),C,108); centered(d,y+6,[s['datos']],ital(50),G,60)
    im.paste(iso,((SW-56)//2,SH-SAFE_B-56-28),iso); p.stdin.write(im.tobytes())
im=fin.copy(); d=ImageDraw.Draw(im); centered(d,SH-SAFE_B-56-80-2*96-60,['¿Cuántos segundos','has tardado?'],inter(80),C,96); im.paste(iso,((SW-56)//2,SH-SAFE_B-56-28),iso)
for i in range(int(2.5*FPS)): p.stdin.write(im.tobytes())
p.stdin.close(); p.wait()
