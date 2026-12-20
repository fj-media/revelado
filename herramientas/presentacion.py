from lib import *
from crit import star
W,H,M=1080,1350,72; MX=106
def topshade(im,h=320,a=.7):
    g=Image.linear_gradient('L').rotate(180).resize((W,h)).point(lambda v:int(v*a)); im.paste(Image.new('RGB',(W,h),K),(0,0),g)
def bg(p,fx=.5,dark=0.0,seed=0,bottom=.85):
    img=grain(grade(fit(p,W,H,fx),cy=.4,bottom=bottom,start=.3).astype(np.uint8),seed=seed); im=topil(img)
    if dark: im=Image.blend(im,Image.new('RGB',(W,H),K),dark)
    topshade(im); return im
def blank(seed):
    a=np.full((H,W,3),11,np.float32); yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    r=np.sqrt(((xx-W/2)/(W*.6))**2+((yy-H/2)/(H*.6))**2); a=a+(np.clip(1-r,0,1)**1.6*16)[...,None]
    return topil(grain(a.astype(np.uint8),amt=11,seed=seed))
fi=lambda s:(lambda f:(f.set_variation_by_axes([500]),f)[1])(ImageFont.truetype(FD+'CormorantGaramond-Italic[wght].ttf',s))
iso=logo('imagotipo-crema.svg',22); N=6
def foot(im,k):
    d=ImageDraw.Draw(im); track(d,MX,M,f'PRESENTACIÓN · {k}/{N}',mono(24),A,3)
    if k>1: im.paste(iso,(MX,H-M-22),iso)
# 1 portada
im=blank(1); d=ImageDraw.Draw(im)
lg=logo('imagotipo-crema.svg',92); im.paste(lg,((W-lg.width)//2,560),lg)
f=fi(54); t='El cine y las series, revelados.'; d.text(((W-f.getlength(t))/2,700),t,font=f,fill=G)
track(d,MX,M,'PRESENTACIÓN · 1/6',mono(24),A,3)
im.save('presentacion-01.png')
# 2
im=bg('/tmp/st/br_orange.jpg',.5,seed=2); foot(im,2); d=ImageDraw.Draw(im)
y=H-M-22-60-3*50-40-2*92
for l in ['Lo que hay detrás','de cada película']: d.text((MX,y),l,font=serif(84,600),fill=C); y+=92
y+=40; b=inter(36,400)
for l in wrap('Estrenos, plataformas, críticas, curiosidades de rodaje y juegos. Cine y series, todos los días.',b,W-2*MX): d.text((MX,y),l,font=b,fill=G); y+=50
im.save('presentacion-02.png')
# 3 semana
im=bg('/tmp/full_157336.jpg',.62,dark=.6,seed=3); foot(im,3); d=ImageDraw.Draw(im)
d.text((MX,M+80),'Cada semana',font=serif(84,600),fill=C)
rows=[('LUN','Joyas y recomendaciones'),('MAR','La paleta, el plano, la luz'),('MIÉ','Primeras imágenes'),('JUE','Estrenos en cines'),('VIE','Qué ver en casa'),('SÁB','Listas y directores'),('DOM','Series que vuelven')]
y=M+250
for a_,b_ in rows:
    track(d,MX,y+6,a_,mono(30),A,3); d.text((MX+150,y),b_,font=inter(40,500),fill=C); y+=96
d.text((MX,y+20),'Y un juego, cada día, en stories.',font=fi(46),fill=G)
im.save('presentacion-03.png')
# 4 criticas
im=bg('/tmp/dn/musica.jpg',.5,seed=4); foot(im,4); d=ImageDraw.Draw(im)
y=H-M-22-60-3*50-40-2*92-80
for i in range(5): star(d,MX+22+i*52,y+22,22,A if i<4 else (110,104,94))
y+=80
for l in ['Críticas','con nota']: d.text((MX,y),l,font=serif(84,600),fill=C); y+=92
y+=40; b=inter(36,400)
for l in wrap('Puntuamos cada apartado, sin destripar nada. Mañana, la primera: Dune: Parte tres.',b,W-2*MX): d.text((MX,y),l,font=b,fill=G); y+=50
im.save('presentacion-04.png')
# 5 juego
im=blank(5); d=ImageDraw.Draw(im); foot(im,5)
gw,gh=W-2*MX,700; s=fit('/tmp/full_335984.jpg',gw,gh,.5)
px=cv2.resize(cv2.resize(s,(gw//60,gh//60),interpolation=cv2.INTER_AREA),(gw,gh),interpolation=cv2.INTER_NEAREST)
im.paste(topil(grain(px,amt=10,seed=6)),(MX,200)); d.rectangle((MX-1,199,MX+gw,200+gh),outline=(42,41,38),width=2)
d.text((MX,950),'¿La adivinas?',font=serif(84,600),fill=C); b=inter(36,400); y=1060
for l in wrap('Cada semana, un fotograma oculto que se va revelando poco a poco. La respuesta, en stories.',b,W-2*MX): d.text((MX,y),l,font=b,fill=G); y+=50
im.save('presentacion-05.png')
# 6 cierre
im=blank(7); d=ImageDraw.Draw(im); foot(im,6)
lg=logo('isotipo-crema.svg',110); im.paste(lg,((W-lg.width)//2,470),lg)
f=serif(84,600); t='Bienvenido a Revelado'; d.text(((W-f.getlength(t))/2,640),t,font=f,fill=C)
f=fi(48); t='Síguenos para no perderte nada.'; d.text(((W-f.getlength(t))/2,750),t,font=f,fill=G)
t='@REVELADO.CINE.ES'; w=twidth(t,mono(28),4); track(d,(W-w)/2,860,t,mono(28),A,4)
im.save('presentacion-06.png')
