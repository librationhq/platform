# RECORDS DOOR — pull request #141 (vault tiers, phase 3)

**Door:** Claude Opus 5 (`claude-opus-5[1m]`), reasoning effort **high**, dispatched as an
independent records door under `THE_HANDOFF.md` §4.7. I made none of this landing.

**Object:** `librationhq/platform` pull request **#141**, head
`ba8658f7778deb661800893788d1d5e7bb2468f4`, base `dac8ebffa53b77f8cecb8eda3e356a31ef1e9f2f` (`main`).
**Read-only clone:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/records-door-141-clone`
(`git fetch origin pull/141/head`). The working repository at
`/Users/deepankerseth/Work/Libration AI Platform` was never checked out, edited or committed by me.

**Written as I went (§4.10), checkpointed after each check.**

---

## 0 · The shape as derived, not as claimed

```
$ git diff --name-status dac8ebf..ba8658f
```
13 paths — **9 A, 4 M** — matching the pull request's own `files` array
(`gh pr view 141 --json files`) path for path and count for count:

| status | path | +/− |
|---|---|---|
| M | `evidence/README.md` | 13/3 |
| A | `evidence/cloud/ALLOWED-inventory.md` | 854/0 |
| A | `evidence/cloud/KNOW-inventory.md` | 384/0 |
| A | `evidence/cloud/README.md` | 51/0 |
| A | `evidence/cloud/RUN-inventory.md` | 719/0 |
| A | `evidence/cloud/VAULT-inventory.md` | 245/0 |
| M | `evidence/doors/README.md` | 6/6 |
| A | `evidence/doors/banner-door-door-identity.md` | 1192/0 |
| A | `evidence/doors/records-door-139.md` | 657/0 |
| A | `evidence/doors/records-door-140.md` | 806/0 |
| A | `exchange/VAULT_TIERS_2026-09-09.md` | 130/0 |
| M | `fix_plan.md` | 91/0 |
| M | `session/HANDOFF_LOG.md` | 28/0 |

Total 5,176 insertions / 9 deletions — the same numbers the gate capture's commit line prints:
"`13 files changed, 5176 insertions(+), 9 deletions(-)`".

_(checks below)_

---

## CHECK 1 — Shape · **PASS**

**`fix_plan.md` is append-only.** `git diff --numstat dac8ebf..ba8658f -- fix_plan.md` → `91	0	fix_plan.md`:
**zero deletions**. I did not stop at the numstat: I walked base against head line by line and
every one of the base's **19,953** lines is present in head, in order, with **0** missing
(head = 20,044 lines). `difflib.SequenceMatcher` over the two returns **exactly one**
non-equal opcode — `insert` of 91 lines at head index 17 — so nothing anywhere else in the
file moved.

**One contiguous blockquote directly under the only `## Now`.** The file has exactly one
heading beginning `## Now` (head line 17, `## Now (top unchecked item = next pass's work)`).
The inserted 91 lines are: one blank, then **89 consecutive lines every one of which begins
with `>`**, then one blank. Non-blockquote, non-blank lines inside the block: **0**. Blank
lines inside the block: **0** (the two blanks are the block's own outer edges). So it is one
blockquote, unbroken, directly beneath the anchor.

**One appended `session/HANDOFF_LOG.md` entry.** Same method: exactly one non-equal opcode,
`insert` at head index 101 of 28 lines, at the end of the file — `---`, blank, then
`## 2026-09-09T17:55:55+0530 · claude-code · landing`. `## ` headings go from **3** to **4**.
Zero deletions.

**`evidence/doors/README.md` re-derived — I counted the directory and re-added the table myself.**
`git ls-tree --name-only ba8658f evidence/doors/` → 38 entries, **37** excluding `README.md`.
The file's line "**37 files, measured 2026-09-09.**" holds. I then re-assigned every one of the
37 names to the five kinds from the directory listing and compared with the table:

| kind | table claims | names the table lists | my count from the directory |
|---|---|---|---|
| records doors | 12 | 12 | 12 |
| banner doors | 14 | 14 | 14 |
| code doors | 4 | 4 | 4 |
| cold exams | 4 | 4 | 4 |
| architecture doors | 3 | 3 | 3 |

Union of the five lists: **37 names, 37 unique**. Set difference in both directions against the
directory: **empty** — no name listed that is not a file, no file that is not listed. The
arithmetic line "**12 + 14 + 4 + 4 + 3 = 37.**" is true, and (unlike a sum, which is not a check)
so is the population. The declared-hand split in the opening paragraph also closes:
"of the 37 files, **10 were written by the door itself**" + "**10 are the coordinator's record**"
(the parenthesis names exactly 10) + "**17 were landed by earlier landings**" = 37.

**The diff touches exactly the expected paths and nothing else** — the 13 of §0, no more.

_Advisory 1 (non-blocking)._ The `10 were written by the door itself` group now includes the
three reports this landing adds, whose bytes live in the coordinator's own build directory
(`build/identity/doors/`) and were copied from there into `evidence/doors/`. The README says so
of itself — "**each entry is the coordinator's claim about its own hand, and a door may check any
of them by opening the file**" — so the claim is disclosed, not hidden; I record it because
"written by the door itself" and "carried by the coordinator's hand" are both true of these three
and only the first is counted.

---

## CHECK 2 — The doored files are the doored bytes · **PASS**

**The banner in `fix_plan.md` is the doored banner.** I unwrapped the 89 blockquote lines
(strip `^> ?`, keep the line breaks) and compared, whitespace-flattened, against
`build/banner-vault-as-doored.txt`: **equal**. They are not byte-equal — the snapshot is
13 unwrapped paragraphs, the blockquote is hard-wrapped at ~76 columns — but both are
**5,846 bytes**, so the wrapping substituted whitespace one-for-one and added or dropped none.

**The sha the banner door reported in its ROUND 4.** `build/vault/doors/banner-door-vault.md`
ROUND 4 states "**sha256:** `da629cf2cb9ec99a5a90f99af3abd6e28db5175f1109d8f4862ae0175903b1e5`"
and "**bytes:** `5846`". I hashed the snapshot myself:
`da629cf2cb9ec99a5a90f99af3abd6e28db5175f1109d8f4862ae0175903b1e5`, 5,846 bytes — **equal**.
`build/banner-vault.txt` (the live object) hashes the same and is byte-identical to the
snapshot, so the object has not moved since the verdict. That report's rounds are
`ROUND 1 VERDICT — BANNER REFUSED`, `# ROUND 2`, `# ROUND 3`, `# ROUND 4` — **four** — and its
`tail -1` is `BANNER SAFE`.

**The three carried door reports are `cmp`-identical to `build/identity/doors/`:**

```
cmp build/identity/doors/banner-door-door-identity.md  evidence/doors/banner-door-door-identity.md  → identical
cmp build/identity/doors/records-door-139.md           evidence/doors/records-door-139.md           → identical
cmp build/identity/doors/records-door-140.md           evidence/doors/records-door-140.md           → identical
```

**The canon and the four inventories are `cmp`-identical to `build/vault/pkg/`** — and so are
the other two staged files under it, which I checked rather than assume:

```
cmp build/vault/pkg/exchange/VAULT_TIERS_2026-09-09.md    exchange/VAULT_TIERS_2026-09-09.md    → identical
cmp build/vault/pkg/evidence/cloud/ALLOWED-inventory.md   evidence/cloud/ALLOWED-inventory.md   → identical
cmp build/vault/pkg/evidence/cloud/KNOW-inventory.md      evidence/cloud/KNOW-inventory.md      → identical
cmp build/vault/pkg/evidence/cloud/RUN-inventory.md       evidence/cloud/RUN-inventory.md       → identical
cmp build/vault/pkg/evidence/cloud/VAULT-inventory.md     evidence/cloud/VAULT-inventory.md     → identical
cmp build/vault/pkg/evidence/cloud/README.md              evidence/cloud/README.md              → identical
cmp build/vault/pkg/evidence/README.md                    evidence/README.md                    → identical
```

`build/vault/pkg/` holds **10** files; **10 of 10** are byte-identical to their landed
counterparts at `ba8658f`. Nothing was staged from the package that the package does not hold,
and nothing in the package was altered on its way in.

---

## CHECK 3 — Banner facts and attributions · **PASS** (2 COULD NOT VERIFY, hedged; 4 advisories)

I ran `python3 build/fill-banner-vault.py` **without `--write`** (it wrote nothing; the two
`__pycache__` directories under `build/` are dated Sep 5 and predate this run — the script imports
no local module). It prints each measurement beside the command that produced it. I checked every
value it printed against the tree at `ba8658f` and, where the claim is live, against the API.

### The numbers, re-derived

| banner sentence | script's marker · command | my own measurement | verdict |
|---|---|---|---|
| "9 files are added" | `ADDED` — staged files absent from main | `git diff --name-status` → 9 `A` | ✓ |
| "4 inventories and their README under `evidence/cloud/`" | `INVENTORIES` 4, cloud files 5 | 4 `*-inventory.md` + `README.md` | ✓ |
| "3 door reports … (`banner-door-door-identity.md`, `records-door-139.md`, `records-door-140.md`)" | `NEWDOORS` 3, `DOORNAMES` | those exact 3 names | ✓ |
| "1 tracked file is rewritten (`evidence/README.md`)" | `EDITED` 1, `EDITEDNAMES` | 1 — scoped to the package; the other 3 `M` paths are named separately in the same sentence | ✓ |
| "**13 paths in all.**" | `TOTALPATHS` = pkg + 3 | 13 in the diff, 13 in the PR's `files`, "staged 13 path(s)" in the capture | ✓ |
| "the §22 sealed set, which is twelve other paths" | — | `tools/session.py`'s `SEALED` has **12** entries, none under `sheets/` or either lane | ✓ |
| "`sheets/` (33 files)" | `SHEETS` 33 | `git ls-tree -r --name-only ba8658f sheets/` → 33 | ✓ |
| "`exchange/founder-lane/` (4 files)" | `FOUNDERLANE` 4 | → 4 | ✓ |
| "`exchange/sealed-lane/` (6 files …)" | `SEALEDLANE` 6 | → 6 | ✓ |
| "the same four names as the founder's lane plus a manifest and an orientation" | — | `comm -3` of the two basename sets: right column is exactly `MANIFEST.sha256`, `ORIENTATION.md`; left column empty | ✓ |
| "one letter-answers file" | — | `exchange/letter-drafts-2026-09-03/founders-letter-answers-2026-09-03.md` — exactly one file matches | ✓ |
| "it declares 5 containers and no value" | `SECRETS` 5 | `grep -c '^resource "aws_secretsmanager_secret" '` → 5; `aws_secretsmanager_secret_version` in the whole tree at `ba8658f` → **0 resource occurrences** (every hit is prose forbidding it) | ✓ |
| "its 5 strings of 32 characters or more are all `description` fields" | `LONGSTRINGS` 5 | 5 lines match, counted and **not printed** here | ✓ |
| "none is credential-shaped (`grep -cE '\"[^\" /]{32,}\"'` → 0)" | `CREDSHAPED` 0 | → 0 | ✓ |
| "Exactly three … of which **0** exist today" | `ACTIONSSECRETS` (live `gh api`) | `gh api repos/librationhq/platform/actions/secrets` → `{"names":[],"total":0}` — **live, by me** | ✓ |
| "the 3 distinct names `.github/workflows/door.yml` reads" | `DOORSECRETNAMES` 3 | `DOOR_APP_ID`, `DOOR_APP_PRIVATE_KEY`, `ANTHROPIC_API_KEY` — 3 distinct | ✓ |
| "each at its configured-check and at the one step that uses it … There is no fourth." | — | each name appears **exactly twice**: all three in the `DOOR_CONFIGURED` expression (`door.yml:61`), then `ANTHROPIC_API_KEY:104`, `DOOR_APP_ID:131`, `DOOR_APP_PRIVATE_KEY:132`. No fourth name | ✓ |
| "the tree holds 228 today" | `EVIDENCEFILES` 228 | `git ls-tree -r --name-only dac8ebf evidence/` → 228 | ✓ |
| "`wc -l < manifest.tsv` → 156" | `MANIFESTROWS` 156 | 156 rows | ✓ |
| "It said … *must return 163*" | — | `git show dac8ebf:evidence/README.md` carries `return **163**:` on a `-` line of this diff | ✓ |
| "**37 files** / 12+14+4+4+3" (`evidence/doors/README.md`) | `DOORSAFTER` 37 | re-derived in CHECK 1 from the directory, both as a total and per kind | ✓ |

**Universals, each tested against its whole population, not a sample:**

- *"every executable path in the repository was swept … and found none"* — I swept the whole tree
  myself (`grep -rIl "Libration Docs"` over every file, then narrowed to `.py .sh .js .ts .tsx .yml
  .yaml`). **Population, not sample.** See Advisory 2.
- *"which read every tracked text file"* (the two scans) — `test_fictional_register.py` carries
  `_SKIP_SUFFIX = (".pyc", ".sha256")`. See Advisory 3.
- *"There is no fourth"* (secret names in `door.yml`) — I enumerated every `secrets.X` in the file,
  not the three the banner names: the set is exactly those three.
- *"No OIDC role, no cloud credential and no Secrets Manager read is granted to any agent"* —
  tested against **all** of `.github/workflows/*` and **all** of `infra/*.tf`. See Advisory 4.
- *"No §22-sealed path"* — tested by intersecting the 13 changed paths with the full `SEALED` list:
  **empty**.

### The code the banner quotes, opened

- *"`evals/check_record.py`, deliberately never walks it and says so in its own comment"* — the file
  says, at the vault branch: "`# a VAULT cite: its target lives in ~/Work/Libration Docs, which`
  / `# this index deliberately never walks (the reproduction wall).`" **CONFIRMED, verbatim.**
- *"the §22 seal travels inside the enforcement root *because CI has no vault*"* — `evals/check_pins.py`
  says "`because CI has no vault: the number must travel inside the enforcement root or`".
  **CONFIRMED, and the banner's phrase is the code's own.**
- *"Python 3.12 and Node 22"* — `ai-code-gates.yml` pins `python-version: "3.12"` and
  `node-version: "22"`. **CONFIRMED.**
- *"read by App Runner's and Fargate's roles and, for the DSN alone, by the deploy role"* —
  `infra/iam.tf`: `apprunner_instance` and `task_execution` each get
  `secretsmanager:GetSecretValue` on `values(local.spine_env_secrets)` (all five); the deploy
  document gets it on `[aws_secretsmanager_secret.database_url.arn]` alone, under the comment
  "`# The migrate step's credential: READ exactly one secret - the DSN.`" **CONFIRMED, exactly.**
- *"trusting only this repository's `main`"* — `deploy_trust`'s `sub` condition is
  `["repo:${var.github_repository}:ref:refs/heads/main"]`. **CONFIRMED.**
- *"**applied by nothing**: `infra/gate.tf` fails every `apply` … until the founder deletes its
  validation block"* — `gate.tf`'s `gate_a_go` has no default and the condition
  `var.gate_a_go != var.gate_a_go`, false for every string. **CONFIRMED; the mechanism is real,
  not a convention.**
- *"this landing does not touch it"* — no `infra/` and no `.github/` path is among the 13.
  **CONFIRMED.**

### The four carried-report attributions, each read from the report's own text

| banner sentence | the source's own bytes | verdict |
|---|---|---|
| "`banner-door-door-identity.md` lands here, **three rounds ending SAFE**" | headings `ROUND 1 VERDICT — BANNER REFUSED`, `# ROUND 2`, `# ROUND 3`; `tail -1` = `BANNER SAFE` | ✓ three, ending SAFE |
| "`records-door-139.md` … **it refused** the door landing's first pull request, **which closed unmerged**" | that report's `tail -1` = `RECORDS REFUSED`; `gh pr view 139` → `state CLOSED`, `mergedAt null` | ✓ both halves |
| "`records-door-140.md`, the report that cleared the re-land, #140: **six checks passed, seven advisories, none blocking, RECORDS SAFE**" | that report marks `§4.7.1`…`§4.7.6` each **PASS**; its summary reads "Seven advisories are recorded above. **None of them blocks**"; `tail -1` = `RECORDS SAFE` | ✓ all four claims |
| the banner door's own rounds | **not carried** — `banner-door-vault.md` is not among the 13 paths; the banner cites it by verdict only, and the landed text names no round of it | ✓ correct handling |

### COULD NOT VERIFY — the founder's word, hedged, and where the record lands

Two banner sentences rest on the founder's word and **cannot be verified against this repository
or GitHub by me**:

1. *"This is phase 3 of the founder's **four-phase order of 2026-09-08**"* and *"**The founder
   accepted this as-is on 2026-09-08**, on three grounds the hand put to him"*.
2. *"**ruled his in the §2.2 sense by his word of 2026-09-09**"* (the sealed lane), and
   *"under **ruling 3**"*.

`exchange/RULINGS_2026-09-08.md` — the file the canon itself names as the record of the 2026-09-09
ruling — **is not in the tree at `ba8658f`**: the rulings files present are `RULINGS_2026-09-02.md`,
`RULINGS_2026-09-03.md`, `RULINGS_2026-09-05.md`. The canon discloses exactly this, in its own
words: "a ruling recorded in `exchange/RULINGS_2026-09-08.md`, **which lands in phase 4** together
with the `NEVER_OPEN` entry. Until then the covenant is this canon's; the hand has not opened it."
**So the record of both the 2026-09-08 order and the 2026-09-09 ruling lands in phase 4, not here —
I say so rather than treat the gap as a defect of this landing.**

I carry the banner door's hedge verbatim rather than restating it. On the three grounds it wrote
"**CONFIRMED as an inference from the quoted rule**, with one tension named for the record: the same
paragraph says CI *scans* the files lawfully, so what the rule forbids is the hand's act, not every
process that reads." And on the attribution bar: "`3_Engineering.md:515` sets the campaign's own bar
for attributing a sentence to the founder (\"resolves to a committed record\"), **which this does not
yet meet on `main`**." That is the state I found, unchanged.

The one document that *is* the record of what was put to him,
`build/vault/TIER0-RISK-ACCEPTANCE.md`, is dated 2026-09-08 and reads "**The founder's choice,
2026-09-08:** accept as-is, with a written risk acceptance." It is in the campaign workspace, not
in the landing. See Advisory 5.

### The strip rule, applied by me to all seven paragraphs

I read every sentence of the banner asking whether it narrates the coordinator's conduct, a draft's
history, or a door's refusal as process. **None does.** The two that I weighed and cleared:

- *"`records-door-139.md` lands too: it refused the door landing's first pull request, which closed
  unmerged; ruling 3 says all of it lands."* — this is a door's **verdict** and a **GitHub fact**
  (`state CLOSED`, `mergedAt null`), which is why the file exists. It is not the refusal narrated
  as process. (The banner door reached the same place after cutting a clause: its R6 entry reads
  "the clause is gone: *\"it refused the door landing's first pull request, which closed
  unmerged; ruling 3 says all of it lands\"* — what the report found, and a GitHub fact".)
- *"An earlier plan for this phase was a federated role letting cloud agents read that vault; the
  measurement is why the plan was wrong"* — a fact about the **order's own scope**, sourced to
  `TIER0-RISK-ACCEPTANCE.md` ("A cloud agent reaches it through GitHub Actions OIDC → an IAM role
  scoped to that agent … That is phase 3's build"), not a draft's editorial history. **It stays.**

No sentence in the landed `evidence/doors/README.md` diff adds such narration either: the sentence
about three refused drafts is present **verbatim on `main`** in the `-` line and carried forward
unchanged; only the counts moved.

### Advisories from CHECK 3

_Advisory 2 (non-blocking) — "swept for reads … and found none" is true of reads of vault
**content**, and one executable path does **test** a vault path._
`.claude/hooks/libration-initiate.sh` (tracked) sets `VAULT="$HOME/Work/Libration Docs"` at line 11
and at line 42 evaluates `[ -f "$VAULT/1_Truth/5_Initiation.md" ]`, then tells the *reader* to open
that file. It never opens vault bytes itself, so "reads … found none" holds on the strict reading;
it is not true that no executable path touches the vault path. The landing already discloses this
in its own inventory, which I quote rather than paraphrase: `evidence/cloud/KNOW-inventory.md` §6
lists it as kind 3, "**The boot hook, which degrades by design.**", and prints its TRAVELING-mode
output. Disclosed, and correctly, in the very files this landing adds.

_Advisory 3 (non-blocking) — "the two whole-tree scans … which read every tracked text file" is
5-of-6 for one lane file under one of the two scans._
`packages/spine/tests/test_fictional_register.py` carries `_SKIP_SUFFIX = (".pyc", ".sha256")`, so
`exchange/sealed-lane/MANIFEST.sha256` is read by `test_corpus.py` only. The banner door found the
same and left it advisory in its own words: "**`exchange/sealed-lane/MANIFEST.sha256` is read by one
scan, not two** — the register's `_SKIP_SUFFIX` excludes `.sha256`." The Tier 0 table's subject is
the four *paths*, every one of which is read by both scans at directory level, so the row is not
false; the file-level exception is worth the record.

_Advisory 4 (non-blocking) — an OIDC role shape does exist in the tree; it is inert, and the banner
says so two sentences later._
`.github/workflows/deploy-gate-a.yml` uses `aws-actions/configure-aws-credentials@v4` at `:67` and
`:112` with `role-to-assume: ${{ vars.GATE_A_OIDC_ROLE_ARN }}`, under `permissions: id-token: write`.
I checked the live API myself: **0 Actions variables and 0 environments** on the repository, so
`GATE_A_OIDC_ROLE_ARN` is unset and every acting job no-ops; the trigger is `workflow_dispatch: {}`
with the comment "`# ONLY. Never on push.`". The banner's next-but-one sentence names the wiring
("a path already designed as GitHub OIDC → `aws_iam_role.deploy` → Secrets Manager … and **applied
by nothing**"), so the two sentences are consistent when read together. A reader who takes the bold
sentence alone would be surprised by the file. The banner door reached the same reading —
"**CONFIRMED, with the wiring named**" — and kept its own note: "**`deploy-gate-a.yml` does contain
`aws-actions/configure-aws-credentials`.** Inert (`vars.GATE_A_OIDC_ROLE_ARN` unset,
`workflow_dispatch` only)".

_Advisory 5 (non-blocking) — the document that records what was put to the founder does not land._
`build/vault/TIER0-RISK-ACCEPTANCE.md`'s own body says "It lands so the decision is a record and not
a recollection", and it is not in `build/vault/pkg/` nor among the 13 paths. Its header explains
why — "**SUPERSEDED 2026-09-09 by `exchange/VAULT_TIERS_2026-09-09.md`, the canon that lands.** …
Kept unedited below as the record of what was put to the founder" — and names the four claims of its
own that were refuted, including the false one the banner correctly does **not** repeat (that
`sheets/` is §22 sealed; it is §2.2 never-open, and I confirmed `SEALED` does not contain it). The
banner's ground 2 is the cured statement, not the draft's. So the landed text is right and the
unlanded draft is marked; the gap is that the founder's acceptance still "resolves to a committed
record" nowhere on `main`. The banner door left the same open note: "**`TIER0-RISK-ACCEPTANCE.md`
does not land** although its own first paragraph says *\"It lands so the decision is a record and
not a recollection.\"*".

---

## CHECK 4 — Commit = PR · **PASS**

- **Subject ≡ title.** `git log -1 --format=%B ba8658f`'s first line and
  `gh pr view 141 --json title` are **byte-equal**, 159 bytes.
- **Commit body ≡ PR body.** Not merely modulo trailers — **byte-identical, 2,552 bytes each**,
  trailers included. (The PR body carries the trailers too, so the "modulo" allowance was not
  needed.)
- **Trailers present**, both, on their own lines at the end:
  `Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>` and
  `Claude-Session: https://claude.ai/code/session_01YFfPWDSsYgctqBHAZnwTs1`.
- **The commit is the generated message.** `build/land-msg-vault.txt` — the file
  `build/fill-banner-vault.py` writes from `build/land-msg-vault-draft.txt` — has the same subject
  and the same body-minus-trailers as the commit, so nothing was retyped between generation and
  landing.

---

## CHECK 5 — Nothing of the founder's · **PASS**

- **No `⌁`/`⚑` moved or filled.** The diff has exactly **9** deleted lines, and `⌁`/`⚑` on a `-`
  line: **0**. The 9 marks that appear anywhere in the diff are all on `+` lines **inside the
  carried door reports**, where the doors of #139/#140 wrote their own mark counts (e.g.
  "`Zero \`⌁\`/\`⚑\`.`", "`\`⌁\` on a \`-\` line: **0**.`"). No blank is filled.
  *Control, so this is not a false zero:* the same instrument finds marks elsewhere in the same
  tree — `git grep -c '⌁' ba8658f -- sheets/` → `sheets/BOOK_DELTAS_FOR_RATIFICATION.md:4` and
  siblings; `git grep -c '⚑' ba8658f` → `A45_NOTICE_TEMPLATES.md:8` and others. My grep can see
  these characters.
- **No sealed path touched.** Intersecting the 13 changed paths with the **twelve** entries of
  `tools/session.py`'s `SEALED`: **empty**.
- **Nothing under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`** — nor
  `crucible/ANSWERS*`, `DOSSIER`, `.env`, or `infra/`: **0 of the 13** paths match any of them.
  I opened none of those files; the names above come from `git ls-tree`, which the rules allow.
- **No credential or person-data value in the diff — the fact only.** I did not screen this with a
  regex of my own; I ran the repository's own instrument on the clone at `ba8658f`:

```
$ SPINE_TEST_WORKER=735 python3 -m unittest \
      packages.spine.tests.test_fictional_register packages.spine.tests.test_pii
Ran 26 tests in 19.594s

OK
```

  **`OK`, 26 tests, worker 735** — the same pair the gate runs as `pii-lint`. No database suite was
  run.

---

## CHECK 6 — The capture · **PASS** (1 advisory)

§4.7.6 judges the capture that opened the pull request. That is
`captures/land-capture-vault-3.txt` — the GREEN run. `land-capture-vault.txt` and
`land-capture-vault-2.txt` are two earlier runs of the same window on the same tree that went RED;
both are kept, and I judge them below rather than take them on the coordinator's word.

**The GREEN capture, against §4.7.6's five requirements:**

| requirement | measured | verdict |
|---|---|---|
| exactly one complete run | `== land: THE LANDING CONTROL (MX-06) ==` **once**; `-- 1 · derived from the tree` **once**; steps 1 → 6 each appear once, in order | ✓ one run |
| `== RESULT: GREEN ✅ ==` exactly once | `grep -c '^== RESULT:'` → **1**, and it is the GREEN line (line 445) | ✓ |
| `BINDING HOLDS` exactly twice | **2** — `-- 3 · before verification · BINDING HOLDS` and `-- 4b · after verification · BINDING HOLDS`, both reading "working tree ≡ index, except the 0 declared held path(s)" | ✓ |
| the `pull/141` line | "`pr      https://github.com/librationhq/platform/pull/141`" | ✓ |
| index tree ≡ `<commit>^{tree}` | capture: "`-- 4 · verifying · index tree 1356af9630a97fda947218fa9dc7ea0b92917d52`"; `git rev-parse ba8658f^{tree}` → `1356af9630a97fda947218fa9dc7ea0b92917d52` | ✓ **equal** |

**Staged paths and numstat match the pull request's.** The capture's `-- 1` block lists 13 `stage`
lines and `-- 2 · staged 13 path(s)`; those 13 names are, path for path, the 13 in
`gh pr view 141 --json files`. Its commit line reads "`13 files changed, 5176 insertions(+), 9
deletions(-)`"; summing my own `git diff --numstat dac8ebf..ba8658f` gives **5,176 / 9**. The
capture's nine `create mode 100644` lines are exactly the nine `A` paths. Nothing was staged that
the pull request does not carry, and nothing carried that was not staged.

**The two RED runs, judged against the captures rather than taken on the account.**

| | run 1 (`…-vault.txt`) | run 2 (`…-vault-2.txt`) | run 3 (`…-vault-3.txt`) |
|---|---|---|---|
| complete runs in the file | 1 | 1 | 1 |
| `== RESULT:` lines | 1 (RED) | 1 (RED) | 1 (GREEN) |
| `BINDING HOLDS` | 1 | 1 | 2 |
| `-- 4 · verifying · index tree` | `1356af96…` | `1356af96…` | `1356af96…` |
| dirty paths staged | 9 | 13 | 13 |

- **The index tree is the same 40-character sha in all three**, and equal to `ba8658f^{tree}`. The
  tree the gate verified in the two RED runs is byte-for-byte the tree that landed. That is the
  claim worth having, and it holds.
- **One `BINDING HOLDS` in each RED run, not two, is correct**: the second is printed at step 4b,
  *after* verification, which a RED run never reaches. The counts are consistent with the runs
  ending where they say they ended, and nothing was committed or pushed in either — neither file
  contains a step 5 or 6 line.
- **The failure is a resolver error, not a defect of this landing.** In both RED runs the single
  failing gate is `• gate: spine-statespec  $ python3 evals/statespec_shards.py`, and the error is
  identical: `socket.gaierror: [Errno 8] nodename nor servname provided, or not known`, raised
  inside `socket.getaddrinfo` — **one** error each (`FAILED (errors=1)`), in shard 1 of 2, with
  shard 2 of 2 green both times (`58 modules  1098 tests  ✓`). A DNS resolution failure in
  `getaddrinfo` is not an assertion about the landing's bytes, and the landing's bytes touch no
  Python module at all: the 13 paths are Markdown.
- **Run 1 staged 9 paths, not 13, and still produced the same index tree.** Its `stage` list names
  `evidence/cloud/` as a *directory* rather than its five files; 9 named paths covering the same 13
  blobs, hence the identical tree. The capture that opened the pull request says 13, which is what
  §4.7.6 compares against the pull request, and it matches. No discrepancy survives.

_Advisory 6 (non-blocking) — the coordinator's replay is not in the record, and the GREEN capture
does not itself carry the test count._
On a pass the window prints only "`• gate: spine-statespec        $ python3 evals/statespec_shards.py`
/ `  ✓ pass`" — no per-shard line and no test total. So the GREEN capture records that the gate
passed; it does not record 2,140 tests. The account that shard 1 was replayed alone and both shards
concurrently under separate worker ids with 0 errors in 2,140 tests **has no capture on disk** —
`captures/` holds only the three vault files — so I mark that part **COULD NOT VERIFY** and do not
rely on it. What does corroborate the transient reading, independently of the coordinator, is CI:
the six statespec shards on `ba8658f` (`shard 1 of 6` … `shard 6 of 6`) are all
`completed | success` on GitHub's runners, on the pinned Python 3.12 — a different machine, a
different resolver, and a different oracle from the local gate. **The two REDs stand as transient
resolver failures on this reading, and I record the hedge rather than convert it to a finding.**

---

## §4.6 — the merge conditions, re-read at the end · **RECORDED, NOT DECIDED BY ME**

Read live at the close of this door's run, on `ba8658f7778deb661800893788d1d5e7bb2468f4`:

**1 · Check runs.** `gh api repos/librationhq/platform/commits/ba8658f…/check-runs` → `total_count:
10`, and **all ten are `completed | success`**:

| check run | status \| conclusion |
|---|---|
| `AI code review (advisory)` | completed \| success |
| `success-condition (the oracle)` | completed \| success |
| `console witnesses (vitest)` | completed \| success |
| `shard 1 of 6` … `shard 6 of 6` | completed \| success (all six) |
| `the door (libration-door)` | completed \| success |

*A discrepancy for the record, not for me to resolve:* `exchange/THE_HANDOFF.md` §4.6 as it stands
in this tree still says "The raw API shows **nine check runs**, every one `completed|success`" and
"`gh pr view … --json state,mergeStateStatus,reviews` reads exactly `OPEN` · `CLEAN` · `reviews=0`".
There are **ten** today; the tenth is `the door (libration-door)`, added by the landing that #141's
own carried reports document. My dispatch brief says ten. The condition's substance — every check
run green — is met either way, and I flag the stale number rather than choose between the texts.

**2 · `the door (libration-door)` — its judging steps did NOT run; they were skipped.** I read the
job's steps (`actions/jobs/102636101607`), not just its conclusion:

| # | step | result |
|---|---|---|
| 1 | Set up job | success |
| 2 | **Say so when the door is not yet configured** | **success — this is the step that ran** |
| 3–11 | checkout · setup-python · Install toolchain · Write the pull request body for the brief · **Judge** · Keep the transcript and the report whatever happens · Mint the door's token · **Post the verdict as the door's review** · The job is green only on SAFE | **all `completed/skipped`** |
| 12 | Complete job | success |

**It posted no review**, so there is no verdict of its to quote: `gh api …/pulls/141/reviews` → **0**,
and `…/issues/141/comments` → **0** (no comment from `libration-door` either). Its green is the
green of an unconfigured door announcing itself, exactly as the banner says — "the workflow staying
silent until all three exist" — and the live API agrees with the premise: **0 Actions secrets**. A
reader must not read that green as an independent judgment of #141.

**3 · `gh pr view 141`** → `state: OPEN`, `mergeStateStatus: CLEAN`, `mergeable: MERGEABLE`,
`reviews: 0`, `reviewDecision: ""`. §4.6 asks for `OPEN · CLEAN · reviews=0` for the protection as
it stands at this moment: **that is what it reads.**

The merge itself is a named human's act. This door does not merge and does not authorize a merge.

---

## The `evidence/README.md` edit, against `main`'s text

The brief asked me to drive this one hard, so I read both versions rather than the diff hunk alone.

- **What `main` said**, on a `-` line of this diff: "so pair it with a count — `find evidence -type
  f | wc -l` must / return **163**:". The number is wrong for any tree after the migration.
- **What lands**: "pair it with a count of the moved set — `wc -l < manifest.tsv` returns **156** —
  and never with a count of the whole directory: that was 163 when this migration landed and has
  grown with every landing since". I measured `wc -l < evidence/manifest.tsv` → **156**. ✓
- "An earlier version of this sentence said `find evidence -type f | wc -l` *must return 163*; **it
  returned 227 at `00864bf` on 2026-09-09**, and no number for the live tree is offered here."
  `git ls-tree -r --name-only 00864bf evidence/ | wc -l` → **227** (tracked files; a clean checkout
  of that commit has no untracked file for `find` to add). ✓ And the sentence keeps its promise:
  it offers no live number.
- "Two directories are not in the table above … `makers/` … and `cloud/`. **Each has its README.**"
  The table's rows are `captures/`, `doors/`, `briefs/`, `landings/` and `(root)` — `makers/` and
  `cloud/` are indeed absent. `evidence/` has six subdirectories at `ba8658f` (`briefs`, `captures`,
  `cloud`, `doors`, `landings`, `makers`) and **seven** `README.md` files — the root plus one in
  every one of the six. ✓
- The edit is **13 added, 3 deleted** lines and touches nothing else in the file: it removes a false
  number and adds the two directory names, which is what the banner claims of it.

---

## Verdict

| §4.7 check | result |
|---|---|
| 1 · Shape | **PASS** |
| 2 · The doored files are the doored bytes | **PASS** |
| 3 · Banner facts and attributions | **PASS** |
| 4 · Commit = PR | **PASS** |
| 5 · Nothing of the founder's | **PASS** |
| 6 · The capture | **PASS** |

**Six of six pass. Six advisories, none blocking:**

1. The `10 written by the door itself` group counts three reports whose bytes reached
   `evidence/doors/` by the coordinator's hand from `build/identity/doors/`; the README declares the
   split as a claim about its own hand and invites exactly this check.
2. "swept for reads … and found none" holds for reads of vault *content*; one tracked executable
   path (`.claude/hooks/libration-initiate.sh`) tests a vault path and directs a reader into it —
   disclosed in this landing's own `KNOW-inventory.md` §6.
3. "the two whole-tree scans … read every tracked text file" is 5-of-6 for the sealed lane under
   `test_fictional_register.py`, whose `_SKIP_SUFFIX` excludes `.sha256`. Directory-level row holds.
4. An OIDC role shape exists in `.github/workflows/deploy-gate-a.yml`; it is inert (0 repository
   variables, 0 environments, `workflow_dispatch` only) and the banner names the wiring two
   sentences later.
5. `build/vault/TIER0-RISK-ACCEPTANCE.md` says of itself "It lands" and does not land; its own
   SUPERSEDED header explains why and names the four claims of its own that were refuted.
6. The GREEN capture records `✓ pass` for `spine-statespec` without a test count, and the replayed
   shard runs are in no capture on disk — **COULD NOT VERIFY**; the six CI shards on `ba8658f`
   corroborate the transient reading independently.

**Two banner sentences are COULD NOT VERIFY, hedged and stated as such:** the founder's four-phase
order of 2026-09-08 with the three grounds of his acceptance, and his 2026-09-09 ruling on the
sealed lane behind "ruling 3". `exchange/RULINGS_2026-09-08.md` is not in the tree at `ba8658f`;
the canon says it "lands in phase 4", and **the record of both lands in phase 4, not here.** Until
then the attribution does not meet the campaign's own bar in `3_Engineering.md:515` ("resolves to a
committed record"), which the banner door also recorded and which I have not cured — I have only
verified that it is unchanged.

**No defect found.** Nothing in the diff moves or fills a founder mark, touches a sealed path, opens
a covenant-bound directory, or carries a credential or person-data value. The commit is the pull
request; the banner is the doored bytes; the capture's tree is the landed tree.

*Merge conditions are recorded above and are a named human's to act on, not this door's.*

RECORDS SAFE
