# Console screen census

Every `.tsx` source under `web/src/console` belongs to this census, including
shared components and sources in subdirectories. Test files ending in
`.test.tsx` or `.spec.tsx` are excluded.

The [panel sentence table](../../packages/spine/tests/test_console_panel_sentences.py)
supplies the paths that already carry panel rulings. Record every other path
below with the date it first landed and its scope. Use paths relative to
`web/src/console` and remove the row when its source leaves the census.
The entries record scope and history. Authority for the wording comes from
the applicable rulings. The panel sentence tests still check their own
docket for top-level sources.

| Source | First landed | Scope |
|---|---|---|
| `Dispatch.tsx` | 2026-08-29 | The council ruled the dispatcher lane and its placement. |
| `Entry.tsx` | 2026-08-12 | Shared evidence-entry component. A44 row 1 pins the case-room's passed wording. A44 F-A records the drawn L382 wording and the open reporter-withholding question. |
| `Holds.tsx` | 2026-08-30 | Last-mile duties. Ruling 267 seated the texted overlay's W-1 through W-8 on 2026-10-13. PANEL-SITTING-1 asks about adding their pin. |
| `LateDisposition.tsx` | 2026-09-28 | Facts-only preflight. Ruling 252 seats the appeal path. The panel test retains the pending wording list. |
| `Ledger.tsx` | 2026-08-12 | Sealed-record read under §5.7, with mapped words held under R8. |
| `Storm.tsx` | 2026-08-28 | Queue screen locked on 2026-08-11. The screen lock preceded sentence sittings. |

The dates come from the commits that introduced these paths in the history
of `6948a424f08736d6fd85c82c2702bd4a5b8ffb67`.
