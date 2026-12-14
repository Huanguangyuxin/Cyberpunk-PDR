import {readFileSync, writeFileSync} from 'node:fs';
import {stripTypeScriptTypes} from 'node:module';
import assert from 'node:assert/strict';
const {EV,A,S}=process.env;
const load=(root,optimized)=>{
 const src=readFileSync(root+'/assets/pdr-botanical-motion.ts','utf8');
 const piece=(from,to)=>src.slice(src.indexOf(from),src.indexOf(to,src.indexOf(from)));
 const source=piece('export const BOTANICAL_WIND_PROFILES','};')+'};\n'+piece('function hash01','function computeAabb')+
   piece(optimized?'function windWeights':'export function deformBotanicalMesh',optimized?'type WindWrite':'interface RuntimeDeformVariant');
 return Function(stripTypeScriptTypes(source.replaceAll('export ',''))+';return [BOTANICAL_WIND_PROFILES,deformBotanicalMeshInPlace,'+(optimized?'uv=>windState(windWeights(uv))':'()=>undefined')+']')();
};
const [profiles,v61]=load(A,false),[p,v62,cached]=load(S,true);
assert.deepEqual(profiles,p);
const bytes=readFileSync('assets/PDR-Step8-Botanicals.glb'),end=20+bytes.readUInt32LE(12),g=JSON.parse(bytes.subarray(20,end));
const attr=id=>{
 const a=g.accessors[id],v=g.bufferViews[a.bufferView];
 assert(a.componentType===5126&&!v.byteStride);
 return new Float32Array(bytes.buffer,bytes.byteOffset+end+8+(v.byteOffset||0)+(a.byteOffset||0),a.count*Number(a.type[3]));
};
const jobs=[],report={peakError:{position:0,normal:0,tangent:0,peak:0},locked:0,variants:[],times:[0,.017,.25,.9,1.76,3,5.24,10,20,60,90,180,1024,3600,86400]};
for(const [i,name] of Object.keys(profiles).entries()){
 const m=g.meshes[[1,4,3,2,0][i]];
 for(let seed=2*i+1;seed<=2*i+2;seed++){
 const profile={...profiles[name],variantSeed:seed};
 const parts=m.primitives.map(({attributes:a})=>{
  const [pos,n,t,u]=['POSITION','NORMAL','TANGENT','TEXCOORD_1'].map(k=>attr(a[k]));
  const outputs=()=>[pos.slice(),n.slice(),t.slice()],o=outputs(),c=outputs(),w=cached(u);
  const before=time=>v61(pos,n,t,u,...o,profile,time),after=time=>v62(pos,n,t,u,...c,profile,time,w);
  jobs.push([before,after]);
  for(const time of report.times){
   const error=report.peakError;
   error.peak=Math.max(error.peak,Math.abs(before(time)-after(time)));
   for(const [j,key] of ['position','normal','tangent'].entries()){
    for(let k=0;k<c[j].length;k++)error[key]=Math.max(error[key],Math.abs(c[j][k]-o[j][k]));
   }
   for(let v=0;v<pos.length/3;v++)if(u[2*v]<=.0005){
    if(!time)report.locked++;
    for(let j=0;j<3;j++)assert.equal(c[0][v*3+j],pos[v*3+j]);
   }
  }
  return pos.length/3;
 });
 report.variants.push({name,seed,mesh:m.name,parts});
 }
}
const measure=(i,n)=>{
 const start=performance.now();
 for(let k=0;k<n;k++)for(const job of jobs)job[i](k/15);
 return (performance.now()-start)/n;
};
measure(0,10);measure(1,10);
report.timingMs=[[],[]];
for(let i=0;i<8;i++)for(const j of [i%2,1-i%2])report.timingMs[j].push(measure(j,6));
report.medianMs=report.timingMs.map(a=>{let x=a.slice().sort((a,b)=>a-b);return (x[3]+x[4])/2});
console.log(report.peakError,report.locked,report.medianMs);
writeFileSync(EV+'/wind.json',JSON.stringify(report,null,2));
assert(Math.max(...Object.values(report.peakError))<1e-6&&report.locked>0);
