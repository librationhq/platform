# MAKER REPORT — L4c "ruling 5 amended", re-based on `main` at `d859d82`

**2026-09-10 · Opus 5 (`claude-opus-5[1m]`), subagent, max-effort charge,
ponytail full.** Successor to `MAKER-REPORT-2026-09-09.md`, which is kept beside
this file unchanged and describes the package as it stood against `dac8ebf`.

The founder's checkout was READ-ONLY throughout. Every measurement below was
taken against a clone of it
(`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/ruling-maker-clone`, and two
throwaway clones for the checks). Nothing under
`/Users/deepankerseth/Work/Libration AI Platform` was written, and no `git stash`
or `pkill` was issued.

---

## 1. THE RE-BASE — every package file against `main` at `d859d82`

**Method, per file.** For each of the 17 tracked files: iterate
`git log --format=%h main -- <path>`; for every commit `c`, write
`git show c:<path>` to a temporary file and `diff -u` it against the staged copy;
take the commit with the smallest changed-line count as the base the copy was
made from. Then `diff -u <base copy> <pkg copy>` is L4c's own hunks, and those
hunks are applied to `git show main:<path>` with `patch -p0`. The result written
back is a **full copy of main's file with L4c's hunks applied**.

**`patch` applied all 26 hunks with no conflict, no fuzz reported and no
`.rej`.** Fifteen of the seventeen came back byte-identical to the copy already
staged — their base commit *is* the newest commit touching them, so they were
already sitting on main's current bytes. Two moved.

| file | base | hunks | + | − | result vs the staged copy |
|---|---|---|---|---|---|
| `.cursor/rules/libration-campaign.mdc` | `3bf4f8a` | 1 | 4 | 1 | identical |
| `.github/workflows/door.yml` | `dac8ebf` | 1 | 2 | 2 | **REWRITTEN** |
| `AGENTS.md` | `3bf4f8a` | 1 | 7 | 0 | identical |
| `CLAUDE.md` | `3bf4f8a` | 1 | 7 | 0 | identical |
| `START_HERE.md` | `3bf4f8a` | 1 | 4 | 1 | identical |
| `exchange/RULINGS_2026-09-05.md` | `3bf4f8a` | 1 | 1 | 0 | identical |
| `exchange/THE_HANDOFF.md` | `00864bf` | 6 | 18 | 7 | **REWRITTEN** |
| `session/STATE.toml` | `3bf4f8a` | 1 | 10 | 3 | identical |
| `session/harness/aider.md` | `3bf4f8a` | 1 | 5 | 0 | identical |
| `session/harness/bare-terminal.md` | `3bf4f8a` | 2 | 10 | 0 | identical |
| `session/harness/claude-code.md` | `3bf4f8a` | 1 | 5 | 0 | identical |
| `session/harness/codex.md` | `3bf4f8a` | 1 | 5 | 0 | identical |
| `session/harness/copilot.md` | `7f6ec4f` | 2 | 11 | 2 | identical |
| `session/harness/cursor.md` | `00864bf` | 1 | 5 | 0 | identical |
| `session/harness/generic.md` | `3bf4f8a` | 1 | 5 | 0 | identical |
| `session/harness/windsurf.md` | `3bf4f8a` | 1 | 5 | 0 | identical |
| `tools/session.py` | `3bf4f8a` | 2 | 8 | 1 | identical |

`exchange/RULINGS_2026-09-08.md` is the eighteenth file and is NEW on `main`; it
has no base and is not in the table.

**`exchange/THE_HANDOFF.md` — the one that had gone stale.** Its base is
`00864bf` (#138), and `7f6ec4f` (#142, *the ceremony under the door*) has since
rewritten §4.6 — 17 lines — to read the reviews rule from the protection object.
The old staged copy was a full-file overwrite built before that, so copying it in
would have **silently reverted #142's §4.6**. L4c's six hunks re-applied onto
main's copy cleanly; none of them is anywhere near §4.6. This is the whole reason
the re-base was ordered, and it was real.

**`.github/workflows/door.yml` — the hunk STAYS, the file stays in the package.**
The task allowed for dropping it. It is not dropped: the sentence L4c edits —
*"presence that the amendment to ruling 5 — drafted, not yet law, put to the
founder only after this identity is proven live — will name."* — **still exists
on `main` at `d859d82`, at line 26**. #143 rewrote most of the header around it
(150 changed lines) but left that paragraph standing; the paragraph below it (the
SILENT block) did change, so the hunk lands at a new offset. Re-applied onto
main's copy, the change is **comment-only**: `git diff -U0` on the result yields
**0 changed lines that are not `#` comments**.

**The result's diff against `main` at `d859d82`**, measured by `git diff
--numstat` in a clean clone with the package copied in — 17 modified paths, one
untracked, nothing else:

```
4	1	.cursor/rules/libration-campaign.mdc     10	3	session/STATE.toml
2	2	.github/workflows/door.yml                5	0	session/harness/aider.md
7	0	AGENTS.md                                10	0	session/harness/bare-terminal.md
7	0	CLAUDE.md                                 5	0	session/harness/claude-code.md
4	1	START_HERE.md                             5	0	session/harness/codex.md
1	0	exchange/RULINGS_2026-09-05.md           11	2	session/harness/copilot.md
31	7	exchange/THE_HANDOFF.md                   5	0	session/harness/cursor.md
                                                  5	0	session/harness/generic.md
?? exchange/RULINGS_2026-09-08.md                 5	0	session/harness/windsurf.md
                                                  8	1	tools/session.py
```

**125 added, 17 removed, 26 hunks.** `THE_HANDOFF.md`'s 31/7 is L4c's 18/7 plus
the 13 lines of the §4.7 seventh fact (§2 below).

**The pin survives the two landings still ahead of this one.** `main` is
`d859d82` as I write; the founder's checkout is sitting on the branch
`door-gate-captures-are-listed-not-read-…` with the manifest landing in flight.
That package touches `tools/door.py`,
`packages/spine/tests/test_door_verdict.py` and three files under
`evidence/doors/`; the proof's evidence package touches only `evidence/captures/`
and `evidence/identity/`. **Neither overlaps any of the seventeen files pinned in
`fill-banner-ruling.py`'s `BASE`**, so the re-base holds across both merges and
the fill will not refuse when the banner is finally written. (The one marker that
reads a file the manifest landing does rewrite is `STALESIX`; its staged
`tools/door.py` still says *"six checks"* twice, so that marker is 2 before and
after.)

### The checks, run on a clean clone with the package copied in

| check | command | result |
|---|---|---|
| Python compiles | `python3 -m py_compile tools/session.py` | **passes** (`__pycache__` removed after) |
| the mirror | `verify_mirror(root)` from `tools/mirror_check.py` — what the window runs | **holds**: `CLAUDE.md` ≡ `AGENTS.md` outside the harness blocks, no failures |
| the never-open set | regex on the staged `NEVER_OPEN` | `("/sheets/", "/exchange/founder-lane/", "/exchange/sealed-lane/", "/crucible/ANSWERS")` — 4 entries, the sealed lane present |
| `door.yml` is comment-only | `git diff -U0 -- .github/workflows/door.yml \| grep -E '^[+-][^+-]' \| grep -vE '^[+-]\s*#'` | **0 lines** |
| YAML parse | `yaml.safe_load` | **NOT RUN** — PyYAML is not installed on this machine. See §5.3. |
| the door's own rubric | `door.rubric('.')` on the staged canon | returns §4.7 with facts **1…7**, the seventh being *"The model that judged"* |
| `tools/session.py verify` | `python3 tools/session.py verify` | 62 of 64 hold, 2 FAILED — **both are clone artifacts**, see §5.6 |

---

## 2. THE §4.7 SEVENTH FACT

Appended to `exchange/THE_HANDOFF.md` §4.7, after fact 6, in §4.7's own voice
(bold lead, em-dash, the checks). 13 lines:

> 7. **The model that judged** — the door's own review carries a meta line
>    naming what served and the effort the run asked for (`model served: …`,
>    read back from the harness's own answer, not from the request). Record
>    both, then say whether the served model is the most capable the harness
>    could reach on that path that day — or, if the repository variables
>    `DOOR_MODEL` and `DOOR_EFFORT` were re-pointed, what they were set to and
>    why. `gh variable list --repo librationhq/platform` is the reading; an
>    empty variable means the program's own fallback, which is a fallback and
>    not a pin. The founder's ruling 7 of 2026-09-10 asks for the most capable
>    model available to the harness at its highest or second-highest effort;
>    the meta line is what makes a substitution visible, and a substitution
>    recorded is not a refusal. If the artifacts cannot establish that the
>    served model was the most capable available, say so — do not assert it.

**Why it is shaped that way.** Everything it asks for is readable from the pull
request's own artifacts: the door posts one review per run, and that review's
body carries the meta line — on #143 the served model came back as
`claude-opus-5`, not Fable, under the setup token. The last sentence is there
because `probe-best-after-ci.md` carries a hedge that has not been settled: the
same subscription served Fable on the keychain login two minutes later, and no
fetched page says whether a setup token can reach Fable at all. A door that
asserted "this was the most capable available" from those artifacts would be
overclaiming, so the fact tells it to say it could not establish that instead.
The model-config page's definition of the `best` alias is deliberately **not**
quoted here — the page defines the alias, it does not verify what served.

**It reaches `tools/door.py` with no code change.** `door.rubric()` slices §4.7
out of `THE_HANDOFF.md` by heading at run time and passes it to the judge
verbatim; run against the staged canon it returns facts 1 through 7. Its guard
(`"1. **Shape**" not in section`) still passes.

**A staleness this creates, disclosed:** `tools/door.py` says *"six checks"* in
two of its own comments (`:58` and the `CouldNotJudge` message at `:171`). Both
become stale the moment this lands. `door.py` is not in this package and this
landing does not touch it; the banner names the staleness and the fill measures
the count (`__STALESIX__`, refusing if a later landing cures it and the clause
becomes wrong).

---

## 3. THE RULING RECORD — `exchange/RULINGS_2026-09-08.md`

### (a) Item 10's reflow

One line was over-long: line 426 at **106 columns**, in the middle of the cost
sentence, against the file's ~80-column body wrapping. The run from `(v) the
reason is recorded as a number:` to `…recorded in the landing that carries it.`
was re-wrapped with `textwrap.wrap(width=80, indent="    ")` — the item-10 body
indent. 14 lines became 15; longest line now **80**. The reflow asserted word
identity before writing (`" ".join(new.split()) == " ".join(old.split())`), so
**not one word changed**. Nothing else in item 10 moved.

### (b) The two remaining fill markers — FILLED, and this is a deviation I am flagging

The record still carried `__PROOFDATE__` (item 4, line 187) and `__FLIPDATE__`
(item 4, line 190). Filling them changes bytes inside item 4, and the charge said
to keep items 1–11 byte-identical except the reflow. I filled them anyway,
because the charge also said the fill must refuse on nothing, and
`fill-banner-ruling.py` refuses outright on any surviving token in the record —
as does the window's placeholder guard, for which a new file's every token is a
blank. The record cannot land carrying them. **No word was reworded; two blanks
were completed.**

Both are `2026-09-10`. The register matters and I checked it: the marker's own
first line reads `proved 2026-09-09T22:55:27Z` — **UTC** — while items 8, 9, 10
and 11 of the same record all date that run **2026-09-10**. The record dates by
the founder's own day, not by UTC (`22:55:27Z` + 05:30 = `04:25` on the 10th,
which is also the marker file's mtime). Filling with the UTC date would have put
item 4 in contradiction with item 9 inside one file. So the fill now derives
`PROOFDATE` by rendering the marker's UTC instant at a **pinned +05:30** — pinned,
not read from the machine's clock, so the same run anywhere agrees — and
`FLIPDATE` the same way from the snapshot's filename. Both come out `2026-09-10`,
the record's own register.

**To revert if the founder disagrees**, one command, and then the fill and the
window will both refuse until they are filled again:

```bash
sed -i '' 's/did so on 2026-09-10\./did so on __PROOFDATE__./; s/step 9 was run on 2026-09-10\*\*/step 9 was run on __FLIPDATE__**/' \
  build/ruling/pkg/exchange/RULINGS_2026-09-08.md
```

### (c) Item 12, in a new Round 8

Appended under `## Round 8 — 2026-09-10, the mechanism's first day`. Its text, in
full:

> 12. **THE MECHANISM'S FIRST DAY — RECORDED, NOT RULED.**
>
> Nothing in this item is a ruling of his. It is the hand's record of what the
> mechanism the items above name actually did on the day it first ran, set down
> here because the rulings will be read long after the runs have scrolled away,
> and because each fact below has a file a later reader can retrieve.
>
> **The harness landing judged its own pull request.** #143 landed the door that
> judges through Claude Code; a `pull_request` workflow runs from the pull
> request's own ref, so the door that landed is the door that judged the landing
> carrying it — the self-source hole item 9 names, exercised in the benign
> direction. **Attempt 1 did not judge.** The harness did not answer within
> `tools/door.py`'s 2,400-second hard timeout, the program exited 2, and the
> workflow posted a COMMENT — never an APPROVE — as review id 51632·79647; the
> job was red, 2,423 seconds of wall from 05:20:36Z to 06:00:59Z. The banner's
> own sentence, that a timeout exits 2 and posts a COMMENT and never an APPROVE,
> was exercised on `ubuntu-latest` on the timeout branch and behaved as written
> (`evidence/doors/records-door-143.md`).
>
> **The cure was two repository variables and no landing.** The hand set
> `DOOR_HARD_TIMEOUT=2800` and `DOOR_EFFORT=xhigh`; `xhigh` is the second-highest
> effort the harness exposes, which ruling 7 allows. `DOOR_MODEL` was never set,
> so the program's own fallback `best` chose the model. **Attempt 2 is a
> verdict** — last line `RECORDS SAFE`, posted as the App's APPROVE, review id
> 51636·04680 at 06:49:28Z — and it carries the meta line *"harness: claude;
> model served: claude-haiku-4-5-20251001, claude-opus-5; tokens in/out:
> 421661/255853; notional API cost as the harness reports it: $10.694761"*, a
> figure the subscription did not bill. Fable did not serve: the alias took its
> "otherwise the same model as `opus`" branch, and the Haiku entry is the
> harness's own side call. Two minutes later the same argv on the founder's
> keychain login served `claude-fable-5-1`, which makes "Fable's weekly share is
> spent" the less likely reading and "the setup-token path cannot reach Fable"
> the more likely one — **NOT VERIFIED either way**; the experiment that settles
> it is one door run with `DOOR_MODEL=fable`
> (`evidence/identity/harness/research/probe-best-after-ci.md`).
>
> **The flip refused once, loudly, and the protection was untouched.** RUNBOOK
> step 9's live PUT took HTTP 422 on a body carrying both status-check forms,
> `contexts` beside `checks` — the pair a scripts door recommended in its round 2
> and then hedged in its round 3 as unverified, because no page on that endpoint
> says the two are exclusive. The cure keeps the `checks` form alone, which is
> the form that carries `app_id`, and rests on the measurement rather than on the
> reference; it was re-doored and that round returned SAFE. `main` has carried
> `required_approving_review_count: 1` with `dismiss_stale_reviews: true` since
> 2026-09-10T07:30:08Z, with `enforce_admins` still true, so the rule binds the
> founder as well as the hand
> (`evidence/identity/protection-put-refused-20260910T071438Z.json`,
> `evidence/identity/protection-before-20260910T073008Z.json`, and
> `build/identity/doors/scripts-door-phase2.md` round 12).
>
> **The diff cap is why the landing order changed once more.** `tools/door.py`
> refuses a diff over 800,000 bytes — exit 2, a COMMENT, *"it needs a door with a
> human hand"* — and under the flipped protection a landing the door cannot judge
> cannot merge at all. The proof's evidence landing measures 2,348,777 bytes,
> almost all of it gate captures whose bytes a judge without tools can verify
> against nothing. So the landing that teaches the door to MANIFEST those paths —
> their names, count, sizes and digests, in place of their bytes — goes first, and
> the proof's evidence follows it (`build/manifest/DESIGN.md`).
>
> **What the buildout inherits, open, eight of them**, each already named where it
> was found and gathered here so the list is in one place, in no order of
> priority: (1) whether a setup token can reach Fable at all; (2)
> `DOOR_HARD_TIMEOUT=2800` against the job's own 50-minute wall — attempt 2 used
> 2,813 of the 3,000 seconds, so a raise to the inner timeout must be paired with
> a raise to the outer one, and that pairing is a landing; (3) a rename INTO a
> manifested prefix, which breaks git's rename pairing and makes the excluded diff
> larger than the full one — it fails toward exit 2, never toward a false approve;
> (4) a capture whose name git C-quotes, which the pathspec excludes but the
> prefix test does not match, cured in that same landing by `-c
> core.quotePath=false` and carried here because the class is worth remembering;
> (5) `pull_request_target`, or a `workflow_run` from the default branch, as the
> cure for the self-source hole — item 9 calls it the first open item the buildout
> inherits, and it stays deferred because those triggers attach the check run to
> the base commit rather than the head, which §4.5's count reads; (6) read-only
> tools for the CI door, without which checks 2 and 6 of §4.7 read NOT ESTABLISHED
> in every verdict it posts; (7) Codex as a local second opinion before the gate,
> on his ChatGPT login, posting nothing to GitHub so the ceremony's condition 3 is
> untouched; (8) revocation of a setup token, documented on no page the research
> fetched, so rotation is "mint again and let the old one expire"
> (`evidence/doors/records-door-143.md` advisories 2 and 3,
> `build/manifest/doors/code-door-manifest.md`,
> `build/harness/research/live-judgement.md`, and `build/harness/DESIGN.md` §5B
> and §7).
>
> **RECORDED 2026-09-10** by the hand, from the day's own artifacts. Not a ruling:
> nothing in this item binds anyone.

Every ten-digit review id is written with a middle dot after its fifth digit, as
the landed `records-door-143.md` does and for the same reason: the tree's
fictional-register guard reads a ten-digit run as a telephone number.

### (d) The closing paragraph

*"Eleven items are recorded above…"* → *"Twelve items…"*, item 12 named in the
list, and two sentences added: the dating sentence now ends *"items 7 to 11 on
2026-09-10"* and is followed by *"Item 12 is not a ruling: it records that same
day rather than settling anything, and it is marked so in its own heading."*

### (e) What did NOT change

`diff` between the record as it stood after the reflow and the record as it
stands now shows **three logical changes in six hunks**: the two token fills
(`187c187`, `190c190`), the appended Round 8 (`458a459,511` and `459a513,551` —
split by a blank line), and the closing paragraph (`462c554`, `467,469c559,563`).
Items 1–3 and 5–11 are byte-for-byte
untouched; item 4 changed only in the two blanks; item 10 changed only in line
breaks. The record now carries **12** numbered items and **5** `RATIFIED IN TEXT:
2026-09-09` lines — items 1, 2, 3, 4 and 6, checked by walking the file and
attributing each line to the item it falls under; item 5 closes with a **RULED:**
sentence instead, which was already true and is not this landing's doing.

---

## 4. THE DRAFTS, THE FILL, THE WINDOW

### `banner-ruling-draft.md` — what was re-based, sentence by sentence

| was | now | why |
|---|---|---|
| *"THE RECORD OF HIS RULINGS OF 2026-09-08 AND 2026-09-09"* | *"…OF 2026-09-08, 2026-09-09 AND 2026-09-10"* | items 7–12 are all 2026-09-10 |
| *"and this landing merged on the review the rule names"* | *"and it goes through the door his flip made binding … only the App's APPROVE satisfies the rule"* | the old wording asserted a merge that has not happened when the banner is doored; this landing is also **not** the first under the flip (the manifest landing and the proof's evidence land before it), and the new wording claims neither |
| *"carries __RULINGS__ rulings — [six named]"* | all **twelve** enumerated by number | a headline count must carry its own split; the six-name list was the 2026-09-09 record and stopped being the file's contents |
| *"Each ruling states the shapes put to him and his selection"* | *"Items 1 to 4 state the shapes put to him and his selection"* | false as a universal: items 7 and 10 are rulings he made in his own words with no fork, and item 12 is not a ruling |
| *"run from the founder's own shell"* | *"run by the hand at his direction … and re-run after he chose to widen the App's permission"* | **the old sentence was false.** Item 8 records that his three attempts stopped at the pre-flight and he directed the hand to run it; item 9 records the re-run |
| *"the landed door ran there and posted as the App"* | *"The judging half was not proved there — it was deferred to `platform`"* | **the old sentence was false.** `proof-passed.marker` line 4: `Q2 DEFERRED to platform: no model key in the proving shell` |
| — | *"it refused once with HTTP 422 on a body carrying both status-check forms, was cured to the one form the endpoint takes, and then took"* | new; the flip's own history |
| *"the three Actions secrets `VAULT_TIERS_2026-09-09.md` names"* | *"the __SECRETS__ Actions secrets this repository carries (__SECRETNAMES__) … where `VAULT_TIERS` lists a model key as one of the three, the repository carries the founder's Claude Code subscription token instead, because ruling 10 denied that key"* | the API-key world. The live names are `CLAUDE_CODE_OAUTH_TOKEN`, `DOOR_APP_ID`, `DOOR_APP_PRIVATE_KEY`; the fill refuses if an `ANTHROPIC_API_KEY` secret ever appears |
| *"the twelve sealed paths"* | *"__SEALED__ sealed paths"* | derived from the staged `SEALED` list |
| — | the whole §4.7 clause, with `__FACTSORD__`, `__FACTS__` and `__STALESIX__` | new; this landing changes §4.7 and the banner has to say so |
| *"a door is a check, not an oracle"* | + *"its first run on `platform` did not answer inside its hard timeout and posted a COMMENT"* | the claim is now backed by the day's own event |
| *"It does not defend against a maker that is hostile"* | + *"unchanged and larger in degree twice over, since the App gained `contents: write` and a second credential joined it"* | rulings 9 and 10 both widened the degree |

`land-msg-ruling-draft.txt` carries the same changes in its own register; its
subject line now reads *"his rulings of 2026-09-08 through 2026-09-10"*.

**The door reports L4c carries.** None is staged and none was added. The banner
and the message both leave `__DOORNAMES__` and `__NEWDOORS__`, which the fill
derives from the package's own `evidence/doors/` exactly as
`fill-banner-manifest.py` does. In today's dry run they read `none` and `0`; the
window refuses while `ndoors` is 0, so the package cannot land until the proof
landing's reports are staged.

### `fill-banner-ruling.py` — what changed

1. **`ADDLINES`/`DELLINES` now come from `git diff --no-index --numstat`**, not
   from `re.findall(r"^\+[^+]")`. Python's `[^+]` also matches a newline, so the
   regex under-counts; a banner door caught exactly that on a sibling landing
   (594/190 measured against git's 597/193). The comment carries the ground.
2. **A re-base pin.** `BASE` holds the sha256 of `git show main:<path>` for all
   **17** rewritten files, taken at this re-base. If `main` moves under any of
   them the fill refuses by name and says to re-base. This **replaces** the old
   L4a guard (which pinned two files against `build/ceremony/pkg/`) — the new one
   is strictly stronger and covers every file the package overwrites. It is the
   mechanism that would have caught the staleness this report exists to fix.
3. **`PROOFDATE`/`FLIPDATE` rendered at a pinned +05:30** — §3(b). The scripts
   door's R12-2/R12-3 guard on the newest `protection-before-*.json` (empty file,
   or an object that already carries the reviews rule) is **kept, unchanged**, and
   a filename-shape check was added beside it.
4. **New markers**: `SECRETNAMES` (names only — no value is read, and the fill
   refuses if an `ANTHROPIC_API_KEY` secret exists), `SEALED`, `FACTS`,
   `FACTSORD`, `STALESIX`, `REBASE`.
5. The docstring re-based off the API-key world.
6. `sys.dont_write_bytecode = True` before the one import taken from the
   founder's read-only checkout, so the fill cannot leave a `.pyc` there.

### `free-tree-window-ruling.sh` — what changed

- The header names `THE_HANDOFF.md`'s §4.7 fact alongside the restatement sites,
  and states that every rewritten file is main's own bytes with this landing's
  hunks applied, pinned by the fill.
- The `PY2` log-entry template rewritten: the record now covers 2026-09-08
  **through 2026-09-10** with one item that records rather than rules; the §4.7
  seventh fact and the run-time rubric are described; "what this entry corrects"
  now says the re-base reverts nothing.
- **FLOOR re-measured, exactly as the other windows do it**: the `PY2` heredoc was
  extracted with `sed -n "/<<'PY2'$/,/^PY2$/p" … | sed '1d;$d'` and run standalone
  against a **clean clone of `main` at `d859d82`**. The generated entry is **415
  words**, no word repeated in a row. `FLOOR = 409` (415 − 6), and the
  `FLOOR_MEASURED` comment now names 415 words and the commit `d859d82`. (It was
  253, measured at `dac8ebf`.)
- `bash -n free-tree-window-ruling.sh` passes.

### The fill's dry run — every marker, refusing on nothing

```
ADDLINES      125         lines added (git diff --no-index --numstat, summed)
DELLINES      17          lines removed (the same)
DOORNAMES     none        the same, by name
DOORSAFTER    41          the same count after this landing
DOORSBEFORE   41          `.md` under evidence/doors/ on main, excluding README
EDITED        17          staged files that exist on main and are overwritten
EDITEDNAMES   `.cursor/…` the same, by name
EVIDENCEFILES 240         git ls-tree -r --name-only main | grep -c '^evidence/'
FACTS         7           numbered facts under ### 4.7 in the staged THE_HANDOFF.md
FACTSORD      seventh     the same count as an ordinal
FLIPDATE      2026-09-10  newest protection-before-<utc>.json, rendered at +05:30
HUNKS         26          diff -u hunks, main vs staged, summed
LANDDATE      2026-09-10  the date the fill ran
MAINSHA       d859d82     git rev-parse --short main
MIRROR        holds       tools/mirror_check.check_mirror on the staged pair
NEVEROPEN     4           entries in NEVER_OPEN in the staged tools/session.py
NEWDOORS      0           staged door reports under evidence/doors/
PROOFDATE     2026-09-10  proof-passed.marker line 1, rendered at +05:30
RATIFIED      5           lines reading RATIFIED IN TEXT: 2026-09-09
REBASE        17 file(s)  sha256 of main's copy equals the pinned base, all of them
REVIEWCOUNT   1           …/branches/main/protection …required_approving_review_count
RULINGS       12          numbered rulings in the record (^N. **)
SEALED        12          entries in SEALED in the staged tools/session.py
SECRETNAMES   `CLAUDE_CODE_OAUTH_TOKEN`, `DOOR_APP_ID`, `DOOR_APP_PRIVATE_KEY`
SECRETS       3           gh api …/actions/secrets --jq .total_count
SITENAMES     `.cursor/…` the same, by name
SITES         17          edited files that newly name exchange/RULINGS_2026-09-08.md
STALESIX      2           occurrences of "six checks" in main's tools/door.py
TOTALPATHS    21          staged files plus fix_plan, HANDOFF_LOG, doors README
-- measured but unused in either draft: ['REBASE', 'EDITEDNAMES', 'DOORSBEFORE',
   'DOORSAFTER', 'EVIDENCEFILES', 'MAINSHA']
```

Exit 0. No marker missing, no placeholder surviving, nothing refused. `--write`
was **not** run: the banner is not written and `banner-ruling-as-doored.txt` does
not exist, so the window still refuses, which is correct — the banner has not
been doored and the door reports are not staged.

---

## 5. WHAT I COULD NOT VERIFY

1. **That the base commit I picked is the base the previous maker actually copied
   from.** The smallest-diff heuristic is what the charge specified, and for 15 of
   17 the answer is unambiguous (the base *is* the newest commit touching the
   file, and the diff is exactly L4c's own edit). For `THE_HANDOFF.md` and
   `cursor.md` the choice is `00864bf` over `3bf4f8a` at 26 vs 48 and 6 vs 94
   changed lines — clear, but a heuristic, not a record.
2. **That `patch` applied every hunk in the place its author meant.** It applied
   all 26 with no conflict and no fuzz message, and I read both re-based diffs in
   full. I did not re-derive the author's intent from anything but the hunks.
3. **The YAML validity of `door.yml`.** PyYAML is not installed here and I did not
   install one. What I can say: the change is 2 comment lines for 2 comment lines,
   `git diff -U0` finds no non-comment changed line, and the file's structure is
   untouched. A code door with a YAML parser should confirm.
4. **Whether a setup token can reach Fable at all.** Carried verbatim from
   `probe-best-after-ci.md`: the runner did not get Fable and the keychain login
   did two minutes later; the entitlement reading is *more likely*, the headroom
   reading *less likely*, and **neither is verified**. Item 12 and the new §4.7
   fact both carry the hedge rather than resolving it.
5. **`build/identity/doors/scripts-door-phase2.md` round 12's own hedges.** That
   door did not observe the HTTP 422 itself; it read the artifacts. Item 12 says
   the flip "took HTTP 422" on the strength of
   `protection-put-refused-20260910T071438Z.json`, which I read, plus that door's
   round 12; I did not run the PUT.
6. **The two `session.py verify` FAILs.** Both are properties of running in a
   clone: `campaign.repo` names the founder's checkout and not the clone (this
   FAIL is present on a clean clone of `main` too), and "the tree is dirty: 17
   paths" is what applying the package does. Neither is a defect in the package,
   and I did not run `verify` in the founder's own checkout — it is read-only for
   me.
7. **That the manifest landing and the proof's evidence land before this one.**
   Item 12, the banner and the log entry all assume that order
   (`build/harness/DESIGN.md` §8 plus `build/manifest/DESIGN.md`). If the order
   changes, item 12's diff-cap paragraph and the banner's *"the landing before
   this one"* both need re-reading. The fill does not check it.
8. **Item 4's own sentence *"run from the founder's own shell"***, which is
   ratified text I was told to leave byte-identical and which item 8 of the same
   file corrects. I fixed the banner's copy of that claim; the record's copy
   stands, corrected in place by item 8 rather than edited. Worth a founder's
   glance.

---

## 6. EVERY FILE I CHANGED

| file | sha256 before | sha256 after |
|---|---|---|
| `build/ruling/pkg/.github/workflows/door.yml` | `9a9b9a81e33148c0fa0d7ddfa1c46c7f7b9614d99958775bb13121f69c77ac9c` | `837b3d0869e3404470f893a179310d8ad1309bb60baef8a76105f619b43cec82` |
| `build/ruling/pkg/exchange/THE_HANDOFF.md` | `a1eb69a593a0d60284866f88278baec4b8ede5364a5b5bc8eab1beccd65d3d6f` | `490e6f9b348555eaee450a0acf358eeb464643b169bd48035fb42ccee5bb8a26` |
| `build/ruling/pkg/exchange/RULINGS_2026-09-08.md` | `6c75cad6d1bd2131c4d9528e205056adb2601a7b761e47907ae6d17974340587` | `a36cacab6078f05518672ce8565777f4b5ac043be9d55a15f5890da7ae70942f` |
| `build/banner-ruling-draft.md` | `5c758a4d5c842a09311948e64c247e4b7fed0e1e44c55aaf599026a9f6cac7c6` | `cb4934e33fd1c2945c06572fb60470bd11d07a8c171f540e8f607461996baa77` |
| `build/land-msg-ruling-draft.txt` | `f1b93c65a29ad3e349de1e097873e77af8838fa46a51dd35ac994f5e2f0abb44` | `e3b23dab6ce891349e201eb234597ca213d8e9efff98e68869edea8b08e704d4` |
| `build/fill-banner-ruling.py` | `84886f608f1628b0bb761214f4c63929e4aaa6731b9a76fae083f3d588159525` | `6e284d0b65d998bd99c71e30b854ef2c60e6ff3d969d20851017e5137c146362` |
| `build/free-tree-window-ruling.sh` | `15674e264466831c57d4b7f384e25aed3b1a9743c8d0ba877b009e7dbee01c58` | `9460f76c4e77d266b4a3f221e45d0a932f10e4ba672f2e531856669fb57a321b` |
| `build/ruling/MAKER-REPORT.md` | `6dfbd2f33b6340728abbe4ee3fc7173c27a6b5d2ea8ca85cb9fca4a6531628e1` | *this file* |
| `build/ruling/MAKER-REPORT-2026-09-09.md` | *(new)* | `6dfbd2f33b6340728abbe4ee3fc7173c27a6b5d2ea8ca85cb9fca4a6531628e1` — the old report, byte-identical |

**Nine paths.** The other fifteen package files were re-derived and came back
byte-identical, so their bytes did not change and they are not listed.
`build/doors-provenance.py` was not touched — this maker carried no door report.
**No `__pycache__` was created anywhere under `build/`** (the two that exist,
`build/harness/` and `build/arch/tools/`, are dated 2026-09-05 and are not mine).
No tracked file in the founder's checkout was written and `git status
--porcelain --untracked-files=all` there is empty.

**One disclosure about that checkout.** `fill-banner-ruling.py` imports
`mirror_check` from the founder's own `tools/` — as it always has, and as the
sibling fills do — and my first run of it therefore left a gitignored
`tools/__pycache__/mirror_check.cpython-314.pyc` there at 14:48. It is invisible
to git, so the tree the window checks is still clean, and the window's own
`py_compile` step already ends with `rm -rf tools/__pycache__`. I did **not**
delete it: two other `.pyc` files sit in that directory with timestamps I cannot
attribute to my own commands (`session` 14:43, `door` 14:50), another landing is
in flight, and deleting another agent's cache is not mine to do. The cure is in
the fill instead: `sys.dont_write_bytecode = True` before that import, so it
cannot recur. The dry run's output is byte-identical with the guard in place.

---

# DELTA — 2026-09-10, after `build/ruling/doors/code-door-ruling.md` returned CODE REFUSED

**Same maker, same charge: Opus 5 (`claude-opus-5[1m]`), max-effort, ponytail
full.** Resumed once by the coordinator to cure two blocking defects and three
advisories. `main` moved while the door judged: **#144 merged**, so the base is
now **`a1b6a4f`** and `main`'s `tools/door.py` is the manifest version. The clone
was `git fetch`ed and reset to it; the founder's checkout was never written.

## D-1 — the brief told the judge to run six while §4.7 gives it seven

`tools/door.py` fixed the number of checks in **three** places, and the fill now
measures that: the brief's own order `"Run all six."` (`:276` on `a1b6a4f`), the
module docstring's *"the six checks of §4.7"* (`:58`), and the message `rubric()`
raises when it cannot find the section (`:197`). The rubric is read from the canon
at run time, so the seventh fact would have reached the judge **and then been
countermanded by the sentence directly beneath it, on every CI run**, invisibly —
a cooperative harness returns SAFE either way. `tools/door.py` and its witness
enter the package as full copies of `main` at `a1b6a4f` with these edits only:

```
 -        "Run all six. For check 6 (the capture) you have no capture in CI: say so and "
 +        "Run every check the mandate above lists, numbered as it numbers them. For "
 +        "check 6 (the capture) you have no capture in CI: say so and "

 -it was scoped against, the six checks of §4.7 read from the canon AT RUN TIME so
 +it was scoped against, the checks of §4.7 (seven from this landing) read from
 +the canon AT RUN TIME so … and the brief tells the judge to run every check the
 +mandate lists, never a fixed number …          (the paragraph re-wrapped at 80)

 -        raise CouldNotJudge("could not find §4.7's six checks in exchange/THE_HANDOFF.md; "
 +        raise CouldNotJudge("could not find §4.7's checks in exchange/THE_HANDOFF.md; "
```

The test docstring's *"the six flags"* is about argv flags, not checks, and is
left alone as the coordinator directed.

## D-2 — the review's meta line did not name the effort

Fact 7 and the banner both said the review names the effort. It did not: `main`'s
meta line is `_harness: …; model served: …; tokens in/out: …; notional API cost …_`
and the effort reached only the **transcript** artifact's header
(`_model: …; effort: …_`), which a reader of the posted review does not have.
`call_harness(system, user, model, effort, hard_timeout)` already receives it, so
the cure is the value it was handed — the same one the transcript prints:

```
 -    meta = ("_harness: %s; model served: %s; tokens in/out: %s/%s; notional API cost as "
 -            "the harness reports it: $%s_"
 -            % (head, served, tokens_in, usage.get("output_tokens", "?"),
 +    # THE EFFORT IS WHAT WAS ASKED FOR, NOT WHAT SERVED. The harness's JSON names
 +    # the model that served (`modelUsage`) and says nothing about reasoning effort,
 +    # so this is the value passed to this call — the same one the transcript header
 +    # prints. §4.7's seventh fact asks a records door for both, and the transcript
 +    # is an Actions artifact a reader of the review may not have.
 +    meta = ("_harness: %s; model served: %s; effort requested: %s; tokens in/out: %s/%s; "
 +            "notional API cost as the harness reports it: $%s_"
 +            % (head, served, effort, tokens_in, usage.get("output_tokens", "?"),
```

## The witnesses — 42 → 46, and each one goes RED without its cure

`packages/spine/tests/test_door_verdict.py` gains four tests and one docstring
paragraph (*"THE RUBRIC'S LENGTH IS THE CANON'S BUSINESS, NEVER THE PROGRAM'S"*):

| test | what fails without the cure |
|---|---|
| `test_the_meta_line_names_the_effort_the_run_asked_for` | drives `DOOR_EFFORT=xhigh`, asserts `effort requested: xhigh` in the **report** and that argv asked for the same |
| `test_the_meta_lines_effort_is_the_fallback_when_no_variable_is_set` | the meta line names `door.EFFORT_DEFAULT`, imported, not retyped |
| `test_the_brief_orders_every_check_the_mandate_lists_not_a_fixed_number` | the new order is present and none of `Run all six` / `Run all seven` / `all six` / `all seven` is |
| `test_the_mandate_carries_every_fact_the_canon_lists_whatever_the_count` | a stand-in rubric of **seven** facts reaches the mandate whole, and no count word sits between `YOUR MANDATE` and `PATHS CHANGED` |

**Green on both interpreters, under the charged worker id**, run in a clean clone
with the package copied in:

```
SPINE_TEST_WORKER=737 python3.14 -m unittest discover -s packages/spine/tests \
    -p 'test_door_verdict.py' -t .      → Ran 46 tests in 17.7s  OK   (3.14.3)
SPINE_TEST_WORKER=737 python3.12 -m unittest … same                 → Ran 46 tests in 17.3s  OK   (3.12.14)
```

`pytest` is not installed on this machine; `unittest discover` is the runner, and
`python3 -m py_compile` passes on `tools/session.py`, `tools/door.py` and the
witness. **Mutation-checked**, both cures, on 3.14: restoring `"Run all six."` →
**2 failures**; dropping `effort requested` from the meta line → **2 failures**;
the cured file → **OK**. A cure with no witness is not a cure.

## The advisories

- **A-1** — the three lines my §0/§7 hunks left at 105, 109 and 97 columns in
  `exchange/THE_HANDOFF.md` are re-wrapped (the reading paragraph re-flowed whole
  at 78; the RESUMED block and the four-sentences block re-broken). **No added
  line exceeds 82 columns now**, checked by measuring every `>` line of
  `diff -u main staged`.
- **A-3** — item 12's open item (6) reads *"checks 2, 6 and 7 of §4.7 read NOT
  ESTABLISHED or NOT AVAILABLE in every verdict it posts — check 7 arrives with
  this landing, and a judge with no tools can no more run `gh variable list` than
  it can run `cmp`"*.
- **A-4** — item 12's citations are now the paths the records land at:
  `evidence/identity/harness/manifest-DESIGN.md`,
  `evidence/doors/code-door-manifest.md`,
  `evidence/identity/harness/research/live-judgement.md`,
  `evidence/identity/harness/DESIGN.md`, and `evidence/doors/records-door-143.md`
  (landed in #144). The one that does **not** land says so in the sentence: *"that
  door's own report, `build/identity/doors/scripts-door-phase2.md` round 12, stays
  in the campaign directory and is not landed."* Advisory 2/3 attribution was
  corrected at the same time — advisory 2 is `records-door-143.md`'s, advisories 2
  and 3 are `code-door-manifest.md`'s.

## The window, the fill, the drafts

- **Window**: the two new paths join the EDITS case; `nedits` floor **17 → 19**;
  `py_compile` now covers all three Python files; and a new `PYRUB` block reads
  the rubric the way `door.py` will and refuses on **fewer than seven facts**, on
  **any** hard-coded six left in `door.py`, or on a meta line that does not name
  the effort — the defect class, guarded at the window. The header names both new
  files. `bash -n` passes.
- **FLOOR re-measured** by the prescribed method against a clean clone of `main`
  at **`a1b6a4f`**: the entry is **505 words**, no word repeated in a row, so
  **`FLOOR = 499`** and `FLOOR_MEASURED` names 505 and `a1b6a4f`. (It was 415/409
  at `d859d82`.) The log entry now names the `door.py` cure, all three sites, and
  the meta line.
- **Fill**: `BASE` pins **19** files (the two new ones at `main`'s
  `80fb1cf6…` and `a8bc3c0b…`); `STALESIX` is retired for `SIXSITES` (**3**, in
  `main`'s `door.py`) and `SIXLEFT` (**0**, in the staged copy — the fill refuses
  on anything but 0, and refuses if `main` ever reaches 0 first, which would make
  the banner's cure claim false); `METAEFFORT` refuses unless the staged meta
  line carries the effort; `TESTSOLD`/`TESTS` (**42 → 46**) with a refusal if the
  count does not grow.
- **Drafts**: the banner's *"the only code change"* is **deleted** — `door.py` is
  a second one — and the §4.7 paragraph gains **THE PROGRAM HAD THE COUNT
  HARD-CODED, AND THIS LANDING CURES IT**, naming all three sites, the new order,
  the meta line's `effort requested: …`, and the witness count. The land message
  carries the same in its register.

## The fill's dry run after the delta — still refusing on nothing

`ADDLINES` **223**, `DELLINES` **36**, `HUNKS` **33**, `EDITED` **19**,
`TOTALPATHS` **23**, `SITES` **17** (unchanged — neither new file names the
record), `FACTS` **7**, `SIXSITES` **3**, `SIXLEFT` **0**, `TESTS` **46**,
`MAINSHA` **`a1b6a4f`**. Exit 0. `--write` still not run.

Package now applied to a clean clone: **19 modified paths + 1 untracked**,
223/36 by `git diff --numstat`, 33 hunks; mirror holds; all three files compile;
`door.rubric()` returns **7** facts; **0** fixed-count sites; the meta line names
the effort.

## WHAT I COULD NOT VERIFY — the delta's own

1. **That a real `claude` prints what the fake prints.** Every test here drives a
   fake `claude` on `PATH`. The meta line's shape is `door.py`'s, but the field it
   reads (`modelUsage`) and the effort's absence from the harness JSON are read
   from `build/harness/research/*` and from `main`'s own comments, not from a live
   run made by me today.
2. **That the judge obeys the new order.** *"Run every check the mandate above
   lists, numbered as it numbers them."* is an instruction to a model. The tests
   witness that the sentence is in the brief and that no fixed number is; whether
   a judge then runs seven is the first CI run's evidence, not mine.
3. **`pytest` was not the runner.** CI's own invocation is not reproduced here;
   `unittest discover` is, on both pinned interpreters.
4. Everything in §5 above that is not superseded still stands, except §5.3's
   YAML note (unchanged — PyYAML is still absent) and §5.7, whose ordering
   assumption is now partly settled: **#144 has landed.**

## EVERY FILE THE DELTA CHANGED

| file | sha256 before the delta | sha256 after |
|---|---|---|
| `build/ruling/pkg/tools/door.py` | *(not in the package; `main:a1b6a4f` is `80fb1cf6f3e66fe0fa138490360e437164efbfa170abd745c74bdbc91cbd4278`)* | `881059326aedb4ed4a6d11a8817676499db2d9d46a3161c6c222f50ad2f4e0ea` |
| `build/ruling/pkg/packages/spine/tests/test_door_verdict.py` | *(not in the package; `main:a1b6a4f` is `a8bc3c0b94b024e321319c213f7b8bb2a364487991856854dcf647abfda8c315`)* | `85472bc040139915d1f51d4a23e598fe090f64d04c18f6554f598d55c3b79ca2` |
| `build/ruling/pkg/exchange/THE_HANDOFF.md` | `490e6f9b348555eaee450a0acf358eeb464643b169bd48035fb42ccee5bb8a26` | `08423801b8efb31e74cbf27ad7263a1224bddbe7c3c63dc1aeeb8c2957d1c83a` |
| `build/ruling/pkg/exchange/RULINGS_2026-09-08.md` | `a36cacab6078f05518672ce8565777f4b5ac043be9d55a15f5890da7ae70942f` | `19f23f3ab2ba880296bf43e6867b6204ad5c414f35c9b456d2414f95a59bec57` |
| `build/banner-ruling-draft.md` | `cb4934e33fd1c2945c06572fb60470bd11d07a8c171f540e8f607461996baa77` | `75a18561be9a70bb89e550a04645fcd884f0367cfdfa1a623a845e02e885e8d7` |
| `build/land-msg-ruling-draft.txt` | `e3b23dab6ce891349e201eb234597ca213d8e9efff98e68869edea8b08e704d4` | `e72aeb4289c34eaac1e9a8feea9239a5fcee55d938efa35db5ddeddf6a49c18a` |
| `build/fill-banner-ruling.py` | `6e284d0b65d998bd99c71e30b854ef2c60e6ff3d969d20851017e5137c146362` | `06acc5fbb82c884703a8e62a784b757d71c7b97022df8b99bc1cbe42187917a5` |
| `build/free-tree-window-ruling.sh` | `9460f76c4e77d266b4a3f221e45d0a932f10e4ba672f2e531856669fb57a321b` | `046f9faefea6669c96663437f3c0df87445751c2c4ccbbeed8abfb878a06f1f1` |
| `build/ruling/MAKER-REPORT.md` | `a21c4396a1a7664d597fe5f306bde685628c63544073ad0dca9acf0551e99cd8` | *this file* |

**Nine paths; two of them new to the package, which is now 20 files.** No
`__pycache__` under `build/ruling/` (`find` returns 0); the test runs were done
in a clone and under `PYTHONDONTWRITEBYTECODE=1` where they were not. The
founder's checkout was not written — it is on the `#144` landing branch and its
`main` is `a1b6a4f`.

MAKER DONE
