"""Reel del juego «Adivina por la paleta»: los cinco colores de un fotograma van apareciendo,
cuenta atrás y al final el fotograma con la respuesta. Sin voz (la música va aparte con sonido.py).
Uso: python3 reel_paleta.py spec.json   (spec: img, fx, respuesta, datos, out)
Devuelve por pantalla el segundo del revelado, para pasárselo a sonido.py."""
import sys,json,subprocess,math
from plantillas import *
s=json.load(open(sys.argv[1])); FPS=30
src=cv2.imread(s['img']); px=cv2.resize(src,(240,135),interpolation=cv2.INTER_AREA).reshape(-1,3).astype(np.float32)
_,lab,cen=cv2.kmeans(px,5,None,(cv2.TERM_CRITERIA_EPS+cv2.TERM_CRITERIA_MAX_ITER,30,1),6,cv2.KMEANS_PP_CENTERS)
cols=[tuple(int(v) for v in cen[i][::-1]) for i in np.argsort([c.sum() for c in cen])]
fin=photo(s['img'],SW,SH,s.get('fx',.5),.45,bottom=.9,start=.45,seed=3); shade_top(fin,520,.7)
iso=logo('isotipo-crema.svg',56)
def pie(im): im.paste(iso,((SW-56)//2,SH-SAFE_B-56-28),iso); return im
y0=SAFE_T+300; hh=SH-SAFE_B-56-100-y0; h=hh//5
def tablero(n,texto,big=None,aparece=1.0):
    im=Image.new('RGB',(SW,SH),K); d=ImageDraw.Draw(im); cabecera(d,'ADIVINA POR LA PALETA')
    centered(d,SAFE_T+70,texto,inter(70),C,84)
    for k in range(n):
        r,g,b=cols[k]; w=(SW-212) if k<n-1 else int((SW-212)*min(1,aparece))
        y=y0+k*h
        if w>0: d.rectangle([106,y,106+w,y+h-12],fill=(r,g,b))
        if k<n-1 or aparece>=1:
            hx='#%02X%02X%02X'%(r,g,b); d.text((136,y+h-12-48),hx,font=mono(26),fill=K if r+g+b>380 else C)
    if big:
        f=inter(260,700); bw=f.getlength(big); d.rounded_rectangle([(SW-bw)/2-60,SH//2-190,(SW+bw)/2+60,SH//2+150],40,fill=K)
        d.text(((SW-bw)/2,SH//2-200),big,font=f,fill=A)
    return pie(im)
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{SW}x{SH}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',s['out']],stdin=subprocess.PIPE)
Q=['¿De qué película','son estos colores?']
for i in range(int(1.2*FPS)): p.stdin.write(tablero(0,Q).tobytes())
for k in range(1,6):  # un color cada 1,3 s
    for i in range(int(1.3*FPS)): p.stdin.write(tablero(k,Q,aparece=i/(0.35*FPS)).tobytes())
T=1.2+5*1.3
for i in range(int(3*FPS)):
    seg=3-i//FPS; p.stdin.write(tablero(5,['¿La tienes?'],str(seg)).tobytes())
TR=T+3
ult=tablero(5,['¿La tienes?'])
for i in range(int(3.5*FPS)):
    t=min(1,i/(0.6*FPS)); im=Image.blend(ult,fin,t); d=ImageDraw.Draw(im); cabecera(d,'ADIVINA POR LA PALETA · RESPUESTA')
    TL=balanced(s['respuesta'],inter(96),SW-200); y=centered(d,SH-SAFE_B-56-80-len(TL)*108-60,TL,inter(96),C,108)
    centered(d,y+6,[s['datos']],ital(50),G,60); p.stdin.write(pie(im).tobytes())
im=fin.copy(); d=ImageDraw.Draw(im); centered(d,SH-SAFE_B-56-80-2*96-60,['¿Cuántos colores','te han hecho falta?'],inter(80),C,96); pie(im)
for i in range(int(2.5*FPS)): p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); print(f'{TR:.1f}')
