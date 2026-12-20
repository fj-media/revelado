from lib import *
import os
from banners import perfs
import json
W,H,M=1080,1350,72; MX=106
CREMA=(237,230,216); TINTA=(11,11,11); AMB_OSC=(143,90,18); SUAVE=(74,70,63)
def topshade(im,h=300,a=0.65):
    g=Image.linear_gradient('L').rotate(180).resize((im.width,h)).point(lambda v:int(v*a)); im.paste(Image.new('RGB',(im.width,h),K),(0,0),g)
def ficha(d,x,y,t,col=A,size=26): track(d,x,y,t,mono(size),col,3)
def fx_face(p,w,h,dflt=.5):
    try: return subject_fx(p,w,h,dflt)
    except Exception: return dflt
# 1 ESTRENOS
im=Image.new('RGB',(W,H),K); d=ImageDraw.Draw(im)
ficha(d,MX,M,'ESTRENOS · VIERNES 25 DIC')
d.text((MX-4,M+48),'En cines',font=inter(104),fill=C)
d.text((MX,M+170),'esta semana',font=serif(58,500),fill=G)
films=[('/tmp/jjS.jpg','Jumanji: Mundo abierto',.66),('/tmp/st/1157869.jpg','Historias paralelas',.45),('/tmp/st/1499546.jpg','Sucederá esta noche',.35),('/tmp/st/1301844.jpg','Belén',.6)]
y0=350; sh=(H-y0-M+12)//4-12
for k,(p,t,fx) in enumerate(films):
    s=topil(grain(grade(fit(p,W,sh,fx,0.35),cy=.5,bottom=.55,start=.35,vig=.6).astype(np.uint8),seed=k))
    im.paste(s,(0,y0+k*(sh+12)))
    d.text((MX,y0+k*(sh+12)+sh-58),t,font=inter(36),fill=C)
im=topil(grain(np.array(im)[:,:,::-1].copy(),amt=6,seed=9)); im.save('tipo-estrenos.png')
# 2 QUE VER EN CASA (claro)
bg=np.full((H,W,3),(216,230,237),np.uint8); bg=grain(bg,amt=9,seed=3)
im=topil(bg); d=ImageDraw.Draw(im)
fw=W-2*M; fh=760
s=topil(grain(grade(fit('/tmp/st/1515392.jpg',fw,fh,.5,.4),bottom=0,vig=.5).astype(np.uint8),seed=4)); im.paste(s,(M,M))
ficha(d,M,M+fh+44,'QUÉ VER EN CASA · NETFLIX',AMB_OSC)
d.text((M-4,M+fh+86),'Un mal día',font=inter(108),fill=TINTA)
d.text((M,M+fh+222),'2026 · Jake Szymanski · 103 min',font=serif(46,500),fill=SUAVE)
im.save('tipo-plataformas.png')
# 3 LA PALETA
im=Image.new('RGB',(W,H),K); d=ImageDraw.Draw(im)
ph=720; src=fit('/tmp/st/br_orange.jpg',W,ph,.5,.5)
im.paste(topil(grain(grade(src,bottom=0,vig=.6).astype(np.uint8),seed=5)),(0,0)); topshade(im,240,.55); d=ImageDraw.Draw(im)
ficha(d,MX,M,'LA PALETA · ROGER DEAKINS')
d.text((MX-4,ph+40),'Blade Runner 2049',font=inter(84),fill=C)
full=cv2.resize(cv2.imread('/tmp/st/br_orange.jpg'),(240,135),interpolation=cv2.INTER_AREA).reshape(-1,3).astype(np.float32)
_,lab,cen=cv2.kmeans(full,5,None,(cv2.TERM_CRITERIA_EPS+cv2.TERM_CRITERIA_MAX_ITER,50,.5),6,cv2.KMEANS_PP_CENTERS)
cen=sorted([c[::-1] for c in cen],key=lambda c:0.3*c[0]+0.59*c[1]+0.11*c[2])
by=ph+170; bw=W//5
for i,c in enumerate(cen):
    c=tuple(int(v) for v in c); d.rectangle((i*bw,by,(i+1)*bw if i<4 else W,H),fill=c)
    hx='#%02X%02X%02X'%c; lum=0.3*c[0]+0.59*c[1]+0.11*c[2]
    track(d,i*bw+22,H-60,hx,mono(22),(20,20,20) if lum>120 else C,1)
im.save('tipo-paleta.png')
# 4 EFEMERIDE
img=grain(grade(fit('/tmp/st/120.jpg',W,H,.5),cy=.45,bottom=.8,start=.35).astype(np.uint8)*0.8 if False else grade(fit('/tmp/st/120.jpg',W,H,.5),cy=.45,bottom=.8,start=.35).astype(np.uint8),seed=6)
im=topil((img*0.72).astype(np.uint8)); topshade(im); d=ImageDraw.Draw(im)
ficha(d,MX,M,'19 DIC 2001 · ESTRENO EN ESPAÑA')
f=serif(560,600); t='25'; w=f.getlength(t); d.text(((W-w)/2,120),t,font=f,fill=C)
fi=serif(72,500); t='años'; w=fi.getlength(t); d.text(((W-w)/2,800),t,font=fi,fill=G)
y=H-M-2*92-40
for L in ['El señor de los anillos:','La comunidad del anillo']: d.text((MX-3,y),L,font=inter(72 if L.endswith(':') else 72),fill=C); y+=92
im.save('tipo-efemeride.png')
# 5 EXPLICADO
img=grain(grade(fit('/tmp/st/1170608.jpg',W,H,.62),cy=.4,bottom=.88,start=.3).astype(np.uint8),seed=7)
im=topil(img); topshade(im,420,.9); d=ImageDraw.Draw(im)
ficha(d,MX,M,'EXPLICADO · DUNE: PARTE TRES')
fi=ImageFont.truetype(FD+'CormorantGaramond-Italic[wght].ttf',92); fi.set_variation_by_axes([500]) if os.path.exists(FD+'CormorantGaramond-Italic[wght].ttf') else serif(92,600)
L=['Todo lo que tienes que','saber antes de ver','Dune: Parte tres']
y=H-M-len(L)*96-10
for l in L: d.text((MX,y),l,font=fi,fill=C); y+=96
im.save('tipo-explicado.png')
# 6 JUEGO REVELADO (story)
SW,SH=1080,1920
im=Image.new('RGB',(SW,SH),K); d=ImageDraw.Draw(im)
gw,gh=936,1050; gx,gy=72,300
s=fit('/tmp/full_157336.jpg',gw,gh,fx_face('/tmp/full_157336.jpg',gw,gh,.62))
px=cv2.resize(cv2.resize(s,(gw//78,gh//78),interpolation=cv2.INTER_AREA),(gw,gh),interpolation=cv2.INTER_NEAREST)
im.paste(topil(grain(px,amt=10,seed=8)),(gx,gy))
d.rectangle((gx-1,gy-1,gx+gw,gy+gh),outline=(42,41,38),width=2)
ficha(d,gx,170,'REVELADO · EL JUEGO',size=30)
d.text((gx-4,gy+gh+50),'¿Qué película es?',font=inter(84),fill=C)
ficha(d,gx,gy+gh+170,'PISTA 1 DE 4 · LA RESPUESTA, EN LA SIGUIENTE',G,24)
iso=logo('isotipo-crema.svg',56); im.paste(iso,((SW-iso.width)//2,SH-250-56),iso)
im.save('tipo-juego.png')
