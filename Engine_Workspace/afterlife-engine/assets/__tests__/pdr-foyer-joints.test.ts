import {AssetRegistry} from '@forgeax/engine/assets-runtime';
import {World} from '@forgeax/engine/ecs';
import {createBoxGeometry, packInterleavedVertexAttributes} from '@forgeax/engine/geometry';
import {MeshFilter, MeshRenderer} from '@forgeax/engine/render';
import {Name, Transform} from '@forgeax/engine/scene';
import {expect, it} from 'vitest';
import {installFoyerRefit} from '../pdr-foyer-refit';

it('seats the rail ends, pier and cabinet against the finish owners and restores their source mesh on unload', () => {
  const world = new World(), assets = new AssetRegistry();
  world.bindAssets(assets).unwrap();
  function put(name: string, min: number[], max: number[]) {
    const box = createBoxGeometry(max[0]-min[0], max[1]-min[1], max[2]-min[2]).unwrap();
    const p = Float32Array.from(box.attributes.position as Float32Array,
      (value, i) => value + (min[i%3]+max[i%3])*.5);
    const attributes = {...box.attributes, position: p};
    const handle = assets.create({...box, attributes,
      vertices: packInterleavedVertexAttributes(attributes, p.length/3).unwrap().vertices,
      aabb: Float32Array.from([...min,...max])}).unwrap();
    const entity = world.spawn({component: Name, data: {value:name}}, {component: Transform, data:{}},
      {component: MeshFilter, data:{assetHandle:handle}}, {component:MeshRenderer, data:{materials:[]}}).unwrap();
    return {bounds: () => assets.read(world.get(entity, MeshFilter).unwrap().assetHandle).unwrap().aabb!,
      source: () => world.get(entity, MeshFilter).unwrap().assetHandle === handle};
  }
  const runner = put('Steel inlay', [7.0225,.0027,-19.795],[7.0415,.0033,-.005]);
  const band = put('Threshold band', [-13.975,.0027,-19.7475],[13.975,.0033,-19.7125]);
  const pier = put('Bridge portal pier', [4,.01,-20.535],[4.45,3.13,-20.305]);
  const cabinet = put('BAR_COUNTER_L', [10.25,0,-4.75],[13.25,1.06,-3.65]);
  const installed = installFoyerRefit(world,assets);
  expect(runner.bounds()[1]).toBeCloseTo(.0027,6);
  expect(runner.bounds()[4]).toBeCloseTo(.0093,6);
  expect(band.bounds()[4]).toBeCloseTo(.0093,6);
  expect(runner.bounds()[2]-band.bounds()[5]).toBeCloseTo(.001,5);
  expect(runner.bounds()[5]).toBeCloseTo(-.1085,5);
  expect(pier.bounds()[4]).toBeCloseTo(2.919,5);
  expect(cabinet.bounds()[2]).toBeCloseTo(-4.747,5);
  installed.dispose();
  expect([runner,band,pier,cabinet].every(part => part.source())).toBe(true);
});
