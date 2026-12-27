# 1978 Corvette Indy 500 Pace Car

An interactive 3D model of a 1978 Chevrolet Corvette, the Limited Edition replica of the pace car of the 62nd Indianapolis 500. It is meant to become a repair guide for one real car: pick a job, and it walks you through every step on the model.

![The car in the app](cars/cover.png)

## What is there so far

- The outer body and the wheels. Turn the car, hide the body, click a part for its name and what it does.
- No engine, interior, wiring or repair jobs yet.

The model was built with AI (Claude) from GM's published sizes and photos of two other pace cars, not from a scan of this one. What is measured and what is an estimate: [car-src/chevrolet-corvette-1978/README.md](car-src/chevrolet-corvette-1978/README.md).

The car has a BluePrint Engines 350 crate engine instead of its original one. Steps and values for the engine have to come from BluePrint's papers wherever it differs from stock.

**Before you trust it with a car:** compare torques and safety steps with the service manual. What isn't confirmed on the real car says "Check on car".

## Run it

You need git, a browser and Python 3 (any small web server does). Use a computer, it isn't made for phones.

    python3 -m http.server 8000

Then open http://localhost:8000. There is nothing to build.

## Work on it

| Folder | What |
|---|---|
| `index.html`, `app.css`, `js/`, `lib/` | The app |
| `cars/` | The list of cars, and for the Corvette its parts, jobs and 3D files |
| `car-src/` | The scripts that build the 3D files, and the guide for getting from a scan to a model |
| `docs/` | How to write jobs and checks |
| `scripts/` | Checks and tools |

Start with [AGENTS.md](AGENTS.md). `node scripts/check.mjs` has to end with `all right`.

## Where it comes from

The app is [Garage by iprotsiuk](https://github.com/iprotsiuk/garage), a 3D repair guide for a Mazda Miata, with that car taken out and this one put in. The app's code, tools and guides are theirs, under the [MIT license](LICENSE). Libraries and fonts by others are listed in [THIRD-PARTY.md](THIRD-PARTY.md).

Not connected with General Motors, BluePrint Engines or the Indianapolis Motor Speedway.
