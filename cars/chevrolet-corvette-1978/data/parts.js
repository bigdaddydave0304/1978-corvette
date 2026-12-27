// Every part the app can name: { name, number, nodes: [object names in the 3D file], file, specs: [[label, value]], axis }. All fields: docs/jobs.md
import details from './details.js';
import joins from './joins.js';

const body = (name, nodes, more) => ({ name, file: 'body', nodes, ...more });
const parts = {
  // wheels
  tireFront: { name: 'Front tire', nodes: ['tire_front'], specs: [['Size when new', 'P255/60R15, white letters', 'check']] },
  tireRear: { name: 'Rear tire', nodes: ['tire_rear'], specs: [['Size when new', 'P255/60R15, white letters', 'check']] },
  wheelFront: { name: 'Front wheel', nodes: ['rim_front'], specs: [['Type when new', 'Aluminum, red stripe (RPO YJ8)', 'check'], ['Size', '15 x 8 in']] },
  wheelRear: { name: 'Rear wheel', nodes: ['rim_rear'], specs: [['Type when new', 'Aluminum, red stripe (RPO YJ8)', 'check'], ['Size', '15 x 8 in']] },
  lugNutsFront: { name: 'Front lug nuts', nodes: ['lug_nuts_front'], specs: [['Quantity', '5 per wheel']], axis: [1, 0, 0] },
  lugNutsRear: { name: 'Rear lug nuts', nodes: ['lug_nuts_rear'], specs: [['Quantity', '5 per wheel']], axis: [1, 0, 0] },
  centerCapFront: { name: 'Front center cap', nodes: ['center_cap_front'] },
  centerCapRear: { name: 'Rear center cap', nodes: ['center_cap_rear'] },

  // painted panels
  noseCover: body('Front bumper cover', ['nose_cover']),
  frontFenders: body('Front fenders and header', ['front_clip'], { specs: [['Paint when new', 'Black (19) over silver metallic (47)']] }),
  hood: body('Hood', ['hood']),
  headlightDoor: body('Headlight door', ['headlight_door']),
  door: body('Door', ['door']),
  rearBody: body('Rear quarter panels', ['rear_clip'], { specs: [['Paint when new', 'Black (19) over silver metallic (47)']] }),
  tailCover: body('Rear bumper cover', ['tail_cover']),
  rockerPanel: body('Rocker panel molding', ['rocker']),
  innerBody: body('Inner body', ['inner_body']),

  // roof and glass
  windshield: body('Windshield', ['windshield']),
  windshieldFrame: body('Windshield frame and roof bar', ['windshield_frame']),
  roofPanel: body('Glass roof panel', ['roof_panel']),
  roofHoop: body('Roof hoop', ['roof_hoop']),
  doorGlass: body('Door glass', ['door_glass']),
  rearWindow: body('Rear window', ['rear_window']),

  // trim and lights
  grille: body('Grille', ['grille']),
  bumperGuard: body('Front bumper guard', ['bumper_guard']),
  bumperGuardRear: body('Rear bumper guard', ['bumper_guard_rear']),
  plateHolderRear: body('Rear license plate pocket', ['plate_rear']),
  parkingLamp: body('Parking lamp', ['parking_lamp']),
  sideMarkerFront: body('Front side marker lamp', ['side_marker']),
  sideMarkerRear: body('Rear side marker lamp', ['side_marker_rear']),
  tailLamp: body('Tail lamp', ['tail_lamp']),
  backupLamp: body('Backup lamp', ['backup_lamp']),
  doorHandle: body('Outside door handle', ['door_handle']),
  doorLock: body('Door lock', ['door_lock']),
  mirror: body('Outside mirror', ['mirror'], { specs: [['Type when new', 'Sport. Left remote, right manual', 'check']] }),
  fuelDoor: body('Fuel filler door', ['fuel_door']),
  antenna: body('Antenna base', ['antenna']),
  exhaustTip: body('Exhaust tip', ['exhaust_tip'], { specs: [['Shape', 'Estimate', 'check']] }),

  // what the Limited Edition added
  airDam: body('Front air deflector', ['air_dam']),
  wheelSpat: body('Front air deflector, side piece', ['wheel_spat']),
  spoiler: body('Rear spoiler', ['spoiler']),
  doorDecal: body('Pace car door decals', ['decal_door', 'decal_door_right'], { specs: [['On this car', 'Not known', 'check']] }),
  fenderDecal: body('Limited Edition decal', ['decal_fender', 'decal_fender_right']),
  wingDecal: body('Winged wheel decal', ['decal_wing', 'decal_wing_right'], { specs: [['On this car', 'Not known', 'check']] }),

  // emblems
  noseEmblem: body('Front emblem', ['emblem_nose']),
  fenderEmblem: body('Fender emblem', ['emblem_fender']),
  fuelDoorEmblem: body('Fuel door emblem', ['emblem_fuel_door']),
  rearName: body('Corvette nameplate', ['name_rear']),

  cabin: body('Interior', ['cabin'], { area: 'cabin', specs: [['Shape', 'Stand-in until it is modeled', 'check']] }),
};
for (const id in parts) Object.assign(parts[id], details[id], joins[id]);
export default parts;
