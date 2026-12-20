import sys,json,math
from lib import *
W,H,M=1080,1350,72; MX=106
def topshade(im,h=320,a=.7):
    g=Image.linear_gradient('L').rotate(180).resize((W,h)).point(lambda v:int(v*a)); im.paste(Image.new('RGB',(W,h),K),(0,0),g)
def star(d,cx,cy,r,fill):
    pts=[(cx+(r if i%2==0 else r*.45)*math.sin(i*math.pi/5),cy-(r if i%2==0 else r*.45)*math.cos(i*math.pi/5)) for i in range(10)]
    d.polygon(pts,fill=fill)
def stars(im,x,y,r,val,gap=None):
    gap=gap or r*2.35
    for i in range(5):
        cx=x+r+i*gap; cy=y+r
        lay=Image.new('RGBA',im.size,(0,0,0,0)); dl=ImageDraw.Draw(lay)
        star(dl,cx,cy,r,(110,104,94,255))
        f=max(0,min(1,val-i))
        if f>0:
            l2=Image.new('RGBA',im.size,(0,0,0,0)); star(ImageDraw.Draw(l2),cx,cy,r,A+(255,))
            m=Image.new('L',im.size,0); ImageDraw.Draw(m).rectangle((cx-r,0,cx-r+2*r*f,H),fill=255)
            lay.paste(l2,(0,0),Image.composite(l2,Image.new('RGBA',im.size,(0,0,0,0)),m).split()[3])
        im.paste(lay,(0,0),lay)
    return x+4*gap+2*r
def nota(v): return (('%g'%v).replace('.',','))
def bg(p,fx=.5,bottom=.85,start=.3,seed=0):
    img=grain(grade(fit(p,W,H,fx),cy=.4,bottom=bottom,start=start).astype(np.uint8),seed=seed)
    im=topil(img); topshade(im); return im
def main():
    spec=json.load(open(sys.argv[1])); out=spec['out']; n=len(spec['apartados'])+2
    F=spec['ficha']
    # portada
    im=bg(spec['portada']['img'],spec['portada'].get('fx',.5),seed=1); d=ImageDraw.Draw(im)
    track(d,MX,M,'CRÍTICA · '+spec['datos'],mono(26),A,3)
    t=inter(112); L=spec['portada']['titulo']; fi=ImageFont.truetype(FD+'CormorantGaramond-Italic[wght].ttf',46); fi.set_variation_by_axes([500])
    FL=wrap(spec['portada']['frase'],fi,W-2*MX)
    y=H-M-len(FL)*54-24-len(L)*118-96
    stars(im,MX,y,30,spec['final']); y+=96
    for l in L: d.text((MX-4,y),l,font=t,fill=C); y+=118
    y+=24
    for l in FL: d.text((MX,y),l,font=fi,fill=G); y+=54
    im.save(f'{out}-01.png')
    iso=logo('imagotipo-crema.svg',22)
    for k,a in enumerate(spec['apartados'],2):
        im=bg(a['img'],a.get('fx',.5),seed=k); d=ImageDraw.Draw(im)
        track(d,MX,M,f"{F} · {k}/{n}",mono(24),A,3)
        body=inter(36,400); BL=wrap(a['texto'],body,W-2*MX)
        for mw in range(W-2*MX,500,-20):
            L2=wrap(a['texto'],body,mw)
            if len(L2)>len(BL): break
            BL=L2
        y=H-M-22-44-len(BL)*50
        yb=y
        y0=yb-40-56-30-84
        d.text((MX,y0),a['nombre'],font=serif(80,600),fill=C)
        xe=stars(im,MX,y0+108,22,a['nota'])
        track(d,xe+24,y0+106,nota(a['nota'])+'/5',mono(30),A,2)
        for l in BL: d.text((MX,y),l,font=body,fill=G); y+=50
        im.paste(iso,(MX,H-M-22),iso)
        im.save(f'{out}-{k:02d}.png')
    # resumen
    im=bg(spec['resumen']['img'],spec['resumen'].get('fx',.5),bottom=.9,start=.1,seed=99)
    im=Image.blend(im,Image.new('RGB',(W,H),K),.75); d=ImageDraw.Draw(im)
    track(d,MX,M,f"{F} · {n}/{n}",mono(24),A,3)
    d.text((MX,M+70),'La nota',font=serif(84,600),fill=C)
    y=M+210; fr=inter(34,500); fm=mono(30)
    for lab,v in spec['tabla']:
        d.text((MX,y),lab,font=fr,fill=C); s=nota(v)+'/5'; w=twidth(s,fm,2)
        x0=MX+fr.getlength(lab)+18; x1=W-MX-w-18
        for x in range(int(x0),int(x1),14): d.ellipse((x,y+24,x+3,y+27),fill=(90,86,78))
        track(d,W-MX-w,y+2,s,fm,A,2); y+=64
    y+=24; d.line((MX,y,W-MX,y),fill=(70,67,60),width=2); y+=34
    d.text((MX,y+8),'Nota final',font=serif(64,600),fill=C)
    s=nota(spec['final']); f=inter(96,600); f2=inter(40); w2=f2.getlength('/5')
    d.text((W-MX-w2,y+46),'/5',font=f2,fill=G); d.text((W-MX-w2-8-f.getlength(s),y-14),s,font=f,fill=A)
    fi=ImageFont.truetype(FD+'CormorantGaramond-Italic[wght].ttf',50); fi.set_variation_by_axes([500])
    d.text((MX,y+150),'¿Y tú, qué nota le pones?',font=fi,fill=G)
    im.paste(iso,(MX,H-M-22),iso)
    im.save(f'{out}-{n:02d}.png'); print(n)
if __name__=="__main__": main()
