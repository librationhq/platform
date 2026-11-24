# The member pages: design brief for one round

Written 22 November 2026 for the design round the founder chose that day: "I run the member-page round and the console's missing screens as their own lanes now ... For each round: two or three complete, accessible variants on fictional data inside the structure you sealed, checked in a real browser; you choose once per round or strike, and the chosen one is built. Your eye stays the standard." (his decision 7 of 22 November 2026, as recorded in this session's `rulings-2026-11-22-b.md`; the same choice lifts ruling 346's deferral of this round). The round is issue #507.

Three designers each build one complete variant from this brief. Three judges judge the variants by it. The founder chooses once, or strikes.

**Whom the pages are for**, in his words as this round's commission relays them: "I care about the person reporting a problem, the person in harm's way and the human who must act." Most members arrive on a phone. Some are in distress. Some use a screen reader. Some read a language other than English.

**What was read.** The work tree at `[home]`, branch `buildout/ap1-appeal-hit-record`, head `60cad85f` (main at `2320cf0a` beneath it), read only. Line numbers are that tree's. Issue texts were read from this session's saved copies, not from GitHub.

**NOT CHECKED IN A REAL BROWSER.** No browser engine starts in this session. Nothing in this brief, and nothing a variant claims from it, is a measurement of contrast as rendered, target size, focus visibility or reflow. Those are reasoned from the CSS and from token arithmetic. Every variant's result and every judge's verdict carries the same line.

## How to read this brief

1. **Part 1** says what a variant may not change: the founder's sealed structure, the member surface's own laws, and every sentence that is his.
2. **Part 2** lists every screen and every state the round covers. A variant draws all of them or says which it did not and why.
3. **Part 3** is the floor: checks a judge applies to a prototype. A variant below the floor is not judged on the rubric.
4. **Part 4** names three theses. Each designer is given one.
5. **Part 5** is the rubric.
6. **Part 6** lists every point where the inventory needs something his structure or his words do not give. No variant settles one silently.
7. **Part 7** says what this brief could not establish.

A designer reads parts 1.1 to 1.5, 2, 3 and 6 whole, and uses part 1.6 as a table to look words up in; the same table is `check/words.json`, and the states are `check/states.json`.

## The four kinds of words, and the one rule

Every sentence on a member page is one of four kinds. Part 2 marks each.

| mark | what it is | what a variant does |
|---|---|---|
| **SEATED** | The founder seated it. | Uses it byte for byte, in the place it was seated for, with no draft mark beside it. |
| **DRAFT TODAY** | The product shows it today and he has not seated it. | Uses it byte for byte, with exactly the mark the product shows beside it today (stated for each sentence). |
| **BUILDER'S** | A routine label, confirmation or error inside approved behaviour. | May keep it or write another, plain and no longer than 20 words, and lists every one it wrote in its `WORDS.md`. |
| **HIS TO WRITE** | No sentence exists and the sentence is about safety, consent, privacy, rights, an appeal or a promise. | Shows the placeholder exactly as this brief gives it, in square brackets, and writes no sentence. |

The rule: **a variant never writes, rewords, shortens, splits, merges or translates a sentence of the first, second or fourth kind.** That includes a heading, a button, a link, an `aria-label` and text hidden from sight. A slot (`{place}`, `{owner role}`, `{campus}`, `{policy}`, `{code}`, `{minutes}`) is filled only from the fictional cast below. Where a sentence would be untrue of a state, the variant does not repair it: it shows it and marks the place FOR THE FOUNDER'S REGISTER.

Where he seated words for a moment and the product shows a draft for the same moment (part 6, R-13), the variant shows what the product shows, and beside it, in a register note, his seated words.

## What a variant hands in

So that the checks of part 3 can be applied to it, a variant is a folder holding:

1. `pages/<state id>.html`: one standalone page for each state of part 2, named by the state's id (`pages/M-11.a.html`). Each is the page as a member would be served it, complete with scripts off. States reached by an act are joined by ordinary links and forms, so the walk works without script.
2. One local stylesheet, or styles inside each page. Nothing is fetched from a network: no font, script, image or style from another host.
3. `index.html`: the board. Every state by id, in the order of part 2, with the route between states. A state not drawn is listed with the reason.
4. `REGISTER.md`: every place the variant marked FOR THE FOUNDER'S REGISTER, by the R number of part 6, and any new point it found, numbered `V-01` onward.
5. `WORDS.md`: every BUILDER'S word the variant wrote, with the page it stands on.
6. `CHECK.txt`: the check tool's output for the folder (part 3), ending with the line `NOT CHECKED IN A REAL BROWSER (contrast, target size, focus visibility and reflow are reasoned from the CSS, not measured)`.

Inside a page, four attributes let a judge and the tool find things. They change nothing a member sees.

| attribute | on | meaning |
|---|---|---|
| `data-w="<id>"` | the element whose whole text is one sentence of part 1's register | The tool checks its text against the register, byte for byte apart from white space, with slots filled. |
| `data-w="NEW"` | an element whose text is a BUILDER'S word the variant wrote | The tool lists it. |
| `data-his="H-nn"` | the element holding a HIS TO WRITE placeholder | The tool checks the bracket form. |
| `data-register="R-nn"` | a note that reads `FOR THE FOUNDER'S REGISTER`, the number, and one line | Set in the mono voice so that nobody takes it for page content. |

## The fictional cast

Every variant uses the same cast, so that the founder compares designs and not data. All of it is the product's own fixture data. Nothing else may appear: no real person, place or institution, no address outside `example.edu`, no number outside 911 and `555-01xx`.

| slot | values | source |
|---|---|---|
| `{campus}` | `Meridian Ridge University (synthetic)` | `db/migrations/0001_tenants_and_rls.sql:64` |
| `{place}` | `Aspen Hall` · `Cedar Library` · `Aspen Hall, level 2` · `Aspen Hall lobby` · `Aspen west entrance` | `db/migrations/0032_the_synthetic_campus_graph.sql:67-72` |
| `{owner role}` | `Doors and access duty desk` · `Vertical transport duty desk` · `Grounds and lighting duty desk` · `Mechanical utilities duty desk` · `Facilities on-call (after hours)` · `Campus access coordinator` | `db/migrations/0032_the_synthetic_campus_graph.sql:80-90` |
| `{policy}` | `retention/v0:notice-delivery (fictional)` | `packages/spine/tests/test_appeals.py:69` |
| emergency numbers | `911` · Campus Safety `555-0199 (demo)` · Campus Facilities `555-0100 (demo)` | `web/index.html:11-12`, `:33` |
| a web reporter | `wren@example.edu` | `db/fixtures/FICTIONAL_CAMPUS_REGISTRY.md:40` |
| a texter on no roster | `+15550159` | `db/fixtures/FICTIONAL_CAMPUS_REGISTRY.md:42` |
| members with a contact on file | `loop-wren@example.edu`, `+15550151` · `loop-okafor@example.edu`, `+15550152` · `loop-nadia@example.edu`, `+15550153` · `loop-tam@example.edu`, `+15550154` | `db/fixtures/FICTIONAL_CAMPUS_REGISTRY.md:36-39` |
| `{code}`, `{minutes}` | six digits · `10` | `exchange/PROVISIONAL_SETTINGS.md:32` ("six digits, ten minutes, five attempts per fifteen minutes") |

A member page never shows a seat's handle. The handles of the registry (`dean-rivera`, `ops-lead`, `r-okafor`, `shield-officer`, `shield-backup`) appear on no page of a variant.
