"""Invalidate static projection assumptions when authors change lighting or targets."""
from pathlib import Path
import math,os,hashlib,json
E=Path(os.environ['EV']);S=Path(os.environ['S'])
ref=json.loads((E/'frozen.json').read_text())
for name in ('pdr-stage-wing-wash.ts','pdr-fixtures-d051.ts','pdr-forgeax-brand-lighting.ts','pdr-fixed-lighting.json','pdr-local-light-budget.ts','pdr-newlayout.pack.ts'):
 key='assets/'+name
 assert hashlib.sha256((S/key).read_bytes()).hexdigest()==ref[key],name+' changed, audit sweep and rerun bounds test'
assert json.loads((S/'assets/pdr-fixed-lighting.json').read_text())['shadowNumbers']==[19,20,24,25]
def bound(dx,dy,dz,outer,slope):
 tilt=math.atan2(math.hypot(dx,dz),dy)
 angle=tilt+math.atan(math.sqrt(2)*math.tan(math.radians(outer)))
 assert angle<math.pi/2 and math.tan(angle)<slope
 return dict(tilt=math.degrees(tilt),angle=math.degrees(angle),tangent=math.tan(angle),limit=slope)
report={'19/20':bound(7.35-6.04,4.407-.07,39.45-37.35,16,1.30),
 '24/25':bound(3.2+1.65-2.2,4.82-.35,39.6-38.8+2.3,13.5,1.90),
 'headTest':bound(2.5+.9-2.2,4.82-.45,39.6-39.35,13.5,1.90)}
a=json.loads((E/'after/after.json').read_text())
names=a['offStage'];assert len(set(names))==len(names)
bounds=json.loads((E/'after/bounds-after.json').read_text())
for k,x0,y0,z0,slope in [('19/20',6.04,4.407,-39.45,1.30),('24/25',2.2,4.82,-39.6,1.90)]:
 checks=[]
 for name in names:
  r,=[r for r in bounds if r['name']==name]
  x,y,z=r['min'];X,Y,Z=r['max']
  reach=max(0,y0-y)*slope
  gap=max(x-x0-reach,-X-x0-reach,z-z0-reach,z0-Z-reach,y-y0)
  assert gap>1,(name,k,gap)
  checks.append((gap,name))
 report[k].update(count=len(checks),minGap=min(checks))
(E/'shadow-envelope.json').write_text(json.dumps(report,indent=2))
print(report)
