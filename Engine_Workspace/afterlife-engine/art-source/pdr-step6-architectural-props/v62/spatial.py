"""Second candidate. Extend caster rejection to long thin static slabs using all eight corners."""
import os
from pathlib import Path
s=Path(os.environ['S'])/'assets/pdr-newlayout.pack.ts'
src=s.read_text()
a=src.index('        let x=(b[0]+b[3])/2')
b=src.index('      let shadowRequests:',a)
src=src[:a]+r"""        // The sphere of a corridor slab can extend across the entire room.
        // Transform a box only on install. Keep all eight corners until the last parent.
        const corners = [];
        for (const x of [b[0],b[3]]) for (const y of [b[1],b[4]]) {
          for (const z of [b[2],b[5]]) corners.push([x,y,z]);
        }
        for (let depth=0; depth<32; depth++) {
          const local=world.get(entity,Transform);
          if (!local.ok) return false;
          const {pos,scale,quat:q}=local.value;
          if (Math.min(Math.abs(scale[0]),Math.abs(scale[1]),Math.abs(scale[2])) < .00001) return false;
          for (const p of corners) {
            const x=p[0]*scale[0], y=p[1]*scale[1], z=p[2]*scale[2];
            const u=2*(q[1]*z-q[2]*y), v=2*(q[2]*x-q[0]*z), w=2*(q[0]*y-q[1]*x);
            p[0]=x+pos[0]+q[3]*u+q[1]*w-q[2]*v;
            p[1]=y+pos[1]+q[3]*v+q[2]*u-q[0]*w;
            p[2]=z+pos[2]+q[3]*w+q[0]*v-q[1]*u;
          }
          const relation=world.get(entity,ChildOf);
          if (relation.ok && relation.value.parent!==null) {
            entity=relation.value.parent;
            continue;
          }
          let low=Infinity, left=Infinity, right=-Infinity, back=Infinity, front=-Infinity;
          for (const [x,y,z] of corners) {
            if (!Number.isFinite(x+y+z)) return false;
            low=Math.min(low,y); left=Math.min(left,x); right=Math.max(right,x);
            back=Math.min(back,z); front=Math.max(front,z);
          }
          function separated(x:number,y:number,z:number,tangent:number) {
            const reach=1.05+tangent*Math.max(0,y-low+.15);
            return low>y+1.05 || left>x+reach || right< -x-reach || back>z+reach || front<z-reach;
          }
          return separated(2.2,4.82,-39.6,1.90) && separated(6.04,4.407,-39.45,1.30);
        }
        return false;
      }
      const priorCasters=new Set<EntityHandle>();
      if (fixedShadowNumbers.join(',')==='19,20,24,25') {
        const staticShell=/^(?:PDR\/)?(?:DRINK_|FOYER_|S(?:6|9|10)_|BAR_|ARCH_|BC_|BW_|P2R_|STEP8_|SF_|HP3|BOOTH_|STAIR_|VIP_|CEIL_|D180_|D113_|DECOR_|MEP_|INNER_|RAIL_)/;
        const barAndEntry=/^(?:PDR\/)?(?:Entry|Portrait|Canopy|Shelf|Prep|Bridge|Threshold|Bar|Pass|Stemware|Cocktail|Service|Lounge|Portal|Landing|Backbar|Cabinet|Stair|Gallery|Ledge|Raised|Steel|Split|Upper|Afterimage|Bottle|Wrapped|Zoned|Perforated|Honed|Pendant|Crystal|Internal|Cobalt|Folded|Garnet|X-facing|Y-layer)\b/;
        const counts=new Map<string,number>();
        for (const f of fixtures) counts.set(f.name,(counts.get(f.name)??0)+1);
        for (const f of fixtures) {
          if (counts.get(f.name)!==1 || !(staticShell.test(f.name)||barAndEntry.test(f.name))) continue;
          if (/CAT_|LEAF|MOVING_HEAD|PROJECTED_CHIP|MIRROR_BALL|STAGE|HUMAN|DANCER|RIG_|_DOORS$/i.test(f.name)) continue;
          const shadow=world.get(f.entity,ShadowParticipation);
          if (shadow.ok && !shadow.value.cast) continue;
          if (!outsideStage(f.entity)) continue;
          if (shadow.ok) {
            priorCasters.add(f.entity);
            world.set(f.entity,ShadowParticipation,{cast:false}).unwrap();
          } else {
            world.addComponent(f.entity,{component:ShadowParticipation,data:{cast:false,receive:true}}).unwrap();
          }
          offStage.push(f);
        }
      }
      yield () => {
        for (const {entity} of offStage) {
          if (!world.hasComponent(entity,ShadowParticipation)) continue;
          if (priorCasters.has(entity)) world.set(entity,ShadowParticipation,{cast:true}).unwrap();
          else world.removeComponent(entity,ShadowParticipation).unwrap();
        }
      };
"""+src[b:]
s.write_text(src)
