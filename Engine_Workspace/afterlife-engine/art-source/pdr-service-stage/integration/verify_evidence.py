from pathlib import Path
import os,json,hashlib,re
from html.parser import HTMLParser
from PIL import Image
e=Path(os.environ['EV'])
class Gallery(HTMLParser):
 def __init__(self):
  super().__init__();self.ids=[];self.links=[];self.pics=[]
 def handle_starttag(self,tag,attrs):
  d=dict(attrs)
  if 'id' in d:self.ids.append(d['id'])
  if tag=='a':self.links.append(d['href'])
  if tag=='img':self.pics.append(d['src'])
g=Gallery();g.feed((e/'实机对照.html').read_text());g.close()
assert len(g.ids)==len(set(g.ids))
for path in g.links+g.pics+re.findall(r'\]\(([^)]+)\)',(e/'验收记录.md').read_text()+(e/'独立复审.md').read_text()):
 if path.startswith('#'):assert path[1:] in g.ids
 else:assert (e/path).is_file(),path
for name in set(g.pics):
 with Image.open(e/name) as img:img.verify()
assert len(set(n for n in g.pics if n.startswith('before/')))==38
assert len(set(n for n in g.pics if n.startswith('after/')))==41
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
p=Path('dist/forgeax-dist.json')
gates=json.loads((e/'gates.json').read_text())
assert sha(p)==gates['baseline' if not (e/'sync.json').exists() else 'manifest']
n=0
for a in json.loads(p.read_text())['artifacts']:
 f=p.parent/a['path']
 assert f.stat().st_size==a['bytes'] and sha(f)==a['sha256']
 n+=1
result={'pictures':len(set(g.pics)),'linked':len(g.links),'verifiedMainManifest':sha(p),'mainArtifacts':n}
print(result)
(e/'evidence-check.json').write_text(json.dumps(result,indent=2))
