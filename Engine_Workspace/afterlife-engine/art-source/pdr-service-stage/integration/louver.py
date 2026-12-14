"""Same screen region at five matching lateral positions, including the three louver edges.
No registration. Screen-space change includes genuine motion. Not a temporal flicker test."""
from PIL import Image
import numpy as np,os,json
from pathlib import Path
e=Path(os.environ['EV'])
x0,x1,y0,y1=1140,1340,700,737
out={'roiXYXY':[x0,y0,x1,y1],'offsetsCm':[-12,-6,0,6,12]}
for dirname in ['before','after']:
 def get(i):
  a=np.asarray(Image.open(e/dirname/f'louver-{i}.png').convert('RGB'))
  assert a.shape==(1080,1920,3)
  return np.sum(a[y0:y1,x0:x1]*[.2126,.7152,.0722],axis=2)
 stack=np.stack([get(i) for i in range(5)])
 hop=np.abs(np.diff(stack,axis=0))
 dx=np.abs(np.diff(stack,axis=2))
 out[dirname]={'meanScreenDelta':float(hop.mean()),'p95ScreenDelta':float(np.percentile(hop,95)),'horizontalDiffMean':float(dx.mean()),'horizontalDiffP95':float(np.percentile(dx,95))}
print(out)
(e/'louver.json').write_text(json.dumps(out,indent=2))
