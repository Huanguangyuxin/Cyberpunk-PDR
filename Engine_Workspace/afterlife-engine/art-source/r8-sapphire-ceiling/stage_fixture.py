"""Apron-stage louvre, authored at installed elevation; dimensions in metres."""
import math

SHELL='Stage brushed umber bronze'
LIP='Stage machined copper edge'
DARK='Stage graphite light trap'
LENS='Sapphire stage amber silk opal'
PRISM='Stage honey prismatic glass'

def rr(cx,cy,width,length,r,height,n=6):
    """Rounded rectangle in consistent CCW order, starting at the lower right."""
    x,y=width/2,length/2
    r=min(r,x*.95,y*.95)
    corners=((x-r,-y+r,-90),(x-r,y-r,0),(-x+r,y-r,90),(-x+r,-y+r,180))
    return [(cx+a+r*math.cos(math.radians(t+i*90/n)),
             cy+b+r*math.sin(math.radians(t+i*90/n)),height)
            for a,b,t in corners for i in range(n+1)]

def band(b,outer,inner,m):
    for i,point in enumerate(outer):
        j=(i+1)%len(outer)
        b.surface((point,inner[i],inner[j],outer[j]),m)

def solid(b,cx,cy,width,length,z0,z1,r,bevel,material,edge=None):
    """Closed end casting with a rounded perimeter and two bevels at each arris."""
    edge=edge or material
    profiles=[(bevel,z1),(bevel*.32,z1-bevel*.25),(0,z1-bevel),
              (0,z0+bevel),(bevel*.32,z0+bevel*.25),(bevel,z0)]
    previous=None
    for i,(inset,z) in enumerate(profiles):
        row=rr(cx,cy,width-2*inset,length-2*inset,max(.002,r-inset),z)
        if previous is None:b.surface(row,material)
        else:band(b,previous,row,material if i==3 else edge)
        previous=row
    b.surface(previous[::-1],material)

def screw(b,cx,cy,z,side):
    """Recessed hex socket in a machined button head; axis faces the aisle."""
    def loop(rad,x,n):
        return [(cx+side*x,cy+rad*math.cos(i*math.tau/n),z+rad*math.sin(i*math.tau/n)) for i in range(n)]
    # A shared 24-vertex contour handles the round head and the hex broach.
    def hexloop(radius,x):
        base=loop(radius,x,6)
        return [tuple(a[k]+(base[(j+1)%6][k]-a[k])*u/4 for k in range(3))
                for j,a in enumerate(base) for u in range(4)]
    rows=[loop(.015,0,24),loop(.015,.003,24),loop(.013,.0055,24),
          hexloop(.0067,.0055),hexloop(.0055,.002)]
    for i,(a,c) in enumerate(zip(rows,rows[1:])):
        for k,p in enumerate(a):
            j=(k+1)%len(a)
            poly=(p,a[j],c[j],c[k])
            b.surface(poly if side==1 else poly[::-1],LIP if i<3 else DARK)
    b.surface(rows[-1] if side==1 else rows[-1][::-1],DARK)

def baffle(b,cx,cy,skew,top):
    # Thick louvre with angled end seats and a near-black upper return.
    def row(half_width,depth,z):
        x=.171
        return [(cx-x,cy-skew-depth+half_width,z),(cx+x,cy+skew-depth+half_width,z),
                (cx+x,cy+skew+depth-half_width,z),(cx-x,cy-skew+depth-half_width,z)]
    profiles=[row(.004,.024,top-.103),row(0,.024,top-.110),
              row(0,.024,top-.189),row(.004,.024,top-.195)]
    b.surface(profiles[0],DARK)
    for i,(a,c) in enumerate(zip(profiles,profiles[1:])):band(b,a,c,DARK if i<2 else SHELL)
    b.surface(profiles[-1][::-1],SHELL)

def lens(b,cx,low,high,skew0,skew1,top):
    """Individual cut-end amber block with chamfered edge and a pyramidal face."""
    xradius=.158
    def xyz(u,v,height):
        x=(2*u-1)*xradius
        start=low+(2*u-1)*skew0+.019
        end=high+(2*u-1)*skew1-.019
        return (cx+x,start+(end-start)*v,height)
    z=top-.122
    perimeter=[xyz(0,0,z),xyz(1,0,z),xyz(1,1,z),xyz(0,1,z)]
    back=[(x,y,z+.018) for x,y,z in perimeter]
    band(b,back,perimeter,LENS)
    # Broad, low-contrast moulded prisms. Tessellate the lens itself; no alpha cards.
    nx,ny=5,6
    for j in range(ny):
        for i in range(nx):
            u0,u1=i/nx,(i+1)/nx;v0,v1=j/ny,(j+1)/ny
            corners=[xyz(u0,v0,z),xyz(u1,v0,z),xyz(u1,v1,z),xyz(u0,v1,z)]
            apex=xyz((u0+u1)/2,(v0+v1)/2,z-.006)
            for k in range(4):
                b.surface([corners[k],apex,corners[(k+1)%4]],PRISM if k==1 else LENS)

def create(parts,cx,cy,length,top):
    case,endcaps,lenses,louvres,mount=parts
    y0,y1=cy-length/2,cy+length/2
    mid_length=length-.174
    # Outside casing and mouth form a single swept, hollow profile. The face runs
    # into a dark interior above the lamps. The lower edge is a real rolled corner.
    section=[(.188,.045,top-.026,SHELL),(.209,.030,top-.032,SHELL),
             (.216,.020,top-.044,LIP),(.219,.016,top-.055,SHELL),
             (.219,.016,top-.146,SHELL),(.216,.019,top-.157,SHELL),
             (.211,.024,top-.164,LIP),(.208,.027,top-.169,LIP),
             (.208,.027,top-.187,SHELL),(.203,.032,top-.195,LIP),
             (.193,.041,top-.200,LIP),(.178,.048,top-.200,SHELL),
             (.170,.055,top-.192,DARK),(.166,.059,top-.180,DARK),
             (.166,.059,top-.105,DARK)]
    prev=None
    for half,short,z,material in section:
        outline=rr(cx,cy,2*half,mid_length-2*short,.027,z)
        if prev is not None:band(case,prev,outline,material)
        prev=outline
    case.surface(prev[::-1],DARK)
    # Distinct end caps with a 7 mm shadow joint, and protected edges.
    for flip in (-1,1):
        center=cy+flip*(length/2-.048)
        solid(endcaps,cx,center,.436,.096,top-.191,top-.039,.025,.012,SHELL,LIP)
        # A darker short joint insert couples the cap to the chassis.
        center=cy+flip*(length/2-.103)
        solid(endcaps,cx,center,.404,.034,top-.170,top-.066,.010,.005,DARK)
    # Mounting saddles, 2.5 cm standoff and two fastened ears at each mounting station.
    for offset in (-length*.29,length*.29):
        station=cy+offset
        solid(mount,cx,station,.415,.174,top-.044,top+.003,.026,.010,DARK)
        for side in (-1,1):
            solid(mount,cx+side*.219,station,.016,.152,top-.125,top-.015,.012,.004,DARK)
            for gap in (-.044,.044):screw(mount,cx+side*.227,station+gap,top-.072,side)
    count=4 if length<1.9 else 6 if length<2.8 else 8
    front=y0+.160;back=y1-.160
    bounds=[front+(back-front)*i/count for i in range(count+1)]
    skews=[0 if i in (0,count) else (.071 if i%2 else -.071) for i in range(count+1)]
    for i in range(count):
        lens(lenses,cx,bounds[i],bounds[i+1],skews[i],skews[i+1],top)
        if i:baffle(louvres,cx,bounds[i],skews[i],top)
