# Guide for agents

An interactive 3D model of one real car, a 1978 Corvette Indy 500 pace car, that grows step-by-step repair jobs. Plain JavaScript modules in the browser: no build step, no framework. People follow these steps with their hands in a real car, so a wrong torque or a skipped safety note can hurt someone.

The app comes from https://github.com/iprotsiuk/garage. Keep `LICENSE` and `THIRD-PARTY.md` as they credit it.

## The car

- 1978 Corvette, Limited Edition pace car (option Z78). Stock as far as the owner's family knows, except for the engine.
- The engine is a BluePrint 350 crate engine, BP3502LRCTC1, a small-block Chevrolet. What is known about it: `car-src/chevrolet-corvette-1978/README.md`. For what differs from stock, such as heads, cam, carburetor, ignition, accessories and their torques, use BluePrint's papers, not the 1978 manual.

## Set up and check

Needs Node 22 and Chrome (`CHROME=/path/to/chrome` if it isn't found).

    python3 -m http.server 8000                      # the app, on http://localhost:8000
    node scripts/check.mjs                           # everything, about 15 seconds. Has to end with "all right"
    node scripts/test-cars.mjs                       # after changing js/car.js, js/saved.js or new-car.mjs. APP=$PWD in front
    APP=$PWD node scripts/steps-once.mjs JOB OUT     # a picture of every step of one job

Changed what a step shows? Look at its pictures. A passing check doesn't mean the part can be seen.

## Where things are

| Path | What |
|---|---|
| `cars/index.js` | The list of cars. The first one shows |
| `cars/KEY/data/` | Parts, details, joins, procedures, jobs, menu, checks, safety, tools, wiring of a car |
| `cars/KEY/model/` | Its 3D files |
| `cars/shared/` | What every car may use: common tools, and what counts as wiring |
| `cars/cover.png` | The picture of the app in the README and in links |
| `car-src/KEY/` | The scripts that build its 3D files, with sources and estimates in a README |
| `js/`, `app.css`, `index.html`, `lib/` | The app |
| `scripts/` | Checks and tools, listed in `scripts/README.md` |

Read the one that fits before you start:

- Any job, part, view, tool or mod: `docs/jobs.md`
- A job that finds the cause first, or has versions: `docs/checks.md`
- 3D files, scans and parts: `car-src/README.md`

## Keep it simple

- One place for each kind of thing. Use what is there before you write something new, and never copy a file. Import it.
- `js/` is the same for every car and job, and names none. What is special about one goes in its data. Data never imports from `js/`.
- No new framework, library or build step. A file in `js/` has at most 700 lines, this file 120.
- No plans, notes, logs or scripts for a single use. What people have to know goes in the guide that fits.

## Rules for the content

- **Never invent a value.** Torques, part numbers, sizes, fluids and counts come from a source you can name: the 1978 service manual, GM's 1978 information kit, or the maker's papers for a part that was changed. If there is no torque, write `No value given. Snug, by hand`.
- Take facts from manuals and write them in your own words. Never copy their text or drawings into this repo.
- **Mark what isn't confirmed on the real car**: `'check'` as the third entry of a spec, `?` after a tool id. The app then shows "Check on car".
- Torques have both units: `['Torque', '28–38 ft-lb (38–51 N·m)']`.
- One action per step, in short plain service-manual English with standard part names. No sources, chat or jokes in the app's text.
- Coordinates belong to parts, so that they follow when a part moves (`was`, see `docs/jobs.md`).

## Commits

- One change per commit. The message says what changed for the user.
- Never commit photos, scans, manual pages, the VIN, plates, names of people or keys. They belong in `scans/`, which git leaves out. `check.mjs` looks for them.
