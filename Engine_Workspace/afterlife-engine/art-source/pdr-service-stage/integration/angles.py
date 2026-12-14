from pathlib import Path
import os,json
v=Path(os.environ['V']);e=Path(os.environ['EV']);v58=Path(os.environ['V58'])
a=[r for r in json.loads((v58/'inspect.json').read_text()) if r[0] in ['01-W04','02-E01','03-open','07-corner','08-vitrine','09-entry','10-hall','01-node','02-foot','02-low','02-stage']]
a.extend([['bar',[9.73,1.40,-8.04],[10.36,1.214,-8.24]],['bar-side',[10.03,1.315,-8.78],[10.36,1.23,-8.24]],['bar-overview',[8.79,1.64,-7.35],[10.46,1.22,-8.37]],['booth',[-11.38,1.2,-24.26],[-12.34,.775,-24.67]],['service',[-11.72,1.065,-25.04],[-12.21,.775,-24.81]]])
for b in json.loads((e/'placements.json').read_text())[:8]:
 x,y,z=b['pos'];s=1 if x<0 else -1
 a.append([b['name'].split('__')[0].replace('AB_TERRACE_','').replace('AB_TEA_','room-'),[x+s*(.91 if y<1 else .58),y+(.55 if y<1 else .34),z+(.32 if y<1 else .28)],[x,y+.065,z-(.28 if y<1 else 0)]])
a.extend([['dj',[.42,2.38,-40.48],[0,1.55,-41.55]],['wave',[.095,1.895,-41.435],[0,1.55,-41.836]],['loom',[-.52,1.89,-42.26],[-.242,1.55,-41.81]],['arrays',[2.48,5.08,-34.94],[6.9,5.93,-37.8]],['crown-E',[6.33,6.94,-36.91],[6.9,7.455,-37.8]],['crown-W',[-6.33,6.94,-36.91],[-6.9,7.455,-37.8]],['shoes',[6.38,6.55,-36.72],[6.9,6.14,-37.8]],['attic',[6.31,8.70,-36.91],[6.9,9.08,-37.8]],['room-wide',[-22.34,1.64,-5.12],[-28.1,1.17,-4.525]]])
for i in range(5):a.append(['louver-'+str(i),[-3.24+.06*(i-2),1.11,-39.86],[-4.34,.89,-42.68]])
(v/'inspect.json').write_text(json.dumps(a,indent=1))
s=(v58/'capture.mjs').read_text().replace('report.captures.push({name,plants','const ab=await worker.evaluate(()=>globalThis.__pdrD189Calibration.readServiceStage?.()??null);report.captures.push({name,ab,plants')
(v/'capture.mjs').write_text(s)
(e/'views.json').write_text((Path(os.environ['VV'])/'views.json').read_text())
