"""Original GUI pieces for the Diwan. Rebuild with Python and Pillow 13.0.
Coordinates are CK3 layout units. No game art is read or redistributed here.
"""
from pathlib import Path
from math import pi, sin, cos, hypot
from random import Random
from PIL import Image, ImageDraw

DEST = Path(__file__).resolve().parents[2]/'mod/gfx/interface/oumma'
S = 4
gold='#caa465'
glint='#f2d299'
bronze='#90643b'
ink='#15181c'
tile='#225055'

class Ornament:
    def __init__(self,w,h):
        self.size=(w,h)
        self.im=Image.new('RGBA',(w*S,h*S))
        self.d=ImageDraw.Draw(self.im)

    def coords(self,pts):
        return [(round(x*S),round(y*S)) for x,y in pts]

    def trace(self,pts,c,width=1):
        self.d.line(self.coords(pts),c,round(width*S),joint='curve')

    def fill(self,pts,c):
        self.d.polygon(self.coords(pts),c)

    def star(self,x,y,r,c,depth=.70):
        pts=[(x+cos(i*pi/8)*r*(depth if i%2 else 1),y+sin(i*pi/8)*r*(depth if i%2 else 1)) for i in range(16)]
        self.fill(pts,c)

    def ring(self,x,y,r,c):
        self.d.ellipse(self.coords([(x-r,y-r),(x+r,y+r)]),c)

    def jewel(self,x,y,r):
        self.star(x,y,r,bronze)
        self.star(x,y,r*.84,gold)
        self.star(x,y,r*.68,tile)
        self.ring(x,y,r*.24,glint)

    def finish(self,name):
        out=self.im.resize(self.size,Image.Resampling.LANCZOS)
        rand=Random(54)
        px=out.load()
        for y in range(out.height):
            for x in range(out.width):
                r,g,b,a=px[x,y]
                if a:
                    n=rand.randrange(-6,7)
                    px[x,y]=(max(0,r+n),max(0,g+n),max(0,b+n),a)
        out.save(DEST/(name+'.dds'))

def seal():
    a=Ornament(104,104)
    for r,c in [(51,ink),(50,bronze),(49,glint),(48,'#533b28'),(47,'#102c33'),(44,tile)]:
        a.star(52,52,r,c,.81)
    for i in range(8):
        t=i*pi/4
        def point(r,d=0):
            return (52+cos(t)*r-sin(t)*d,52+sin(t)*r+cos(t)*d)
        a.trace([point(35,-12),point(45),point(35,12)],gold,1)
        a.trace([point(35,-6),point(41),point(35,6)],'#64a29b',1)
        a.ring(*point(43),1.3,glint)
    for r,c in [(38,ink),(37,bronze),(36,gold),(35,'#674c35'),(34,ink),(33,'#283538')]:
        a.ring(52,52,r,c)
    for i in range(32):
        a.ring(52,52,32-i,'#%02x%02x%02x'%(26+i//2,30+i//2,34+i//2))
    a.finish('seal')

def arcade():
    a=Ornament(118,246)
    # Pointed arch on a recessed background. Its open centre contains the live bar.
    def arch(width,top,foot):
        right=[(59+width*sin(i*pi/80),top+45*(1-cos(i*pi/80))**.68) for i in range(41)]
        return [(59-width,foot)]+[(118-x,y) for x,y in right[:0:-1]]+right+[(59+width,foot)]
    for w,t,c in [(55,20,ink),(54,21,bronze),(53,22,gold),(52,23,'#142f35'),(46,31,'#6f583a'),(45,32,'#0f1c22')]:
        a.fill(arch(w,t,187),c)
    for side in (-1,1):
        def pt(x,y):
            return (59+side*x,y)
        for i in range(8):
            y=68+i*14
            a.trace([pt(49,y-7),pt(52,y),pt(49,y+7),pt(46,y),pt(49,y-7)],'#537276',.75)
            a.ring(*pt(49,y),1,bronze)
        for x,c in [(41,'#33474a'),(39,'#283438')]:
            a.trace([pt(x,72),pt(x,178)],c,.75)
        for y in (88,113,138):
            a.trace([pt(22,y),pt(32,y)],bronze,.75)
            a.fill([pt(29,y),pt(32,y-2),pt(35,y),pt(32,y+2)],gold)
        a.trace([pt(57,187),pt(24,187)],gold,1)
        a.trace([pt(54,190),pt(27,190)],bronze,1)
        a.jewel(*pt(49,67),6)
        a.jewel(*pt(49,187),6)
    a.jewel(59,26,6)
    a.finish('arcade')

def frieze():
    a=Ornament(496,32)
    for x in range(248):
        fade=min(x/58,1)
        for xx in (x,495-x):
            a.trace([(xx,2),(xx,30)],(22,59,62,int(165*fade)))
            for y in (2,30):
                a.trace([(xx,y),(xx+1,y)],(170,132,81,int(160*fade)),.75)
    for s in (-1,1):
        def pt(x,y):
            return (248+s*x,y)
        for x in range(147,232,14):
            a.trace([pt(x,16),pt(x+7,9),pt(x+14,16),pt(x+7,23),pt(x,16)],'#496362',.75)
            a.trace([pt(x+2,16),pt(x+7,11),pt(x+12,16),pt(x+7,21),pt(x+2,16)],bronze,.75)
        a.jewel(*pt(140,16),10)
        a.jewel(*pt(210,16),6)
    a.finish('frieze')

if __name__=='__main__':
    DEST.mkdir(parents=True,exist_ok=True)
    seal()
    arcade()
    frieze()
