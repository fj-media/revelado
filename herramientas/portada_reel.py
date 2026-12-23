"""Portada de reel (1080x1920) para Metricool (videoThumbnailUrl). Sin logo.
Los textos quedan dentro de la franja central 3:4, que es lo que se ve en la cuadrícula del perfil.
Uso: python3 portada_reel.py spec.json
spec: {"img": ruta del fotograma, "fx": 0.5, "cabecera": "SOLO EN CASA · 1990",
       "titulo": "La película que ve Kevin no existe", "sub": "Y no es el único engaño del rodaje",
       "pixelar": 0 (en juegos, p. ej. 34, para no desvelar la respuesta), "out": "publicar/AAAA-MM-DD/reel-x-portada.jpg"}
Reglas: nunca la respuesta de un juego, ningún final ni giro."""
import sys, json
from plantillas import *
def portada(s):
    im=photo(s['img'],SW,SH,s.get('fx',.5),.45,bottom=.88,start=.38,seed=5)
    if s.get('pixelar'): im=pixelate(im,s['pixelar'])
    shade_top(im,560,.8)
    d=ImageDraw.Draw(im); f=mono(30); h=s['cabecera']; track(d,(SW-twidth(h,f,3))/2,330,h,f,A,3)
    ft=inter(92,650); TL=balanced(s['titulo'],ft,SW-180)
    y=centered(d,1560-len(TL)*106-70,TL,ft,C,106)
    if s.get('sub'): centered(d,y+14,[s['sub']],ital(54),G,60)
    im.convert('RGB').save(s['out'],quality=92)
if __name__=='__main__': portada(json.load(open(sys.argv[1])))
