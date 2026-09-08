# Records door — PR #137 (REFUSED)

**Provenance: the coordinator's record.** This door was dispatched without an
output path and returned its verdict as a message; the coordinator typed this
file from that message. It is not the door's own bytes. The verdict text below
is copied from the door's return, not paraphrased — §4.7.3 requires an account
of a door's refusal to be copied from that door's own text.

**Subject:** `librationhq/platform` PR #137, base `3bf4f8a` -> head `af58ab3`,
4 paths, 251 insertions / 12 deletions. The door ran §4.7's six checks
(`exchange/THE_HANDOFF.md`:1113-1130) as its mandate.

**Verdict: RECORDS REFUSED.** The pull request was closed unmerged and the maker
resumed once, per §4.1.

## What the door found holding

Every headline figure in the banner reproduced from the artifact: cursor.md
99 -> 169 lines and 6,119 -> 10,294 bytes; 79 added against 9 removed;
THE_HANDOFF §6 13 added against 3 removed; HANDOFF_LOG 27 added / 0 removed with
exactly one `##`; traps 5 -> 8; 163 of 449 commits; §2.3 at :532 and §4.7 at
:1118; the 3 + 3 + 2 = 8 adapter split. §4.7.1 passed exactly — **0 deletions
from `fix_plan.md`, all 19,702 base lines present in order, one blockquote
directly under `## Now`**. No credentials, keys, tokens or emails in any added
line.

## The three blocking grounds, in the door's own words

**G1 — BLOCKING. A false count in immutable history.** Commit `af58ab3` body
line 4, and PR #137 body line 4 (identical): *"One tracked file changes."*
Measurement: `git diff --name-only 3bf4f8a af58ab3` -> **4 paths**. Contradicted
by this landing's own banner in the same commit: *"**four in all.**"*

**G2 — BLOCKING. A false universal, landed twice, flattening a predecessor's
distinction.** Both `exchange/THE_HANDOFF.md` and the `fix_plan.md` banner say:
*"`generic`, which **names no tool** and marks every row UNVERIFIED."*
Measurement over the whole population: `session/harness/generic.md` names **5
distinct tools, 7 times** — Codex (:18, :50), Devin Desktop (:18), Claude Code
(:19, :50), Cursor (:50), Copilot CLI (:50). The 2026-09-05 predecessor banner
had the correct form: *"`generic` marks every row UNVERIFIED **because yours is
the harness it cannot name**"* — a true claim about the *reader's* harness.
*The door's hedge, carried verbatim:* "a charitable reading is 'names no tool
**of its own**', which would be true and is available from context. I am refusing
on the text as written, not on the intent, and the maker may argue the charitable
reading."

**G3 — BLOCKING. §4.7.3 cannot be performed at all.** The banner and `cursor.md`
carry **nine** attributions to doors. Measurement: `git grep -l 'Workspace
Trust\|--trust' HEAD` returned **only the four files the landing touched**; the
diff added nothing under `evidence/`. The immediately preceding landing
(`3bf4f8a`, PR #136) carried **64** evidence files in the same commit.
*The door's hedge, carried verbatim:* "this is **not proof that any account is
false**. It is that the check §4.7.3 assigns to me **cannot be run**, and a maker
cannot audit its own hand."

## Advisory grounds

- **G4.** The banner's *"nine landed door and maker reports still say two"* could
  not be reproduced by any of six wrap-safe criteria the door constructed
  (results: 3, 4, 5, 7, 11, 20 — none returns 9). *Hedge, verbatim:* "my own
  script is a claim — this is 'not reproducible by any criterion I could
  construct', not 'proven false'." The load-bearing half, *"Nothing under
  `evidence/` is touched"*, verified true.
- **G5.** A dangling correlative — *"…are **not edited either**"* — points back
  to a clause that says the opposite, in an append-only file.
- **G6.** `bare-terminal`'s **header** (:8-9), not its §3, is what says every
  capability claim is an observation on this machine; §3 itself (:56) says
  *"Every absence below is definitional, not researched."* The `fix_plan.md` copy
  drops the §3 scope entirely and over-broadens to §1.
- **G7.** Un-rewrapped edit artifacts: a 107-column added line in
  `THE_HANDOFF.md` and a 100-column one in `cursor.md`.

## The contested premise the door was asked to rule on

The coordinator put both sides to the door and asked it to rule. **It ruled the
FOR side right and one of the coordinator's own stated facts false.**

`exchange/THE_HANDOFF.md`:532, under §2.3 Immutable history, is unambiguous and
names the file: *"**`fix_plan.md` is APPEND-ONLY.** A landing may add lines; it
may not remove or reorder one. The records door checks this by asserting zero
deletions and that every base line survives in order."* It is restated at :1118
(§4.7.1), pronominally at :1716 (§7.3), and again in `session/STATE.toml`:349 and
`DECISIONS.md`:4682.

So the coordinator's claim — *"the one unambiguous append-only declaration in the
canon names `session/HANDOFF_LOG.md`, not fix_plan.md"* — is **false**. :2093
does name the log, but it is not the only unambiguous one, and :532 is not
weaker.

Both of the AGAINST side's *facts* are true and the door re-drove them: the
header does say checked items are pruned, and **163 of 449** commits deleted
lines. **The canon and the history genuinely contradict each other. The
declaration binds today**, because §4.7 makes it a check a records door must run;
the history is past practice, not a rule.

## Cleared, so a later door need not re-derive them

- §4.7.6 "the capture" is **not** a ground: captures lag by design, because
  `scripts/land.sh` commits, pushes, then creates the PR, so a landing's capture
  is the stdout of the run that lands it. #136's own capture is likewise absent.
  The door recorded that it "nearly convicted on a normal lag."
- §4.7.2 was **unavailable**, not failed — no code-door sha report existed to
  compare against.
- `STATE.toml`:349's "18,000-plus lines" is still true at 19,834.
