# Checks and tools

Run them from the top of the repo. `node scripts/check.mjs` runs what has to pass, and installs what they need the first time. Those that open the app take `APP=$PWD` in front, and Chrome.

| Script | What it does |
|---|---|
| `check.mjs` | Every check below that is marked, plus photos, keys, paths and sizes that don't belong in the repo |
| `check-data.mjs cars/KEY` | Finds wrong ids, tools, torque units, missing parts and dead ends in a car's data. In every check |
| `check-layout.mjs` | Everything in its place: folders, copies, imports, links in the guides. In every check |
| `eslint.config.mjs` | Finds unused and undefined names. In every check |
| `every-page.mjs` | Opens every page, check and step: errors, cut-off text, parts out of the picture. In every check |
| `test-cars.mjs` | A new car works, and several cars side by side don't share progress. Works in a copy |
| `see.mjs --job JOB` | Lists steps whose part is hidden or too small |
| `steps-once.mjs JOB FOLDER` | A picture of every step of a job |
| `pic.mjs OUT.png 'code'` | A picture of the app after running some code in the page |
| `follow.mjs cars/KEY` | Ties views and labels to their part, after adding or changing a step |
| `new-car.mjs`, `put-model.mjs` | Start a car and give it its 3D files, see `car-src/README.md` |
| `serve.mjs` | Opens the app in Chrome for the others |

Add one only if it will be used again, with a line here. Scripts for a single use stay on your computer.
