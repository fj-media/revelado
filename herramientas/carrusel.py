"""Carrusel genérico de Revelado. Sirve para todos los formatos de carrusel del catálogo.
spec: {out, ficha, portada{estilo:oscura|marco, img, fx, etiqueta, titulo[], frase},
       laminas:[{tipo:texto|numerada|cifra|plano|paleta, ...}], cierre{img, titulo, pregunta}}"""
import sys,json
from lib import *
from crit import bg,W,H,M,MX
def balanced(t,f,mw):
    BL=wrap(t,f,mw)
    for w in range(mw,400,-20):
        L=wrap(t,f,w)
        if len(L)>len(BL): break
        BL=L
    return BL
def ital(s):
    f=ImageFont.truetype(FD+'CormorantGaramond-Italic[wght].ttf',s); f.set_variation_by_axes([500]); return f
CREMA=(237,230,216); AMB_OSC=(143,90,18); SUAVE=(74,70,63)
def foto(p,w,h,fx=.5,fy=.45,seed=1):
    return topil(grain(grade(fit(p,w,h,fx,fy),bottom=0,vig=.5).astype(np.uint8),seed=seed))
def portada(P,out):
    if P.get('estilo')=='marco':
        im=topil(grain(np.full((H,W,3),(216,230,237),np.uint8),amt=9,seed=3)); d=ImageDraw.Draw(im)
        fw=W-2*M; fh=860; im.paste(foto(P['img'],fw,fh,P.get('fx',.5)),(M,M))
        track(d,M,M+fh+44,P['etiqueta'],mono(26),AMB_OSC,3); y=M+fh+86
        for l in P['titulo']: d.text((M-4,y),l,font=inter(96),fill=K); y+=104
        for l in balanced(P['frase'],ital(42),W-2*M): d.text((M,y+8),l,font=ital(42),fill=SUAVE); y+=50
    else:
        im=bg(P['img'],P.get('fx',.5),seed=1); d=ImageDraw.Draw(im); track(d,MX,M,P['etiqueta'],mono(26),A,3)
        t=inter(112); FL=balanced(P['frase'],ital(46),W-2*MX); y=H-M-len(FL)*54-24-len(P['titulo'])*118
        for l in P['titulo']: d.text((MX-4,y),l,font=t,fill=C); y+=118
        y+=24
        for l in FL: d.text((MX,y),l,font=ital(46),fill=G); y+=54
    im.save(f'{out}-01.png')
def lamina(a,k,n,F,out,iso):
    tp=a.get('tipo','texto')
    if tp=='plano':
        im=topil(grain(grade(fit(a['img'],W,H,a.get('fx',.5),.45),bottom=.35,start=.75,vig=.7).astype(np.uint8),seed=k))
    elif tp=='paleta':
        im=Image.new('RGB',(W,H),K); im.paste(foto(a['img'],W,760,a.get('fx',.5),seed=k),(0,0))
    else:
        im=bg(a['img'],a.get('fx',.5),seed=k)
    d=ImageDraw.Draw(im); track(d,MX,M,f"{F} · {k}/{n}",mono(24),A,3)
    body=inter(36,400); BL=balanced(a.get('texto',''),body,W-2*MX) if a.get('texto') else []
    yb=H-M-22-44-len(BL)*50
    if tp=='texto':
        d.text((MX,yb-40-84),a['nombre'],font=serif(80,600),fill=C)
    elif tp=='numerada':
        TL=balanced(a['nombre'],serif(76,600),W-2*MX-150); y=yb-34-38-len(TL)*84
        d.text((MX,y-20),str(a['n']),font=inter(150,700),fill=A)
        for l in TL: d.text((MX+150,y),l,font=serif(76,600),fill=C); y+=84
        d.text((MX+150,y+2),a.get('datos',''),font=mono(26),fill=G)
    elif tp=='cifra':
        f=inter(220,700); d.text((MX-8,yb-60-90-230),a['cifra'],font=f,fill=A)
        d.text((MX,yb-60-90+10),a['nombre'],font=serif(60,600),fill=C)
    elif tp=='plano':
        d.text((MX,yb-40-84),a['nombre'],font=serif(72,600),fill=C)
    elif tp=='paleta':
        px=cv2.resize(cv2.imread(a['img']),(240,135),interpolation=cv2.INTER_AREA).reshape(-1,3).astype(np.float32)
        _,lab,cen=cv2.kmeans(px,5,None,(cv2.TERM_CRITERIA_EPS+cv2.TERM_CRITERIA_MAX_ITER,30,1),6,cv2.KMEANS_PP_CENTERS)
        cen=sorted(cen,key=lambda c:c.sum()); sw=(W-2*MX)//5
        for i,c in enumerate(cen):
            b,g,r=[int(v) for v in c]; x=MX+i*sw; d.rectangle([x,800,x+sw-10,960],fill=(r,g,b)); d.text((x,972),'#%02X%02X%02X'%(r,g,b),font=mono(20),fill=G)
        d.text((MX,yb-40-84),a['nombre'],font=serif(72,600),fill=C)
    for l in BL: d.text((MX,yb),l,font=body,fill=G); yb+=50
    im.paste(iso,(MX,H-M-22),iso); im.save(f'{out}-{k:02d}.png')
def cierre(Z,n,F,out,iso):
    im=bg(Z['img'],Z.get('fx',.5),bottom=.9,start=.1,seed=99); im=Image.blend(im,Image.new('RGB',(W,H),K),.55); d=ImageDraw.Draw(im)
    track(d,MX,M,f"{F} · {n}/{n}",mono(24),A,3)
    f=serif(84,600); L=balanced(Z['titulo'],f,W-2*MX); y=H-M-22-60-60-len(L)*96
    for l in L: d.text((MX,y),l,font=f,fill=C); y+=96
    d.text((MX,y+24),Z['pregunta'],font=ital(50),fill=A); im.paste(iso,(MX,H-M-22),iso); im.save(f'{out}-{n:02d}.png')
if __name__=='__main__':
    s=json.load(open(sys.argv[1])); S=s['laminas']; n=len(S)+(2 if s.get('cierre') else 1); iso=logo('imagotipo-crema.svg',22)
    portada(s['portada'],s['out'])
    for k,a in enumerate(S,2): lamina(a,k,n,s['ficha'],s['out'],iso)
    if s.get('cierre'): cierre(s['cierre'],n,s['ficha'],s['out'],iso)
    print(n)
