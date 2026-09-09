# VAULT / SEALED SET / SECRETS / NEVER-OPEN — inventory

**Repository:** `/Users/deepankerseth/Work/Libration AI Platform`, clean on `main` at `3bf4f8a`.
**Mode:** read-only. Nothing edited, gated, committed or merged.
**Scope:** one of four parallel cloud-readiness inventories — the vault, the sealed set, secrets, and the never-open set.

**Boundary compliance.** No file under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, no `DOSSIER`-named path, no `.env`, and nothing under `~/Work/Libration Docs` was opened, read, or grepped for content. All counts below for those categories come from `git ls-files`, `ls`, and `find -print` — names only. Two ambiguous paths were found and treated as forbidden; they are flagged in §1.3.

---

## 1. The never-open set

### 1.1 The table

| Category | Files | Tracked in git | Would a clone carry it | Citation for the rule |
|---|---|---|---|---|
| `sheets/` | **33** | **YES — all 33** | **YES** | founder brief; `crucible/BOOK_VI_THE_BOUNDARIES.md` §hold-close |
| `exchange/founder-lane/` | **4** | **YES — all 4** | **YES** | founder brief |
| `DOSSIER`-named paths | **0 files** (`crucible/DOSSIER` is an empty directory) | no — git cannot track an empty dir | no | founder brief |
| `crucible/ANSWERS*` | **0** — no such path exists | n/a | n/a | founder brief |
| `.env` | **1** (`./.env`, repo root) | **NO** | **NO** | `.gitignore:11` → `*.env` |
| `~/Work/Libration Docs` (the vault) | 0 in this repo — outside the tree entirely | n/a | no | `BOOK_VI` rule 2, the reproduction wall |

**Headline: 37 tracked never-open files.** 33 `sheets/` + 4 `exchange/founder-lane/`. Every one is tracked at `3bf4f8a`, so **`git clone` carries all 37 to a cloud box.** The never-open covenant on those two directories is enforced by *agent instruction only* — there is no mechanism, no ignore rule, and no encryption between a cloud agent and their contents.

### 1.2 What is genuinely safe

- **`.env` is clean.** Ignored by `.gitignore:11` (`*.env`), never committed on any ref (`git log --all -- .env` → 0), and no blob named `.env` exists anywhere in history. A clone cannot carry it.
- **`crucible/DOSSIER` is an empty directory** — 0 files. No DOSSIER content exists in the repository at all.
- **`crucible/ANSWERS*` does not exist.**
- **The vault is outside the repository.** Nothing to clone.

### 1.3 Two paths I treated as forbidden and did not open — flagged for a ruling

1. **`exchange/sealed-lane/` — 6 tracked files.** It carries the **same four filenames** as `exchange/founder-lane/`: `DIRECTED_DRAFTS.md`, `DIRECTED_FLOORS.md`, `EXAM1_INDEPENDENT.md`, `EXAM2_HORIZON.md`, plus `MANIFEST.sha256` and `ORIENTATION.md`. The stated rule names `founder-lane` only. But a sealed lane mirroring the founder lane file-for-file looks like the blind half of a paired exam, and opening it would functionally defeat the founder-lane ban. Treated as forbidden. **Needs a ruling.**
2. **`exchange/letter-drafts-2026-09-03/founders-letter-answers-2026-09-03.md` — 1 tracked file.** The rule names `crucible/ANSWERS*`; this is not in `crucible/` and not upper-case. But it is an "answers" document in the founder's own letter lane. Treated as forbidden. **Needs a ruling.**

**If both flags are upheld, the tracked never-open set is 44 files, not 37.**

### 1.4 One thing the clone boundary does get right

`.dockerignore` excludes `*.md`, `exchange`, `briefs`, `design`, `evals`, `research`, `specs` and `loop.sh` from the build context. `sheets/` is all-markdown, so **no never-open material enters the container image.** That is the image boundary only — it says nothing about the git clone a cloud agent would work from.

---

## 2. The vault — cited, never reproduced

**Measured:** 53 line-hits on the literal string `Libration Docs` across **32 tracked files**; **242** occurrences of the `1_Truth/` path prefix. Every one is a prose citation or a comment. Exactly **1** of the 32 citing files is inside the never-open set (`exchange/sealed-lane/ORIENTATION.md`, not opened).

**Hold-close area name-hits:** `2_Internal` 24 · `3_Data_Governance` 17 · `2_Business` 16 · `5_Axis` 13.

**The rule, in the repository's own words** (`crucible/BOOK_VI_THE_BOUNDARIES.md:194-205` — inside `crucible/`, which is not in the never-open set):

> 1. **The vault is READABLE in full (founder ruling, D-053 — maximal knowledge).** All of `~/Work/Libration Docs` — including `2_Internal`, `5_Axis`, `2_Business`, `3_Data_Governance`, and everything unlisted — may inform your mental model and your work. You WRITE nothing in the vault, ever.
> 2. **The one wall that remains: hold-close never enters this repo.** This repository has a public-cloud remote. Hold-close content (`2_Internal` · `5_Axis` · `2_Business` · `3_Data_Governance`) is NEVER quoted, paraphrased, or reproduced into this repository or your reports — cite by path and section only; the sanctioned paraphrases already in-repo are the complete lawful set. Reading is maximal; writing is walled. That is the whole law.

So the citation-not-copy discipline is not a storage decision. It is a **remote-visibility decision**: the repo has a public-cloud remote, and the wall exists because of that remote. A cloud container is that remote's logical extension — the wall was written with this exact case in mind.

---

## 3. What the loop needs from the vault: **nothing executable**

**Finding, stated plainly: no code path, test, or gate step reads `~/Work/Libration Docs`.**

Evidence:

- Swept `scripts/`, `evals/`, `tools/`, `packages/`, `db/`, `verifier/`, `infra/`, `crucible/`, `.github/`, `Dockerfile`, `loop.sh` for `open(...)`/`read_text(...)`/`Path(...)` combined with `expanduser`, `$HOME`, or `~/Work` — **zero hits.**
- The one instrument that *could* have reached out deliberately does not. `evals/check_record.py:186-195` classifies any cite under `1_Truth/` or `2_Strategy/` as `VAULT_CITE` rather than `MISSING_FILE`, with the reason in the source:

  > `# a VAULT cite: its target lives in ~/Work/Libration Docs, which`
  > `# this index deliberately never walks (the reproduction wall).`
  > `# Classing it MISSING_FILE would be this instrument's own false`
  > `# zero — out of index is not out of existence, and the report`
  > `# says which it is.`

- The two vault-sounding env vars do not point at the vault. `LIBRATION_SESSION_REPO` (`tools/session.py:2711`) resolves the *platform repo*; `LIBRATION_CAMPAIGN_DIR` (`tools/session.py:603`) resolves the campaign dir. Neither reaches `~/Work/Libration Docs`.
- The §22 seal is explicitly designed to work without the vault (`evals/check_pins.py:74-76`): *"it is mirrored here because CI has no vault: the number must travel inside the enforcement root or the gate cannot run at all."*

**Consequence for the cloud question: the executable loop is already vault-independent.** The vault is load-bearing for *orientation and ceremony*, not for *running*. That distinction is the whole shape of the answer.

---

## 4. Secrets

### 4.1 The headline

**`.github/workflows/ai-code-gates.yml` contains ZERO `secrets.*` references.** Grep returns nothing. The full oracle — six sharded gate jobs plus 226 vitest console witnesses plus the aggregate `success-condition` — runs on `actions/checkout`, `setup-python@3.12`, five pinned pip packages, `setup-node@22` and `npm ci`. Nothing else. CI is the empirical proof that **the gate needs no secret to run.**

### 4.2 The table

| Name | What it is for | RUN / LAND / MODEL | How supplied today | How it could reach a cloud box without either party printing it |
|---|---|---|---|---|
| *(none)* | the gate suite itself | **RUN** | nothing required | n/a — nothing to supply |
| `GITHUB_TOKEN` / `gh` CLI auth | `git push`, `gh pr create`, `gh pr merge` (`scripts/land.sh:337,418,423`) | **LAND** | founder's local `gh` keychain login | GitHub App installation token, Actions-native `GITHUB_TOKEN`, or a repo deploy key — never a copied PAT |
| `SPINE_DATABASE_URL` | production Postgres DSN; carries the NOBYPASSRLS app-role name in its value (`infra/secrets.tf:44`) | deploy runtime (**not** RUN) | AWS Secrets Manager, name-only in tf; value by founder's hand (`DEPLOY_RUNBOOK §II.3`) | already correct — Secrets Manager ARN injected as env by App Runner / ECS task def |
| `SPINE_SESSION_SECRET` | operator-session HMAC key | deploy runtime | AWS Secrets Manager, value by founder's hand | as above; rotation is a re-set, never a rebuild |
| `FIREWORKS_API_KEY` | **the ruled mind key** (D-094, `kimi-k3-us`) | **MODEL** | AWS Secrets Manager, name-only in tf | Secrets Manager ARN → env; or a provider-side scoped key issued directly to the cloud runner |
| `ANTHROPIC_API_KEY` | alternate provider key; the corpus harness **refuses without it** and names it in the refusal | **MODEL** | founder's env; absent in CI | same mechanisms; not needed by the gate |
| `MOONSHOT_API_KEY` | T0-fictional probes + registry fallback only (`fix_plan.md:6610`) | **MODEL** (weak) | founder's env | same |
| `SPINE_OIDC_CLIENT_SECRET` | console operator login | deploy runtime | not in tree | Secrets Manager |
| `GATE_A_OIDC_ROLE_ARN` | gates every acting job in `deploy-gate-a.yml` | **LAND (deploy)** | a **repo variable**, unset — Gate A is closed | GitHub OIDC federation to an AWS role. **RD3-2: OIDC only; there are no cloud keys in the secrets page to leak or to act with.** |
| `SPINE_TENANT_ID`, `SPINE_PAGE_BASE_URL` | config-class values seated beside the secrets | config, not secret | Secrets Manager for one home | n/a |

### 4.3 The counts

- **Secrets needed to RUN the full gate: 0.**
- **Secrets needed to LAND: 1** — GitHub write auth for `gh`/`git push`. (A second, `GATE_A_OIDC_ROLE_ARN`, gates *deploy*, and it is a variable, not a secret; Gate A is closed and structurally inert — `workflow_dispatch` only, no push trigger.)
- **Secrets needed to call a model: 1** — `FIREWORKS_API_KEY` is the ruled one; `ANTHROPIC_API_KEY` and `MOONSHOT_API_KEY` are alternates the gate never exercises live.

### 4.4 Why the database is not a secret for tests

`packages/spine/tests/db_util.py:28` builds its DSN as a hardcoded local literal — an ephemeral `pgvector/pgvector:pg18` container on `127.0.0.1`, per-worker port `5501 + SPINE_TEST_WORKER`, thrown away with `docker rm -f -v`. No credential leaves the machine. **The real requirement is not a secret at all — it is a Docker daemon.** A cloud container that cannot run `docker run` cannot run `db-apply` or any of the ~64 `start_db()` sites, regardless of what secrets it holds.

`Dockerfile` declares exactly one `ENV` (`PYTHONUNBUFFERED=1`) and no secret-bearing `ARG`. `infra/secrets.tf` is names-only by design and says so: *"There is NO `aws_secretsmanager_secret_version` resource in this tree and none may ever be added: a value in review text is a leak wearing a resource type."*

---

## 5. The §22 sealed set — a covenant with a visibility mechanism, not a machine barrier

### 5.1 What `evals/check_pins.py` actually checks

Driven read-only. Output:

```
• vision pin: ✓ intact
• contract pin: ✓ intact
• floors pin: ✓ intact
• §22 seal: ✓ intact (5 blocks)
• canonical set: ✓ all present
```

The split beneath that banner:

- **11 paths, existence only.** `CANONICAL` (`check_pins.py:30-35`) — README, GROUNDWORK, GROUNDWORK_VERIFICATION, ARCHITECTURE, DECISIONS, FORKS, RESEARCH, 1_Vision, 3_Engineering, CAMPAIGN_CONTRACT, fix_plan. The check is `os.path.exists` (line 282) — **content is not examined.**
- **+1 path, content-pinned:** `exchange/MERGED_FLOORS_PROPOSAL.md` (the ratified AC floors). **Twelve paths total.**
- **3 whole-file sha256 pins** among them: `1_Vision.md`, `CAMPAIGN_CONTRACT.md`, `exchange/MERGED_FLOORS_PROPOSAL.md`.
- **5 content hashes** — the §22 `EXECUTABLE` blocks embedded in `3_Engineering.md`, sealed by one manifest sha (`CANON_SECTION22_SHA256 = 631793ab…`): `.github/workflows/ai-code-gates.yml`, `.gitignore`, `evals/run_evals.py`, `evals/statespec_shards.py`, `loop.sh`. Extraction is by the canon's own `<!-- EXECUTABLE: … BEGIN/END -->` markers, never a directory walk.

The gate row is `("canon-pins", "python3 evals/check_pins.py")` at `evals/run_evals.py:46`, so it runs on every CI shard.

### 5.2 What the seal protects against, mechanically — in the file's own words

`evals/check_pins.py:50-62` answers the founder's question directly, and refuses the stronger claim:

> `# An independent door DROVE it and returned GREEN: edit a §22 block, move`
> `# both constants below in the same commit, and this check passes. The overclaim`
> `# was one commit away from being law.`
> …
> `# THE TRUE CLAIM: the seal makes the motion VISIBLE AND REVIEWABLE, not`
> `# impossible. Moving §22 now costs a SECOND FILE and a DIFFABLE HASH CHANGE that`
> `# no reviewer can miss` … `It is not an impossibility proof, and it must never be sold as one.`

**Would it survive a cloud agent with write access to the repo?** No — but not because the cloud changes anything. The same one-commit path is open to a local agent with write access today. The seal is a **covenant enforced by review visibility**, and the file explicitly declines the machine-barrier reading. The stronger act (sealing `check_pins.py` itself, so the constants cannot move unwatched) *"was considered. The founder did not take it here."*

One thing the seal does *not* need: the vault. The manifest travels inside the enforcement root precisely so CI — which has no vault — can run the gate. A cloud container is no worse off than CI here.

**Who may move it** (`check_pins.py:68-73`): the founder, in a written amendment, in the same act that lands the block change — *"never this file alone, never a delegate, and never an E8.12 envelope"* — seated **by his own hand in the vault's §18 Registry**. This is the sharpest cloud constraint in the repository and it is examined in §7.

---

## 6. Person-data guard — enforces statically and at runtime, and would run in a cloud container

- **Gate row:** `("pii-lint", "python3 -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii")` — `evals/run_evals.py:145`.
- **Source of truth:** `packages/spine/pii.py`. Both guards import their patterns and predicate from it, so static and runtime cannot drift.
- **What it enforces:** the only person-shaped data permitted anywhere is an `@example.{edu,com,org,net}` address (RFC-2606) or a `555-01xx` number (NANP fiction range). Two layers — a **static repo-wide source scan** (no person-data literal in the tree) and a **runtime precondition** `assert_no_person_data` (no person-data reaches a model in a prompt built from live DB content, *"where it would leave the building"*). The runtime guard is not redundant: a prompt is assembled at run time, which no source scan can see.
- **Cloud container:** **yes, it runs.** It is a gate row inside `run_evals.py`, the exact command CI invokes, and it needs no secret and no network. A cloud agent gets this guard for free.
- The module names kind labels only ("email", "phone"), never the offending value. Known non-coverage, stated by the module itself: **names are not checked** — no regex separates a fictional surname from a real one. No fixture reproduced here.

---

## 7. What a cloud agent needs, must never receive, and permanently loses

### 7.1 Genuinely needs

1. **The git clone** — and nothing else to run the gate. Zero secrets.
2. **A Docker daemon.** `db-apply` and ~64 `start_db()` call sites launch `pgvector/pgvector:pg18` containers. This is the real infrastructure requirement, and it is not a credential.
3. **Its own `SPINE_TEST_WORKER` id** if more than one agent shares a host — workers collide on container name and port otherwise.
4. **Python 3.12 and Node 22**, matching CI.
5. **GitHub write auth** — only if it is to LAND. Not to run.

### 7.2 Must never receive

1. The vault, in whole or in part — above all `2_Internal`, `5_Axis`, `2_Business`, `3_Data_Governance`.
2. `.env` (already unreachable via clone).
3. Any Secrets Manager **value**: `SPINE_SESSION_SECRET`, `SPINE_DATABASE_URL`, `FIREWORKS_API_KEY`, `SPINE_OIDC_CLIENT_SECRET`.
4. Any credential capable of a `tofu apply` against the deploy account. Gate A's design is already right on this: **OIDC federation only, no cloud keys in the secrets page.**
5. **The 37 tracked never-open files — which it will receive anyway, because they are in the clone.** See §8.

### 7.3 Permanently lost — concrete

The cold-restore drill already measured this loss on this repository. `evals/records/cold-restore-drill-2026-08-26.md:95` records that `AGENTS.md` INITIATE step 2 and the `fix_plan` header both route a resuming mind through `~/Work/Libration Docs/1_Truth/CONTINUITY_CHARTER.md` §I *before* `fix_plan` — and that this step is **"incompletable from this repo alone by design."**

Not reconstructible from the repository, per that record: the halt inventory · the per-turn liturgy detail · ROUTE-DON'T-HALT · the DONE definition · the cost discipline · the full Current Goal · `2_Internal.md` · `5_Initiation.md` · the witness charters · `1_Truth/audits/flags.md` · and every vault decision record the banners cite by sha (`f17bd89`, `1ffb943`, `03b503f`, …), including THE HANDOFF's full text — the repo carries only its summary.

TRAVELING mode (E8.1) is the designed lawful fallback and **is complete in-repo** — so a cloud agent can orient lawfully. The measured residue is narrow and real: *"a month of goal drift, if any, is invisible."*

**The single capability most clearly lost: the founder's ratification ceremony — above all a §22 re-seal.** `check_pins.py:68-73` requires the founder to seat the number **by his own hand in the vault's §18 Registry**, repo-keyed to `librationhq/platform`, in the same act that lands the block change — *never a delegate, never an envelope.* A cloud agent cannot perform, complete, or even witness that act. Concretely, these become impossible in a cloud container:

- any **§22 block edit** (the acceptance oracle, the shard runner, `loop.sh`, the CI workflow, `.gitignore`) — the edit is landable, the re-seal is not, and an edit without its re-seal *"is the fork this pin exists to refuse"*;
- any **covenant or constitution amendment** (E9.3 actions, envelope-inadmissible forever);
- any **re-pin** of the Vision, contract, or floors shas;
- the **Gate A go word** — `GATE_A_OIDC_ROLE_ARN` is minted by a §IV-A `tofu apply` and seated by his hand; and every Secrets Manager **value** enters by his hand under `DEPLOY_RUNBOOK §II.3`;
- every **sitting and council** whose working sheet is in the never-open set: `THE_RULING_SITTING`, `THE_ROAD_SITTINGS`, `THE_STOP_COUNCIL`, `THE_HOUR_COUNCIL`, `DEPLOY_COUNCIL`, `GATE_A_REVIEW_SHEET`, `TRANCHE_2_REVIEW_SHEET`.

Note the asymmetry, because it is the useful part: **everything lost is a founder act or a ceremony. Nothing lost is a build step.** The loop runs; the covenant's hands do not reach.

---

## 8. The tension — named, not resolved

**Tension 1 — the never-open set is already in the clone.**
The covenant says an agent may never open `sheets/` or `exchange/founder-lane/`. Git says all 37 files travel with every clone. Today that gap is closed by the founder's instruction to a local agent he is watching. A cloud container widens the same gap without changing it: the material is on a remote host, in a checkout, readable by any process in that container, and the only thing standing between it and the model's context is the instruction. **The covenant currently holds by discipline, not by boundary.** Closing it mechanically would mean either removing those 37 files from the repo (they would stop being where the campaign's own tooling and prose cite them) or splitting the repository — both are real costs, and neither is mine to pick.

**Tension 2 — "self-contained" and "the covenant holds" pull in opposite directions, and only one direction is forbidden.**
The repository is *already* self-contained where it matters mechanically: zero vault reads, zero secrets to run the gate, the §22 manifest deliberately mirrored in-repo *because CI has no vault*. What is not self-contained is **orientation and ceremony** — the continuity charter, the current goal, the witness charters, the §18 Registry. Making *those* self-contained would require copying hold-close vault material into a repository with a public-cloud remote. `BOOK_VI` rule 2 forbids exactly that, in terms that admit no exception: hold-close content *"is NEVER quoted, paraphrased, or reproduced into this repository or your reports."*

So: **the remaining gap cannot be closed by making the repo more self-contained. Doing so would require moving protected material, and that is a covenant breach, not a refactor.** I am not proposing it, and it should not be costed as though it were free. The honest options are to accept TRAVELING mode's measured residue (goal drift invisible), or to keep the founder-hand acts on the founder's machine and let the cloud agent do only what the loop can do without him — which, on this measurement, is nearly all of the *building* and none of the *ratifying*.

**Tension 3 — the seal is not a barrier, and a cloud agent does not make it less of one.**
`check_pins.py` refuses the machine-barrier reading of its own seal in writing. A cloud agent with repo write access could move a §22 block and both constants in one commit and print green — exactly as a local agent could. Nothing about the cloud creates this; it is worth naming only so that "the seal protects us" is not offered as the reason a cloud agent is safe. The protection is review, and review is a human at a diff.

---

## Appendix — commands driven

All run read-only in `/Users/deepankerseth/Work/Libration AI Platform` at `3bf4f8a`.

```
git ls-files -- sheets | wc -l                          → 33
git ls-files -- exchange/founder-lane | wc -l           → 4
git ls-files | grep -i dossier | wc -l                  → 0
find crucible/DOSSIER -type f | wc -l                   → 0   (empty directory)
find . -iname '*ANSWERS*'                               → 1 (exchange/letter-drafts…, flagged)
git ls-files | grep -E '(^|/)\.env' | wc -l             → 0
git check-ignore -v .env                                → .gitignore:11:*.env
git log --all -- .env | wc -l                           → 0
git rev-list --all --objects | grep -E '\.env$'         → (none)
git grep -l "Libration Docs" | wc -l                    → 32   (53 line-hits)
git grep -o "1_Truth/" | wc -l                          → 242
grep -n "secrets\." .github/workflows/ai-code-gates.yml → (none)
python3 evals/check_pins.py                             → exit 0, all five rows ✓
grep -cE '^\s*\("' evals/run_evals.py                   → 9 gate rows
```

Boundary note: every count for `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `DOSSIER`, `ANSWERS`, and `.env` was produced by name-listing only. No content from any of them was read, quoted, or summarized in this report.
