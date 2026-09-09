# BANNER DOOR — the vault-tiers landing (phase 3)

**Door:** independent banner door. I did not write this banner, the draft it was
filled from, the package it describes, or the window that will land it.
**Model and effort:** Claude Opus 5 (`claude-opus-5[1m]`), maximum reasoning
effort, run as a Claude Code subagent.
**Date driven:** 2026-09-09.
**Mode:** read-only on `/Users/deepankerseth/Work/Libration AI Platform` — no
checkout, pull, stash, commit or edit. Nothing edited anywhere except this file.
**Round:** 1 (first banner door on this banner; no earlier round exists).

## 0. The object, as I read it

```
$ shasum -a 256 build/banner-vault.txt
5ebcb641cab16fd34ace9db9d7cbc43a31a9e477cf7c255001634a3e1552a179  build/banner-vault.txt
$ wc -c build/banner-vault.txt
    5073 build/banner-vault.txt
```

- **sha256:** `5ebcb641cab16fd34ace9db9d7cbc43a31a9e477cf7c255001634a3e1552a179`
- **bytes:** `5073`
- **Repository under it:** `main` at `dac8ebffa53b77f8cecb8eda3e356a31ef1e9f2f`
  (`dac8ebf`, 2026-09-09), which is PR #140's merge commit
  (`gh pr view 140 --json mergeCommit` → the same oid).
- **Package under it:** `build/vault/pkg/` — 10 files, listed in §3 below.

**Provenance is sound.** I copied `build/fill-banner-vault.py` to a scratch path
with `OUT`/`MSG_OUT` redirected out of the campaign tree, ran it with `--write`,
and compared:

```
cmp regen-banner.txt build/banner-vault.txt   → identical
cmp regen-msg.txt    build/land-msg-vault.txt → identical
sha256(regen-banner.txt) = 5ebcb641…2a179     → equal to the object
```

So every marker in the object is the script's own measurement, not a typed word,
and the land message is generated from the same measurements. **This does not
make the numbers true** — it makes them *the script's*, and the script's
definitions are themselves claims. Where the banner carries a number the script
does **not** derive (there are three: `five`, `two` strings, and `two` secrets),
I say so and re-derive it myself; two of the three are refuted below.

**Claims enumerated: 114.** Verdicts: **94 CONFIRMED · 13 REFUTED · 7 COULD NOT
VERIFY.** The 13 refuted claims group into **six refusal grounds** (R1–R6), because
one sentence about the Actions secrets carries seven of them. The refusals are §8.

---

## 1. Every number, re-derived from the tree

The fill script printed (`python3 build/fill-banner-vault.py`, no `--write`):

```
ADDED 9 · EDITED 1 · EDITEDNAMES `evidence/README.md` · INVENTORIES 4 · NEWDOORS 3
DOORNAMES banner-door-door-identity.md, records-door-139.md, records-door-140.md
TOTALPATHS 13 · EVIDENCEFILES 228 · MANIFESTROWS 156 · SHEETS 33 · FOUNDERLANE 4
SECRETS 5 · DOORSBEFORE 34 · DOORSAFTER 37 · PKGFILES 10 · CLOUDFILES 5 · CANON 1
```

Re-derived by me, from the tree and the package, not from the script:

| figure | my command | mine | banner | verdict |
|---|---|---|---|---|
| `sheets/` files | `git ls-tree -r --name-only main sheets/ \| wc -l` | 33 | 33 | **CONFIRMED** |
| `exchange/founder-lane/` files | `git ls-tree -r --name-only main exchange/founder-lane/ \| wc -l` | 4 | 4 | **CONFIRMED** |
| `evidence/` on main | `git ls-tree -r --name-only main evidence/ \| wc -l` | 228 | 228 | **CONFIRMED** |
| `evidence/` live tree | `find evidence -type f \| wc -l` | 228 | 228 | **CONFIRMED** |
| manifest rows | `git show main:evidence/manifest.tsv \| wc -l` | 156 | 156 | **CONFIRMED** |
| `aws_secretsmanager_secret` blocks | `git show main:infra/secrets.tf \| grep -c '^resource "aws_secretsmanager_secret" '` | 5 | 5 | **CONFIRMED** |
| door files before | `git ls-tree --name-only main evidence/doors/ \| grep '\.md$' \| grep -v README \| wc -l` | 34 | (unused in banner; `evidence/doors/README.md` on main says "of the **34** files") | **CONFIRMED** |
| files added | 9 paths in `build/vault/pkg/`, each `git cat-file -e main:<p>` → absent | 9 | 9 | **CONFIRMED** |
| files rewritten | `evidence/README.md` alone exists on main | 1 | 1 | **CONFIRMED** |
| paths in all | 10 staged + `fix_plan.md` + `session/HANDOFF_LOG.md` + `evidence/doors/README.md` | 13 | 13 | **CONFIRMED** |

Three numbers in the banner are **not** derived by the fill script. They are
typed words that reached the object through the draft:

1. **"five files under `packages/spine/tests/`"** — §2.1. **REFUTED.**
2. **"two strings of 32 characters or more in `infra/secrets.tf`"** — §2.10. **REFUTED.**
3. **"Exactly two … GitHub Actions repository secrets … There is no third."** — §2.7. **REFUTED.**

---
## 2. The fifteen driven hardest

### 2.1 "read by five files under `packages/spine/tests/`" — **REFUTED**

Banner: *"`sheets/` (33 files, read by five files under `packages/spine/tests/`,
§22-sealed)"*.

The five are named in the campaign's own record,
`build/vault/TIER0-RISK-ACCEPTANCE.md`: *"yes — five test files
(`test_readability_floor.py`, `test_restore_reach.py`, `test_assignment.py`,
`test_session_tool.py`, `corpus_harness.py`)"*. I opened all five. **Not one of
them reads a file under `sheets/`.** Every hit is a comment, a docstring, or a
list of paths a guard *refuses*:

- `packages/spine/tests/test_assignment.py` — inside a test docstring: *"void is
  his next vocabulary word, ⚑ on sheets/DISPATCH_LANE.md."""*
- `packages/spine/tests/test_restore_reach.py` — inside a test docstring:
  *"where that page lands is his fork, ⚑ on sheets/PAGE_LANE.md"*.
- `packages/spine/tests/test_readability_floor.py` — three sites, all prose:
  *"Which of those two the founder meant is on his queue at
  `sheets/WORDS_SHEET_Q9_Q16.md` §3."*
- `packages/spine/tests/test_session_tool.py` — a string literal in
  `test_guard_refuses_every_wall_relative_and_absolute`: *`for p in ("sheets/A45.md",
  "/repo/sheets/A45.md", "exchange/founder-lane/x.md", …)`* — every one of which
  the test asserts `session.guard_path` **raises** on. This is the opposite of a
  read.
- `packages/spine/tests/corpus_harness.py` — one comment line:
  *"#: (`sheets/TRANCHE_2_REVIEW_SHEET.md`, the dated rider under §2's"*.

The files under `packages/spine/tests/` that **do** read `sheets/` are **two**,
and neither is in the five:

- `packages/spine/tests/test_fictional_register.py` — `_files()` walks
  `ROOT.iterdir()` minus `_VENDOR = frozenset({"node_modules", ".next", "dist",
  "build", ".venv", "__pycache__", ".git"})`, which does not contain `sheets`, and
  `read_text()`s every file it yields. Replicating that walk (paths only, no
  content read): **921 files, 33 of them under `sheets/`.**
- `packages/spine/tests/test_corpus.py` — the stale-claim guard at
  `root = pathlib.Path(__file__).resolve().parents[3]`, `for path in
  root.rglob("*")`, skipping only `{".git","node_modules","dist","__pycache__",
  ".pytest_cache",".venv"}` and `fix_plan.md`, then `text = path.read_text(...)`.
  Replicated: **951 files, 33 of them under `sheets/`.**

Both run in CI: `evals/run_evals.py:145` is
`("pii-lint", "python3 -m unittest packages.spine.tests.test_fictional_register
packages.spine.tests.test_pii")`, and `("spine-statespec", "python3
evals/statespec_shards.py")` replaces `unittest discover -s packages/spine/tests`
wholesale, so `test_corpus` runs too.

I could not produce **five** by any counting rule: `git grep -l 'sheets' main --
'packages/spine/tests/'` → **8** files; `… 'packages/spine/tests/test_*.py'` →
**6**; `git grep -l 'sheets/' main -- 'packages/spine/tests/'` → **6**. The
number matches no population.

**Verdict: REFUTED.** The count is wrong, and — the sharper defect — it counts
*mentions*, while the banner's word is *read*, and the two sets barely overlap
(one file, `test_fictional_register.py`, is in both).

**Narrowest cure:** *"`sheets/` (33 files, read in CI by two files under
`packages/spine/tests/` — `test_fictional_register.py` and `test_corpus.py`,
which walk the whole tree — …)"*. Note this **strengthens** the founder's first
ground rather than weakening it: the files that read `sheets/` are the two that
run under `pii-lint` and the shard runner, so "encrypting `sheets/` puts the key
in the CI runner that reads it" stays true, and is now true of the files that
actually read it.

### 2.1b "§22-sealed" (of `sheets/`) — **REFUTED**

Same sentence. `sheets/` is **not** in the §22 sealed set.

- `exchange/THE_HANDOFF.md` §2.1 is titled *"The sealed set (`3_Engineering.md`
  §22) — the founder's hand only"* and says *"These twelve paths are the sealed
  set this campaign protects"*. The twelve are `tools/session.py:94-107`:
  `.github/workflows/ai-code-gates.yml`, `.gitignore`, `evals/run_evals.py`,
  `evals/statespec_shards.py`, `loop.sh`, `evals/check_pins.py`,
  `packages/spine/understand/prompts.py`, `PROMPTS_RATIFICATION.md`, `AGENTS.md`,
  `Dockerfile`, `packages/spine/pyproject.toml`, `3_Engineering.md`. No `sheets/`.
- The §22 *executable manifest* sealed by `CANON_SECTION22_SHA256` covers five
  blocks (`evals/check_pins.py:85-89`): `ai-code-gates.yml`, `.gitignore`,
  `run_evals.py`, `statespec_shards.py`, `loop.sh`. No `sheets/`.
- `sheets/` is in a **different** instrument: `tools/session.py:115`,
  `NEVER_OPEN = ("/sheets/", "/exchange/founder-lane/", "/crucible/ANSWERS")`.
  `evidence/cloud/VAULT-inventory.md` §1.1 cites the rule for `sheets/` as
  *"founder brief; `crucible/BOOK_VI_THE_BOUNDARIES.md` §hold-close"* — never §22.
- The landed door records treat them as two populations, e.g.
  `evals/records/door-the-reason-guard-the-removal-2026-08-31.md`: *"Twelve §22
  sentinels plus all 33 files under `sheets/` sha'd at open and at close"*.

This is load-bearing, not cosmetic: the banner's **second** ground for the
founder's acceptance is *"converting a §22-sealed path to ciphertext is his
hand's edit alone"*. The founder's-hand-only rule attaches to the twelve; what
attaches to `sheets/` is the never-open covenant, which is a rule about *reading*,
not a rule about who may *edit*.

**Narrowest cure:** drop "§22-sealed" from the `sheets/` parenthetical and
restate the second ground on its real authority — e.g. *"converting a never-open
path to ciphertext is an edit no hand bound by the covenant may make"* — or, if
the founder's-hand-only claim is meant, cite the instrument that grants it.

### 2.2 "read by nothing" (of `exchange/founder-lane/`) — **REFUTED**

Banner: *"`exchange/founder-lane/` (4 files, read by nothing)"*.

The same two walks that read `sheets/` read all four files under
`exchange/founder-lane/`. Replicated, paths only:

```
test_fictional_register._files()   founder-lane=4  letter-answers=1  sheets=33
test_corpus stale-claim walk       founder-lane=4  letter-answers=1  sheets=33
```

`_VENDOR` and `skip_dirs` exclude neither `exchange` nor `founder-lane`, and both
walks `read_text()` what they yield. So the founder-lane is read by exactly the
same two CI-run tests that read `sheets/` — the banner's own contrast between the
two rows collapses.

**Verdict: REFUTED.** **Narrowest cure:** *"`exchange/founder-lane/` (4 files,
read only by the same two whole-tree scans)"*, or drop the parenthetical.

### 2.3 "one letter-answers file" — **CONFIRMED**

`git ls-tree -r --name-only main | grep -i 'answer'` returns three paths, of which
exactly one is a letter-answers file:
`exchange/letter-drafts-2026-09-03/founders-letter-answers-2026-09-03.md`. (The
other two are `db/migrations/0108_the_seal_carries_the_model_that_answered.sql`
and `packages/spine/tests/…/wc_J_unknown_is_an_answer.json`.) `crucible/ANSWERS*`
→ 0 paths. Found by name only; the file was not opened.

### 2.4 The `~/Work/Libration Docs` sweep — **CONFIRMED**

Banner: *"On 2026-09-08 every executable path in the repository was swept for
reads of `~/Work/Libration Docs` and found none; the one instrument that could
reach the vault, `evals/check_record.py`, deliberately never walks it and says so
in its own comment"*.

Re-run at `dac8ebf`. `git grep -ln -e 'Libration Docs' -e 'LIBRATION_DOCS' main --
scripts/ evals/ tools/ packages/ db/ verifier/ infra/ .github/ Dockerfile loop.sh`
returns 8 files. Three are executable source; all three are prose:

- `evals/check_record.py:189-195` — the comment, quoted verbatim as the banner
  and `evidence/cloud/VAULT-inventory.md` §3 quote it:

  > `# a VAULT cite: its target lives in ~/Work/Libration Docs, which`
  > `# this index deliberately never walks (the reproduction wall).`
  > `# Classing it MISSING_FILE would be this instrument's own false`
  > `# zero — out of index is not out of existence, and the report`
  > `# says which it is.`

- `packages/spine/tests/test_prompts.py:209-214` — *"THE RECORD IS PINNED AS
  BYTES, NOT READ, AND THAT IS DELIBERATE… A test that read it would be green on
  one machine and error on the runner"*.
- `packages/spine/tests/test_section22_seal.py:42-48` — its teeth are *"in
  `Libration Docs`, run by that repo's pre-commit hook"*; it reads nothing.

The remaining hits are two corpus JSON fixtures (citations inside authoring
notes) and three landed `evals/records/` files. `git grep -n -e expanduser -e
'~/Work' -e '$HOME'` over the same executable set returns only
`tools/session.py`, and both env vars there resolve elsewhere:
`LIBRATION_CAMPAIGN_DIR` (`:603-612`) resolves the campaign dir, and
`resolve_repo` (`:2708-2725`) resolves *the platform repo* from
`$LIBRATION_SESSION_REPO`. **No executable path reads the vault.**

### 2.5 "the §22 seal travels inside the enforcement root because CI has no vault" — **CONFIRMED**

`evals/check_pins.py:68-77`, in its own words:

> *"He seats it by his own hand in the vault's §18 Registry, repo-keyed to
> `librationhq/platform` … and it is mirrored here because CI has no vault: the
> number must travel inside the enforcement root or the gate cannot run at all."*

The enforcement root is the repository: `CANON_SECTION22_SHA256` and
`CANON_SECTION22_MANIFEST` are constants in `evals/check_pins.py`, which is a
tracked file on `main` and a gate row (`evals/run_evals.py:46`,
`("canon-pins", "python3 evals/check_pins.py")`). The seal is inside the
repository, not in the vault. `3_Engineering.md`'s §18 Registry row states the
same: *"mirrored in that repo's enforcement root `evals/check_pins.py` as
`CANON_SECTION22_SHA256`"*.

### 2.6 The RUN claim — **CONFIRMED**

Banner: *"the clone, a Docker daemon, its own `SPINE_TEST_WORKER` id, Python 3.12
and Node 22 — **zero secrets**"*.

- **zero secrets:** `git show main:.github/workflows/ai-code-gates.yml | grep -n
  'secrets\.'` → **no output, exit 1**. Zero `secrets.` references in the whole
  sealed workflow. This is the empirical proof and it holds at `dac8ebf`.
- **Python 3.12:** `ai-code-gates.yml:51-53` — `uses: actions/setup-python@v5`,
  `python-version: "3.12"`.
- **Node 22:** `:113-115` — `uses: actions/setup-node@v4`, `node-version: "22"`.
- **Docker daemon:** `packages/spine/tests/db_util.py:60` runs `("docker", "run",
  "-d", "--name", CONTAINER, …)`; `start_db()` has 94 call sites under
  `packages/spine/tests/`. Not a credential — a daemon.
- **its own `SPINE_TEST_WORKER` id:** `db_util.py:24-27` —
  `WORKER = int(os.environ.get("SPINE_TEST_WORKER", "0"))`, `CONTAINER =
  "spine-intake-test-pg" + (f"-{WORKER}" if WORKER else "")`, `PORT = 5501 +
  WORKER`; `evals/statespec_shards.py:351` sets it per worker
  (`env = dict(os.environ, SPINE_TEST_WORKER=str(worker))`). Two agents without
  distinct ids collide on container name and port.
- **the clone / to land: GitHub write auth / one provider key** — matches
  `evidence/cloud/VAULT-inventory.md` §4.3 (*"Secrets needed to RUN the full
  gate: 0 … to LAND: 1 … to call a model: 1"*) and §7.1.

### 2.7 Tier B: "Exactly two … There is no third." — **REFUTED**

Banner head: *"AGENTS HOLD TWO ACTIONS SECRETS"*. Body: *"Exactly two, both
GitHub Actions repository secrets set by the founder's own shell: the door
identity's private key, read only by the token action inside
`.github/workflows/door.yml`, and a model key, read only by the door's judging
step. There is no third."*

**Every `secrets.` reference in `.github/workflows/door.yml` on `main`** — three
distinct names, not two:

```
:61   DOOR_CONFIGURED: ${{ secrets.DOOR_APP_ID != '' && secrets.DOOR_APP_PRIVATE_KEY != '' && secrets.ANTHROPIC_API_KEY != '' }}
:104          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
:131          app-id: ${{ secrets.DOOR_APP_ID }}
:132          private-key: ${{ secrets.DOOR_APP_PRIVATE_KEY }}
```

`DOOR_APP_ID` is a repository secret in this design, not a variable: it is read
through the `secrets` context twice, and `door.yml:59` says *"All three must
exist or the door stays silent."* Three independent records agree:

1. **`build/identity/RUNBOOK.md`** — the founder's own shell steps are three
   `gh secret set` lines: `DOOR_APP_ID`, `DOOR_APP_PRIVATE_KEY`,
   `ANTHROPIC_API_KEY`.
2. **The landed banner immediately above this one in `fix_plan.md`** (the
   door-identity landing, `## Now`): *"Creating it, generating its key,
   installing it on `platform` and setting **the three repository secrets** are
   the founder's hand — `build/identity/RUNBOOK.md`, steps 1 to 4"*. The new
   banner would sit in the same file directly contradicting it.
3. **The canon file this banner summarises** keeps the third and the banner drops
   it: `exchange/VAULT_TIERS_2026-09-09.md` says *"**The door identity's private
   key** (`DOOR_APP_PRIVATE_KEY`, with `DOOR_APP_ID`)"*. The banner deletes the
   parenthetical and then asserts *"There is no third."*

Two further defects in the same sentence:

- **"set by the founder's own shell"** and the head's **"AGENTS HOLD TWO ACTIONS
  SECRETS"** are present tense, and no Actions secret exists today:
  `gh api repos/librationhq/platform/actions/secrets --jq '.total_count'` → **0**
  (names: none). `…/actions/variables` → **0**. `…/actions/organization-secrets`
  → **0**. `…/environments` → **0**. `door.yml:18` says so itself: *"SILENT UNTIL
  THE FOUNDER'S SECRETS EXIST"*. Agents hold **zero** Actions secrets at
  `dac8ebf`.
- **"read only by"** is false of both named secrets: `DOOR_APP_PRIVATE_KEY` and
  `ANTHROPIC_API_KEY` are each read a second time at `door.yml:61`, in the
  job-level `env` expression that computes `DOOR_CONFIGURED`. Neither value is
  exported there — but "only" is a universal, and it has two counterexamples in
  the file the sentence cites.

**Verdict: REFUTED.** **Narrowest cure** (one sentence, keeping the substance):
*"Three, all GitHub Actions repository secrets the founder will set from his own
shell: the door identity's App id and private key, read by the token action
inside `.github/workflows/door.yml`, and a model key, read by the door's judging
step — none of them set yet. There is no fourth."* If the intended population is
*secret material* rather than *Actions secrets*, the sentence must say so and
must not then call the population "GitHub Actions repository secrets".

### 2.8 "No OIDC role, no cloud credential and no Secrets Manager read is granted to any agent" — **CONFIRMED, with the wiring named**

- `grep -rn aws-actions .github/` returns **three** hits, all in
  `.github/workflows/deploy-gate-a.yml` (`:67`, `:74`, `:112`), and both
  `configure-aws-credentials@v4` steps take
  `role-to-assume: ${{ vars.GATE_A_OIDC_ROLE_ARN }}`.
- Every acting job is gated `if: ${{ vars.GATE_A_OIDC_ROLE_ARN != '' }}`
  (`:59`, `:93`, `:108`), and that variable **does not exist**:
  `gh api repos/librationhq/platform/actions/variables --jq '.total_count'` → **0**.
- The trigger is `on: workflow_dispatch: {} # ONLY. Never on push.` (`:29`).

So no workflow can assume any AWS role today, and nothing is *granted*. The
banner's word is "granted", and it holds. I record the wiring because a reader
who greps `aws-actions` will find it and should know why it is inert.

`infra/*.tf`, what grants what:

| role | trusts | reads |
|---|---|---|
| `aws_iam_role.deploy` (`spine-gate-a-deploy`, `iam.tf:57`) | `sts:AssumeRoleWithWebIdentity` from `token.actions.githubusercontent.com`, `sub` = `repo:${var.github_repository}:ref:refs/heads/main` (`iam.tf:28-48`); `variables.tf:36-40` defaults `github_repository = "librationhq/platform"` | exactly one secret — `sid = "MigrateReadsTheDsn"`, `resources = [aws_secretsmanager_secret.database_url.arn]` (`iam.tf:104-107`) |
| `aws_iam_role.apprunner_instance` (`iam.tf:163`) | App Runner service principal | all five — `data "aws_iam_policy_document" "read_the_five_secrets"`, `resources = values(local.spine_env_secrets)` (`iam.tf:168-179`) |
| `aws_iam_role.task_execution` (`spine-task-execution`, `iam.tf:194`, ECS/Fargate) | ECS tasks service principal | all five — same `values(local.spine_env_secrets)` (`iam.tf:213`) |

`local.spine_env_secrets` (`secrets.tf:65-71`) is exactly the five containers:
`SPINE_SESSION_SECRET`, `FIREWORKS_API_KEY`, `SPINE_DATABASE_URL`,
`SPINE_TENANT_ID`, `SPINE_PAGE_BASE_URL`. The banner's *"read by App Runner's and
Fargate's roles and, for the DSN alone, by the deploy role"* and *"trusting only
this repository's `main`"* are **CONFIRMED** exactly.

### 2.9 `infra/gate.tf`'s refuse-apply mechanism — **CONFIRMED**

`infra/gate.tf`, in its own words:

> *"THE GATE, IN ONE SENTENCE: this variable has no default and NO VALUE ON EARTH
> passes its validation, so `tofu plan` and `tofu apply` fail by construction — on
> every machine, with every flag, with any credential."*

and the mechanism:

```
variable "gate_a_go" {
  validation {
    condition = var.gate_a_go != var.gate_a_go
```

with `error_message` naming its own opening: *"It opens only when the landing hand
deletes this validation block in the §IV-A act — after his §II items, the review,
and his go word"*, and the header: *"WHO OPENS IT, AND HOW: the landing hand
DELETES this validation block — never works around it — in the §IV-A act itself"*.

**One hedge, stated:** the banner says *"until **the founder** deletes its
validation block"*; the file says *"the landing hand"*, opening *"after … he has
spoken the go word"*. Substance identical; agent identity slightly narrowed by the
banner. Not a refusal ground — the go word is his either way, which the banner
also says.

### 2.10 "two strings of 32 characters or more in `infra/secrets.tf`" — **REFUTED**

Counted, never printed. Over `git show main:infra/secrets.tf` (72 lines):

- **Quoted strings of ≥32 characters: 5**, on lines **33, 39, 45, 51, 57**.
  Every one is the `description =` field of one of the five
  `aws_secretsmanager_secret` resources; lengths **152, 154, 223, 101, 100**;
  character classes are letters, digits, spaces, parentheses, commas, periods,
  colons, apostrophes and hyphens — English prose, not entropy.
- **Every `name =` field is 15–20 characters** (lines 32, 38, 44, 50, 56). None
  reaches 32.
- **Quoted strings ≥32 characters containing no space and no `/`** — the shape a
  credential would have: **0**.
- Non-quoted tokens ≥32 characters: 5, on lines 66–70 — the Terraform ARN
  references `aws_secretsmanager_secret.<name>.arn` inside `local.spine_env_secrets`.

No counting rule yields **two**. The source of the typed number is
`build/vault/TIER0-RISK-ACCEPTANCE.md`: *"Two strings of 32 or more characters
occur in it; the hand did not open them (an automated guard blocked the
inspection…)"* — a figure taken from a blocked inspection, never re-derived.

**Verdict: REFUTED.** The banner puts a wrong number into the permanent record as
*"one thing left for him"*, i.e. as an open item on the founder's queue.

**Narrowest cure:** *"…including one thing left for him: five strings of 32
characters or more in `infra/secrets.tf`, all of them the `description` field of a
secret container, which he settles by opening the file once."* (A door has now
opened it: all five are prose, no `aws_secretsmanager_secret_version` exists in
the file, and the file says so itself — so the item may simply be closed instead.)

### 2.11 The three carried reports — **CONFIRMED**

| claim | how driven | result |
|---|---|---|
| `banner-door-door-identity.md` "three rounds ending SAFE" | `ROUND 1 VERDICT — BANNER REFUSED`, `# ROUND 2`, `# ROUND 3`; `tail -1` | three rounds; last line **`BANNER SAFE`** — **CONFIRMED** |
| `records-door-139.md` "refused the door landing's first pull request, which closed unmerged" | `tail -1` → **`RECORDS REFUSED`**; `gh pr view 139 --json state,mergedAt` → `{"state":"CLOSED","mergedAt":null}` | **CONFIRMED** |
| `records-door-140.md` "six checks passed" | §4.7 PASS lines: `§4.7.1 shape`, `§4.7.2 doored bytes`, `§4.7.3 banner facts and attributions`, `§4.7.4 commit = PR`, `§4.7.5 nothing of the founder's`, `§4.7.6 the capture` | six — **CONFIRMED** |
| … "seven advisories, none blocking" | `A-1`…`A-7`; the report: *"Seven advisories are recorded above. **None of them blocks**, and each says why in its own paragraph."* | **CONFIRMED** |
| … "RECORDS SAFE" | `tail -1` | **`RECORDS SAFE`** — **CONFIRMED** |
| "#140" cleared the re-land | `gh pr view 140` → `MERGED`, mergeCommit `dac8ebf…` | **CONFIRMED** |
| staged copies byte-identical to the doors' own files | `cmp` against `build/identity/doors/<same name>` ×3 | all three **identical** — **CONFIRMED** |

### 2.12 "The founder accepted this as-is on 2026-09-08" — **COULD NOT VERIFY**

Stated plainly, with the hedge the brief asks for. **The record consists of
exactly two documents, both written by the coordinating hand, and nothing in the
founder's own hand that I can reach:**

1. `build/vault/TIER0-RISK-ACCEPTANCE.md` (campaign directory, dated 2026-09-08):
   *"**The founder's choice, 2026-09-08:** accept as-is, with a written risk
   acceptance. This file is that acceptance."*
2. `build/vault/pkg/exchange/VAULT_TIERS_2026-09-09.md` (the canon file that
   lands): *"His choice for Tier 0 was 'accept as-is, with a written risk
   acceptance'"* and *"**The founder accepted this as-is on 2026-09-08**, for
   three reasons the hand put to him."*

There is no committed record of the acceptance on `main`: `git grep` for
"four-phase" over `main` returns **zero** hits, and no ruling record for the
2026-09-08 order exists under `evals/records/` or `exchange/`. I am forbidden to
open `~/Work/Libration Docs`, so a vault decision record, if one exists, is
outside my reach. **Not a refusal ground on its own** — but note that
`3_Engineering.md:515` states the campaign's own attribution rule: *"no sentence
attributed to the founder may appear in code, tests, or constitutional text
unless it resolves to a committed record."* This banner attributes a decision to
the founder and the record it resolves to is the hand's own file, which does not
itself land (`TIER0-RISK-ACCEPTANCE.md` is **not** in `build/vault/pkg/`, though
its own first paragraph says *"It lands so the decision is a record and not a
recollection"*). The canon file that does land carries the substance.

**Also COULD NOT VERIFY, same species:** *"This is phase 3 of the founder's
four-phase order of 2026-09-08"* and *"on three grounds the hand put to him"* —
both rest on the same two hand-written documents. The three grounds are
faithfully transcribed from `TIER0-RISK-ACCEPTANCE.md` §"What the seal is, and is
not" (1. CI reads it; 2. §22-sealed — see §2.1b, that ground's premise is false;
3. age keys have no recovery).

### 2.13 `evidence/README.md`'s edit — **CONFIRMED**

`diff -u <(git show main:evidence/README.md) build/vault/pkg/evidence/README.md`
is one hunk, `@@ -37,15 +37,25 @@`.

| banner clause | diff / tree | verdict |
|---|---|---|
| *"It said `find evidence -type f \| wc -l` must return 163"* | removed line: *"so pair it with a count — `find evidence -type f \| wc -l` must return **163**:"* | **CONFIRMED** |
| *"the tree holds 228 today"* | `find evidence -type f \| wc -l` → 228; `git ls-tree -r --name-only main evidence/ \| wc -l` → 228 | **CONFIRMED** |
| *"the README's own preamble already says later landings add files no manifest row covers"* | unchanged preamble: *"later landings add files here that no manifest row covers"* | **CONFIRMED** |
| *"pairs the manifest with a count of the moved set (`wc -l < manifest.tsv` → 156)"* | added: *"pair it with a count of the moved set — `wc -l < manifest.tsv` returns **156**"*; `wc -l < evidence/manifest.tsv` → 156 | **CONFIRMED** |
| *"and offers no number for the live tree"* | added: *"no number for the live tree is offered here"* | **CONFIRMED** (the new text does state *"it returned 227 at `00864bf` on 2026-09-09"* — a reading pinned to a named past commit, which I verified: `git ls-tree -r --name-only 00864bf evidence/ \| wc -l` → **227** — not a number for the live tree) |
| *"names the two directories later landings added"* | added: *"`makers/` … and `cloud/` …"* | **CONFIRMED** |
| *"since it says each directory carries its own README and `cloud/` now does"* | unchanged: *"Each directory carries its own `README.md`"*; `build/vault/pkg/evidence/cloud/README.md` exists (3,347 B); `evidence/makers/README.md` exists on `main` | **CONFIRMED** |

**The staged README's own universal, tested per landing.** It says *"that was 163
when this migration landed and has grown with every landing since"*. `git log
--format=%h 574902c..main` returns exactly three commits; `git ls-tree -r
--name-only <c> evidence/ | wc -l` at each:

```
574902c (the migration, #124)                  163
3bf4f8a (architecture)   evidence touched 64 → 223   grew
00864bf (cursor, #138)   evidence touched  5 → 227   grew
dac8ebf (door, #140)     evidence touched  2 → 228   grew
```

Every landing after the migration grew `evidence/`. **CONFIRMED over its whole
population.**

### 2.14 "What this does not touch" — **CONFIRMED**

- **No path in the package is under `infra/`, `sheets/` or `exchange/founder-lane/`:**
  `find build/vault/pkg -type f | grep -E 'infra/|sheets/|founder-lane' | wc -l`
  → **0**. The 10 paths are the 5 under `evidence/cloud/`, the 3 under
  `evidence/doors/`, `evidence/README.md` and `exchange/VAULT_TIERS_2026-09-09.md`.
- **No sealed path:** each of the twelve `tools/session.py` SEALED paths tested
  against the package → **no collision**.
- **No `aws_secretsmanager_secret_version` on `main`:** `git grep -n
  'aws_secretsmanager_secret_version' main` returns **three** hits and every one
  is prose forbidding the resource — `infra/README.md:131` (*"No
  `aws_secretsmanager_secret_version` may ever be added"*), `infra/secrets.tf:12`
  (*"There is NO aws_secretsmanager_secret_version resource in this tree and…"*),
  and one review-sheet row. **Zero resource blocks.**
- **`manifest.tsv` "is enforced by nothing, exactly as the README says":** no gate
  row, script or workflow references `manifest.tsv` (`git grep -ln 'manifest.tsv'
  main -- evals/ packages/ scripts/ .github/` → no output). **CONFIRMED.**
- **"Nothing under `sheets/` or the founder's lanes is opened, quoted, or
  reproduced; the vault is cited by path only":** the only hold-close names in the
  package are directory-name citations —
  `grep -rn '2_Internal\|5_Axis\|2_Business\|3_Data_Governance' build/vault/pkg`
  → 5 lines in `VAULT-inventory.md`, 2 in the canon file, all of the form *"above
  all `2_Internal`, `5_Axis`, `2_Business`, `3_Data_Governance`"*. No content.
  `VAULT-inventory.md` states its own boundary: *"No file under `sheets/`,
  `exchange/founder-lane/` … was opened, read, or grepped for content."*
  **CONFIRMED.**

### 2.15 Universals — §6.

---
## 3. The package under the banner

`find build/vault/pkg -type f` — 10 files, 324,753 bytes:

```
exchange/VAULT_TIERS_2026-09-09.md            6,316   (absent on main — ADDED)
evidence/cloud/ALLOWED-inventory.md          52,627   (absent on main — ADDED)
evidence/cloud/KNOW-inventory.md             24,365   (absent on main — ADDED)
evidence/cloud/RUN-inventory.md              46,737   (absent on main — ADDED)
evidence/cloud/VAULT-inventory.md            23,268   (absent on main — ADDED)
evidence/cloud/README.md                      3,347   (absent on main — ADDED)
evidence/doors/banner-door-door-identity.md  74,090   (absent on main — ADDED)
evidence/doors/records-door-139.md           37,373   (absent on main — ADDED)
evidence/doors/records-door-140.md           48,383   (absent on main — ADDED)
evidence/README.md                            8,247   (exists on main — REWRITTEN)
```

Each of the nine tested with `git cat-file -e main:<path>` → absent; the tenth →
present. 9 added, 1 rewritten, 13 paths with `fix_plan.md`,
`session/HANDOFF_LOG.md` and `evidence/doors/README.md`.

---

## 4. Every claim, enumerated

114 checkable assertions. C-numbers run in banner order; the last three are
cross-document consistency. Where a verdict is REFUTED the row points at §8.

| # | claim (banner's words, abbreviated) | driven with | verdict |
|---|---|---|---|
| C1 | head dated `2026-09-09` | `git log -1 main` → 2026-09-09; landing is today | CONFIRMED |
| C2 | "THE VAULT, TIERED AS MEASURED" | the canon file and four inventories are the measurement | CONFIRMED |
| C3 | "TIER 0 ACCEPTED BY THE FOUNDER'S WORD" | §2.12 — the record is the hand's two files | COULD NOT VERIFY |
| C4 | "AGENTS HOLD TWO ACTIONS SECRETS" | `gh api …/actions/secrets` → total_count 0; `door.yml` names three | **REFUTED — R3** |
| C5 | "NO KEY TO THE RUNTIME VAULT" | no workflow assumes a role; `vars.GATE_A_OIDC_ROLE_ARN` unset (0 variables) | CONFIRMED |
| C6 | "GATE A UNTOUCHED" | no package path under `infra/`; `deploy-gate-a.yml` unmodified | CONFIRMED |
| C7 | "9 files are added" | 9 pkg paths absent on main | CONFIRMED |
| C8 | `exchange/VAULT_TIERS_2026-09-09.md` is one of them | pkg listing | CONFIRMED |
| C9 | "4 inventories and their README under `evidence/cloud/`" | 4 `*-inventory.md` + `README.md` | CONFIRMED |
| C10 | "3 door reports under `evidence/doors/`" | pkg listing | CONFIRMED |
| C11 | the three named files | `banner-door-door-identity.md`, `records-door-139.md`, `records-door-140.md` | CONFIRMED |
| C12 | "1 tracked file is rewritten (`evidence/README.md`)" | only pkg path present on main | CONFIRMED |
| C13 | "`session/HANDOFF_LOG.md` gains an entry" | `free-tree-window-vault.sh` PY2 block appends one entry | CONFIRMED |
| C14 | "`evidence/doors/README.md` is re-derived" | window `:143`, `:262` re-derives it | CONFIRMED |
| C15 | "because it counts its own contents" | README on main: *"of the 34 files, 7 were written by the door itself"* | CONFIRMED |
| C16 | "this banner is appended" | window writes the banner under `## Now` | CONFIRMED |
| C17 | "**13 paths in all**" | 10 + 3 | CONFIRMED |
| C18 | "phase 3 of the founder's four-phase order of 2026-09-08" | `git grep 'four-phase' main` → 0 hits; only the hand's two files | COULD NOT VERIFY |
| C19 | "On 2026-09-08 every executable path … was swept" | the sweep is recorded in `VAULT-inventory.md` §3; I re-ran it at `dac8ebf` | CONFIRMED |
| C20 | "for reads of `~/Work/Libration Docs` and found none" | §2.4 — 8 mentions, 0 reads | CONFIRMED |
| C21 | "the one instrument that could reach the vault, `evals/check_record.py`" | it is the only executable that classifies vault cites | CONFIRMED |
| C22 | "deliberately never walks it and says so in its own comment" | `check_record.py:189-195`, quoted §2.4 | CONFIRMED |
| C23 | "the §22 seal travels inside the enforcement root" | `CANON_SECTION22_SHA256` in `evals/check_pins.py`, a tracked gate row | CONFIRMED |
| C24 | "*because CI has no vault*" | `check_pins.py:74-76`, quoted §2.5 | CONFIRMED |
| C25 | RUN needs "the clone" | `actions/checkout` is the only source step | CONFIRMED |
| C26 | "a Docker daemon" | `db_util.py:60` `docker run`; 94 `start_db()` sites | CONFIRMED |
| C27 | "its own `SPINE_TEST_WORKER` id" | `db_util.py:24-27`; `statespec_shards.py:351` | CONFIRMED |
| C28 | "Python 3.12" | `ai-code-gates.yml:53` | CONFIRMED |
| C29 | "Node 22" | `ai-code-gates.yml:115` | CONFIRMED |
| C30 | "**zero secrets**" | `grep 'secrets\.' ai-code-gates.yml` → none | CONFIRMED |
| C31 | "To **land**: GitHub write auth" | `scripts/land.sh` `git push` / `gh pr create` / `gh pr merge` | CONFIRMED |
| C32 | "To make a **paid model call**: one provider key" | `VAULT-inventory.md` §4.3; the ruled key is `FIREWORKS_API_KEY` | CONFIRMED |
| C33 | "The four inventories … land under `evidence/cloud/`" | pkg listing | CONFIRMED |
| C34 | "with every command that produced each figure" | all four carry commands (17/27/123/17 inline spans); the universal over every figure in 146 KB is untested | COULD NOT VERIFY |
| C35 | "under ruling 3" | ruling 3 of 2026-09-05 is quoted in `evidence/README.md` and `cloud/README.md` | CONFIRMED |
| C36 | "`sheets/` (33 files" | `git ls-tree` → 33 | CONFIRMED |
| C37 | "read by five files under `packages/spine/tests/`" | §2.1 | **REFUTED — R1** |
| C38 | "§22-sealed" (of `sheets/`) | §2.1b | **REFUTED — R2** |
| C39 | "`exchange/founder-lane/` (4 files" | `git ls-tree` → 4 | CONFIRMED |
| C40 | "read by nothing" | §2.2 — read by the same two whole-tree scans | **REFUTED — R4** |
| C41 | "one letter-answers file" | §2.3 | CONFIRMED |
| C42 | "and `infra/secrets.tf`" | tracked on main | CONFIRMED |
| C43 | "ship with every clone" | all four rows are tracked at `dac8ebf` | CONFIRMED |
| C44 | "including every throwaway clone a door makes" | a clone carries all tracked paths | CONFIRMED |
| C45 | "a covenant on the hand, not a property of the bytes" | `tools/session.py:115` `NEVER_OPEN`; no encryption, no ignore rule | CONFIRMED |
| C46 | "**The founder accepted this as-is on 2026-09-08**" | §2.12 | COULD NOT VERIFY |
| C47 | "on three grounds the hand put to him" | `TIER0-RISK-ACCEPTANCE.md`, three numbered reasons | COULD NOT VERIFY |
| C48 | ground 1: "encrypting `sheets/` would put the key in the CI runner that reads it" | CI does read `sheets/` (pii-lint + shard runner) — true, though not via the five named files | CONFIRMED |
| C49 | ground 2: "converting a §22-sealed path to ciphertext is his hand's edit alone" | premise false — §2.1b | **REFUTED — R2** |
| C50 | ground 3: "an `age` key has no recovery" | true of age; stated as a general fact | CONFIRMED |
| C51 | "The risk and what reopens it are written in the canon file" | canon §Tier 0, "The risk, stated plainly" / "What reopens this" | CONFIRMED |
| C52 | "two strings of 32 characters or more in `infra/secrets.tf`" | §2.10 — five, all `description` prose | **REFUTED — R5** |
| C53 | "not opened by the hand" | `TIER0-RISK-ACCEPTANCE.md` says a guard blocked it | COULD NOT VERIFY |
| C54 | "which he settles by opening the file once" | the file is readable; a door has now read it | CONFIRMED |
| C55 | "Exactly two" | §2.7 | **REFUTED — R3** |
| C56 | "both GitHub Actions repository secrets" | true of the class, wrong on the count | **REFUTED — R3** |
| C57 | "set by the founder's own shell" | `RUNBOOK.md` uses `gh secret set` ×3; none set yet | **REFUTED — R3** (tense) |
| C58 | "the door identity's private key" | `secrets.DOOR_APP_PRIVATE_KEY` | CONFIRMED |
| C59 | "read only by the token action inside `.github/workflows/door.yml`" | also read at `door.yml:61` | **REFUTED — R3** |
| C60 | "and a model key" | `secrets.ANTHROPIC_API_KEY` | CONFIRMED |
| C61 | "read only by the door's judging step" | also read at `door.yml:61` | **REFUTED — R3** |
| C62 | "There is no third." | `secrets.DOOR_APP_ID` is the third | **REFUTED — R3** |
| C63 | "**No OIDC role … granted to any agent**" | §2.8 — role variable unset, workflow_dispatch only | CONFIRMED |
| C64 | "no cloud credential" | `deploy-gate-a.yml:22` *"there are no cloud keys in the secrets page"*; `gh` → 0 secrets | CONFIRMED |
| C65 | "no Secrets Manager read" | the three reading roles are AWS service roles, not agents; none assumable today | CONFIRMED |
| C66 | "The product runtime's 5 secret containers in `infra/secrets.tf`" | 5 resource blocks; `local.spine_env_secrets` has 5 entries | CONFIRMED |
| C67 | "read by App Runner's and Fargate's roles" | `iam.tf:168-179` (apprunner_instance), `:199-222` (task_execution) | CONFIRMED |
| C68 | "for the DSN alone, by the deploy role" | `iam.tf:104-107` `sid = "MigrateReadsTheDsn"`, one ARN | CONFIRMED |
| C69 | "designed as GitHub OIDC → `aws_iam_role.deploy` → Secrets Manager" | `iam.tf:14`, `:28-48`, `:57` | CONFIRMED |
| C70 | "trusting only this repository's `main`" | `sub = repo:${var.github_repository}:ref:refs/heads/main`; default `librationhq/platform` | CONFIRMED |
| C71 | "**applied by nothing**" | `infra/gate.tf` refuses every plan/apply; no CI applies | CONFIRMED |
| C72 | "`infra/gate.tf` fails every `apply` on every machine" | `condition = var.gate_a_go != var.gate_a_go`, no default | CONFIRMED |
| C73 | "until the founder deletes its validation block in the §IV-A act itself" | file says *"the landing hand DELETES this validation block"* after his go word | CONFIRMED (hedge §2.9) |
| C74 | "That is Gate A, it is his go word" | `deploy-gate-a.yml:51`, `gate.tf` error_message | CONFIRMED |
| C75 | "this landing does not touch it" | 0 package paths under `infra/` or `.github/` | CONFIRMED |
| C76 | "An earlier plan for this phase was a federated role letting cloud agents read that vault" | `TIER0-RISK-ACCEPTANCE.md`: *"A cloud agent reaches it through GitHub Actions OIDC → an IAM role scoped to that agent … That is phase 3's build"* | CONFIRMED |
| C77 | "the measurement is why the plan was wrong" | the canon states the same reasoning | CONFIRMED |
| C78 | "the one class of thing the vault inventory lists as *must never receive*" | `VAULT-inventory.md` §7.2 item 3: *"Any Secrets Manager **value**"* | CONFIRMED |
| C79 | "The door landing … could not carry the report of the banner door that cleared it" | `records-door-140.md` §4.7.3: *"the banner door's report is neither carried nor cited"* | CONFIRMED |
| C80 | "a landing cannot carry the report of the door that clears it" | structural; the door's report post-dates the package | CONFIRMED |
| C81 | "so `banner-door-door-identity.md` lands here" | pkg listing | CONFIRMED |
| C82 | "three rounds ending SAFE" | ROUND 1 verdict + `# ROUND 2` + `# ROUND 3`; `tail -1` → `BANNER SAFE` | CONFIRMED |
| C83 | "`records-door-139.md` lands too" | pkg listing | CONFIRMED |
| C84 | "it refused the door landing's first pull request" | `tail -1` → `RECORDS REFUSED`; subject is PR #139 | CONFIRMED |
| C85 | "which closed unmerged" | `gh pr view 139` → `CLOSED`, `mergedAt: null` | CONFIRMED |
| C86 | "and its grounds were cured at their source before the re-land" | §5 — process narration of the coordinator's cure | **REFUTED — R6 (strip)** |
| C87 | "ruling 3 says all of it lands" | ruling 3 quoted in `evidence/README.md` | CONFIRMED |
| C88 | "`records-door-140.md`, the report that cleared the re-land, #140" | `gh pr view 140` → MERGED at `dac8ebf` | CONFIRMED |
| C89 | "six checks passed" | six §4.7 PASS lines | CONFIRMED |
| C90 | "seven advisories" | A-1 … A-7 | CONFIRMED |
| C91 | "none blocking" | *"Seven advisories are recorded above. **None of them blocks**"* | CONFIRMED |
| C92 | "RECORDS SAFE" | `tail -1` | CONFIRMED |
| C93 | "All three were written by their doors to the paths they were dispatched with" | `cmp` ×3 identical to `build/identity/doors/`; no dispatch brief for these three is reachable | COULD NOT VERIFY |
| C94 | README "said `find evidence -type f \| wc -l` *must return 163*" | the removed line | CONFIRMED |
| C95 | "the tree holds 228 today" | `find` → 228 | CONFIRMED |
| C96 | "the README's own preamble already says later landings add files no manifest row covers" | unchanged preamble | CONFIRMED |
| C97 | "pairs the manifest with a count of the moved set (`wc -l < manifest.tsv` → 156)" | added line; `wc -l` → 156 | CONFIRMED |
| C98 | "and offers no number for the live tree" | added line says so in its own words | CONFIRMED |
| C99 | "names the two directories later landings added" | `makers/` and `cloud/` | CONFIRMED |
| C100 | "since it says each directory carries its own README" | unchanged sentence | CONFIRMED |
| C101 | "and `cloud/` now does" | `evidence/cloud/README.md` is in the package | CONFIRMED |
| C102 | staged README: "has grown with every landing since" | 3 landings after `574902c`: 163 → 223 → 227 → 228 | CONFIRMED |
| C103 | "No §22-sealed path." | none of the twelve is in the package | CONFIRMED |
| C104 | "No `infra/` file." | 0 package paths under `infra/` | CONFIRMED |
| C105 | "No `aws_secretsmanager_secret_version`" | 0 resource blocks anywhere on main | CONFIRMED |
| C106 | "the README's own rule that none may ever be added stands" | `infra/README.md:131`; `infra/secrets.tf:12` | CONFIRMED |
| C107 | "No manifest row" | `manifest.tsv` not in the package | CONFIRMED |
| C108 | "`manifest.tsv` pins the moved set" | 156 rows = the moved set | CONFIRMED |
| C109 | "and is enforced by nothing, exactly as the README says" | no gate row or script references it | CONFIRMED |
| C110 | "Nothing under `sheets/` or the founder's lanes is opened, quoted, or reproduced" | 0 package paths there; no content quoted | CONFIRMED |
| C111 | "the vault is cited by path only" | only directory-name citations in the package | CONFIRMED |
| C112 | banner ≡ `build/land-msg-vault.txt` | §7 | CONFIRMED (both carry R3) |
| C113 | banner ≡ the window's `PY2` log-entry template | §7 | CONFIRMED (both carry R3) |
| C114 | banner is the draft filled by the script, unaltered | regeneration `cmp` identical | CONFIRMED |

**Totals: 114 claims — 94 CONFIRMED, 13 REFUTED, 7 COULD NOT VERIFY.**
The 13 refuted claims are C4, C37, C38, C40, C49, C52, C55, C56, C57, C59, C61, C62, C86, and they group into six refusal grounds:
C37 → R1 · C38, C49 → R2 · C4, C55, C56, C57, C59, C61, C62 → R3 · C40 → R4 ·
C52 → R5 · C86 → R6. The 7 COULD NOT VERIFY are C3, C18, C34, C46, C47, C53, C93.

---

## 5. The strip rule

The banner is mostly substance. Three sentences touch the boundary; I decide each
explicitly.

**(a) PERMITTED.** *"The door landing that preceded this one could not carry the
report of the banner door that cleared it — a landing cannot carry the report of
the door that clears it — so `banner-door-door-identity.md` lands here, three
rounds ending SAFE."* This states a structural property of the record (why an
artifact is carried here rather than there) and then what the carried report
found. It narrates no coordinator conduct and no draft history. It stays.

**(b) REFUSED — the boundary sentence the brief names.** *"`records-door-139.md`
lands too: it refused the door landing's first pull request, which closed
unmerged, and its grounds were cured at their source before the re-land; ruling 3
says all of it lands."*

The sentence has two halves and they fall on opposite sides of the rule.

- *"it refused the door landing's first pull request, which closed unmerged"* —
  **what the report found**, plus a GitHub fact I verified. **Permitted.**
- *"and its grounds were cured at their source before the re-land"* — **the
  coordinator's cure, narrated as process.** It is not what the report examined
  and not what it found; the report ends `RECORDS REFUSED` and says nothing about
  a later cure. The clause's subject is the coordinator's own work between #139
  and #140, its verb is the coordinator's act, and its evidentiary standing is the
  coordinator's word. It is also unverifiable as written: "at their source" is a
  claim about *how* a fix was made, and no artifact in the package establishes it.
  **Refused.**

**Narrowest cure:** delete the clause and its conjunction —
*"`records-door-139.md` lands too: it refused the door landing's first pull
request, which closed unmerged; ruling 3 says all of it lands."* Nothing of
substance is lost: that the re-land was cleared is already stated by the next
sentence, on `records-door-140.md`'s own finding.

**(c) PERMITTED, with a note.** *"An earlier plan for this phase was a federated
role letting cloud agents read that vault; the measurement is why the plan was
wrong."* This is not a draft's history in the sense the rule forbids — it is the
scope of the founder's own phase 3, recorded in
`build/vault/TIER0-RISK-ACCEPTANCE.md` (*"A cloud agent reaches it through GitHub
Actions OIDC → an IAM role scoped to that agent … That is phase 3's build"*), and
it explains what this landing does *instead*. Its subject is identifiable. It
stays. **Note for the record:** the identifying document is in the campaign
directory, not the repository, so a reader of `fix_plan.md` alone cannot resolve
"an earlier plan" — the canon file that lands carries the same sentence, which is
where a reader will find it.

**One further sentence, not refused but flagged.** *"All three were written by
their doors to the paths they were dispatched with."* This restates the
declaration that `evidence/doors/README.md` carries — and that file says of its
own split: *"each entry is the coordinator's claim about its own hand, and a door
may check any of them by opening the file."* The banner states as flat fact what
its source calls a claim. I could not find a dispatch brief for these three under
`build/`; I could confirm the three staged copies are `cmp`-identical to
`build/identity/doors/`. Recorded as COULD NOT VERIFY (C93), not as a refusal.

---
## 6. Universals — every one, against its whole population

Extracted from the whitespace-flattened object with
`re.findall(r"\b(every|all|none|nothing|only|never|no|any|always|each|exactly)\b", flat, re.I)`:
**42 tokens** — `no` 14 · `every` 6 · `nothing` 4 · `only` 4 · `all` 3 · `none` 3
· `never` 3 · `each` 2 · `exactly` 2 · `any` 1 · `always` 0.

| # | universal, in place | population | test | verdict |
|---|---|---|---|---|
| U1 | "**NO KEY** TO THE RUNTIME VAULT" | every agent | no role assumable; 0 Actions variables/secrets | holds |
| U2 | "13 paths in **all**" | the landing's paths | 10 + 3 | holds |
| U3 | "**every** executable path … was swept" | `scripts/ evals/ tools/ packages/ db/ verifier/ infra/ crucible/ .github/ Dockerfile loop.sh` | re-run at `dac8ebf`; 8 mentions, 0 reads | holds |
| U4 | "found **none**" | reads of the vault | 0 | holds |
| U5 | "deliberately **never** walks it" | `check_record.py`'s index | its own comment; no walk exists in the file | holds |
| U6 | "because CI has **no** vault" | the CI runner | `ai-code-gates.yml` has no vault step and no secret | holds |
| U7 | "**every** command that produced each figure" | every figure in four inventories (146 KB) | all four carry commands; not exhaustively tested | **untested** (C34) |
| U8 | "**each** figure" | same | same | **untested** (C34) |
| U9 | "read by **nothing**" (founder-lane) | all readers | two whole-tree scans read all 4 files | **FAILS — R4** |
| U10 | "ship with **every** clone" | every clone | all four rows tracked at `dac8ebf` | holds |
| U11 | "including **every** throwaway clone a door makes" | door clones | a clone carries tracked paths by definition | holds |
| U12 | "the rule that **no** hand opens them" | every hand bound by the canon | `NEVER_OPEN` at `tools/session.py:115` | holds |
| U13 | "an `age` key has **no** recovery" | age keys | true of the tool | holds |
| U14 | "THE ONES IT **NEVER** MAY" | the never-receive class | `VAULT-inventory.md` §7.2 | holds |
| U15 | "**Exactly** two" | Actions repository secrets | three names in `door.yml`; zero set today | **FAILS — R3** |
| U16 | "read **only** by the token action" | readers of `DOOR_APP_PRIVATE_KEY` | also `door.yml:61` | **FAILS — R3** |
| U17 | "read **only** by the door's judging step" | readers of `ANTHROPIC_API_KEY` | also `door.yml:61` | **FAILS — R3** |
| U18 | "There is **no** third" | Actions repository secrets | `secrets.DOOR_APP_ID` | **FAILS — R3** |
| U19 | "**No** OIDC role … granted" | agents | role ARN variable unset; 0 variables | holds |
| U20 | "**no** cloud credential" | agents | 0 secrets of any kind | holds |
| U21 | "**no** Secrets Manager read … granted" | agents | the three reading roles are AWS service roles, unassumable today | holds |
| U22 | "granted to **any** agent" | all agents | same | holds |
| U23 | "trusting **only** this repository's `main`" | the deploy trust policy | one `sub` condition, `…:ref:refs/heads/main` | holds |
| U24 | "applied by **nothing**" | every apply path | `gate.tf` refuses plan and apply; no CI applies | holds |
| U25 | "fails **every** `apply`" | every apply | `var.gate_a_go != var.gate_a_go` is false for every string | holds |
| U26 | "on **every** machine" | every machine | no default + universal-refusing validation | holds |
| U27 | "**never** receive" (quoting the inventory) | §7.2's list | quoted faithfully | holds |
| U28 | "ruling 3 says **all** of it lands" | the campaign's evidence | ruling 3's own words, quoted in `evidence/README.md` | holds |
| U29 | "**none** blocking" | the seven advisories | *"None of them blocks"* — the report's own words | holds |
| U30 | "**All** three were written by their doors" | the three carried reports | `cmp` identical; dispatch paths unreachable | **untested** (C93) |
| U31 | "files **no** manifest row covers" | files added after the migration | 65 files added since `574902c`, 0 manifest rows added | holds |
| U32 | "offers **no** number for the live tree" | the new sentence | it says so; its one number is pinned to `00864bf` | holds |
| U33 | "**each** directory carries its own README" | `evidence/` subdirectories | `captures/ doors/ briefs/ landings/ makers/` on main + `cloud/` staged | holds |
| U34 | "**No** §22-sealed path" | the twelve | none in the package | holds |
| U35 | "**No** `infra/` file" | `infra/` | 0 package paths | holds |
| U36 | "**No** `aws_secretsmanager_secret_version`" | the whole tree | 0 resource blocks on main | holds |
| U37 | "**none** may ever be added" (the README's rule) | future adds | quoted from `infra/README.md:131` | holds |
| U38 | "**No** manifest row" | this landing | `manifest.tsv` untouched | holds |
| U39 | "enforced by **nothing**" | every gate row, script, workflow | `git grep -l manifest.tsv` over `evals/ packages/ scripts/ .github/` → none | holds |
| U40 | "**exactly** as the README says" | the README's wording | *"It cannot see a file added to `evidence/`"* | holds |
| U41 | "**Nothing** under `sheets/` or the founder's lanes is opened, quoted, or reproduced" | the package | 0 paths there; no content | holds |
| U42 | "the vault is cited by path **only**" | the package's vault references | directory names only, no content | holds |

**42 tokens = 34 hold · 5 fail · 3 untested.** The five that fail are **U9**
(R4) and **U15, U16, U17, U18** (all R3). The three untested are **U7, U8**
(C34) and **U30** (C93). The remaining thirty-four hold.

---

## 7. Banner ≡ land message ≡ log entry

No contradiction between the three. They agree, including where they are wrong.

| fact | banner | `build/land-msg-vault.txt` | window `PY2` log entry |
|---|---|---|---|
| paths | "13 paths in all" | "13 tracked paths change" | (not numbered) |
| adds | 9 / 1 rewritten | "9 files added … 1 tracked file rewritten" | (not numbered) |
| Tier B | "Exactly two … There is no third." | "exactly two GitHub Actions secrets, both set by his shell" | "An agent holds exactly two secrets, both GitHub Actions secrets set by his shell" |
| OIDC | "No OIDC role, no cloud credential and no Secrets Manager read is granted to any agent" | "No OIDC role, cloud credential or Secrets Manager read is granted to any agent" | "No agent is granted any read of the runtime vault" |
| Gate A | "this landing does not touch it" | "this landing does not touch infra/" | "Gate A, which this landing does not touch" |
| README cure | "must return 163; the tree holds 228 today" | "must return 163; the tree holds 228 today" | "typed live-tree count is replaced by the derivation its own preamble preaches" |
| carried | 3 reports, rounds/verdicts as in §2.11 | same | same |
| Tier 0 | 33 / 4 / one letter-answers / `infra/secrets.tf` | same | "the sealed material already tracked in plaintext" |

**Consequence for the cure:** refusal **R3** must be cured in **three** places or
the window will land a contradiction it created itself — `build/banner-vault.txt`
(via `build/banner-vault-draft.md`), `build/land-msg-vault.txt` (via
`build/land-msg-vault-draft.txt`), and the `PY2` heredoc in
`build/free-tree-window-vault.sh`. The canon file
`build/vault/pkg/exchange/VAULT_TIERS_2026-09-09.md` already carries
`DOOR_APP_ID` in its parenthetical but also says *"Exactly two"* and *"There is no
third"*, so it is a fourth site. R1, R2 and R4 also appear in the canon file's
Tier 0 table (*"yes — five test files"*, *"§22-sealed: yes"*, *"read by nothing"*),
and R5 appears in the canon's "What reopens this". The banner is downstream of the
canon in every case; curing the banner alone would land the banner disagreeing
with the file it summarises.

---

## 8. What is refused, with the narrowest cure

Six refusals. Five are refuted by the tree or by GitHub; one is the strip rule.

### R1 — "read by five files under `packages/spine/tests/`"
**Ground:** REFUTED (§2.1). The five files named in the campaign's own source
(`test_readability_floor.py`, `test_restore_reach.py`, `test_assignment.py`,
`test_session_tool.py`, `corpus_harness.py`) contain zero reads of `sheets/`;
every hit is a comment, a docstring, or — in `test_session_tool.py` — a list of
paths the test asserts `guard_path` **raises** on. The two files that do read all
33 (`test_fictional_register.py`, `test_corpus.py`) are not among them. No
grep produces five (8 / 6 / 6 by three spellings).
**Cure:** *"read in CI by two files under `packages/spine/tests/`"* — and name
them, since the whole point of the clause is that CI reads the material.

### R2 — "§22-sealed" (of `sheets/`), and the second ground that rests on it
**Ground:** REFUTED (§2.1b). The §22 sealed set is twelve paths
(`exchange/THE_HANDOFF.md` §2.1, *"These twelve paths are the sealed set this
campaign protects"*; `tools/session.py:94-107`) and the §22 executable manifest is
five blocks (`evals/check_pins.py:85-89`). `sheets/` is in neither. It is in
`NEVER_OPEN` (`tools/session.py:115`), a different instrument with a different
rule. The banner's second ground for the founder's acceptance — *"converting a
§22-sealed path to ciphertext is his hand's edit alone"* — therefore rests on a
false attribution.
**Cure:** delete "§22-sealed" from the `sheets/` parenthetical, and restate the
second ground on the instrument that actually governs `sheets/` (the never-open
covenant), or cite whatever grants the founder's-hand-only edit rule if one exists.

### R3 — "Exactly two … There is no third", and the head's "AGENTS HOLD TWO ACTIONS SECRETS"
**Ground:** REFUTED (§2.7), three ways.
1. `.github/workflows/door.yml` on `main` references **three** distinct
   `secrets.` names — `DOOR_APP_ID` (`:61`, `:131`), `DOOR_APP_PRIVATE_KEY`
   (`:61`, `:132`), `ANTHROPIC_API_KEY` (`:61`, `:104`) — and `:59` says *"All
   three must exist or the door stays silent."*
2. `build/identity/RUNBOOK.md`'s founder steps are three `gh secret set` lines.
   The landed banner immediately above this one in `fix_plan.md` says *"setting
   **the three repository secrets** are the founder's hand"* — the new banner
   would contradict its own file.
3. The present tense is false in the other direction:
   `gh api repos/librationhq/platform/actions/secrets` → **total_count 0**
   (and 0 variables, 0 org secrets, 0 environments). No agent holds any Actions
   secret today; `door.yml:18` says so.
   Additionally "read **only** by" is false of both named secrets — each is read a
   second time at `door.yml:61`.
**Cure:** *"Three, all GitHub Actions repository secrets the founder will set from
his own shell: the door identity's App id and private key, read by the token
action inside `.github/workflows/door.yml`, and a model key, read by the door's
judging step — none of them set yet. There is no fourth."* Apply in all four sites
(§7).

### R4 — "`exchange/founder-lane/` (4 files, read by nothing)"
**Ground:** REFUTED (§2.2). `test_fictional_register.py`'s `_files()` and
`test_corpus.py`'s whole-tree stale-claim scan each read all four founder-lane
files, exactly as they read the 33 under `sheets/` — replicated by me, paths only:
`founder-lane=4` for both walks. Neither `_VENDOR` nor `skip_dirs` excludes
`exchange/`.
**Cure:** *"`exchange/founder-lane/` (4 files, read only by the same two
whole-tree scans)"*, or drop the parenthetical.

### R5 — "two strings of 32 characters or more in `infra/secrets.tf`"
**Ground:** REFUTED (§2.10). Counted, never printed: **five** quoted strings of
≥32 characters, on lines 33, 39, 45, 51, 57 — each the `description =` field of a
secret container, lengths 152/154/223/101/100, all English prose. Every `name =`
is 15–20 characters. Strings ≥32 characters with no space and no `/` — the shape a
credential would have: **zero**. The typed "two" comes from
`build/vault/TIER0-RISK-ACCEPTANCE.md`, where it was recorded from a *blocked*
inspection and never re-derived. The banner would put a wrong number into the
permanent record as an open item on the founder's queue.
**Cure:** either state the measured five and what they are, or — since a door has
now measured them and the file itself says *"There is NO
aws_secretsmanager_secret_version resource in this tree"* — close the item and say
so.

### R6 — "and its grounds were cured at their source before the re-land" (STRIP RULE)
**Ground:** process narration of the coordinator's own cure (§5b). The clause is
not what `records-door-139.md` examined and not what it found; the report ends
`RECORDS REFUSED` and records nothing about a later cure. Its subject is the
coordinator's work between #139 and #140, and no artifact in the package
establishes "at their source".
**Cure:** delete the clause. *"`records-door-139.md` lands too: it refused the
door landing's first pull request, which closed unmerged; ruling 3 says all of it
lands."*

---

## 9. Recorded, not refused

- **The founder's acceptance (C3/C46/C47).** COULD NOT VERIFY, hedge stated in
  §2.12: the record consists of `build/vault/TIER0-RISK-ACCEPTANCE.md` and the
  canon file, both written by the coordinating hand; `git grep 'four-phase' main`
  → 0 hits; nothing in the founder's own hand is reachable to me, and I am
  forbidden the vault. `3_Engineering.md:515` sets the campaign's own bar for
  attributing a sentence to the founder ("resolves to a committed record"), which
  this does not yet meet on `main`.
- **`TIER0-RISK-ACCEPTANCE.md` does not land** although its own first paragraph
  says *"It lands so the decision is a record and not a recollection."* It is not
  in `build/vault/pkg/`. Not a banner claim — the banner correctly says the risk
  is written in the canon file — but the coordinator may want it in the package.
- **`gate.tf`'s actor (C73).** The banner says "the founder deletes"; the file
  says "the landing hand DELETES … after … he has spoken the go word". Substance
  identical.
- **`deploy-gate-a.yml` does contain `aws-actions/configure-aws-credentials`.**
  Inert (`vars.GATE_A_OIDC_ROLE_ARN` unset, `workflow_dispatch` only), so the
  banner's "granted" holds — but a reader who greps will find it, and the record
  should not surprise them.
- **The staged `evidence/README.md` states 227 at `00864bf`** while the banner
  states 228 today. Both are right at their own commits; not a contradiction.
- **`evidence/cloud/README.md`'s own provenance paragraph** already says the four
  inventories were *"typed by the coordinating hand … not by a door"* and that
  *"No door has audited them as a set"*. This door did not audit them as a set
  either; U7/U8 are untested.

---

## 10. Compliance

- Nothing under `sheets/`, `exchange/founder-lane/`, `DOSSIER`,
  `crucible/ANSWERS*`, any `.env`, or `~/Work/Libration Docs` was opened. All
  counts for those paths are name-listings (`git ls-tree`, `find -print`) or
  path-only walk replications that never called `read_text`. One incidental
  exposure to disclose: a repository-wide `git grep` for `DOOR_APP_PRIVATE_KEY`
  matched two configuration-table lines inside `sheets/DEPLOY_RUNBOOK.md`. No
  secret, key, token or person-data value was in them, none is reproduced here,
  and the grep was not repeated.
- No secret, key, token or person-data value is printed anywhere in this report.
  `infra/secrets.tf` is reported by count, line number, length and character
  class only.
- The platform repository was read-only throughout: no checkout, pull, stash,
  commit or edit. No clone was needed.
- No spine database suite was run. No package was imported, so `SPINE_TEST_WORKER`
  was never needed; the two test walks were *replicated* with `pathlib`, reading
  no file content.
- I created no `__pycache__`. Four already exist under `build/`
  (`build/`, `build/harness/`, `build/arch/tools/`,
  `build/arch/packages/spine/tests/`); every file in them is dated
  2026-09-05 or 2026-09-06, or — for `build/__pycache__/fill-banner-vault.cpython-314.pyc`
  — 15:58 today, all before this door's first write at 16:27 (`regen.py`, `regen-banner.txt`). Stated as measured rather
  than as "none", because the sentence I first wrote was "none" and `find`
  refused it. The fill script was copied to
  `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/` and run there, writing only to
  that directory; `build/banner-vault.txt` and `build/land-msg-vault.txt` are
  untouched (the object still hashes `5ebcb641…2a179`).
- This report is the only file I wrote inside the campaign tree.

**ROUND 1 VERDICT — BANNER REFUSED** *(superseded by ROUND 2 below; recorded, not withdrawn)*

---

# ROUND 2

**Same door, same model and effort:** Claude Opus 5 (`claude-opus-5[1m]`),
maximum reasoning effort. **Driven 2026-09-09**, after the coordinator cured the
six round-1 grounds at their sources. **Mode unchanged:** read-only on the
platform repository, nothing edited but this file.

**I re-drove the whole banner, not the cured sentences only.** Every figure was
re-measured from the tree at this tip, every quoted comment re-read, every GitHub
fact re-queried. Nothing below is carried over from round 1 on memory; where a
round-1 finding is repeated it is because I ran the command again and got the
same answer. Two round-1 statements of my own were wrong in detail and are
corrected here (§R2.2b, §R2.9).

## R2.0 The object

```
$ shasum -a 256 build/banner-vault.txt
3f245ccd7448952c30c6b556e2821fd43d3950ccf0ee88a823bc70e8eb55f33c  build/banner-vault.txt
$ wc -c build/banner-vault.txt
    5575 build/banner-vault.txt
```

- **sha256:** `3f245ccd7448952c30c6b556e2821fd43d3950ccf0ee88a823bc70e8eb55f33c`
- **bytes:** `5575` · **words:** 891
- `build/land-msg-vault.txt` — `711b4f9afe87f385981716b041e85f45bd42a1555486c84524812cbe02340627`, 2,595 B
- `build/vault/pkg/exchange/VAULT_TIERS_2026-09-09.md` — `4e7216b1b5cb6f19384ed7eb51cd77872ffc0e656f8474c33a61a747309e2b09`, 7,241 B
- **Repository:** `main` still at `dac8ebffa53b77f8cecb8eda3e356a31ef1e9f2f`,
  `git status --porcelain` → 0 lines.
- **Package:** the same 10 files; only `exchange/VAULT_TIERS_2026-09-09.md`
  changed size (6,316 → 7,241 B). The other nine are byte-for-byte the round-1
  sizes.

**Provenance re-driven.** Copied the fill script to scratch with `OUT`/`MSG_OUT`
redirected, ran `--write`, compared:

```
sha256(r2-banner.txt) = 3f245ccd…5f33c   cmp vs build/banner-vault.txt   → identical
sha256(r2-msg.txt)    = 711b4f9a…40627   cmp vs build/land-msg-vault.txt → identical
```

The script gained four markers since round 1, and I drove each derivation myself
rather than trusting its label:

| marker | script's value | my command | mine |
|---|---|---|---|
| `ACTIONSSECRETS` | 0 | `gh api repos/librationhq/platform/actions/secrets --jq .total_count` | **0** (variables 0, org-secrets 0, environments 0) |
| `DOORSECRETNAMES` | 3 | `git show main:.github/workflows/door.yml \| grep -oE 'secrets\.[A-Z_]+' \| sort -u \| wc -l` | **3** |
| `LONGSTRINGS` | 5 | `git show main:infra/secrets.tf \| grep -cE '"[^"]{32,}"'` | **5** |
| `CREDSHAPED` | 0 | `git show main:infra/secrets.tf \| grep -cE '"[^" /]{32,}"'` | **0** |

One derivation subtlety, checked because the banner's wording differs from the
marker's: `LONGSTRINGS` counts **lines** (`grep -c`), the banner says **strings**.
I counted both — 5 lines (33, 39, 45, 51, 57) and 5 total matches, and every one
of the five lines begins `description =`. Lines and strings coincide here, so the
banner's word is true; if a second long string ever joined one of those lines the
marker would go quiet while the sentence went wrong.

## R2.1 The six round-1 grounds, re-driven at their sources

| ground | round-1 defect | driven now | verdict |
|---|---|---|---|
| **R1** "read by five files" | five named files, none of which read `sheets/` | the banner now says the two whole-tree scans, `test_fictional_register.py` and `test_corpus.py`; I re-derived the readers from scratch — §R2.2a — and they are exactly those two | **CURED** |
| **R2** "§22-sealed" of `sheets/` | `sheets/` is not in the sealed set | banner now: *"in `tools/session.py`'s never-open set under `THE_HANDOFF.md` §2.2 — not in the §22 sealed set, which is twelve other paths"*; verified §R2.2c | **CURED** |
| **R3** "Exactly two … no third" | `door.yml` names three; zero exist | banner now: *"Exactly three … of which 0 exist today … There is no fourth"*; verified §R2.2d | **CURED** |
| **R4** "read by nothing" (founder-lane) | read by the two scans | banner now folds the founder-lane into *"All three are read in CI"*; re-measured `founder-lane=4` under both scans | **CURED** |
| **R5** "two strings ≥32" | five, all `description` prose | banner now: *"5 strings of 32 characters or more are all `description` fields … none is credential-shaped"*; both greps re-run | **CURED** |
| **R6** strip: "cured at their source" | process narration | the clause is gone: *"it refused the door landing's first pull request, which closed unmerged; ruling 3 says all of it lands"* — what the report found, and a GitHub fact | **CURED** |

All six are cured, at the source, in every artifact I can reach. No refused
phrase from round 1 survives anywhere in the banner, the land message, the canon
file, the window's `PY2` template, or the four inventories (§R2.6).

## R2.2 The new sentences, driven hardest

### R2.2a "All three are read in CI by the two whole-tree … scans" — the reader set, re-derived

I did not reuse round 1's answer. Re-enumerated every file under
`packages/spine/tests/` with a broad walk
(`git grep -ln -E 'rglob\("\*"\)|iterdir\(\)|os\.walk\('`) — four files, and only
two reach the tree root:

- `test_console_design.py` — `for path in sorted(CONSOLE_DIR.rglob("*"))`. Console
  directory only. (The coordinator's own check confirmed independently.)
- `test_session_tool.py` — `os.walk(base)` over `tools` and
  `packages/spine/tests` only, `.py` files only.
- `test_fictional_register.py` — `_files()` over `ROOT.iterdir()` minus `_VENDOR`.
- `test_corpus.py` — `root.rglob("*")` at `parents[3]`.

Replicated both root walks (paths only; no file under `sheets/`,
`exchange/founder-lane/` or the letter lane was opened):

```
test_fictional_register (read_bytes)   sheets=33 founder-lane=4 letter-answers=1
test_corpus            (read_text)     sheets=33 founder-lane=4 letter-answers=1
```

Both run in CI: `evals/run_evals.py:145` `("pii-lint", "python3 -m unittest
packages.spine.tests.test_fictional_register packages.spine.tests.test_pii")`, and
`("spine-statespec", "python3 evals/statespec_shards.py")`, whose header says it
replaces `python3 -m unittest discover -s packages/spine/tests -t .`. The workflow
runs `python evals/run_evals.py` (`ai-code-gates.yml:96`).
`crucible/check_census.py`, `crucible/check_cites.py` and `evals/check_record.py`
also walk from the root, but none is a gate row and none is invoked by the
workflow — so *in CI* the two are exhaustive. **"All three are read in CI by the
two … scans" — CONFIRMED, and "the two" is exhaustive.**

### R2.2b "which read every tracked text file" — tested against the whole population

`git ls-tree -r --name-only main` → **945** tracked files. I computed what each
walk visits and took the union:

```
tracked files                      945
visited by test_fictional_register 950   (working tree; 7 untracked extras)
visited by test_corpus             951
union                              952
TRACKED FILES NEITHER SCAN VISITS:   0
```

The universal holds — **jointly**, which is how the sentence is built (the
relative clause takes the plural subject). Stated precisely, because each scan
alone does *not* read every tracked text file:

- `test_fictional_register` skips `_VENDOR` directories, the suffixes `.pyc` and
  `.sha256`, and its own file. Its one-scan-only misses are
  `exchange/sealed-lane/MANIFEST.sha256` and itself — both read by `test_corpus`.
- `test_corpus` skips `.git node_modules dist __pycache__ .pytest_cache .venv`
  and `fix_plan.md`, and `continue`s on `UnicodeDecodeError`. Its one-scan-only
  miss is `fix_plan.md` — read by the register.

Only three tracked files are reached by exactly one scan, and every one of the
three is text and is read by the other. **CONFIRMED.**

**Correction to my round-1 report.** I wrote there that
`test_fictional_register` *"`read_text()`s every file it yields"*. It does not:
it reads **bytes** — `_EMAIL.findall(path.read_bytes())` (`:735`, `:1192`),
`_PHONE.findall(path.read_bytes())` (`:749`, `:766`). The correction strengthens
the banner, not weakens it: the register reads binaries too, so the union's
coverage of *text* files is not merely joint but comfortable.

### R2.2c The never-open / sealed distinction — **CONFIRMED**

- `tools/session.py:115`, with the comment above it at `:114`: *"Never opened by
  this program, at any depth, for any reason (§2.2)."* —
  `NEVER_OPEN = ("/sheets/", "/exchange/founder-lane/", "/crucible/ANSWERS")`.
- `exchange/THE_HANDOFF.md:500`, §2.2 is titled *"His, in a stronger sense — do
  not even read"*, and lists **`sheets/`** (*"You may `ls` them and you may name
  them. **Never open the contents.**"*) and **`exchange/founder-lane/`** (*"his
  lane"*). The banner's attribution of §2.2 is exact.
- The §22 sealed set: `THE_HANDOFF.md:404` §2.1, *"These twelve paths are the
  sealed set this campaign protects"*; `tools/session.py:94-107` holds twelve
  entries and none is `sheets/`, the founder's lanes or the letter-answers file.
  **"twelve other paths" — CONFIRMED**, the word "other" doing real work.
- **"the letter-answers file is covered by the canon's word alone" — CONFIRMED.**
  `exchange/letter-drafts-2026-09-03/founders-letter-answers-2026-09-03.md` is
  named in seven tracked files — a manifest, two door reports, a capture, a
  maker's report, `exchange/D1_EVIDENCE_2026-09-03.md` and a sibling draft — and
  in **no** guard: `git grep 'letter-answers' main -- tools/ evals/ packages/
  .github/ crucible/` returns nothing, and `NEVER_OPEN`'s third entry is
  `/crucible/ANSWERS`, which this path does not match. Inside the landing package
  it is named only by the canon file and by `VAULT-inventory.md` §1.3, which
  flagged it and asked for a ruling. The canon is that ruling.

### R2.2d Tier B — **CONFIRMED, every clause**

Every `secrets.` reference in `.github/workflows/door.yml` on `main`:

```
:61   DOOR_CONFIGURED: ${{ secrets.DOOR_APP_ID != '' && secrets.DOOR_APP_PRIVATE_KEY != '' && secrets.ANTHROPIC_API_KEY != '' }}
:104          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
:131          app-id: ${{ secrets.DOOR_APP_ID }}
:132          private-key: ${{ secrets.DOOR_APP_PRIVATE_KEY }}
```

- **"the 3 distinct names"** — `grep -oE 'secrets\.[A-Z_]+' | sort -u` → three.
- **"each at its configured-check and at the one step that uses it"** — each name
  occurs exactly **twice**: once at `:61` (the `DOOR_CONFIGURED` env expression)
  and once in one step. `ANTHROPIC_API_KEY` → `Judge` (`:100-104`);
  `DOOR_APP_ID` and `DOOR_APP_PRIVATE_KEY` → `Mint the door's token`
  (`:126-132`). Two names share a step and each still has exactly one. The
  sentence is exactly right, and the round-1 defect it replaces (*"read **only**
  by"*, false because of `:61`) is gone — `:61` is now the "configured-check" the
  sentence names.
- **"the workflow staying silent until all three exist"** — every step but the
  "Say so when the door is not yet configured" step carries
  `if: env.DOOR_CONFIGURED == 'true'` (`:68 :73 :84 :92 :102 :115 :128 :135
  :163`), and `:59` says *"All three must exist or the door stays silent."*
- **"of which 0 exist today"** — re-queried live, not taken from the marker:
  `actions/secrets` → 0, `actions/variables` → 0,
  `actions/organization-secrets` → 0, `environments` → 0.
- **"There is no fourth"** — three names, no fourth `secrets.` reference in the
  file; and no fourth secret exists anywhere to hold.
- **"to be set by the founder's own shell"** — `build/identity/RUNBOOK.md` steps
  are three `gh secret set` lines. The head's **"AGENTS MAY HOLD THREE"** is
  modal and matches.

### R2.2e `infra/secrets.tf`, counted and not printed — **CONFIRMED**

- *"declares 5 containers"* — `grep -c '^resource "aws_secretsmanager_secret" '`
  → 5, named `session_secret`, `fireworks_api_key`, `database_url`, `tenant_id`,
  `page_base_url`, and `local.spine_env_secrets` (`:65-71`) maps exactly those five.
- *"and no value"* — `git grep '^resource "aws_secretsmanager_secret_version"'`
  over `main` → **0**. The file says so itself at `:12`.
- *"its 5 strings of 32 characters or more are all `description` fields"* — 5
  matches on 5 lines (33, 39, 45, 51, 57), every line beginning
  `description =`. Lengths 152/154/223/101/100; every `name =` field is 15–20.
- *"none is credential-shaped (`grep -cE '"[^" /]{32,}"'` → 0)"* — I ran that
  exact command: **0**.
- *"counted and not printed"* — checkable, and I checked it: I extracted all five
  strings and searched every landing artifact (banner, land message, window
  script, all 10 package files) for each and for its first 40 characters.
  **0 hits.** Nothing is reproduced. No value appears in this report either.

### R2.2f The founder's three grounds, as re-stated — **CONFIRMED / hedged**

- **Ground 1**, *"encrypting `sheets/` would put the key in the CI runner that
  scans it"* — CONFIRMED: the two scans run under `pii-lint` and the shard
  runner, and CI runs `evals/run_evals.py`.
- **Ground 2**, *"the hand may never open his sheets, so converting them to
  ciphertext is an act only his hand can perform"* — the premise is quoted law
  (§2.2 *"Never open the contents"*; `session.py:114` *"at any depth, for any
  reason"*), and the conclusion follows from it: an agent bound by the covenant
  cannot run a command that opens those bytes, whatever it does with them after.
  **CONFIRMED as an inference from the quoted rule**, with one tension named for
  the record: the same paragraph says CI *scans* the files lawfully, so what the
  rule forbids is the hand's act, not every process that reads. That is coherent,
  and it is the distinction the sentence rests on. This is a strictly better
  ground than round 1's (*"converting a §22-sealed path…"*), which rested on a
  false premise.
- **Ground 3**, *"an `age` key has no recovery"* — a general fact about the tool.
  CONFIRMED.

## R2.3 The whole banner, re-enumerated

129 checkable assertions, in banner order. Every one driven this round.

| # | claim | driven with | verdict |
|---|---|---|---|
| 1 | head dated 2026-09-09 | landing date; tip dated 2026-09-09 | CONFIRMED |
| 2 | "THE VAULT, TIERED AS MEASURED" | canon + four inventories | CONFIRMED |
| 3 | "TIER 0 ACCEPTED BY THE FOUNDER'S WORD" | §R2.8 | COULD NOT VERIFY |
| 4 | "AGENTS MAY HOLD THREE ACTIONS SECRETS" | §R2.2d | CONFIRMED |
| 5 | "NO KEY TO THE RUNTIME VAULT" | 0 secrets, 0 variables, no role assumable | CONFIRMED |
| 6 | "GATE A UNTOUCHED" | 0 package paths under `infra/` or `.github/` | CONFIRMED |
| 7 | "9 files are added" | 9 pkg paths, each `git cat-file -e main:<p>` → absent | CONFIRMED |
| 8 | `exchange/VAULT_TIERS_2026-09-09.md` | pkg listing | CONFIRMED |
| 9 | "4 inventories and their README under `evidence/cloud/`" | 4 `*-inventory.md` + README | CONFIRMED |
| 10 | "3 door reports under `evidence/doors/`" | pkg listing | CONFIRMED |
| 11 | the three names | listing matches | CONFIRMED |
| 12 | "1 tracked file is rewritten (`evidence/README.md`)" | only pkg path present on main | CONFIRMED |
| 13 | "`session/HANDOFF_LOG.md` gains an entry" | window `PY2` appends one | CONFIRMED |
| 14 | "`evidence/doors/README.md` is re-derived" | window `PYDOORS` block | CONFIRMED |
| 15 | "because it counts its own contents" | README on main: *"of the 34 files"* | CONFIRMED |
| 16 | "this banner is appended" | window writes it under `## Now` | CONFIRMED |
| 17 | "**13 paths in all**" | 10 + 3 | CONFIRMED |
| 18 | "phase 3 of the founder's four-phase order of 2026-09-08" | `git grep 'four-phase' main` → 0 | COULD NOT VERIFY |
| 19 | "every executable path … was swept" | re-run over the eleven roots at this tip | CONFIRMED |
| 20 | "found none" | 8 mentions, 0 reads | CONFIRMED |
| 21 | "the one instrument … `evals/check_record.py`" | only executable classifying vault cites | CONFIRMED |
| 22 | "never walks it and says so in its own comment" | `check_record.py:189-193`, re-read | CONFIRMED |
| 23 | "the §22 seal travels inside the enforcement root" | `CANON_SECTION22_SHA256` in a tracked gate row | CONFIRMED |
| 24 | "*because CI has no vault*" | `check_pins.py:74-75`, re-read verbatim | CONFIRMED |
| 25 | RUN: "the clone" | `actions/checkout` only source step | CONFIRMED |
| 26 | "a Docker daemon" | `db_util.py:60` `docker run`; 94 `start_db()` sites | CONFIRMED |
| 27 | "its own `SPINE_TEST_WORKER` id" | `db_util.py:24-27`; `statespec_shards.py:351` | CONFIRMED |
| 28 | "Python 3.12" | `ai-code-gates.yml:53` | CONFIRMED |
| 29 | "Node 22" | `ai-code-gates.yml:115` | CONFIRMED |
| 30 | "**zero secrets**" | `grep -c 'secrets\.'` on the workflow → **0** | CONFIRMED |
| 31 | "To **land**: GitHub write auth" | `scripts/land.sh` push/PR/merge | CONFIRMED |
| 32 | "one provider key" | `VAULT-inventory.md` §4.3 | CONFIRMED |
| 33 | "four inventories … land under `evidence/cloud/`" | pkg listing | CONFIRMED |
| 34 | "with every command that produced each figure" | all four carry commands; untested over every figure | COULD NOT VERIFY |
| 35 | "under ruling 3" | `evidence/README.md:8` quotes ruling 3 of 2026-09-05 | CONFIRMED |
| 36 | "`sheets/` (33 files)" | `git ls-tree` → 33 | CONFIRMED |
| 37 | "`exchange/founder-lane/` (4 files)" | `git ls-tree` → 4 | CONFIRMED |
| 38 | "one letter-answers file" | `git ls-tree \| grep -c` → 1 | CONFIRMED |
| 39 | "ship with every clone" | all tracked at `dac8ebf` | CONFIRMED |
| 40 | "including every throwaway clone a door makes" | a clone carries tracked paths | CONFIRMED |
| 41 | "All three are read in CI" | §R2.2a — 33/4/1 under both scans | CONFIRMED |
| 42 | "by the two whole-tree **person-data** scans" | §R2.7 — `test_corpus.py`'s walk is the stale-claim guard | **REFUTED — R7** |
| 43 | named `test_fictional_register.py` and `test_corpus.py` | §R2.2a; exhaustive in CI | CONFIRMED |
| 44 | "which read every tracked text file" | §R2.2b — union misses 0 of 945 | CONFIRMED |
| 45 | "a covenant on the hand, not a property of the bytes" | `NEVER_OPEN`; no encryption, no ignore rule | CONFIRMED |
| 46 | "in `tools/session.py`'s never-open set" | `:115` | CONFIRMED |
| 47 | "under `THE_HANDOFF.md` §2.2" | `:500`, and `session.py:114` cites §2.2 | CONFIRMED |
| 48 | "not in the §22 sealed set" | none of the twelve is `sheets/` or a lane | CONFIRMED |
| 49 | "which is twelve other paths" | `SEALED` has 12 entries, all other | CONFIRMED |
| 50 | "the letter-answers file is covered by the canon's word alone" | §R2.2c — named in no guard | CONFIRMED |
| 51 | "**The founder accepted this as-is on 2026-09-08**" | §R2.8 | COULD NOT VERIFY |
| 52 | "on three grounds the hand put to him" | `TIER0-RISK-ACCEPTANCE.md` | COULD NOT VERIFY |
| 53 | ground 1: key in the CI runner that scans it | §R2.2f | CONFIRMED |
| 54 | ground 2a: "the hand may never open his sheets" | §2.2; `session.py:114` | CONFIRMED |
| 55 | ground 2b: "an act only his hand can perform" | §R2.2f — inference from the quoted rule | CONFIRMED (inference) |
| 56 | ground 3: "an `age` key has no recovery" | property of the tool | CONFIRMED |
| 57 | "The risk and what reopens it are written in the canon file" | canon §"The risk, stated plainly" / "What reopens this" | CONFIRMED |
| 58 | "`infra/secrets.tf` is not Tier 0" | consistent across banner, canon, land message | CONFIRMED |
| 59 | "it declares 5 containers" | 5 resource blocks; 5 in `spine_env_secrets` | CONFIRMED |
| 60 | "and no value" | 0 `aws_secretsmanager_secret_version` resources on main | CONFIRMED |
| 61 | "its 5 strings of 32 characters or more" | 5 matches on 5 lines | CONFIRMED |
| 62 | "are all `description` fields" | lines 33/39/45/51/57, each `description =` | CONFIRMED |
| 63 | "counted and not printed" | 0 hits of any of the five in any landing artifact | CONFIRMED |
| 64 | "none is credential-shaped (grep → 0)" | that exact grep → 0 | CONFIRMED |
| 65 | "Exactly three" | §R2.2d | CONFIRMED |
| 66 | "all GitHub Actions repository secrets" | all three read via the `secrets` context | CONFIRMED |
| 67 | "to be set by the founder's own shell" | `RUNBOOK.md`, three `gh secret set` | CONFIRMED |
| 68 | "of which 0 exist today" | live `gh api` → 0 | CONFIRMED |
| 69 | "the App's identifier (`DOOR_APP_ID`)" | `door.yml:61`, `:131` | CONFIRMED |
| 70 | "the door identity's private key" | `:61`, `:132` | CONFIRMED |
| 71 | "and a model key" | `:61`, `:104` | CONFIRMED |
| 72 | "the 3 distinct names `door.yml` reads" | `sort -u` → 3 | CONFIRMED |
| 73 | "each at its configured-check" | each name at `:61` | CONFIRMED |
| 74 | "and at the one step that uses it" | each name at exactly one step | CONFIRMED |
| 75 | "the workflow staying silent until all three exist" | every step gated on `DOOR_CONFIGURED` | CONFIRMED |
| 76 | "There is no fourth." | no fourth `secrets.` name; none exists | CONFIRMED |
| 77 | "**No OIDC role … granted to any agent**" | `vars.GATE_A_OIDC_ROLE_ARN` unset (0 variables) | CONFIRMED |
| 78 | "no cloud credential" | 0 secrets of any kind | CONFIRMED |
| 79 | "no Secrets Manager read" | the three reading roles are AWS service roles, unassumable today | CONFIRMED |
| 80 | "5 secret containers in `infra/secrets.tf`" | 5 | CONFIRMED |
| 81 | "read by App Runner's and Fargate's roles" | `iam.tf:170` (apprunner_instance), `:213` (task_execution) | CONFIRMED |
| 82 | "for the DSN alone, by the deploy role" | `iam.tf:105-107` `sid = "MigrateReadsTheDsn"` | CONFIRMED |
| 83 | "OIDC → `aws_iam_role.deploy` → Secrets Manager" | `iam.tf:14`, `:28-48`, `:57` | CONFIRMED |
| 84 | "trusting only this repository's `main`" | `:48` `repo:${var.github_repository}:ref:refs/heads/main`, default `librationhq/platform` | CONFIRMED |
| 85 | "**applied by nothing**" | `gate.tf` refuses plan and apply; no CI applies | CONFIRMED |
| 86 | "fails every `apply` on every machine" | `:37` `condition = var.gate_a_go != var.gate_a_go`, no default | CONFIRMED |
| 87 | "until the founder deletes its validation block in the §IV-A act itself" | `gate.tf` header; file says "the landing hand", after his go word | CONFIRMED (hedge) |
| 88 | "That is Gate A, it is his go word" | `deploy-gate-a.yml:51`; `gate.tf` error_message | CONFIRMED |
| 89 | "this landing does not touch it" | 0 package paths under `infra/` | CONFIRMED |
| 90 | "An earlier plan … a federated role" | `TIER0-RISK-ACCEPTANCE.md`: *"That is phase 3's build"* | CONFIRMED |
| 91 | "the measurement is why the plan was wrong" | canon states the same | CONFIRMED |
| 92 | "the one class of thing … *must never receive*" | `VAULT-inventory.md` §7.2 item 3 | CONFIRMED |
| 93 | "could not carry the report of the banner door that cleared it" | `records-door-140.md` §4.7.3 | CONFIRMED |
| 94 | "a landing cannot carry the report of the door that clears it" | structural | CONFIRMED |
| 95 | "`banner-door-door-identity.md` lands here" | pkg listing | CONFIRMED |
| 96 | "three rounds ending SAFE" | ROUND 1/2/3 headings; `tail -1` → `BANNER SAFE` | CONFIRMED |
| 97 | "`records-door-139.md` lands too" | pkg listing | CONFIRMED |
| 98 | "it refused the door landing's first pull request" | `tail -1` → `RECORDS REFUSED` | CONFIRMED |
| 99 | "which closed unmerged" | `gh pr view 139` → CLOSED, `mergedAt: null` | CONFIRMED |
| 100 | "ruling 3 says all of it lands" | ruling 3, quoted in `evidence/README.md` | CONFIRMED |
| 101 | "`records-door-140.md` … cleared the re-land, #140" | `gh pr view 140` → MERGED at `dac8ebf` | CONFIRMED |
| 102 | "six checks passed" | §4.7.1–§4.7.6, six PASS lines | CONFIRMED |
| 103 | "seven advisories" | A-1 … A-7 | CONFIRMED |
| 104 | "none blocking" | *"None of them blocks"* | CONFIRMED |
| 105 | "RECORDS SAFE" | `tail -1` | CONFIRMED |
| 106 | "All three were written by their doors to the paths they were dispatched with" | `cmp` ×3 identical; no dispatch brief reachable | COULD NOT VERIFY |
| 107 | README said *must return 163* | the removed line | CONFIRMED |
| 108 | "the tree holds 228 today" | `find evidence -type f` → 228 | CONFIRMED |
| 109 | "the README's own preamble already says…" | unchanged preamble | CONFIRMED |
| 110 | "(`wc -l < manifest.tsv` → 156)" | → 156 | CONFIRMED |
| 111 | "offers no number for the live tree" | the added sentence says so; its one figure is pinned to `00864bf` (→ 227, verified) | CONFIRMED |
| 112 | "names the two directories later landings added" | `makers/`, `cloud/` | CONFIRMED |
| 113 | "since it says each directory carries its own README" | unchanged sentence | CONFIRMED |
| 114 | "and `cloud/` now does" | `evidence/cloud/README.md` in the package | CONFIRMED |
| 115 | staged README: "has grown with every landing since" | 163 → 223 → 227 → 228 over the only three landings after `574902c` | CONFIRMED |
| 116 | "No §22-sealed path." | none of the twelve in the package | CONFIRMED |
| 117 | "No `infra/` file." | 0 | CONFIRMED |
| 118 | "No `aws_secretsmanager_secret_version`" | 0 resource blocks on main | CONFIRMED |
| 119 | "the README's own rule that none may ever be added stands" | `infra/README.md:131`; `secrets.tf:12` | CONFIRMED |
| 120 | "No manifest row" | `manifest.tsv` not in the package | CONFIRMED |
| 121 | "`manifest.tsv` pins the moved set" | 156 rows | CONFIRMED |
| 122 | "enforced by nothing, exactly as the README says" | 0 references in `evals/ packages/ scripts/ .github/ tools/` | CONFIRMED |
| 123 | "Nothing under `sheets/` or the founder's lanes is opened, quoted, or reproduced" | 0 package paths there; no content | CONFIRMED |
| 124 | "the vault is cited by path only" | only directory-name citations, in 2 package files | CONFIRMED |
| 125 | banner ≡ `land-msg-vault.txt` | §R2.5 | CONFIRMED (both carry R7) |
| 126 | banner ≡ the window's `PY2` entry | §R2.5 | CONFIRMED |
| 127 | banner ≡ the canon file | §R2.5 | CONFIRMED (canon carries R7, and contradicts itself on it) |
| 128 | banner regenerates from the cured draft | `cmp` identical | CONFIRMED |
| 129 | the window's log-entry `FLOOR` is honestly measured | §R2.5 — generated entry 257 words, `FLOOR_MEASURED` 257, `FLOOR` 251 | CONFIRMED |

## R2.4 Universals — all 50, against their populations

The cured banner carries **50** universal tokens (round 1: 42):
`no` 15 · `all` 7 · `every` 7 · `never` 5 · `none` 4 · `each` 3 · `only` 3 ·
`nothing` 3 · `exactly` 2 · `any` 1 · `always` 0.

Every one was tested. The new or changed ones, with their populations:

| universal | population | test | verdict |
|---|---|---|---|
| "**All** three are read in CI" | the three Tier 0 paths | 33/4/1 under both scans | holds |
| "which read **every** tracked text file" | 945 tracked files | union misses 0 | holds (jointly — §R2.2b) |
| "the rule that **no** hand opens them" | every hand bound by the canon | `NEVER_OPEN`, §2.2 | holds |
| "**never**-open set" | `sheets/`, the lanes | `session.py:115` | holds |
| "twelve **other** paths" | `SEALED` | 12, none of them Tier 0 | holds |
| "the canon's word **alone**" | every instrument | named in no guard; §R2.2c | holds |
| "the hand may **never** open his sheets" | the hand | §2.2 *"Never open the contents"* | holds |
| "an act **only** his hand can perform" | agents vs the founder | inference from *"at any depth, for any reason"* | holds (inference) |
| "an `age` key has **no** recovery" | age keys | property of the tool | holds |
| "**all** `description` fields" | the 5 long strings | lines 33/39/45/51/57 | holds |
| "**none** is credential-shaped" | strings ≥32 with no space or slash | that grep → 0 | holds |
| "**Exactly** three" | Actions repository secrets `door.yml` needs | 3 distinct names | holds |
| "**all** GitHub Actions repository secrets" | the three | all read via `secrets.` | holds |
| "**each** at its configured-check and at the one step" | the three names | each occurs exactly twice, one of each kind | holds |
| "until **all** three exist" | the workflow's steps | every step gated on `DOOR_CONFIGURED` | holds |
| "There is **no** fourth" | Actions secrets | no fourth name, none existing | holds |

The 34 carried-over universals were re-driven and all hold, except the two that
were untested in round 1 and remain so:

- **"with `every` command that produced `each` figure"** (two tokens) — all four
  inventories carry commands (17 / 27 / 123 / 17 inline command spans, plus 16
  fenced command lines), and `evidence/cloud/README.md` makes the same claim in
  its own words. Testing it against every figure in 146 KB is beyond one door;
  **untested**, as in round 1.
- **"`All` three were written by their doors to the paths they were dispatched
  with"** — `cmp`-identical to `build/identity/doors/` ×3, but no dispatch brief
  for these three is reachable under `build/`. **untested.**

**50 tokens = 47 hold · 0 fail · 3 untested.** No universal in the cured banner
is refuted. The refusal below is a mislabel, not a failed universal.

## R2.5 Consistency: banner ↔ land message ↔ `PY2` ↔ canon

| fact | banner | land message | `PY2` log entry | canon |
|---|---|---|---|---|
| Tier B count | "Exactly three … of which 0 exist today" | "exactly three GitHub Actions secrets, all set by his shell and none existing yet" | "may hold exactly three secrets, all GitHub Actions secrets set by his shell and none existing yet" | "Exactly three … None exists yet (`gh api …` → 0 on 2026-09-09)" |
| the three | App identifier, private key, model key | same | same | same, numbered, with all three env names |
| "no fourth" | yes | (absent) | (absent) | yes, and the Tier B-runtime paragraph's second copy cured too |
| Tier 0 members | `sheets/` 33 · lanes 4 · one letter-answers file | same | "the sealed material already tracked in plaintext" | same, as a table |
| `infra/secrets.tf` | "is not Tier 0 … 5 containers and no value" | "is not Tier 0: it declares 5 containers and no value" | (absent) | "is **not** Tier 0 … five containers and no value" |
| protection | "never-open set under §2.2 … not in the §22 sealed set" | "§2.2's never-open set and the canon's word" | (absent) | "`THE_HANDOFF.md` §2.2 never-open; `tools/session.py`'s `NEVER_OPEN`" |
| the scans | "the two whole-tree **person-data** scans" | "the two whole-tree **person-data** scans" | (absent) | table: "**person-data** scans"; ground 1: "the two whole-tree scans" |
| carried | 3 reports, rounds/verdicts | same | same | (n/a) |
| README cure | 163 → 228 today, 156 moved-set | same | "typed live-tree count is replaced by the derivation its own preamble preaches" | (n/a) |

**No contradiction between the four on any cured ground.** They agree everywhere,
including on the one thing that is wrong (§R2.7), which is in three of the four.
The single internal inconsistency is **inside the canon file**: its Tier 0 table
says *"the two whole-tree person-data scans"* while its own founder-ground
paragraph, three paragraphs later, says *"`sheets/` is read in CI by the two
whole-tree scans"*. The correct phrasing is already in the file.

**The window's `FLOOR`, driven.** `build/free-tree-window-vault.sh` carries
`# FLOOR_MEASURED: 257 words … minus six` and `FLOOR = 251`. I evaluated the
`PY2` entry template with a stamp and sha substituted, sliced it exactly as the
read-back does (`.split("\n## ")[-1]`), and counted: **257 words** — the comment's
number exactly, and `257 ≥ 251`, so the guard passes on a well-formed entry with
six words of headroom. The entry also has zero adjacent duplicate words, which is
the other thing the read-back refuses. The banner itself: 891 words, **0**
duplication-splice tokens.

One wording note, not a refusal: the canon says the three are *"all set by the
founder's own shell"* and then *"None exists yet"*. Read as a rule about how they
are set — which the next clause makes explicit — it is coherent; the banner's
*"to be set by"* is the tighter form and the land message and `PY2` use the
canon's.

## R2.6 The four inventories, against the cured canon

The coordinator asked whether any refuted phrase survives in the makers'
inventories that land beside the canon. Driven over all four:

```
grep -rn 'five test\|five files\|read by five'  evidence/cloud/   → no match (exit 1)
grep -rn 'two strings\|32 characters\|32 or more' evidence/cloud/ → no match (exit 1)
grep -rn 'test_corpus' evidence/cloud/                            → no match
```

And `VAULT-inventory.md`'s never-open table cites the rule for `sheets/` as
*"founder brief; `crucible/BOOK_VI_THE_BOUNDARIES.md` §hold-close"* — it never
calls `sheets/` §22-sealed. Its §5.1 lists the §22 seal's five `EXECUTABLE`
blocks and `sheets/` is not among them.

**None of the three refuted phrases survives in any inventory, and none of the
four contradicts the canon that lands beside it.** The one place the inventories
speak to Tier 0 is `VAULT-inventory.md` §1.3, which flagged two ambiguous paths
and asked for a ruling; the canon supplies the ruling for one of them. See §R2.8
for the other.

## R2.7 What is refused

One ground. Everything else in the banner is confirmed or carried as an honest
COULD NOT VERIFY.

### R7 — "the two whole-tree **person-data** scans"

**The sentence.** *"All three are read in CI by the two whole-tree person-data
scans, `packages/spine/tests/test_fictional_register.py` and `test_corpus.py`,
which read every tracked text file."*

**Ground: REFUTED by the tree.** `test_corpus.py` is not a person-data scan, and
its whole-tree walk is not a person-data walk. The walk at `test_corpus.py:2932`
lives in a test named

> `def test_the_STALE_REFUSAL_IS_GONE_FROM_THE_WHOLE_TREE(self):`

whose subject is two retired claim strings — `stale = ("[retired claim string 1 — REDACTED in this landed copy: the repository's whole-tree guard forbids it in every file but its own declaring test; the door's original is unchanged in the campaign directory]",
"[retired claim string 2 — REDACTED likewise]")` — and whose docstring says *"So the check is over
the TREE, not over the file that was fixed."* It is a stale-claim guard. It
matches no person-data pattern, imports nothing from `packages/spine/pii.py`, and
is not in the `pii-lint` gate row: `evals/run_evals.py:145` is
`("pii-lint", "python3 -m unittest packages.spine.tests.test_fictional_register
packages.spine.tests.test_pii")` — `test_fictional_register` and `test_pii`, and
`test_corpus` is neither.

So the label is true of one of the two named files and false of the other, in a
sentence that applies it to both. The permanent record would say the repository
has two whole-tree person-data scans; it has one, and a second whole-tree scan
that exists for an unrelated reason and happens to read the same files.

**Why it is refused rather than noted.** The load-bearing claim — that CI reads
all three Tier 0 paths — is true and I confirmed it. But the brief's ground is
"any claim REFUTED by the tree", with no severity threshold, and this is the same
species I refused in round 1 as R1: a descriptor that names a mechanism the file
does not have. It also lands in three places (banner, land message, canon table)
and would be quoted back later as a fact about the test suite.

**The narrowest cure is one word, and the canon already demonstrates it.** Delete
`person-data`:

> All three are read in CI by the two whole-tree scans,
> `packages/spine/tests/test_fictional_register.py` and `test_corpus.py`, which
> read every tracked text file.

That is verbatim the phrasing the canon file's own founder-ground paragraph uses
(*"`sheets/` is read in CI by the two whole-tree scans"*), so the cure makes the
canon self-consistent as well. If the coordinator wants to keep the reason each
scan exists, the accurate form is *"the person-data scan and the stale-claim
guard, which between them read every tracked text file"*.

**Three sites:** `build/banner-vault-draft.md`, `build/land-msg-vault-draft.txt`,
and `build/vault/pkg/exchange/VAULT_TIERS_2026-09-09.md`'s Tier 0 table. The
`PY2` template does not carry the phrase.

## R2.8 Recorded, not refused

- **The founder's acceptance (claims 3, 51, 52) — COULD NOT VERIFY, unchanged.**
  The record is still two documents in the coordinating hand:
  `build/vault/TIER0-RISK-ACCEPTANCE.md` (now opening with a SUPERSEDED note
  naming the four refuted claims, body kept as the record of what was put to him)
  and the canon file. `git grep 'four-phase' main` → **0 hits** at this tip. I am
  forbidden the vault, so a decision record there is outside my reach.
  `3_Engineering.md:515`'s bar — *"no sentence attributed to the founder may
  appear in code, tests, or constitutional text unless it resolves to a committed
  record"* — is still not met on `main`. Not a refusal ground, per the brief.
- **`exchange/sealed-lane/` is still unruled.** `VAULT-inventory.md` §1.3 flags
  **two** ambiguous paths and says *"If both flags are upheld, the tracked
  never-open set is 44 files, not 37."* The canon rules on one (the letter-answers
  file, now Tier 0). The other — `exchange/sealed-lane/`, **6 tracked files**
  carrying the same four filenames as `exchange/founder-lane/` plus
  `MANIFEST.sha256` and `ORIENTATION.md` — is named in no tier, and `NEVER_OPEN`
  covers `/exchange/founder-lane/` but not `/exchange/sealed-lane/`. The banner
  claims nothing about it, so this is not a refusal; but the landing puts an
  inventory that asks a two-part question beside a canon that answers half of it,
  and the unanswered half is a lane that mirrors the founder's file for file.
- **`gate.tf`'s actor (claim 87)**, unchanged from round 1: the banner says "the
  founder deletes"; the file says *"the landing hand DELETES this validation
  block"*, opening only after *"he has spoken the go word"*. Substance identical.
- **`deploy-gate-a.yml` does contain `aws-actions/configure-aws-credentials@v4`**
  (`:67`, `:112`), gated on `vars.GATE_A_OIDC_ROLE_ARN != ''` with **0 variables**
  set and `workflow_dispatch` only. "Granted" holds; a grepping reader should not
  be surprised.
- **`TIER0-RISK-ACCEPTANCE.md` still does not land**, though its body says *"It
  lands so the decision is a record and not a recollection."* Its SUPERSEDED note
  is the right handling of a superseded measurement; whether the file belongs in
  the package is the coordinator's call, not a banner claim.

## R2.9 Compliance

- Nothing under `sheets/`, `exchange/founder-lane/`, the letter lane, `DOSSIER`,
  `crucible/ANSWERS*`, any `.env`, or `~/Work/Libration Docs` was opened this
  round. The two scan replications enumerate **paths only** and never call
  `read_text`/`read_bytes`; every Tier 0 count is `git ls-tree` or `find -print`.
  I issued no repository-wide `git grep` that could match inside `sheets/` this
  round — the round-1 incidental match on `sheets/DEPLOY_RUNBOOK.md` was not
  repeated, and nothing from it is reproduced here.
- No secret, key, token or person-data value is printed. `infra/secrets.tf` is
  reported by count, line number, length and character class only; I additionally
  verified that none of its five long strings appears in any of the 13 landing
  artifacts.
- The platform repository stayed read-only: `git status --porcelain` → 0 lines,
  tip unchanged at `dac8ebf` before and after. No clone was needed.
- No spine database suite was run; no package was imported, so `SPINE_TEST_WORKER`
  was never needed.
- **Correction to round 1's compliance note.** I first wrote that `find … -name
  __pycache__` returned none; it returns **four**, and I corrected that line in
  round 1 rather than leaving it. Re-checked this round: still four, all with
  mtimes of 2026-09-05, 2026-09-06 or 15:58 on 2026-09-09, every one before this
  door's first write at 16:27. **I created none in either round.** The fill script
  was again copied to `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/` and run
  there; `build/banner-vault.txt` still hashes `3f245ccd…5f33c` and
  `build/land-msg-vault.txt` still hashes `711b4f9a…40627` after all my work.
- This report is the only file I have written inside the campaign tree, in either
  round.

## R2.10 The verdict

Six grounds were raised in round 1; **all six are cured**, at their sources, in
every artifact that carried them, and none of the three refuted phrases survives
anywhere — including in the four makers' inventories that land beside the canon.
Of 129 claims re-driven this round, **122 are CONFIRMED**, **6 are COULD NOT
VERIFY** with the hedge stated (claims 3, 18, 34, 51, 52 and 106 — the founder's
acceptance and its four-phase order, the inventories' every-command universal,
the three grounds, and the doors' dispatch paths), and **1 is REFUTED**: a one-word descriptor introduced by
the cure itself, calling `test_corpus.py` a person-data scan when its whole-tree
walk is `test_the_STALE_REFUSAL_IS_GONE_FROM_THE_WHOLE_TREE`. It is wrong in the
banner, in the land message, and in the canon table — and right in the canon's
own next paragraph, which is where the cure is.

**ROUND 2 VERDICT — BANNER REFUSED** *(superseded by ROUND 3 below; recorded, not withdrawn)*

---

# ROUND 3

**Same door, same model and effort:** Claude Opus 5 (`claude-opus-5[1m]`),
maximum reasoning effort. **Driven 2026-09-09**, after the coordinator cured R7
and answered the sealed-lane advisory in the canon. **Read-only** on the platform
repository; nothing edited but this file.

**The whole banner was driven again**, not the changed sentences only. Every
count re-measured from the tree at this tip, every quoted comment re-read, every
GitHub fact re-queried, both scans' reach re-replicated from scratch.

## R3.0 The object

```
$ shasum -a 256 build/banner-vault.txt
93fb6736b8327117f8c7151b368e7a1a54918f4e82e3fd91d6a037cf43036e50  build/banner-vault.txt
$ wc -c build/banner-vault.txt
    5833 build/banner-vault.txt
```

- **sha256:** `93fb6736b8327117f8c7151b368e7a1a54918f4e82e3fd91d6a037cf43036e50`
- **bytes:** `5833` · **words:** 936 · duplication-splice tokens: **0**
- `build/land-msg-vault.txt` — `25c363a1f85915356c96aea4fe1d46655b6502df4263a28bc9b4395ffdf8b242`, 2,667 B
- `build/vault/pkg/exchange/VAULT_TIERS_2026-09-09.md` — `35cd95ec3bfe3b1bf29e4ca88331aa3c45e128947531641ceea82709a28dffda`
- **Repository:** `main` still `dac8ebffa53b77f8cecb8eda3e356a31ef1e9f2f`;
  `git status --porcelain` → 0 lines, before and after my work.
- **Package:** still 10 files; only the canon changed.

**Provenance re-driven.** Fill script copied to scratch with `OUT`/`MSG_OUT`
redirected, run `--write`:

```
sha256(r3-banner.txt) = 93fb6736…36e50   cmp vs build/banner-vault.txt   → identical
sha256(r3-msg.txt)    = 25c363a1…8b242   cmp vs build/land-msg-vault.txt → identical
```

The script gained one marker; I drove its derivation myself rather than trusting
the label:

| marker | script | my command | mine |
|---|---|---|---|
| `SEALEDLANE` | 6 | `git ls-tree -r --name-only main exchange/sealed-lane/ \| wc -l` | **6** |

Its diff against round 2's copy is two lines — `_tier0` gains the key and one
`note(...)`. Every other marker re-derived unchanged (§R3.3).

## R3.1 R7 and the sealed-lane advisory, driven at their sources

**R7 — "person-data" — CURED.** `grep -c 'person-data'` → **0** in
`build/banner-vault.txt`, **0** in `build/land-msg-vault.txt`, **0** in the canon.
The sentence now reads *"All are read in CI by the two whole-tree scans,
`packages/spine/tests/test_fictional_register.py` and `test_corpus.py`, which
read every tracked text file"* — the phrasing the canon's own founder-ground
paragraph already used, so the canon is now self-consistent on it. The word
appears nowhere in the four inventories either (it never did).

**The sealed-lane advisory — ANSWERED.** The canon's Tier 0 table has a fourth
row and a paragraph of its own; the banner and land message name the lane with
the derived count and the same hedge. Every claim in that row and that sentence,
driven:

| claim | how driven | verdict |
|---|---|---|
| `exchange/sealed-lane/` — **6 files** | `git ls-tree -r --name-only main exchange/sealed-lane/ \| wc -l` → 6 (listing only; nothing opened) | CONFIRMED |
| "the same four names as the founder's lane" | `comm -3` over the two lanes' **basenames**: the founder's lane's four — `DIRECTED_DRAFTS.md`, `DIRECTED_FLOORS.md`, `EXAM1_INDEPENDENT.md`, `EXAM2_HORIZON.md` — appear in both, with **no** name unique to the founder's lane | CONFIRMED |
| "plus a manifest and an orientation" | the `comm` right column is exactly `MANIFEST.sha256` and `ORIENTATION.md` | CONFIRMED |
| "flagged by the vault inventory" | `VAULT-inventory.md` §1.3, verbatim: *"**`exchange/sealed-lane/` — 6 tracked files.** It carries the **same four filenames** as `exchange/founder-lane/` … plus `MANIFEST.sha256` and `ORIENTATION.md`. … Treated as forbidden. **Needs a ruling.**"* — the canon's attribution is exact, down to the count and the two extra names | CONFIRMED |
| "and ruled on by nothing" | §R3.2 — swept; no instrument rules on its openability | CONFIRMED |
| "not in `NEVER_OPEN`" (canon) | `tools/session.py:115` — `NEVER_OPEN = ("/sheets/", "/exchange/founder-lane/", "/crucible/ANSWERS")`; `git grep 'sealed-lane' main -- tools/` → no match | CONFIRMED |
| "read in CI by the two whole-tree scans" | replicated, paths only: `test_corpus` **6 of 6**, `test_fictional_register` **5 of 6** (it skips the `.sha256` suffix). Both scans read the lane; see the file-level note below | CONFIRMED |
| "pending the founder's ruling on whether it is his in the §2.2 sense" | `THE_HANDOFF.md` §2.2 lists `sheets/` and `exchange/founder-lane/` and **not** the sealed lane; the hedge is exactly right | CONFIRMED |

**The file-level split, stated because "the two scans" could be read
distributively.** The banner's subject is the four Tier 0 **paths**, and both
scans read every one of them. At *file* granularity one file differs:
`exchange/sealed-lane/MANIFEST.sha256` is read by `test_corpus` only, because
`test_fictional_register`'s `_SKIP_SUFFIX = (".pyc", ".sha256")` excludes it.
That file is still read in CI, by the other scan — which is why the joint clause
"read every tracked text file" survives it (§R3.4).

## R3.2 "ruled on by nothing" — the sweep, and the counter-signals

I did not take this on the coordinator's word. `git grep -l 'sealed-lane' main`
returns **25 tracked files**; I read every category:

- **No guard, gate or program rules on it.** `git grep -n 'sealed-lane' main --
  tools/ evals/ packages/ .github/ crucible/boot.sh`-class instruments produce no
  rule about opening. `NEVER_OPEN` names `/exchange/founder-lane/` and not the
  sealed lane; `SEALED`'s twelve paths include neither.
- **`AGENTS.md:216` and `CLAUDE.md:213`** name it as **provenance**, not as a
  rule: *"The standing mandate … executed 2026-07-28 in two lanes and is ANSWERED
  IN FULL: the sealed lane (`exchange/sealed-lane/`, D-054/D-055) · the founder's
  own lane (`exchange/founder-lane/`, D-056/D-057)"*. Both lanes, one clause,
  no openability rule for either.
- **`DECISIONS.md` D-054/D-055** created the lane and record what came back —
  *"MANIFEST.sha256 re-verified 9/9 OK before any report was read"*, *"the sealed
  lane never saw the vault"*. Nothing about who may open it afterwards.
- **Two counter-signals, named because a door should name them, and both
  symmetric.** `crucible/BOOK_0_MANIFEST.md` §2.3 **binds** three sealed-lane
  files into the crucible — and, in the same table, three **founder-lane** files
  (`exchange/founder-lane/DIRECTED_FLOORS.md`, `EXAM1_INDEPENDENT.md`,
  `EXAM2_HORIZON.md`). `crucible/BOOK_IV_THE_FORKS.md:2306-2307` cites
  `exchange/sealed-lane/DIRECTED_FLOORS.md:31` **and**
  `exchange/founder-lane/DIRECTED_FLOORS.md:26` in one sentence. Neither is a
  ruling on openability, and neither distinguishes the two lanes — so if anything
  they support the canon's provisional treatment (treat the sealed lane as the
  founder's lane is treated) rather than cutting against it.

**"Ruled on by nothing" holds** on the reading that carries the sentence: no
instrument in the repository says whether a hand may open `exchange/sealed-lane/`.
The canon supplies a provisional answer and says it is provisional.

## R3.3 The whole banner, re-enumerated

135 checkable assertions, in banner order. Every one driven this round.

| # | claim | driven with | verdict |
|---|---|---|---|
| 1 | head dated 2026-09-09 | landing date; tip 2026-09-09 | CONFIRMED |
| 2 | "THE VAULT, TIERED AS MEASURED" | canon + four inventories | CONFIRMED |
| 3 | "TIER 0 ACCEPTED BY THE FOUNDER'S WORD" | §R3.6 | COULD NOT VERIFY |
| 4 | "AGENTS MAY HOLD THREE ACTIONS SECRETS" | §R3.3 rows 71-82 | CONFIRMED |
| 5 | "NO KEY TO THE RUNTIME VAULT" | 0 secrets, 0 variables, no role assumable | CONFIRMED |
| 6 | "GATE A UNTOUCHED" | 0 package paths under `infra/` or `.github/` | CONFIRMED |
| 7 | "9 files are added" | each of the 9 `git cat-file -e main:<p>` → absent | CONFIRMED |
| 8 | `exchange/VAULT_TIERS_2026-09-09.md` | pkg listing | CONFIRMED |
| 9 | "4 inventories and their README under `evidence/cloud/`" | 4 + README | CONFIRMED |
| 10 | "3 door reports under `evidence/doors/`" | pkg listing | CONFIRMED |
| 11 | the three names | listing matches | CONFIRMED |
| 12 | "1 tracked file is rewritten (`evidence/README.md`)" | the only pkg path present on main | CONFIRMED |
| 13 | "`session/HANDOFF_LOG.md` gains an entry" | window `PY2` | CONFIRMED |
| 14 | "`evidence/doors/README.md` is re-derived" | window `PYDOORS` | CONFIRMED |
| 15 | "because it counts its own contents" | README on main: *"of the 34 files"* | CONFIRMED |
| 16 | "this banner is appended" | window writes it under `## Now` | CONFIRMED |
| 17 | "**13 paths in all**" | 10 pkg + 3 | CONFIRMED |
| 18 | "phase 3 of the founder's four-phase order of 2026-09-08" | `git grep 'four-phase' main` → 0 | COULD NOT VERIFY |
| 19 | "every executable path … was swept" | re-run over the eleven roots | CONFIRMED |
| 20 | "found none" | 8 mentions, 0 reads | CONFIRMED |
| 21 | "the one instrument … `evals/check_record.py`" | only executable classifying vault cites | CONFIRMED |
| 22 | "never walks it and says so in its own comment" | `check_record.py:189-190` re-read | CONFIRMED |
| 23 | "the §22 seal travels inside the enforcement root" | `CANON_SECTION22_SHA256`, a tracked gate row | CONFIRMED |
| 24 | "*because CI has no vault*" | `check_pins.py:74-75` re-read verbatim | CONFIRMED |
| 25 | "the clone" | `actions/checkout` only source step | CONFIRMED |
| 26 | "a Docker daemon" | `db_util.py:60`; 94 `start_db()` sites | CONFIRMED |
| 27 | "its own `SPINE_TEST_WORKER` id" | `db_util.py:24-27`; `statespec_shards.py:351` | CONFIRMED |
| 28 | "Python 3.12" | `ai-code-gates.yml:53` | CONFIRMED |
| 29 | "Node 22" | `ai-code-gates.yml:115` | CONFIRMED |
| 30 | "**zero secrets**" | `grep -c 'secrets\.'` on the workflow → **0** | CONFIRMED |
| 31 | "To **land**: GitHub write auth" | `scripts/land.sh` push/PR/merge | CONFIRMED |
| 32 | "one provider key" | `VAULT-inventory.md` §4.3 | CONFIRMED |
| 33 | "four inventories land under `evidence/cloud/`" | pkg listing | CONFIRMED |
| 34 | "with every command that produced each figure" | all four carry commands; untested over every figure | COULD NOT VERIFY |
| 35 | "under ruling 3" | `evidence/README.md:8` | CONFIRMED |
| 36 | "`sheets/` (33 files)" | `git ls-tree` → 33 | CONFIRMED |
| 37 | "`exchange/founder-lane/` (4 files)" | `git ls-tree` → 4 | CONFIRMED |
| 38 | "one letter-answers file" | `git ls-tree \| grep -c` → 1 | CONFIRMED |
| 39 | "`exchange/sealed-lane/` (6 files" | `git ls-tree` → 6 | CONFIRMED |
| 40 | "the same four names as the founder's lane" | `comm -3` on basenames — no name unique to the founder's lane | CONFIRMED |
| 41 | "plus a manifest and an orientation" | `MANIFEST.sha256`, `ORIENTATION.md` | CONFIRMED |
| 42 | "flagged by the vault inventory" | `VAULT-inventory.md` §1.3, quoted §R3.1 | CONFIRMED |
| 43 | "and ruled on by nothing)" | §R3.2 — 25 files sweep; no openability rule | CONFIRMED |
| 44 | "ship with every clone" | all four paths tracked at `dac8ebf` | CONFIRMED |
| 45 | "including every throwaway clone a door makes" | a clone carries tracked paths | CONFIRMED |
| 46 | "**All** are read in CI" | 33 / 4 / 1 / 6 by `test_corpus`; 33 / 4 / 1 / 5 by the register | CONFIRMED |
| 47 | "by the two whole-tree scans" | R7's cure; `test_corpus` is not called a person-data scan | CONFIRMED |
| 48 | named `test_fictional_register.py` and `test_corpus.py` | the only two spine tests with a root-wide walk; exhaustive in CI | CONFIRMED |
| 49 | "which read every tracked text file" | union misses **0** of 945 tracked files | CONFIRMED |
| 50 | "a covenant on the hand, not a property of the bytes" | `NEVER_OPEN`; no encryption, no ignore rule | CONFIRMED |
| 51 | "`sheets/` and the founder's lane are in … never-open set" | `session.py:115`, both named; singular is now correct | CONFIRMED |
| 52 | "under `THE_HANDOFF.md` §2.2" | `:500` *"His, in a stronger sense — do not even read"* | CONFIRMED |
| 53 | "not in the §22 sealed set" | none of the twelve is a Tier 0 path | CONFIRMED |
| 54 | "which is twelve other paths" | `SEALED` has 12, all other | CONFIRMED |
| 55 | "the letter-answers file and the sealed lane are covered by the canon's word alone" | neither is named in any guard | CONFIRMED |
| 56 | "pending the founder's ruling on whether it is his in the §2.2 sense" | §2.2 does not name it | CONFIRMED |
| 57 | "**The founder accepted this as-is on 2026-09-08**" | §R3.6 | COULD NOT VERIFY |
| 58 | "on three grounds the hand put to him" | `TIER0-RISK-ACCEPTANCE.md` | COULD NOT VERIFY |
| 59 | ground 1: key in the CI runner that scans it | both scans run under `pii-lint` / the shard runner | CONFIRMED |
| 60 | ground 2a: "the hand may never open his sheets" | §2.2; `session.py:114` | CONFIRMED |
| 61 | ground 2b: "an act only his hand can perform" | inference from *"at any depth, for any reason"* | CONFIRMED (inference) |
| 62 | ground 3: "an `age` key has no recovery" | property of the tool | CONFIRMED |
| 63 | "The risk and what reopens it are written in the canon file" | canon's two named paragraphs | CONFIRMED |
| 64 | "`infra/secrets.tf` is not Tier 0" | consistent across all three artifacts | CONFIRMED |
| 65 | "it declares 5 containers" | 5 resource blocks; 5 in `spine_env_secrets` | CONFIRMED |
| 66 | "and no value" | 0 `aws_secretsmanager_secret_version` blocks | CONFIRMED |
| 67 | "its 5 strings of 32 characters or more" | 5 matches on 5 lines | CONFIRMED |
| 68 | "are all `description` fields" | lines 33/39/45/51/57, each `description =` | CONFIRMED |
| 69 | "counted and not printed" | none of the five appears in any of the 13 artifacts | CONFIRMED |
| 70 | "none is credential-shaped (grep → 0)" | that exact grep → 0 | CONFIRMED |
| 71 | "Exactly three" | 3 distinct `secrets.` names in `door.yml` | CONFIRMED |
| 72 | "all GitHub Actions repository secrets" | all three read via the `secrets` context | CONFIRMED |
| 73 | "to be set by the founder's own shell" | `RUNBOOK.md`, three `gh secret set` | CONFIRMED |
| 74 | "of which 0 exist today" | live `gh api` → 0 (variables 0, org 0, envs 0) | CONFIRMED |
| 75 | "the App's identifier (`DOOR_APP_ID`)" | `door.yml:61`, `:131` | CONFIRMED |
| 76 | "the door identity's private key" | `:61`, `:132` | CONFIRMED |
| 77 | "and a model key" | `:61`, `:104` | CONFIRMED |
| 78 | "the 3 distinct names `door.yml` reads" | `sort -u` → 3 | CONFIRMED |
| 79 | "each at its configured-check" | each name at `:61` | CONFIRMED |
| 80 | "and at the one step that uses it" | each name at exactly one step | CONFIRMED |
| 81 | "the workflow staying silent until all three exist" | every step gated on `DOOR_CONFIGURED`; `:59` | CONFIRMED |
| 82 | "There is no fourth." | no fourth name; none exists | CONFIRMED |
| 83 | "**No OIDC role … granted to any agent**" | `vars.GATE_A_OIDC_ROLE_ARN` unset (0 variables) | CONFIRMED |
| 84 | "no cloud credential" | 0 secrets of any kind | CONFIRMED |
| 85 | "no Secrets Manager read" | the three reading roles are AWS service roles, unassumable today | CONFIRMED |
| 86 | "5 secret containers in `infra/secrets.tf`" | 5 | CONFIRMED |
| 87 | "read by App Runner's and Fargate's roles" | `iam.tf:170`, `:213` | CONFIRMED |
| 88 | "for the DSN alone, by the deploy role" | `iam.tf:105-107` `sid = "MigrateReadsTheDsn"` | CONFIRMED |
| 89 | "OIDC → `aws_iam_role.deploy` → Secrets Manager" | `iam.tf:14`, `:28-48`, `:57` | CONFIRMED |
| 90 | "trusting only this repository's `main`" | `:48`, default `librationhq/platform` | CONFIRMED |
| 91 | "**applied by nothing**" | `gate.tf` refuses plan and apply; no CI applies | CONFIRMED |
| 92 | "fails every `apply` on every machine" | `condition = var.gate_a_go != var.gate_a_go`, no default | CONFIRMED |
| 93 | "until the founder deletes its validation block in the §IV-A act itself" | `gate.tf` header; file says "the landing hand", after his go word | CONFIRMED (hedge) |
| 94 | "That is Gate A, it is his go word" | `deploy-gate-a.yml:51`; `gate.tf` error_message | CONFIRMED |
| 95 | "this landing does not touch it" | 0 package paths under `infra/` | CONFIRMED |
| 96 | "An earlier plan … a federated role" | `TIER0-RISK-ACCEPTANCE.md`: *"That is phase 3's build"* | CONFIRMED |
| 97 | "the measurement is why the plan was wrong" | canon states the same | CONFIRMED |
| 98 | "the one class of thing … *must never receive*" | `VAULT-inventory.md` §7.2 item 3 | CONFIRMED |
| 99 | "could not carry the report of the banner door that cleared it" | `records-door-140.md` §4.7.3 | CONFIRMED |
| 100 | "a landing cannot carry the report of the door that clears it" | structural | CONFIRMED |
| 101 | "`banner-door-door-identity.md` lands here" | pkg listing | CONFIRMED |
| 102 | "three rounds ending SAFE" | ROUND 1 verdict + `# ROUND 2` + `# ROUND 3`; `tail -1` → `BANNER SAFE` | CONFIRMED |
| 103 | "`records-door-139.md` lands too" | pkg listing | CONFIRMED |
| 104 | "it refused the door landing's first pull request" | `tail -1` → `RECORDS REFUSED` | CONFIRMED |
| 105 | "which closed unmerged" | `gh pr view 139` → CLOSED, `mergedAt: null` | CONFIRMED |
| 106 | "ruling 3 says all of it lands" | ruling 3, quoted in `evidence/README.md` | CONFIRMED |
| 107 | "`records-door-140.md` … cleared the re-land, #140" | `gh pr view 140` → MERGED | CONFIRMED |
| 108 | "six checks passed" | §4.7.1–§4.7.6 | CONFIRMED |
| 109 | "seven advisories" | A-1 … A-7, `sort -u \| wc -l` → 7 | CONFIRMED |
| 110 | "none blocking" | *"None of them blocks"* | CONFIRMED |
| 111 | "RECORDS SAFE" | `tail -1` | CONFIRMED |
| 112 | "All three were written by their doors to the paths they were dispatched with" | `cmp` ×3 identical; no dispatch brief reachable | COULD NOT VERIFY |
| 113 | README said *must return 163* | the removed line | CONFIRMED |
| 114 | "the tree holds 228 today" | `find evidence -type f` → 228 | CONFIRMED |
| 115 | "the README's own preamble already says…" | unchanged preamble | CONFIRMED |
| 116 | "(`wc -l < manifest.tsv` → 156)" | → 156 | CONFIRMED |
| 117 | "offers no number for the live tree" | the added sentence says so; its figure is pinned to `00864bf` | CONFIRMED |
| 118 | "names the two directories later landings added" | `makers/`, `cloud/` | CONFIRMED |
| 119 | "since it says each directory carries its own README" | unchanged sentence | CONFIRMED |
| 120 | "and `cloud/` now does" | `evidence/cloud/README.md` in the package | CONFIRMED |
| 121 | staged README: "has grown with every landing since" | 163 → 223 → 227 → 228, the only three landings after `574902c` | CONFIRMED |
| 122 | "No §22-sealed path." | none of the twelve in the package | CONFIRMED |
| 123 | "No `infra/` file." | 0 | CONFIRMED |
| 124 | "No `aws_secretsmanager_secret_version`" | 0 resource blocks | CONFIRMED |
| 125 | "the README's own rule that none may ever be added stands" | `infra/README.md:131`; `secrets.tf:12` | CONFIRMED |
| 126 | "No manifest row" | `manifest.tsv` not in the package | CONFIRMED |
| 127 | "`manifest.tsv` pins the moved set" | 156 rows | CONFIRMED |
| 128 | "enforced by nothing, exactly as the README says" | 0 references in `evals/ packages/ scripts/ .github/ tools/` | CONFIRMED |
| 129 | "Nothing under `sheets/` or the founder's lanes is opened, quoted, or reproduced" | 0 package paths under any of the four; every mention is a path or filename | CONFIRMED |
| 130 | "the vault is cited by path only" | directory-name citations only, in 2 package files | CONFIRMED |
| 131 | banner ≡ `land-msg-vault.txt` | §R3.5 | CONFIRMED |
| 132 | banner ≡ the window's `PY2` entry | §R3.5 | CONFIRMED |
| 133 | banner ≡ the canon file | §R3.5 | CONFIRMED |
| 134 | banner regenerates from the cured draft | `cmp` identical | CONFIRMED |
| 135 | the window's log-entry `FLOOR` is honestly measured | generated entry **257** words; `FLOOR_MEASURED` 257; `FLOOR` 251 | CONFIRMED |

**No sentence elsewhere in the banner still counts Tier 0 as three paths.** Every
occurrence of "three" in the object is one of: *"three grounds"*, *"Exactly
three"* (Actions secrets), *"until all three exist"* (the same secrets), *"three
rounds ending SAFE"* (the carried banner door), *"All three were written by their
doors"* (the three carried reports). The Tier 0 sentence is the only place with a
membership count, and it reads *"All are read in CI"*.

## R3.4 Universals — all 51

`no` 15 · `all` 7 · `every` 7 · `never` 5 · `none` 4 · `nothing` 4 · `each` 3 ·
`only` 3 · `exactly` 2 · `any` 1 · `always` 0. One more than round 2: the new
`nothing` in *"ruled on by nothing"*.

The new and changed ones, against their populations:

| universal | population | test | verdict |
|---|---|---|---|
| "ruled on by **nothing**" | every instrument in the repository | 25 tracked files name the lane; none rules on openability (§R3.2) | holds |
| "**All** are read in CI" | the four Tier 0 paths | both scans read all four | holds |
| "which read **every** tracked text file" | 945 tracked files | union misses 0; three files are single-scan, each read by the other | holds (jointly) |
| "the canon's word **alone**" | every instrument | letter-answers and sealed lane named in no guard | holds |
| "`sheets/` and the founder's lane … **never**-open set" | `NEVER_OPEN` | both named; the sealed lane correctly excluded | holds |

The 46 carried-over universals were re-driven and all hold, except the same three
tokens untested since round 1: *"with **every** command that produced **each**
figure"* (two tokens — all four inventories carry commands, 17/27/123/17 inline
spans plus 16 fenced lines, but the claim is not testable over every figure in
146 KB by one door) and *"**All** three were written by their doors to the paths
they were dispatched with"* (one token — `cmp`-identical ×3, but no dispatch brief
for these three is reachable).

**51 tokens = 48 hold · 0 fail · 3 untested.** No universal in the banner is
refuted.

## R3.5 Consistency: banner ↔ land message ↔ `PY2` ↔ canon

| fact | banner | land message | canon | `PY2` |
|---|---|---|---|---|
| Tier 0 membership | **four** paths | **four** paths | **four** rows | "the sealed material already tracked in plaintext" |
| `sheets/` | 33 | 33 | 33 | — |
| `exchange/founder-lane/` | 4 | 4 | 4 | — |
| letter-answers | one file | one letter-answers file | the full path, 1 | — |
| `exchange/sealed-lane/` | 6, "flagged by the vault inventory and ruled on by nothing" | 6, "flagged by the inventory and ruled on by nothing" | 6, "this canon's word alone, pending the founder's ruling" | — |
| the scans | "the two whole-tree scans" | "the two whole-tree scans" | "the two whole-tree scans" (table and ground alike) | — |
| protection | §2.2 never-open + the canon's word | "§2.2's never-open set and the canon's word" | per-row, same split | — |
| `infra/secrets.tf` | not Tier 0, 5 containers, no value | same | same | — |
| Tier B | three, 0 exist today, no fourth | three, none existing yet | three, numbered, "None exists yet" | "exactly three … none existing yet" |
| carried | 3 reports, same rounds/verdicts | same | — | same |

**No contradiction anywhere.** The three artifacts that carry Tier 0 membership
all carry four paths with the same counts and the same hedge; `PY2` carries no
membership count, so it cannot disagree with one.

**Is `PY2`'s "the sealed material already tracked in plaintext" contradicted?**
No. It carries no count, and all four Tier 0 paths are tracked plaintext — the
description fits the enlarged set as well as the smaller one. One wording note,
recorded and not refused: in this campaign "the sealed set" is a term of art for
the twelve §22 paths (`THE_HANDOFF.md` §2.1), and Tier 0 contains none of them,
so "the sealed material" in a log entry is looser than the banner's careful *"not
in the §22 sealed set"*. It is not false — `sheets/` and the lanes are sealed in
the never-open sense, and one of the four is literally the sealed lane — and the
banner beside it disambiguates. If the coordinator wants the log entry as tight
as the banner, "the never-open material" is the one-word change. Advisory only.

**The window is unchanged and still honest.** `PY2`'s heredoc hashes
`3a5320f5417e1726a1a66f7e40b2ce5a741013a33aac812fb49d71b1a4de6f0f`; I evaluated
its entry template, sliced it as the read-back does (`.split("\n## ")[-1]`) and
counted **257 words** against `FLOOR_MEASURED: 257` and `FLOOR = 251` — passes
with six words of headroom, zero adjacent duplicate words. The banner itself: 936
words, **0** duplication-splice tokens, so the window's own two read-back guards
pass on this object.

## R3.6 Recorded, not refused

- **The founder's acceptance (claims 3, 57, 58) — COULD NOT VERIFY, unchanged
  across three rounds.** The record is two documents in the coordinating hand:
  `build/vault/TIER0-RISK-ACCEPTANCE.md` (superseded-note added) and the canon.
  `git grep 'four-phase' main` → **0 hits** at this tip. The vault is closed to
  me. `3_Engineering.md:515`'s bar is still not met on `main`. Per the brief this
  is not a refusal ground; it is stated plainly here so the record carries it.
- **The sealed lane is now asserted into Tier 0 on the canon's own word**, ahead
  of the founder's ruling, and the canon says so. That is the right shape — a
  provisional classification that names itself provisional and names the file
  that asked the question. The banner and land message carry the same hedge. The
  founder has been paged; nothing here waits on me.
- **`exchange/sealed-lane/MANIFEST.sha256` is read by one scan, not two**
  (`.sha256` is in the register's `_SKIP_SUFFIX`). The banner's subject is the
  four paths and both scans read all four, so the sentence holds; the file-level
  split is recorded here because a later reader deriving "both scans read all 44
  files" from this banner would be wrong by one file.
- **"the founder's lanes" in the closing sentence** now sits in a banner that
  distinguishes the founder's lane from the sealed lane and says the latter's
  status is undecided. The claim is true under either reading — nothing under any
  of the four paths is opened, quoted or reproduced anywhere in the package
  (every mention is a path or a filename) — so it cannot be refuted; but
  "the founder's lane and the sealed lane" would say exactly what is meant.
- **Two symmetric counter-signals on the sealed lane** (`BOOK_0_MANIFEST.md` §2.3
  binds three of its files; `BOOK_IV_THE_FORKS.md:2306` cites a line inside it) —
  both do the same to the founder's lane in the same breath, so neither
  distinguishes the lanes nor rules on either. Named in §R3.2 so the next hand
  does not have to find them.
- **`gate.tf`'s actor (claim 93)**, unchanged: banner says "the founder deletes";
  the file says "the landing hand DELETES", after his go word.
- **`deploy-gate-a.yml` does contain `aws-actions/configure-aws-credentials@v4`**,
  inert behind an unset variable and `workflow_dispatch` only.
- **`TIER0-RISK-ACCEPTANCE.md` still does not land.** Its superseded note is the
  right handling; whether it belongs in the package is the coordinator's call.

## R3.7 Compliance

- Nothing under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, the
  letter lane, `DOSSIER`, `crucible/ANSWERS*`, any `.env`, or
  `~/Work/Libration Docs` was opened in this round. The sealed lane's six names
  came from `git ls-tree -r --name-only`, and the name comparison from `comm` over
  basenames — **listing only**. Both scan replications enumerate paths and never
  read a byte of any of them.
- No secret, key, token or person-data value is printed anywhere in this report.
  `infra/secrets.tf` remains reported by count, line number, length and character
  class only.
- The platform repository stayed read-only: tip `dac8ebf`, `git status
  --porcelain` → 0 lines, before and after. No clone was needed.
- No spine database suite was run; nothing was imported, so `SPINE_TEST_WORKER`
  was never needed.
- `__pycache__` under `build/`: still the same **four** pre-existing directories,
  all dated before this door's first write at 16:27 on 2026-09-09. I created none
  in any round. The fill script was again copied to
  `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/` and run there;
  `build/banner-vault.txt` still hashes `93fb6736…36e50` and
  `build/land-msg-vault.txt` still hashes `25c363a1…8b242` after all my work.
- This report is the only file I have written inside the campaign tree, in all
  three rounds.

## R3.8 The verdict

Seven grounds were raised across two rounds — six in round 1, one in round 2 —
and **all seven are cured**, at their sources, in every artifact that carried
them. No refused phrase survives in the banner, the land message, the canon, the
window's `PY2` template, or the four makers' inventories. The sealed-lane
advisory from round 2 is answered with a derived count, an accurate attribution
to `VAULT-inventory.md` §1.3, a correct statement that no instrument rules on it,
and a hedge that names its own provisionality — and I drove all four of those
myself, including the 25-file sweep behind "ruled on by nothing".

Of **135 claims** driven this round, **129 are CONFIRMED** and **6 are COULD NOT
VERIFY** with the hedge stated plainly (claims 3, 18, 34, 57, 58 and 112 — the
founder's acceptance and its four-phase order, the three grounds he was given,
the inventories' every-command universal, and the doors' dispatch paths). Per the
brief, none of those is a refusal ground on its own, and each is recorded above
with exactly what its record consists of. **Nothing in the banner is refuted by
the tree, the package, or GitHub, and no sentence in it narrates the
coordinator's conduct, a draft's history, or a door's refusal as process.**

**ROUND 3 VERDICT — BANNER SAFE** *(superseded by ROUND 4 below: the object moved after this verdict; recorded, not withdrawn)*

---

# ROUND 4

**Same door, same model and effort:** Claude Opus 5 (`claude-opus-5[1m]`),
maximum reasoning effort. **Driven 2026-09-09**, after the object moved between
my round-3 verdict and the window: the founder ruled on the sealed lane, which
made *"ruled on by nothing … pending the founder's ruling"* false, and the
coordinator cured it. **Read-only** on the platform repository; nothing edited
but this file.

**A delta round, driven as one.** I did not take "only these sentences changed"
on the coordinator's word. I diffed the object against **my own** round-3 copy —
`r3-banner.txt`, which I generated in scratch and `cmp`-proved identical to the
round-3 object — and then re-took every live measurement behind the unchanged
prose, because prose that has not moved can still have gone false underneath.

## R4.0 The object, and the size of the delta

```
$ shasum -a 256 build/banner-vault.txt
da629cf2cb9ec99a5a90f99af3abd6e28db5175f1109d8f4862ae0175903b1e5  build/banner-vault.txt
$ wc -c build/banner-vault.txt
    5846 build/banner-vault.txt
```

- **sha256:** `da629cf2cb9ec99a5a90f99af3abd6e28db5175f1109d8f4862ae0175903b1e5`
- **bytes:** `5846` · **words:** 939 · duplication-splice tokens: **0**
- `build/land-msg-vault.txt` — `c05d2f865bcc45089a4a21633a0fded31e27be7c360cc2767699bb077fe556c1`, 2,714 B
- `build/vault/pkg/exchange/VAULT_TIERS_2026-09-09.md` — `f748f007ead415d99ecf716dc18179089294b5b4b3a9a6b37ea633d2ad835d89`
- **Repository:** `main` still `dac8ebffa53b77f8cecb8eda3e356a31ef1e9f2f`;
  `git status --porcelain` → 0 lines, before and after.

**The delta, measured against my own copy.** Splitting both objects on blank
lines: **7 paragraphs each**, and paragraph-by-paragraph comparison gives

```
para 1 SAME · para 2 SAME · para 3 CHANGED · para 4 SAME
para 5 SAME · para 6 SAME · para 7 SAME
```

A word-level diff shows **six hunks, all inside paragraph 3**, in two spans — the
sealed-lane parenthetical and the never-open clause. **Nothing else in the banner
moved.** Six of seven paragraphs are byte-identical to the object I enumerated
claim-by-claim in round 3.

**Provenance re-driven.** Fill script copied to scratch with `OUT`/`MSG_OUT`
redirected, run `--write`:

```
sha256(r4-banner.txt) = da629cf2…3b1e5   cmp vs build/banner-vault.txt   → identical
sha256(r4-msg.txt)    = c05d2f86…556c1   cmp vs build/land-msg-vault.txt → identical
```

The fill script is **byte-identical to round 3's** (`diff` → empty), and every
one of its 22 markers re-measured to the same value, including the live
`ACTIONSSECRETS` → 0. So the sha moved for the drafted prose alone.

## R4.1 The changed sentences, driven

The banner's two changed spans:

> `exchange/sealed-lane/` (6 files, the same four names as the founder's lane plus
> a manifest and an orientation, **flagged by the vault inventory and ruled his in
> the §2.2 sense by his word of 2026-09-09**)

> the letter-answers file and the sealed lane are covered by the canon's word
> alone, **the sealed lane until the never-open set carries it in phase 4**

| claim | driven with | verdict |
|---|---|---|
| 43a "ruled his in the §2.2 sense" | `build/ruling/pkg/exchange/RULINGS_2026-09-08.md` item 6, verbatim: *"**`exchange/sealed-lane/` — RULED: HIS, IN THE §2.2 SENSE. NAME IT, NEVER OPEN IT.**"* — the banner's words are the record's words. Matching a record the coordinator wrote is not verifying the founder's word | **COULD NOT VERIFY** (§R4.2) |
| 43b "by his word of 2026-09-09" | same item: *"Put to him on 2026-09-09 with three shapes (never-open; ordinary canon; leave the hedge), his selection as recorded: **'Yes, never-open'**"*, and *"**RATIFIED IN TEXT: 2026-09-09** — made and recorded the same day"* | **COULD NOT VERIFY** (§R4.2) |
| 56a "covered by the canon's word alone" (of the sealed lane) | `tools/session.py:115` on `main` **today** is still `NEVER_OPEN = ("/sheets/", "/exchange/founder-lane/", "/crucible/ANSWERS")` — no sealed lane; no other guard names it (the 25-file sweep of §R3.2, re-checked). After this landing the canon is the only landed instrument that covers it | CONFIRMED |
| 56b "until the never-open set carries it in phase 4" | forward, and stated as forward — §R4.3 | CONFIRMED as a forward claim, with one advisory |

The parenthetical's other four claims re-driven, not carried on memory:
`git ls-tree -r --name-only main exchange/sealed-lane/` → **6**; `comm -3` over
basenames shows the founder's lane's four names in both with none unique to it,
and exactly `MANIFEST.sha256` and `ORIENTATION.md` added; `VAULT-inventory.md`
§1.3 still reads *"Treated as forbidden. **Needs a ruling.**"* — so "flagged by
the vault inventory" stands, and the canon's fuller paragraph now says the
flagging inventory's question has been answered rather than leaving it open.

**One phrase in the canon changed tense with the ruling, correctly.** Its
paragraph now reads *"flagged it and **nothing ruled on it**"* (past) where round
3 read "nothing rules on it" (present) — the right move, because the sentence is
now the history of a question that has been answered.

## R4.2 The founder's ruling — COULD NOT VERIFY, hedge stated

The banner attributes a ruling to the founder. **I cannot verify a founder's word
from inside the repository, and I say so plainly, exactly as I have said it about
the 2026-09-08 acceptance in all four rounds.**

**What the record consists of, precisely:**

- `build/ruling/pkg/exchange/RULINGS_2026-09-08.md` item 6, under the heading
  *"Round 5 — 2026-09-09, the lane the inventory flagged"*. It records the three
  shapes he was given and his selection **as the coordinator recorded it**: the
  record's own words are *"his selection as recorded: **'Yes, never-open'**"* —
  the record does not claim to be his hand, and that honesty is the right shape.
- **That file does not land in this landing.** `build/vault/pkg/` is ten files and
  none of them is a rulings record; `RULINGS_2026-09-08.md` sits in
  `build/ruling/pkg/`, phase 4's package. So a reader of the repository after
  this landing will find the canon citing a founder's word whose record is not yet
  there.
- Nothing in the founder's own hand is reachable by me. `git grep 'four-phase'
  main` → **0 hits**; the vault is closed to me by my own rules.
- `3_Engineering.md:515`'s bar — *"no sentence attributed to the founder may
  appear in code, tests, or constitutional text unless it resolves to a committed
  record"* — is **not met on `main` today** for this ruling, and will be met when
  phase 4 lands the record.

Per the brief this is **not a refusal ground on its own**, and I do not refuse on
it. It is the same species as the acceptance of 2026-09-08, and it gets the same
hedge: *the record is the coordinating hand's, dated, specific, and not yet
landed.* A records door on this landing should expect to apply the same
COULD-NOT-VERIFY to both sentences.

## R4.3 The forward claim, and one advisory for phase 4

**"until the never-open set carries it in phase 4" is stated as forward and is
correctly forward.** Its present-tense half is true and I verified it: `NEVER_OPEN`
on `main` does not carry the lane. Its future half names a specific landing and a
specific mechanism, so it is falsifiable later rather than vague — which is what a
forward claim in a permanent record should look like. The land message states only
the present half (*"not yet in the never-open set"*), the canon states both and
names where the ruling is recorded. None of the three contradicts another.

**The advisory, and it is worth acting on before phase 4 lands.** The ruling
record promises, in its own words:

> `NEVER_OPEN` gains `"/exchange/sealed-lane/"` in the landing that carries this
> record.

The phase-4 package as staged today **does not carry that edit**.
`build/ruling/pkg/tools/session.py:115` reads

```
NEVER_OPEN = ("/sheets/", "/exchange/founder-lane/", "/crucible/ANSWERS")
```

— identical to `main`. `diff` between the staged file and `main:tools/session.py`
is a single added comment block about ruling 4 and nothing else; `grep -rn
'sealed-lane' build/ruling/pkg/` returns only the two lines inside
`RULINGS_2026-09-08.md`; and `build/ruling/` holds no window script that could add
it at landing time (only `MAKER-REPORT.md`, `PHASE4-RECON-2026-09-09.md`,
`RULING-5-AMENDMENT-DRAFT.md` and `pkg/`).

**This is not a refusal of this banner**, and I want to be exact about why: the
claim is about a *future* landing whose package is still being assembled, this
landing carries no `tools/session.py`, and `build/ruling/pkg/` is not this
landing's package — the brief's "REFUTED by … the package" means the package under
this door. But if phase 4 lands as currently staged, three landed sentences — this
banner's, the canon's, and the ruling record's own — will each promise an entry
that is not there, and the door on *that* landing will be right to refuse it. It is
cheaper to add the entry than to cure three records later.

## R4.4 Nothing else moved — and I checked the ground under it

Six of the seven paragraphs are byte-identical to the round-3 object, which I
enumerated as 135 claims and drove one at a time. Byte-identity carries the
prose; it does not carry the world. So every live measurement behind those
paragraphs was re-taken this round:

| measurement | round 3 | round 4 |
|---|---|---|
| `sheets/` · `founder-lane/` · `sealed-lane/` · letter-answers | 33 · 4 · 6 · 1 | **33 · 4 · 6 · 1** |
| `evidence/` on `main` · manifest rows | 228 · 156 | **228 · 156** |
| `aws_secretsmanager_secret` blocks · `_version` blocks | 5 · 0 | **5 · 0** |
| `infra/secrets.tf` long strings · credential-shaped | 5 · 0 | **5 · 0** |
| `door.yml` distinct `secrets.` names | 3 | **3** |
| `ai-code-gates.yml` `secrets.` references | 0 | **0** |
| `SEALED` entries | 12 | **12** |
| live `gh` Actions secrets · variables | 0 · 0 | **0 · 0** |
| PR #139 · PR #140 | CLOSED, `mergedAt` null · MERGED | **CLOSED, null · MERGED** |
| vault-sweep files in the executable roots | 8 (all prose, 0 reads) | **8** |
| `manifest.tsv` referenced by any gate/script | 0 | **0** |
| scans → `sheets`/`lane`/`letters`/`sealed` | register 33/4/1/5 · corpus 33/4/1/6 | **identical** |
| tracked files · union misses | 945 · 0 | **945 · 0** |
| `evidence/` per landing after `574902c` | 163 → 223 → 227 → 228 | **identical** |
| carried reports: last lines · `cmp` | `BANNER SAFE` · `RECORDS REFUSED` · `RECORDS SAFE`, all identical | **identical** |
| `evidence/README.md` diff | 16 changed lines | **16** |
| package boundary · sealed-path collisions | 0 · none | **0 · none** |

The package is the same ten files; only the canon's size moved (7,241 → 7,994 B).
**Nothing behind the unchanged prose has gone false.**

## R4.5 Consistency: banner ↔ land message ↔ `PY2` ↔ canon

| the sealed lane | banner | land message | canon | `PY2` |
|---|---|---|---|---|
| count | 6 | 6 | 6 | — |
| authority | "ruled his in the §2.2 sense by his word of 2026-09-09" | "ruled his by his word of 2026-09-09" | "his in the §2.2 sense by his word of 2026-09-09" | — |
| present state | "covered by the canon's word alone" | "not yet in the never-open set" | "this canon's word until `NEVER_OPEN` carries it" | — |
| forward | 56b "until the never-open set carries it in phase 4" | (present half only) | "lands in phase 4 together with the `NEVER_OPEN` entry" | — |
| Tier 0 membership | four paths | four paths | four rows | "the never-open material already tracked in plaintext" |

**No contradiction.** The three artifacts that carry the lane agree on its count,
its authority, its present state and its direction of travel; the land message
carries the present half and omits the forward half, which is a narrowing, not a
disagreement. The land message says "ruled his" without "in the §2.2 sense" — less
specific than the other two, and consistent with both.

**Stale phrases: none.** `pending the founder`, `ruled on by nothing`,
`the sealed material` and `person-data scans` each return **zero** across
`build/banner-vault.txt`, `build/land-msg-vault.txt`, both drafts,
`build/free-tree-window-vault.sh` and all ten files of `build/vault/pkg/`. I swept
these myself rather than taking the coordinator's sweep.

**`PY2` cured on my round-3 advisory and still honest.** *"the sealed material"* →
*"the never-open material"*, which is the tighter phrase, since Tier 0 contains
none of the twelve §22 paths. I re-generated the entry, sliced it as the read-back
does and counted **257 words** against `FLOOR_MEASURED: 257` and `FLOOR = 251` —
the one-word substitution kept the count, the guard passes with six words of
headroom, and the entry has zero adjacent duplicate words. The banner: 939 words,
**0** duplication-splice tokens.

## R4.6 The claim accounting

**137 claims.** Round 3's 135, with claim 43 (*"and ruled on by nothing"*) and
claim 56 (*"pending the founder's ruling…"*) each retired and replaced by two:

- 43a "ruled his in the §2.2 sense" · 43b "by his word of 2026-09-09"
- 56a "until the never-open set carries it" · 56b "in phase 4"

135 − 2 + 4 = **137**. Of these, **133 are carried unchanged** — proven by
paragraph-level byte-identity against my own round-3 copy, with every live
measurement behind them re-taken above — and **4 are new**, each driven in full in
§R4.1–§R4.3.

**Verdicts: 129 CONFIRMED · 8 COULD NOT VERIFY · 0 REFUTED.**

The arithmetic, stated rather than asserted. Round 3 closed at 129 CONFIRMED + 6
COULD NOT VERIFY = 135. Retiring claims 43 and 56, both CONFIRMED there, leaves
127 + 6. The four new claims split **43a and 43b COULD NOT VERIFY** — they are
founder attributions, the identical species to claim 57, and consistency requires
they be hedged the same way rather than counted CONFIRMED because they match a
record the coordinator wrote — and **56a and 56b CONFIRMED** (the present-tense
half is true in the tree; the forward half is a properly-formed forward claim).
So 127 + 2 = **129 CONFIRMED**, 6 + 2 = **8 COULD NOT VERIFY**, total **137**.

The eight are: **3** and **57** (the founder accepted Tier 0 as-is on 2026-09-08),
**43a** and **43b** (he ruled the sealed lane his, by his word of 2026-09-09),
**18** (the four-phase order), **58** (the three grounds he was given), **34** (the
inventories' every-command universal) and **112** (the doors' dispatch paths).
Each is recorded with exactly what its record consists of. Nothing is refuted.

**Universals.** The object carries **51** universal tokens, unchanged in count:
*"ruled on by nothing"* is gone and *"the sealed lane until the never-open set
carries it"* brings no new one, while *"never-open"* in the new clause replaces it.
Re-extracted and re-tested: **48 hold · 0 fail · 3 untested** — the same three
untested since round 1 (*"every command that produced each figure"*, two tokens,
and *"All three were written by their doors to the paths they were dispatched
with"*).

## R4.7 Recorded, not refused

- **The 2026-09-09 ruling and the 2026-09-08 acceptance** — both COULD NOT
  VERIFY, both hedged in §R4.2 with exactly what their records consist of. Neither
  is a refusal ground per the brief; both are stated plainly so the permanent
  record carries the hedge and not just the claim.
- **The phase-4 `NEVER_OPEN` entry is not in the staged package** (§R4.3). The
  single most actionable thing in this report.
- **`exchange/sealed-lane/MANIFEST.sha256` is read by one scan, not two** — the
  register's `_SKIP_SUFFIX` excludes `.sha256`. The banner's subject is the four
  Tier 0 paths and both scans read all four, so the sentence holds; the file-level
  split is recorded so nobody derives "both scans read all 44 files" from it.
- **"the founder's lanes"** in the closing sentence still does double duty in a
  banner that now distinguishes the founder's lane from the sealed lane. True
  under either reading — nothing under any of the four is opened, quoted or
  reproduced anywhere in the package — so not refusable; "the founder's lane and
  the sealed lane" would say exactly what is meant.
- **Two symmetric counter-signals on the sealed lane** (`BOOK_0_MANIFEST.md` §2.3
  binds three of its files; `BOOK_IV_THE_FORKS.md:2306` cites a line inside it),
  both of which do the same to the founder's lane in the same breath. Named in
  §R3.2; the founder's ruling now settles the question they raised.
- **`gate.tf`'s actor**: banner says "the founder deletes"; the file says "the
  landing hand DELETES", after his go word. Unchanged, substance identical.
- **`deploy-gate-a.yml` contains `aws-actions/configure-aws-credentials@v4`**,
  inert behind an unset variable and `workflow_dispatch` only.

## R4.8 Compliance

- Nothing under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, the
  letter lane, `DOSSIER`, `crucible/ANSWERS*`, any `.env`, or
  `~/Work/Libration Docs` was opened in this round or any previous one. The sealed
  lane's six names came from `git ls-tree -r --name-only` and the name comparison
  from `comm` over basenames — **listing only**. Both scan replications enumerate
  paths and read no bytes. Reading `build/ruling/pkg/exchange/RULINGS_2026-09-08.md`
  is reading a campaign record, not a sealed path.
- No secret, key, token or person-data value is printed. `infra/secrets.tf` remains
  reported by count, line number, length and character class only.
- The platform repository stayed read-only: tip `dac8ebf`, `git status
  --porcelain` → 0 lines, before and after. No clone was needed. No spine database
  suite was run; nothing was imported, so `SPINE_TEST_WORKER` was never needed.
- `__pycache__` under `build/`: the same four pre-existing directories, none mine.
  The fill script was again copied to
  `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/` and run there;
  `build/banner-vault.txt` still hashes `da629cf2…3b1e5` and
  `build/land-msg-vault.txt` still hashes `c05d2f86…556c1` after all my work.
- This report is the only file I have written inside the campaign tree, in all
  four rounds.

## R4.9 The verdict

Seven grounds were raised across rounds 1 and 2, and all seven were cured by round
3. This round the object moved for a reason no cure could anticipate — the founder
answered the question the round-2 advisory raised — and the coordinator carried the
answer into the banner, the land message, the canon and the log entry without
breaking anything else: six of seven paragraphs are byte-identical, the fill script
is unchanged, every marker re-measures the same, and every live fact behind the
unchanged prose re-measures the same.

The two new sentences say what the ruling record says, in the record's own words;
the present-tense half of each is true in the tree today; the forward half names a
landing and a mechanism rather than gesturing at one; and the founder's word itself
is carried as **COULD NOT VERIFY** with the record enumerated, exactly as the
acceptance of 2026-09-08 has been carried since round 1. **One advisory leaves this
door unclosed for the next one: the phase-4 package does not yet contain the
`NEVER_OPEN` entry that this banner, the canon and the ruling record all promise.**
It is not this landing's package and not this banner's claim to make good — but it
is the first thing phase 4's door will look for.

Of **137 claims**, **129 are CONFIRMED**, **8 are COULD NOT VERIFY** with their
hedges stated — the six carried from round 3 plus the two new founder
attributions, which I hedge rather than confirm for the same reason I have hedged
his acceptance since round 1 — and **none is REFUTED**. No sentence in the banner narrates the
coordinator's conduct, a draft's history, or a door's refusal as process.

BANNER SAFE
