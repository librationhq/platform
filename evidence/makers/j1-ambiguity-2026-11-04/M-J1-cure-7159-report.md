*Saved verbatim from the report of maker 7159 on J1-AMBIGUITY; nothing below this line is added or removed.*

#7159 — MAKER, text cure after signing door 7156's refusal of J1-AMBIGUITY (id `J1-AMBIGUITY`): four commits on e64a43d09, on `claude/j1-cure-7159` at `e28bde6dfe4d9b046beaee33d19a9dd3e82ce763`

**Status: COMPLETE (last line).** Only the module's comments and docstrings and the manifest change. With docstrings stripped, the module's AST equals the refused head's, and a one-token sabotage turns that comparison red. The module, `test_fictional_register` and `test_landing_engine` are green on macOS 3.14 on a local merge with main `07d9a787f`. Check and dry pass on both mains, and every hand clause is identical between them. The B1 measure prints `[]`, the screens read NEW 0, and the lead reads FAILING 0. Nothing is pushed to origin.

Worker 7159 (Opus 5.5), stream L, under root 6319. I checked the brief's sha256 with `shasum -a 256` before reading it, and it printed the value I was given. STARTED records `2026-11-04T06:17:42.233569+00:00`, so the mandatory stop is 08:47:42Z. Times are UTC from the system clock. I made no earlier part of this unit and judged none of it.

Notation. `<F>` is my folder outside every checkout: `<F>/clone` (a fresh clone of main that holds the branch for root), `<F>/cure` (my worktree), `<F>/merged2` (the local merge, never pushed) and `<F>/run-*` (stand-ins and their clones). `<S>` is my scratch folder. `scripts/…`, `evidence/…`, `msgs/…` and `saves/…` are relative to this report's folder in W. M is the module, and M:n is its line at the refused head. H:n is its line at my head. T is that refused head, `e64a43d094606547e67ed722982bdaff58b831f2`.

## Built on

- `git ls-remote` of GitHub printed `claude/j1-prep-7129` at T and main at `07d9a787f380f4007f0d25b85afd50844d6de334`. It printed the same main again at 07:30:46Z, after the tests.
- `git clone -q --reference <the hand's common store> --branch main --single-branch` from GitHub: `clone=0`. `git fetch` of the branch: `fetch=0`.
- `git worktree add -b claude/j1-cure-7159 <F>/cure` at T: `wt=0`. `git merge-base` of main and T: `7d9185acef112b0da5b3123350f9de6e9428066c`, the manifest's base, unchanged.

## The commits

| commit | tree | parent | message |
|---|---|---|---|
| `0a32fa3dd9e9592d0650584dd04f8f4edc9ccef3` | `899174cd6511` | T | `msgs/m1.txt`: the module's text |
| `47becf11786200ec86862a39830088331064e324` | `38c998558187` | `0a32fa3dd` | `msgs/m2.txt`: the manifest and its population |
| `38a6062fb2ed0db71aaec55e14fbd2e10363c17f` | `20577e904822` | `47becf117` | `msgs/m3.txt`: two rows of mine read closer to the door's text |
| `e28bde6dfe4d9b046beaee33d19a9dd3e82ce763` | `eb4495b2d33f` | `38a6062fb` | `msgs/m4.txt`: one word of the seam sentence loses its backticks, for the lead |

Each message ends with the brief's two trailer lines and holds no Landing-Basis line.

**Branch sha pushed:** none to origin, as the brief orders. The head went to my local stand-ins only, and the branch lives in `<F>/clone`'s refs.

## Files changed

`git diff --stat e64a43d09 HEAD` lists these two and no other, `2 files changed, 125 insertions(+), 67 deletions(-)`:

| path | over T | lines | bytes | sha256 (16) | blob (12) |
|---|---|---|---|---|---|
| `packages/spine/tests/test_journey_1_failure_ambiguity.py` | +52 −53 | 614 | 33,922 | `c47963195093f493` | `e2021fa9ef54` |
| `tools/landing/manifests/j1-ambiguity.toml` | +73 −14 | 467 | 23,167 | `c0dd8af1fdc8b7a9` | `927413ef8295` |

Outside the repository, under W/7159: `saves/` (two saves), `scripts/`, `evidence/`, `msgs/`, this report and COMPLETION.json. Member-facing words: this unit has none, so there is no DRAFT to list.

## The witness that no executable line moved

`scripts/sabotage_7159.sh` over the merged tree's copy of the module, whose blob equals the head's (`evidence/ast.txt`). `scripts/ast_7159.py` parses both versions, removes the first string statement of every module, class and function, and compares `ast.dump`:

- `docstrings stripped 8 8; ast sha256 2eeb950b86536fb6 2eeb950b86536fb6; dump chars 57231 57231; equal True`, `witness exit=0`
- The one-token sabotage, on a scratch copy, changes one status code in an `assertEqual`: `docstrings stripped 8 8; ast sha256 2eeb950b86536fb6 937aa1af2df42304; dump chars 57231 57231; equal False`, `sabotage exit=1`
- The same comparison on the module again: `equal True`, `undone exit=0`

Comments never reach the AST. I also read the whole `git diff -U0` of the module myself: every changed line is a comment or a docstring line.

## B1: the docstring's sentence about the other cause

M:55-57 is gone. H:55-56 now says which declination this module walks, that it does not walk the cause `refusal`, and nothing about whether main can produce one. **I did not name main's witness for the other cause.** Naming that test says a file main holds, the sentence would then be false over the unit's own base, and the brief admits the name only if neither happens. A reader of H:55-56 finds no pointer to it.

## B2: every line cite, by symbol

`grep -nE '\.py:[0-9]'` over the module at my head prints nothing. All 17 of door 7156's rows, the seven it names being the ones marked moved:

| old cite (M line) | now names | moved on main? |
|---|---|---|
| M:465 `verify_libration_export.py:437-456` | `verify_export`, in that file | no |
| M:507 `ratify.py:185-202` | `ratify`, in that file | no |
| M:509 `ratify.py:298-334` | `ratify` | no |
| M:527 `runs.py:691-713` | `record_step`, in that file | no |
| M:532 `pipeline.py:334-342` | `CallResult`, as `_run_step` reads it | moved |
| M:556 `pipeline.py:1990-2005` | `_seal_pipeline`, in that file | moved |
| M:558 `pipeline.py:1157-1160` | `_gated`, in that file | moved |
| M:559 `2017` | key `clarify_responder_only` | moved |
| M:559 `2032` | key `model_served_mismatch` | moved |
| M:559 `2039` | key `build_failed` | moved |
| M:576 `runs.py:609-681` | `record_step` | no |
| M:577 `runs.py:460-462` | `parse_response` | no |
| M:578 `contracts.py:124-148` | `Abstained`, in that file | moved |
| M:579 `runs.py:611-614` | `_withhold_and_keep_prose` | no |
| M:581 `runs.py:461` | `parse_response`, and the number 200 is gone (below) | no |
| M:582 `runs.py:642-666` | `record_step`'s `_prose_commitment` | no |
| M:584 `envelope.py:18-46` | `ensure_envelope`, in that file | no |

**Each symbol at both trees.** `scripts/symbols_7159.py` finds each named def, class or assignment by `ast`, and each needle inside its source. It has 34 rows: these 17, the other symbols the text names, and four text rows (the contract's law, the `refusal` cause, migration 0131's heading, the sealed quotation).

- At the base and main (`evidence/symbols-base-main.txt`): `rows 34 per rev, revs 2, missing 0`.
- At the merged tree (`evidence/merged.txt`): `rows 34 per rev, revs 1, missing 0`.
- This is my own script, so it is a claim: it shows a symbol exists and holds its needles, not that the sentence around it is right. I read those by eye at main.

## A5 and the sweep

I read the module's text whole (8 docstrings and 119 comment lines by `tokenize` and `ast`), and I searched those lines for the words main, trunk, ledger, journey 1, living, pipeline, contract, product, verifier, migration, queued, screen, now, still, already, yet, currently, today, version and design.

**Changed:**

1. M:4-8 → H:4-9 (A5). It quoted journey 1 and the ledger row in the present tense. It now says what they listed when this module was written, that this file reads neither, and that either may say otherwise since. Both clauses were measured at the base: journey 1's line 147 and the ledger's line 228.
2. M:9-11 → H:10-13 (A5). It said how many causes a model may return. It now says which cause this stub gives and that `runs.parse_response` reads it against `MODEL_DECLINABLE_CAUSES`. "law 2" became the law's own heading, since a number moves if a law is inserted.
3. M:98 → H:97, the same claim in `_declines_u3`'s docstring. It now names the cause and no count.
4. M:22-23 → H:24-25. "As journey 1 states it" became where this walk takes the rule from.
5. M:37-40 → H:39-40. It wrote `worker.beat`'s parameters and `Understanding`'s fields, which any added parameter falsifies. It now writes `worker.beat(conn, *, …)` and lists neither. This also answers held door 6826's A1, and the `worker.beat(` text 6825's A3 row speaks of still stands.
6. M:42-43 → H:42-43. "Exactly as journey 1's `_beat` does" became the form it took from that function.
7. M:45 → H:45. It no longer says how a provider's answer arrives, only that the stub returns parsed JSON.
8. M:57-59 → H:56-57. "There is no ratify screen" is the class of B1 in the same paragraph, and door 7156 did not name it. A later landing of a screen would falsify it. It now says the act is walked by API only, never through a screen.
9. M:88 → H:87. "The reporter journey 1's ⑤ uses" became taken from it.
10. M:128-131 → H:127-129. "That module is queued to be rewritten" asserted a queue's state, and is cut. The `ponytail:` comment keeps its upgrade path, and its reason is now what importing a TestCase class does.
11. M:212 → H:210. It said what rows of one transaction share; it now says what the read does with a tie.
12. M:580-581 → H:579-580. "The 200 characters" became the bound `parse_response` keeps, since a change of that number would falsify the old words and no assertion reads it.

**Left, each with why.** These sentences name another file and stay as written:

| line at H | sentence's matter | why it stays |
|---|---|---|
| 15 | §5.1's U3 gate, the quoted words | the quotation stands in `PROMPTS_RATIFICATION.md`, a sealed file (a text row above); the card's parking is asserted |
| 37 | the table's verifier path | `_skeptic` runs that verifier; the walk fails if it does not |
| 41-42 | the worker hands the call to the pipeline, by two symbols | the walk's assertions on sealed runs and on the pipeline's conclusion fail if it does not reach them; symbols measured |
| 44, 84, 105-107, 125 | what the living loop lends | the module binds each name in code; `_authority`'s and `_skeptic`'s descriptions are about the lender, which door 7156's AST comparison found equal at the base and main |
| 47, 91 | `runs.parse_response`, `runs._PROSE_FIELDS` | the sealed-output pin fails if either stops doing what is said; symbols measured |
| 186 | the seams `worker.beat` takes | `_beat`'s call passes them |
| 336-338 | `pipeline.STEPS_WITHOUT_AN_INPUT`, U5 | asserted just below; symbol measured |
| 446 | migration 0131 | a landed migration's number, not a line. A later migration could loosen what it says, and only that would falsify this. No check here reads it |
| 447-449 | the chain cannot be erased | a statement of the product's design. No check here reads it, and only a change to that design would falsify it |
| 460-465 | the verifier recomputes the bytes | the verifier is the published instrument; symbol and refusal text measured |
| 467 | the store scan's expected home | asserted by `_holding` |
| 505-507, 524-530, 553-559, 573-588 | what the product writes | each is the derivation of a whole-payload pin, so a change turns the pin red |
| 583-584 | "this version keeps the salt in wrapped_dek" | the query reads `wrapped_dek` and the digest must match |

"Fails if" and "turns red" in that table are my reading of the assertions. I ran no sabotage of the product on this main. The doors' sabotage tables are at earlier heads over the base, and door 7156 says the same.

## The manifest

**Door 7156's A4:**
- Header :16-20 → :17-23, which now names the text cure's commits and both short names.
- The rows at old :180, :372, :390 and :396 → :185, :377, :395 and :401. None says any more that no byte of the module moves.
- :57 `[unit].branch` and :100 `final_maker`.
- :14 gains one sentence on a refused banner door standing in the lane.
- :24 now says the two short names apart.

**The population.** `M-J1-prep-r2-7129-report.md` (25,233 bytes, sha256 `ff960c3dc5500c1d08edcb5cfd2d6d9a22c2ad1e86ed6066b90fc76a88181f16`, equal to W/7129/COMPLETION.json) moves from final maker to the lane. `DOOR-J1-AMBIGUITY-banner-7156.md` joins it, last, `last = "REFUSED"`. The final maker is this report at `at-dry`.

The texts now say `11 door reports carried, of the 15`, with `3 ending REFUSED and 8 ending SAFE`, the placeholder signing door among the SAFE. They also say `17 reports, 10 door and 7 maker or investigator, of the 22 other reports`, in 2 pull requests. All of that is the engine's count, from `land-msg.txt` of the rehearsal at this head.

**Door 7156's nine advisories** each have a row, A1 to A9, and door 6956's A3 row takes the form door 7156's A1 names. Rendered, every row stands whole in the message on both dries.

**The header's lane comment** still holds under E2-P. `E2-P lines []` for both new lane saves (`evidence/screens-p2.txt`), so 6988's line is still the one. The wider pattern `texts_7159.py` counts finds 3 lines in door 7156's save (106, 108, 199), which name folders as that door's advisory A6 describes them.

**No hand sentence I added asserts main's state since the base.** I searched my added lines for the words the earlier sweeps used, and read each row. The engine's field rule passed every field on both dries.

## The witness: two dries under main's engine

`scripts/dries_7159.sh`: (i) a stand-in with main at `07d9a787f` and a fresh clone. (ii) A stand-in with main at `d407d53e2fd717193425aa46d839df69aff0a36d`, one single-parent commit on it that appends a fictional register entry and its landing note (`1 file changed, 6 insertions(+)`). Each dry uses its clone's own engine and the manifest from the head's tree. Clones read porcelain 0 before and after. The stand-in hand holds W/7116's 20 saves, W/7129's one and W/7159's two, 23 in all. Nothing reaches GitHub, and the engine says each origin is a stand-in.

Lines with this report's real save in place are in COMPLETION.json, because a report cannot hold the digest of its own saved form. With a placeholder save of the same head (`evidence/dries-p2.txt`):

- `p2 i check exit=0: CHECK: every pre-merge refusal passed for J1-AMBIGUITY on main at 07d9a787f; register entry 44 is next; nothing written`
- `p2 i dry exit=0: PACKAGE dbada467d6a50444 …`
- `p2 ii check exit=0: CHECK: every pre-merge refusal passed for J1-AMBIGUITY on main at d407d53e2; register entry 45 is next; nothing written`
- `p2 ii dry exit=0: PACKAGE f5aef9b23f944baa …`

**Hand clauses compared** (`scripts/witness_7159.py`, `evidence/witness-p2.txt`):
- `merge paragraph byte-identical in all four and equal to the manifest: True`, digest `477a0d64518ea4e4`, 614 characters, the same as door 7156 measured: I did not touch that field.
- `refused clauses or an entry number in the merge paragraph: []`
- `hand fields 58; not found whole in land-msg i [] ii []`
- Word differences between (i) and (ii): `land-msg.txt` and its dry copy each differ by the base's short sha, and `DRY-STAMP.json` by base, package and one text digest. banner, wrapped banner, log entry and the six READMEs are `equal`. No difference falls in a hand-fed clause.

**Door 7083's B1 measure** (`scripts/b1_7159.py`, door 7156's copy with its temporary folder changed), on each dry: `own-words rulings-file cites 31, outside the law list 0`, `named outside the list []`, `outside list []`.

## The saves

- `saves/DOOR-J1-AMBIGUITY-banner-7156.md`: 39,200 bytes, sha256 `26c4782383378c35e7be00f7e6f60c34160d4cbed71b69507dcb51f22c2e2862`, decision H's header over W/7156/FINAL.md, whose sha256 equals the value in my ADMITTED-SOURCES. `carry.report`: `kind door agent 7156 round None subs 0`, `last 'REFUSED'`, `guard passes`.
- `saves/M-J1-cure-7159-report.md`: this report in the same form, `sha256 = "at-dry"`. Its digest, `carry.report` and guard lines are in COMPLETION.json.
- W/7116/saves and W/7129/saves: not copied to REC, as ordered. They are in my stand-in hand only. 7129's save reads `guard passes`.

## Ruling 241, the lead

Positions and classes only (`scripts/texts_7159.py`, `evidence/screens-p2.txt`). The instrument is `W/6509/scripts/r241_6509.py`, plus a copy whose one change is M set to main (`scripts/r241_6509_m7159.py`; `diff` shows line 13 alone), over all twelve texts of both dries, the joined wrapped banners, the committed manifest, my four messages and door 7156's save:
- `instrument r241_6509.py` … `TOTAL files 32 NEW 0 private-reference lines 3`
- `instrument r241_6509_m7159.py` … `TOTAL files 32 NEW 0 private-reference lines 3`
- The manifest: `FAILING HITS: 7 | by class: {'PRIOR': 7}` under both, the count door 7156 read at T. Door 7156's save: `{'PRIOR': 4}` under both. Each of my messages: `FAILING HITS: 0`.

**The lead** (`W/STREAMS/tools/`'s copy via 7129's, with M set to T, `scripts/r241_lead.py`) over my four commits: `T1 lines 38 T2 added non-empty lines 116`, `rulings files 18 founder files 17`, `FAILING HITS: 0`. So there is no PRIOR to name. Its 11 passing rows are the session URL and paths (`evidence/lead-t2.txt`). The final texts, this report and its save are screened by `scripts/finalize_7159.sh`, in COMPLETION.json.

## The tests

`scripts/merged_7159.sh`: `<F>/merged2`, a local merge of my head over main with the map's one hunk taken from main's side and regenerated by the tree's own tool. `merge=1 conflicted [ARCHITECTURE_MAP.md ] … map hunks 1`, `merged 2a8337be82b6d0e8dbae175fc913881833049f85 parents 07d9a787f… e28bde6df…`, never pushed. `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `archmap exit=0`. The paths differing from main are the map, the module and the manifest.

macOS, SPINE_TEST_WORKER=7159, `scripts/tests_7159.sh`, which checks GATE-ACTIVE and the oracle before each module. The marker was absent and the oracle read `0` before each, so I waited for nothing (no `evidence/tests-wait.txt`). `evidence/tests-summary.txt`:
- `journey-mac314: Python 3.14.3 Ran 1 test in 216.482s OK 06:48:26Z journey-mac314 exit=0 skip-lines 0`
- `fictional-mac314: Python 3.14.3 Ran 13 tests in 96.925s OK 06:50:05Z fictional-mac314 exit=0 skip-lines 0`
- `engine-mac314: Python 3.14.3 Ran 125 tests in 2012.655s OK 07:23:41Z engine-mac314 exit=0 skip-lines 0`
- `containers-7159 [] porcelain-lines 0`

Not run, since the brief does not name them: any Linux run, `test_suite_integrity`, `test_archmap`, `test_pii` and the tenancy guard (no SQL statement changed; the AST witness covers every string in code). A local pass does not prove CI.

## What the brief asked that I did not do

- Naming main's witness for the other cause: left out, for the reason under B1. The brief makes that conditional.
- Door 7156's A4 says three open points become cheap if M is touched (6990 A2's clause; 6991's A1 and A5 sentences for the limits paragraph). The brief does not ask for them and I did not take them. All three rows keep "left with the hand": 6990 A2's stands unchanged, and 6991's two now say the later cure left that paragraph's measure as it stands and added neither.
- Everything else it asked is done.

## For root

1. **The push.** `claude/j1-cure-7159` at `e28bde6df`, four commits over T, which is already on origin. Door 7156's A7 counts ten kept branches; this makes eleven.
2. **Two saves go to REC, byte for byte, before any dry:** `saves/DOOR-J1-AMBIGUITY-banner-7156.md` and `saves/M-J1-cure-7159-report.md`.
3. **The next signing door** must take a `-rN-` name, `DOOR-J1-AMBIGUITY-banner-r2-NNNN.md`: a name equal to a fixed row refuses.
4. **The sweep's own limit.** The sentences in the "left" table are true today and bound as said. A landing that changes the product's behaviour there turns the pin red or leaves one of migration 0131's or the chain's two sentences stale. I found no form for those two that says as much in fewer words, and I name them instead.
5. **The quoted B headings land as door 7156 wrote them.** Its B1 and B2 headings say "on this main" of text this cure removes. They are that door's words about T, carried as the engine's form for a refusal, and the door's own heading names T.
6. **The trailer.** The harness that ran me names its own session URL for attribution. The brief names root's, exactly, and I followed the brief, as 7116 and 7129 did.

## What I could not establish

- That the sweep caught every sentence of the class: it is a word search plus my own reading, and the signing door should read it independently.
- That the symbol cites hold through a rename. A rename falsifies one until someone re-reads it; the module's own assertions catch those a pin reads, and no check reads the rest.
- The gate's and CI's verdicts, and any Linux result at this head.

## Slips, disclosed

1. **Four commits, not two.** My second commit's rows for door 7156's A2 and A5 said a little more than that door wrote, which I saw on reading the rendered message, so commit three narrows them. The lead then failed one row on a 13-character backticked identifier at the module's line 40, on a line my re-wrap had put in front of it, so commit four drops the backticks. Neither changes any executable line.
2. **A screen ran twice into one capture.** My `screens_7159.sh` first read its dries from the wrong folder, and I re-ran it while that run was still writing the same file, which garbled the capture. I stopped the second run by process id once the head moved. That capture and the first head's journey run are under `evidence/first-head/`, and I rely on neither. The journey module was green there too (`Ran 1 test in 286.071s`, `OK`).
3. **I stopped my own test driver** by process id at the first head, because rows were still changing, and let its running module finish. Its container was removed by the module's own teardown.
4. **A refused removal.** The harness's safety check refused an `rm` inside a `bash -c` chain of mine, aimed at my own scratch copy. Nothing was deleted and I did not retry it. My scripts remove nothing, so each run builds under a new label, and `<F>` and `<S>` keep their stand-ins and clones. One effect: `fails.pkl`, the file the lead writes, stays in my scratch folder. The lead's last run wrote it empty of spans.
5. **A zsh modifier, the one my standing notes warn of.** `$M` written unbraced before a colon applied zsh's modifiers in one read-only chain, so three `git show` calls failed. Nothing was read from them, and I re-ran with braces.
6. **`cd` in chains.** Several of my chains hold a `cd`, each into my own clone, worktree or scratch folder. The errors ledger warns against that. No record was written from such a chain, and the porcelain lines read 0.
7. **The errors ledger, read after my first commands** and before any edit: its paragraphs, and its curated index with each row cut at 330 characters, so not every row whole.
8. **What I printed to judge:** advisories of door 7156 and of doors 6825, 6826, 6956, 6990 and 6991, two of those reports being held, and Q-007's decision. None is copied here beyond file names, code identifiers and the door's words about T that its carried report already holds.
9. **My clone borrows objects by `--reference`** from the hand's common store. I wrote nothing there. My clone and worktrees check out whole trees, walled names included, and I opened none. My searches over the tree named paths, and one `git grep` excluded the walled folders and `crucible`.

## Revert

Nothing is on origin. Locally: `git -C <F>/clone worktree remove <F>/cure`, the same for `<F>/merged` and `<F>/merged2`, then `git -C <F>/clone branch -D claude/j1-cure-7159`. H holds no ref of mine. If root has pushed the head, the way back is a reviewed reversal commit on that branch, never a force-push. If it lands, the reversal line in the landing message governs.

COMPLETE
