// What is joined to what: partId: { ends: [...], on: [...], through: [...], holds: [...], around: [...] }. Write each join once, the app shows it on both parts.
export default {
  tireFront: { on: ['wheelFront'] }, tireRear: { on: ['wheelRear'] },
  lugNutsFront: { holds: ['wheelFront'] }, lugNutsRear: { holds: ['wheelRear'] },
  centerCapFront: { on: ['wheelFront'] }, centerCapRear: { on: ['wheelRear'] },
  noseCover: { on: ['frontFenders'] }, hood: { on: ['frontFenders'] }, headlightDoor: { on: ['frontFenders'] }, door: { on: ['innerBody'] },
  frontFenders: { on: ['innerBody'] }, rearBody: { on: ['innerBody'] }, tailCover: { on: ['rearBody'] }, rockerPanel: { on: ['innerBody'] },
  windshield: { on: ['windshieldFrame'] }, windshieldFrame: { on: ['innerBody'] }, roofPanel: { on: ['windshieldFrame', 'roofHoop'] }, roofHoop: { on: ['rearBody'] }, doorGlass: { on: ['door'] }, rearWindow: { on: ['roofHoop', 'rearBody'] },
  grille: { on: ['noseCover'] }, bumperGuard: { on: ['noseCover'] }, bumperGuardRear: { on: ['tailCover'] }, plateHolderRear: { on: ['tailCover'] }, parkingLamp: { on: ['noseCover'] },
  sideMarkerFront: { on: ['frontFenders'] }, sideMarkerRear: { on: ['rearBody'] }, tailLamp: { on: ['tailCover'] }, backupLamp: { on: ['tailCover'] },
  doorHandle: { on: ['door'] }, doorLock: { on: ['door'] }, mirror: { on: ['door'] }, fuelDoor: { on: ['rearBody'] }, antenna: { on: ['rearBody'] },
  airDam: { on: ['noseCover'] }, wheelSpat: { on: ['frontFenders'] }, spoiler: { on: ['tailCover', 'rearBody'] },
  doorDecal: { on: ['door'] }, fenderDecal: { on: ['frontFenders'] }, wingDecal: { on: ['rearBody'] },
  noseEmblem: { on: ['frontFenders'] }, fenderEmblem: { on: ['frontFenders'] }, fuelDoorEmblem: { on: ['fuelDoor'] }, rearName: { on: ['tailCover'] },
};
