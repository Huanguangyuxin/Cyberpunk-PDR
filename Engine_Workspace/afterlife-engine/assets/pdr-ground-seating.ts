import type {World} from '@forgeax/engine/ecs';
import {Name, Transform, worldDespawnScene} from '@forgeax/engine/scene';


// Ground booth meshes share a pivot 1.30 m off the centre of the seat bay.
// Spacious luxury layout: 3 generously spaced VIP booths per side (6 total), each centered cleanly
// inside its real structural ARCH_COLUMNS bay (-22.62..-26.90, -26.90..-32.50, -32.50..-38.10).
const boothCentreOffset = 1.30;
const keptHallBays: readonly (readonly [number, number])[] = [
  [1, -24.65],
  [3, -29.70],
  [5, -35.30],
];

export function arrangeGroundSeating(world: World) {
  const objects = new Map(Array.from(world.query({read:[Name, Transform]}).unwrap(),
    row => [row.get(Name).value, row.entity] as const));
  const entityFor = (name: string) => {
    const entity = objects.get(name);
    if (entity === undefined) throw new Error(`Ground seating object missing: ${name}`);
    return entity;
  };

  const placeBooth = (id: string, x: number, centreZ: number, mirrored: boolean) => {
    const z = centreZ + (mirrored ? -boothCentreOffset : boothCentreOffset);
    const attachments = [`BOOTH_${id}`, `DRINK_BOOTH_${id}_COUPE`, `DRINK_BOOTH_${id}_TUMBLER`];
    const origin = Array.from(world.get(entityFor(attachments[0]), Transform).unwrap().pos);
    // The drinks are separate scene roots. Their child glass, liquid and ice follow them.
    for (const name of attachments) {
      const entity = entityFor(name);
      const pose = world.get(entity, Transform).unwrap();
      const offsetX = pose.pos[0] - origin[0];
      const offsetZ = pose.pos[2] - origin[2];
      const pos = [x + offsetX, pose.pos[1], z + offsetZ];
      world.set(entity, Transform, {pos}).unwrap();
    }
  };

  for (const [bayNumber, centreZ] of keptHallBays) {
    placeBooth(`DW${bayNumber}`, -13.7, centreZ, false);
    placeBooth(`DE${bayNumber}`, 13.7, centreZ, true);
  }
  // Drinks are independent roots. Remove retired foyer & excess mid-hall booth settings before lamps and colliders register.
  for (const [name, entity] of objects) {
    if (/^(?:BOOTH_D[EW][24]|DRINK_BOOTH_D[EW][24]_(?:COUPE|TUMBLER)|BOOTH_F[12][123]|DRINK_BOOTH_F[12][123]_(?:COUPE|TUMBLER)|HTABLE_[EW]\d|FURN_AISLE_SCREENS|DRINK_HTABLE_[EW]\d_COUPE)$/.test(name)) {
      worldDespawnScene(world, entity).unwrap();
    }
  }

}
