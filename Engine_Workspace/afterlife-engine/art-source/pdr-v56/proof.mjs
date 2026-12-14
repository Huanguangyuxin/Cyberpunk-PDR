import {readFileSync,statSync,writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {join} from 'node:path';
const [dist,out]=process.argv.slice(2);
const sha=path=>createHash('sha256').update(readFileSync(path)).digest('hex');
const manifest=join(dist,'forgeax-dist.json');
const {artifacts}=JSON.parse(readFileSync(manifest,'utf8'));
let bytes=0;
for(const item of artifacts){
  const path=join(dist,item.path);
  if(statSync(path).size!==item.bytes || sha(path)!==item.sha256) throw Error(item.path);
  bytes+=item.bytes;
}
const summary={dist,manifest:sha(manifest),artifacts:artifacts.length,bytes};
writeFileSync(join(out,'build.json'),JSON.stringify(summary,null,2));
console.log(summary);
