"""Plantillas de Revelado: noticia (feed y story) y juegos de stories.
Uso: python3 plantillas.py spec.json   (spec: {"tipo": ..., "out": ..., ...})"""
import sys, json
from lib import *
SW,SH=1080,1920; SAFE_T=250; SAFE_B=250
def ital(s):
    f=ImageFont.truetype(FD+'CormorantGaramond-Italic[wght].ttf',s); f.set_variation_by_axes([500]); return f
def balanced(t,f,mw):
    BL=wrap(t,f,mw)
    for w in range(mw,400,-20):
        L=wrap(t,f,w)
        if len(L)>len(BL): break
        BL=L
    return BL
def photo(p,W,H,fx=.5,fy=.5,bottom=.8,start=.35,seed=1,cy=.45):
    return topil(grain(grade(fit(p,W,H,fx,fy),cy=cy,bottom=bottom,start=start).astype(np.uint8),seed=seed))
def shade_top(im,h,a):
    g=Image.linear_gradient('L').rotate(180).resize((im.width,h)).point(lambda v:int(v*a)); im.paste(Image.new('RGB',(im.width,h),K),(0,0),g)
def iso_story(im):
    i=logo('isotipo-crema.svg',56); im.paste(i,((SW-i.width)//2,SH-SAFE_B-56-28),i)
def centered(d,y,lines,f,fill,lh):
    for l in lines: d.text(((SW-f.getlength(l))/2,y),l,font=f,fill=fill); y+=lh
    return y

def noticia(s):
    # feed 4:5 (es portada: sin logo)
    W,H,M,MX=1080,1350,72,106
    im=photo(s['img'],W,H,s.get('fx',.5),s.get('fy',.4),bottom=.92,start=.3); shade_top(im,300,.7); d=ImageDraw.Draw(im)
    track(d,MX,M,s['ficha'],mono(26),A,3)
    t=inter(80); TL=balanced(s['titular'],t,W-2*MX); e=inter(34,400); EL=balanced(s['entradilla'],e,W-2*MX)
    y=H-M-len(EL)*46-28-len(TL)*90
    for l in TL: d.text((MX-3,y),l,font=t,fill=C); y+=90
    y+=28
    for l in EL: d.text((MX,y),l,font=e,fill=G); y+=46
    im.save(s['out']+'-feed.png')
    # story 9:16
    im=photo(s['img'],SW,SH,s.get('fx',.5),s.get('fy',.35),bottom=.95,start=.3,cy=.35); shade_top(im,520,.75); d=ImageDraw.Draw(im)
    track(d,MX,SAFE_T+10,s['ficha'],mono(28),A,3)
    t=inter(88); TL=balanced(s['titular'],t,SW-2*MX); e=inter(38,400); EL=balanced(s['entradilla'],e,SW-2*MX)
    y=SH-SAFE_B-56-28-70-len(EL)*52-30-len(TL)*98
    for l in TL: d.text((MX-3,y),l,font=t,fill=C); y+=98
    y+=30
    for l in EL: d.text((MX,y),l,font=e,fill=G); y+=52
    iso_story(im); im.save(s['out']+'-story.png')

def pixelate(im,b):
    w,h=im.size; return im.resize((max(1,w//b),max(1,h//b)),Image.BILINEAR).resize((w,h),Image.NEAREST)
def revelado(s):
    """Juego fijo «Revelado»: el fotograma se va revelando en 3 stories + respuesta."""
    base=photo(s['img'],SW,SH,s.get('fx',.5),.45,bottom=0,start=.9,seed=3)
    pasos=[(90,'Pista 1 de 3',s['pistas'][0]),(40,'Pista 2 de 3',s['pistas'][1]),(18,'Pista 3 de 3',s['pistas'][2])]
    for k,(b,et,pista) in enumerate(pasos,1):
        im=pixelate(base,b); shade_top(im,700,.8)
        g=Image.linear_gradient('L').resize((SW,760)).point(lambda v:int(v*.85)); im.paste(Image.new('RGB',(SW,760),K),(0,SH-760),g)
        d=ImageDraw.Draw(im)
        tt='REVELADO · '+et.upper(); f=mono(28); d.text(((SW-twidth(tt,f,3))/2,SAFE_T+10),'',font=f); track(d,(SW-twidth(tt,f,3))/2,SAFE_T+10,tt,f,A,3)
        centered(d,SAFE_T+70,['¿Qué película es?'],inter(76),C,90)
        PL=balanced(pista,ital(54),SW-200); centered(d,SH-SAFE_B-56-60-len(PL)*64,PL,ital(54),C,64)
        iso_story(im); im.save(f"{s['out']}-{k}.png")
    im=base.copy(); g=Image.linear_gradient('L').resize((SW,760)).point(lambda v:int(v*.9)); im.paste(Image.new('RGB',(SW,760),K),(0,SH-760),g); shade_top(im,520,.7)
    d=ImageDraw.Draw(im); tt='REVELADO · RESPUESTA'; f=mono(28); track(d,(SW-twidth(tt,f,3))/2,SAFE_T+10,tt,f,A,3)
    TL=balanced(s['respuesta'],inter(84),SW-200); y=centered(d,SH-SAFE_B-56-80-len(TL)*96-60,TL,inter(84),C,96)
    centered(d,y+6,[s['datos']],ital(46),G,56); iso_story(im); im.save(f"{s['out']}-4.png")

def paleta(s):
    """Juego fijo «Adivina por la paleta»: 5 colores + respuesta."""
    img=cv2.imread(s['img']); px=cv2.resize(img,(240,135),interpolation=cv2.INTER_AREA).reshape(-1,3).astype(np.float32)
    _,lab,cen=cv2.kmeans(px,5,None,(cv2.TERM_CRITERIA_EPS+cv2.TERM_CRITERIA_MAX_ITER,30,1),6,cv2.KMEANS_PP_CENTERS)
    cnt=np.bincount(lab.ravel(),minlength=5); orden=np.argsort([c.sum() for c in cen])
    im=Image.new('RGB',(SW,SH),K); d=ImageDraw.Draw(im)
    tt='ADIVINA POR LA PALETA'; f=mono(28); track(d,(SW-twidth(tt,f,3))/2,SAFE_T+10,tt,f,A,3)
    centered(d,SAFE_T+70,['¿De qué película','son estos colores?'],inter(70),C,84)
    y0=SAFE_T+300; hh=SH-SAFE_B-56-100-y0; h=hh//5; y=y0
    for i in orden:
        b,g,r=[int(v) for v in cen[i]]; d.rectangle([106,y,SW-106,y+h-12],fill=(r,g,b))
        hx='#%02X%02X%02X'%(r,g,b); fm=mono(26); col=K if (r+g+b)>380 else C; d.text((136,y+h-12-48),hx,font=fm,fill=col); y+=h
    iso_story(im); im.save(s['out']+'-1.png')
    im=photo(s['img'],SW,SH,s.get('fx',.5),.45,bottom=.9,start=.4); shade_top(im,620,.9); d=ImageDraw.Draw(im)
    tt='ADIVINA POR LA PALETA · RESPUESTA'; track(d,(SW-twidth(tt,f,3))/2,SAFE_T+10,tt,f,A,3)
    TL=balanced(s['respuesta'],inter(84),SW-200); y=centered(d,SH-SAFE_B-56-80-len(TL)*96-60,TL,inter(84),C,96)
    centered(d,y+6,[s['datos']],ital(46),G,56); iso_story(im); im.save(s['out']+'-2.png')

def esta_o_esta(s):
    """Juego rotativo: dos películas, el público responde 1 o 2."""
    im=Image.new('RGB',(SW,SH),K); GAP=140; hh=(SH-SAFE_T-SAFE_B-56-60-GAP)//2
    for k,o in enumerate(s['opciones']):
        y=SAFE_T+k*(hh+GAP); p=photo(o['img'],SW,hh,o.get('fx',.5),.4,bottom=.8,start=.4,seed=k+2); im.paste(p,(0,y))
        d=ImageDraw.Draw(im); d.text((106,y+hh-120),str(k+1),font=mono(40),fill=A); d.text((106,y+hh-76),o['titulo'],font=inter(54),fill=C)
    d=ImageDraw.Draw(im); q=s.get('pregunta','¿Esta o esta?'); f=serif(64,600); w=f.getlength(q)+80; cy=SAFE_T+hh+GAP//2
    d.text(((SW-f.getlength(q))/2,cy-44),q,font=f,fill=C)
    iso_story(im); im.save(s['out']+'.png')

if __name__=='__main__':
    s=json.load(open(sys.argv[1])); {'noticia':noticia,'revelado':revelado,'paleta':paleta,'esta_o_esta':esta_o_esta}[s['tipo']](s)
