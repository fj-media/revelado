import sys,json
from lib import *
from crit import bg,W,H,M,MX
def balanced(t,f,mw):
    BL=wrap(t,f,mw)
    for w in range(mw,500,-20):
        L=wrap(t,f,w)
        if len(L)>len(BL): break
        BL=L
    return BL
def ital(s):
    f=ImageFont.truetype(FD+'CormorantGaramond-Italic[wght].ttf',s); f.set_variation_by_axes([500]); return f
spec=json.load(open(sys.argv[1])); out=spec['out']; S=spec['laminas']; n=len(S)+2; F=spec['ficha']
P=spec['portada']; im=bg(P['img'],P.get('fx',.5),seed=1); d=ImageDraw.Draw(im)
track(d,MX,M,P['etiqueta'],mono(26),A,3)
t=inter(112); fi=ital(46); FL=balanced(P['frase'],fi,W-2*MX)
y=H-M-len(FL)*54-24-len(P['titulo'])*118
for l in P['titulo']: d.text((MX-4,y),l,font=t,fill=C); y+=118
y+=24
for l in FL: d.text((MX,y),l,font=fi,fill=G); y+=54
im.save(f'{out}-01.png')
iso=logo('imagotipo-crema.svg',22)
for k,a in enumerate(S,2):
    im=bg(a['img'],a.get('fx',.5),seed=k); d=ImageDraw.Draw(im)
    track(d,MX,M,f"{F} · {k}/{n}",mono(24),A,3)
    body=inter(36,400); BL=balanced(a['texto'],body,W-2*MX)
    y=H-M-22-44-len(BL)*50
    d.text((MX,y-40-84),a['nombre'],font=serif(80,600),fill=C)
    for l in BL: d.text((MX,y),l,font=body,fill=G); y+=50
    im.paste(iso,(MX,H-M-22),iso); im.save(f'{out}-{k:02d}.png')
Z=spec['cierre']; im=bg(Z['img'],Z.get('fx',.5),bottom=.9,start=.1,seed=99)
im=Image.blend(im,Image.new('RGB',(W,H),K),.55); d=ImageDraw.Draw(im)
track(d,MX,M,f"{F} · {n}/{n}",mono(24),A,3)
f=serif(84,600); L=balanced(Z['titulo'],f,W-2*MX); y=H-M-22-60-60-len(L)*96
for l in L: d.text((MX,y),l,font=f,fill=C); y+=96
d.text((MX,y+24),Z['pregunta'],font=ital(50),fill=A)
im.paste(iso,(MX,H-M-22),iso); im.save(f'{out}-{n:02d}.png'); print(n)
