from pathlib import Path
import sys,json,os
from metrics import summarize
E=Path(os.environ['EV']);r=Path(sys.argv[1])
for f,tag,sha in [(r,'v62',json.loads((E/'build.json').read_text())['manifest']),(r/'control','v61',(E/'baseline.sha256').read_text().split()[0])]:
 x=summarize(f,tag,sha)
 print(tag,x['fps'],x['frames'],x['gcPercent'],x['peakGB'])
