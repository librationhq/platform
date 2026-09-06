# THE HANDOFF REVISION — maker's report

*Maker: Claude Opus 5 (1M context), 2026-09-05. Written as the work proceeded,
not assembled afterward. Every claim below was driven; where I could not drive
one I say so.*

**Target file:** `/Users/deepankerseth/Work/libration-campaign/build/arch/exchange/THE_HANDOFF.md`
**Source:** `git show HEAD:exchange/THE_HANDOFF.md` at
`/Users/deepankerseth/Work/Libration AI Platform`, HEAD `b677677aee8512c658a3d8ad9d72a66093ab351d`
(the tracked file is 1,636 lines; the evidence landing is staged in the index at
that HEAD and is not yet committed).

## STATUS — COMPLETE

- [x] Read the rulings, the source file whole, and the staged architecture
- [x] Write the revision
- [x] Verify cross-references and paths
- [x] Prove §2/§4/§5/§8 unchanged

---

## PHASE 1 — READING

Source read in five passes (lines 1–220, 220–470, 470–740, 740–1000, 1000–1260,
1260–1500, 1500–1636). Rulings read at
`/Users/deepankerseth/Work/libration-campaign/build/RULINGS_2026-09-05.md`.

## PHASE 2 — THE §3.13 VERIFICATION (task 7), driven myself

**The law is true; the attribution is stale. Both halves driven.**

1. **The 3.12 pin is real and still there.** `.github/workflows/ai-code-gates.yml`
   carries `python-version: "3.12"`. The local interpreter on this machine answers
   `python3 -V` → `Python 3.14.3`. So a local green is still not a CI green, and
   §3.13's law stands unchanged.
2. **`scripts/land.sh`'s operator banner already says the opposite of what §3.13
   attributes to it.** Its PR-opened block reads, verbatim:
   *"The gate above was the first witness; CI on the pull request is the second, and
   IT IS NOT THE SAME ORACLE. This gate ran $(python3 -V 2>&1); `ai-code-gates.yml`
   pins python-version 3.12, and a stdlib that moves between them — `unicodedata`'s
   table did, on 2026-08-30 — reds there and is silent here. A green gate is a
   NECESSARY witness, not a sufficient one."*
3. **The phrase survives only in a header comment no operator reads**, and it is a
   different argument — about why the control does not merge, not about interpreters:
   *"And CI is a SECOND WITNESS OF THE SAME ORACLE the gate above already ran. It adds
   a machine, not a mind."*
4. **A door cured the operator sentence.**
   `evals/records/door-the-unicode-pin-cure-2026-08-30.md` exists (31,642 bytes) and
   its item ⑦ says the edit *"touches **only** the false sentence: 'and it is the same
   oracle' becomes 'and IT IS NOT THE SAME ORACLE', with the necessary/sufficient
   distinction added."*

**Verdict: keep the law, fix the attribution.** Written up in §3.13 of the revision.

## PHASE 3 — EVERYTHING DRIVEN, before a word was written

Every number below was measured on 2026-09-05 against
`/Users/deepankerseth/Work/Libration AI Platform` at HEAD `b677677`, with the
evidence landing staged in the index (163 files under `evidence/`, added, not yet
committed). Commands are named beside each.

### The §2 counts — ALL CORRECT TODAY, one goes stale in this landing

| §2 claim | driven | verdict |
|---|---|---|
| twelve sealed paths all exist | `test -e` on each | **all twelve exist** |
| their byte sizes | `wc -c` on each | **eleven match exactly**; see AGENTS.md below |
| the two phantoms stay absent | `test -e` | **both absent** |
| `sheets/` — 33 files | `ls sheets \| wc -l` → 33 (names not printed) | correct |
| `exchange/founder-lane/` — 4 files | `ls … \| wc -l` → 4 (names not printed) | correct |
| 123 migrations, next 0124 | `ls db/migrations \| wc -l` → 123; tail is `0123_…` | correct |
| `packages/spine/migrations` does not exist | `test -e` | correct, still absent |
| next free worker id 266 | `grep -rho 'SPINE_TEST_WORKER…' evidence/briefs/` → max 265 | correct |

**`AGENTS.md` = 8,042 bytes today, and ruling 4 rewrites it in this landing** (the
staged `arch/AGENTS.md` is 13,083 bytes, and the landed file may differ again). That
cell is right now and wrong the moment the landing commits, and `session.py verify`
asserts existence, not size — so nothing would catch it. Fixed; see the §2 fix list.

### The §4 counts

| §4 claim | driven | verdict |
|---|---|---|
| repo is `librationhq/platform` | `git remote -v` | correct |
| six killed gates, enumerated | six named captures, all present, none with a `RESULT:` line | **correct, and the split sums: 6 = 6** |
| kills are 409–411 lines | 409, 410, 410, 411, 411, 411 | correct |
| the last line is the web build's `✓ built in …ms` | `tail -1` on all six | correct (100ms, 98ms, 100ms, 185ms, 97ms, 100ms) |
| "thirty-nine gate captures this campaign still holds" | 43 files named `land-capture-*` | **STALE — now 43** |
| "thirty-one green captures" | 35 carry `RESULT: GREEN` | **STALE — now 35** |
| "captures of successful runs are 458–468 lines" | 34 of the 35 fall in 458–468; **`land-capture-letter-records-2.txt` is 523** | **STALE — the range is already broken** |
| the counter is `exchange/check_handoff.py` | that file is deleted in this landing | **STALE instrument** |

**The full split, and it sums:** 43 files named `land-capture-*` = 1 TRUNCATED
snapshot (excluded by name) + 35 `RESULT: GREEN` + 1 `RESULT: RED`
(`land-capture-letter-records.txt`, the Docker-daemon RED §4.4b is written about) + 6
with no `RESULT:` line, which are exactly the six recorded kills. 1 + 35 + 1 + 6 = 43.

### The §3.13 attribution — see PHASE 2. Law true, attribution stale, both driven.

### The two doctrine incidents — driven from the door's own text

Door: `/Users/deepankerseth/Work/libration-campaign/doors/banner-door-evidence.md`,
the banner door of the evidence landing, opened 2026-09-05, seven refusals, ten
refutations, `DOOR CLOSED` on the seventh pass.

**Law A — the oracle.** The door's own words: *"the principle is **prefer the
quantity that has an oracle**, not never quote a total."* Its refutation ⑦ was a
gzip byte total that *"re-stales on every cure — it has already drifted twice in
this door (737,147 → 738,462 → 738,560)."* Beside it, driven by me: the boot
package's own checker read `62 of 66 claims hold; 4 FAILED. (exit 1)` **in the
commit that created it** (recorded verbatim in `records-door-116.md`); PR #116
merged anyway, PR **#117 was CLOSED unmerged** (`gh pr view 117` → `CLOSED`,
`mergedAt=null`) when its records door found a table value left at the previous pin
beside a new paragraph asserting every count was measured at the new one; PR #118
merged the third attempt. Three landings for one section's counts.

**Law B — read back the announcing sentence.** The door's own generalisation,
verbatim: *"when a figure's population changes, the sentence that **announces** the
population is a second site that must change with it. Both misses had that shape —
`landings/README.md` where the code comment was cured and the prose above it was
not, and here where the figure was cured and the announcement above it was not. The
operative text gets fixed; the text that introduces it does not."*

**CORRECTION TO MY OWN BRIEF, and I am carrying the door's split rather than the
brief's.** My brief said *"four findings in one door had the shape where the
operative text was cured and the sentence introducing it was not."* The door's own
text says **two** had that shape (`landings/README.md` and refutation ⑨), and
separately that *"Four of the ten were one family: a number true of one population
stated as true of another."* Two different splits. Writing "four" for the
announcing shape would be the §3.5 relay error this campaign has lost three
landings to, so the doctrine entry carries **two of that shape, inside a family of
four**, with the door's words for both. The `landings/README.md` miss was *"Reported
cured twice"* — the brief's phrase, and the door's.

---

# THE DELIVERABLE

| | |
|---|---|
| path | `/Users/deepankerseth/Work/libration-campaign/build/arch/exchange/THE_HANDOFF.md` |
| lines | **1,951** (`wc -l`) |
| bytes | **104,431** (`wc -c`) |
| sha256 | **`343db5e3f7c5b247080da218cac08ed0233b0f392c12603839180eef83904cc7`** |
| source | `git show HEAD:exchange/THE_HANDOFF.md` — 1,636 lines, 87,830 bytes, sha256 `6a7d5f49220b76d628df2934b54895540c915f230e4910debe3414bba002f6c2` |

**The repository was not touched.** `HEAD` is still
`b677677aee8512c658a3d8ad9d72a66093ab351d` on `main`; `git diff --name-only` is empty
(tree ≡ index); the index holds the same 164 staged paths of the evidence landing that
were there when I arrived; 0 untracked. I wrote exactly two files, both under
`build/`.

---

## SECTION BY SECTION

### Header and table of contents — REWRITTEN
Was: *"for the incoming hand (Codex, `gpt-5.6-sol`, max reasoning) … not a Codex
artifact."* Now: written for whoever holds it next, in whatever tool, with the
one-way framing named as retired by the rulings of 2026-09-05. **Added the sentence
that reorients the whole package: "It is not the door."** `START_HERE.md` is the
door; this is what the door points at. TOC rows for §1, §6, §10 and §11 rewritten to
match their new headings.

### §0 — REWRITTEN AT 0.1, POINTERS UPDATED AT 0.3, REST KEPT (task 5)
- **0.1** no longer opens on the `AGENTS.md`/`CLAUDE.md` collision and a charter in
  the boot command. It opens on **ruling 5 quoted from its own heading**, states that
  the rule keys on his live command and not on lineage, and says in as many words
  that ruling 5 **removes the need for a per-harness charter** — a charter may still
  travel in a boot prompt and does no harm, but the rule does not depend on one.
- **How a session tells which case it is in** is now a three-bullet test on *who wrote
  the instruction in front of you*, with the sentence a delegating orchestrator most
  needs: **"A sub-agent of an accountable hand is not an accountable hand."**
  D-074's closing sentence is carried unchanged.
- **Ruling 4 folded in:** the two law files are one mirrored body, so whichever your
  harness loaded, you hold the same law.
- **The INITIATE trap generalised:** every harness has a cold-arrival ritual —
  `AGENTS.md`'s INITIATE, this repo's Claude Code `SessionStart` hook — and you are
  resuming. Points at the adapter's section 5.
- **0.2, 0.4 kept.** 0.2's "cost this campaign four landings" reworded to *"have cost
  this campaign landings — §3.3 names them, all four"*, so the count now stands beside
  the enumeration that makes it checkable. **0.3** repointed (§6's new job).

### §1 — REWRITTEN (task 1). Every count deleted.
The table, the pinned commit and the whole docket are gone. What replaced them:
- **Preamble** naming the defect by its cost — *"It took pull requests #116, #117 and
  #118 to get one section's counts to agree with their own commit, and #117 was closed
  unmerged for it"* — and the rule: **the repository is the oracle and this document
  is not.**
- **1.1 Run the instrument** — the command, the five subcommands, the exit codes, and
  a bullet per block of `status`'s output telling you how to read it, including the
  line that matters most: **`UNKNOWN` is never zero.**
- **1.2 What is in flight** — kept as prose, and it is now *about* the thing no
  instrument can answer: `git status` measures a landing's symptoms, not a hand's
  intent. Three readings of a declared-vs-measured disagreement, the instruction to
  update the row in the same edit that dispatches a maker, and the standing law
  (§5.8) that the campaign crosses a boundary on a clean tree.
- **1.2b** kept as a number, repurposed from "this document's own landing" to the
  durable warning: a copy outside the repository may be a pre-landing draft.
- **1.3 The crucible** — **kept, because the stamp's meaning is exactly what no
  instrument prints**: the placeholder tip, `--verify`'s correct refusal, and the
  consequence that after a stamp any edit to a bound file forces a re-freeze. Counts
  stripped ("doored through six rounds" → "doored round after round (§3.1)").
- **1.4 The docket** — the list itself is now a pointer at `session/STATE.toml` and
  `session.py docket`. **What stayed is the reasoning**, which is the part a fresh
  hand breaks: the order is his and re-sequencing it is a disclosure not a decision
  (§5.1); a prose sweep of the shape of the work (stamp → code arcs → instruments →
  corpora and batteries → what waits on his hand → the crucible pass last); and a
  one-line reason for each ordering constraint. Plus a paragraph telling the reader
  the state file also carries **the ambiguities**, which are forks for him.
- **1.5 What waits on him** — a pointer at the `[[founder_open]]` block plus the named
  list, **with every count turned into a name**: "the honesty forks (F-H…)", "the
  corpus forks (F-C4-…)", "the held-out `needs_his_ruling` cases", "the forks from D1
  (ruling 26, items 1 and 2)".

### §2 — UNTOUCHED EXCEPT THREE FIXES (listed separately below)

### §3 — 3.13 REWRITTEN, TWO LAWS ADDED, CATCH-ALL RENUMBERED (tasks 6 and 7)
3.1–3.12 byte-identical. **3.13** rewritten (below). **3.14** and **3.15** are the two
new laws (below). The catch-all *"Everything else, with its incident, in one line
each"* moved from 3.14 to **3.16**, unchanged in content, so that it stays last —
nothing referenced §3.14, so no cross-reference broke.

### §4 — UNTOUCHED EXCEPT SIX FIXES (listed separately below)

### §5 — BYTE-IDENTICAL. `diff` returns nothing.

### §6 — REWRITTEN HARNESS-NEUTRAL (task 3)
- Retitled *"what is true in every harness, and where the detail lives"*, opening on
  **"There is no home harness."**
- **The Claude-vs-Codex capability table is gone.** In its place: a pointer at the
  eight adapters and their identical five-section shape, and the survey's own caveat
  that **only two harnesses were locally verifiable** here.
- **6.1** now covers what each surveyed harness loads, and carries **defect
  correction 1 of the two the survey names**: *"a handoff document at the repo root
  cannot outrank `AGENTS.md`"* is **true of Codex and does not generalise** — Claude
  Code has `--append-system-prompt-file`, Aider `--read`, Copilot CLI an `@path`
  include *"immediately"*.
- **6.2** is the two universal laws, each with the correction that produced it:
  **sub-agents return a summary in every harness surveyed**, so "write your full
  report to a named file and return only the path" is a **universal law and not a
  Codex workaround**; and **no harness surveyed gives a sub-agent a blocking
  question**, so the escalation queue is the mechanism everywhere. **Both of the
  survey's hedges are carried verbatim** — the "one first-party document against
  another, not an experiment I ran" hedge, and the "seen only as a search-result
  title; I did not open the issue" hedge.
- **6.3** generalises memory, the loop and the posture; keeps ruling 2 with its
  wording caveat and its EXTREMELY DANGEROUS quotation, and keeps the "what that
  makes you" paragraph. **The one inference I drew is marked as an inference** — that
  the posture question only arises for a session he is driving, since an unattended
  one is report-only — and it explicitly says whether his ruling reaches another
  harness's switch is a question for him.
- **6.4** pacing, generalised. **6.5** the two live defects, kept intact (four
  inbound references depended on this number existing), plus a closing pointer to the
  reader's own adapter traps.

### §7 — REWRITTEN (task 8)
The scratchpad warning is kept and **promoted to the opening**, generalised from one
harness's path to "the harness-provided temporary directory", with this machine's path
as the example, and closing *"Every location below exists because of that sentence."*
The three locations are now: **(1) the repository, which as of ruling 3 holds the
evidence too**; **(2) `~/Work/libration-campaign`, this machine's working scratch and
now optional — "its absence is never a failure"**; **(3) a harness's own project
archive — "no longer a dependency at all, and that is a deliberate change"**, with the
general rule that a path inside a harness's configuration directory is invisible to
every other harness and every other machine. 7.2's table repointed at `evidence/`,
`session/`, `tools/` and the three rulings files. 7.3 kept.

### §8 — BYTE-IDENTICAL. `diff` returns nothing.

### §9 — REPOINTED (task 2)
Opens by naming `START_HERE.md` as the door you should already have come through. 9.1
kept, with the note that `status` prints both pins pasted. **9.2** is now
`session.py status` with the raw commands beneath it. **9.2b** says plainly that
**`exchange/check_handoff.py` is deleted in this landing and `session.py verify`
supersedes it**, and — this is the part that matters — says *what changed besides the
filename*: the old checker asserted pinned counts and went red inside its own commit;
`verify` asserts invariants only, in five named families, and **with nothing asserting
a count there is no pin**. 9.3's reading order now starts at the door and includes the
adapter and the state file. 9.4's RESUMED block is now "paste the instrument's block"
plus the four lines it cannot know, with the role stated as accountable-hand *or*
report-only **and the reason**. 9.5 generalised to the adapters.

### §10 — REWRITTEN AS THE PAUSE-AND-RESUME PROTOCOL (task 4)
*"There is no privileged direction."* 10.1 the rule (clean tree). 10.2 `session.py
pause`, what it writes, and **that it refuses a clean pause over a dirty tree, an open
PR, or an `UNKNOWN`** — with `--in-flight` as the way through. 10.3 `session.py
resume`, and the rule for reading the log against the measurement: **when they
disagree, `status` is right, and the disagreement is the first thing to report.**
**10.4 states both false claims and refutes them** with the evidence and hedges from
§6.2. 10.5 what does not change in any direction, keeping the two standing rules
(name the model; write the next action down).

### §11 — SUBORDINATED (task 9)
Opens: **"There is one command per harness, and it lives in that harness's adapter."**
The Codex command is kept, explicitly as *"the worked example, because it is the one
the founder ruled on"*, with the `$(cat …)` explanation now cross-referenced to §6.1's
finding that the constraint it works around **does not generalise**. The autonomy
ruling is kept whole, wording caveat included. The drift sentences are kept, with two
edits: the first now cites **ruling 5 and his presence** instead of a charter, and the
fourth gains *"and prefer the quantity that has an oracle"* from the new §3.14.

---

## THE FIXES INSIDE §2 AND §4, LISTED SEPARATELY AS CHARGED

**Proof that nothing else in those sections moved** — `diff` of each section against
`git show HEAD:exchange/THE_HANDOFF.md`, restricted to the section's own line range:

```
§5  (source 954-1120  vs new 1078-1244)   -> diff exits 0, IDENTICAL, zero lines
§8  (source 1335-1475 vs new 1533-1673)   -> diff exits 0, IDENTICAL, zero lines
§2  (source 375-479   vs new 376-484)     -> 3 hunks, 8 changed lines, all below
§4  (source 650-953   vs new 763-1077)    -> 6 hunks, 51 changed lines, all below
```

### §2 — three fixes

**§2-①  `AGENTS.md`'s byte cell — a count this landing makes wrong.**
`| `AGENTS.md` | 8042 |` → `| `AGENTS.md` | *measure it* — ruling 4 of 2026-09-05
rewrites this file in this landing |`. Driven: `wc -c` says 8,042 today, which is
right; the staged mirrored `arch/AGENTS.md` is 13,083 bytes and the landed file may
differ again. **`session.py verify` asserts that each sealed path exists and never its
size, so a stale number in that cell has no oracle and nothing would catch it.** I did
not substitute a new number, because I cannot drive the value the file will have after
the landing.

**§2-②  one added sentence beneath the sealed table**, saying the byte sizes were
driven with `wc -c` on 2026-09-05 and are a fingerprint rather than a claim, that
`verify` checks existence and not size, and to re-measure before relying on one. This
is three lines of prose added to §2 and is the one place I went past a pure
substitution; it is here because a cell reading *"measure it"* with no reason beside
it is worse than the number was. **Declared as a deviation.**

**§2-③  the worker-id ledger path.** `libration-campaign/NEXT_FREE.md` →
`evidence/NEXT_FREE.md` (ruling 3). The file is staged at that path.

*Driven and left alone in §2 because each is correct:* twelve sealed paths all exist;
the other eleven byte sizes match `wc -c` exactly; both phantoms still absent; 33
files in `sheets/`; 4 in `exchange/founder-lane/`; 123 migrations with `0123_…` last,
so next is `0124`; `packages/spine/migrations` still does not exist; worker ids spent
257/259/260/263/264/265 so **266 is still the next free one** (`grep -rho
'SPINE_TEST_WORKER…' evidence/briefs/` → max 265).

### §4 — six fixes

**§4-①  §4.2's two window-script examples** (ruling 3):
`/Users/deepankerseth/Work/libration-campaign/free-tree-window-letter-records.sh` →
`evidence/briefs/free-tree-window-letter-records.sh`, and
`libration-campaign/briefs/free-tree-window-freeze-remainder.sh` →
`evidence/briefs/free-tree-window-freeze-remainder.sh`. Both staged at those paths.
**"with seven more beside it" replaced with "with the rest of this campaign's window
scripts beside it in that directory"** — I could not drive the claim that exactly
seven others are of the *code* shape (13 `free-tree-window-*.sh` files are staged, and
telling code-shape from records-shape needs reading each one), so I removed a count I
could not verify rather than assert or guess it.

**§4-②  §4.3's capture length range.** `458–468 lines … thirty-one green captures …
`libration-campaign/captures/`` → the three invariants kept verbatim, the length claim
replaced with a one-line command that derives it. **Driven, and both numbers were
already stale:** 35 captures now read `RESULT: GREEN`, not thirty-one; and 34 of the
35 fall in 458–468 while `land-capture-letter-records-2.txt` is **523** — that landing
carried far more paths. The population grows with every landing and nothing asserts
it, which is §3.14 exactly.

**§4-③  §4.4's kill population and its instrument.** *"six times across the
thirty-nine gate captures this campaign still holds — the population
`check_handoff.py` counts"* → *"six times … the six are enumerated below, and
`session.py verify` asserts each one **by name** rather than as a total"*. **"Six" is
kept and is still right** — six named captures, all present, none carrying a `RESULT:`
line, and the table beneath enumerates exactly six, so the split sums. "Thirty-nine"
is now 43 and rising; `check_handoff.py` is deleted. `session.py`'s `KNOWN_KILLS`
asserts the same six by name and its own docstring gives the same reason.

**§4-④  §4.10's ledger path.** `libration-campaign/NEXT_FREE.md` →
`evidence/NEXT_FREE.md`. `266` kept — driven, and it carries a ledger and a
re-derivation command, and `session.py status` prints the derived value with a DRIFT
line if the stored one disagrees.

**§4-⑤ and §4-⑥ — BEYOND PATHS AND COUNTS. DECLARED AS A DEVIATION FROM THE BRIEF.**
Two sentences in §4.10 assert that summaries-not-raw-output is a Codex peculiarity:
*"the single most important line in any brief **under Codex**, where the parent
receives summaries rather than raw output"*, and *"**Under Codex** every brief
additionally needs three things a Claude-era brief did not"*. **§6.2 of this same
document now refutes both**, on Claude Code's own documentation. Leaving them would
have shipped a document contradicting itself between §4 and §6 — which is precisely
the defect §3.15 is about, in the file that carries §3.15. I made the **minimum**
change that removes the falsehood: "under Codex" → "in **every** harness surveyed
(§6.2)", and the second opener → *"Three more that every brief needs, in every harness
— an earlier version of this paragraph read them as one tool's peculiarity and §6.2
shows they are not."* **The three requirements and all three incidents behind them are
unchanged, word for word.** If the parent judges this out of scope, reverting is two
string replacements and the sections' §6.2 cross-references would then need removing
too.

*Considered and deliberately left in §4:* **§4.9's attribution** — *"Codex runs carry
Codex's own attribution; keep the shape, change the name"* — reads Codex-flavoured but
is not false, and its instruction already generalises. Untouched.

---

## COUNTS: REMOVED, AND KEPT WITH WHY

### Removed (every one, by where it was)
- **§1.1's whole table:** the pinned commit `c1e30c2`; working tree `clean`; open pull
  requests `0`; tracked files `692`; merged pull requests `101`; closed unmerged `16`;
  migrations `123` / next `0124`; `fix_plan.md` `18,956` lines; `30` banners under
  `## Now` and `42` in the file; adjudication records `121` entries / `120` files + 1
  directory / `125` recursing; `CASES_ON_DISK = 179`. Also the two paragraphs
  explaining which rows had instruments and the banner-count anecdote — both now
  belong to §3.14 and §3.3.
- **§1.2's landing narrative:** `thirty-four paths`; doored `three times`, `five`
  blocking items, `nine` items; `38 cases (26 + 9 + 3)`; `844 lines`; sha256
  `b2a3a88638617a10…`; `six attempts, five of them refused`.
- **§1.2b:** `71 of 71`.
- **§1.3:** `six rounds`.
- **§1.4 (the docket, moved wholesale):** `forty-five drafted briefs`; `eight window
  scripts of the code shape`; worker ids `264 and 265` (still in §2.4 and §4.10, where
  they are driven and carry a re-derivation command); migration `0124`; `97` drafted
  cases and the split `97 = 14 + 2 + 81`; `eleven` vocabulary gaps; `six`
  person-danger classes; `$6`, `$100 a month`, `$67`, `$4`.
- **§1.5:** `Two forks from D1`; `F-H2 through F-H11`; `F-C4-2 through F-C4-12`; `the
  14 held-out cases`.
- **§6.1/§6.2 (rewritten):** `AGENTS.md` `8042 bytes`; `~/.codex/AGENTS.md` `0 bytes`;
  the seven-row Claude-vs-Codex capability table; `45 gstack skills`; Codex's `5-hour`
  and weekly limits.
- **§7.1:** the archive's `126 entries, 217 MB`. **§7.2:** `FORKS.md (0 open · 11
  ruled)`.
- **§9.2b:** `71 of 71`; `55 of 55`; `seven of §1.1's ten counts`; `ten
  working-directory path rows and six kill rows, sixteen in all`; the `266` fallback;
  the pin `c1e30c2`.
- **§2 and §4:** the four named above (`AGENTS.md`'s bytes, "seven more beside it",
  "458–468 / thirty-one green", "thirty-nine gate captures").

### Kept, and why each one has an oracle or a closed population
| count | where | why it survives |
|---|---|---|
| "four landings" for headline-count defects | §0.2, §3.3, §8 | closed historical population, **enumerated by PR number in §3.3** (#96, #105, #106, #112) |
| twelve sealed paths + eleven byte sizes | §2.1 | driven today with `test -e` and `wc -c`; `verify` asserts existence; §2 is not mine to restyle. The twelfth was fixed |
| 33 `sheets/`, 4 `exchange/founder-lane/` | §2.2 | driven with `ls \| wc -l`, printing no names |
| 123 migrations, next `0124` | §2.3 | **immutable population** — `ls db/migrations/ \| tail -1` is exact and can never go stale |
| worker ids 257/259/260/263/264/265, next 266 | §2.4, §4.10 | driven; ledger + re-derivation command + `status` prints the derived value and flags DRIFT |
| six killed gates; 409–411 lines; 28–31 seconds | §4.4 | driven (409, 410, 410, 411, 411, 411; all six end on the web build's `✓ built in …ms`); **asserted by name** in `session.py` |
| nine CI check runs | §4.5 | enumerated by name in the same block; §4 not mine |
| 32 KiB `project_doc_max_bytes` | §6.1 | a documented constant of the tool, not a total over a population |
| four sub-agents killed, one records door | §6.4, §8 | closed historical event |
| Python 3.14.3 vs the 3.12 pin | §3.13 | driven today (`python3 -V`, and the pin in the workflow); and `land.sh` prints its own interpreter at run time rather than asserting one |
| `737,147 → 738,462 → 738,560`; `62 of 66 claims hold; 4 FAILED` | §3.14 | **verbatim quotations from the door's own report**, presented as quotations |
| PRs #116, #117, #118 | §1, §3.14 | identifiers, driven with `gh pr view`: MERGED / CLOSED / MERGED |

---

## PATHS THAT ONLY RESOLVE AFTER THE LANDING

Every path named in the file was extracted and tested against both the working tree
and the staged index. These are the ones that do not resolve today:

| path | where it comes from |
|---|---|
| `START_HERE.md` | the staged architecture (`build/arch/START_HERE.md`) |
| `session/STATE.toml` | the staged architecture |
| `session/HANDOFF_LOG.md` | the staged architecture (`session.py pause` also creates it) |
| `session/harness/` and `session/harness/<yours>.md`, `session/harness/codex.md` | the staged architecture, eight adapters |
| `tools/session.py` | the staged architecture |
| `exchange/RULINGS_2026-09-05.md` | the staged architecture — **not in the repository index; it lands with this change** |
| every `evidence/…` path | **staged in the index** (164 paths), committed by this landing |
| `exchange/check_handoff.py` | **exists today and is deleted by this landing** — named in §9.2b precisely as gone |
| `evidence/doors/banner-door-evidence.md` | **NEITHER — see the finding below** |

**Deliberately absent and verified absent:** `crucible/check_pins.py`,
`packages/spine/prompts.py` (§2.1's two phantoms), `packages/spine/migrations` (§2.3).

---

## THE TWO DOCTRINE ENTRIES, AS THEY ARE WRITTEN

### §3.14 Prefer the quantity that has an oracle

> *Cost: a banner refused seven times in one night, and three landings spent getting
> one section's counts to agree with their own commit.*
>
> A count guarded by an `assert`, or pinned by a manifest and proved by `shasum -c`,
> is a fact something can check. **A total over a mutable population is a fact that
> was true once.** The second kind re-stales every time you cure anything — including
> the cure you are writing at that moment.
>
> The banner door of the evidence landing put it in its own words: *"the principle is
> **prefer the quantity that has an oracle**, not **never quote a total**."* Its
> refutation ⑦ was a gzip byte total over a directory the landing was still editing:
> *"it re-stales on every cure — it has already drifted twice in this door (737,147 →
> 738,462 → 738,560)."* Beside it in the same landing sat a count that held, and held
> for a reason worth copying: the window script **asserted** the file count before it
> copied anything, so a drift became a refusal instead of a lie.
>
> The same defect one layer up, in this document. **§1 used to carry hand-written
> counts and an instrument asserted them.** The instrument went red **inside the
> commit that created it** — `62 of 66 claims hold; 4 FAILED. (exit 1)`, in the
> records door's own pasted capture — and the landing that cured *that* was itself
> refused and closed unmerged, for leaving one table value at the previous pin while a
> new paragraph beside it asserted that every count was measured at the new one. A
> third landing was needed to make one section agree with its own commit. **That is
> why §1 now carries no count and the instrument asserts none:** `session.py verify`
> asserts invariants — things that must hold of any healthy tree at any commit — and
> `session.py status` prints measurements, each carrying the command that produced it.
>
> **The rule.** Before you write a number, ask what would catch it if it were wrong.
> If the answer is *nothing*, either give it an oracle — make the window script assert
> it, the way `163` was asserted — or do not write it. If you truly need a total over
> a moving population, **write the command instead of the number.**
>
> *Credited to the banner door of the evidence landing, 2026-09-05: seven refusals,
> ten refutations, every one a real defect. Its report belongs at
> `evidence/doors/banner-door-evidence.md`. **If it is not there, it did not land** —
> it was written to the campaign's working directory outside version control, and it
> is the one door report of that landing the landing itself did not carry.*

Everything quoted is from the door's own text. The `163` is driven three ways: the
staged index has 163 paths under `evidence/`, `find evidence -type f | wc -l` is 163,
and `free-tree-window-evidence.sh` line 20 reads `[ "$N" = 163 ] || { echo "REFUSE:
staged tree is $N files, expected 163"; exit 1; }` — which is the point being made.

### §3.15 Read back the sentence that announces what you changed

> *Cost: two refusals in two consecutive passes of that same door, inside a family of
> four refutations of the same shape.*
>
> When you cure a figure, a population, a path or a claim, **the sentence that
> introduces it is a second site that must change with it.** The operative text gets
> fixed; the sentence above it, which tells the reader what the operative text is
> about, does not — and it goes on being false in a landed file, where the next reader
> quotes it.
>
> The door's own generalisation, verbatim: *"when a figure's population changes, the
> sentence that **announces** the population is a second site that must change with
> it. Both misses had that shape — `landings/README.md` where the code comment was
> cured and the prose above it was not, and here where the figure was cured and the
> announcement above it was not. The operative text gets fixed; the text that
> introduces it does not."*
>
> The first of the two was **reported cured twice and was not.** The correction
> existed only inside a fenced code comment; the prose six lines above it still
> carried the old claim, and a line-by-line read-back missed it both times — **§3.8
> and this law compound, and the joined-lines read-back is what catches the pair.**
> The second inverted a population inside a single paragraph: one clause announcing
> one population, a clause three lines below stating a different one, and a third
> clause explaining why it was deliberately not the first.
>
> Both sat inside a wider family the same door named in its closing: *"Four of the ten
> were one family: a number true of one population stated as true of another."* Two of
> those four were the announcing shape; the door's split is carried here as the door
> wrote it, and not rounded up.
>
> **The rule.** After every cure, read the whole span rather than the line you edited
> — the heading above it, the sentence that introduces it, the summary that closes it,
> and every other file that restates it. Join the lines first (§3.8), then re-read the
> cured passage from the top of its paragraph, as a stranger would.
>
> *Credited to the same door.*

---

## EVERY CROSS-REFERENCE, CHECKED

Machine-checked against the file's own headings: 12 top-level (`§0`–`§11`) and 69
subsections. **Every one of the 41 distinct `§n` and `§n.m` references resolves to a
heading that exists. DANGLING: none.** The only unresolved token is `§22`, twice, and
both times it means `3_Engineering.md`'s own §22 executable manifest, not a section of
this file.

Structural checks run at the same time: code fences balanced (40, even); no double
blank lines; the twelve `---` section separators all present as bare lines in the
source's own pattern; file ends with exactly one newline.

**References that had to be preserved and were:** `§6.5` (four inbound references in
the source — three of them in text I rewrote or moved; the one that remains, in §1.3,
still resolves); `§6.3` (twice, from §6.3 itself and §11); `§0.1` (from the old §10 —
that text is gone, and §0.1 still exists); `§9.2b` and `§9.1` (repointed, both still
exist); `§1.1`, `§1.2`, `§1.4` (all three still exist under their old numbers, which
is why I renumbered nothing in §1); `§3.13` (from §1.4's reasoning paragraph);
`§4.4b` (now has no inbound reference, which is lawful — it is a heading, not a
dangling pointer).

**Renumbering done, and why nothing broke:** §3's catch-all moved from `3.14` to
`3.16`. Nothing in the source referenced `§3.14`, so no pointer changed meaning. The
two new laws took `3.14` and `3.15`, and both are now referenced — `§3.14` six times,
`§3.15` once.

---

## WHAT I COULD NOT DO

1. **I could not give §2.1 a correct `AGENTS.md` byte size.** Ruling 4 rewrites the
   file in this landing and I cannot drive the value it will land at. The cell says
   *measure it* and names the reason.
2. **I could not verify the capability claims about Cursor, Devin Desktop (Windsurf),
   Aider or Copilot CLI.** Only `codex` and `claude` are installed here (I re-probed
   both: `codex-cli 0.145.0`, `2.1.261 (Claude Code)`). §6 says so in its own
   preamble and sends the reader to each adapter's citations. I did not re-fetch any
   vendor documentation; every such claim in the new §6 is quoted from
   `build/harness-report.md`, which names its source and date for each.
3. **I could not drive "seven more beside it"** in §4.2 — telling a code-shape window
   script from a records-shape one needs reading each of the thirteen staged scripts.
   I removed the count rather than assert it.
4. **I did not run the instrument.** `tools/session.py` is not in the repository yet,
   so `python3 tools/session.py status` cannot be run from the repo root, and running
   it out of `build/arch/tools/` against the live repository would have been a write
   risk I was not asked to take. Everything §1.1 and §9.2b say about its output is
   read from the program's own source (`cmd_status`, `cmd_verify`, `cmd_doctor`,
   `cmd_docket`, `cmd_pause`, `cmd_resume`, `captures()`, `_role_lines`, `build_parser`)
   — **so those descriptions are read, not observed. A door should run it and check
   them.**
5. **Walls honoured:** I opened no file under `sheets/`, `exchange/founder-lane/`, no
   `DOSSIER`, no `crucible/ANSWERS*`, no `.env`. Where §2 needed a file count for
   `sheets/` and `exchange/founder-lane/` I used `ls … | wc -l`, which prints a number
   and no name. I ran no container, no `scripts/land.sh`, no `crucible/boot.sh`. I
   edited, staged and committed nothing in the repository.

---

## FINDINGS FOR THE PARENT — things I found while working that are not mine to fix

**① `evidence/doors/banner-door-evidence.md` IS NOT STAGED AND IS NOT IN THE
MANIFEST.** The banner door of the evidence landing — seven refusals, ten refutations,
the door that bought both new doctrine laws — lives only at
`/Users/deepankerseth/Work/libration-campaign/doors/banner-door-evidence.md`, outside
version control. `git diff --cached --name-only | grep banner-door-evidence` returns
nothing and `grep -c banner-door-evidence evidence/manifest.tsv` returns 0, while the
other fifteen door reports are all staged under `evidence/doors/`. **This is the exact
defect ruling 3 was made to cure, in the landing that carries ruling 3.** The revised
§3.14 cites the path and says *"If it is not there, it did not land."* Staging it also
moves the manifest's own population, so it needs doing deliberately, not casually.

**② The staged `evidence/NEXT_FREE.md` carries a stale re-derivation command.** Its
fenced block still reads `grep -rho 'SPINE_TEST_WORKER[= ]*[0-9]*'
/Users/deepankerseth/Work/libration-campaign/briefs/ …` — the out-of-repo path ruling 3
retires. The revised §2.4 and §4.10 now point readers at that file for the command.
Repointing it at `evidence/briefs/` is a one-line fix.

**③ The staged `session/STATE.toml` names `exchange/check_handoff.py` three times**, a
file this landing deletes: `boot_checker = "exchange/check_handoff.py"` in
`[pointers]`; its header comment *"`exchange/check_handoff.py` is the instrument; run
it, do not read numbers here"*; and the `land-heartbeat` docket item's *"asserted BY
NAME by `exchange/check_handoff.py`"*. `verify` checks that **every path the state file
names exists**, so this looks like it would red the instrument against its own landing
— the §3.14 defect again, one layer down. Worth a maker's pass before the window opens.

**④ `session.py`'s `_ROLE_KEYS` does not read three of `STATE.toml`'s `[authority]`
keys.** `keys_on`, `generalises_to_any_harness` and `how_to_tell` are not in
`_ROLE_KEYS`, so `status` prints them under *"(also, unread by this program: …)"*
rather than as role lines — and `STATE.toml`'s own comment calls `how_to_tell` *"the
operative key"*, the one every session must answer before its first write outside
`exchange/`. The revised §1.1 describes the ROLE block generically for this reason,
but the mismatch is worth closing.

**⑤ Landing order.** `START_HERE.md` step 1 and this file's §1.1, §9.2, §9.2b, §10.2
and §10.3 all run `python3 tools/session.py`. **The tool must land in the same change
as the documents that instruct a reader to run it**, or a fresh agent's first
instruction fails. `harness-report.md` §5 flags the same dependency for the door.

---

## DEVIATIONS FROM THE BRIEF, DECLARED

1. **I changed two claims in §4.10 that are neither a path nor a count** (§4-⑤ and
   §4-⑥ above). They assert that summaries-not-raw-output is a Codex peculiarity, and
   §6.2 of the same document now refutes that on Claude Code's own documentation.
   Leaving them would have shipped §4 contradicting §6 in the file that carries §3.15.
   The change is two openers; every requirement and every incident is word for word
   unchanged. Reverting is two string replacements plus removing the two §6.2
   cross-references.
2. **I added three lines of prose to §2.1** explaining why one cell of the sealed table
   now says *measure it*. A bare *"measure it"* with no reason beside it is a worse
   artifact than the stale number was.
3. **Law B carries the door's split, not the brief's.** The brief said *"four findings
   in one door had the shape where the operative text was cured and the sentence
   introducing it was not."* The door's own text says **two** had that shape
   (`landings/README.md` and refutation ⑨) and, separately, that *"Four of the ten were
   one family: a number true of one population stated as true of another."* Writing
   "four" for the announcing shape would have been §3.5's relay error — a hedge and a
   split lost across one relay — committed inside the law that forbids it. §3.15 says
   two, inside a family of four, and says so explicitly.
4. **Law A does not say "cost two pull requests."** The brief said *"a checker failed
   inside its own commit twice"* and `session.py`'s docstring says *"twice, costing two
   pull requests."* I drove it: `gh pr view` returns #116 **MERGED**, #117 **CLOSED**
   (`mergedAt: null`), #118 **MERGED**. That is **one** closure, plus an instrument
   shipped red inside a merged commit, plus a third landing to finish it. The law says
   what I drove: *"three landings spent getting one section's counts to agree with
   their own commit"* and *"itself refused and closed unmerged."* **If the parent has
   evidence of a second closure in this family, the sentence should be amended — but I
   could not find it and I will not carry a number I did not drive.**
5. **I re-wrapped the prose I authored** to the ~78-column width the rest of the
   document uses; my first draft ran 85–89. Done by a script that refuses if a block's
   whitespace-normalised content changes, and it did not. §2, §4, §5, §8 and §3.1–3.12
   and §3.16 were outside every rewrap region and are untouched by it — proved by the
   diffs above.

---

## THE ACCOUNTING — what I got wrong, and corrected

1. **My re-wrapper swallowed six `---` section separators.** The source's pattern is
   `…last line of prose` / `---` / blank / `## §n`, with no blank before the rule, so my
   wrapper read each `---` as a continuation of the preceding paragraph and joined it
   on: `Build to the program. ---`. **Caught by reading §1 back for digits** and seeing
   the `---` glued to the last bullet. Six found, six split back, re-verified: twelve
   bare separators, none absorbed, all in the source's pattern. **This is §3.15 biting
   me inside the landing that adds §3.15**, and it is the strongest evidence I have
   that the law is worth its place.
2. **My first §4.10 replacement left a 141-character line**, because my replacement
   text ended mid-sentence and the original's next line joined onto it. Caught by a
   width sweep, re-wrapped by hand.
3. **The re-wrap left a double blank line before §3.13.** Caught by a scan for
   consecutive empty lines; fixed; re-verified as the only one.
4. **I cited two files that do not resolve.** My first draft of §6 cited
   `harness/harness-report.md`, and §3.14 cited `evidence/doors/banner-door-evidence.md`
   as though it were there. The path sweep showed the first is a build-directory path
   and the second is in neither the tree nor the index. The survey citation now points
   at the adapters (which land and carry the same citations); the door citation now
   reads *"belongs at … If it is not there, it did not land"*, which ages correctly
   either way. **A path that does not exist protects nothing and cites nothing** —
   §2.1's own law, applied to me.
5. **I nearly wrote "cost two pull requests"** into doctrine, from the brief and from
   `session.py`'s docstring. Driving it with `gh pr view` gave MERGED / CLOSED /
   MERGED. Corrected before it was written. §3.4 — *a number you produced with your own
   script, or took from someone else's, is a claim.*
6. **I nearly wrote "four findings had the announcing shape."** The door says two, in a
   family of four. Corrected before it was written; the law now names the door's split
   and says it is not rounded up.
7. **§7.2's row label announced the wrong contents.** I wrote *"The harness survey"*
   over two files that are the **Codex** survey specifically. Caught on read-back —
   §3.15 applied to my own table. Relabelled, and a row for `session/harness/` added
   beside it.
8. **I planned to correct §4.3's line range to a new number and did not.** Driving it
   showed 35 green captures, 34 of them in 458–468 and one at **523**, over a
   population that grows with every landing and that nothing asserts. Substituting a
   fresh number would have reset the clock on the same defect — the door's own words.
   The number is gone and the command is there instead.
10. **My final integrity check proved a presence badly, and I caught it on the check
   itself.** Verifying that my last three edits were in the file, I grepped for
   `"every citation it produced was carried into the adapters"` and got **0**, and for
   one moment believed an edit had not landed. The phrase is there; a hard wrap falls
   between *every* and *citation*, so a line-by-line grep cannot see it. Re-run
   wrap-safe — join the whole file into one line, then match — all seven phrases
   return 1. **§3.8, three sentences after I quoted §3.8 into §3.15.** Every presence
   check in this report was then re-run joined.

9. **My first §1 draft carried "three pull requests were spent."** Struck: §1 is the
   section whose whole point is that it carries no count. It now names #116, #117 and
   #118 as identifiers, which is an enumeration and not a total.

---

## STATUS: COMPLETE

Both files written, both under `build/`. Repository untouched at
`b677677aee8512c658a3d8ad9d72a66093ab351d`, tree ≡ index, 164 staged paths unchanged,
0 untracked.

**What a door should drive first, in this order:** (a) run `python3
build/arch/tools/session.py status --repo "…/Libration AI Platform"` and check §1.1's
and §9.2b's descriptions of its output against what it actually prints — I read the
program, I did not run it; (b) re-derive the §4 counts I changed (35 green, 523
outlier, 43 captures, six kills); (c) confirm §5 and §8 are byte-identical with the
same `diff` invocations printed above; (d) rule on the five findings and the five
declared deviations.
