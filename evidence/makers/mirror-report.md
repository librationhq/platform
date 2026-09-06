# MIRROR REPORT — `CLAUDE.md` and `AGENTS.md` merged into one canonical body

*Maker's report. Written incrementally while the work was done, 2026-09-05.
Authority: the founder's **ruling 4 of 2026-09-05**, in his words —*
*"Make CLAUDE.md and AGENTS.md identical or nearly identical and make a rule that
they remain identical - any change in one will be made in the other also unless
that edit talks about someone thing super harness specific. And I allow you to
edit AGENTS.md (you have my permission)."*

## 0 · THE SEAL, AND WHAT THIS PERMISSION IS NOT

`AGENTS.md` is one of the twelve paths in the **§22 sealed set** (`3_Engineering.md`
§22; re-tested and listed in `exchange/THE_HANDOFF.md` §2.1, where it is recorded at
8042 bytes — the size I measured today, unchanged). An agent does not edit a sealed
path. **Only the founder's written permission in ruling 4 admits this change**, in
exactly the shape ruling 6 of 2026-09-03 admitted one change to the sealed CI
workflow: one written permission, for one change, named in the commit that carries it.

**It is one change, for this purpose, and it is not a precedent.** It does not
generalise to any other sealed path, and it does not authorise a later edit of this
one. A future edit to `AGENTS.md` needs its own founder word — and note the
consequence the mirror rule creates: from this landing on, *every* mirrored edit to
`CLAUDE.md` is also an edit to a sealed file. That is a fork this report raises at
the end (§11).

**I did not apply anything in the repository.** Both files were written to
`/Users/deepankerseth/Work/libration-campaign/build/mirror/`. The repository tree was
clean when I started (`git status --short` empty, tip `b677677`) and I made no edit,
no stage and no commit in it. The coordinator lands them.

*(Sections below were filled in as the work proceeded.)*

---

## 1 · WHAT WAS WRITTEN, AND WHAT IT MEASURES

| file | lines | bytes | sha256 |
|---|---|---|---|
| `build/mirror/CLAUDE.md` | 236 | 13,039 | `e01b58d690cb370c42e12e8a293437806d475da2c689396ad405f0e127b19fa9` |
| `build/mirror/AGENTS.md` | 237 | 13,083 | `bce9e76512f7ae3099b97941f7f9c21108dcd3cf5f618bfa8cb6980c898e3c8b` |

Sources, as they stand at repo tip `b677677` with a clean tree:

| file | lines | bytes | sha256 |
|---|---|---|---|
| `CLAUDE.md` | 43 | 1,941 | `8703ba909e0373fcc924cec2637bb873397766d117ff24d27b3d041add41c8e9` |
| `AGENTS.md` | 139 | 8,042 | `5a26c9a122eb26f06cdb54405cf1348299b8047019f1a85f79049e417b0434ab` |

The 8,042 matches `THE_HANDOFF.md` §2.1's recorded size for the sealed entry, so the
file I merged is the sealed file, not a stale copy.

**Codex budget.** `AGENTS.md` at 13,083 bytes is **39.9%** of the 32,768-byte
`project_doc_max_bytes` default. It is the only `AGENTS.md` in the tree, so nothing
else shares the cap.

## 2 · THE CHECK, RUN

```
$ python3 -c "from mirror_check import verify_mirror; print(verify_mirror('<build>/mirror'))"
mirror_check.verify_mirror -> []   (the mirror holds)

$ python3 mirror_check.py            # the check's own falsification suite
mirror_check: 10 of 10 pass (1 clean pass, 8 falsifications, 1 missing file)

$ python3 -c "import session; print(session.harness_block_mirror(c, a))"
(True, 'the shared body is byte-identical and both fences are well formed (one start
 marker, one end marker, the guard line, differing labels, the block at the same
 offset)')
```

The second entry point matters: `mirror_check.py` is already folded verbatim into
`<campaign>/build/session.py` (its own header names the source) and wired into
`cmd_verify`, so the row the mirror rule promises is the row I ran.

**Fences are ASCII, as the spec requires** — all six lines checked
(`str.isascii()` true):
`## HARNESS BLOCK: CLAUDE CODE ONLY` · `*If you are not CLAUDE CODE, ignore this
block: it is not addressed to you.*` · `## END HARNESS BLOCK`, and the CODEX three.

## 3 · LINE-BY-LINE ACCOUNTING OF BOTH SOURCE FILES

Method: split each output at its harness block; classify every non-blank source line
as *verbatim in the shared body*, *verbatim in a harness block*, or *not verbatim*
(then account for each of those individually). Blank lines are counted, not listed.

### 3.1 `AGENTS.md` — 139 lines

**115 non-blank lines survive verbatim in the shared body. 14 blank. 10 not verbatim**,
each one below:

| source line | disposition |
|---|---|
| 1 `# AGENTS.md — the Codex-side door…` | **replaced** by the shared H1 `# THE DOOR TO THE LIBRATION AI PLATFORM REPO` (spec part 1: one title, naming the repository, not a harness). |
| 3–4a *"Claude-side instructions live in CLAUDE.md; this file is the foreign mind's door."* | **DROPPED — deliberate.** It asserts the two files are different doors with different content. Ruling 4 makes them one canonical body, so the sentence is false the moment the pair lands. Its function — telling a reader what the other file is — is served, better and correctly, by THE MIRROR RULE at the top of both halves. |
| 4b–6 *"When the founder or an agent says **"initiate"**, execute the INITIATE section below, fully — then STOP and await the founder's manual command before any further task."* | **survives**, re-wrapped and moved to sit immediately above `## INITIATE` (it names "the INITIATE section below", which stays true). No word changed. |
| 73 `   this file) is not yours to edit; …` | **repaired**, LAW 3's self-reference → `   AGENTS.md) is not yours to edit; …`. Nine bytes for nine bytes. §4 below. |
| 88 `## THE STANDING BUILD ORIENTATION (this file's evolved form…)` | **repaired** → ``(`AGENTS.md`'s evolved form…)``. Historically exact: the section evolved inside `AGENTS.md` under D-051's clause. |
| 116 `The standing mandate that lived in this file executed…` | **repaired** → ``lived in `AGENTS.md` ``. |
| 121 ``in this file's git history (`git log -p -- AGENTS.md`)`` | **repaired** → ``in `AGENTS.md`'s git history (`git log -p -- AGENTS.md`)`` — the exact wording the spec §6.2 asked for. |
| 127 `survive verbatim." They do, byte for byte, above.)*` | **extended.** D-051's quotation is left byte-identical (it is his record's words; altering a quotation to fix a mirror would be falsifying it). The referent is named *outside* the quotation marks: `They do, byte for byte, above. D-051 said "this file" of `AGENTS.md`; since 2026-09-05 both halves of the mirrored pair carry it.` |

Nothing else in `AGENTS.md` was touched. THE LAWS, INITIATE, the resume door, the
STANDING BUILD ORIENTATION body and the tail-first ledger note are byte-identical.

### 3.2 `CLAUDE.md` — 43 lines

**20 non-blank lines survive verbatim in the shared body** (3 from the constitution
paragraph, 17 of the gstack section). **10 blank. 13 not verbatim:**

| source line | disposition |
|---|---|
| 1 `# CLAUDE.md — the Claude-side door…` | **replaced** by the shared H1. |
| 5 ``exactly as `AGENTS.md` INITIATE step 1 does…`` | **repaired** → `exactly as INITIATE step 1 below does…`. INITIATE is now in the same file; a cross-file pointer would be wrong in both halves. |
| 6–7 ``…before editing. `AGENTS.md` / carries the repo's STANDING BUILD ORIENTATION and THE LAWS — read it on`` | **repaired** → `…before editing. THE STANDING / BUILD ORIENTATION and THE LAWS are below in this same file — read them on`. Line 8, `arrival regardless of which tool you are.`, survives verbatim. |
| 10–16 the D-074 role paragraph | **superseded and replaced** by `## WHICH ROLE YOU HOLD`, §5 below. Its closing sentence survives unchanged, byte for byte. |
| 18–19 the §8b lock-word sentence | **DROPPED — loudly disclosed.** §6 below. |

The gstack section (source lines 21–43) is carried whole and unchanged — **795 bytes,
byte-identical in both halves**, verified by comparison against the source.

## 4 · THE PROTECTED-FILE SET, BEFORE AND AFTER

The rewrite of LAW 3's *"this file"* is a wording repair, not a change of law. Proof —
the set parsed out of the parenthesis in each version:

```
BEFORE  README · GROUNDWORK · GROUNDWORK_VERIFICATION · ARCHITECTURE · DECISIONS ·
        FORKS · RESEARCH · CAMPAIGN_CONTRACT · fix_plan · 1_Vision · 3_Engineering ·
        CLAUDE.md · this file                                          (13 entries)

AFTER   README · GROUNDWORK · GROUNDWORK_VERIFICATION · ARCHITECTURE · DECISIONS ·
        FORKS · RESEARCH · CAMPAIGN_CONTRACT · fix_plan · 1_Vision · 3_Engineering ·
        CLAUDE.md · AGENTS.md                                          (13 entries)
```

Same count, same order, same members. The only difference is that the thirteenth
entry is now named rather than deictic — which is the whole point, because in a
mirrored pair *"this file"* silently means two different files and `mirror_check`
cannot see the difference, since the bytes are identical and only the meaning is not.

## 5 · THE LAWS SURVIVE BYTE FOR BYTE — the comparison, not the assertion

`AGENTS.md`'s evolution clause promises THE LAWS *"survive verbatim."* Measured:

```
LAWS section: source 31 lines / 1921 bytes; merged 31 lines / 1921 bytes

--- AGENTS.md (source)
+++ mirror (both halves)
@@ -17,3 +17,3 @@
    CAMPAIGN_CONTRACT, fix_plan, 1_Vision, 3_Engineering, CLAUDE.md — and
-   this file) is not yours to edit; sister repos are read-only. Write ONLY under `exchange/` (create it). Proof is
+   AGENTS.md) is not yours to edit; sister repos are read-only. Write ONLY under `exchange/` (create it). Proof is
    mechanical: post-session `git status` shows additions under

identical lines: 30/31   differing: 1
```

**Thirty of thirty-one lines are byte-identical.** The one differing line differs by
exactly one nine-character token, `this file` → `AGENTS.md`, so the section is the
same length to the byte: **1,921 bytes before, 1,921 after.** That is the single
repair the merge brief ordered, and §4 above shows it leaves the law's content
identical. LAWS 1, 2, 4, 5 and 6 are untouched at every byte.

**I do not claim more than that.** The clause says "verbatim"; one token in one law
is not verbatim, and calling it so would be the kind of assertion this campaign
refuses. It is a named, minimal, set-preserving repair, disclosed here, and it is the
smallest edit that removes the ambiguity — an alternative first draft of mine rewrote
two lines and reflowed the list, and I threw it away for this reason (see §10).

## 6 · COLLISION 1 — THE LOCK WORD. THE DROP, DISCLOSED

**The disclosure sentence, verbatim as it must be relayed:**

> **The sentence removed is `CLAUDE.md`'s closing line — *"Until the founder's §8b
> lock word is spoken, the next act on this repo is his — orient, verify, and stop."*
> It is not carried into the mirrored pair. It is refuted twice over: by decision
> **D-076**, in which the founder's authorizing words, in session on 2026-07-31, were
> **"locked — build it"**, and by the **102 pull requests merged into `main` since**.
> Restoring it is the founder's word, not a maker's.**

**I verified both refutations myself rather than taking the brief's numbers.**

*D-076.* Read in `DECISIONS.md` at its own record, `## D-076 · THE LOCK — the
founder's §8b word; Build Phase 1 opens — 2026-07-31`. Its own text: *"The founder's
authorizing words, in session, 2026-07-31, verbatim: **"locked — build it."**"* and
*"**Decision.** THE GROUNDWORK IS FOUNDER-LOCKED. Build Phase 1 — the walking
skeleton, GROUNDWORK §6 — is OPEN."* `AGENTS.md`'s account of it is exact, quotation
and all, so the shared body takes `AGENTS.md`'s sentence unchanged.

*The merged history.* **The brief said 101; the measurement says 102.** Definition
and split, counted 2026-09-05 by two oracles that agree on the same *set*, not merely
the same count (I compared the two sorted number lists; the symmetric difference is
empty):

| oracle | count |
|---|---|
| `gh pr list --state merged --limit 500` | **102** |
| first-parent commit subjects on `main` ending `(#N)` | **102** |
| closed unmerged (`gh pr list --state all`, grouped) | 16 |
| total pull-request numbers issued | 118 |

There are **zero** merge commits (`git log --merges main` → 0), so the repository
squash-merges and the two oracles are genuinely independent views of the same event.

**This is a deviation from `MIRROR_SPEC.md` §6.1, declared.** The spec calls this
collision a fork and says park it with a first and a second recommendation. The merge
brief instructed otherwise, on the ground that the lock word is a *recorded founder
decision* and not an open question, and I agree after checking: a fork is a live
disagreement between evidence and canon, and here the canon of record (D-076) and the
evidence (102 merged pull requests) point the same way, against a sentence written
before either existed. Parking it would leave both halves of the door telling a new
hand the build has not opened. **That said, I have not treated the drop as invisible:**
the merged body itself carries a merge-disclosure paragraph, immediately beneath the
STANDING BUILD ORIENTATION that supersedes it, naming the removed sentence in full,
the file it came from, and both refutations with the count's definition. That is LAW
6's own discipline — *"corrections are new text pointing back; never rewrite history"* —
applied to my own edit, so a future reader finds the removal rather than a silence.

## 7 · COLLISION 2 — "THIS FILE"

Handled in §3.1 and §4 above: five self-references rewritten to name a file
explicitly (`AGENTS.md` line 3, LAW 3, the ORIENTATION heading, the EXCHANGE mandate
location, the EXCHANGE history pointer), plus the D-051 quotation, whose words are
left byte-identical with the referent named outside the quotation marks. The
protected-file set is unchanged, member for member. The one self-reference I could
*not* remove without falsifying a record is the one inside D-051's quoted clause —
so I did not remove it; I annotated it.

## 8 · THE HARNESS BLOCKS — what each contains and why each line is harness-specific

The test I applied to every candidate line: **would this line be false, meaningless,
or actively misleading if the other harness read it?** Merely *convenient* is not
enough; ruling 4's words are "genuinely harness-specific", and every line kept out of
the shared body is a line one harness never sees.

### `CLAUDE.md` — `## HARNESS BLOCK: CLAUDE CODE ONLY`

| line | why it is genuinely harness-specific |
|---|---|
| **Claude Code reads `CLAUDE.md`, not `AGENTS.md`** — so this file is the only half of the pair in context; everything the other half says is here too. | A statement about which file *this tool* loads. False of Codex (which loads the other one) and of Copilot CLI (which loads both). |
| **Block-level HTML comments are stripped from a `CLAUDE.md` before injection** — never put a rule, a fence or a marker in one; it is why the fence above is a heading. | True *only* of Claude Code. It is also load-bearing for the mirror itself: it is the reason the fence is a markdown heading, and a future Claude Code hand who does not know it could replace the fence with a comment and make the block invisible to itself. |
| **The `SessionStart` hook `.claude/hooks/libration-initiate.sh` will demand the full Libration initiation** — a cold-arrival ritual; a campaign resume does `START_HERE.md` instead, verifying the pins anyway. | Verified present: `.claude/settings.json` wires `SessionStart` → `"$CLAUDE_PROJECT_DIR"/.claude/hooks/libration-initiate.sh`, and the script exists. No other harness runs it, and telling a Codex session to disregard a demand it will never receive is noise. |
| Your adapter is `session/harness/claude-code.md`. | A path to this tool's own adapter. |

### `AGENTS.md` — `## HARNESS BLOCK: CODEX ONLY`

| line | why it is genuinely harness-specific |
|---|---|
| **Codex reads `AGENTS.md` from the git root down, one file per directory, capped at 32 KiB, and never reads `CLAUDE.md`** — so this file is the only half in context; no document in the tree outranks it, only the user prompt does. | The loading model and the 32 KiB cap are Codex's. The last clause is the operationally important one — it is why a Codex hand cannot be pointed at a file to override this one. |
| **Do not type `/handoff`** — `~/.codex/prompts/handoff.md` still holds the retired EXCHANGE mandate. It is the founder's file; no agent overwrites it. | `/handoff` is a Codex custom-prompt file, verified present (`~/.codex/prompts/handoff.md`, 489 bytes). A Claude Code session has no such command and the warning would be a dead reference. |
| gstack's skills are mirrored under `~/.codex/skills/`, but whether a `codex exec` run loads them here is **unverified** — never depend on a skill. | The mirror directory and the `codex exec` question are Codex's alone. **The hedge is carried verbatim: unverified.** |
| Your adapter is `session/harness/codex.md`. | A path to this tool's own adapter. |

**Deliberately labelled `CODEX`, not "everyone who reads AGENTS.md."** Cursor,
Windsurf, Devin Desktop and Copilot CLI also read `AGENTS.md`; the guard line tells
them the block is not theirs, correctly, since its content is Codex-specific. They
reach their own adapter through the shared campaign door. Copilot CLI is the case
that makes the guard line non-optional: it reads **both** files and combines them, so
a Copilot session holds *two* harness blocks, neither addressed to it, and the guard
line is the only thing that says so.

### What I considered for a block and left shared

- **`.claude/hooks/check-gstack.sh`** (a `PreToolUse` hook on `Skill`). Claude
  Code-only, but it fires by itself and there is nothing an agent must do about it.
  Adding it would be noise in the one place noise is most expensive.
- **The gstack section** — the whole of it. See §9; this is my one substantive
  deviation from the spec.
- **The `~/Work/…` absolute paths** in INITIATE and the resume door. These are
  *machine*-specific, not *harness*-specific, and a block would not fix that. Left
  exactly as canon has them.

## 9 · DEVIATIONS FROM `MIRROR_SPEC.md`, EACH DECLARED

The spec's decisions are followed except in four places. None is silent.

**D1 — the gstack section stays entirely shared.** `MIRROR_SPEC.md` §5 moves the
gstack *skills* sentence (`/qa`, `/ship`, `/review`, `/investigate`, `/browse`, and
the `~/.claude/skills/gstack/` path) into the Claude Code block, calling it
*"meaningless in any other tool."* I kept the whole section shared, byte-identical in
both halves. Three reasons, in order of weight:

1. **The founder's own global instruction file forbids splitting it.**
   `~/.claude/CLAUDE.md` says, verbatim: *"If the repo also has an `AGENTS.md`
   mirrored with `CLAUDE.md`, mirror the gstack section into `AGENTS.md` in the same
   change to keep them byte-identical."* That is his standing convention for exactly
   this situation, and ruling 4 admits a block only for what is *genuinely*
   harness-specific. Where his global file and a sibling agent's spec collide, his
   word governs.
2. **The premise is not quite right.** `~/.claude/skills/gstack/` is gstack's
   **global install path**, not a Claude Code lookup path — his own global file
   invokes `~/.claude/skills/gstack/bin/gstack-team-init` as the way to add gstack to
   *any* repo. And gstack's skills are in fact mirrored for Codex (see the CODEX
   block). So the sentence is path-specific, not tool-meaningless.
3. **Splitting it creates a second place a future hand must remember to edit twice** —
   which is the precise failure mode the mirror rule exists to abolish. The section is
   795 bytes; the cost of carrying it in both halves is nothing.

**D2 — collision 1 is resolved, not parked.** Spec §6.1 says park it. §6 above gives
the reasoning, the verification, and the in-file disclosure. Declared, not silent.

**D3 — the CODEX block carries no skills count.** The spec's block text says *"45
gstack skills are mirrored under `~/.codex/skills/`."* Measured today: **45 entries**
under that directory, of which **42 are named `gstack*`** and three are not
(`capture-drive-version-history`, `codex-primary-runtime`, `ui-ux-pro-max`). So "45
gstack skills" is imprecise, and a bare count in a door file rots — `START_HERE.md`'s
own doctrine is that a door *"deliberately carries no counts."* I dropped the number
and kept the substance, including the hedge verbatim: **unverified**, never depend on
a skill.

**D4 — one bullet added to the Claude Code block** that the spec did not list: HTML
comments are stripped. Justified in §8: it is the reason the fence is a heading, and
it is the one fact whose absence could let a future Claude Code hand destroy the
fence without noticing.

## 10 · WHAT I COULD NOT DO, AND WHAT WAITS ON THE LANDING

**Could not verify.** Two documentation quotations in the spec and the adapters — the
Claude Code memory page on HTML-comment stripping, and the GitHub Copilot CLI page on
reading both files — are the sibling maker's first-hand fetches of 2026-09-05. I
carried them on that authority and **did not independently re-fetch them.** The
HTML-comment claim is load-bearing for the fence decision; if it is wrong, the fence
choice is merely harmless rather than necessary, so nothing here breaks either way.

**Could not run the instrument end to end.** The merged body promises
`python3 tools/session.py verify`. `tools/` does not exist in the repository yet, so I
could not run that command against a landed pair. I ran what exists: the check's
`verify_mirror` against the two written files, its own 10-case falsification suite,
and `session.harness_block_mirror` — the function that becomes the `verify` row — on
the two texts. All green (§2).

**Four forward references that only become true at the landing.** The pair names four
paths that are not in the repository today:

| named in the pair | where it lives now | status |
|---|---|---|
| `START_HERE.md` (plain pointer **and** the `@START_HERE.md` import) | `<campaign>/build/harness/START_HERE.md` | must land at repo root |
| `tools/session.py` | `<campaign>/build/session.py` | must land |
| `session/harness/claude-code.md`, `session/harness/codex.md` | `<campaign>/build/harness/` | must land |
| `evidence/` (via `START_HERE.md`) | outside version control | ruling 3's landing |

`exchange/THE_HANDOFF.md` **does** already exist in the repository and is tracked, so
that pointer is live today.

**This is the campaign's own named silent-failure shape and the coordinator must not
land the pair alone.** `THE_HANDOFF.md` §2.1: *"A protection rule that names a path
which does not exist protects nothing and fails silently, because nothing ever
matches it."* A `@START_HERE.md` import that resolves to nothing does not error — it
simply imports nothing, and every hand that arrives believes it has read the door.
**The pair, `START_HERE.md`, `tools/session.py` and `session/harness/` land together
or not at all.**

## 11 · ONE FORK THIS CREATES — for the founder, not for a maker

Ruling 4 admits **one** change to sealed `AGENTS.md`. But the rule it installs makes
every future mirrored edit to `CLAUDE.md` *also* an edit to a sealed file. Three ways
that can stand; it is his to choose, and until he does, the merged body states the
strict reading (*"a later edit to either half still needs his word"*).

- **First recommendation — amend §22's manifest to describe the pair.** Record that a
  change made to **both** halves in the same commit, with the mirror row green, is
  lawful for the accountable hand; a change to `AGENTS.md` **alone** remains sealed
  and needs his word. This keeps the seal's real purpose — nobody edits the Codex door
  behind his back — while letting the door stay current.
- **Second recommendation — leave it strict.** Every edit to either half is a founder
  word. Safest, and it will make the door go stale, which is the failure the campaign
  has already paid for once in the sentence dropped in §6.
- Third, and I do **not** recommend it: unseal `AGENTS.md`. It is sealed for a reason
  no longer visible in the file itself, and removing a seal to make an agent's life
  easier is the wrong direction of travel.

## 12 · THE ACCOUNTING — what I got wrong and corrected

1. **I took the brief's "101 merged pull requests" as a premise.** It is **102**, by
   two oracles that agree on the same set (§6). The brief told me to verify rather
   than take its number, and it was right to. Corrected before the number entered a
   file.
2. **My first LAW 3 repair was too big.** It read *"3_Engineering — and both halves of
   this mirrored pair, CLAUDE.md and AGENTS.md"*, which rewrote two lines and reflowed
   the list. THE LAWS must survive verbatim; a repair that inflates the diff to make
   itself read nicely is a repair that costs the thing it was protecting. Replaced
   with `this file)` → `AGENTS.md)` — one line, nine bytes for nine, section length
   unchanged at 1,921 bytes.
3. **My first draft said ruling 5 supersedes "the matching clause in THE LAWS'
   original Codex-side framing."** Vague, and not what the record says. Corrected to
   name it exactly, as the brief and ruling 5 do: *"supersedes the foreign-lineage
   test in both D-074 and LAW 3 below."*
4. **I carried the spec's "45 gstack skills" into a draft of the CODEX block before
   measuring it.** The split is 42 `gstack*` and 3 others out of 45 entries. A number
   I did not measure is a claim, not a fact; I measured, then dropped the count (D3).
5. **My first build left a double blank line after `## END HARNESS BLOCK`.** Caught on
   read-back of the whole output, not by the check — `mirror_check` compares the two
   halves to each other and a symmetric blemish passes it clean. A green check is not
   a read.
6. **My first slice anchor for the STANDING BUILD ORIENTATION assumed leading
   whitespace** that the source line does not have. The build script failed loudly at
   that line rather than mis-slicing quietly, because every fragment is cut on exact
   *line content*, never on a line number. Worth recording as the reason it is built
   that way: the same script re-run against the sources reproduces both files exactly.

## 13 · THE PERMISSION, RESTATED

This merge edits `AGENTS.md`, a **§22 sealed path**, on the founder's written
permission in **ruling 4 of 2026-09-05** — *"And I allow you to edit AGENTS.md (you
have my permission)."* One written permission, for one change, in the same shape as
ruling 6 of 2026-09-03. **It is not a precedent.** It does not generalise to any other
sealed path, and it does not authorise the next edit to this one. The commit that
lands it must name his permission, and §11's fork is open until he rules on it.

*Written by the maker. Not doored. Nothing checks itself: this report is a claim
until a checker who made none of it verifies the numbers, the diff and the two
files against the sources.*

---

## APPENDIX · THE STRONGEST SINGLE PIECE OF EVIDENCE

A plain unified diff of the two written files, at zero context, produces **exactly
one hunk** — the harness block, lines 14–28 against 14–29. There is no second
difference anywhere in 236/237 lines. That is what "one canonical body plus one
marked block each" means, shown rather than asserted.

The pair was generated by `/tmp/build_mirror.py`, which slices both sources on exact
**line content** (never a line number), refuses to consume a source line twice, and
prints the consumption tally that §3 is built from. Re-running it reproduces both
sha256 values exactly. `/tmp` is volatile — the two files in `build/mirror/` are the
artifact; the script is a convenience for a checker who wants to re-derive them.
