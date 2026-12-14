"""Inspect actual float32 ramp grids and datum edges in the final Step 6."""
from measure import *
os.chdir(os.environ['S'])
tri,=[t for n,m,t in geom('PDR-Step6-','^S6_ENTRANCE_THRESHOLD$') if m==13]
pts=np.unique(tri.reshape(-1,3),axis=0)
slopes={'main':(2,-.06,.31,.0006,.0322,-2.45,2.45)}
for s,w in [(-1,'W'),(1,'E')]:
 slopes[w]=(0,s*13.86,s*14.31,.0006,.0322,-16.61,-13.79)
 slopes[w+' stair']=(0,s*17.595,s*17.865,.0322,.0124,-12.41,-9.99)
 for code,z in codes.items():
  if code.startswith(w):slopes[code]=(0,s*17.595,s*18.285,.0322,.0124,z-1.205,z+1.205)
assert len(pts)==len(slopes)*14
rows={}
for name,(axis,a,b,y0,y1,lo,hi) in slopes.items():
 samples=[]
 for t in np.linspace(0,1,7):
  y=y0+(y1-y0)*t*t*(3-2*t)
  for side in [lo,hi]:
   q=[a+(b-a)*t,y,side][::1 if axis==0 else -1]
   i,=np.where(abs(pts-q).max(1)<.000003)[0]
   samples.append((pts[i,1]-y)*1000)
 rows[name]={'samples':len(samples),'maxProfileErrorMm':float(max(map(abs,samples))),'lipMm':round(float(max(map(abs,samples[:2]+samples[-2:]))),4)}
 assert rows[name]['lipMm']==0 and rows[name]['maxProfileErrorMm']<.00001
print(rows)
(ev/'thresholds.json').write_text(json.dumps(rows,indent=2))
