// The places on the car: where the camera stands when a step has no view of its own, and the light. App units: 1 = 10 cm, [to the car's left, up, forward], from the middle of the front axle, on the ground.
export const areas = {
  car: { name: 'Car', view: { from: [33, 15.5, 26], at: [0, 4.4, -12.6], wide: true }, light: { at: [0, 4.9, -13.6], turn: 0, reach: 23.5 } },
  bay: { name: 'Engine bay', view: { from: [0, 20.2, 14], at: [0, 5.5, 0], wide: true }, light: { at: [0, 5.5, 0], turn: 0, reach: 9 } },
  cabin: { name: 'Interior', view: { from: [1.2, 11.6, -23], at: [0, 6.1, -9.6], wide: true }, light: { at: [0, 6.1, -9.6], turn: 180, reach: 9 } },
  trunk: { name: 'Luggage area', view: { from: [0, 18.2, -43.1], at: [0, 5.5, -31.1], wide: true }, light: { at: [0, 5.5, -31.1], turn: 180, reach: 9 } },
};
// key: { name, area, model }. `base` has to be there: parts without a `file` are in it. `shell: true` marks the body around the car, which Hide body takes off.
export const files = {
  base: { name: 'wheels', area: 'car', model: 'model/base.glb.txt' },
  body: { name: 'outer body', area: 'car', model: 'model/body.glb.txt', shell: true },
};
// what loads first
export const first = ['body', 'base'];
