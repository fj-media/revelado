import numpy as np, cv2, cairosvg, io
from PIL import Image, ImageDraw, ImageFont
C=(237,230,216); A=(232,161,58); G=(184,178,167); K=(11,11,11)
import os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FD=R+'/fuentes/'
def inter(s,w=600):
    f=ImageFont.truetype(FD+'Inter-var.ttf',s)
    try: f.set_variation_by_axes([min(32,max(14,s)),w])
    except Exception: f=ImageFont.truetype(FD+'Inter600.ttf',s)
    return f
def serif(s,w=500):
    f=ImageFont.truetype(FD+'CormorantGaramond[wght].ttf',s); f.set_variation_by_axes([w]); return f
def mono(s): return ImageFont.truetype(FD+'PlexMono.ttf',s)
def fit(path,W,H,fx=0.5,fy=0.5):
    img=cv2.imread(path); h,w=img.shape[:2]; s=max(W/w,H/h)
    img=cv2.resize(img,(round(w*s),round(h*s)),interpolation=cv2.INTER_AREA)
    x=int((img.shape[1]-W)*fx); y=int((img.shape[0]-H)*fy); return img[y:y+H,x:x+W]
def grade(img,cy=0.45,bottom=0.72,start=0.5,vig=1.0):
    H,W=img.shape[:2]; yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    g=cv2.cvtColor(cv2.cvtColor(img,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR)
    img=cv2.addWeighted(img,0.85,g,0.15,0).astype(np.float32)
    r=np.sqrt(((xx-W/2)/(W*0.62))**2+((yy-H*cy)/(H*0.62))**2)
    v=np.clip(1-vig*0.75*np.clip(r-0.45,0,1)**1.4*1.6,0.18,1)
    gr=np.clip((yy-H*start)/(H*(1-start)),0,1)**1.3
    return img*(v*(1-bottom*gr))[...,None]
def grain(img,amt=16,seed=7):
    H,W=img.shape[:2]; n=cv2.GaussianBlur(np.random.default_rng(seed).normal(0,1,(H,W)).astype(np.float32),(0,0),0.7)
    return np.clip(img.astype(np.float32)+n[...,None]*amt,0,255).astype(np.uint8)
def topil(img): return Image.fromarray(cv2.cvtColor(img,cv2.COLOR_BGR2RGB))
def logo(name,h,color='#EDE6D8'):
    s=open(R+'/marca/'+name).read().replace('#EDE6D8',color)
    png=cairosvg.svg2png(bytestring=s.encode(),output_height=h*4)
    im=Image.open(io.BytesIO(png)).convert('RGBA'); return im.resize((round(im.width/4),h),Image.LANCZOS)
def track(d,x,y,t,f,fill,sp):
    for ch in t: d.text((x,y),ch,font=f,fill=fill); x+=f.getlength(ch)+sp
    return x
def twidth(t,f,sp): return sum(f.getlength(c)+sp for c in t)-sp
def wrap(t,f,maxw):
    out=[];cur=''
    for w in t.split():
        n=(cur+' '+w).strip()
        if f.getlength(n)<=maxw: cur=n
        else: out.append(cur);cur=w
    out.append(cur);return out
_fc=None
def subject_fx(path,W,H,default):
    global _fc
    if _fc is None: _fc=[cv2.CascadeClassifier(R+'/modelos/'+n+'.xml') for n in ('frontalface_default','profileface')]
    im=cv2.imread(path); h,w=im.shape[:2]; s=800/w
    g=cv2.cvtColor(cv2.resize(im,None,fx=s,fy=s),cv2.COLOR_BGR2GRAY)
    faces=[]
    for c in _fc: faces+=list(c.detectMultiScale(g,1.1,6,minSize=(36,36)))
    if not faces: return default
    x,y,fw,fh=max(faces,key=lambda f:f[2]); cx=(x+fw/2)/800
    sc=max(W/w,H/h); ww=W/sc
    if w-ww<1: return 0.5
    return float(np.clip((cx*w-ww/2)/(w-ww),0,1))
def fx_cx(path,W,H,cx):
    im=cv2.imread(path); h,w=im.shape[:2]; sc=max(W/w,H/h); ww=W/sc
    return float(np.clip((cx*w-ww/2)/(w-ww),0,1))
