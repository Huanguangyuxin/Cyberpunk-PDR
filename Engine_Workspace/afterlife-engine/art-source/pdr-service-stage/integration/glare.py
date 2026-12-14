from PIL import Image
import numpy as np,os,json
from pathlib import Path
e=Path(os.environ['EV'])
x0,x1,y0,y1=1040,1345,620,872
out={'roiXYXY':[x0,y0,x1,y1],'area':(x1-x0)*(y1-y0),'pixels':{}}
for name in ['before/03-open','mask/hot','pinpoint/stop-local',*[f'pinpoint/light-{j}' for j in range(6)],'tune/source','after/03-open']:
 a=np.asarray(Image.open(e/(name+'.png')).convert('RGB'))
 assert a.shape==(1080,1920,3)
 Y=a[y0:y1,x0:x1].astype(float)@[.2126,.7152,.0722]
 out['pixels'][name]={'meanLuma':round(Y.mean(),2),'p99':round(float(np.percentile(Y,99)),2),'lumaOver200':int((Y>200).sum())}
print(out)
(e/'glare.json').write_text(json.dumps(out,indent=2))
