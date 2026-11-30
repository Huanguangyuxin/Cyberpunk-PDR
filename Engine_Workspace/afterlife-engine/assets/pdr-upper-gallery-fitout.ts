// These sets own fittings which were exported in the accepted gallery's final
// coordinates. WB015 meshes and their supported furnishings are already
// elevated by pdr-elevation-and-soffit-lights during early scene assembly.
import type {AssetRegistry} from '@forgeax/engine/assets-runtime';
import type {World} from '@forgeax/engine/ecs';
import {packInterleavedVertexAttributes} from '@forgeax/engine/geometry';
import {MeshFilter} from '@forgeax/engine/render';
import type {MeshAsset} from '@forgeax/engine/types';
import {readableMesh} from './pdr-mesh-channels';
import {Name, Transform} from '@forgeax/engine/scene';
import {UPPER_DECK_RISE} from './pdr-upper-level';

const upperFitout = new Set([
  'SF_BRIDGE_TRUSS', 'SF_BRIDGE_BALUSTRADE',
  'SF_WALL_GALLERY_EAST', 'SF_WALL_GALLERY_WEST', 'WB018_ROOF_LIGHT_BANDS_COOL',
  'Folded gallery beam jackets', 'Gallery end mullion', 'Gallery return light',
  'Gallery honed walkway flags', 'Gallery inspection pulls', 'Gallery rail edge spline',
  'Gallery removable rail edge panels', 'Ledge cantilever bracket', 'Upper nickel standing ledge',
  'Landing threshold east', 'Landing threshold west',
  'Door lining', 'Glazed skirting courses', 'Header diffuser', 'Header returns',
  'Inside door head', 'Inside door lens', 'Jamb bead', 'Jamb skirting', 'Perforated bronze lintels',
  'PDR_SF_BRIDGE_TRUSS_GLOW_W', 'PDR_SF_BRIDGE_TRUSS_GLOW_E',
]);

// The existing metal valance tops out at 7.142 m. Keep 20 mm beneath the
// 7.534 m fixed lining; the opal diffuser and its four area lights move with it.
const grazerRise = Math.min(UPPER_DECK_RISE, 7.534 - .020 - 7.142);
const upperGrazers = new Set(['Gallery grazer diffuser', 'Gallery grazer valance']);

export function upperFitoutRise(name: string): number {
  if (upperFitout.has(name) || name.startsWith('D113_CARPET_VIP_')) return UPPER_DECK_RISE;
  if (/^L(?:16|17|18|29|30)_/.test(name)) return UPPER_DECK_RISE;
  if (upperGrazers.has(name) || /^L(?:15|28|31|32)_/.test(name)) return grazerRise;
  return 0;
}

// Each of these three Blender batches combines lower panels and cladding at
// roof level. Only the lower panels run from the fixed floor to the gallery.
const lowerWallBatches = new Set(['SF_WALL_HALL_EAST', 'SF_WALL_HALL_WEST', 'SF_WALL_STAGE_CROWN']);

export function extendLowerWall(name: string, raw: MeshAsset): MeshAsset {
  const mesh = readableMesh(raw);
  const copy = (key: 'position'|'normal'|'tangent'|'uv') => {
    const source = mesh.attributes[key];
    if (!(source instanceof Float32Array)) throw new Error('Missing wall ' + key + ': ' + name);
    return new Float32Array(source);
  };
  const position = copy('position'), normal = copy('normal'), tangent = copy('tangent'), uv = copy('uv');
  const stage = name === 'SF_WALL_STAGE_CROWN';
  const foot = stage ? .129 : .099;
  for (let i=0; i<position.length/3; i++) {
    const k=i*3, t=i*4, y=position[k+1];
    if (y>3.6) continue;
    // Dimensions are the front-face extents from sapphire_wall_bays.py (9 mm joints).
    const head = stage ? 3.491 : position[k+2] < -23.24 ? 3.521 : 3.171;
    const scale = 1 + UPPER_DECK_RISE / (head-foot);
    const dy = (y-foot)*(scale-1);
    const ny=normal[k+1];
    // Blender vertically box-projects wall faces at .49 repeats/metre, with
    // glTF's inverted V. Top/bottom faces are projected onto the horizontal plane.
    if (Math.abs(ny)<Math.max(Math.abs(normal[k]), Math.abs(normal[k+2]))) uv[i*2+1] -= dy*.49;
    position[k+1]+=dy;
    normal[k+1]/=scale;
    tangent[t+1]*=scale;
    const n=Math.hypot(normal[k],normal[k+1],normal[k+2]);
    const l=Math.hypot(tangent[t],tangent[t+1],tangent[t+2]);
    for(let axis=0;axis<3;axis++) {
      if(n>0)normal[k+axis]/=n;
      if(l>0)tangent[t+axis]/=l;
    }
  }
  const attributes={...mesh.attributes,position,normal,tangent,uv};
  // The unchanged upper panels still define every batch's maximum vertical extent.
  const vertices=packInterleavedVertexAttributes(attributes,position.length/3).unwrap().vertices;
  return {...mesh, attributes, vertices};
}

export function installUpperGalleryFitout(world: World, assets: AssetRegistry) {
  const walls = Array.from(world.query({read:[Name,MeshFilter]}).unwrap(), row => ({
    name:row.get(Name).value, entity:row.entity, mesh:row.get(MeshFilter).assetHandle,
  })).filter(row => lowerWallBatches.has(row.name));
  const rows = Array.from(world.query({read:[Name, Transform]}).unwrap(), row => ({
    name: row.get(Name).value, entity: row.entity, pos: Array.from(row.get(Transform).pos),
  })).filter(row => upperFitoutRise(row.name) !== 0);
  const names = new Set([...rows, ...walls].map(row => row.name));
  for (const name of [...upperFitout, ...upperGrazers, ...lowerWallBatches]) {
    if (!names.has(name)) throw new Error('Missing upper gallery fitting: ' + name);
  }
  const undo: Array<() => void> = [];
  const dispose = () => {while(undo.length)undo.pop()!();};
  try {
    for (const row of walls) {
      const installed = assets.create(extendLowerWall(row.name,assets.read(row.mesh).unwrap())).unwrap();
      undo.push(() => assets.release(installed).unwrap());
      world.set(row.entity, MeshFilter, {assetHandle:installed}).unwrap();
      undo.push(() => world.set(row.entity, MeshFilter, {assetHandle:row.mesh}).unwrap());
    }
    for (const row of rows) {
      const [x,y,z] = row.pos;
      world.set(row.entity, Transform, {pos:[x, y + upperFitoutRise(row.name), z]}).unwrap();
      undo.push(() => world.set(row.entity, Transform, {pos:row.pos}).unwrap());
    }
  } catch (error) {dispose(); throw error;}
  return {
    read: () => ({deckRise: UPPER_DECK_RISE, ceilingGrazerRise: grazerRise,
      fittings: rows.map(({name}) => name), extendedWalls: walls.map(({name}) => name)}),
    dispose,
  };
}
