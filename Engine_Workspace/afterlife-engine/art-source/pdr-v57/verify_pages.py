"""Check local links, full HD pairs, image integrity and the three Blender rounds."""
from html.parser import HTMLParser
from pathlib import Path
from PIL import Image
import json,sys
root=Path(sys.argv[1])
class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links=set()
        self.frames=[]
        self.ids=set()
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.add(a['id'])
        if tag=='a':self.links.add(a['href'])
        if tag=='img':self.frames.append(a['src'])
def validate(path,count):
    page=Links()
    page.feed(path.read_text())
    assert len(page.frames)==len(set(page.frames))==count
    assert set(page.frames)<=page.links
    for s in page.links:
        if s.startswith('#'):
            assert s[1:] in page.ids
            continue
        filename=path.parent/s
        assert filename.is_file(),s
        with Image.open(filename) as im:
            if count==36:assert im.size==(1920,1080)
            im.verify()
    return {'shots':count,'links':len(page.links)}
reports={name:validate(root/name,n) for name,n in [('Blender检查.html',72),('实机对照.html',36)]}
for sub in ('repeat','steady'):
    title=sub+'/实机对照.html'
    if (root/title).exists():
        reports[title]=validate(root/title,36)
print(reports)
(root/'pages.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2))
