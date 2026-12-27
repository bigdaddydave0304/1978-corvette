# Jobs that find the cause first

For jobs where the cause isn't known. The user does one check at a time. Each answer leads to the next check or to a cause, and the cause opens its fix. All other fields: [jobs.md](jobs.md).

## One entry per job in `checks.js`

    mirrors: {                       // same key as in jobs.js, where the job has procedures: []
      start: 'listen',
      safety: ['ignitionOff'],       // for the checks only
      steps: {
        // a check: one thing to do, one question, 2 to 4 answers. Other fields as in a step
        listen: { part: 'mirrorSwitch', do: 'Switch the ignition on. Move the mirror switch in all four directions.', tools: ['helper'],
          ask: 'What does the mirror do?',
          answers: [['Motor runs, glass stays still', 'glassOff'], ['Nothing', 'none'], ['Moves smoothly', 'fine']] },
        // work that is needed to get to the next check
        glassOff: { run: 'removeMirrorGlass', to: 'gears' },
        gears: { ... },
      },
      ends: {
        wornActuator: { name: 'Worn mirror actuator', why: 'The motor runs, but the gears slip.', part: 'mirrorActuator', parts: ['mirrorActuator'],
          procedures: ['removeMirrorGlass', 'replaceActuator', 'fitMirrorGlass'],
          after: { ask: 'Does the glass move smoothly in all directions?', no: 'listen' } },
        fine: { ok: true, name: 'Mirror works', why: 'It moves smoothly in all directions.' },
        none: { name: 'Cause not found', advice: ['Write down what each check showed.', 'Have the wiring tested.'] },
      },
      undo: { removeMirrorGlass: 'fitMirrorGlass' },
    }

## Rules

- Quick checks without tools first, then those that need parts off. The most likely cause first.
- Ask for what the user can see, hear, feel or measure. Answers are short facts ("Motor silent"), not causes.
- Never call a cause certain when it is only likely. `why` says what was found.
- Every path ends. No loops, but `no` may lead back to an earlier check. `none` is required, and an answer has to lead to it.
- `procedures` of a cause is the full list, as if nothing was done yet. The app leaves out what the checks have already run, so use the same names in `run`.
- `undo` names what puts each `run` back, for when the checks end with parts still off.
- `after` asks whether the fix helped. `then: 'nextCheck'` goes straight on instead, for measuring and adjusting.
- `side` or `area` on a check or an end wins over the job's, when an answer decides the place.
- Causes are also listed on the job's page, so that they can be opened directly.

`check-data.mjs` finds wrong names, dead ends and loops. Whether the questions make sense, only going through them shows.

## Versions of a part

When steps, parts or tools differ between versions, such as a factory and an aftermarket part, leave out `start` and `steps`. The app then asks which one the user has:

    airFilter: {
      ask: 'Which air cleaner does the car have?',
      ends: {
        factory: { name: 'Factory housing with ducts', part: 'airHousing', parts: ['airFilterFactory'], procedures: ['openHousing', 'swapFactoryFilter', 'closeHousing'] },
        open: { name: 'Open element', part: 'airLid', parts: ['airFilterOpen'], procedures: ['swapOpenFilter'] },
      },
    },

Only the part number differs? Then it is a spec, not a version.
