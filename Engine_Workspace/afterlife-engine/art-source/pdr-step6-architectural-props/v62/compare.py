from pathlib import Path
from collections import Counter
import json,os,math,hashlib
from PIL import Image
E=Path(os.environ['EV'])
def load(p):return json.loads(p.read_text())
base=(E/'baseline.sha256').read_text().split()[0]
cur=load(E/'build.json')['manifest']
result={}
for old,tag in [('control-views','after'),('control-angles','oblique'),('control/motion','motion')]:
 def take(d,sha):
  q=load(E/d/(tag+'.json'))
  assert q['manifest']==sha and not q['errors'] and q['collision']['admitted']==q['collision']['expected']==256
  for f in q['captures']:
   assert f['grade']['stable']>=4 and Image.open(E/d/(f['name']+'.png')).size==(1920,1080)
  return q
 ref=take(old,base);live=take(tag,cur)
 assert live['roster']==ref['roster'] and len(live['roster'])==256
 assert len(ref['captures'])==len(live['captures'])=={'after':10,'oblique':13,'motion':14}[tag]
 for a,b in zip(ref['captures'],live['captures']):
  assert a['name']==b['name'] and a['pose']==b['pose']
  x,y=(v['settings']['camera'] for v in (a,b))
  for k in ('fov','aspect','exposure','tonemap','colorLutStrength','bloomQuality','near','far'):assert x['lens'][k]==y['lens'][k]
  for k in ('outputExtent','workExtent','effective','tapCount','passCount'):assert x['depthOfField'][k]==y['depthOfField'][k]
  assert x['view']['resolutionScale']==y['view']['resolutionScale']==1
  p=b['plants'];assert p['lastError'] is None and p['spawnedHighPolySpecimens']==46 and p['activeDeformingVariants']==10
  if tag=='motion':assert a['plants']['lastActiveVariants']==p['lastActiveVariants']
 result[tag]=[r['name'] for r in live['captures']]
 if tag=='motion':
  rows=[x['plants'] for x in live['captures'][:3]]
  assert all(y['updates']>x['updates'] and x['maxTipDisplacementM']!=y['maxTipDisplacementM'] for x,y in zip(rows,rows[1:]))
  result['tips']=[x['maxTipDisplacementM'] for x in rows]
 if tag!='after':continue
 # Independent broad bound using measured world vertices or transformed conservative boxes.
 names=live['offStage'];assert names
 danger=[];unresolved=[];tested=[]
 for folder in (old,tag):
  b=load(E/folder/'bounds-after.json')
  for n in set(names):
   group=[r for r in b if r['name']==n and r['min'] and r['max']]
   if not group:unresolved.append(n)
   for r in group:
    if max(r['dimensions'])<1e-6:continue
    x,y,z=r['min'];X,Y,Z=r['max']
    for x0,y0,z0,tilt in [(6.04,4.407,-39.45,52),(-6.04,4.407,-39.45,52),(-2.2,4.82,-39.6,62),(2.2,4.82,-39.6,62)]:
     reach=(y0-y)*math.tan(math.radians(tilt))
     gap=math.hypot(max(x-x0,x0-X,0),max(z-z0,z0-Z,0))-reach
     tested.append((gap,n))
     if gap<.1:danger.append([n,gap])
 result['shadow']={'excluded':len(names),'tests':len(tested),'closest':min(tested),'unresolved':sorted(set(unresolved)),'unsafe':danger}
(E/'compare.json').write_text(json.dumps(result,indent=2))
print(str(result['shadow'])[:600])
assert not result['shadow']['unsafe'] and not result['shadow']['unresolved']
