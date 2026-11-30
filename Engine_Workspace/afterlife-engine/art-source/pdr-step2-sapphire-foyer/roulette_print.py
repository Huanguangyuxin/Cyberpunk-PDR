"""Author the two optical prints at physical scale. Render with Pillow, e.g. python3 roulette_print.py."""
import math
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent / 'textures'
RED = {1,3,5,7,9,12,14,16,18,19,21,23,25,27,30,32,34,36}
ORDER = '0 28 9 26 30 11 7 20 32 17 5 22 34 15 3 24 36 13 1 00 27 10 25 29 12 8 19 31 18 6 21 33 16 4 23 35 14 2'.split()
WHITE = '#f7f4e8'
KEY = '#a99f88'
RED_INK = '#ae273c'
DARK = '#20232b'
GREEN = '#19795e'

@lru_cache
def face(px):
    for name in ('/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf','DejaVuSans-Bold.ttf'):
        try:
            return ImageFont.truetype(name,px)
        except OSError:
            continue
    raise RuntimeError('Missing a legible sans serif font')

def color(number):
    return GREEN if number in ('0','00') else RED_INK if int(number) in RED else DARK

def layout():
    # The end of the wheel is at v=-.56. Both native surfaces measure 1.08 x 2.22 m.
    w,h=1024,2048
    image=Image.new('RGB',(w,h),'#1b2026')
    pen=ImageDraw.Draw(image)
    def xy(u,v):
        return (round((u/1.08+.5)*w),round((v/2.22+.5)*h))
    def box(l,t,r,b,fill,outline=KEY,radius=3):
        pen.rounded_rectangle([xy(l,t),xy(r,b)],radius=radius,fill=fill,outline=outline,width=2)
    def word(u,v,txt,sz,ink=WHITE):
        pen.text(xy(u,v),txt,anchor='mm',font=face(sz),fill=ink,stroke_width=0)
    # Machined edging around the glass inlay; a fine continuous keyline remains visible in reflections.
    for inset,ink,weight in ((.010,'#928673',4),(.020,'#475154',2)):
        pen.rounded_rectangle([xy(-.54+inset,-1.11+inset),xy(.54-inset,1.11-inset)],radius=470-int(950*inset),outline=ink,width=weight)
    for j,z in enumerate(('0','00')):
        u=(-.08625,.08625)[j]
        box(u-.084,-.147,u+.084,-.063,GREEN)
        word(u,-.106,z,45)
    for k in range(36):
        row,col=divmod(k,3);u=(col-1)*.115;v=-.025+row*.074
        box(u-.0565,v-.036,u+.0565,v+.036,color(str(k+1)))
        word(u,v,str(k+1),49)
    for j in range(3):
        u=(j-1)*.115
        box(u-.0565,.828,u+.0565,.884,'#313940');word(u,.856,'2 : 1',25)
    # Side display windows use the zero-end camera orientation of each table.
    for u,items in ((-.31,('EVEN','RED','1–18')),(.31,('ODD','BLACK','19–36'))):
        for k,label in enumerate(items):
            v=.08+.295*k
            half=.102 if k<2 else .074
            box(u-half,v-.10,u+half,v+.10,'#242c33','#8a8476',6)
            if k==1:
                px,py=xy(u,v)
                pen.polygon([(px,py-29),(px+44,py),(px,py+29),(px-44,py)],
                            fill=RED_INK if label=='RED' else '#0d1017',outline=KEY,width=2)
            else: word(u,v,label,28)
    image.save(ROOT/'SF_Roulette_Table_Print.png',optimize=True)

def wheel():
    # Radial artwork, 38 sectors, one for each actual cut pocket beneath the numbered band.
    size=1024;center=size/2;image=Image.new('RGB',(size,size),'#1e2128')
    pen=ImageDraw.Draw(image)
    for j,label in enumerate(ORDER):
        a=j*360/38;step=360/38
        pen.pieslice((1,1,size-2,size-2),start=a-90-step/2,end=a-90+step/2,fill=color(label))
        x=center+math.sin(math.radians(a))*center*.907
        y=center-math.cos(math.radians(a))*center*.907
        digit=Image.new('RGBA',(84,84))
        ImageDraw.Draw(digit).text((42,42),label,anchor='mm',font=face(42),fill=WHITE)
        # Text ascenders point inwards, and digits read left-to-right from the outer rail.
        digit=digit.rotate(180-a,resample=Image.Resampling.BICUBIC)
        image.paste(digit,(round(x-42),round(y-42)),digit)
    image.save(ROOT/'SF_Roulette_Wheel_Print.png',optimize=True)

if __name__=='__main__':
    assert set(ORDER)=={'00',*map(str,range(37))} and len(ORDER)==38
    layout()
    wheel()
