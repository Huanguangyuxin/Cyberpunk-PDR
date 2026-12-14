"""Repeat original benchmark at stabilized external power. Check both v57 controls."""
import os,json,subprocess,sys
from pathlib import Path
E=Path(os.environ['EV'])
def read(p):return json.loads((E/p).read_text())
v=Path(__file__).parent
p=subprocess.run([sys.executable,v/'verify_gates.py',E/'steady'],capture_output=True,text=True)
(E/'steady/checks.log').write_text(p.stdout+p.stderr)
g=read('steady/gates.json')
assert p.returncode==0 or g['failures']
b=read('initial-gates.json')
paired=read('paired/gates.json')
assert g['manifest']==b['manifest']==paired['manifest']
assert g['baseline']==b['baseline']==paired['baseline']
for name,rec in g['views'].items():
 rec['v57Original']=b['views'][name]['v57']
 if rec['v61']<rec['v57Original']-.5:g['failures'].append(name+' vs original v57')
w=paired['worker']
g['worker']['longGcPercent']=w['longGcPercent']
g['worker']['peakAllGB']=max(w['peakGB'],g['worker']['peakGB'])
if w['longGcPercent']>=5:g['failures'].append('GC long')
if g['worker']['peakAllGB']>=4.75:g['failures'].append('peak backingStorageSize')
g['priorRuns']=['initial-gates.json','AB/gates.json','BA/gates.json','paired/gates.json']
g['evidence']='steady'
g['power']='AC'
(E/'gates.json').write_text(json.dumps(g,indent=2))
print(g['views'],g['worker'],g['walk'],g['failures'])
assert not g['failures']
