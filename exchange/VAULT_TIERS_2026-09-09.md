# THE VAULT, TIERED — what travels with an agent, what never does, and why

*Phase 3 of the founder's four-phase order of 2026-09-08. His choice for Tier 0
was "accept as-is, with a written risk acceptance"; the classification below is
the hand's, resting on measurement recorded in `evidence/` and re-derivable from
the tree. Nothing in this file reproduces hold-close material; the vault is cited
by path only, per BOOK VI rule 2.*

## The measurement this rests on

On 2026-09-08 the hand swept every executable path in this repository —
`scripts/`, `evals/`, `tools/`, `packages/`, `db/`, `verifier/`, `infra/`,
`crucible/`, `.github/`, `Dockerfile`, `loop.sh` — for reads of
`~/Work/Libration Docs`. **None.** The one instrument that could reach the vault
deliberately does not: `evals/check_record.py` classes a cite under `1_Truth/` or
`2_Strategy/` as a vault cite and never walks it, saying so in its own comment.
The §22 seal is designed to work without the vault (`evals/check_pins.py`: the
number travels inside the enforcement root *because CI has no vault*).

What an agent needs to **run** the gate, counted: the clone, a Docker daemon, a
`SPINE_TEST_WORKER` id of its own, Python 3.12 and Node 22. **Zero secrets.** To
**land**: GitHub write auth. To make a **paid model call**: one provider key.
The full accounting, with every command that produced it, is
`evidence/cloud/VAULT-inventory.md` §3, §4 and §7.

## The three tiers

### Tier 0 — tracked in plaintext, protected by covenant

| path | files on `main` | read by CI or tests | protected by |
|---|---|---|---|
| `sheets/` | 33 | yes — the two whole-tree scans, `packages/spine/tests/test_fictional_register.py` and `test_corpus.py`, which read every tracked text file | `THE_HANDOFF.md` §2.2 never-open; `tools/session.py`'s `NEVER_OPEN` |
| `exchange/founder-lane/` | 4 | yes — the same two scans | the same |
| `exchange/letter-drafts-2026-09-03/founders-letter-answers-2026-09-03.md` | 1 | yes — the same two scans | this canon's word alone |
| `exchange/sealed-lane/` | 6 | yes — the same two scans | his in the §2.2 sense by his word of 2026-09-09; this canon's word until `NEVER_OPEN` carries it |

`exchange/sealed-lane/` is in the table because `evidence/cloud/VAULT-inventory.md`
§1.3 flagged it and nothing ruled on it: it carries the same four filenames as
`exchange/founder-lane/` plus `MANIFEST.sha256` and `ORIENTATION.md`
(`git ls-tree -r --name-only main exchange/sealed-lane/` → 6), and it is not in
`NEVER_OPEN`. On 2026-09-09 the founder ruled it his in the §2.2 sense — name it,
never open it — a ruling recorded in `exchange/RULINGS_2026-09-08.md`, which lands
in phase 4 together with the `NEVER_OPEN` entry. Until then the covenant is this
canon's; the hand has not opened it.

`sheets/` is **not** in the §22 sealed set (twelve paths, `tools/session.py`'s
`SEALED`); it is his in the stronger sense of §2.2 — the hand may name the files
and never open them. `infra/secrets.tf` is **not** Tier 0: it declares five
`aws_secretsmanager_secret` containers and no value. Its strings of 32 characters
or more were counted without being printed — `grep -cE '"[^"]{32,}"'` → 5, every
one on a `description =` line — and none is credential-shaped
(`grep -cE '"[^" /]{32,}"'` → 0); the file's own comment says there is no
`aws_secretsmanager_secret_version` in the tree, and `git grep` on `main` agrees.

These ship with every clone, including every throwaway clone a door or a dry run
makes. The rule that no hand opens them is **a covenant on the hand, not a
property of the bytes**: it binds agents that read this canon, and nothing else.

**The founder accepted this as-is on 2026-09-08**, for three reasons the hand
put to him. `sheets/` is read in CI by the two whole-tree scans, so encrypting it
means the CI runner holds the key — readable in CI anyway, only removed from
clones. The hand may never open his sheets (§2.2), so converting their bytes to
ciphertext is an act only his hand can perform. And an `age` key has no recovery:
material not sensitive enough to justify a key that must never be lost is better
left readable and covenant-bound.

**The risk, stated plainly.** Anyone who can clone the repository can read Tier 0
in full — today one person and the agents he directs; after phase 2, a GitHub
App and a CI runner as well. If the repository is made public, forked to a public
location, or a clone leaks, Tier 0 leaks with it. What reopens this: a second
human collaborator; a cloud agent with a persistent clone outside GitHub-hosted
runners; the founder judging any Tier 0 file to name a person whose exposure
would harm them.

### Tier B-agent — the secrets an agent may hold

Exactly three, all **GitHub Actions repository secrets**, all set by the
founder's own shell and never passed through a maker's — the three names
`.github/workflows/door.yml` reads, each at its configured-check
(`DOOR_CONFIGURED`, which needs all three) and at the one step that uses it. None
exists yet (`gh api repos/librationhq/platform/actions/secrets` → 0 on
2026-09-09), and the workflow is silent until all three do:

1. **The door identity's App ID** (`DOOR_APP_ID`) — an identifier, not a
   credential, held as a secret because the token action reads it beside the key.
2. **The door identity's private key** (`DOOR_APP_PRIVATE_KEY`) — read by
   `actions/create-github-app-token`, minted into a one-hour installation token,
   never exported to a step.
3. **A model key** (`ANTHROPIC_API_KEY`) — read by the door's `Judge` step,
   passed to the spine's provider seam, never printed.

There is no fourth. An agent that lands needs GitHub write auth, and in CI that is
the workflow's own token; on the founder's machine it is his keychain. **No
OIDC role, no AWS credential, and no Secrets Manager read is granted to any
agent, and this file exists partly to say so** — the earlier plan for this phase
was a federated role letting cloud agents read the runtime vault, and the
measurement above is why that plan was wrong: it would have handed agents the
one class of thing `VAULT-inventory.md` §7.2 lists as *must never receive*.

### Tier B-runtime — the product's secrets, behind Gate A

The five containers `infra/secrets.tf` declares — session secret, provider key,
database URL, tenant id, page base URL — are the **product runtime's**, read by
App Runner's instance role and Fargate's task-execution role, and by the deploy
role for exactly one of them (the DSN, for migration). Their path is already
designed: GitHub Actions OIDC → `aws_iam_role.deploy` → Secrets Manager, trusting
only `repo:<this repo>:ref:refs/heads/main`. **None of it is applied**, by
construction: `infra/gate.tf` makes `apply` fail on every machine with every
credential until the founder deletes its validation block in the §IV-A act
itself; every value enters by his hand; and `deploy-gate-a.yml` no-ops until his
hand seats the role's ARN. That is Gate A, it is his go word, and this phase does
not touch it.

### Never travels

`~/Work/Libration Docs` — above all `2_Internal`, `5_Axis`, `2_Business`,
`3_Data_Governance` — is cited by path and never reproduced. `.env` and `*.env`
are gitignored and untracked. No `aws_secretsmanager_secret_version` may ever be
added to `infra/`. **Everything a cloud agent permanently lacks is a founder act
or a ceremony — the §22 re-seal, a covenant amendment, the Gate A go word, the
sittings whose sheets are in the never-open set. Nothing it lacks is a build
step.**

## What this settles for the buildout

An agent running the campaign loop on a cloud runner needs the clone, Docker, its
own worker id, and — only if it is the door — the three Actions secrets above. It
needs no key to the vault, and it must not be given one. The maker ≠ checker
mechanism of phase 2 is what stands in for the founder's presence when he is not
there; the vault stays where it is, in his hands.
