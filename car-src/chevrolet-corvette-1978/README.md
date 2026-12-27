# 1978 Chevrolet Corvette, Indy 500 pace car

The Limited Edition (option Z78) that GM sold as a replica of the pace car of the 62nd Indianapolis 500. The engine is not the original one but a BluePrint Engines 350 crate engine, part number BP3502LRCTC1, a small-block Chevrolet like the one it was built with. It isn't modeled yet.

So far: the outer body and the wheels, to look at. No jobs yet.

## Build the 3D files

Needs Blender 5 or newer. From the top of the repo:

    blender -b --python-exit-code 1 -P car-src/chevrolet-corvette-1978/build.py -- OUT
    node scripts/put-model.mjs chevrolet-corvette-1978 base OUT/base.glb
    node scripts/put-model.mjs chevrolet-corvette-1978 body OUT/body.glb

| File | What |
|---|---|
| `shape.py` | The body surface as control points, and the curves that cut it into panels. Change the shape of the car here |
| `body.py` | Panels, glass, roof, trim, lamps, decals and a stand-in for the interior |
| `wheels.py` | Tires, wheels, lug nuts and center caps |
| `art.py` | Letters and emblems, and how they are laid on the body. The fonts are in `car-src/fonts/` |
| `geo.py`, `blend.py` | Mesh tools, and the step to Blender objects and materials |

`base` holds the wheels. `body` is everything else, and Hide body takes it off, except for the interior.

## Sources

- **GM's 1978 Corvette information kit** (GM Heritage Archive): length 185.2 in, width 69.0, height 48.0, wheelbase 98.0, front overhang 42.4, tread 58.7 front and 59.5 rear; 15 x 8 in aluminum wheels (RPO YJ8). From its order guide for the Limited Edition: paint codes 47 and 19, P255/60R15 white-letter tires, glass roof panels, spoiler, air deflector and sport mirrors. From its equipment list: the black bumper guards, the inner round lamps as backup lamps, the emblems and the nameplate.
- **The seller's page of the engine**, sent by the owner: BluePrint 350 Lowrider, BP3502LRCTC1, dressed long block with carburetor, 410 hp and 410 ft-lb, compression 9.5:1, aluminum heads, hypereutectic pistons, roller cam, cast steel crank. The tag on the engine itself hasn't been checked. The page gives no torques, fluids or settings.
- **For the engine's first job**: BluePrint's [general torque values](https://knowledgebase.blueprintengines.com/knowledge/what-torque-specifications-should-i-follow-for-my-blueprint-engine), which give way to the papers that came with the engine.
- **Photos of two other 1978 pace cars**, one from the side and one from the front left. Their cameras were worked out from the sizes above. Panel gaps, stripes, lamps, glass and decals were measured in them. The photos aren't in the repo.

## What is an estimate

Nothing was measured on this car yet. A scan and a tape measure decide once they are there.

- The surface between the lines that the photos show: 1 to 3 cm off in places, more at the tail, which only one 1978 photo shows from behind.
- Shape and size of the rear bumper guards, the license plate pocket, the exhaust tips, the antenna base and the inside of the wheels.
- Undersides, wheel houses and floor (`inner_body`) and the interior (`cabin`) are plain stand-ins.
- The emblems and the winged wheel are simplified.
- Tire brand: the lettering follows a 1978 pace car. What this car wears today isn't known.
- The door decals and the winged wheels are shown. Whether this car wears them isn't known.
- There is no L82 emblem on the hood: which engine the car was built with isn't known.

## Not known about the engine

- **Roller or flat tappet cam.** The seller's page says roller. [Summit's article](https://www.dxengineering.com/techarticles/newproductreleases/new-at-summit-racing-blueprint-engines-lowrider-series-small-block-chevy-crate-engines) on the 410 hp Lowrider says flat tappet. It decides the break-in and which oil the engine needs, so no oil goes into a job before the engine's own papers settle it.
- The carburetor. The picture on the seller's page shows an Edelbrock, the article names a Holley.
- What was kept from the original engine: water pump, alternator, pulleys, brackets, exhaust, fuel pump.

## Not there on purpose

The kit gives no torque for the lug nuts and points to the service manual. The value goes in with the first job that needs it.
