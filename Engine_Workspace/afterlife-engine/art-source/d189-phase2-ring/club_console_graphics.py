"""Author source for the original touch-glass artwork. Run with Pillow from this directory."""
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
FONT_DIR = Path('/System/Library/Fonts/Supplemental')
NORMAL = 'Arial.ttf'
BOLD = 'DIN Alternate Bold.ttf'
MONO = 'Andale Mono.ttf'


def draw_display(label, accent):
    image = Image.new('RGB', (2048, 768), (9, 18, 23))
    draw = ImageDraw.Draw(image)
    ivory = (188, 206, 197)
    grey = (82, 116, 116)
    line = (40, 71, 73)
    def txt(x, y, size, message, color=ivory, font=NORMAL, anchor='la'):
        draw.text((x, y), message, fill=color, font=ImageFont.truetype(str(FONT_DIR / font),size), anchor=anchor)
    def rule(coords, color=line, width=2):
        draw.line(coords, fill=color, width=width)
    draw.rounded_rectangle((12, 12, 2035, 755), radius=23, outline=line, width=3)
    txt(70, 52, 28, 'ROULETTE', ivory, BOLD)
    txt(290, 63, 18, 'OPTICAL TABLE', grey, MONO)
    txt(1977, 59, 20, 'STATION ' + label, accent, MONO, 'ra')
    rule((70, 112, 1978, 112))
    # The optical generator occupies the left bay; its printed receiver ring remains visible through the projection.
    cx, cy = 378, 390
    for r, c, w in ((212,line,3), (187,grey,3), (159,line,2), (129,grey,2), (102,line,3)):
        draw.ellipse((cx-r,cy-r,cx+r,cy+r), outline=c,width=w)
    for i in range(60):
        angle=math.tau*i/60
        r=202 if i%5 else 188
        rule((cx+r*math.cos(angle),cy+r*math.sin(angle),cx+210*math.cos(angle),cy+210*math.sin(angle)), accent if i%5==0 else grey, 3)
    txt(cx, cy, 54, 'R', grey, BOLD, 'mm')
    rule((674,152,674,612))
    reds={1,3,5,7,9,12,14,16,18,19,21,23,25,27,30,32,34,36}
    left, top, dx, dy=799, 166, 95, 100
    draw.rounded_rectangle((698,top,783,top+3*dy-5),12,fill=(18,51,46),outline=grey,width=2)
    txt(740,top+dy*1.47,48,'0',accent,BOLD,'mm')
    for col in range(12):
        for row in range(3):
            number=3*(col+1)-row; x=left+col*dx; y=top+row*dy
            tint=(53,26,37) if number in reds else (15,33,39)
            draw.rounded_rectangle((x,y,x+dx-5,y+dy-5),7,fill=tint,outline=line,width=2)
            txt(x+dx*.49,y+dy*.48,40,str(number), (221,139,149) if number in reds else ivory,BOLD,'mm')
    for i,val in enumerate(('1  –  12','13  –  24','25  –  36')):
        a=left+i*4*dx
        draw.rounded_rectangle((a,478,a+4*dx-6,536),7,outline=line,width=2)
        txt(a+2*dx,507,24,val,grey,MONO,'mm')
    for i,word in enumerate(('1 — 18','EVEN','RED','BLACK','ODD','19 — 36')):
        a=left+i*2*dx
        draw.rounded_rectangle((a,550,a+2*dx-6,611),6,outline=line,width=2)
        txt(a+dx,579,20,word, accent if i==2 else ivory, MONO,'mm')
    rule((70,642,1978,642))
    txt(70,674,21,'CREDIT   ' + ('02480' if label=='01' else '06735'),accent,MONO)
    txt(770,677,19,'LAST',grey,MONO)
    for j,n in enumerate((17,8,26,3,11) if label=='01' else (24,3,21,8,29)):
        txt(900+110*j,676,22,str(n).zfill(2),ivory,MONO)
    txt(1978,675,20,'TABLE OPEN',ivory,MONO,'ra')
    image.save(HERE / ('console-touch-'+label+'.png'),optimize=True)


if __name__ == '__main__':
    draw_display('01',(100,228,213))
    draw_display('02',(255,135,157))
