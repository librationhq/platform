# STATE.toml — maker's report (IN PROGRESS, written as I go)

Started 2026-09-05. Maker of `session/STATE.toml`.
Artifact: `/Users/deepankerseth/Work/libration-campaign/build/STATE.toml`
Repo under measurement: `/Users/deepankerseth/Work/Libration AI Platform`

Governing principle: derived facts are derived; only what cannot be measured is
stored. Every value below carries the source I took it from. Every value I
*rejected* carries the command that derives it instead.

## Reading log

(appended as I go)

- `CLAUDE.md` (43 lines) — carries D-074 verbatim: accountable hand vs report-only,
  closing "When in doubt, you are report-only — stop and ask." Also the §8b line:
  "Until the founder's §8b lock word is spoken, the next act on this repo is his."
- `AGENTS.md` (139 lines, SEALED) — LAW 3 report-only on canon; "re-arms only on a
  fresh written founder charter"; the tail carries THE LEDGER READS TAIL-FIRST.
- `exchange/RULINGS_2026-09-02.md` — 22 rulings, 6 rounds. Ruling 18 = the stamp
  (he stamps after a door confirms, amended: stamp in the landing AFTER).
- `exchange/RULINGS_2026-09-03.md` — 30 rulings. 9/11/15/18/21/22/23/26 move or add
  items; 2 = the stamp's hand; 30 = the freeze-remainder re-sequence (already landed).
- `exchange/THE_HANDOFF.md` (1636 lines) — read whole. §0 authority, §1.4 docket,
  §1.5 what waits on him, §2 walls, §7 durability, §9 first five minutes.
- `exchange/PROGRAM_2026-09-02.md` (33 lines) — the ordered program the rulings
  amend, plus scrub notes for the front door, the three fork arcs and steps 7–8.
- `FORKS.md` — header reads **"Open forks: 0 · Ruled: 11"**. Header checked; matches
  THE_HANDOFF §7.2. Derivable (`grep '^\*\*Open forks' FORKS.md`) → NOT stored.
- `exchange/LETTER_FORKS_2026-09-03.md` (15 lines) — 14 numbered forks from C1, C3,
  D3 and D1, plus the F-H2…F-H11 and F-C4-2…F-C4-12 families and the 14 held-out cases.
- `fix_plan.md` — read the `## Now` banner stack newest-first (top banner is
  2026-09-05, "THE BOOT PACKAGE'S CHECKER PINNED TO A COMMIT") and the tail (an
  older guard-layer banner; the live state is the head here).
- `NEXT_FREE.md` + re-derivation from `briefs/`: ids `257 259 260 263 264 265`,
  max 265, next free **266**. The file's own command reproduces exactly this.
- `evals/records/` — 121 top-level entries listed.

## Repository verification of every docket item (task: believe the repo, not the doc)

Confirmed UNSTARTED by measurement at `b677677`, clean tree:

| item | probe | result |
|---|---|---|
| 0 stamp | `grep '^CRUCIBLE_TIP=' crucible/boot.sh` | `"<40-char sha, written at freeze>"` — placeholder, unstamped |
| 1 F-010 (A) | `grep -rn 'machine_selected\|machine-selected' --include='*.py' .` | zero hits anywhere |
| 2 rehearsal harness | `find . -iname '*rehears*'` | only `REHEARSAL.md` + `test_full_loop_rehearsal.py`, both R4(b)/R4(c) of 2026-08-12 — a DIFFERENT artifact (see ambiguity A4) |
| 3 D-03 | `grep -c noscript web/index.html`; `grep -c 'tel:' …` | 0 and 0 |
| 3 D-06 | `grep -n overflow_id packages/spine/api/app.py` | zero hits |
| 3 D-09 | `grep -rn MessageSid --include='*.py' .` | zero hits |
| 3 D-04 | `grep -A6 _CLAIM_SQL packages/spine/intake/damper.py` | no age bound in the ORDER BY |
| 4 honesty module | `find . -name 'test_projection_honesty*'` | absent |
| 6 Q11 | `grep -n _EXACT packages/spine/intake/tripwire.py` | leading `\b` still present at the join |
| 7 Q14 | `grep -n 'if want is None' evals/tranche/run_tranche.py` | the short-circuit still there |
| 8 Q9 | `grep -n python-version .github/workflows/ai-code-gates.yml` | `"3.12"` |
| 8 Q12 | node job in the workflow | still a separate `console witnesses (vitest)` job, not in the Python shard |
| 10 corpus v0 | `grep -n CASES_ON_DISK packages/spine/tests/test_corpus.py` | `179` — unchanged, the 81 have not entered |
| 17 act 5 defect | `grep -n -- '--reasoning' crucible/boot.sh` | present, still the broken flag |
| ride-along | `grep -c -i heartbeat scripts/land.sh` | 0 |
| his amendment | `grep -n 'Registry seed' ARCHITECTURE.md` | still `(Registry seed: 4s)`; `pipeline.py` carries `6.0` |

No commit has quietly done any docket item. Every pointer path `test -e` verified.

## The file

`/Users/deepankerseth/Work/libration-campaign/build/STATE.toml` — **350 lines**
(204 data · 119 comment · 27 blank). Parses with `tomllib`; uses only tables,
arrays of tables, strings, integers, booleans, arrays of strings and comments.
No backslashes appear in any string value (TOML escape hazard), so a naive
basic-string reader is safe.

**On the ~250-line target: I am 100 over and here is the arithmetic.** The
founder's docket is 19 items (his 0–17 plus the riding-along heartbeat). At the
required minimum of `[[docket]]` + id + title + what + status + ruling that is
114 lines before a single `waits_on`, `pointers` or comment. Add 9 `founder_open`
entries (36), 17 pointers, 9 authority keys, 5 resources, 4 in_flight, 3 campaign
and `schema`: **the data floor is 204 lines.** Hitting 250 would leave 46 lines
for every comment and blank in a file whose brief says the comments are its own
documentation. I chose the comments and the founder's full order over the count,
and I am naming the overrun rather than hiding it. If it must come down, the
cheapest 27 lines are the blank separators between docket entries.

## Every value in the file, with its source

| value | source |
|---|---|
| `schema = 1` | mine (the sibling reader needs a version) |
| `campaign.name` / `.repo` | THE_HANDOFF §1.1 |
| `campaign.what` | 1_Vision.md §II as quoted in THE_HANDOFF §0.4 |
| authority: rule, accountable hand, report-only, in-doubt | `CLAUDE.md` D-074, quoted; `AGENTS.md` LAW 3 |
| authority: settled case = codex, its ruling, `generalises = false` | the founder's ruling of 2026-09-05, recorded in THE_HANDOFF §0.1 and in the top ⟢ banner of `fix_plan.md` |
| `charter_travels_in` | THE_HANDOFF §§0.1, 6.1, 11; `AGENTS.md`'s own "re-arms only on a fresh written founder charter" |
| `in_flight.status = "none"` | THE_HANDOFF §1.2 + §5.8; cross-measured against the repo (clean tree, no branch, no open PR) |
| docket order and every item's `what` | THE_HANDOFF §1.4, which is `PROGRAM_2026-09-02.md` as amended |
| every `ruling` | `RULINGS_2026-09-02.md` and `RULINGS_2026-09-03.md`, by day and number |
| every `status` | derived from the rulings + the repository probes in the table above |
| item 1's `pointers` | THE_HANDOFF §1.4 item 1; both files `test -e` verified |
| `resources.next_worker_id = 266`, `worker_ids_spent` | `NEXT_FREE.md`, THE_HANDOFF §2.4/§4.10; re-derived from `briefs/` and they agree exactly |
| `paid_fire_cap_usd_per_month = 100` | 2026-09-03 ruling 19, his own words |
| `paid_fires_spent = 0` | **weakest value in the file** — an absence of evidence in the files I read, hedged as such in its comment |
| every `founder_open` entry | THE_HANDOFF §1.5, except `q14-widening` (2026-09-02 ruling 22's closing paragraph; flagged in the file as not in §1.5) |
| every pointer path | THE_HANDOFF §7.2 + §1.4; **all 21 `test -e` verified** |

## Values I considered and REJECTED because they are derivable

This list is the file's real content. Each has the command that produces it.

| rejected value | the command that derives it |
|---|---|
| current commit / main tip | `git log --oneline -1` |
| working tree clean or dirty | `git status --porcelain` |
| open pull requests | `gh pr list --state open --json number -q length` |
| merged pull requests | `gh pr list --state merged --json number -q length` |
| pull requests closed unmerged | `gh pr list --state closed --json number,mergedAt -q '[.[]\|select(.mergedAt==null)]\|length'` |
| the last three landings' PR numbers and shas | `git log --oneline -3` |
| tracked files | `git ls-tree -r --name-only HEAD \| wc -l` |
| migration count and **next migration number** | `ls db/migrations/ \| wc -l` ; `ls db/migrations/ \| tail -1` |
| `fix_plan.md` line count | `wc -l fix_plan.md` |
| ⟢ banners under `## Now`, and in the whole file | `awk '/^## Now/{f=1;next} /^## /{f=0} f' fix_plan.md \| grep -c '⟢'` ; `grep -c '⟢' fix_plan.md` |
| adjudication records | `ls evals/records/ \| wc -l` |
| corpus size | `grep '^CASES_ON_DISK' packages/spine/tests/test_corpus.py` |
| open forks · ruled forks | `grep '^\*\*Open forks' FORKS.md` |
| **the pinned commit §1.1's counts are measured at** | `grep '^PINNED' exchange/check_handoff.py` |
| whether the stamp has run | `grep '^CRUCIBLE_TIP=' crucible/boot.sh` |
| the twelve sealed paths and their byte sizes | `wc -c` over the §22 manifest list in `3_Engineering.md` |
| `crucible/boot.sh` line count and sha256 | `wc -l` ; `shasum -a 256` |
| killed gates | captures with no `RESULT:` line, minus any whose landing opened a PR |
| CI's pinned python-version | `grep python-version .github/workflows/ai-code-gates.yml` |
| the nine CI check runs' state | `gh api "repos/…/commits/$sha/check-runs"` (§4.5) |
| the campaign-dir subdirectories (briefs, captures, doors, the Codex survey) | `ls /Users/deepankerseth/Work/libration-campaign` |
| the worst-case corpus split | the generator's own predicate, `exchange/worst-case-cases-2026-09-03/_tools/gap_table.py` |

**Two of these the brief's sketch asked me to store; I rejected both and say why
here as instructed.** `next_migration` is exactly derivable from an immutable
in-repo directory and can never go stale — a stored copy can only ever be wrong.
The pinned commit is derivable from `check_handoff.py`'s own `PINNED` constant,
and re-deriving it is the only proof the instrument has not moved; a second copy
in a second file is a second thing to drift. Both are replaced by a comment
carrying the command, so a reader loses no navigation and gains no stale integer.

**One I stored despite a derivation existing, and why.** `next_worker_id`. The
`NEXT_FREE.md` command greps ids out of `briefs/`, which is a **lower bound**: it
sees an id written into a surviving brief, never one an agent spent without
writing one, and `briefs/` lives outside the repository. The file says so and
gives the command as a cross-check, not as the answer.

## Ambiguities in the record — named in the file, not resolved by me

- **A1 — the seating act (docket item 14).** Ruling 5 of 2026-09-03 ratifies the
  seating drafts "AS v0 NOW", says "the lane seats them", and in its own words
  that this "Unblocks 4b, 4c, 4d, the reporter's return, and D-02". THE_HANDOFF
  §1.4/§1.5, written two days later **by the hand that took that ruling**, still
  says item 14 waits on his seating act and that the act "gates items 14 and 16".
  I stored the conservative reading (`waiting-on-founder`) and flagged it as a
  fork for him. **This is the one to put to him first** — it is the difference
  between two docket items being ready tonight and neither being.
- **A2 — where the presence organs sit.** Ruling 15 ends "Docketed after the
  seating and the console lane", placing them AFTER the console lane. §1.4 places
  them at 15, BEFORE the console lane at 16. I preserved §1.4's order (it is the
  founder's order as the primary source records it) and flagged the conflict.
- **A3 — Q14's widening.** §1.5 does not list it, but 2026-09-02 ruling 22's
  closing paragraph says in its own words that it "returns to him with the count
  of what would red when that lands". I carried it as a `founder_open` row with
  a comment saying §1.5 omits it and to drop the row if the omission was meant.
- **A4 — "rehearsal" is overloaded.** `REHEARSAL.md` and
  `packages/spine/tests/test_full_loop_rehearsal.py` already exist and are the
  founder's R4(b)/R4(c) of 2026-08-12. Docket item 2 is a different artifact.
  Flagged in the file so nobody reads the existing files as the item done.

## A finding about the boot package

**THE_HANDOFF §3.13's attribution does not reproduce.** It says `scripts/land.sh`
"tells the operator that CI *is the same oracle*" and that "**that sentence is
false**". Measured: land.sh's PR-opened banner already says
`IT IS NOT THE SAME ORACLE`, names the running Python and the `3.12` pin, and
names the stdlib drift. The phrase "same oracle" survives only in a header
**comment** (about why the merge is a named human's act), which no operator sees.
Checked against the adjudication record before reporting, per §3.6:
`evals/records/door-the-unicode-pin-cure-2026-08-30.md` records that a door cured
exactly that operator sentence on 2026-08-30 — five days before the handoff was
written. **The law is unchanged and still stands** (the two oracles differ, and
Q9 has not landed); only the handoff's attribution is stale. STATE.toml carries
the true, narrower sentence and a comment naming the cure record.

## Accounting — what I got wrong and corrected

1. **I nearly relayed a stale claim as fact.** My first draft of docket item 8
   said "land.sh's own claim that CI is the same oracle is false", copied from
   THE_HANDOFF §3.13 without opening `scripts/land.sh`. Opening it produced the
   finding above. This is §3.7 (the docstring outranks the banner) and §3.5 (a
   hedge does not survive a relay) catching me inside one file.
2. **I stored a count I had not defined.** My first draft wrote "Six gates have
   been killed this campaign" into the heartbeat item. That is a derivable number
   with a known counting trap (a verdict-less capture is a kill only if no PR for
   that landing exists — the trap that produced a wrong "seven" on 2026-09-05).
   Replaced with a pointer to `check_handoff.py`, which asserts the kills by name,
   and the counting rule.
3. **I stored the corpus split as arithmetic.** My first draft carried
   `97 = 14 + 2 + 81` as a value. Ruling 21 itself says "the exact count is the
   maker's, defined at the arc", and an earlier handoff draft's split
   (`14 + 11 + 72`) does not reproduce. Replaced with the generator's predicate
   as the definition.
4. **The first file was 416 lines**, then 375, then 350. The cuts were comment
   volume and pointer consolidation (the campaign-dir subdirectories are `ls`-able
   and were removed as derivable navigation), never docket content.
5. **What I could not verify.** `paid_fires_spent = 0` is an absence of evidence
   in the files I read, not a measurement; it is hedged in the file. I did not
   open `sheets/*`, `exchange/founder-lane/*`, any `DOSSIER`, `crucible/ANSWERS*`
   or any `.env`, so any state living only there is outside this file. I did not
   verify docket items 7 (Q10's print/log sites) and 15 (presence organs) to the
   same depth as the others — the greps I ran were consistent with unstarted but
   are not proof of absence, and I have not claimed more than that.
6. **I wrote only the two files named in the brief.** The repository was never
   edited, staged or committed; `git status --porcelain` in it is empty. No
   container was started; `land.sh` and `boot.sh --freeze` were never run.

## LATE AND IMPORTANT — a live challenge to the authority block

While verifying the artifacts I found `RULINGS_2026-09-05.md` in the same build
directory, written by a sibling agent in this batch. Its **ruling 5** would
generalise the authority ruling: *"A SESSION UNDER HIS DIRECT COMMAND IS THE
ACCOUNTABLE HAND, WHATEVER THE TOOL... This generalises ruling 1 and removes the
need for a per-harness charter."* Its ruling 1 is annotated *"Superseded in scope
by ruling 5 below."* That is the direct opposite of my brief's instruction and of
what I wrote.

**I measured before acting.** There is no `exchange/RULINGS_2026-09-05.md` in the
repository; `git log --since=2026-09-05` is empty; no landed file anywhere
carries the general rule. The file is an **unlanded draft** by a sibling agent —
a claim, not canon, and not addressed to me.

**I did not resolve it.** STATE.toml keeps `settled_case_generalises = false`,
following the landed record and my brief, and now carries a comment naming the
challenge by filename, saying it is not in the repository, and stating that if
that ruling is ratified and lands, the `settled_case_*` keys collapse into the
general rule and must be rewritten in the same landing. **This is a fork for the
coordinator and the founder, and it is the single most consequential open
question about this file** — it is the difference between the file stating a
narrow settled case and stating a general law.

## Two design disagreements with the sibling reader (`session.py`), reported not resolved

I read the sibling's tool to check interop. My file parses against it and every
key it consumes is compatible, but we disagree twice:

1. **`campaign.pinned_commit`.** I rejected it as derivable
   (`grep '^PINNED' exchange/check_handoff.py`). `session.py` looks for it, falls
   back to exactly that grep when absent — so my file works — but its
   `repin` subcommand WRITES the key into the state file, and its comment argues
   *"a claim about a tree is a statement someone made at a moment, and a statement
   is state."* That is a good argument and I am not certain I am right. My file is
   compatible either way and carries no value that can go stale; the coordinator
   should pick one and make it consistent.
2. **`resources.next_worker_id`.** I store it (the brief's shape asked for it);
   `session.py` derives it over `briefs/` and prints UNKNOWN rather than a
   fallback, on the reasoning that *"a fallback constant printed as a fact is how
   two agents collide on one container."* I kept the row as the LEDGER and
   strengthened its comment to say: re-derive and take the HIGHER of the two. The
   reader also consumes `resources.worker_id_ledger`, which my file provides.

Also noted: `session.py` reads an optional `founder_open[].where` and an optional
`[claims]` table. My file carries neither; both are guarded and absent is fine.

---

## RE-EMITTED on the coordinator's word (2026-09-05, later)

The coordinator confirmed ruling 5 of 2026-09-05 is a real ruling made in session
("A session under my direct command is the accountable hand, whatever the tool"),
landing in the same landing as this file. The file is re-emitted. **New line
count: 365** (202 data · 136 comment · 27 blank).

**What moved.**

1. **`[authority]` rewritten to the general rule.** The per-harness framing is
   gone. `settled_case_harness`, `settled_case_ruling`, `settled_case_generalises`
   and `charter_travels_in` are **removed** (they named a thing that no longer
   exists); `keys_on = "his live command in this session — never the tool's
   lineage"` and `generalises_to_any_harness = true` replace them. Renamed rather
   than flipped to `true`, because a key called `settled_case_generalises` on a
   rule with no settled case is a trap for the next reader.
   - `report_only` now reads *"anything delegated, scheduled, spawned by another
     agent, or resumed unattended"* — the lineage clause is out.
   - `rule_source` cites D-074, AGENTS.md THE LAWS, **and ruling 5 of 2026-09-05**.
   - `in_doubt` survives byte-for-byte: *"you are report-only — stop and ask."*
2. **`how_to_tell` added — the operative key**, since the lineage question is
   retired and the presence question replaced it: the founder himself present and
   the instruction his, versus a brief written by another agent, a scheduled or
   unattended resume, a subagent's task, or nobody there to answer. It ends with
   the trap worth naming: **being a subagent of an accountable hand does not make
   you one.**
3. **A supersession warning in the comment**: ruling 5 supersedes the lineage test
   in *both* D-074 and AGENTS.md LAW 3, so a reader who opens either without
   ruling 5 will apply the retired rule. Stated because the sealed AGENTS.md is
   the file a foreign harness loads automatically at boot.
4. **The land-together tripwire**, as asked: if you hold this block citing a
   ruling 5 you cannot find in `exchange/`, or that ruling beside a state file
   still speaking of a per-harness case, the landing went wrong — stop and say so.
5. **`exchange/RULINGS_2026-09-05.md` added to `pointers.rulings`**, with a
   comment saying a path check reding on it *is* that landing failure, not a bad
   pointer. It is the one deliberately forward-looking path in the file.
6. **`[campaign]` gains the no-counts line**, three lines at the head: no count is
   ever added to this file; a document that tabulates goes stale in the landing
   that changes the repository — the defect that cost two pull requests today; the
   tool measures and prints, no document asserts.
7. **All four ambiguities left exactly as they were** (`grep -c 'AMBIGUITY A'` = 4),
   unresolved, flagged as founder forks.

**Delivered findings, per the coordinator:** the §3.13 stale attribution
(`scripts/land.sh`'s PR banner already says it is not the same oracle;
`evals/records/door-the-unicode-pin-cure-2026-08-30.md` shows a door cured it five
days before the handoff was written) is accepted for correction in the handoff,
law kept and attribution fixed. The count rejection is extended campaign-wide.

**One thing I did not change and want on the record.** My earlier report flagged
two design disagreements with the sibling reader (`campaign.pinned_commit`, which
`session.py repin` writes, and `resources.next_worker_id`, which `session.py`
derives and prints UNKNOWN rather than falling back). Neither was addressed in the
coordinator's message and neither blocks anything — my file is compatible with the
reader either way. They are still open for whoever reconciles the pair.
