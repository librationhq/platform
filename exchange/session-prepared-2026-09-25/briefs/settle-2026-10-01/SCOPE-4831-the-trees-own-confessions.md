# SCOPE — investigator 4831: the tree's own confessions — marked ceilings, deferral words, fictional-only capabilities, unseated words

Read `COMMON.md` (beside this file) whole first; it binds you.

Read at `origin/main` (`f05c1bc6`) over `packages/`, `db/`, `web/src/`, `verifier/`, `tools/`, `evals/` (reading only; the sealed files are read, never edited), and — for (a), (c) and (d) — also the ten unlanded unit branches' DIFFS against their bases (`git -C "<C>" diff origin/main...origin/claude/<name> -- packages db web verifier tools`), so that ceilings and words about to land are included. Mark each row `main` or the branch.

## (a) Every `ponytail:` comment
`git -C "<C>" grep -n -i "ponytail:" origin/main -- packages db web verifier tools evals` and the branch diffs. For each: the ceiling it names, the upgrade path it names, **whether the upgrade is owned** (a unit in the program / THIRD STOP, a ledger row, a register entry) or NO OWNER, and what a person or maintainer meets if the ceiling is hit. State the count.

## (b) Deferral vocabulary in product code, migrations and the web
Patterns (case-insensitive; exclude tests unless the comment defers PRODUCT behaviour): `not built|unbuilt|NOT DONE|not yet|for now|until .* (lands|exists|is built)|later unit|interim|placeholder|stub|TODO|FIXME|XXX|parked|awaiting ratification|SEED|is the founder's|his to|Q-[0-9]+|Phase [2-5]|the pilot|before any real campus|activation`. For each real deferral (skip noise): what is deferred, to what trigger, owned by whom today. Group repeats; state how many hits you read and how many rows you kept.

## (c) Capabilities true only on the fictional campus
Every gate on the tenant's fiction (`synthetic`, `_fictional`, `is_synthetic`, enclosure reads, `fake`/`Fake` wires selected by configuration, `fake_auto`, `simulation`, local test authorities). For each gate: the capability, **exactly what a person on a campus that is NOT fictional gets today** (refused? nothing? English unmarked? no link?), what must be true to lift the gate (a seated word? a ratified template? a real provider? a founder's act?), and who owns lifting it. This list is what "works only in the demo" means; be exhaustive.

## (d) Every sentence a person reads, and whether it is seated — VERBATIM
Surfaces: the member's web pages (`web/src` outside `console/`), the server-rendered pages (`packages/spine/api/*.py` page builders, `ride_back.py`, `receipt_door.py` on its branch), SMS replies (`app.py` constants), notice templates (`notify/templates.py` and the template releases in migrations), email subjects/bodies and opt-out lines, the operator console (`web/src/console/**`, `lexicon.ts`), refusal and error texts shown to a person. For each sentence: its exact text, its surface, file:line, and its standing: `SEATED` (in `origin/main:exchange/SEATED_SENTENCES_2026-09-24.md` or a FOUNDER_RATIFIED template row — cite) · `DRAFT — not seated` (marked) · `the hand's words under ruling 100` · `BUILD_AUTHORED` · **`UNMARKED AND UNSEATED`** (a sentence a person reads that carries no standing at all — the silent default the founder is asking about). **Give the FULL verbatim list of every sentence that is not SEATED**, grouped by surface, numbered `W-1…W-n` (this list goes to the founder for seating; exactness matters more than commentary). For the operator console, list raw event codes or keys that render to an operator untranslated (`lexicon.ts` null mappings that can reach a screen).

## (e) Floors and values that stand unmeasured or "supplied visibly"
`UNMEASURED`, `SUPPLIED VISIBLY`, `provisional`, `Unratified` in product code, migrations and the ledger: each value, where it lives, whether `C/exchange/PROVISIONAL_SETTINGS.md` carries it (PS-1…PS-15), and what a person's protection depends on it.

Output: the common table (one row per item of (a), (b), (c), (e)); the W-list for (d) as its own section, verbatim; then the common closing sections.
