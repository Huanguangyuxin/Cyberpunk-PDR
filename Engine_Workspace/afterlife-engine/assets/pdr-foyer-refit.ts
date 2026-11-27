import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {World} from '@forgeax/engine/ecs';
import {packInterleavedVertexAttributes} from '@forgeax/engine/geometry';
import {MeshFilter,MeshRenderer} from '@forgeax/engine/render';
import {Name,Transform} from '@forgeax/engine/scene';
import recipe from './pdr-foyer-refit.json';
import {readableMesh} from './pdr-mesh-channels';

const fittedSurfaces = new Set([
  'ARCH_WALL_SOUTH', 'Entry outer wall returns', 'BAR_COUNTER_L',
  'Bridge portal pier', 'Steel inlay', 'Threshold band',
]);

/** Fit the original structural vertices to their installed finish or joint. */
function fitInstalledSurfaces(name:string, original:Float32Array) {
  const position=original.slice();
  for(let i=0;i<position.length;i+=3){
    const x=position[i], y=position[i+1], z=position[i+2];
    if(name==='ARCH_WALL_SOUTH' && z>=-.001 && z<=.301){
      if(Math.abs(Math.abs(x)-1.1)<.0001)position[i]+=Math.sign(x)*.014;
      if(Math.abs(x)<=1.101 && Math.abs(y-2.7)<.0001)position[i+1]+=.014;
    }
    if(name==='Entry outer wall returns' && Math.abs(x+2.66)<.0001)position[i]+=.008;
    // The native pewter lip owns the front at z=-4.750. Set the supporting
    // cabinet 3 mm behind it, including both adjacent return edges.
    if(name==='BAR_COUNTER_L' && Math.abs(z+4.75)<.0001 && x>=10.249 && x<=13.251 && y<=1.061){
      position[i+2]+=.003;
    }
    // Move the entire upper bevel together. The pier ends 1 mm below the
    // lintel underside at 2.920 m and still meets its original base.
    if(name==='Bridge portal pier' && y>3.10)position[i+1]-=.211;
    if(name==='Steel inlay'||name==='Threshold band'){
      // The low runner's foot stays embedded; the crown clears both the
      // 2.9 mm stone and the higher 6.55 mm tile borders.
      if(Math.abs(y-.0033)<.00001)position[i+1]=.0093;
      if(name==='Steel inlay' && (Math.abs(y-.0033)<.00001 || Math.abs(y-.0027)<.00001)){
        // The two cross-bands own the junction. Terminate the longitudinal
        // rails at the inside edges with a 1 mm joint instead of crossing.
        if(Math.abs(z+.005)<.0001)position[i+2]=-.1085;
        if(Math.abs(z+19.795)<.0001)position[i+2]=-19.7115;
      }
    }
  }
  return position;
}

export function installFoyerRefit(world:World,assets:AssetRegistry){
  const undo:(()=>void)[]=[];
  const removed:Record<string,number>={};
  const emptyNodes:string[]=[];
  const moves:Record<string,number[]>=recipe.moves;
  const rows=Array.from(world.query({read:[Name,MeshFilter]}).unwrap(),row=>({
    entity:row.entity,name:row.get(Name).value,original:row.get(MeshFilter).assetHandle,
  }));
  try{
    for(const {entity,name,original} of rows){
      const delta=moves[name];
      if(delta){
        const [x,y,z]=world.get(entity,Transform).unwrap().pos;
        world.set(entity,Transform,{pos:[x+delta[0],y+delta[1],z+delta[2]]}).unwrap();
        undo.push(()=>{world.set(entity,Transform,{pos:[x,y,z]}).unwrap();});
      }
      const rules=recipe.retire.filter(rule=>rule.object===name);
      const recess=fittedSurfaces.has(name);
      if(!rules.length&&!recess)continue;
      const source=readableMesh(assets.read(original).unwrap());
      const indices=source.indices, positions=source.attributes.position;
      if(!indices||!(positions instanceof Float32Array))throw new Error('Missing foyer mesh geometry '+name);
      const retained:number[]=[];
      const submeshes=source.submeshes.flatMap(part=>{
        const slot=source.materialSlots[part.materialSlot].slotName;
        const slotRules=rules.filter(rule=>rule.slot===slot||rule.slot==='*');
        const start=retained.length;
        for(let i=part.indexOffset;i<part.indexOffset+part.indexCount;i+=3){
          const a=indices[i],b=indices[i+1],c=indices[i+2];
          const retire=slotRules.some(rule=>!rule.min||rule.min.every((low,k)=>{
            const center=(positions[a*3+k]+positions[b*3+k]+positions[c*3+k])/3;
            return center>=low&&center<=rule.max![k];
          }));
          if(retire){
            const key=name+'/'+slot;
            removed[key]=(removed[key]??0)+1;
          }else retained.push(a,b,c);
        }
        const count=retained.length-start;
        return count?[{...part,indexOffset:start,indexCount:count}]:[];
      });
      if(retained.length===indices.length&&!recess)continue;
      if(!retained.length){
        // Hierarchy deduplication can already have retired every other print.
        // Preserve the named transform, but publish neither geometry nor a renderer.
        const renderer=world.get(entity,MeshRenderer);
        if(renderer.ok){
          const saved={...renderer.value,materials:Array.from(renderer.value.materials)};
          world.removeComponent(entity,MeshRenderer).unwrap();
          undo.push(()=>{world.addComponent(entity,{component:MeshRenderer,data:saved}).unwrap();});
        }
        world.removeComponent(entity,MeshFilter).unwrap();
        undo.push(()=>{world.addComponent(entity,{component:MeshFilter,data:{assetHandle:original}}).unwrap();});
        emptyNodes.push(name);
        continue;
      }
      const attributes=recess?{...source.attributes,position:fitInstalledSurfaces(name,positions)}:source.attributes;
      const bounds = source.aabb ? Float32Array.from(source.aabb) : undefined;
      if (recess && bounds) {
        bounds.set([Infinity, Infinity, Infinity, -Infinity, -Infinity, -Infinity]);
        const p = attributes.position as Float32Array;
        for (const vertex of retained) for (let axis=0; axis<3; axis++) {
          bounds[axis]=Math.min(bounds[axis], p[3*vertex+axis]);
          bounds[axis+3]=Math.max(bounds[axis+3], p[3*vertex+axis]);
        }
      }
      const geometry=recess?{
        attributes, aabb: bounds, vertices:packInterleavedVertexAttributes(attributes,positions.length/3).unwrap().vertices,
        cardLayout:undefined,distanceField:undefined,
      }:{};
      const replacement=assets.create({...source,...geometry,indices:Uint32Array.from(retained),submeshes}).unwrap();
      undo.push(()=>{world.set(entity,MeshFilter,{assetHandle:original}).unwrap();assets.release(replacement).unwrap();});
      world.set(entity,MeshFilter,{assetHandle:replacement}).unwrap();
    }
  }catch(error){while(undo.length)undo.pop()!();throw error;}
  return {removed,emptyNodes,dispose(){while(undo.length)undo.pop()!();}};
}
