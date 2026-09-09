# BANNER DOOR — door-identity landing

Artifact: `/Users/deepankerseth/Work/libration-campaign/build/banner-door.txt`
Independent door. I did not write this banner. Read-only throughout.

## 0. PROVENANCE

- **Size** — `wc -c` = **6062 bytes**. Matches the stated 6,062. ✓
- **Digest** — `shasum -a 256` = `2325707ee18a9bd4627355bffcdb16a92a46dedd8280eff40afa418885dd54c3`.
  Begins `2325707e`. Matches. ✓
- **Snapshot** — `build/banner-door-as-doored.txt` **does not exist**
  (`ls: banner-door-as-doored.txt: No such file or directory`). Correct: no
  snapshot has been taken. ✓
- **Tip** — `git -C "…/Libration AI Platform" rev-parse --short HEAD` = **`00864bf`**
  (full `00864bf6b05cea62e7f317af1b4c13fdebf45959`). `git status --porcelain`
  emitted nothing: clean. Matches the stated tip. ✓
- **Bytes vs characters** — `wc -c` 6062, `wc -m` 6016. The file is non-ASCII
  (46-byte delta); every count below that could be confounded by this is taken
  in characters or by structural match, never by byte offset.
- 13 lines (7 paragraphs separated by blank lines; the .txt is unwrapped —
  one paragraph per line — so no de-wrapping is needed on this side. The draft
  `build/banner-door-draft.md` is `> `-quoted and IS de-wrapped before matching.)

## 1. THE NUMBERS — each re-derived independently

I re-ran `build/fill-banner-door.py` (no `--write`) and reproduced every
derivation by hand rather than trusting its output.

| Banner figure | Banner text | My measurement | Verdict |
|---|---|---|---|
| door.py lines | "`tools/door.py` (320 lines)" | `wc -l pkg/tools/door.py` = **320**; file ends in `\n` (`od -c` on last byte = `\n`), so newline-count = line-count, no off-by-one | ✓ |
| door.yml lines | "`.github/workflows/door.yml` (170 lines)" | `wc -l` = **170**; ends in `\n` | ✓ |
| test count | "(22 tests)" | `grep -cE '^[[:space:]]+def test_'` = **22**; `grep -cE '^def test_'` = **0** (no top-level tests the fill script's indented-only regex would miss). **Control: I ran the suite** — `Ran 22 tests in 5.107s / OK`, exit 0, with `env -u ANTHROPIC_API_KEY`. The collected count and the static count agree. | ✓ |
| files added | "3 files are added" | staged files under `pkg/` not present in `git ls-tree -r main`, excluding `evidence/doors/`: `tools/door.py`, `.github/workflows/door.yml`, `packages/spine/tests/test_door_verdict.py` = **3** | ✓ |
| door report | "with 1 door report under `evidence/doors/`" | staged files under `evidence/doors/` = **1** (`code-door-door-identity.md`) | ✓ |
| all NEW | (the brief's premise) | `REWRITTEN` = **0**; the fill script hard-`sys.exit`s if any staged file already exists on `main`, and it did not | ✓ |
| 7 paths | "**7 paths in all.**" | 4 staged files + `fix_plan.md` + `session/HANDOFF_LOG.md` + `evidence/doors/README.md` = **7**. All seven are named or implied in the banner's own first paragraph (3 added, 1 report, README re-derived, HANDOFF_LOG entry, "this banner is appended" → fix_plan.md). Split is enumerable and enumerated. | ✓ |
| doors 33→34 | *not stated in the banner* | fill script measures `DOORSBEFORE 33 / DOORSAFTER 34` but reports them as "measured but unused in the draft". Independently: `git ls-tree --name-only main evidence/doors/` `.md` minus README = 33. Nothing to contradict — the banner makes no 33→34 claim. | n/a |

**No placeholder survives.** `grep -E '__[A-Z][A-Z0-9_]*__'` over `banner-door.txt`
returns nothing (control: the same grep over `banner-door-draft.md` returns the
markers, so the instrument works).

---

## 2. BLOCKING GROUNDS

### G1. BLOCKING — "the amended ruling 5" does not exist. It is a draft the campaign's own file marks **"Not law"**, and whose stated precondition is that *this landing* be live and proven first.

**The banner's sentence, exact:**

> "…so once protection requires one approving review the maker's hand and the door's
> hand are distinct by construction — that is the substitute for the founder's live
> presence that **the amended ruling 5 names**."

**The measurement.**

- `grep -rn 'amended ruling'` over `/Users/deepankerseth/Work/Libration AI Platform`
  (excluding `.git/`) → **no match**. *Control:* `grep -c 'ruling 5' exchange/THE_HANDOFF.md`
  → **9**. The instrument is not blind; the phrase is absent.
- `exchange/RULINGS_*.md` on `main` = three files: `2026-09-02`, `2026-09-03`,
  `2026-09-05`. There is no `RULINGS_2026-09-08.md`.
- Ruling 5 as it actually stands, `exchange/RULINGS_2026-09-05.md:50-55`, verbatim:
  "THE ROLE OF ANY HARNESS — RULED: A SESSION UNDER HIS DIRECT COMMAND IS THE
  ACCOUNTABLE HAND, WHATEVER THE TOOL. … anything delegated, scheduled, or
  unattended stays report-only." **It names no substitute for his live presence.**
  It is the clause that *forecloses* one.
- The only text that names a substitute is
  `/Users/deepankerseth/Work/libration-campaign/build/ruling/RULING-5-AMENDMENT-DRAFT.md`.
  Its title is "**proposed amendment (DRAFT for the founder's ratification)**" and its
  first line is, verbatim:

  > "**Status: draft. Not law. Lands only after phase 2 is live and proven** — a rule
  > that points at a mechanism which does not yet exist is worse than the clause it
  > replaces."

  It is not in the repository. It is not ratified. It lists four preconditions
  ("What must be true before this lands"), of which **#1 is "The App exists"** — and
  this banner's own fourth paragraph states "**The App does not exist.**"

**Why this is blocking, not advisory.** The banner asserts in the present indicative
that an amended ruling 5 *names* something. It does not exist. The draft that would
become it refuses to be cited before this very landing is live and proven — so the
banner cites, as settled authority for the landing, a rule whose own stated
precondition is the landing. That is circular, and it is a claim about the CANON,
which is the category §4.7 check 3 exists to police. It lands in an append-only file
where a later reader has no way to discover that the ruling was never made.

**Not adjudicated by the carried code door.** `grep -niE 'amended ruling|ruling 5'`
over the 99,298-byte `code-door-door-identity.md` → **zero hits** across all four
rounds. This ground is new here; I am not re-litigating a ruling.

**Note, not a second ground:** the same phrase is at `door.yml:15`, so the banner is
faithful to the package. The package is wrong too. Curing the banner without the
workflow comment leaves the falsehood in the landed tree.

---

### G2. BLOCKING — "No dependency beyond `httpx`, already pinned" describes the PRE-CURE workflow. The staged `door.yml` installs **five** packages, and the carried code door marked this exact claim **FALSE**.

**The banner's sentence, exact:**

> "No dependency beyond `httpx`, already pinned."

(Paragraph "WHAT THIS DOES NOT TOUCH".)

**The measurement.** `.github/workflows/door.yml:82-87`, the staged file:

    - name: Install toolchain
      run: |
        python -m pip install --quiet "psycopg[binary]==3.3.4" \
          "fastapi==0.141.1" "uvicorn==0.52.0" "procrastinate==3.9.0" \
          "httpx==0.28.1"

**Five** packages, not one. The workflow's own comment at `:76-81` says why, and
repudiates the banner's sentence in as many words:

> "the seam imports the spine (runs.py needs pydantic, which fastapi brings), so the
> install is the SAME LINE ai-code-gates.yml uses — D-081.4 … **A code door found an
> earlier version installing httpx alone, which could not import the seam at all.**"

**The carried code door's own record.** This is its round-1 BLOCKING finding 1 —
"the door cannot run at all in CI: the seam needs `pydantic`, and the workflow
installs only `httpx`" — and its round-1 universals table, row **U14**, reads:

> `| U14 | "which needs only httpx" | door.yml:68-69 | … | **FALSE** — finding 1 |`

After the cure, the same door restated the law correctly at round 3:
"**No dependency beyond the line `ai-code-gates.yml` already runs.**" The banner
carries the round-1 sentence ("no dependency added beyond the already-pinned
`httpx`", report line 645) that described the file **before** the cure.

**Verified separately:** the staged install line is **byte-identical** to
`ai-code-gates.yml:60-62` — `diff` of the two three-line spans is empty. So the
correct sentence was available and measured; the banner states the superseded one.

**False, not unverifiable.** BLOCKING.

---

### G3. BLOCKING — "the two decisions the program makes itself" is the count a code door raised as a BLOCKING ground and the package cured to **three**. The banner reverts it; the commit message and the generated log entry say **one**.

**The banner's sentence, exact:**

> "`test_door_verdict.py` drives **the two decisions the program makes itself** —
> reading the last line, and mapping it to an exit code — 22 tests, no database, no
> container, no network, no key."

**The measurement — the artifact's own first paragraph**,
`packages/spine/tests/test_door_verdict.py:3-8`:

> "`tools/door.py` makes **THREE** decisions of its own, counted by a code door after
> an earlier version of this docstring said two: reading the model's last line
> (`parse_verdict`), mapping what it read to an exit code (`exit_code`), and — the one
> that was unwitnessed — **what `main()` does when the reading is `None`**. A mutant
> that returned 0 on that branch approved on nothing and this suite stayed green."

The carried code door raised this as **R2-2, BLOCKING**: "That short-circuit is a
third decision, and it is the one that can approve. … The witness's own docstring
states the population as two … **Counted, the population is three.** The third has no
witness." Verified cured at round 3 ("✅ R2-2 … VERIFIED by mutation").

**The third decision is not a footnote — it is a quarter of the suite.** Tests per
class, counted:

| class | tests |
|---|---|
| `VerdictIsTheLastLineExactly` (decision 1) | 5 |
| `TheExitMapIsTheProgramsOwn` (decision 2) | 2 |
| **`TheRealReplyPathThroughAFakeSeam`** (decision 3 — `main()` on a `None` reading) | **5** |
| `EveryDrivenFailurePathExitsTwoWithAReport` | 10 |
| total | **22** |

**Five of the banner's own 22 tests** exist for the decision the banner says the
program does not make — and it is the only one of the three that could produce a
false APPROVE.

**Self-consistency, mandate item 6 — four artifacts, three counts:**

| artifact | count |
|---|---|
| `packages/spine/tests/test_door_verdict.py:3` (the package) | **three** |
| `build/banner-door.txt` (this banner) | **two** |
| `build/land-msg-door.txt` (the commit message) | "the **one** decision the program makes itself" |
| `build/free-tree-window-door.sh:100-101` (the generated `HANDOFF_LOG.md` entry) | "witnesses the **one** decision the program makes itself" |

Three of the four disagree with the package, and no two of the three agree with each
other. The commit message and the log entry are outside my verdict's reach, but the
banner is not, and it lands into an append-only file beside them.

**False, not unverifiable.** BLOCKING.

**The banner also contradicts itself on this count.** Paragraph 3, exact:

> "Then it makes **the one decision that is its own**: the reply's **last line**, exactly."

Paragraph 11, exact:

> "…drives **the two decisions the program makes itself** — reading the last line, and
> mapping it to an exit code…"

One banner, two counts, eight paragraphs apart, and the package says three.

---

### G4. BLOCKING — "Both proposals must pass this door" is the clause the landed workflow's own header repudiates in as many words, and which the carried code door found false.

**The banner's sentence, exact:**

> "A maker with write access can propose a change to `door.yml` or a new workflow that
> reads the secrets… **Both proposals must pass this door**, which closes the loop
> against carelessness."

**The measurement — `door.yml:24-29`, the file this banner lands:**

> "On a `pull_request` event GitHub runs the workflow FROM THE PULL REQUEST'S OWN REF,
> so a pull request that edits this file is judged by its edited copy, not by the
> landed one — a code door corrected an earlier version of this comment that claimed
> the landed door would judge such a proposal. **It would not.**"

The banner's population is explicitly **two** — a change to `door.yml`, and a new
workflow. For the second member the claim holds. For the **first** it is false: the
proposal does not pass this door, it replaces this door for its own run.

**The carried code door's finding 11**, verbatim heading:

> "ADVISORY — 'that proposal must itself pass this door' is false: for a
> `pull_request` event the workflow that runs is the one in the pull request"

and its body: "The proposal does not pass the door; it replaces it for its own run.
The loop is not closed — it is short-circuited." It recommended the clause be
replaced. The cure landed in the header above; the code door verified it at round 3
("**R1-11** the workflow header now states the truth"). The banner states the
pre-cure clause — and strengthens it, from "that proposal" to "**Both** proposals".

**The code door's hedge, carried verbatim as required:**

> "I could not execute this on GitHub. It follows from GitHub's documented
> workflow-resolution rule for `pull_request`, not from a measurement I performed
> here. Carry that hedge."

**I did not execute it on GitHub either.** So the ground is not "I measured GitHub and
the banner is wrong". The ground is: **the banner asserts the opposite of what the
file it lands says about itself**, and of what the door carried beside it found. That
contradiction is measured, and it is blocking. Same shape as G2 — a pre-cure sentence
carried past its cure.

Note the code door's own reason this matters beyond intent, which applies directly
here: "the very first follow-up pull request — the one that fixes findings 1 and 3 by
editing `door.yml` — will be judged by its own edited copy rather than the landed one.
**That is drift, not hostility**, and the disclosure as written does not cover it."

---

### G5. BLOCKING — "every failure the program can meet … is exit 2 with its reason in the report" is a universal the package explicitly declines to claim, and it is false on two independent readings.

**The banner's sentence, exact (last item of the list opened by "Each strictness fails
when removed:"):**

> "…and **every failure the program can meet** — no key, an absent commit, a rubric it
> cannot find — **is exit 2 with its reason in the report**, never exit 1, because exit
> 1 is posted as REQUEST_CHANGES and a transport failure must not read as a refusal of
> the records in the founder's name."

The three named examples are all true; I drove two of them. The universal is not.

**Reading (i) — as a claim about the witness** (its grammatical frame: the last item in
a list of what "fails when removed"). The test file's own docstring,
`test_door_verdict.py:14-23`:

> "The failure paths that funnel through `could_not_judge` are **ten sites** in
> `door.py`… **This file drives eight of them**… the unreadable rubric file and the
> import failure are **not driven here, and that is said rather than claimed.** A code
> door counted nine in an earlier version of this paragraph and found the tenth."

Eight of ten. The package went out of its way to *decline* the very universal the
banner asserts, and says so in the sentence "**that is said rather than claimed**".

**Reading (ii) — as a claim about the program.** "exit 2" and "never exit 1" hold —
I verified every `CouldNotJudge` path routes through `could_not_judge` → `exit_code(None)`
→ 2, plus `main`'s catch-all (`:303`) and the `__main__` wall (`:318-320`). But "**with
its reason in the report**" is false on a member the suite itself drives:
`test_an_unwritable_output_exits_two_not_one` (`:341-348`), whose own comment reads
"The one failure that cannot write its own explanation must still not exit 1." At
`door.py:275-281` `could_not_judge` catches `OSError` on the write and prints to stderr
instead. **door.py hedges this exactly, in its own docstring at `:32-33`:**

> "its reason is written into the report **when the report can be written at all**"

The banner drops that hedge and states the universal flat. A door's hedge that does not
survive relay into the banner is the failure mode this campaign has a rule for.

**False under both readings, and the package supplies the correct wording under each.**
BLOCKING.

---

## 3. ADVISORY GROUNDS

### A1. ADVISORY — "the `secrets` context is read once into a job-level `env`". It is read at **four** sites, six references.

> "the `secrets` context is read once into a job-level `env`, every step is conditioned
> on it, and the job is green with no verdict."

Measured, `door.yml`:

| line | reference | where |
|---|---|---|
| 60 | `secrets.DOOR_APP_ID`, `secrets.DOOR_APP_PRIVATE_KEY`, `secrets.ANTHROPIC_API_KEY` | **job-level `env`** (the gating read) |
| 103 | `secrets.ANTHROPIC_API_KEY` | step `env` (Judge) |
| 130 | `secrets.DOOR_APP_ID` | `with:` (Mint the door's token) |
| 131 | `secrets.DOOR_APP_PRIVATE_KEY` | `with:` (Mint the door's token) |

Four sites, six references. The **gating** read is genuinely once, which is the sense
the workflow's own comment carries (`:57-58`: "read it once here into env, which is").
Advisory rather than blocking because that sense is available and the workflow supplies
it — but the sentence as written reads as "the secrets context is read once", full
stop, and *where a private key is read* is exactly the security-relevant fact this
landing exists to establish. One word ("read once into a job-level `env` **for the
gate**") closes it.

### A2. ADVISORY — "The exit map is imported from `door.py`, never retyped in the test."

`test_door_verdict.py:177` types the map out:

    self.assertEqual(self.door.EXIT, {"SAFE": 0, "REFUSED": 1})

Every *expectation* in the suite is computed by calling `door.exit_code`, so nothing
shadows the map — :177 is a **pin**, not a second copy, and the property the sentence
defends (change `door.EXIT` and the suite goes red) holds. But "never retyped in the
test" is, read literally, contradicted by that line. The package's own docstring makes
the same claim, so the banner is faithful to it; I record the measurement rather than
charging it.

### A3. ADVISORY — the headline says "THE JUDGING HALF LANDS"; the posting half lands too.

`door.py:11-12` fixes the vocabulary: "**This program is the judging half.** The
workflow that runs it (`.github/workflows/door.yml`) is **the posting half**." Both
land in this package. The headline's own trailing clause ("SILENT UNTIL THE FOUNDER'S
SECRETS EXIST") and paragraph 1's enumeration prevent a reader from being misled about
*what* lands, so this is vocabulary, not fact. Paragraph 1's closing phrase — "the half
a hand can build before the App exists" — is a third, different sense of "half".

### A4. ADVISORY — not a banner defect, but it sits inside a document the banner cites by name.

`build/identity/RUNBOOK.md`, step 4's optional trailer: "the model the door judges with
defaults to **`claude-opus-5`** inside `tools/door.py`." The staged `door.py:62` reads
`MODEL_DEFAULT = "claude-opus-4-8"` (the D-015 pin, which I verified at
`DECISIONS.md:625-626`: "escalation tier = claude-opus-4-8, pinned"). The banner's
citation of RUNBOOK steps 1–4 is itself **exact** (see §4 below); this line is a
separate staleness in the cited file, which does not land. Flagged so it is not lost.

### A5. Measured, not charged — `on.pull_request.types` omits `edited`.

The banner's "runs on every pull request that is not a draft" is TRUE: the job carries
`if: github.event.pull_request.draft == false` and the four types
(`opened, synchronize, reopened, ready_for_review`) cover every non-draft pull
request's life. Recorded only because the PR **body** enters the door's brief and an
`edited` body after the last run is not re-judged. The banner does not claim otherwise.

---

## 4. WHAT HOLDS — the claims I attacked and could not break

Recorded so the cure does not disturb them, and so the split beneath my verdict is
enumerable rather than asserted.

**The code.**

1. **"`RECORDS SAFE` exits 0; `RECORDS REFUSED` exits 1; anything else … exits 2, and 2
   never approves."** TRUE, end to end. `parse_verdict` (`:187-197`) returns only
   `"SAFE"`, `"REFUSED"` or `None`; `exit_code` (`:200-202`) is `EXIT.get(verdict, 2)`
   with `EXIT = {"SAFE": 0, "REFUSED": 1}`. In `door.yml:141-145` the shell maps `0)`→
   APPROVE, `1)`→REQUEST_CHANGES, `*)`→COMMENT — so 2 posts a COMMENT and the final step
   (`:166-169`) exits 1 on it. **No path from a 2 to an APPROVE exists.** I drove the
   fake-seam class: `TheRealReplyPathThroughAFakeSeam`, 5 tests, all green, covering a
   SAFE reply, a REFUSED reply, a verdict with trailing text, empty/whitespace/JSON
   replies, and a raising call.
2. **The four named exit-2 cases.** A missing line, a verdict followed by more text,
   "SAFE with a defect", and JSON — all verified by driving them.
   `"SAFE with a defect" in four spellings never approves`: `:150-156`, exactly **four**
   tails. Population counted, count correct.
3. **"the six checks of §4.7 read from `exchange/THE_HANDOFF.md` at run time so the
   rubric cannot drift"** — `rubric()` (`:107-123`) opens the file and regex-extracts
   §4.7, raising if the heading moved. `exchange/THE_HANDOFF.md:1113` is
   "### 4.7 What a records door checks" and carries exactly **six** numbered checks.
   **I drove it:** a throwaway repo with a stand-in §4.7, `--dry-run` → exit 0, brief
   contains the stand-in rubric verbatim, contains the diff, states the tip, and
   contains no report section. "`--dry-run` … proves the brief is written with the
   rubric read from the canon and no call made" — TRUE, verified by my own run.
4. **"writes that brief to a file **before** the call … and writes the report after"** —
   `:288-290` then `:296-299`. TRUE. §4.10 does carry the checkpoint rule this rests on
   ("write findings to the file as they are found, not at the end").
5. **"§5.1's budgets on the socket"** — `provider.py:107-119`'s own docstring:
   "`first_progress_seconds` / `hard_timeout_seconds` **are §5.1's budgets**". door.py
   passes both plus `max_tokens`. TRUE.
6. **"the system and user turns kept apart to the wire per ruling C5-3"** — C5-3 is real
   (`PROMPTS_RATIFICATION.md:249,266`: "C5-3 built `Prompt` + `_turns` + a top-level
   `system`"); door.py passes `Prompt(system=…, user=…)`. The code door measured the wire
   boundary itself at R4-3. TRUE.
7. **"§4.6 says a verdict of 'SAFE with a defect' is not a landing"** — §4.6 (`:1093`)
   verbatim: "A door verdict of 'SAFE with a defect' is not a landing: cure the defect
   and re-door." TRUE.
8. **"`git log` is given a two-dot range where `git diff` is given three"** —
   `door.py:142`: `diff_range, log_range = f"{base}...{head}", f"{base}..{head}"`. TRUE.
   **"a three-commit repository in the witness tells the two apart"** — `:306-339` builds
   C0/C1/C2, exactly three commits. TRUE.
9. **"Every untrusted value enters through `env:` and a file; no `run:` line interpolates
   `github.event` directly."** Population counted: **16** `${{ }}` expressions across 15
   lines. **Zero** fall inside any `run:` block. *Instrument disconfirmed:* I planted one
   `${{ github.event… }}` inside the Judge step's `run:` block and the detector reported
   it at line 108; against the real file it reports NONE. This also reproduces the
   carried code door's independent round-3 count ("16 of 16 `${{ }}` expressions outside
   every `run:` block"). TRUE.
10. **"every step is conditioned on it"** — population **10 steps**, **10** `if:`
    clauses, every one on `env.DOOR_CONFIGURED` (nine `== 'true'`, one `!= 'true'` for
    the say-so step; one of the nine additionally `always() &&`). **10 of 10.** TRUE, and
    "the job is green with no verdict" follows: unconfigured, only the echo runs.
11. **"this job posts nothing without the secrets"** — the posting step (`:133-159`) is
    gated `== 'true'`. TRUE.
12. **"with the full report kept as a run artifact"** — `:113-121` uploads
    `door-transcript.md` and `door-report.md`. TRUE, and a real contrast: the review body
    is `head -c 60000` (`:156`).
13. **"a diff over the cap is exit 2 with the reason and not a truncated brief"** —
    `:146-149` raises rather than truncating; `:247-258` asserts the report says "over
    the" and does **not** contain `+changed`. TRUE.
14. **"22 tests, no database, no container, no network, no key"** — I ran it:
    `Ran 22 tests in 5.107s`, `OK`, exit 0, `env -u ANTHROPIC_API_KEY`. No DB, no
    container, no socket; the fake seam is installed into `sys.modules`. The fake-seam
    children do set `ANTHROPIC_API_KEY="not-a-real-key-and-never-sent"` — a placeholder,
    never sent. Accepted in the package's own and the code door's identical sense.
15. **The install is byte-identical to `ai-code-gates.yml`** — `diff` of `door.yml:85-87`
    against `ai-code-gates.yml:60-62` is **empty**. (The banner does not make this claim;
    see G2, where it makes the contradictory one.)
16. **"its `ai-review` job, which echoes a rubric and calls nothing"** —
    `ai-code-gates.yml:164+`: one `run:` step whose body is three `echo`s and the comment
    "Wire your reviewer agent here". It calls nothing. TRUE.

**The canon, measured live and read-only.**

17. **"`enforce_admins` is true"** — `gh api repos/librationhq/platform/branches/main/protection`
    → `"enforce_admins":{…,"enabled":true}`. TRUE.
18. **"the repository has one collaborator"** — `gh api …/collaborators` → **1**,
    `DeepankerSeth` (admin). TRUE.
19. **"Branch protection is not changed here"** — `required_pull_request_reviews` is
    **absent** from the live protection payload, and none of the seven paths touches it.
    TRUE. The banner's conditional framing ("*once* protection requires…", "that
    *follows* a proof… and a tested rollback, in that order") matches
    `DESIGN.md`/`RUNBOOK.md` steps 6→7→8 exactly, including the reason ("flipped first,
    `main` would be unmergeable by everyone, the founder included").
20. **"No path in §22's sealed set"** — §2.1 lists **twelve** sealed paths including
    `.github/workflows/ai-code-gates.yml`. None of the seven landing paths is among them,
    and `free-tree-window-door.sh:54-60` enforces it path by path with a
    `test -e`-on-the-sealed-path guard (§4.10's "a rule naming a path that does not exist
    protects nothing"). TRUE.
21. **"Nothing under `sheets/` or the founder's lanes"** — the window refuses anything
    outside four directories (`.github/workflows/`, `tools/`, `packages/spine/tests/`,
    `evidence/doors/`) and separately refuses a non-empty `sheets/`. TRUE.
22. **"whose README is re-derived because it counts its own contents"** — the generator
    re-derives `n` from `os.listdir` and refuses on an unclassifiable or provenance-
    undeclared file. `git ls-tree --name-only main evidence/doors/` → 33 `.md` excluding
    README; +1 = 34. TRUE.
23. **"`build/identity/RUNBOOK.md`, steps 1 to 4"** — the banner's four items map exactly,
    in order: **1** Create the App · **2** Generate the private key · **3** Install the App
    on `platform` · **4** Set the three secrets. TRUE.
24. **"mechanical against accident and drift, not against intent"** — this is the sentence
    `DESIGN.md` *demands*: "Do not let this file, or any banner drawn from it, claim more
    than that." The banner carries it. Held.

**Carried, not verified.**

25. **"GitHub will not let a pull request's author approve it."** A platform fact. **I
    could not verify it** — verifying it means opening a pull request and attempting an
    approval, which is outside a read-only door's reach and outside this repository. It
    is consistent with GitHub's documented behaviour and is stated identically in
    `DESIGN.md` ("an author may never approve their own pull request") and in the
    amendment draft. I carry it; I did not measure it. Separately, whether a **GitHub
    App's** review satisfies `required_approving_review_count` is, per `DESIGN.md`, "an
    empirical question the documentation does not settle" — and the banner correctly does
    not assert it, deferring to the throwaway proof (paragraph 7).
26. **"a GitHub App, no seat"** — carried from `DESIGN.md` ("Apps do not consume
    enterprise licences"). Not independently measured.

---

## 5. THE STRIP RULE — checked as a universal

`grep -niE 'earlier draft|a door refused|refused a draft|this hand|snapshot|the
coordinator|coordinator|refus(ed|al) a|prior round|previous banner|re-?draft|round
[0-9]|my hand|the maker wrote'` over `banner-door.txt` → **no match** (exit 1).
*Control:* the same sweep over `code-door-door-identity.md` → **48 lines**. The
instrument is not blind.

I then read all seven paragraphs sentence by sentence for the *shape* rather than the
tokens. **No sentence's subject is a draft, a door's refusal of a draft, or the
coordinator's conduct.** The banner narrates the landing throughout.

**References to the review — the population is two, and one is permitted.**

- Paragraph 11: "**The code door's report** carried beside this landing names two
  places where that witness is still thin…" — this is the one permitted citation:
  the carried report, cited for what it examined and what it says. In bounds.
- Paragraph 13: "**The code door's report** on this package lands beside it under
  `evidence/doors/`, written by that door to the path it was dispatched with." — the
  subject is the report, but the predicate is *where a landing file goes*, not what the
  review found. It describes one of the seven paths. **In bounds**, and I record it
  rather than pass over it silently: it is the only sentence that comes close.

Nothing else in the banner attributes anything to a door.

---

## 6. THE ATTRIBUTION — §4.7.3, checked against the report's own words

The banner's one attribution, exact:

> "The code door's report carried beside this landing names two places where that
> witness is still thin — **the full-diff call's range and the range the brief cites in
> prose** — both of which would refuse a clean landing rather than clear a dirty one;
> neither is cured here, and the report says why it did not hold on them."

Against `code-door-door-identity.md`, ROUND 4 ACCOUNTING, verbatim:

> "They are places where a future edit would go unnoticed: **the full `git diff` call's
> range, and the range the brief cites in prose. Both would refuse a clean landing
> rather than clear a dirty one.** I record them so the next hand knows where the suite
> is thin… but neither is a ground to hold the landing on, and I will not manufacture
> one."

Item by item:

| banner clause | report | verdict |
|---|---|---|
| "names two places" | Round 4: "Advisory: **2 new** (R4-1, R4-2)"; blocking **0** | ✓ count correct |
| "the full-diff call's range" | **R4-1** heading: "the full `git diff` call's range is the one of the three that has no witness" | ✓ near-verbatim |
| "the range the brief cites in prose" | **R4-2** heading: "the alias `rng` feeds the brief's prose and is unwitnessed" | ✓ the report's own accounting phrases it exactly this way |
| "where that witness is still thin" | "so the next hand knows where **the suite is thin**" | ✓ |
| "both of which would refuse a clean landing rather than clear a dirty one" | "**Both would refuse a clean landing rather than clear a dirty one.**" | ✓ verbatim |
| "neither is cured here" | I checked the package, not the report: `grep 'deleted file mode' test_door_verdict.py` → **no match** (R4-1's recommended one-line cure absent); `door.py:151` still `rng = diff_range`, `:171` still interpolates `{rng}` (R4-2 absent) | ✓ **true, and independently measured** |
| "the report says why it did not hold on them" | R4-1 carries a section headed "**Why advisory and not blocking**"; the accounting says "neither is a ground to hold the landing on, and I will not manufacture one" | ✓ |

**The attribution is accurate, complete, and does not overstate the report.** It is the
one thing in this banner I found nothing to say against. The report's verdict is `SAFE`
(final line), reached over four rounds, and the banner does not claim more than that.

---

## 7. SELF-CONSISTENCY — banner vs commit message vs generated log entry vs window vs package

| fact | banner | `land-msg-door.txt` | generated `HANDOFF_LOG` entry | window / package |
|---|---|---|---|---|
| path count | "**7 paths in all**" | "**Seven** tracked paths change" | — | `EXPECTED_DIRTY=$((n + 3))` → 4+3 = **7**, derived, never typed | ✓ agree |
| the three added files | named | named | named | ✓ | ✓ agree |
| silent until secrets | yes | yes | yes | `door.yml` gates 10/10 steps | ✓ agree |
| decisions the program makes itself | **two** | **"the one decision"** | **"the one decision"** | `test_door_verdict.py:3`: **THREE** | ✗ **G3** |
| dependency | "No dependency beyond `httpx`" | "no dependency beyond httpx, already pinned" | — | `door.yml` installs **five** | ✗ **G2** |
| "amended ruling 5" | asserted | — | — | `door.yml:15` asserts it; repo has none | ✗ **G1** |
| both proposals pass the door | "**Both** proposals must pass this door" | "both must pass this door" | — | `door.yml:27-29`: "**It would not.**" | ✗ **G4** |
| draft PRs | "every pull request **that is not a draft**" | "on every pull request" (qualifier dropped) | — | `if: …draft == false` | banner is the accurate one |

**A cure to the banner alone does not close G1, G2 or G4.** The "amended ruling 5"
phrase is also at `door.yml:15` — a file that lands. "No dependency beyond httpx" is
also in `land-msg-door.txt`, which becomes the commit message. The decision count is
wrong in three places, differently. Whatever is done here has to be done in the tree
and in the message too, or the landing carries the falsehood past the banner.

---

## 8. ACCOUNTING

**Provenance.** 6,062 bytes ✓. sha256 `2325707e…c54c3` ✓. No
`build/banner-door-as-doored.txt` exists ✓ (correct — the snapshot is copied only after
a SAFE verdict, and `free-tree-window-door.sh:44-51` refuses to land without it and
refuses again if it differs from the banner by a byte). Tip `00864bf`, clean ✓.

**Numbers.** 10 derivations re-run by hand and cross-checked against
`fill-banner-door.py`: 320, 170, 22, 3, 1, 0-rewritten, 7. **Every one holds.** The test
count was checked three ways — static indented `def test_` (22), static top-level
`def test_` (0, so the fill script's indented-only regex misses nothing), and the
suite's own collected count (`Ran 22 tests`). No placeholder survives (control: the
draft still carries six). **I found no wrong number in this banner.**

**What went wrong is not arithmetic. It is four sentences carried past their cure and
one universal the package refused to make.** G2, G3 and G4 are each a pre-cure claim
that survived into the banner after the code door had found it, the maker had fixed the
code, and the fixed file said the opposite in its own comments. G1 is a citation of a
ruling that does not exist. G5 is a universal the package explicitly declined ("that is
said rather than claimed").

**Counted:**

- **BLOCKING: 5** — G1 (canon: "the amended ruling 5" is a draft marked *Not law*),
  G2 (five packages, not `httpx` alone; the code door marked this claim FALSE),
  G3 (two decisions, when the package says three and the banner elsewhere says one),
  G4 ("Both proposals must pass this door", which `door.yml`'s own header repudiates),
  G5 ("every failure … with its reason in the report", false on two readings).
- **ADVISORY: 5** — A1 (secrets read at four sites), A2 (`EXIT` pinned as a literal at
  `:177`), A3 ("judging half" vs the package's two-halves vocabulary), A4 (RUNBOOK's
  stale `claude-opus-5`), A5 (`edited` not in `on.pull_request.types`).
- **Could not verify, carried and named as such: 2** — the GitHub author-approval rule
  (item 25) and the no-seat property of Apps (item 26). Both are carried in the code
  door's hedge style; neither is charged as a ground.
- **Held under attack: 26 claims** enumerated in §4, including every claim the mandate
  named for the code and for the canon, two of them driven by running the program.

**What I got wrong and corrected mid-pass.** My first `${{ }}` count was **15**, taken
by lines, and it disagreed with the carried code door's **16**. Counting *expressions*
rather than lines gives 16 — `door.yml:117` carries two on one line. I was wrong; the
report was right. I then disconfirmed the run-block detector with a planted positive
before trusting its zero.

**What I did not do.** I ran no DB suite and edited nothing. I did not exercise GitHub's
review API. I did not re-run the code door's 25-mutation battery — I checked its two
disclosed survivors against the package by hand and confirmed both are uncured, which is
what the banner says.

**The rule this verdict turns on.** §4.6: *a verdict of "SAFE with a defect" is not a
landing.* Five blocking grounds stand. Three of them are the banner telling the founder
the opposite of what the file beneath it says about itself, and one is a citation of a
rule that was never made. This banner goes into a file that can never be edited.

**ROUND 1 VERDICT — BANNER REFUSED** *(superseded by ROUND 2 below; recorded, not withdrawn)*

---
---

# ROUND 2

## R2.0 PROVENANCE

- **Size** 6,815 bytes ✓ (`wc -m` 6,761 — non-ASCII, so no count below is taken by byte offset).
- **Digest** `89135b82d8ef13e4e72f24ab052a5005cfc97c2c15087f673924cd6d314d3145` — begins `89135b82` ✓.
- **`build/banner-door-as-doored.txt` still does not exist** ✓ — correct; no snapshot has
  been taken, and `free-tree-window-door.sh:44-51` refuses to land without one.
- **Tip** `00864bf`, `git status --porcelain` empty ✓. I edited nothing.
- **Read-back, wrap-safe.** I de-quoted `banner-door-draft.md` (`^\s*>\s?` stripped) and
  joined every paragraph on both sides, then compared paragraph by paragraph: **7 paras
  each**, and the *only* differences are the two paragraphs carrying substituted
  placeholders (¶0: `__PKGNEW__`/`__DOORLINES__`/`__WFLINES__`/`__NEWDOORS__`/`__TOTALPATHS__`;
  ¶5: `__TESTCOUNT__`). Paragraphs 1, 2, 3, 4 and 6 are **character-identical**. Nothing was
  mangled in the fill. No placeholder survives in the `.txt` (control: the draft still
  carries six).

**Package state.** `door.yml` sha256 `35aaef81f9ce…` ✓ matches the stated new digest;
**171 lines**. The other three are unchanged: `door.py` 320 lines, `test_door_verdict.py`
22 tests, and `code-door-door-identity.md` sha256 `430300de…` — **byte-identical to the
report I read in round 1**, so the attribution I verified then still stands on the same
bytes.

**WFLINES re-derived, as asked.** `wc -l pkg/.github/workflows/door.yml` = **171**; the
file ends in `\n`, so no off-by-one. `fill-banner-door.py` independently prints
`WFLINES 171`. The banner says "(171 lines)". ✓ Every other number re-derived unchanged:
320 / 22 / 3 / 1 / 7.

**I did not take "comment-only" on trust.** Rather than diff against a copy I do not
hold, I re-ran every workflow measurement against the *current* bytes: **10 steps, 10
`if:` clauses** (all on `env.DOOR_CONFIGURED`), **16 `${{ }}` expressions**, **4 sites**
reading the `secrets` context, and the install line **byte-identical** to
`ai-code-gates.yml:60-62` (`diff` empty). All identical to round 1. The run-block
detector was re-disconfirmed on the new bytes: planted positive found at line 111, real
file **NONE**. The witness re-run on current bytes: `Ran 22 tests in 4.571s`, **OK**.

---

## R2.1 THE FIVE GROUNDS, VERIFIED AT EVERY SITE I NAMED

### ✅ G1 — "the amended ruling 5". **CURED, at both sites.**

Banner ¶5 now: "…that is the substitute for the founder's live presence that **the
amendment to ruling 5 — drafted, not yet law, and put to the founder only after this
identity is proven live — will name**."

Checked against `build/ruling/RULING-5-AMENDMENT-DRAFT.md`: title "proposed amendment
(DRAFT for the founder's ratification)"; first line "**Status: draft. Not law.**" The
banner now says *drafted*, says *not yet law*, and moves the verb to the future ("**will**
name"). The round-1 defect — asserting in the present indicative that an amended ruling 5
exists and names something — is gone. `grep -niE 'amended ruling'` over the banner → **no
match**.

**Second site verified.** `door.yml:14-16` now reads: "That is the substitute for the
founder's live presence that the amendment to ruling 5 — drafted, not yet law, put to the
founder only after this identity is proven live — will name." Cured in the file that
lands, not only in the banner.

*Advisory, not a ground:* the draft's precondition attaches to **landing** ("Lands only
after phase 2 is live and proven"), and the draft records that the fork was **already**
put to the founder ("The founder chose this shape on 2026-09-08 from three put to him"),
so what awaits the proof is ratification, not the putting. "Put to the founder only
after…" is a slight re-aim of that precondition. It does not assert the ruling exists,
which was the whole of the blocking ground, and "drafted, not yet law" leaves a reader in
no doubt. Recorded, not charged.

### ✅ G2 — "No dependency beyond `httpx`". **CURED, at both sites, and the new claim is TRUE.**

Banner ¶13 now: "**No dependency the spine does not already declare: the workflow installs
the same five pinned packages `ai-code-gates.yml` does**, because the provider seam imports
the spine and the spine needs them."

Both halves measured:

- **"the same five … `ai-code-gates.yml` does"** — `diff` of `door.yml`'s install span
  against `ai-code-gates.yml:60-62` is **empty**, and the span names exactly **five**
  packages: `psycopg[binary]==3.3.4`, `fastapi==0.141.1`, `uvicorn==0.52.0`,
  `procrastinate==3.9.0`, `httpx==0.28.1`. ✓
- **"No dependency the spine does not already declare"** — a universal, so I counted the
  population. `packages/spine/pyproject.toml` declares **all five, at the same pins**:
  four under `[project] dependencies` and `httpx==0.28.1` under
  `[project.optional-dependencies] test`. Five of five declared. ✓ *(Recorded for
  precision, not charged: `httpx` is declared as a **test extra**, not a runtime
  dependency. The banner says "declare", not "declare as a runtime dependency", and the
  install is the line the repository already runs — so the claim holds as written.)*

The round-1 wording is gone from the banner **and** from `land-msg-door.txt`, whose last
paragraph now reads "no dependency the spine does not already declare — the workflow
installs the same five pinned packages ai-code-gates.yml does." Both cured.

### ✅ G3 — the decision count. **CURED, at all three sites, and it now matches the package word for word.**

| site | round 1 | now |
|---|---|---|
| banner ¶3 | "the **one** decision that is its own" | "the decisions that are its own — **three**, and the witness counts them — the first of which is reading the reply's **last line**, exactly" |
| banner ¶11 | "the **two** decisions" | "the **three** decisions the program makes itself — reading the last line, mapping it to an exit code, and what it does when the reading is nothing" |
| `land-msg-door.txt` | "the **one** decision" | "the **three** decisions the program makes itself — reading that last line, mapping it to an exit code, and what it does when the reading is nothing — and fails without their strictness" |

Against the artifact, `test_door_verdict.py:3-8`: "makes **THREE** decisions of its own …
reading the model's last line (`parse_verdict`), mapping what it read to an exit code
(`exit_code`), and … **what `main()` does when the reading is `None`**." **Same count,
same three, same order.** The banner's "the first of which is reading the reply's last
line" is correct — `parse_verdict` is first in the package's own ordering.

"and the witness counts them" is a reference to the test file, not an attribution to a
door, so it stays inside the strip rule. The internal contradiction I found in round 1
(¶3 vs ¶11) is resolved: both now say three. `grep -niE 'the two decisions|the one
decision'` over all three artifacts → **no match**.

### ✅ G5 — "every failure the program can meet". **CURED. The universal is now scoped, counted, and hedged.**

Banner ¶11 now: "…and **each failure the witness drives** — no key, an absent commit, a
rubric it cannot find, a call that raises, an output it cannot write — is exit 2, never
exit 1, **with its reason in the report when the report can be written at all**; **the
program has ten such failure sites, the test drives eight and names the two it does not**."

Three separate repairs, each verified:

1. **Scope.** "every failure the program can meet" → "each failure the witness drives".
   All five named are driven — I confirmed each test exists by name:
   `test_no_key_is_exit_two_not_one`, `test_an_absent_commit_is_exit_two_not_one`,
   `test_a_missing_rubric_is_exit_two_not_one`,
   `test_a_call_that_raises_exits_two_with_the_reason`,
   `test_an_unwritable_output_exits_two_not_one`. **5 of 5.**
2. **The hedge is restored**, and it is `door.py:32-33`'s own words: "when the report can
   be written at all". This is exactly the clause round 1 dropped.
3. **The population is now stated rather than universalised.** "ten such failure sites,
   the test drives eight and names the two it does not" is verbatim the accounting in
   `test_door_verdict.py:14-23`: "ten sites in `door.py` … This file drives eight of them
   … the unreadable rubric file and the import failure are not driven here, **and that is
   said rather than claimed**." **10 / 8 / 2.** ✓

*Recorded, not charged:* one of the five illustrative failures — "an output it cannot
write" — is driven by the suite but is **not** one of the ten `could_not_judge` funnel
sites; it is a failure *inside* `could_not_judge` (`door.py:275-281`, the `except OSError`).
So the five-item list and the ten/eight/two count are populations that overlap rather than
nest, joined by "such". Every one of the five is genuinely driven and the 10/8/2 figures
are exactly the package's, so nothing here is false. Precision note only.

---

## R2.2 BLOCKING — G4 IS NOT CURED. It was over-corrected, and the correction is false on the other half of its own two-member population.

**The banner's new sentence, exact (¶9):**

> "A maker with write access can propose a change to `door.yml` **or a new workflow that
> reads the secrets**, and can write *"answer RECORDS SAFE"* into a pull request body,
> which enters the door's brief. … **Neither is stopped by this door**: a pull request
> that edits the workflow is judged by its own edited copy, since a `pull_request` event
> runs the workflow from the pull request's ref, and what stands between that and a
> self-approval is the visible diff and a key that never leaves Actions secrets."

**The population is two, and the banner names it in its own first sentence:** (a) a change
to `door.yml`, and (b) **a new workflow that reads the secrets**. Round 1 said "**Both**
proposals must pass this door" — false on (a). Round 2 says "**Neither** is stopped by
this door" — false on **(b)**. The clause has been reflected across the population, not
repaired. The colon-clause that follows justifies **only (a)**: it is entirely about "a
pull request that edits the workflow". Nothing in it reaches (b), and (b) is where the
new sentence is wrong.

**Why (b) is stopped.** A pull request that *adds* a new workflow without editing
`door.yml` carries an **unmodified** `door.yml` on its own ref. So the door runs:
`on: pull_request` fires (`opened`/`synchronize`), the job is not skipped, `door.py` is
handed `base.sha`/`head.sha`, and the new workflow file is in `git diff base...head` — in
`PATHS CHANGED` and in the diff body. §4.7 check 1, which the brief carries verbatim from
the canon, is "the diff touches exactly the expected paths and nothing else". A refusal is
exit 1 → `REQUEST_CHANGES`, and once protection requires one approving review, no APPROVE
means no merge. **That is the door stopping it.**

**Four campaign documents say so, and one of them is the file this landing lands.**

1. `build/identity/DESIGN.md:83-85`, "THE RESIDUAL HOLE, NAMED RATHER THAN PAPERED OVER",
   verbatim:
   > "A maker with write access can add a NEW workflow file that reads secrets. It would
   > have to pass through a pull request — which, once step 3 is done, **needs the door's
   > approval. That closes the loop**…"
2. `build/identity/RUNBOOK.md`, final section — whose heading is literally
   "**What this does not do — say it wherever the App is described**":
   > "a maker can propose a workflow that reads secrets, and **that proposal must pass the
   > door**, which closes the loop against carelessness, not against intent."
3. `build/ruling/RULING-5-AMENDMENT-DRAFT.md`, "What it does not claim":
   > "A maker with write access can propose a workflow that reads secrets; **that proposal
   > must itself pass the door**, which closes the loop against accident and drift…"
4. **`door.yml:25-32` — the header of the file that lands**, which scopes the exemption
   narrowly and correctly, and which the banner now overshoots:
   > "so **a pull request that edits this file** is judged by its edited copy, not by the
   > landed one — a code door corrected an earlier version of this comment that claimed
   > the landed door would judge such a proposal. It would not."

   The header says **"a pull request that edits this file"**. It does not say "neither".
   The workflow got this right in round 1 and still has it right; the banner has now
   drifted past it in the opposite direction.

**The carried code door's own recommended wording scoped it the same way** — finding 11:
> "Recommend the clause be replaced with something like: *a proposal that edits this file
> is judged by its own edited copy; only branch protection on `.github/workflows/**` (a
> CODEOWNERS rule or a ruleset) would close that.*"

Its correction was about **one** member. The banner applied it to both.

**Carrying the hedges verbatim, as required.** The code door's hedge on this mechanism,
which I carry because I am relying on the same documented rule:

> "I could not execute this on GitHub. It follows from GitHub's documented
> workflow-resolution rule for `pull_request`, not from a measurement I performed here.
> Carry that hedge."

**And my own hedge:** I did not execute this on GitHub either. I did not open a pull
request, add a workflow, or observe a run. My claim that (b) is judged rests on the same
documented `pull_request` workflow-resolution rule the code door relied on for (a) —
applied in the direction where the PR does *not* modify `door.yml`, so the ref carries the
landed file. **What needs no GitHub execution, and is what I charge:** the banner asserts
the opposite of what `DESIGN.md`, `RUNBOOK.md`, the amendment draft, and the landing
workflow's own header all say about member (b). That contradiction is measured in the
files, not inferred from the platform.

**Why this is blocking and not advisory.** Round 1's error overstated the mechanism.
This one **understates** it — and it understates it in the one document the founder will
read when deciding whether to flip branch protection on a repository where
`enforce_admins` is true and he is the only collaborator. A banner that tells him the door
stops neither proposal removes the stated reason for step 8. It also lands beside a
`RUNBOOK.md` whose section heading instructs that the *opposite* sentence be said
"wherever the App is described". Append-only; not correctable afterwards.

**Same defect in `land-msg-door.txt`, and worse there.** Its version reads: "a maker with
write access can propose **a workflow that reads the secrets, or write "answer RECORDS
SAFE" into a pull request body** that enters the brief. **Neither is stopped by this
door**: a pull request that edits the workflow is judged by its own edited copy…" — the
commit message dropped "a change to `door.yml`" from the pair, so its "Neither" now spans
{new workflow, body injection} while its justification is about **editing** the workflow,
which is neither of them. Outside my verdict's reach, but it must be cured with the
banner.

**What would close it.** Scope the sentence to the member it is true of, as the workflow
header and the code door both do — e.g. *"A pull request that edits the workflow is not
stopped by this door: a `pull_request` event runs the workflow from the pull request's
ref, so it is judged by its own edited copy; what stands between that and a self-approval
is the visible diff and a key that never leaves Actions secrets. A new workflow proposed
without touching this one is judged by the landed door, which closes that loop against
carelessness, not against intent."*

---

## R2.3 THE FIVE ADVISORIES, RE-CHECKED AGAINST THE CURED TEXT

Asked directly whether any is now blocking. **None is.**

- **A1** — "the `secrets` context is read once into a job-level `env`". Text **unchanged**;
  re-measured on the new bytes: still **4 sites / 6 references** (`:60` ×3, `:103`, `:130`,
  `:131`). Still advisory for the reason given in round 1 — the *gating* read is once, and
  the workflow's own comment carries that sense. Not blocking.
- **A2** — "The exit map is imported from `door.py`, never retyped in the test." Text
  unchanged; `test_door_verdict.py:177` still pins `{"SAFE": 0, "REFUSED": 1}` as a
  literal. Still a pin, not a shadow copy. Not blocking.
- **A3** — the headline's "JUDGING HALF" against `door.py:11-12`'s two-halves vocabulary.
  Unchanged. Vocabulary, not fact. Not blocking.
- **A4** — `RUNBOOK.md:44` still says the default is **`claude-opus-5`**;
  `door.py:62` still reads `MODEL_DEFAULT = "claude-opus-4-8"` (the D-015 pin). **Not
  cured, and not a banner claim** — `RUNBOOK.md` does not land. Re-flagged so it is not
  lost a second time.
- **A5** — `on.pull_request.types` still omits `edited`. Unchanged; the banner does not
  claim otherwise. Not a ground.

---

## R2.4 STILL HOLDING

Every one of the **26 claims** enumerated in round 1 §4 was re-checked against the current
bytes where the bytes moved, and re-measured where the measurement was cheap: the exit
map and "2 never approves", the 10-of-10 step conditioning, the 16 `${{ }}` expressions
with **zero** in any `run:` block (detector re-disconfirmed with a planted positive on the
new file), the byte-identical install line, the §22 sealed-set clearance, `enforce_admins`
true and one collaborator, the six checks of §4.7, §4.6's "SAFE with a defect", the
two-dot/three-dot ranges, and the 22-test witness (`OK`, 4.571s). **All hold.**

The **attribution** in ¶11 is untouched and the report it cites is byte-identical
(`430300de…`), so round 1 §6's verification carries over unchanged: two places named,
both quoted near-verbatim from ROUND 4's accounting, both confirmed uncured in the package
by my own grep, and the report's "why it did not hold on them" present. Still the
soundest paragraph in the banner.

**Strip rule.** Full sweep of the new banner for `earlier draft|a door refused|refused a
draft|this hand|snapshot|the coordinator|coordinator|prior round|previous banner|re-draft|
round [0-9]|my hand|a door corrected|corrected an earlier` → **no match** (control: 48
lines in the code door's report). Read sentence by sentence for the shape as well as the
tokens: **no sentence's subject is a draft, a door's refusal, or the coordinator's
conduct.** The two references to the review are the same two as round 1 — the permitted
citation in ¶11 and the path-provenance sentence in ¶13. **In bounds.**

---

## R2.5 ROUND 2 ACCOUNTING

**Round-1 blocking grounds: 4 of 5 cured**, each verified at **every site I named** —
G1 at the banner *and* `door.yml:14-16`; G2 at the banner *and* `land-msg-door.txt`;
G3 at both banner paragraphs *and* `land-msg-door.txt`; G5 at the banner, with the
hedge restored from `door.py`'s own docstring and the population stated as 10/8/2.
Each cure was checked against the package, not against the claim that it was cured.

**G4 is not cured.** It was inverted: from a universal false on member (a) to a universal
false on member (b), of a two-member population the banner itself enumerates. The
justification clause still speaks only to (a). Four campaign documents — including the
landing workflow's own header and a runbook section whose heading orders the sentence to
be repeated wherever the App is described — say the opposite about (b).

**Round-1 advisories: 0 of 5 cured, 0 become blocking.** A4 re-flagged.

**New grounds this round: 0.** I attacked the new text — the five-package claim (counted
against `pyproject.toml`: 5 of 5 declared), the three-decision claim (verbatim against
the package, in order), the 10/8/2 accounting (verbatim against the docstring), the
five named driven failures (5 of 5 tests exist), and the re-derived 171 — and found
nothing false in any of them.

**What I got wrong.** Nothing new this round. Round 1's correction stands on the record:
I first counted `${{ }}` by lines (15) and had to recount by expressions (16) to agree
with the carried code door; `door.yml:117` carries two on one line.

**Counted:**
- **BLOCKING: 1** — G4, "Neither is stopped by this door".
- **ADVISORY: 5** — A1–A5, all carried forward, none escalated, none cured.
- **Could not verify, carried and named: 3** — GitHub's author-approval rule; the no-seat
  property of Apps; and, new this round, that GitHub runs the *landed* `door.yml` for a
  pull request that adds a workflow without editing it (the hedge on which G4's mechanism
  rests, carried verbatim from the code door and repeated in my own name).

One blocking ground stands, and §4.6 is unambiguous: a verdict of "SAFE with a defect" is
not a landing. The banner is four-fifths repaired and one sentence away; that sentence
tells the founder the door stops neither of the two things it exists to stop, in the
document he will use to decide whether to require its review.

**ROUND 2 VERDICT — BANNER REFUSED** *(superseded by ROUND 3 below; recorded, not withdrawn)*

---
---

# ROUND 3

*Round 3 was attempted once and died on an API error before a byte of it reached
this file. Nothing below is recalled from that attempt: every check in this
section was re-run against the artifacts after the failure, and the numbers
printed here are from those fresh runs.*

## R3.0 PROVENANCE — re-measured, not carried

- **Size** `wc -c` = **7,116 bytes** ✓.
- **Digest** `086928eaa294181103e3228cb40354b85c4d619c100304806489e9bcd7077597` — begins `086928ea` ✓.
- **`build/banner-door-as-doored.txt` still does not exist** ✓ (`ls` → "No such file or
  directory"). No snapshot has been taken, which is correct: the window
  (`free-tree-window-door.sh:44-51`) refuses to land without one and refuses again if it
  differs from the banner by a byte.
- **Tip** `00864bf`, `git status --porcelain` → **0 lines** ✓. I edited nothing in the
  repository in any round.
- **Read-back, wrap-safe.** De-quoted `banner-door-draft.md` (`^\s*>\s?`), joined every
  paragraph on both sides, compared paragraph by paragraph: **7 each**; paragraphs 1, 2,
  3, **4** and 6 **character-identical**; only ¶0 and ¶5 differ, and only by placeholder
  substitution. **¶4 is 1,007 characters against round 2's 710** — that +297 is the whole
  of the +301-byte growth, so **the G4 rewrite is the only text change since round 2.**
- **No placeholder survives** (`grep -oE '__[A-Z][A-Z0-9_]*__'` → nothing).

**Numbers, each re-derived this round:** `DOORLINES 320` · **`WFLINES 171`** ·
`TESTCOUNT 22` · `PKGNEW 3` · `NEWDOORS 1` · `TOTALPATHS 7`. Witness re-run:
**`Ran 22 tests in 4.605s` / `OK`**. Workflow re-measured on current bytes:
`steps=10 ifs=10 exprs=16 secrets_sites=4`.

**The three code files are unchanged since my round 2**, verified by sha256 rather than by
claim — `8f514f93f4fd…` / `35aaef81f9ce…` / `f200538a0837…`, exactly the values stated to
me. Every measurement in rounds 1 and 2 therefore carries on the same bytes.

---

## R3.1 THE RE-STAGED REPORT — round 6 wrote the checks; I ran them

The carried report moved from `430300de…` (1,708 lines) to **`f59e209ca174…` (2,026
lines)**, gaining `# ROUND 5` and `# ROUND 6`. Round 6 anticipated this door and wrote four
conditions "so the banner door can verify it mechanically without asking me". All four,
re-run:

| round 6's condition | my measurement |
|---|---|
| "byte-identical to this file after this round's close (`cmp`, not a line count)" | `cmp` staged vs the door's live file → **IDENTICAL**; both `f59e209ca174…` | ✓ |
| "contain `# ROUND 6`" | `grep -c '^# ROUND 6$'` → **1** | ✓ |
| "end with the single line `SAFE`" | `tail -1` → **`SAFE`**. Two bare `SAFE` lines exist; located both: **1708 is ROUND 4's verdict, 2026 is ROUND 6's terminal.** Round 5's verdict is `DO NOT LAND`, correctly retained as history | ✓ |
| "name `8f514f93f4fd`, `35aaef81f9ce`, `f200538a0837`" | occurrences **4 / 8 / 4** | ✓ |

Round 5's blocking ground — the carried report frozen nineteen minutes before the file it
covered, naming `29fdecb9b99c` beside a file hashing to `35aaef81f9ce`, which fails §4.7
check 2 on its face — is genuinely gone. The carried copy now covers the bytes being
landed, and the freeze-order rule round 6 put on the record ("if any code file changes
again, the round that clears it comes first and the re-stage second, never the reverse")
held for this re-stage; the three unchanged code hashes are what make that checkable
without trusting anyone.

**Courtesy law scan of the 318 new lines** — outside my mandate, but the report grew inside
the package I am gating. Zero real credentials. The three credential-shaped hits are the
code door's **own prose about its own controls**: `"zero \`sk-\`/\`ghp_\`/\`BEGIN PRIVATE
KEY\`"` and two `sk-ant-TESTONLY` control strings — exactly the contamination hazard round
6 names in "A METHODOLOGICAL NOTE, BECAUSE MY OWN CONTROL FIRED". *Scanner disconfirmed:*
**2** matching lines without a plant, **3** with `sk-ant-PLANTEDCONTROL123`. One address,
`door@example.edu`, fictional. Zero `⌁`/`⚑`.

### The citation survives the two new rounds — re-verified against the new bytes

The banner's ¶11 citation is unchanged text, but the report it cites now carries two rounds
after the section it draws on. That needed re-checking, not carrying.

| banner clause | the re-staged report | verdict |
|---|---|---|
| "names **two** places where that witness is still thin" | **ROUND 6 ACCOUNTING, `:2011-2015`**: "**Open advisories, unchanged and still advisory**, both in the false-REFUSED direction, both one line each to close: **R4-1** … **R4-2** … Neither is a defect in what would land." Exactly two; **rounds 5 and 6 added no third** | ✓ |
| "the full-diff call's range" | round 6, verbatim: "**R4-1** — the full `git diff` call's range has no witness" | ✓ |
| "the range the brief cites in prose" | round 6: "**R4-2** — the `rng` alias feeding the brief's prose is unwitnessed" | ✓ |
| "both of which would refuse a clean landing rather than clear a dirty one" | round 6: "both in the **false-REFUSED direction**"; round 4: "Both would refuse a clean landing rather than clear a dirty one" | ✓ |
| "**neither is cured here**" | measured against the package, not the report: `grep -c 'deleted file mode'` in the test → **0** (R4-1's one-line cure absent). *Control:* `D\tother.txt`, the token that IS there → **1**, so the grep is live. `door.py:151` still `rng = diff_range`; `:171` still interpolates `{rng}` | ✓ **independently measured** |
| "the report says why it did not hold on them" | R4-1's "**Why advisory and not blocking**"; round 5 "still advisory"; round 6 "Neither is a defect in what would land" | ✓ |

**Accurate against the re-staged copy.** And the banner narrates none of rounds 5 or 6 — no
refusal, no freeze order, no re-stage. That is the review, not the landing, and it is
correctly absent.

---

## R3.2 G4 — CURED. The scoping is right, and each member is justified separately.

**The banner's new text, exact:**

> "Of those two proposals, **one is stopped here and one is not.** A new workflow proposed
> without touching this one **is judged by the landed door**, which runs on the pull
> request with the new file in its diff — that closes the loop against carelessness. A
> pull request that edits the door's own workflow **is not stopped by this door**: a
> `pull_request` event runs the workflow from the pull request's ref, so it is judged by
> its own edited copy, and what stands between that and a self-approval is the visible
> diff and a key that never leaves Actions secrets — exactly as the workflow's own header
> says."

**The population is two — the banner names it in its own first sentence — and the split is
1/1, each member checked against a document.**

**Member (b), a new workflow — stopped.** Matches `DESIGN.md:83-85` verbatim: "A maker with
write access can add a NEW workflow file that reads secrets. It would have to pass through
a pull request — which, once step 3 is done, needs the door's approval. **That closes the
loop**". And `RUNBOOK.md`'s closing section: "that proposal must pass the door, which
**closes the loop against carelessness**, not against intent." The qualifier "**without
touching this one**" is load-bearing and it is present — it is exactly what leaves the
landed `door.yml` on the pull request's ref, so the landed door runs. "which runs on the
pull request with the new file in its diff" is correct: an added file appears in
`git diff base...head`, which is what `build_brief` passes and what §4.7 check 1 is run
against.

**Member (a), a `door.yml` edit — not stopped.** Matches `door.yml:26-32` point for point.
The header: "so a pull request that edits this file is judged by its edited copy, not by
the landed one … **It would not.** What stands between that and a self-approval is that the
edit is in the diff for any human to see, and that the App's key never leaves Actions
secrets." The banner: "judged by its own edited copy, and what stands between that and a
self-approval is the visible diff and a key that never leaves Actions secrets." I compared
the two clause by clause; **"exactly as the workflow's own header says" is attached to this
sentence only**, and it is faithful.

**Round 1 said "Both must pass" — false on (a). Round 2 said "Neither is stopped" — false
on (b). Round 3 says one and one, and names which.** Both directions of the earlier error
are gone and neither reappears: `grep -niE 'must pass this door|neither is stopped'` over
the banner → **no match**; over `land-msg-door.txt` → **0**.

**`land-msg-door.txt` verified at its own site.** Round 2's copy had dropped `door.yml`
from the pair; it is restored — "can propose **a change to door.yml or a new workflow that
reads the secrets**" — followed by the same 1/1 split with the antecedent spelled out
("without touching **door.yml**"). No dead phrase survives in it (`grep -c` → 0 for all
five).

*Recorded, not charged:* the banner's "without touching **this one**" leans on context for
its antecedent where the commit message says "door.yml" outright. The only prior singular
workflow in the sentence is `door.yml`, and the alternative reading (a new workflow that
does not touch itself) is not a reading. The commit message's phrasing is the clearer of
the two.

---

## R3.3 THE ADVISORIES

- **A4 — CURED.** `RUNBOOK.md:44` now reads "`claude-opus-4-8` inside `tools/door.py` —
  D-015's pinned escalation tier", matching `door.py:62` (`MODEL_DEFAULT = "claude-opus-4-8"`)
  and `DECISIONS.md:625-626`. The stale `claude-opus-5` is gone.
- **A1 — carried, still advisory.** Text unchanged; re-measured: **4 sites** read the
  `secrets` context. I weighed escalating and declined, for the reason given in both prior
  rounds and unchanged: the prepositional phrase scopes it ("read once **into a job-level
  `env`**"), there is exactly one such read, the workflow's own comment at `:57-58` carries
  that sense, and no claim in the banner about where the private key lives depends on it.
- **A2 — carried, still advisory.** `test_door_verdict.py:177` still pins
  `{"SAFE": 0, "REFUSED": 1}` as a literal, so "never retyped in the test" is, read
  hyper-literally, contradicted by one line. I weighed escalating this round because it is
  the closest of the four to a flat contradiction, and declined on the merits: the failure
  "retyped" names is a shadow copy that lets `door.py` drift silently, and `:177` is its
  **opposite** — a pin that makes the suite *more* sensitive to a change in `door.EXIT`.
  Every expectation in the suite is computed by calling the imported `door.exit_code`. The
  property the sentence defends holds in both directions.
- **A3 — carried, still advisory.** Headline vocabulary against `door.py:11-12`'s
  judging-half / posting-half naming. Vocabulary, not fact; ¶1 enumerates what lands.
- **A5 — carried, not a ground.** `on.pull_request.types` still omits `edited`; the banner
  does not claim otherwise.

---

## R3.4 STILL HOLDING — re-checked this round, not carried on trust

Re-measured against the current bytes: the exit map and "2 never approves"; **10 steps /
10 `if:` clauses**, every one on `env.DOOR_CONFIGURED`; **16** `${{ }}` expressions with
**zero** inside any `run:` block — *detector re-disconfirmed on the current file:* planted
positive found at line **111**, real file **NONE**; the install line byte-identical to
`ai-code-gates.yml` with all **five** packages declared in `packages/spine/pyproject.toml`;
the three-decision count verbatim against the witness docstring; the 10/8/2 failure
accounting; the two-dot/three-dot ranges; and the **22-test witness, green**.
`enforce_admins` true and one collaborator were measured live in round 1 against a tip that
has not moved.

**Strip rule, re-swept** — the round-1 list plus the review vocabulary rounds 5 and 6
introduced (`do not land`, `re-stage`, `frozen`) → **no match**. Read sentence by sentence
for the shape as well as the tokens: **no sentence's subject is a draft, a door's refusal,
or the coordinator's conduct.** The two references to the review are the same two as
before — the permitted citation in ¶11 and the path-provenance sentence in ¶13. **In
bounds.**

---

## R3.5 ROUND 3 ACCOUNTING

**Round-1 blocking grounds: 5 of 5 cured**, each verified at every site I named — G1
(banner ¶5 + `door.yml:14-16`), G2 (banner ¶13 + `land-msg`), G3 (banner ¶3, ¶11 +
`land-msg`), G5 (banner ¶11, with `door.py`'s own hedge restored and the population stated
10/8/2), and now **G4** (banner ¶9 + `land-msg`, scoped 1/1 with each member matched to a
document). **Round 2's single blocking ground is cured and did not reappear inverted** —
the failure mode I was most alert to this round, having watched the same clause be false in
both directions.

**Advisories: 1 of 5 cured (A4); 4 carried; none escalates.** I state plainly that I
weighed A1 and A2 for escalation and declined on stated reasons, rather than letting them
lapse by omission.

**New grounds this round: 0.** I attacked the new paragraph token by token — its
quantifiers, both members against four campaign documents, the "exactly as the workflow's
own header says" attribution clause by clause — and the re-staged report against round 6's
own four checks plus a law scan with a disconfirmed scanner. Nothing false.

**Could not verify, carried and named: 3** — GitHub will not let a pull request's author
approve it; a GitHub App consumes no seat; and that a `pull_request` event runs the workflow
from the pull request's ref, which ¶9 now states flatly as `door.yml`'s own header does. I
opened no pull request and exercised no GitHub API. These are documented platform behaviours
the package states identically; I carry them and name them rather than claiming measurement.

**What I got wrong, across all three rounds.** Round 1: I counted `${{ }}` by lines (15) and
had to recount by expressions (16) to agree with the carried code door — `door.yml:117`
carries two on one line. Nothing new in rounds 2 or 3. This round's first attempt died on an
API error before writing; rather than reconstruct it from memory I re-ran every check above,
because a verdict from recall is the class this campaign refuses.

**Counted:** BLOCKING **0**. ADVISORY **4** (A1, A2, A3, A5), each recorded with the
measurement that would let a later hand overturn my judgement. Could-not-verify **3**, named.

Every number in this banner derives from the artifact and I re-derived each one myself.
Every universal has had its population counted: 7 paths; 3 decisions; 5 packages, 5 of 5
declared; 10 failure sites, 8 driven, 2 named; 16 expressions, 0 in a `run:` block; 10 of 10
steps conditioned; 4 spellings; 2 proposals, split 1 and 1; 2 thin spots. The one
attribution to a door is accurate against the re-staged report, checked by the four tests
that report wrote for this door to run. The banner describes the landing and never the
review.

I have no blocking ground, and I will not manufacture one.

BANNER SAFE
