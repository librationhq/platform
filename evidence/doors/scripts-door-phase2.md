# SCRIPTS DOOR — phase 2, the door identity

Read-only review of `prove-on-throwaway.sh`, `flip-protection.sh`,
`rollback-protection.sh` and `manifest-form.html` against `RUNBOOK.md`,
`DESIGN.md`, `door-app-manifest.json`, and the landed
`.github/workflows/door.yml` + `tools/door.py` (main, `dac8ebf`).

Nothing was created, deleted, flipped or installed. Every live fact below came
from a GET. `bash -n` was run on all three scripts (all three parse).
`shellcheck` is not installed on this machine (`which shellcheck` → not found),
so no lint pass was possible.

**Measured state of `librationhq/platform` at review time (2026-09-09):**

```
$ gh api repos/librationhq/platform/branches/main/protection --jq 'keys'
["allow_deletions","allow_force_pushes","allow_fork_syncing","block_creations",
 "enforce_admins","lock_branch","required_conversation_resolution",
 "required_linear_history","required_signatures","required_status_checks","url"]
```

`required_pull_request_reviews` is **absent** (the key is not in the object;
`--jq .required_pull_request_reviews` → `null`). `enforce_admins.enabled` true.
`required_status_checks` = `strict: true`, `contexts: ["success-condition (the
oracle)"]`, **`checks: [{"context":"success-condition (the oracle)","app_id":15368}]`**.
`required_linear_history` true; `allow_force_pushes`, `allow_deletions`,
`block_creations`, `required_conversation_resolution`, `lock_branch`,
`allow_fork_syncing`, `required_signatures` all **false**. Rulesets: `[]` on the
repo, `[]` on `rules/branches/main`. Collaborators: exactly one —
`DeepankerSeth`, admin. No App is installed: `gh api orgs/librationhq/installations`
→ `{"total_count":0,"installations":[]}`. No `proof-passed.marker` exists. No
repo `librationhq/door-identity-proof` exists (404). `gh secret list` and
`gh variable list` on `platform` are both **empty** — none of the three secrets
exists yet, and `DOOR_MODEL` is unset.

---

## 1 · Does each script do what RUNBOOK.md says, in the RUNBOOK's order?

Broadly yes in shape, with two order contradictions that stop the sequence dead
and one that inverts the design's central property.

### 1.1 BLOCKING — the RUNBOOK deletes the private key before the hand's step that needs it

RUNBOOK line 50–54, the last of the founder's four steps:

> Then delete the downloaded `.pem` — the secret is its only lawful home:
> ```sh
> rm ~/Downloads/libration-door.*.private-key.pem
> ```

RUNBOOK line 56: *"Say "done" and the hand takes it from here."* Step 6 is then
the hand's. But `prove-on-throwaway.sh` line 26 refuses without the file:

```sh
: "${DOOR_APP_ID:?set DOOR_APP_ID}"; : "${DOOR_APP_PRIVATE_KEY_FILE:?set DOOR_APP_PRIVATE_KEY_FILE}"
```

and line 50 reads it:

```sh
gh secret set DOOR_APP_PRIVATE_KEY --repo "$REPO" < "$DOOR_APP_PRIVATE_KEY_FILE"
```

Following the RUNBOOK in order, the `.pem` is gone before step 6 runs. The
script cannot start. `DOOR_APP_PRIVATE_KEY_FILE` is never mentioned anywhere in
RUNBOOK.md (`grep -c DOOR_APP_PRIVATE_KEY_FILE RUNBOOK.md` → 0).

### 1.2 BLOCKING — the fix for 1.1 breaks the identity's stated invariant

RUNBOOK lines 4–6: *"**The App's private key must never pass through the hand's
shell**; that is the whole point of the identity."* DESIGN.md line 66: *"the key
is never on this laptop … the maker runs in a shell that has no path to it."*

`prove-on-throwaway.sh` requires **both** keys in the environment of whoever runs
it (lines 26–27) and step 6 is assigned to the hand. Either the founder keeps the
`.pem` and exports it to the hand (invariant broken, and now the key is also
copied into a second repository's Actions secrets), or the proof cannot run.
There is no third door here: the script must become a founder step, or the proof
must be redesigned so the hand never holds the key (e.g. the founder runs steps
1–3 of the script; or the proof repo's secrets are set by the founder's own shell
and the hand only reads `reviewDecision`).

### 1.3 BLOCKING — RUNBOOK step 3's installation scope defeats step 6

RUNBOOK step 3:

> **3. Install the App on `platform`.** *Install App → librationhq → Only select
> repositories → `platform`*. Installation id is not needed by the workflow; the
> official token action resolves it **from the repository**.

`prove-on-throwaway.sh` header lines 15–17 states the opposite requirement:

> Needs: the App installed on the org with access to all repositories OR to
> this one (the script installs nothing — the founder's step 3 decides scope)

The two cannot both hold. `door-identity-proof` does not exist at step-3 time, so
it cannot be picked in the "Only select repositories" list. With the installation
scoped to `platform` alone, `actions/create-github-app-token@v1` (door.yml line
127–132) has no installation to resolve on the throwaway; the step fails, no
review is posted, `reviewDecision` is `REVIEW_REQUIRED`, no marker. The proof
cannot pass as sequenced. Fail-safe (nothing bricks) but the founder's hand is
spent for nothing.

### 1.4 DEFECT — the proof does not prove the *landed* door

RUNBOOK step 5 lands `tools/door.py` and `.github/workflows/door.yml`; step 6 is
meant to prove them. The script copies from a local package:

```sh
cp "$PKG/tools/door.py" tools/
cp "$PKG/.github/workflows/door.yml" .github/workflows/
```

but takes the canon and the seam from the live checkout two lines later:

```sh
cp "$HOME/Work/Libration AI Platform/exchange/THE_HANDOFF.md" exchange/
cp -R "$HOME/Work/Libration AI Platform/packages/spine/understand" packages/spine/
```

Two sources of truth in one script. Checked: `diff pkg/tools/door.py "…/tools/door.py"`
and `diff pkg/.github/workflows/door.yml "…/.github/workflows/door.yml"` are both
byte-identical **today** (`dac8ebf` is the tip and the tree is clean). The defect
is drift, not a present mismatch. Take all four from the checkout.

### 1.5 ADVISORY — step 7 is inside step 6

RUNBOOK presents step 7 (test the rollback) as a separate step. The script runs it
inline at line 83 (`bash "$HERE/rollback-protection.sh" "$REPO"`), before the
marker. That is a fine implementation of the RUNBOOK's intent — but see §4.1,
where it is the mechanism that destroys a passing proof.

---

## 2 · LIVE SHAPE — endpoints, methods, field names, and what the PUT drops

Every endpoint used exists and every method is right. Verified by GET where a GET
exists.

| script | call | verdict |
|---|---|---|
| flip | `GET repos/{r}/branches/main/protection` | real; ran it |
| flip | `PUT repos/{r}/branches/main/protection --input -` | real; body checked field-by-field below |
| rollback | `GET …/protection/required_pull_request_reviews` | real; ran it — **returns a phantom object, see 2.2** |
| rollback | `DELETE …/protection/required_pull_request_reviews` | real endpoint (not run) |
| prove | `PUT …/branches/main/protection` | real; all four required keys present |
| prove | `GET repos/{r}/pulls/{n}/reviews` | real |
| prove | `gh pr view --json reviewDecision,mergeStateStatus` | real GraphQL fields |

Field names in the jq expressions match the live shape exactly:
`.enforce_admins.enabled`, `.required_linear_history.enabled`,
`.required_status_checks.contexts` are all objects/arrays of that shape in the
live response. `--jq` is gh's built-in jq, so no external `jq` dependency exists
(one is installed anyway: `/usr/bin/jq`, 1.7.1).

### 2.1 The PUT body against the live object, side by side

`flip-protection.sh` lines 25–40 vs the live GET:

| live field | live value | in the PUT? | result of the PUT |
|---|---|---|---|
| `required_status_checks.strict` | `true` | yes, `true` | preserved |
| `required_status_checks.contexts` | `["success-condition (the oracle)"]` | yes, same | preserved |
| `required_status_checks.checks[].app_id` | **`15368`** | **no** — `contexts` form used | see 2.3 |
| `enforce_admins` | `true` | yes, `true` | preserved |
| `required_pull_request_reviews` | **absent** | yes, count 1 + dismiss_stale | the flip |
| `restrictions` | absent | yes, `null` | preserved (none) |
| `required_linear_history` | `true` | yes, `true` | preserved |
| `allow_force_pushes` | `false` | yes, `false` | preserved |
| `allow_deletions` | `false` | yes, `false` | preserved |
| `block_creations` | `false` | **no** | defaults false — no loss today |
| `required_conversation_resolution` | `false` | **no** | defaults false — no loss today |
| `lock_branch` | `false` | **no** | defaults false — no loss today |
| `allow_fork_syncing` | `false` | **no** | defaults false — no loss today |
| `required_signatures` | `false` | n/a | not a parameter of this PUT (separate sub-resource); unaffected |

**ADVISORY.** Four settable fields are omitted. All four are `false` on the live
branch right now, so the PUT drops nothing today. The comment above the PUT —
*"every field that is true today is restated here rather than left to default to
off"* — is therefore **true as measured**, but it is true by luck of the current
values, not by construction. If the founder turns on conversation resolution or
block-creations between now and the flip, the flip silently turns it back off.
Cheap fix: read the live object first and merge, instead of typing a body.

### 2.2 BLOCKING — `GET …/required_pull_request_reviews` returns a phantom object when the rule is absent

This is the single hardest finding in this review, and it is measured, not read.

The full protection object says the rule is **absent**. The sub-resource GET,
run seconds later against the same state, returns **200 with a rule in it**:

```
$ gh api repos/librationhq/platform/branches/main/protection --cache 0 \
    | jq -c '{rpr: .required_pull_request_reviews, ea: .enforce_admins.enabled}'
{"rpr":null,"ea":true}

$ gh api repos/librationhq/platform/branches/main/protection/required_pull_request_reviews --cache 0
{"url":"…/required_pull_request_reviews","dismiss_stale_reviews":false,
 "require_code_owner_reviews":false,"require_last_push_approval":false,
 "required_approving_review_count":1}
```

Three independent oracles say the parent is right and the sub-resource is a
default-shaped phantom:

1. `gh api repos/librationhq/platform/branches/main --jq '.protection'` →
   `{"enabled":true,"required_status_checks":{…}}` — no reviews rule.
2. Rulesets are empty on the repo and on `rules/branches/main`.
3. **PR #140 merged today** (`mergedAt 2026-09-09T10:50:12Z`) with
   `reviews: 0` and `reviewDecision: ""`. So did #138 and #136. With
   `enforce_admins` true and one collaborator, a live
   `required_approving_review_count: 1` would have made those merges impossible.

The consequence for `rollback-protection.sh` is in §4.

### 2.3 ADVISORY (hedged) — the PUT uses the deprecated `contexts` form, which does not carry `app_id`

Live: `checks: [{"context":"success-condition (the oracle)","app_id":15368}]`.
The PUT sends only `contexts`. GitHub's REST reference for *Update branch
protection*, quoted verbatim:

> "Closing down notice: The list of status checks to require in order to merge
> into this branch. **If any of these checks have recently been set by a
> particular GitHub App, they will be required to come from that app in future
> for the branch to merge.** Use `checks` instead of `contexts` for more
> fine-grained control."

Carried with the hedge intact: by that sentence the app pin is *likely* to be
re-derived from recent history (Actions, app id 15368, is the only thing that has
posted `success-condition (the oracle)`), and the pin *likely* survives. It is
not stated as a guarantee, and the oracle's integrity is exactly what this
campaign is about — an unpinned context can be satisfied by any commit status,
including one a `repo`-scoped token posts by hand. Send the unambiguous form:

```json
"required_status_checks": { "strict": true,
  "checks": [ { "context": "success-condition (the oracle)", "app_id": 15368 } ] }
```

### 2.4 DEFECT — the flip's own verification cannot see the loss it might have caused

```sh
echo "-- protection on $REPO after:"
gh api "repos/$REPO/branches/main/protection" \
  --jq '{reviews: .required_pull_request_reviews, admins: .enforce_admins.enabled, checks: .required_status_checks.contexts}'
```

It prints `.contexts`, which is identical whether `app_id` is `15368` or `null`.
Print `.required_status_checks.checks` — that is the field that shows 2.3 either
way.

---

## 3 · The bricking check

### 3.1 The mechanism itself is sound — the self-approval bar does not apply to the App

One collaborator (`DeepankerSeth`, admin — measured), who authors the PRs. GitHub
forbids a PR's author from approving it. The App is not the author and is not a
person; the bar does not reach it. The open question is only whether GitHub counts
a GitHub App's review toward `required_approving_review_count`, which is exactly
what DESIGN.md declines to assume and what the throwaway proof exists to settle.
That framing is correct, and the PR in the proof *is* authored by the same account
that will author `platform` PRs: `gh pr create` runs under the founder's `gh` auth
(`gh auth status` → `DeepankerSeth`), even though the commits carry
`git config user.name door-proof`. Commit authorship is irrelevant to approval
eligibility; PR authorship is what matters, and it matches.

### 3.2 BLOCKING — flip-protection.sh checks a local file and nothing about `platform`

The whole gate is lines 13–17:

```sh
if [ "$REPO" = "librationhq/platform" ] && [ ! -f "$PROOF" ]; then
  echo "REFUSE: $PROOF is absent. …"
```

The marker attests the **throwaway**. It says nothing about `platform`, and every
path where "the flip lands but the App cannot post" is a `platform` fact the
script never reads:

| brick path | what it looks like | does the script check it? |
|---|---|---|
| secrets absent/renamed on `platform` | `DOOR_CONFIGURED != 'true'` (door.yml line 61) → every judging step skipped, job **green**, no review, no approval | **no** |
| App not installed on `platform` | token step fails, job red, no review | **no** |
| `door.yml` not on `main` | no workflow at all | **no** |
| door returns exit 2 | COMMENT, never APPROVE (door.py lines 26–38) | **no** |
| door returns exit 1 | REQUEST_CHANGES — actively blocks until dismissed | **no** |

The first row is the dangerous one, because door.yml is deliberately **silent and
green** without secrets. `gh secret list --repo librationhq/platform` is empty
right now. If the flip is run in that state, every PR on `main` is unmergeable and
the only signal is a green job that says nothing.

All three checks are read-only and available to the founder's existing token:

```sh
gh secret list --repo librationhq/platform            # must show all three names
gh api orgs/librationhq/installations \
  --jq '.installations[] | select(.app_slug=="libration-door") | .repository_selection'
gh api repos/librationhq/platform/contents/.github/workflows/door.yml --jq .sha
```

(The `installations` call was run: it returns `{"total_count":0}` today with the
existing `read:org` scope, so it works without `admin:org`.)

### 3.3 ADVISORY — draft PRs are not a brick, but open PRs at flip time need a nudge

`door.yml` line 57: `if: github.event.pull_request.draft == false`. A draft PR is
unmergeable anyway, and `ready_for_review` is in the trigger list (line 41), so the
review arrives when it is needed. But a PR **already open** when the flip lands has
had no `pull_request` event since; it will sit with `REVIEW_REQUIRED` until a push
or a reopen. Say so in the RUNBOOK.

### 3.4 ADVISORY — `strict: true` + `dismiss_stale_reviews: true` is a two-round-trip loop

With `strict` on, the branch must be up to date before merge; updating the branch
is a push; the push dismisses the App's approval; the door re-runs and re-approves.
It converges with one collaborator and low traffic, but each landing now costs an
extra door run (and an Opus call). Not a brick.

### 3.5 The reassuring half — the flip is always reversible

`enforce_admins` restricts pushing and merging, never editing protection. An admin
can always `DELETE` the rule. The founder is admin (`role_name: admin`, measured).
So there is no state in which the flip cannot be undone — **provided the rollback
script's own reading is trustworthy**, which is §4.

---

## 4 · rollback-protection.sh — snapshot or typed values?

**Neither, and that is the right choice.** It does not restore a typed body (which
would risk the §2.1 class of silent drops); it `DELETE`s the one sub-resource the
flip added, leaving every other protection untouched on the server. That is
strictly safer than a re-PUT and it matches its own comment: *"leaving every other
protection as it was."* The final verification jq matches the live shape exactly.

### 4.1 BLOCKING — the post-DELETE check reports failure on success

```sh
gh api "repos/$REPO/branches/main/protection/required_pull_request_reviews" 2>/dev/null \
  && { echo "REFUSE: the rule survived the DELETE"; exit 1; } \
  || echo "   removed; status checks, enforce_admins and linear history untouched:"
```

By §2.2, that GET returns **200 with an object** when the rule is absent —
measured on `platform` this minute, on a branch where the rule provably does not
exist (PR #140 merged with zero reviews today). So the `&&` branch always fires:
a successful rollback prints **"REFUSE: the rule survived the DELETE"** and exits 1.

Two consequences, both bad:

1. **The proof can never pass.** `prove-on-throwaway.sh` line 83 runs it under the
   parent's `set -euo pipefail`:
   ```sh
   bash "$HERE/rollback-protection.sh" "$REPO"
   ```
   The subshell exits 1 → the parent aborts **before** line 85's `if [ "$DEC" = "APPROVED" ]`.
   The marker is never written even on a genuine `APPROVED`; neither branch's
   message is ever printed; and line 91's `gh repo delete` never runs, so the
   throwaway survives **with both keys in its Actions secrets**.
2. **The un-brick lies under pressure.** After a real flip goes wrong, the founder
   runs this on `platform`. The `DELETE` succeeds and `main` is freed — and the
   script tells him it failed. This is the one script that must be readable when he
   is not calm.

The fix is to ask the parent object, which is honest:

```sh
gh api "repos/$REPO/branches/main/protection" --jq '.required_pull_request_reviews' \
  | grep -qx null || { echo "REFUSE: the rule survived the DELETE"; exit 1; }
```

### 4.2 DEFECT — the "before" line also prints the phantom, and its fallback is dead code

```sh
gh api "repos/$REPO/branches/main/protection/required_pull_request_reviews" \
  --jq '{count: .required_approving_review_count, dismiss_stale: .dismiss_stale_reviews}' \
  || echo "   (none)"
```

Run against `platform` today this prints `{"count":1,"dismiss_stale":false}` for a
branch with **no** review rule. The `|| echo "   (none)"` can never fire. Read the
parent object here too.

### 4.3 ADVISORY — a second run aborts

Line 14's `DELETE` has no `|| true`. Whether GitHub returns 204 or 404 for a
`DELETE` on an absent rule was **not tested** (it is a write). If it 404s, a second
run of the rollback dies under `set -e` with a raw gh error. Guard it.

---

## 5 · prove-on-throwaway.sh

### 5.1 Correct: the throwaway does NOT get platform's required status checks

```sh
{ "required_status_checks": null, "enforce_admins": true,
  "required_pull_request_reviews": { "required_approving_review_count": 1, "dismiss_stale_reviews": true },
  "restrictions": null, "required_linear_history": true }
```

All four required body keys are present and correctly typed. `required_status_checks: null`
is right — the proof repo has no spine oracle, and isolating the review rule is
exactly what makes the measurement clean.

### 5.2 DEFECT — but then the proof stops one step short of the claim

The claim being tested is *"the door's APPROVE satisfies
`required_approving_review_count: 1`"*. The script reads the proxy and never
closes it:

```sh
DEC=$(gh pr view "$N" --repo "$REPO" --json reviewDecision -q .reviewDecision)
MERGEABLE=$(gh pr view "$N" --repo "$REPO" --json mergeStateStatus -q .mergeStateStatus)
say "   reviewDecision=$DEC mergeStateStatus=$MERGEABLE"
```

`$MERGEABLE` is printed and never asserted. No merge is attempted. And because
§5.1 left the throwaway with no required checks, a real merge is *cheap* here —
`gh pr merge "$N" --squash` (or `--rebase`, given `required_linear_history: true`)
before the rollback would turn a proxy into an end-to-end proof. Likewise line 75
prints the approver but does not assert it:

```sh
gh api "repos/$REPO/pulls/$N/reviews" --jq '.[] | "   review by \(.user.login) (\(.user.type)): \(.state)"'
```

Require `.user.type == "Bot"` and `.state == "APPROVED"` before writing the marker.

### 5.3 BLOCKING — it does not delete the repo on failure, and the repo holds both keys

There is no `trap`. Deletion is the last line:

```sh
if [ "$KEEP" != "--keep" ]; then gh repo delete "$REPO" --yes; say "   throwaway deleted"; else say "   kept: $REPO"; fi
```

Under `set -euo pipefail`, **any** failure between line 32 (`gh repo create`) and
line 91 leaves `librationhq/door-identity-proof` alive with `DOOR_APP_PRIVATE_KEY`
and `ANTHROPIC_API_KEY` in its Actions secrets. Given §4.1, the first run *will*
take that path. Add `trap 'gh repo delete "$REPO" --yes 2>/dev/null || true' EXIT`
(guarded by `$KEEP`), and clean `$T` too — `T="$(mktemp -d)"` is never removed.

### 5.4 BLOCKING — `gh repo delete` cannot run: the token lacks `delete_repo`

```
$ gh auth status
  Token scopes: 'gist', 'read:org', 'repo', 'workflow'

$ gh repo delete --help
  Deletion requires authorization with the `delete_repo` scope.
  To authorize, run `gh auth refresh -s delete_repo`
```

`delete_repo` is not in the token. So even on the happy path the throwaway is not
deleted, contradicting both the script's header (*"The repository is deleted at
the end either way"*) and RUNBOOK step 6 (*"The repository is deleted at the
end."*). It fails at the very last line, so the marker is already written — the
founder gets a "PROOF" line followed by a scope error and a live repository
holding his App key. Either run `gh auth refresh -s delete_repo` first (a founder
step, since it re-authorises his token) or say plainly in the RUNBOOK that he
deletes it by hand in the web UI.

### 5.5 No key leak. Verified.

`grep -n "set -x\|echo.*PRIVATE_KEY\|cat .*PRIVATE" *.sh` → nothing. No `set -x`
anywhere in the three scripts. The private key is passed by **stdin redirect**,
never expanded into a word:

```sh
gh secret set DOOR_APP_PRIVATE_KEY --repo "$REPO" < "$DOOR_APP_PRIVATE_KEY_FILE"
```

and its contents never reach a `say`, a log, or the marker. Correct.

### 5.6 DEFECT — but the Anthropic key goes on a command line, against the RUNBOOK's own rule

RUNBOOK line 40:

> `gh secret set ANTHROPIC_API_KEY    # paste when prompted; never put it on a command line`

`prove-on-throwaway.sh` line 51:

```sh
gh secret set ANTHROPIC_API_KEY --repo "$REPO" --body "$ANTHROPIC_API_KEY"
```

That is argv, visible to `ps` for any process of the same user, and it may land in
shell history if the founder sets the variable inline as the usage line shows
(`ANTHROPIC_API_KEY=… bash prove-on-throwaway.sh`). Line 49 does the same with the
App ID, which is not a secret. Use `printf '%s' "$ANTHROPIC_API_KEY" | gh secret set … `,
and the same for the ID for consistency. On a single-user Mac the practical
exposure is small; the defect is that the script breaks the rule its own RUNBOOK
states three sections earlier.

### 5.7 Secret names and workflow agree — checked

`DOOR_APP_ID`, `DOOR_APP_PRIVATE_KEY`, `ANTHROPIC_API_KEY` in the script (lines
49–51) exactly match door.yml lines 61, 104, 131–132. `DOOR_MODEL` is a repository
**variable** (`vars.DOOR_MODEL`, door.yml line 105), correctly described in RUNBOOK
lines 43–48 and correctly defaulted in door.py line 259 (`or MODEL_DEFAULT`, which
treats the empty string Actions exports as unset). The proof script sets no
`DOOR_MODEL`, so the throwaway run uses `claude-opus-4-8` — a real, billed Opus
call per proof attempt. Worth stating in the RUNBOOK.

### 5.8 DEFECT (hedged) — the proof PR is built to fail §4.7 check 4

For the marker to be written, `reviewDecision` must be `APPROVED`, which requires
`door.py` exit 0, which requires the model's last line to be `RECORDS SAFE` about
this PR. The rubric it is judged against is read live from the canon
(`exchange/THE_HANDOFF.md` §4.7, confirmed present at line 1113 and containing
`1. **Shape**`, so `rubric()` will not raise). Its check 4 reads:

> 4. **Commit = PR** — the commit body equals the landing message, the PR body
>    equals it modulo trailers, the subject equals the PR title.

The script constructs a PR that violates it on its face:

```sh
git commit -q -am "proof: one line"
… gh pr create --title "proof: does the door's review count" --body "The App must be the approver."
```

Commit subject `proof: one line` ≠ PR title `proof: does the door's review count`;
commit body (empty) ≠ PR body. Check 1 ("`fix_plan.md` is append-only … one
blockquote directly under the `## Now` anchor") has no subject at all on a repo
with no `fix_plan.md`. The system turn (door.py lines 165–167) says *"if any
blocking ground stands, the last line is RECORDS REFUSED."*

Hedge carried: a model's verdict is not deterministic and check 4 may be read as
not-applicable on a throwaway. What is certain is only the measurable part — the
script hands the door a pull request that fails one of the six checks as written,
and then requires the door to say SAFE. That couples an expensive founder-hand
step to a judgement about README prose, when the question being asked is a pure
GitHub-mechanics question. Two cheap repairs: make the commit subject/body equal
the PR title/body, and/or add a `--force-approve` path that posts the APPROVE with
the App token directly, so the mechanics can be settled even when the door refuses.

### 5.9 DEFECT — the wait budget is shorter than the door's own timeout

```sh
for i in $(seq 1 40); do
  sleep 15
```

600 seconds. `door.py` line 77: `HARD_TIMEOUT_SECONDS = 1200.0`, plus checkout,
`setup-python`, and a five-package pip install. A slow-but-successful door run
overruns the wait; the loop falls through with `st` still `in_progress`,
`reviewDecision` is read early as `REVIEW_REQUIRED`, and the script then rolls
back and (tries to) delete the evidence. Wait past `HARD_TIMEOUT_SECONDS` — 100
iterations, or poll until `completed` with a 25-minute ceiling.

### 5.10 Imports on the throwaway will resolve — checked

`door.py` imports `packages.spine.understand.provider` and `.runs`. Traced:
`provider.py` → `client.py` (stdlib only) + `runs.py` → `contracts.py` → `pydantic`.
Nothing in that chain reaches outside `packages/spine/understand/`
(`packages.spine.pii` and `packages.spine.tenancy` are imported only by
`pipeline.py` and `prompts.py`, which nothing on this path imports).
`understand/__init__.py` exists and is carried by `cp -R`; lines 43's `touch` of
`packages/__init__.py` and `packages/spine/__init__.py` completes the package.
door.yml's install line supplies `pydantic` via `fastapi`. This part holds.

### 5.11 ADVISORY — `cp -R` carries `__pycache__` into the throwaway

`ls packages/spine/understand/` shows a `__pycache__` directory; `git add -A`
commits it. Harmless, noisy. Add `--exclude` or an ignore.

---

## 6 · manifest-form.html

### 6.1 The manifest matches the JSON file exactly — checked by parsing both

Parsed the `const m = {…}` object out of the HTML and `json.load`ed
`door-app-manifest.json`; Python `a == b` → **True**, all eight keys identical.
Permissions: `{"checks":"read","contents":"read","metadata":"read","pull_requests":"write"}`
— exactly the four the task names. `"public": false`, `"hook_attributes":{"active":false}`,
`"default_events": []`. Correct on every count RUNBOOK line 21–23 asks the founder
to confirm.

### 6.2 The POST target is right

```html
<form method="post" action="https://github.com/organizations/librationhq/settings/apps/new?state=libration-door">
  <input type="hidden" name="manifest" id="manifest">
```

GitHub's manifest-flow doc gives the org target as
`https://github.com/organizations/ORGANIZATION/settings/apps/new` and the field
name as `manifest`. Both match. A cross-origin form POST from a `file://` page is
permitted (form submissions are not CORS-gated), so the button will work.

### 6.3 ADVISORY — only `pull_requests: write` is actually exercised

The App token is used for exactly one call, door.yml line 158:
`gh api --method POST "repos/$REPO/pulls/$PR/reviews"`. Checkout uses
`GITHUB_TOKEN`, not the App token. So `contents: read` and `checks: read` are
granted and used by nothing (`metadata: read` is mandatory for any App). Not
wrong, but it is more permission than the door needs, in a file whose whole
subject is least privilege. `checks: read` in particular has no caller anywhere in
door.yml or door.py.

### 6.4 ADVISORY (hedged) — `hook_attributes.url` is documented as required

GitHub's manifest parameter reference, on `hook_attributes.url`:

> "**Required.** The URL of the server that will receive the webhook POST requests."

The manifest sends `hook_attributes: {"active": false}` with no `url`. In practice
GitHub validates the webhook URL only when the webhook is active, and
`{"active": false}` alone is the common form — but the docs say Required, and this
was not tested (testing it means creating the App). If the pre-filled form comes
back with "Webhook URL can't be blank", the founder unticks **Active** by hand and
proceeds; RUNBOOK step 1 already tells him to confirm the fields, so this costs a
few seconds, not the run.

### 6.5 ADVISORY — `state` is a fixed string, and the returned code is discarded

`?state=libration-door`. The doc calls `state` *"an unguessable random string …
used to protect against cross-site request forgery attacks."* A constant defeats
that purpose. Low impact here (the page is local, single-use, and nothing consumes
the callback). Relatedly, `redirect_url` points at the platform repo, so GitHub's
one-time `code` — exchangeable at `POST /app-manifests/{code}/conversions` for the
App id **and its private key** — is silently dropped. That is *deliberate and
right* for this design: the key must reach the founder's disk, not a page. Worth a
sentence in the HTML so a reader does not think the flow is broken.

---

## 7 · Anything else that fails on first run under the founder's hand

### 7.1 Portability is fine

macOS `bash` is 3.2.57; all three scripts are `#!/usr/bin/env bash` with
`set -euo pipefail` (present in all three — checked). No arrays, no `${x^^}`, no
associative arrays, no `mapfile`, no GNU-only flags. `mktemp -d`, `seq`,
`grep -oE`, `date -u +FMT`, `printf` are all BSD-compatible. `bash -n` passes on
all three. `date -u +"proved %Y-%m-%dT%H:%M:%SZ on $REPO pr $N: …"` is BSD-safe
(the `/` and `:` are literals).

### 7.2 ADVISORY — `gh repo create … -y` is deprecated but still works

```sh
gh repo create "$REPO" --private --description "…" -y >/dev/null
```

`-y`/`--confirm` is hidden from `gh repo create --help` in gh 2.92.0. Probed
directly (no repo could be created — no name, no visibility):

```
$ gh repo create -y
Flag --confirm has been deprecated, Pass any argument to skip confirmation prompt
`--public`, `--private`, or `--internal` required when not running interactively
```

versus the control `gh repo create --zzz-not-a-flag` → `unknown flag`. So it parses
and runs, printing a deprecation line to stderr. Not a failure — but it is dead
weight (a name argument already skips the prompt) and one gh release from being
removed. Drop the `-y`.

### 7.3 Scopes: `repo` and `workflow` are needed and present; `delete_repo` is needed and absent

`gh auth status` → `gist, read:org, repo, workflow`.
- `repo` — repo creation, secrets, branch protection PUT/DELETE. Present.
- `workflow` — **required** to push `.github/workflows/door.yml` to the throwaway
  over HTTPS (line 46 would be rejected without it). Present.
- `delete_repo` — required by line 91. **Absent.** See §5.4.
- `admin:org` not needed: `members_can_create_private_repositories: true`, and
  `orgs/librationhq/installations` reads fine under `read:org`.

### 7.4 The empty-clone branch name holds — tested

Line 33 clones a repo `gh repo create` left with no commits, then line 46 pushes
`main`. If the local branch came out as `master`, that push would fail with
`src refspec main does not match any`. Tested locally:

```
$ git init -q --bare -b main /tmp/ec/remote.git && git clone -q /tmp/ec/remote.git /tmp/ec/work
warning: You appear to have cloned an empty repository.
$ git -C /tmp/ec/work branch --show-current
main
```

git 2.50.1 honours the remote's unborn HEAD. The founder has no
`init.defaultBranch` set (`git config --global init.defaultBranch` → exit 1), so
this depends entirely on GitHub advertising `main`, which it does for this org
(`platform` and `libration-export-verifier` both `default_branch: main`). Holds,
but it is an unstated dependency — `git checkout -B main` after the clone would
make it explicit.

### 7.5 DEFECT — the marker is a file the hand writes and the hand reads

`flip-protection.sh`'s entire gate is `[ ! -f "$PROOF" ]`, and the file is written
by `prove-on-throwaway.sh` line 86 — same hand, same directory, no signature,
nothing a server attests. `touch proof-passed.marker` opens the flip. For a
campaign whose subject is *mechanism rather than covenant*, the gate on the most
dangerous command in it is covenantal. It is a reasonable speed bump; it should
not be described as proof. Make the marker carry the throwaway's PR URL and
re-verify it against GitHub at flip time (`gh api repos/…/pulls/N/reviews`) — the
API answer is the proof, the file is just a pointer.

### 7.6 ADVISORY — no `shellcheck` pass was possible

`which shellcheck` → not found. Only `bash -n` (syntax) was run. `shellcheck`
would additionally flag the unused loop variable `i` (line 69) and the
`$MERGEABLE`-assigned-never-tested pattern (§5.2). Installing it is a one-line
`brew install shellcheck` and is worth doing before these scripts touch anything.

---

## The account

**BLOCKING (6)** — 1.1 the `.pem` is deleted before the step that needs it; 1.2 the
proof requires both keys in the hand's shell, inverting the identity's stated
invariant; 1.3 RUNBOOK step 3's installation scope makes the proof unable to mint a
token; 3.2 the flip gates on a local file and checks nothing about `platform`'s
secrets, installation or workflow; 4.1 the rollback reports failure on success and
aborts the proof before the marker and before cleanup; 5.3 + 5.4 the throwaway is
not deleted on failure and cannot be deleted at all without `delete_repo`, leaving
both keys in a live repository.

**DEFECT (8)** — 1.4 two sources of truth for the door under proof; 2.4 the flip's
verification cannot see the app-pin loss; 4.2 the rollback's "before" line prints a
phantom rule; 5.2 the proof stops at a proxy and never merges or asserts the
approver; 5.6 the Anthropic key on argv against the RUNBOOK's own rule; 5.8 the
proof PR is built to fail §4.7 check 4; 5.9 the wait budget is half the door's own
timeout; 7.5 the marker is covenantal.

**ADVISORY (10)** — 2.1 four omitted protection fields (no loss today); 2.3 the
deprecated `contexts` form and the app-pin hedge; 3.3 open PRs at flip time; 3.4
the strict/dismiss re-approval loop; 5.11 `__pycache__`; 6.3 two unused App
permissions; 6.4 `hook_attributes.url`; 6.5 fixed `state`, discarded code; 7.2
deprecated `-y`; 7.4 the unstated `main` dependency; 7.6 no shellcheck.

Nothing here bricks `main` *silently*: every failure path found lands on "no
marker, no flip", and the flip stays reversible by an admin. What the set does not
survive is a first run — the proof cannot complete as sequenced (1.3, 4.1), and
when it fails it leaves the App's private key in a repository the script cannot
delete (5.3, 5.4). And the one gate standing between a wasted afternoon and an
unmergeable `main` reads a file rather than the repository it is about to change
(3.2).

SCRIPTS REFUSED

---

# ROUND 2

*(The `SCRIPTS REFUSED` line above is round 1's verdict on the pre-cure set. This
round re-judges the cured set from scratch — every check re-run against the files
and the live API, none recalled.)*

Files verified by digest before reading, all five match the coordinator's prefixes:

```
$ shasum -a 256 prove-on-throwaway.sh flip-protection.sh rollback-protection.sh proof.yml RUNBOOK.md
c9450d7ba245bb75fce79767f729629c2f9c63251f21c0042a8e97efdad5f00e  prove-on-throwaway.sh
ca563f44113b61f84d821ab37c7bacfa6d3538764be6af511de4c469fc60fa37  flip-protection.sh
2c2e943a2ba4939172fc4bc34c20ffee7815c0273875cec9ed6f3a10e106229e  rollback-protection.sh
c5f00f4287b0259de91e2ad11a73dac8b052a0d835ee968cb85e3504df520adf  proof.yml
d53b7bf7078d8167ebd188d980fdf15985ca78b231f6f10354bd489d3d49dec2  RUNBOOK.md
```

`bash -n` passes on all three scripts. `proof.yml` parses (no `python3 -m yaml` on
this machine; parsed with `ruby -ryaml` instead — `on.workflow_dispatch.inputs.pr`,
`permissions: {}`, two steps, as intended). No `shellcheck` (still not installed).
Live state re-measured: `required_pull_request_reviews` still absent, `enforce_admins`
true, `checks: [{context: "success-condition (the oracle)", app_id: 15368}]`,
`strict` true, everything else false, rulesets `[]`, one collaborator, no App
installed (`orgs/librationhq/installations` → `total_count: 0`), no secrets on
`platform`, no marker on disk.

## What the cures fixed — verified, not assumed

Every round-1 BLOCKING and DEFECT was re-tested against the new files. Fourteen
are genuinely closed:

- **1.1 / 1.2** — the proof is now founder step 5, before the `.pem` is deleted at
  step 7. RUNBOOK lines 11–14 name the steps-2-to-7 window as covenant and
  after-7 as mechanism, in the founder's own document. That is the honest
  statement; the invariant is no longer contradicted, it is scoped.
- **1.3** — RUNBOOK step 3 now says *All repositories*, and the org really does
  hold only two repos (`gh api orgs/librationhq/repos` → `["librationhq/platform",
  "librationhq/libration-export-verifier"]`, as claimed). The selected-repos path
  has a `read -r -p` wait (prove line 100). **But see R2-2: the *flip* cannot
  verify a selected-repos installation.**
- **1.4** — all four door artefacts now come from `main` itself:
  `git show "main:tools/door.py"`, `git archive --format=tar main packages/spine/understand`.
  Verified the source is the real tip: local `main` = `origin/main` = remote
  `main` = `dac8ebf`, and `git rev-parse main:.github/workflows/door.yml` =
  `b262821b194a8a43557fa03be2875f3c1bf837fd` = the contents API's sha for the same
  path. Byte-for-byte holds today.
- **2.1 / 2.3 / 2.4** — see §h below; the transform is correct field for field and
  the `app_id` pin survives.
- **2.2 / 4.1 / 4.2** — `rollback-protection.sh` now asks the parent object and
  resolves null *inside* jq (`if . == null then "none"`), so the phantom
  sub-resource can no longer fool it; the `DELETE` is skipped when the rule is
  absent; the survival check reads the parent. Re-measured that the phantom is
  still real (`.../protection/required_pull_request_reviews` → 200 with
  `required_approving_review_count: 1` while the parent reads null and PR #140
  merged today with zero reviews), and the new code is immune to it. **Round 1's
  worst finding is closed.**
- **3.2** — the flip's pre-flight is now five live reads. Four of the five work
  under the founder's token, checked individually: `gh secret list` (§a),
  `orgs/librationhq/installations` (200), `repos/…/contents/.github/workflows/door.yml?ref=main`
  → sha `b262821b…`, and the 30-PR review sweep
  (`pulls?state=all&per_page=30` → 30 numbers, 140…111; bot-review count on #140 → 0,
  so it correctly refuses today). The fifth is broken (R2-2).
- **5.2 / 5.8** — Q1 and Q2 are separated; the commit now equals the pull request
  (`git commit -q -am "$TITLE"$'\n\n'"$BODY"` with the same `$TITLE`/`$BODY` passed
  to `gh pr create`), so §4.7 check 4 holds; and the proof now really merges
  (`gh pr merge "$N" --squash`, no `--admin`). **A new coupling replaced the old
  one — R2-3.**
- **5.3 / 5.4** — `trap cleanup EXIT` with the `delete_repo` scope checked at line
  45 *before* line 73 creates anything. Harness-tested (§c): the trap fires on both
  paths and `exit "$rc"` preserves a failing status (exit 1 propagated).
- **5.6** — no secret reaches argv. Verified by construction *and* by test (§j).
- **5.9** — `for _ in $(seq 1 100); do sleep 15` = 1500 s, past door.py's
  `HARD_TIMEOUT_SECONDS = 1200.0` plus setup. Closed.
- **5.11 / 7.2 / 7.4** — no `cp -R` of a package; `-y` gone; and
  `git symbolic-ref HEAD refs/heads/main` (prove line 77) forces the branch. Tested
  against the hostile case — a remote whose default is `master`:
  after clone `HEAD` → `refs/heads/master`, after the line → `refs/heads/main`, and
  the first commit lands on `main`. Closed.
- **7.5** — the marker now carries repo, pr, Q1, Q2, the `main` sha and the record
  path, and the flip additionally demands a live App review *on platform*. Verified
  the handshake matches byte for byte: flip's `grep -q 'Q1 reviewDecision=APPROVED
  merged=MERGED'` is a substring of prove line 166's `say`. Closed.

Two new things the cure set got right that round 1 did not raise: RUNBOOK step 8
now blocks the flip on *the ceremony under the door* landing first, and it is
correct to — `exchange/THE_HANDOFF.md` §4.6 (line 1093) condition 3 literally reads
``reads exactly `OPEN` · `CLEAN` · `reviews=0` ``, which no landing can satisfy
after the flip. And `proof.yml` carries `permissions: {}`, so the job's own
`GITHUB_TOKEN` has nothing; only the App's minted token acts.

---

## R2-1 · BLOCKING — `gh api --jq` prints **nothing** for a JSON null, so the flip can never run

`flip-protection.sh` lines 62–65:

```sh
[ "$(gh api "repos/$REPO/branches/main/protection" --jq '.required_pull_request_reviews')" = null ] \
  || refuse "a reviews rule already exists on $REPO; nothing to flip (see $LIVE)"
[ "$(gh api "repos/$REPO/branches/main/protection" --jq '.restrictions')" = null ] \
  || refuse "$REPO has push restrictions, a shape this script does not restate; flip by hand from $LIVE"
```

Measured against the live object with the founder's own binary (gh 2.92.0):

```
$ out=$(gh api repos/librationhq/platform/branches/main/protection --jq '.required_pull_request_reviews')
raw=[]                       ← empty string, not the four characters "null"
  COMPARISON FAILS -> flip would refuse
$ out2=$(… --jq '.restrictions')
raw=[]
  COMPARISON FAILS
```

Not a fluke of that one field — three more null fields on a different endpoint, with
external `jq` proving the values really are null:

```
$ for f in .parent .license .template_repository; do gh api repos/librationhq/platform --jq "$f"; done
  .parent                raw=[]
  .license               raw=[]
  .template_repository   raw=[]
$ gh api repos/librationhq/platform | jq -c '{parent, license, template_repository}'
{"parent":null,"license":null,"template_repository":null}
```

So on `librationhq/platform` — the repository this script exists to change, in
exactly the state it is in today — **`flip-protection.sh` refuses at line 62**, and
the message it prints is the precise inverse of the truth:

> `REFUSE: a reviews rule already exists on librationhq/platform; nothing to flip`

while the snapshot it wrote one line earlier shows no reviews rule at all. The guard
is perfectly inverted: it passes only in the case it is meant to catch (a rule that
exists prints a non-empty object, which is also `!= null`, so that path refuses for
the right reason by accident) and fires in the normal case.

The same file gets it right elsewhere — `rollback-protection.sh` line 17 resolves
null *inside* jq. Three forms survive the boundary, measured:

```
--jq '.required_pull_request_reviews|tojson'    raw=[null]
--jq '.required_pull_request_reviews == null'   raw=[true]
```

Cheapest cure, matching the rollback's own idiom:

```sh
[ "$(gh api "repos/$REPO/branches/main/protection" --jq '.required_pull_request_reviews == null')" = true ] || refuse …
```

Fail-safe — it refuses rather than flipping — but the campaign cannot proceed past
step 9, and the founder is told something false about his own repository at the most
delicate moment in the plan.

## R2-2 · BLOCKING — the selected-repos installation check uses an endpoint this token cannot call

`flip-protection.sh` lines 40–44:

```sh
if [ "$sel" != "all" ]; then
  id=$(gh api "orgs/$ORG/installations" --jq '.installations[] | select(.app_slug=="libration-door") | .id')
  gh api "user/installations/$id/repositories" --paginate --jq '.repositories[].full_name' 2>/dev/null | grep -qx "$REPO" \
    || refuse "libration-door's installation covers selected repositories and $REPO is not among them"
fi
```

Measured, read-only, with the founder's token:

```
$ gh api user/installations
{"message":"You must authenticate with an access token authorized to a GitHub App
 in order to list installations", …, "status":"403"}
```

Carried with the hedge it deserves: the 403 is measured on the **parent** endpoint
`/user/installations`; the child `/user/installations/{id}/repositories` could not be
called because no installation exists yet, and it belongs to the same
"accessible to the user access token" family with the same authorisation requirement.
On that reading the child fails identically — and the script's `2>/dev/null` swallows
the error, so the pipeline fails, `grep -qx` never matches, and the `||` fires. The
flip then **always refuses on a selected-repos installation**, saying the repository
is not in the installation when it may well be, with the diagnostic discarded.

This directly falsifies a RUNBOOK sentence. Step 3, lines 41–43:

> *Only select repositories* works too, but then the throwaway has to be added to
> the installation by hand in the middle of the proof — the script stops and waits
> for that.

It works for the *proof* (prove line 100's `read -r -p` wait), and not for the
*flip*. A founder who reasonably chooses the tighter scope reaches step 9 and cannot
pass it, with no way to tell why.

Lazy cure, given RUNBOOK step 3 already recommends *All repositories*: drop the
sub-check and refuse on `sel != all` with "switch the installation to All
repositories, or verify by hand that `$REPO` is in it and re-run with
`ALLOW_SELECTED=1`". `orgs/$ORG/installations` — which **does** answer this token
(200, measured) — already yields `repository_selection`; that is the only
installation fact the script can actually read.

## R2-3 · DEFECT — Q2's expected REQUEST_CHANGES lands on the same reviewer slot Q1 then needs

This is the coupling the cure for 5.8 introduced. Both questions now run against
**one pull request** with **one reviewer identity**, in this order:

- prove lines 121–131: wait for the landed door, which the RUNBOOK itself says will
  refuse — *"its verdict on a throwaway with no `fix_plan.md` is expected to be
  REFUSED"* — and door.yml line 143 maps exit 1 to `EVENT=REQUEST_CHANGES`, posted
  as `libration-door[bot]`.
- prove lines 133–145: dispatch `proof.yml`, which posts `event=APPROVE` **as the
  same App**, then read `reviewDecision`.

Whether a later APPROVE from a reviewer supersedes that reviewer's earlier
CHANGES_REQUESTED is a vendor behaviour I could not settle read-only: no App exists,
so no such pull request can be inspected, and the two GitHub documentation pages I
could reach (`about-pull-request-reviews`, and the branch-protection reference) do
not state a per-reviewer latest-review rule. **Carried as an open hedge, not as a
prediction either way.**

What the script prints in each case, so the founder can read the run correctly:

| if the APPROVE supersedes | if it does not |
|---|---|
| `reviewDecision=APPROVED mergeStateStatus=CLEAN` → `merge: MERGED` → marker written → `PROOF: …` | `reviewDecision=CHANGES_REQUESTED`; line 149's `if` is skipped so `MERGED` stays `no`; line 174 prints `NOT PROVED: reviewDecision='CHANGES_REQUESTED' merged='no' reviews-by-the-App-after-the-door-run=1` |

The right-hand column is the trap. It reads as *"the App's approving review does not
satisfy the rule"* — the campaign's whole premise falsified — when the actual cause
would be the door's own earlier refusal occupying the slot. That misdiagnosis costs a
full re-run: a new repository, 25 minutes, and another billed Opus call.

Note the risk materialises **only** in the case the RUNBOOK says to expect. An exit-2
door posts `COMMENT` (door.yml line 145), which blocks nothing and leaves the slot
clean; an exit-0 door approves, which proves Q1 by itself.

Cheapest cure: dismiss the door's review before dispatching `proof.yml` —
`gh api --method PUT "repos/$REPO/pulls/$N/reviews/$ID/dismissals" -f message=… -f event=DISMISS`
using the id already fetched at line 130. Minimum acceptable cure: when
`DEC != APPROVED` **and** `DOOR_REVIEWS >= 1`, have line 174 name the alternative
explanation instead of leaving the founder to infer the wrong one.

## R2-4 · DEFECT (hedged) — the PUT omits `contexts`, which the reference marks Required

The transform (flip lines 67–81) emits `required_status_checks: {strict, checks}`.
GitHub's REST reference for *Update branch protection*, asked specifically about the
sub-object's requiredness:

> **`strict`** — Required · **`contexts`** — Required ("(array of strings) (required)")
> · **`checks`** — Optional (no required annotation)

Hedge carried intact: the same page's `contexts` entry is a "Closing down notice"
that says *"Use `checks` instead of `contexts`"*, which would be incoherent if
`contexts` were genuinely mandatory, and `checks`-only bodies are the documented
modern form. I could not settle it read-only — the only test is a write, which is
out of bounds here and which the proof never performs either (the throwaway's PUT
sends `required_status_checks: null`, prove line 105, so **the one body shape that
matters on platform is exercised nowhere**).

Consequence if the annotation is enforced: a 422 from the PUT, `set -e`, no change
applied — loud and safe, not a brick, but the founder's hand spent at step 9.
Zero-cost insurance: emit both, since GitHub accepts both and `checks` carries the
pin —

```jq
required_status_checks: {strict: …, contexts: .required_status_checks.contexts,
                         checks: .required_status_checks.checks}
```

## R2-5 · DEFECT — the flip builds the PUT from a fresh GET, not from the snapshot it saved

RUNBOOK step 9, lines 131–133:

> It saves the live protection object to `protection-before-<utc>.json`, **builds
> the PUT body from that object** …

The script does not. It reads the endpoint four separate times:

```
59:LIVE="$HERE/protection-before-$(date -u +%Y%m%dT%H%M%SZ).json"
60:gh api "repos/$REPO/branches/main/protection" > "$LIVE"
62:[ "$(gh api "repos/$REPO/branches/main/protection" --jq '.required_pull_request_reviews')" = null ]
64:[ "$(gh api "repos/$REPO/branches/main/protection" --jq '.restrictions')" = null ]
67:gh api "repos/$REPO/branches/main/protection" --jq '{ …' > "$PUT"
```

Two costs. The saved evidence is not provably the body's source — the rollback story
rests on a file that no line actually fed. And it is a time-of-check/time-of-use gap:
lines 60 and 67 are different reads, so a change in between is snapshotted but not
restated. One-character class of fix: `jq '{ … }' < "$LIVE" > "$PUT"`, and the guards
at 62/64 read `$LIVE` too — which also removes three API calls and makes the printed
body demonstrably the saved object plus one field.

## R2-6 · DEFECT — the merge refusal, the single most informative failure, is silenced

prove lines 149–155:

```sh
if gh pr merge "$N" --repo "$REPO" --squash >/dev/null 2>&1; then
    MERGED=$(gh pr view "$N" --repo "$REPO" --json state -q .state)
  else
    MERGED=refused
```

`2>&1 >/dev/null` throws away GitHub's reason. "Pull Request is not mergeable",
"required status check", "review required", "not authorized" and "merge conflict" all
collapse to the single token `refused`. This is the exact measurement the whole proof
exists to take — whether the rule yields to the App's review alone — and when it says
no, it says nothing else. Capture stderr into the record: `err=$(gh pr merge … 2>&1)`
and print it. (The record carries no values; see §j.)

The merge call itself is right: `--squash` (compatible with the
`required_linear_history: true` set at line 107), and **no `--admin`**, so
`enforce_admins: true` is genuinely under test rather than bypassed. With
`required_status_checks: null` on the throwaway, nothing but the review rule can
block it — a clean isolation of the question.

## R2-7 · ADVISORY — the proof trusts the local checkout's `main` without comparing it to the remote

prove lines 50–55 verify `main` exists locally and that four paths are present in it,
then line 80 onward copies from it. Nothing fetches or compares:

```
$ grep -n "origin/main\|fetch\|ls-remote" prove-on-throwaway.sh
  NO — it trusts the local checkout's main
```

Identical today (`main` = `origin/main` = remote = `dac8ebf`, blob shas equal), so no
present defect — but "byte for byte from platform's `main`" is a claim about the
server, checked against a local ref that can silently lag. The pre-flight already
holds both halves; one line closes it:
`[ "$(git -C "$PLATFORM" rev-parse main)" = "$(gh api repos/$ORG/platform/commits/main --jq .sha)" ] || refuse …`

## R2-8 · ADVISORY — the throwaway's rule is not quite the rule the flip installs

prove line 106 sets `{required_approving_review_count: 1, dismiss_stale_reviews: true}`;
flip lines 71–72 also set `require_code_owner_reviews: false` and
`require_last_push_approval: false`. Both default to `false`, so the two rules are
equivalent today and the proof is sound — but the proof is meant to be the flip's
rehearsal, and it should mint the identical body so the equivalence is visible rather
than inferred from vendor defaults. (`require_last_push_approval` in particular would,
if it ever defaulted true, change what the App's review means.)

---

## Answers to the ten checks, in order

**(a) `gh secret list … | awk '{print $1}'` — clean.** Under a pipe gh emits no
header: measured on a repo that actually has secrets,
`CLOUDFLARE_ACCOUNT_ID\t2026-07-01T23:44:59Z`, so `$1` is the bare name. On
`platform` today the output is empty with exit 0, and the loop behaves correctly —
simulated verbatim: `refuse-> DOOR_APP_ID`, `refuse-> DOOR_APP_PRIVATE_KEY`,
`refuse-> ANTHROPIC_API_KEY`. Secret names cannot contain whitespace, so `awk` is
safe. (`gh secret list --json name` exists in 2.92 and would be tighter, but the
awk form is not wrong.)

**(b) `user/installations/<id>/repositories` — 403 for this token.** See R2-2.
`gh api user/installations` → `403 "You must authenticate with an access token
authorized to a GitHub App in order to list installations"`. `orgs/<org>/installations`
answers fine (200) and is the endpoint to build on.

**(c) trap / `exec > >(tee …)` / `read -r -p` — all three hold.** Harness-tested:

- `read -r -p` still reads the real stdin — only fds 1 and 2 are redirected, so
  stdin remains the terminal. Confirmed: `read got: [typed-by-the-founder]`.
- the EXIT trap's `exit "$rc"` preserves the failing status: the harness's failing
  run printed `cleanup ran: rc=1` and the script exited 1.
- no tee truncation: a 2000-line burst followed by an immediate exit produced
  2001 lines in the record with `LAST-LINE-FROM-TRAP` intact.
- `gh repo delete` inside the trap **does** need `--yes`, and has it. gh's help:
  *"when no repository argument is provided, the `--yes` flag is ignored and you
  will be prompted"* — the argument is provided, so it is non-interactive.
  One residual: the trap's delete is `>/dev/null 2>&1`, so a failure other than the
  pre-checked scope is invisible; the WARNING at line 64 at least names the
  consequence and the manual command.

**(d) `git symbolic-ref HEAD refs/heads/main` on an empty clone — works.** Tested
against the hostile case (remote default `master`): `refs/heads/master` after the
clone, `refs/heads/main` after the line, and the first commit lands on `main`.

**(e) `gh workflow run proof.yml -f pr=N` minutes after the push — sound.**
`workflow_dispatch` needs the file on the default branch: `proof.yml` is in the base
commit pushed to `main` (lines 85–89) before the dispatch at line 134, with the
entire Q2 wait (≥15 s, realistically minutes) in between. gh's documented default ref
is *"the remote's default branch"* — so the `cd "$T/r"` on branch `proof` cannot
misdirect it. `-f pr="$N"` matches the declared required input. Residual, untestable
read-only: GitHub must have registered the new workflow before the dispatch;
the Q2 wait makes that near-certain but it is not guaranteed, and a failed dispatch
aborts under `set -e` into the trap (repo deleted, no marker) — safe, but with the
gh error visible in the record.

**(f) REQUEST_CHANGES then APPROVE from the same App — unresolved; hedged.** See
R2-3, including the two-column table of exactly what the script prints in each case.

**(g) `gh pr merge --squash` under `enforce_admins` with only the App's review —
correctly constructed.** No `--admin`, `required_status_checks: null` so nothing else
can block, `--squash` consistent with `required_linear_history: true`. Non-interactive
because stdout is the tee pipe. The one flaw is R2-6: its refusal reason is discarded.

**(h) the flip's transform vs the live object — correct, field for field.** Ran the
exact jq read-only against `platform` and diffed the result against the live object:

```
  OK  required_status_checks.strict        live=true   put=true
  OK  required_status_checks.checks        live=[{"context":"success-condition (the oracle)","app_id":15368}]
                                            put=[{"app_id":15368,"context":"success-condition (the oracle)"}]
  OK  enforce_admins                       live=true   put=true
  OK  required_linear_history              live=true   put=true
  OK  allow_force_pushes / allow_deletions / block_creations /
      required_conversation_resolution / lock_branch / allow_fork_syncing   live=false  put=false
      restrictions                         live=<absent>  put=null
      required_pull_request_reviews        live=<absent>  put={count 1, dismiss_stale true,
                                                              code_owner false, last_push false}
  live-only keys not in put: ['required_signatures', 'url']
```

Valid JSON (`jq empty` passes). The `app_id: 15368` pin is carried, which the
deprecated `contexts` form would have dropped — round 1's 2.3 is closed. The two
live-only keys are correct omissions: `url` is not a parameter and `required_signatures`
is a separate sub-resource untouched by this PUT. Only `required_pull_request_reviews`
is new. **This is the strongest part of the cure set** — and it is gated behind R2-1,
which stops execution eight lines before it runs. Caveat R2-4 on `contexts`.

**(i) RUNBOOK against the scripts, sentence by sentence — two divergences.**
R2-2 (step 3's *"Only select repositories works too"* is false at step 9) and R2-5
(step 9's *"builds the PUT body from that object"* is not what the script does).
Everything else tracks, including the claims I could check against the world: the
org holds exactly the two repositories step 3 names; `dac8ebf`/PR #140 is the tip;
§4.6 exists at line 1093 and its condition 3 does read `reviews=0`, so step 8's
prerequisite is real; the `.pem` is now deleted at step 7, after the proof at step 5;
`read -rs ANTHROPIC_API_KEY` keeps the key off the command line and out of history.
One wording note: *"The throwaway is deleted on every exit path"* is an *attempt* on
every exit path — the script's own line 64 is more honest than the RUNBOOK's line 83.

**(j) the record file — names, states and numbers only. No value can reach it.**
Checked by construction and by test. The two lines that touch a key value pipe it:
`printf '%s' "$DOOR_APP_ID" | gh secret set …` and the same for the Anthropic key;
`gh secret set DOOR_APP_PRIVATE_KEY … < "$DOOR_APP_PRIVATE_KEY_FILE"` uses a stdin
redirect. A `printf`'s stdout is the pipe to its consumer, not the tee'd fd — proved
with a harness that pushed a marker string through the same shape under
`exec > >(tee …)`: the record contained `27` (the byte count) and
`grep -c` for the marker returned **0**. No `set -x` in any of the three scripts.
Bash's `${VAR:?message}` prints the variable *name*, never the value. The
`gh secret list` line (96) prints names only — proved against a repo that has
secrets. `gh pr create`'s URL is consumed by the `grep -oE` pipeline and never
printed; line 90 prints the repo URL only. Review lines print login, type and state.

One thing does travel that is not a name, state or number: **absolute paths under the
founder's home directory**, printed at line 67 (`record: $RECORD`) and written into
the marker (`record $RECORD`). RUNBOOK line 85 says the record lands under `evidence/`
in the next landing. Before it does, screen it with the repository's own PII test
rather than by eye — a hand-rolled pattern has passed something that gate refused
before. Trimming the record line to a basename removes the question entirely.

---

## The round-2 account

**BLOCKING (2)** — R2-1 `gh api --jq` returns an empty string for JSON null, so both
of the flip's null guards are inverted and the flip refuses on `platform` in exactly
the state it is meant to change, with a message that says the opposite of the truth.
R2-2 the selected-repos installation check calls `/user/installations/…`, which this
token cannot use (403 measured on the parent endpoint, hedge carried for the child),
so a scope the RUNBOOK explicitly blesses makes the flip refuse permanently and
misdiagnose why.

**DEFECT (4)** — R2-3 Q2's expected REQUEST_CHANGES lands on the same reviewer
identity Q1 then needs, and the failure text invites the wrong conclusion; R2-4 the
PUT omits `contexts`, marked Required in the reference (hedged; loud 422, not a
brick) and that body shape is exercised nowhere; R2-5 the PUT is built from a fresh
GET rather than the saved snapshot the RUNBOOK credits; R2-6 the merge refusal — the
proof's whole point — is discarded to `/dev/null`.

**ADVISORY (2)** — R2-7 the local `main` is trusted without a remote comparison
(identical today); R2-8 the throwaway's review rule omits two sub-flags the flip
states explicitly (equivalent by default).

The set is far better than round 1's. Every one of round 1's six blockers is
genuinely closed, and the two hardest cures — the parent-object oracle in the
rollback, and the transform that preserves the `app_id` pin — are correct where I
could measure them. What refuses this round is smaller and sharper: the flip cannot
execute at all on the live object, for a reason that is one jq operator wide and that
the same author already got right in the sibling file. R2-1 alone is enough; R2-2
would surface the moment a founder chose the tighter installation scope; and R2-3
would spend a full proof cycle to teach him something false.

SCRIPTS REFUSED

---

# ROUND 3

*(Round 1's and round 2's verdict lines above are those rounds' verdicts on those
rounds' files. This section re-judges the round-3 set, every check re-run.)*

Digests verified before reading — all five match the coordinator's prefixes, and
two are byte-identical to the round-2 files I already cleared:

```
f4a9add9677b478f35762ad0581ef30e8b8e0e839f2c4f6117dc8bc8f237c111  prove-on-throwaway.sh
dc1f8322281e1611c499ff8ca7155949671ba61ff098c3b2965f8b44b0eaacdf  flip-protection.sh
2c2e943a2ba4939172fc4bc34c20ffee7815c0273875cec9ed6f3a10e106229e  rollback-protection.sh   (unchanged)
c5f00f4287b0259de91e2ad11a73dac8b052a0d835ee968cb85e3504df520adf  proof.yml                (unchanged)
d781b58a56eb7cd8bbe3af6855939642f606925e9615a3b1bc07569d2b42c30d  RUNBOOK.md
```

`bash -n` passes on all three scripts. Live state re-measured and unchanged:
`required_pull_request_reviews` absent, `enforce_admins` true,
`checks: [{context: "success-condition (the oracle)", app_id: 15368}]`, `strict`
true, all other flags false, rulesets `[]`, one collaborator, no App installed, no
secrets on `platform`, no marker on disk. Platform `main` = `dac8ebf` locally,
at `origin/main`, and at the remote.

## The three cures, judged

### R2-1 — cured, and cured at the root

`flip-protection.sh` no longer compares JSON in shell. Lines 62–94 hand the saved
file to Python:

```sh
python3 - "$LIVE" "$PUT" <<'PY'
live = json.load(open(sys.argv[1]))
if live.get("required_pull_request_reviews") is not None:
    sys.exit("REFUSE: a reviews rule already exists; nothing to flip (see %s)" % sys.argv[1])
```

`json.load` gives a real `None`, so the null that `gh api --jq` flattened to an
empty string is now visible. `sys.exit(str)` writes to stderr and exits 1, which
`set -e` turns into an abort before the PUT at line 95. The root cause — JSON
semantics crossing a shell string boundary — is gone rather than patched, and it is
gone for the `restrictions` guard too.

I extracted the heredoc verbatim (31 lines) and ran it against platform's live
object, read-only:

```
  OK   enforce_admins                     live=true  put=true
  OK   required_linear_history            live=true  put=true
  OK   allow_force_pushes / allow_deletions / block_creations /
       required_conversation_resolution / lock_branch / allow_fork_syncing  live=false put=false
  OK   required_status_checks.strict      True True
  OK   required_status_checks.contexts    ['success-condition (the oracle)'] ['success-condition (the oracle)']
  OK   required_status_checks.checks      [{'context': 'success-condition (the oracle)', 'app_id': 15368}] (identical)
  restrictions in put: null | live has key: False
  live-only keys not in put: ['required_signatures', 'url']
  put-only keys: ['required_pull_request_reviews', 'restrictions']
```

Every field restated as it is, the `app_id: 15368` pin carried, `contexts` and
`checks` mutually consistent because both are derived from the same `checks` list,
and the only two live-only keys are correct omissions (`url` is not a parameter;
`required_signatures` is a separate sub-resource this PUT cannot touch). **R2-5 is
cured in the same change** — `sys.argv[1]` *is* `$LIVE`, so the body is now built
from the file the RUNBOOK credits, and the four redundant GETs are down to one.

### R2-2 — cured by deletion, which is the right cure

The `user/installations/<id>/repositories` call is gone. Pre-flight #2 is now only
"an installation exists on the org" (`orgs/$ORG/installations`, which this token
answers — re-measured, 200), and coverage of `platform` is inferred from pre-flight
#4, stated in the script's own header:

> a review by the App can exist only if its installation covers this repository,
> which is why no installation lookup is needed and none is attempted: the user
> token cannot list an installation's repositories

That inference is sound — the App cannot post a review on a repository its
installation does not reach — and it replaces an unanswerable question with one
already being asked. The RUNBOOK sentence round 2 falsified is now true in both
directions: with the lookup gone, *Only select repositories* genuinely works for
the flip as well as the proof, and step 3 lines 45–48 say exactly why.

The 30 sequential REST calls became one GraphQL query. Run read-only against
platform:

```
  n=30 first=111 last=140
  bot-review count (the script's exact jq): 0
```

`pullRequests(last:30)` really does yield the newest thirty (111…140) and the
count is 0 today, so the flip correctly refuses at line 51.

### The Q1/Q2 coupling — cured, and I can prove the premise it rests on

The two-pull-request design removes the shared reviewer slot: PR A carries the door
and is never merged; PR B `git rm`s `.github/workflows/door.yml` from its own head
so no judgement can run on it, and `proof.yml` posts the only review it will ever
receive. The "same App, REQUEST_CHANGES then APPROVE" question no longer arises.

The design rests entirely on one claim: **a `pull_request` workflow deleted in the
head does not run.** The documentation would not settle it — the page I fetched
returned an *inference* ("a workflow deleted from the pull request's head branch
would still run, as GitHub executes the version stored on the default branch")
built on a note that belongs to other events, alongside the genuine quotes
`GITHUB_REF` = "PR merge branch `refs/pull/PULL_REQUEST_NUMBER/merge`" and
`GITHUB_SHA` = "Last merge commit on the `GITHUB_REF` branch". Rather than carry a
summariser's inference either way, I measured it — and the experiment was sitting
in this repository:

```
$ gh pr view 140 --repo librationhq/platform --json headRefName,files
{"branch":"door-the-records-door-runs-in-ci-and-posts-as-libration-door",
 "door_yml":[".github/workflows/door.yml"]}          ← #140 ADDED the file

$ git cat-file -e 'dac8ebf^:.github/workflows/door.yml'
  ABSENT on main before the merge

$ gh run list --branch door-the-records-door-runs-in-ci-and-posts-as-libration-door
  door          | pull_request | completed/success
  ai-code-gates | pull_request | completed/success
  door          | pull_request | completed/success
  ai-code-gates | pull_request | completed/success
```

The `door` workflow ran **twice, on `pull_request` events, on the branch of the very
pull request that added it**, at a time when it did not exist on the default branch.
GitHub therefore enumerates workflow files at the pull request's own ref, not at the
default branch — which falsifies the fetched inference and confirms the coordinator's
claim by the same mechanism in the opposite direction: a file absent from that ref
produces no run. The landed `door.yml` says the same thing about itself (lines
26–31: *"On a `pull_request` event GitHub runs the workflow FROM THE PULL REQUEST'S
OWN REF … a code door corrected an earlier version of this comment"*), which is
corroboration from the artefact rather than from a page about it.

And if the measurement were somehow misapplied, the failure is safe, not silent: a
door run on B would post REQUEST_CHANGES, `reviewDecision` would not read APPROVED,
no marker would be written, and `flip-protection.sh` would refuse. The design cannot
convert this particular wrongness into a flip.

## The seven drives

**(1) workflow absent from B's head — settled by measurement above.** What happens
if it were wrong is stated above: the coupling returns, the proof reports NOT PROVED,
nothing flips.

**(2) a `workflow_dispatch` run's branch is the dispatched ref — confirmed on five
public repositories** (no dispatch runs exist on `platform` to sample):

```
actions/checkout  -> head_branch=main   denoland/deno    -> head_branch=v2.9
nodejs/node       -> head_branch=main   home-assistant/core -> head_branch=dev
microsoft/vscode  -> head_branch=main
```

`gh workflow run` defaults to the remote's default branch (documented: *"Run the
workflow file 'triage.yml' at the remote's default branch"*), `proof.yml` is on
`main`, so `wait_run proof main 40 10` filters on the right branch. The sibling call
is right too: `pull_request` runs carry the head branch name — measured on platform,
`headBranch: "door-the-records-door-runs-in-ci-and-posts-as-libration-door"` — so
`wait_run door door-run 100 15` matches.

**(3) `proof.yml` on the default branch at dispatch time — holds.** It is committed
in the base commit and pushed to `main` at line 105; the dispatch is at line 156,
after PR A's entire door wait (up to 25 minutes). Minutes of slack, not seconds.

**(4) the transform and the two status-check forms.** Transform verified field for
field above. On sending both: I asked the reference directly whether they are
mutually exclusive or whether one takes precedence — *"No such statement exists in
the provided documentation."* So this is **unsettled read-only, and I am carrying it
as a hedge against my own round-2 recommendation** — I asked for both forms; I
cannot prove the pair is accepted. Two things bound the risk. If the combination is
rejected it is a 422: loud, and the protection is untouched. If `contexts` were to
win, round 2's quoted deprecation note applies — *"If any of these checks have
recently been set by a particular GitHub App, they will be required to come from
that app in future"* — and Actions (15368) is the only thing that has ever posted
that context, so the pin is re-derived rather than lost. Either way it is visible:
the after-print at lines 97–102 prints `.required_status_checks.checks`, so
`app_id: null` would show on screen the moment it happened.

**(5) GraphQL ordering and the Bot login shape — both confirmed.** `last:30` returns
111…140 on platform, ascending, i.e. the newest thirty. A real Bot review author,
read from `cli/cli`:

```
{"author":{"__typename":"Bot","login":"copilot-pull-request-reviewer"},"state":"COMMENTED"}
```

`__typename` is `"Bot"` and the login carries **no `[bot]` suffix** in GraphQL,
where REST's `user.login` would read `libration-door[bot]`. The script's
`startswith("libration-door")` matches both spellings, so the asymmetry between
flip's GraphQL predicate (`author.__typename=="Bot"`) and prove's REST predicate
(`user.type=="Bot"`) is correct in each place rather than a copy that drifted.

**(6) the RUNBOOK, sentence by sentence — no divergence found this round.** Step 3's
new paragraph (lines 45–48) accurately describes both scripts. Step 5's account
matches the two-PR flow, including "PR A is never merged" and the one billed call.
Step 9's list matches flip lines 38–56 item for item, and its two new claims are
true: the body is built **from that saved file** (verified — `sys.argv[1]`), and the
status checks go in **both** forms (verified in the emitted body). Checked against
the world again: the org holds exactly the two repositories step 3 names; `dac8ebf`
/ PR #140 is the tip; §4.6 at line 1093 still reads ``exactly `OPEN` · `CLEAN` ·
`reviews=0` ``, so step 8's prerequisite remains real; all four pre-flight paths
exist at `main:` (checked with the script's own `git cat-file -e` loop).

**(7) the record — names, states, numbers, and paths; no value can reach it.** Every
`say`/`echo` argument re-read: section labels, the repo URL, PR numbers, run
statuses, review login/type/state/`submitted_at`, secret *names* from
`gh secret list | awk '{print $1}'`, `reviewDecision`, `mergeStateStatus`, and shas.
The only lines that touch a key value pipe or redirect it —
`printf '%s' "$DOOR_APP_ID" | gh secret set …`, the same for the Anthropic key, and
`gh secret set DOOR_APP_PRIVATE_KEY … < "$DOOR_APP_PRIVATE_KEY_FILE"` — which round
2's harness proved cannot reach the tee'd fd (a marker string pushed through the
same shape produced `27` in the record and `grep -c` = 0). No `set -x`. The new
`merge-err.txt` carries a gh error message, which holds no token. Unchanged
residue: absolute paths under the founder's home directory at lines 83 and 186.

## What is still open — all advisory

- **A1 · the load-bearing guard is printed, not asserted.** Line 155 prints
  `door runs on B's branch (must be 0): …` and falls through to the dispatch whatever
  it says; the error fallback prints `unknown`. The premise is now measured true, so
  this is a missing belt rather than a hole — but it is the one line standing between
  the cured design and the coupling's return, and `[ "$c" = 0 ] || refuse` costs
  nothing. The fixed `sleep 30` before it has the same character.
- **A2 · `contexts` + `checks` together is unverified.** See (4). Loud if rejected,
  visible if precedence surprises.
- **A3 · the proof still trusts the local checkout's `main`** (`grep` for
  `origin/main|git fetch|ls-remote|commits/main` → no hit). Identical today
  (`dac8ebf` locally, at `origin/main`, and at the remote), and the pre-flight
  already holds both halves, so one line closes it. This is the one I would close
  first, because the marker records `door files from platform main $MAIN` — a
  records claim about a sha the script never checked against the server.
- **A4 · the throwaway's rule omits two sub-flags the flip now states**
  (`require_code_owner_reviews`, `require_last_push_approval`). Both default false,
  so the rehearsal is equivalent; minting the identical body would make that visible
  instead of inferred.
- **A5 · `protection-before-<utc>.json` is a GET body, not a PUT body** — it carries
  `url`, `enabled` wrappers and `required_signatures`. It is evidence, and nothing
  in the scripts treats it as a restore artefact; but a founder in trouble might try
  `gh api --method PUT … --input protection-before-*.json` and get a 422. One line in
  the RUNBOOK would say so.
- **A6 · `reviews(first:50)`** in the GraphQL query would truncate a pull request with
  more than fifty reviews, under-counting the App's. Not a risk at this repository's
  scale.
- **A7 · the record's absolute home paths** — screen the file with the repository's
  own PII test, not a hand-rolled pattern, before it lands under `evidence/`.

## The round-3 account

**BLOCKING: none. DEFECT: none. ADVISORY: seven.**

Both of round 2's blockers are cured at the root rather than patched — the null now
crosses into Python instead of a shell string, and the endpoint the token cannot call
was deleted rather than worked around, with the fact it was reaching for supplied by
a check already present. R2-5 and R2-6 fell out of the same two changes. And the
sharpest defect is answered by a design whose one load-bearing premise I could settle
by measurement in this repository rather than by reading: the door ran on the pull
request that added it, when `main` did not have it.

I walked the whole of `prove-on-throwaway.sh` again for first-run failures and found
none. The constructs I could test, I tested: `[ … ] && break` inside a function inside
a command substitution does not abort under `set -euo pipefail`; both jq engines index
a null `required_status_checks` without error, so `rollback-protection.sh` will not
die on the throwaway before the marker is written; the trap preserves a failing status;
`read -r -p` still reads the terminal under `exec > >(tee …)`; the marker handshake
between the two scripts still matches byte for byte. Every failure path I can construct
ends at *no marker, no flip* — and `rollback-protection.sh`, unchanged since round 2
and re-verified against the live phantom today, remains the way back.

SCRIPTS SAFE

---

# ROUND 4

A delta review of `prove-on-throwaway.sh` only, as asked. The other four files are
byte-identical to the set I cleared in round 3 — re-hashed, not assumed:

```
c32f4c0a7cf24b2006695366979b2d7fbf59365dd47cd250cd3b1b6d6a768611  prove-on-throwaway.sh   (new)
dc1f8322281e1611c499ff8ca7155949671ba61ff098c3b2965f8b44b0eaacdf  flip-protection.sh      (= round 3)
2c2e943a2ba4939172fc4bc34c20ffee7815c0273875cec9ed6f3a10e106229e  rollback-protection.sh  (= round 3)
c5f00f4287b0259de91e2ad11a73dac8b052a0d835ee968cb85e3504df520adf  proof.yml               (= round 3)
d781b58a56eb7cd8bbe3af6855939642f606925e9615a3b1bc07569d2b42c30d  RUNBOOK.md              (= round 3)
```

`bash -n` passes. 192 → 196 lines, 11,310 → 11,737 bytes.

## Nothing else moved — proved by construction, not by inspection

Rather than eyeball a diff against a file I no longer hold, I took the **new** file,
inverted only the two hunks the coordinator claims (dropped lines 72, 73, 157, 159;
reverted 74 and 158 to their round-3 text), and hashed the result:

```
  reconstruction sha: f4a9add9677b478f35762ad0581ef30e8b8e0e839f2c4f6117dc8bc8f237c111
  round-3 sha       : f4a9add9677b478f35762ad0581ef30e8b8e0e839f2c4f6117dc8bc8f237c111
  >>> EXACT MATCH
```

The reconstruction is byte-identical to the file I cleared in round 3. Since the two
hunks are sufficient to carry the new file back to that exact digest, they are the
**entire** change. Nothing else moved, and this is a cryptographic statement rather
than a reading. The diff they represent:

```diff
 72c72,74
-say "   installation: $sel · delete_repo: present · door files on platform main ${MAIN:0:7}: present"
+REMOTE_MAIN=$(gh api repos/librationhq/platform/git/ref/heads/main --jq .object.sha)
+[ "$MAIN" = "$REMOTE_MAIN" ] || refuse "local main $MAIN is not the server's main $REMOTE_MAIN — pull first; the marker records the sha the door files came from"
+say "   installation: $sel · delete_repo: present · door files on platform main ${MAIN:0:7} (== origin): present"
 155c157,159
-say "   door runs on B's branch (must be 0): $(gh run list … || echo unknown)"
+runsB=$(gh run list --repo "$REPO" --workflow door --branch proof-mechanics --json databaseId -q length 2>/dev/null || echo unknown)
+say "   door runs on B's branch (must be 0): $runsB"
+[ "$runsB" = 0 ] || refuse "a door run exists on B's branch ($runsB) — the coupling the two-pull-request design removes is back; the proof stops here"
```

## A3 — the local checkout is now bound to the server's `main`

The endpoint is real and answers this token; ran it read-only:

```
  remote(git/ref/heads/main): dac8ebffa53b77f8cecb8eda3e356a31ef1e9f2f
  local  (rev-parse main)   : dac8ebffa53b77f8cecb8eda3e356a31ef1e9f2f
  EQUAL -> pre-flight passes
```

`GET /repos/{owner}/{repo}/git/ref/{ref}` with `ref = heads/main` is the singular-ref
form and returns `.object.sha` — correct path, correct field. The refusal message
names both shas and says what to do, and it names *why* it matters ("the marker
records the sha the door files came from"), which is the records claim the check
exists to protect. My round-3 A3 is closed.

If the `gh api` itself fails, the command substitution's status propagates through the
assignment and `set -e` aborts — also before anything is created.

**Refuse-before-create, verified by line order:**

```
72: REMOTE_MAIN=$(gh api …)
73: [ "$MAIN" = "$REMOTE_MAIN" ] || refuse …
76: T="$(mktemp -d)"
88: trap cleanup EXIT
91: gh repo create …
92: CREATED=1
```

The guard fires at line 73 — nineteen lines before the repository is created, three
before the temp directory exists, and **before the EXIT trap is even installed**. So
on this refusal there is nothing to delete and nothing to clean up, which is the
right shape: no trap needed because no state exists. The record still captures the
REFUSE line, since stdout has been tee'd since line 39; the only cosmetic loss is
that the trap's closing `record: $RECORD` line does not print on a pre-flight refusal.

One note, not a finding: the hunk hardcodes `librationhq/platform` rather than
deriving it from `$PLATFORM`. That is correct for the intent — the door files must
come from *platform*, whatever local path `LIBRATION_REPO` points at — and it is
fail-safe if that variable were pointed at a fork, because the shas would differ and
the script would refuse.

## A1 — the guard is now asserted, and the error path refuses

The count is stored, printed, then tested. I checked every value it can take:

```
  runsB=[0]        -> passes
  runsB=[1]        -> REFUSES
  runsB=[unknown]  -> REFUSES
  runsB=[]         -> REFUSES
```

So the `|| echo unknown` fallback from a failed `gh run list` now **stops the proof**
instead of falling through to the dispatch — which was the specific hole in round 3's
A1. Empty (a silent gh success with no output) also refuses.

The choice of `=` over `-eq` is load-bearing and correct. A numeric test would have
been a fatal error on the non-numeric fallback rather than a clean refusal — verified:

```
$ [ "unknown" -eq 0 ]
  [: integer expression expected: unknown
```

Under `set -e` that would still stop, but as a raw bash error instead of the script's
own sentence. The string test gives the founder the reason.

This refusal fires at line 159, **after** `CREATED=1` (line 92) and after the trap is
installed (line 88) — so the throwaway is deleted on the way out and the record
carries the message naming exactly what went wrong ("the coupling the two-pull-request
design removes is back"). That is the correct side of the create boundary for this
guard, and the opposite side from A3's: both are where they belong.

## The round-4 account

**BLOCKING: none. DEFECT: none. New advisories: none.** Round 3's A1 and A3 are
closed; A2, A4, A5, A6 and A7 stand unchanged and unaffected, each already recorded
above as advisory.

Both hunks do exactly what they claim, neither reaches past its own concern, and the
digest reconstruction rules out any other edit. The two guards land on opposite sides
of the creation boundary for the right reasons — A3 before anything exists, A1 where
the trap can clean up — and the second one's failure mode was the thing I asked for:
a `gh` failure now refuses instead of passing.

SCRIPTS SAFE

---

# ROUND 5

Digests, run here rather than taken from the message:

```
295ec72d517fa1489e6e48a79524851d83d019bdb0b52e07eb5075d3ee8aae64  flip-protection.sh      (new; was dc1f8322…)
c32f4c0a7cf24b2006695366979b2d7fbf59365dd47cd250cd3b1b6d6a768611  prove-on-throwaway.sh   (= round 4)
2c2e943a2ba4939172fc4bc34c20ffee7815c0273875cec9ed6f3a10e106229e  rollback-protection.sh  (= round 4)
c5f00f4287b0259de91e2ad11a73dac8b052a0d835ee968cb85e3504df520adf  proof.yml               (= round 4)
32a8cad04be49b993c319840c4255ef60240ccdcdc202b01ddaa8ae0d40236b7  RUNBOOK.md              (CHANGED; was d781b58a…)
```

`bash -n` on `flip-protection.sh`: OK. 104 → 107 lines, 6,591 → 6,865 bytes.

## R5-1 · DEFECT — the delta declaration was wrong: RUNBOOK.md also changed

The message says *"The other four files are unchanged."* Three of them are —
`prove-on-throwaway.sh`, `rollback-protection.sh` and `proof.yml` re-hash to their
round-4 values exactly. **`RUNBOOK.md` does not.** `d781b58a…` → `32a8cad0…`,
155 → 171 lines, 8,606 → 9,502 bytes, with three substantive edits (below).

I am recording this as a finding rather than a footnote because a delta review is
built on the declaration. Had I checked only what was declared, I would have missed
a rewritten step 1 that retires one of the artefacts I am charged with, and a step 9
that no longer describes the guard this very round tightened. It is the failure the
coordinator himself named in round 2 — *"a cure applied where I was looking may have
moved a defect elsewhere"* — arriving from the other direction.

The remedy is one line in the next message: name every file whose digest moved.

## The declared change — flip-protection.sh

**Proved to be the only change to that file.** Same method as round 4: I took the new
file, inverted only the claimed hunk (dropped the three new comment lines 51–53,
reverted lines 49 and 55 to their round-3 text) and hashed the result —
`dc1f8322281e1611c499ff8ca7155949671ba61ff098c3b2965f8b44b0eaacdf`, byte-identical to
the flip I cleared in rounds 3 and 4. The Python transform, the four other pre-flight
checks, the snapshot and the PUT are all untouched. The diff:

```diff
 49c49
-  --jq '[… select(.author.__typename=="Bot" and (.author.login|startswith("libration-door")))] | length') \
+  --jq '[… select(.author.__typename=="Bot" and (.author.login|startswith("libration-door")) and (.state=="APPROVED" or .state=="CHANGES_REQUESTED"))] | length') \
 50a51,53
+# A COMMENTED review is the door saying it could not judge (exit 2); it proves posting
+# but not judging, and a door that cannot judge would make main unmergeable after the
+# flip. Only a verdict — APPROVED or CHANGES_REQUESTED — counts here.
 52c55
-  || refuse "the App has posted no review on any of the last 30 pull requests of $REPO. Its path is unproven here: …"
+  || refuse "the App has posted no VERDICT (APPROVED or CHANGES_REQUESTED) on any of the last 30 pull requests of $REPO. Its judging path is unproven here: let one pull request be judged by the door first (RUNBOOK step 8); a COMMENTED review means it could not judge."
```

### (1) The selector — valid, and it discriminates. Measured.

Run read-only against the live GraphQL shape I verified in round 3:

```
  new selector on platform (expect 0 today): 0
```

Syntax is accepted, the `and`-chain binds as intended, and the count is 0, so the
flip still correctly refuses today. But 0 → 0 proves nothing about the *filter*, so I
ran old and new selectors against a repository that actually has Bot reviews:

```
  cli/cli, last 60 pull requests
  all Bot reviews (no state filter): 55
  Bot reviews with a VERDICT state:  0
  distinct Bot review states seen:   [{"state":"COMMENTED","n":55}]
```

Fifty-five Bot reviews, every one of them `COMMENTED`. The **old** selector would
have counted all 55 and passed; the **new** one counts 0 and refuses. That is the
guard's whole purpose, demonstrated on live data — and it also shows that a bot
posting only COMMENTED reviews is the ordinary case in the wild, not a corner.

### (2) DISMISSED is excluded — and so is everything else, by construction

Introspected the enum rather than trusting the message's list:

```
$ gh api graphql -f query='{ __type(name:"PullRequestReviewState"){ enumValues{ name } } }'
["PENDING","COMMENTED","APPROVED","CHANGES_REQUESTED","DISMISSED"]
```

Exactly five. The selector is a **whitelist of two**, not a blacklist of the rest, so
`DISMISSED`, `COMMENTED` and `PENDING` are all excluded — and any state GitHub adds
in future is excluded by default rather than silently counted. That is the correct
shape for a guard on the most dangerous command in the campaign.

The `DISMISSED` case is worth naming precisely, because the reasoning runs the way
the message says: before the flip there are none (nothing dismisses reviews), and
after the flip `dismiss_stale_reviews: true` will produce them on every push. A
dismissed approval is no longer an approval, so counting one as proof of a working
judging path would be wrong — and it isn't counted. The guard is also read only
*before* a flip, so the post-flip case cannot reach it anyway; excluding it is belt
over braces, correctly fastened.

### (3) The refuse text is accurate about door.yml — quoted from the landed file

`.github/workflows/door.yml` at `dac8ebf`, the mapping the text depends on:

```sh
          case "$CODE" in
            0) EVENT=APPROVE ;;
            1) EVENT=REQUEST_CHANGES ;;
            *) EVENT=COMMENT ;;
          esac
```

and `tools/door.py`'s own docstring on what reaches that `*`:

> Exit 2 means "the door could not judge"; its reason is written into the report …
> and the workflow posts it as a COMMENT: never an APPROVE, and never a
> REQUEST_CHANGES either, because a transport failure and a genuine refusal must not
> be indistinguishable in the founder's name.

So on `platform` a COMMENTED review by this App can only come from the `*)` branch —
exit 2, could not judge. The comment's claim and the refuse message's claim are both
exactly right. (`event=COMMENT` yields review state `COMMENTED`; `APPROVE` →
`APPROVED`; `REQUEST_CHANGES` → `CHANGES_REQUESTED`.) The one thing that keeps this
true is that `proof.yml` — the other thing that posts as the App — never lands on
platform; the file says so in its first line, and `flip-protection.sh` never installs
it.

The motivation checks out too. The staged model landing really does what the message
says: `build/model/pkg/tools/door.py` sets `MODEL_DEFAULT = "claude-fable-5-1"`, adds
`--effort` from `DOOR_EFFORT`, and passes `effort=effort` into the seam;
`build/model/pkg/.github/workflows/door.yml` adds `DOOR_EFFORT: ${{ vars.DOOR_EFFORT }}`.
If that field is wrong for the live API the seam raises, `door.py` exits 2, the
workflow posts COMMENT — and this guard is what stops a non-judging door from being
mistaken for a working one at the moment `main` becomes unmergeable without it. The
guard is well-aimed. (I did not audit that landing; it is not in my charge.)

### (4) `bash -n` — passes. Digest recorded above.

## The undeclared change — RUNBOOK.md, three edits

### R5-2 · DEFECT — step 9 was not updated for the gate this round tightened

The script now requires a **verdict**. Step 9 still promises only a review:

> `flip-protection.sh` refuses unless it reads, live from `platform`: … **at least
> one review posted by the App on a pull request of this repository** (step 8 …)

And step 8, which step 9 points at, does not warn that a could-not-judge COMMENT will
not satisfy it — it says only *"A REQUEST_CHANGES from the door is a refusal to cure
like any other."* That sentence is compatible with the new guard (REQUEST_CHANGES
passes), but the case the guard exists for is the one step 8 is silent about, and it
is the case the model landing makes newly likely.

The divergence runs the safe way — the script is stricter than the document, not
looser, and its refuse message is more informative than the paragraph it points at.
The cost is one confusing invocation. But the RUNBOOK is the founder's contract, and
after five rounds of holding it to the scripts, this is the one line that now
under-describes them. Step 9 should say "verdict (APPROVED or CHANGES_REQUESTED)",
and step 8 should say that an exit-2 COMMENT does not count.

Same class, smaller: step 5 still says the proof *"refuses unless the scope, the
installation and the door files on platform's `main` are all present"* and does not
mention round 4's local-equals-remote guard.

### R5-3 · ADVISORY — step 1 retires `manifest-form.html`, on reasoning that overstates

New step 1 has the founder hand-fill GitHub's form, with this parenthetical:

> (`build/identity/manifest-form.html` also exists — a one-button page that POSTs the
> manifest to the same address — but GitHub's manifest flow is a three-step handshake
> that expects a server to exchange a temporary code afterwards, which a local page
> cannot do; use the form above.)

Half right. The *code exchange* does need a server — round 1 established that, quoting
the docs: GitHub redirects to `redirect_url` with a temporary code exchangeable at
`POST /app-manifests/{code}/conversions` for the App id and private key. But the
*pre-fill* does not: a cross-origin form POST is permitted, the target and field name
are correct, and round 1 verified the page's object parses byte-equal to
`door-app-manifest.json`. The page would have worked for what it was for; the
discarded code was deliberate, and right, because the key must reach his disk and not
a page.

So this is a choice, not a correction, and the choice is defensible — hand-filling
removes a flow whose second half is unusable. What it adds is transcription risk, so
I checked the substitute against the manifest, value by value:

| RUNBOOK says | `door-app-manifest.json` |
|---|---|
| name `libration-door` | `"name": "libration-door"` |
| Homepage `https://github.com/librationhq/platform` | `"url": "https://github.com/librationhq/platform"` |
| untick **Active** | `"hook_attributes": {"active": false}` |
| Contents Read-only · Metadata Read-only · Pull requests Read and write · Checks Read-only | `{"checks":"read","contents":"read","metadata":"read","pull_requests":"write"}` |
| Subscribe to events: none | `"default_events": []` |
| **Only on this account** | `"public": false` |

All six faithful, and the "every other permission stays *No access*" line closes the
gap a manifest would have closed automatically. The instruction is safe to follow.

### R5-4 · ADVISORY — the new ruling citation does not resolve on `platform` today

Step 6 now cites *"the founder's ruling of 2026-09-10 (`exchange/RULINGS_2026-09-08.md`,
ruling 7)"*. That path does not exist on platform's `main`:

```
$ ls "…/Libration AI Platform/exchange/RULINGS_2026-09-08.md"   → No such file
$ git ls-files | grep -i ruling
  exchange/RULINGS_2026-09-02.md   exchange/RULINGS_2026-09-03.md   exchange/RULINGS_2026-09-05.md
```

Before calling it a phantom I looked for it, and found it — **staged, not landed**, at
`build/ruling/pkg/exchange/RULINGS_2026-09-08.md`. The content is accurate:

```
## Round 6 — 2026-09-10, the door's model
7. **THE MODEL THE DOOR JUDGES WITH — RULED: THE MOST CAPABLE MODEL AVAILABLE TO
   THE HARNESS, AT THE HIGHEST OR SECOND-HIGHEST REASONING EFFORT, NEVER …
   **RATIFIED IN TEXT: 2026-09-10** — his own words, the day they were said.
```

So the ruling is real, the number is right, the date is right, and the paraphrase is
faithful. Only the path is ahead of itself. The RUNBOOK hedges the *variables*
("after the door's model landing merges") but not the *citation*, so a founder who
follows it today finds nothing. One clause — "once the ruling landing merges" — fixes
it, or cite the staged path until then.

## The round-5 account

**BLOCKING: none. DEFECT: two** — R5-1 the delta declaration omitted a changed file;
R5-2 RUNBOOK steps 8 and 9 do not describe the tightened gate. **ADVISORY: two new**
(R5-3, R5-4), plus round 3's A2, A4, A5, A6, A7 standing unchanged.

The declared change is the best-evidenced hunk of the five rounds. It is provably the
only edit to its file; the selector is a whitelist over an enum I introspected rather
than assumed; and its effect is demonstrated on live data where the old selector
would have passed 55 reviews and the new one passes none. Its stated reason holds up
against the staged landing it anticipates, and its refuse text is accurate against
the two files it describes, quoted from both.

What refuses nothing but is worth the founder's minute: the document has drifted
behind the scripts in three places, and the message that asked me to look at one file
was wrong about a second. Neither can brick `main` — every divergence found runs in
the direction of the script being stricter than the page — so the set remains safe to
run under his hand.

SCRIPTS SAFE

---

# ROUND 6

Digests, run here:

```
e9080a902931aac93c77540247bff1258cba732ac4f8dda6a788cd41ec00f724  prove-on-throwaway.sh   (CHANGED; was c32f4c0a…)  196 → 213 lines
295ec72d517fa1489e6e48a79524851d83d019bdb0b52e07eb5075d3ee8aae64  flip-protection.sh      (= round 5)
2c2e943a2ba4939172fc4bc34c20ffee7815c0273875cec9ed6f3a10e106229e  rollback-protection.sh  (= round 4)
c5f00f4287b0259de91e2ad11a73dac8b052a0d835ee968cb85e3504df520adf  proof.yml               (= round 4)
aaf032d19a94af86bba0a5577ef32ce08a044d0b441cd327deff32bc6907a646  RUNBOOK.md              (CHANGED; was 32a8cad0…)  171 → 178 lines
```

Two files moved and **both were declared** — round 5's R5-1 was heeded. `bash -n` on
`prove-on-throwaway.sh`: OK.

Live state re-measured, and it corroborates the account in the message on every
number I could reach:

```
  org installations: id=160437005 app_id=4890320 slug=libration-door selection=all
  secrets on platform (names only): DOOR_APP_ID DOOR_APP_PRIVATE_KEY
  App reviews on platform (flip pre-flight #4 selector): 0
  protection reviews rule absent: true      marker present: no
```

So: the App exists with the id he gives, the installation covers all repositories,
the hand's two secrets are on `platform` and the model key is not, and the flip would
still refuse today at pre-flight #4. The founder's three records read in full — 76,
143 and 143 bytes:

```
prove-on-throwaway.sh: line 42: ANTHROPIC_API_KEY: export ANTHROPIC_API_KEY
== 0 · pre-flight, before anything is created ==
REFUSE: /Users/deepankerseth/Downloads/libration-door.2026-09-09.private-key is not readable
```

They confirm what the message says, and they show the guards working in the world:
both mistakes were caught **before anything was created**, which is where round 4 put
that boundary. Screened for leakage — no `sk-…`, no `BEGIN … PRIVATE KEY`, no `gh?_…`
in any of the three. The record discipline held under a real, failed run.

## The six drives

**(1) The deferred path, read end to end — every later variable is defined, and the
numeric test never sees the word.**

```sh
Q2_MODE=$([ -n "${ANTHROPIC_API_KEY:-}" ] && echo throwaway || echo deferred)
…
else
say "== 4 · Q2 DEFERRED — …"
NA=none; stA="not run (deferred)"; DOOR_REVIEWS=deferred
fi
```

All three variables used downstream are assigned in **both** branches, so `set -u`
cannot trip: `NA` in the marker's first line, `stA` in the throwaway marker line and
the NOT-PROVED line, `DOOR_REVIEWS` in both the gate and the NOT-PROVED line.
`ANTHROPIC_API_KEY` itself is read only through `${ANTHROPIC_API_KEY:-}` at line 46
and inside the `Q2_MODE = throwaway` branch at step 2 — never bare — so the `set -u`
that produced the founder's first failed record cannot now fire on it.

The gate:

```sh
q2_ok=0
if [ "$DOOR_REVIEWS" = deferred ]; then q2_ok=1; elif [ "$DOOR_REVIEWS" -ge 1 ] 2>/dev/null; then q2_ok=1; fi
```

Ran the exact construct under `set -euo pipefail` across every value it can hold:

```
  DOOR_REVIEWS=[deferred] -> q2_ok=1      DOOR_REVIEWS=[0]   -> q2_ok=0
  DOOR_REVIEWS=[1]        -> q2_ok=1      DOOR_REVIEWS=[]    -> q2_ok=0
  DOOR_REVIEWS=[3]        -> q2_ok=1      DOOR_REVIEWS=[abc] -> q2_ok=0
  survived set -e: yes   exit=0
```

The `elif` short-circuits, so `[ "deferred" -ge 1 ]` is never evaluated — the claim
holds. And the two non-numeric cases that *do* reach the numeric test (`""`, `abc`,
which only arise if the jq count came back malformed in throwaway mode) fail closed
to `q2_ok=0` with the error swallowed, rather than aborting or passing. A failing `[`
in an `elif` condition is exempt from `set -e`, which the probe confirms.

**(2) The marker still carries the substring the flip greps.** Checked wrap-safe by
extracting the pattern from `flip-protection.sh` and searching the writer:

```
  pattern   : 'Q1 reviewDecision=APPROVED merged=MERGED'
  written by: say "Q1 reviewDecision=APPROVED merged=MERGED — proof.yml posted the App's APPRO…
  MATCH
```

The Q1 line is byte-identical in both modes; only the Q2 line branches. The flip reads
the Q1 line and nothing else from the marker, so the handshake is unaffected by the
deferral — which is the right coupling.

**(3) Does deferring Q2 weaken the flip? No — on the axis that matters it is
strictly stronger. One thing it does not cover.**

The throwaway's Q2 asked only *"does a review by the App exist?"* — any state,
including the COMMENT that means the door **could not judge**. Pre-flight #4, as
tightened in round 5, requires an `APPROVED` or `CHANGES_REQUESTED` review by the App
on `platform`. That is a higher bar than the thing it replaces, and it is taken on the
repository that matters. It also transitively requires everything Q2 would have
required and more: all three secrets on `platform` (door.yml is silent without
`ANTHROPIC_API_KEY`), the installation covering `platform`, `door.yml` on `main`, the
seam importing, the rubric resolving, the model call completing, and `door.py`
returning 0 or 1 rather than 2. Q1 — the half the deferral keeps on the throwaway —
still proves that a token minted by `actions/create-github-app-token` from these two
secrets posts a review that GitHub counts, and that a pull request merges on it alone.
Nothing about Q1 needed the model key.

What the substitution does **not** cover: the first exercise of the judging path now
happens on a **real pull request in the landing queue** instead of a disposable
repository. If `door.py` exits 2 there, `door.yml`'s last step exits 1 and that
landing's checks go red on `platform`. That is not a brick — the rule is not on yet,
and the flip will refuse until a verdict exists — but a real landing wears the first
failure, where the throwaway would have worn it for free. Worth one sentence to the
founder, not a refusal.

Second, smaller: with Q2 deferred, `door.yml` is never exercised on the throwaway at
all, so nothing rehearses its toolchain install and import path before it runs on
`platform`. Against that, `platform`'s own tree is the more faithful subject than the
throwaway's synthesised `packages/` (two `touch`ed `__init__.py` files), so this cuts
both ways and I would not spend a run on it.

**(4) Nothing can post a COMMENT that changes PR B's `reviewDecision`. Three
independent barriers.**

- PR B's head has no `door.yml`, so no `pull_request` run of the door can exist on it
  — the point I settled by measurement in round 3 (the door ran on the very PR that
  *added* it, when `main` had no copy).
- In deferred mode the throwaway has only two secrets, and the landed workflow gates
  on three: `DOOR_CONFIGURED: ${{ secrets.DOOR_APP_ID != '' && secrets.DOOR_APP_PRIVATE_KEY != '' && secrets.ANTHROPIC_API_KEY != '' }}`.
  With the model key absent that is `false`, every judging step is skipped, and the
  only step that runs is an `echo`. Even a door run could not post.
- `[ "$runsB" = 0 ] || refuse` (round 4's A1) stops the proof if a run exists anyway,
  and the `unknown` fallback refuses too.

`proof.yml` posts exactly one review, `event=APPROVE`. In deferred mode PR A is never
created, so no door run exists anywhere in the repository. Clean.

**(5) `bash -n`** — passes. **(6) RUNBOOK step 5** — see R6-2: yes, it needs more than
a sentence.

## R6-1 · DEFECT — the script's own header, the RUNBOOK and DESIGN.md still assert the invariant this run inverted

The change exists because **the hand now runs the proof**, reads the `.pem`, and pipes
it into a repository's Actions secrets. The founder directed it and the ruling records
it honestly. The three founder-facing texts do not.

`prove-on-throwaway.sh`, lines 5–7 — unchanged:

> \# Run by the FOUNDER, from his own shell, while the App's .pem is still on his
> \# disk (RUNBOOK.md step 5). **The hand never runs this: it needs the private key,
> \# and the key never passes through the hand's shell.**

`RUNBOOK.md`, lines 8–14 — unchanged since round 3:

> **The App's private key must never pass through the hand's shell**; that is the
> whole point of the identity. So every step that creates, holds or copies the key is
> the founder's, and the proof that the identity works is run from his shell while the
> key is still on his disk — **never from the hand's**. … the hand's shell runs as the
> same user and could read it, **and does not** — that window is covenant.

`DESIGN.md` lines 65–66 — unchanged (digest `5fba81f8…`, mtime still 2026-09-08):

> - **The maker cannot borrow it**, because the key is never on this laptop. The door
>   runs as a workflow; the maker runs in a shell that has no path to it.

Every clause is now contrary to what happened. Set against the ruling the same change
is recorded in — `build/ruling/pkg/exchange/RULINGS_2026-09-08.md`, item 8:

> The hand said what this costs — **the key passes through the maker's shell once** —
> and proceeded on his word. … **the founder generates a fresh private key on the
> App's page after the campaign parks and sets it himself, so the key the hand
> touched is revoked.** Until that rotation, the key's exclusion from the maker's
> shell is covenant, not mechanism, **and this record says so.**

That is the right disclosure: the cost named, the compensating controls named (Q1
only, model key never in the hand's shell, Q2 proven on `platform`, rotation
afterwards), and the residual honestly labelled covenant. The defect is that **only
the ruling says it.** The script that does the thing denies it in its own header; the
runbook the founder reads denies it; the design document denies it more strongly than
either. In a campaign whose door checks banner facts sentence by sentence, and whose
record and documents land under `evidence/`, three artefacts carrying a false
statement of the phase's central security property is the most consequential
documentary defect I have found in six rounds.

It breaks nothing and bricks nothing — hence not blocking — but it must be cured
before any of this lands. The cure is small: the header and the runbook paragraph
should say what item 8 says, and point at it.

## R6-2 · DEFECT — steps 8 and 9 now match the scripts; step 5 does not

Two thirds of the claim in the message is right, and I want to credit it precisely.
**Step 8** now reads:

> A REQUEST_CHANGES from the door is a refusal to cure like any other, and **it counts
> as a verdict; a COMMENT does not** — it is what the door posts when it could not
> judge (exit 2 …), and the flip's pre-flight refuses on it …

**Step 9** now reads:

> **at least one verdict — APPROVED or CHANGES_REQUESTED, never a COMMENT — posted by
> the App on one of the last thirty pull requests of this repository**

Both are exact against `flip-protection.sh`'s selector and its `last:30` window. Round
5's R5-2 is closed.

**Step 5 is not.** It gained one clause — the local-`main`-equals-server-`main`
sentence, which closes round 5's minor — and nothing about the mode this round adds.
`grep -ci defer RUNBOOK.md` → **0**. It still:

- is headed *"Prove it on a throwaway, **from your shell**, with the `.pem` still on
  disk"*, and shows the three-variable invocation with `read -rs ANTHROPIC_API_KEY` as
  though it were required;
- says the script *"sets the same **three** secrets there"* — deferred mode sets two;
- describes PR A and Q2 unconditionally — *"one billed model call; PR A is never
  merged"* — with no hint they may not happen;
- says the marker is written *"**only when Q1 is APPROVED and merged and Q2 posted**"*
  — which is now false: `q2_ok=1` when `DOOR_REVIEWS = deferred`, and the marker is
  written with a `Q2 DEFERRED` line.

That last one is a runbook-versus-script contradiction about the artefact that gates
the most dangerous command in the campaign. It causes no operational harm — the flip
greps only the Q1 line and independently demands a platform verdict — but a founder
reading step 5 would believe the marker attests something it may not. Step 5 needs a
short paragraph: the key is optional, what deferral means, and that the flip's
pre-flight #4 is where Q2 is then proven.

The script's header has the same gap in its own summary (*"The marker is written only
when Q1 is APPROVED and merged AND Q2 posted a review by the App"*, lines 22–23), and
its Usage block still lists three variables while the comment thirteen lines below
declares one of them optional — an internal contradiction inside one file.

Cosmetic, mentioned once: in deferred mode the marker's first line reads `PR A #none
(the door)` immediately above a line saying Q2 was deferred.

## R6-3 · ADVISORY, outside my charge — the ruling file's own headline count is stale

Found while verifying the citation, and cheap to say. The closing summary of
`build/ruling/pkg/exchange/RULINGS_2026-09-08.md` reads:

> *__Six items__ are recorded above: the four-phase order with the landing hold (1),
> … and the sealed lane (6).*

I enumerated the split beneath it rather than trusting the number:

```
1. THE LANDING IN FLIGHT…   2. THE AGENT IDENTITY…      3. THE VAULT'S TIER 0…
4. RULING 5 … AMENDED…      5. THE SEALED RESTATEMENT…  6. exchange/sealed-lane/…
7. THE MODEL THE DOOR JUDGES WITH…                      8. THE PROOF RUN BY THE HAND…
  items found: 8
```

Eight items, a summary claiming six, and items 7 and 8 — the two that this round's
work rests on — absent from the enumeration. That is a §4.7 check-3 failure waiting
for the door that lands it. It belongs to that landing's own doors, not to mine; I
raise it only because the RUNBOOK now cites the file and I had to read it.

## The round-6 account

**BLOCKING: none. DEFECT: two (R6-1, R6-2). ADVISORY: one new (R6-3), plus round 3's
A2, A4, A5, A6, A7 and round 5's R5-3, R5-4 standing.**

The mechanics of the change are sound, and I could check nearly all of them by
running rather than reading: the deferred branch defines every variable it owes
downstream, the numeric gate never meets the word `deferred`, the marker handshake is
byte-identical, and three independent barriers keep any COMMENT off PR B. Deferring
Q2 does not weaken the flip — pre-flight #4 asks for a verdict where the throwaway
asked only for a review, so the substitution trades up — and the one thing it costs is
that a real landing, rather than a disposable repository, wears the first failure of
the judging path.

So the verdict below is about the scripts, and I want the distinction on the record:
**the scripts are safe to run; the documents around them are not yet true.** Three
artefacts — the script's own header, the runbook the founder reads, and the design
document — still state that the key never passes through the hand's shell, on the
morning after it did, by his direction, with the cost correctly disclosed in a ruling
none of them points at. Nothing there can brick `main`. All of it should be cured
before a banner is drawn from these files or the record lands under `evidence/`.

SCRIPTS SAFE

---

# ROUND 7

Digests, run here — and I hashed the two context files as well, which is how I found
the change nobody named:

```
a40638301e3785cf18cef64190116b0c46d3cfbb94d5f9d140ebdedda9efe61c  prove-on-throwaway.sh   (CHANGED, declared; was e9080a90…)
295ec72d517fa1489e6e48a79524851d83d019bdb0b52e07eb5075d3ee8aae64  flip-protection.sh      (= round 5)
2c2e943a2ba4939172fc4bc34c20ffee7815c0273875cec9ed6f3a10e106229e  rollback-protection.sh  (= round 4)
c5f00f4287b0259de91e2ad11a73dac8b052a0d835ee968cb85e3504df520adf  proof.yml               (= round 4)
85078371c8b64ecdbaaf3c223d13c49faf20bb2f64f0461d4caf429ff97e0f5b  RUNBOOK.md              (CHANGED, declared; was aaf032d1…)
d80cf62d883c39da771f6ed977b61c04d17a287debb972b2a9d07299fb16bf54  DESIGN.md               (CHANGED, declared; was 5fba81f8…)
e97c3c2883915f7e8caf77ab46d6cefda1f1966a43629a51105baa9d1d89d28e  door-app-manifest.json  (CHANGED, NOT DECLARED; was 05e04a05…)
fd7049bb137229f83bbece5e39089bd31a425541bb1ce081652cec5cc94b44af  manifest-form.html      (CHANGED, NOT DECLARED; was 205af54c…)
```

## The headline: the proof ran, and it returned a NO

`build/identity/proof-run-20260909T213121Z.txt`, read in full. The two lines that
matter:

```
   review by libration-door[bot] (Bot): APPROVED at 2026-09-09T21:32:24Z
   B: reviewDecision=REVIEW_REQUIRED mergeStateStatus=BLOCKED
```

The App posted an `APPROVED` review and GitHub did not count it. That is the exact
question `DESIGN.md` said the documentation does not settle — *"GitHub's own page says
approvals must come from 'people with write or admin permissions' and is silent on
whether a GitHub App's review counts"* — answered by test, in the negative, under the
permission set this campaign has carried for seven rounds.

**Say what that means plainly: had this been flipped on the strength of the
documentation, `platform`'s `main` would be unmergeable right now, by everyone,
the founder included** — `enforce_admins: true`, one collaborator, and no principal
whose approval counts. The throwaway-first order, the marker gate, and
`flip-protection.sh`'s refusal to flip without it are the three things that stood
between a reasonable assumption and a bricked repository, and they all held on the
first real run. This is the design earning its cost.

### Nothing in the record contradicts what the scripts claim about themselves

Every mechanism I cleared across six rounds is corroborated by the run:

| the claim | the record |
|---|---|
| deferred mode sets two secrets, not three | `set: DOOR_APP_ID DOOR_APP_PRIVATE_KEY` |
| a workflow absent from the head does not run (round 3's natural experiment) | `door runs on B's branch (must be 0): 0` |
| round 4's A3 guard compares local `main` to the server's | `door files on platform main 2ab12f4 (== origin)` |
| Q2 deferral skips PR A entirely | `== 4 · Q2 DEFERRED …`, then straight to PR B |
| the rollback's parent-object oracle (round 2's worst finding, cured) | `before: count=1 dismiss_stale=true` → `after: none` |
| the merge is only attempted on APPROVED | `merge of B: no` |
| the gate refuses without both halves | `NOT PROVED … No marker; flip-protection.sh will refuse.` |
| the EXIT trap deletes the throwaway | `throwaway … deleted` — and `gh api repos/librationhq/door-identity-proof` → **404** |
| the record carries names, states, numbers only | screened: no `sk-…`, no `BEGIN … PRIVATE KEY`, no `gh?_…`, no base64 run |

The one thing the run adds that I had only reasoned about: `mergeStateStatus=BLOCKED`
alongside `REVIEW_REQUIRED`, which is the server confirming the rule bit. And the
`remote: Create a pull request for 'proof-mechanics'…` lines are git's own stderr,
captured because the script redirects it — the design working, not noise to fix.

Two cosmetic wrinkles, mentioned once: the NOT-PROVED line reads `reviews by the App
on A=deferred (door run on A: not run (deferred))` for a PR A that was never opened,
and item 9 cites the record as `evidence/identity/proof-run-…` while it lives at
`build/identity/` and `evidence/identity/` does not exist yet — the same
forward-reference class as R5-4, in a staged landing.

## The declared change — comment-only, proved twice

**(a) Reconstruction.** Inverting the two claimed hunks (header lines 5–10 back to
round 6's three lines; line 148's comment back to `HARD_TIMEOUT_SECONDS`) reproduces
`e9080a902931aac93c77540247bff1258cba732ac4f8dda6a788cd41ec00f724` — byte-identical to
the file I cleared in round 6. So those two hunks are the entire change.

**(b) The coordinator's own test, run.** Stripping trailing comments and blank lines
from both:

```
  executable lines: round6=167  round7=167
  >>> IDENTICAL with comments stripped — no executable line changed
```

`bash -n`: OK. The claim holds on both instruments.

The header now reads *"Designed to be run by the FOUNDER … On 2026-09-10 he directed
the hand to run it after his own attempts stopped at the pre-flight; the key passed
through the hand's shell once, the record says so (`exchange/RULINGS_2026-09-08.md`
item 8), and he rotates the key afterwards."* That is accurate. Line 148 now names a
fallback and a variable instead of a constant the model landing deletes — a comment
that will not go stale the moment that lands.

## The R6 cures, judged

**R6-1 — CURED, in all three artefacts.** The RUNBOOK intro keeps the design intent as
its claim, then says what happened, cites item 8, and names the residual: *"Until he
generates a fresh key on the App's page and sets it himself … the key's exclusion from
the maker's shell is covenant, not mechanism."* `DESIGN.md` does the better thing for a
records campaign — it **preserves the original bullet and appends a dated amendment**
rather than quietly rewriting what was claimed. The script header matches both. The
phase's central security sentence is now true in every place it appears.

**R6-3 — CURED.** Nine numbered items, and the closing summary now says *"Nine items
are recorded above"*. I re-enumerated the split rather than trusting the number.

**R6-2 — CURED in the RUNBOOK, NOT in the script's own header.** Step 5 now reads
*"only when Q1 is APPROVED and merged, **and Q2 either posted or was deferred**"*, and
explains the mode in full: key optional, PR A not opened, two secrets, marker line,
and Q2 proven on `platform` instead. That is exactly what I asked for. But
`prove-on-throwaway.sh` lines 25–26 still say:

> \# The marker is written only when Q1 is APPROVED and merged **AND Q2 posted a
> \# review by the App.**

and the Usage block eleven lines below still lists three variables as though all three
were required — contradicted by the script's own comment at line 45, ten lines further
down, which declares the model key optional. One file, two statements, and the run that
just happened took the path the header denies. Small, and it is documentation of
documentation — but it is the same sentence I flagged in round 6, cured in the runbook
and left in the script. (Step 5's paragraph also still says *"sets the same three
secrets there"* earlier in the sentence that later says two; the later clause corrects
it, so this is prose to tidy, not a contradiction to resolve.)

## R7-1 · DEFECT — the manifest was widened to `contents: write`, and not declared

`door-app-manifest.json` and `manifest-form.html` both moved. Neither appears in the
message, which says *"only prove-on-throwaway.sh should have moved"*. What changed:

```diff
   "default_permissions": {
-    "contents": "read",
+    "contents": "write",
     "metadata": "read",
     "pull_requests": "write",
     "checks": "read"
```

The HTML's embedded object still parses byte-equal to the JSON, so the two stayed in
step. The **live** App is still `contents: read` (measured:
`{"checks":"read","contents":"read","metadata":"read","pull_requests":"write"}`), so
this is staged intent, not applied state, and nothing executable consumes it.

This is the second undeclared movement in three rounds (R5-1 was the first), and it is
the most security-material single line in the campaign. The declaration discipline
matters more here than anywhere: a delta review that trusted the message would have
cleared a permission widening without looking at it.

## R7-2 · DEFECT — `DESIGN.md`'s residual-hole paragraph is now understated, and it is the one paragraph the file says must be restated wherever the App is described

Item 9 records the fork honestly and names a cost: *"a leaked door key could push and
merge (the key lives only in Actions secrets and is rotated)"*. That frames the risk as
**key leakage**. My own round-3 measurement makes a sharper path concrete, and I am the
only door that has measured it, so it belongs on this record:

**On a `pull_request` event GitHub runs the workflow from the pull request's own ref.**
I proved that in round 3, not from documentation — which was wrong on this point — but
by finding that the `door` workflow ran twice on the very pull request that *added* it,
at a time when `main` had no copy. Therefore a pull request that edits
`.github/workflows/door.yml` mints the App's installation token **on its own terms,
with whatever permissions the installation holds**, before any human sees the diff.

- Today (`contents: read` + `pull_requests: write`): the worst such a pull request can
  do is post reviews as the App — and the run just proved those reviews do not even
  count. The hole is real and shallow.
- With `contents: write`: the same pull request can mint a token that **writes code**,
  and, together with `pull_requests: write`, can **approve and merge itself** once the
  flip is on. The loop closes from *a hostile maker can propose* to *a hostile maker
  can land, unattended, with no key ever leaking.*

`DESIGN.md` still carries only its original paragraph — *"A maker with write access can
add a NEW workflow file that reads secrets … The door is mechanical against accident
and drift. It is not a defence against a maker that is actively hostile and controls its
own source"* — with the instruction *"Do not let this file, or any banner drawn from it,
claim more than that."* The class of threat is unchanged and still excluded from the
defended set; the **degree** is not, and by that file's own rule the change has to be
said wherever the App is described. It was amended for the key on the laptop and not for
this.

Two things a door should say without deciding, since the founder has ruled:

- Item 9 already names the alternative that needs no widening — the door's CI job as a
  required status check — and commits to it if the re-run still does not count. That
  commitment is the right shape; nothing here argues against his selection.
- Scoping the token down per run (`actions/create-github-app-token`'s `permission-*`
  inputs) is **not** a mitigation for the path above, because the hostile pull request
  controls the workflow file that would do the scoping. Worth recording now so it is
  not proposed later as one.

Whether `contents: write` actually makes the approval count is the same unsettled
question the last run answered by test — item 9 says the docs are silent in three
places, which matches what I found in rounds 1 and 3 — and the re-run is the right
instrument. The script is ready for it unchanged: the throwaway is gone (404), local
`main` equals the server's, and nothing in the pre-flight blocks a second run.

## The round-7 account

**BLOCKING: none. DEFECT: three** — R7-1 the undeclared permission widening; R7-2
`DESIGN.md`'s residual hole understated for that widening; and R6-2's residue in the
script's own header (marker sentence and Usage block). **ADVISORY:** the two cosmetic
wrinkles above, plus the standing set from rounds 3–5.

The declared change is comment-only and proved so on two independent instruments, and
the executable file is byte-for-byte the one I cleared in round 6. The cures for R6-1
and R6-3 are complete and, in `DESIGN.md`'s case, done the right way round — amended,
not overwritten. R6-2 is cured where the founder reads and not where the maker reads.

What this round really contains is not a diff. It is a measurement: the App's approving
review does not satisfy `required_approving_review_count: 1` with `contents: read`, and
the machinery built over six rounds caught that on a repository nobody minds losing,
refused the marker, and left `main` exactly as it was. Everything I have checked in this
file was aimed at that moment, and it worked. The next flip still cannot happen until a
re-run says otherwise — and before the permission that re-run depends on is granted, the
paragraph that describes what the App can do should be brought up to date with what it
will be able to do.

SCRIPTS SAFE

---

# ROUND 8

Digests, run here:

```
b72ebc6178e7506363c17ab020b14a2656da551d6f6c2bb4ef594b18ac418376  prove-on-throwaway.sh   (CHANGED; was a4063830…)  216 → 219 lines
295ec72d517fa1489e6e48a79524851d83d019bdb0b52e07eb5075d3ee8aae64  flip-protection.sh      (= round 5)
2c2e943a2ba4939172fc4bc34c20ffee7815c0273875cec9ed6f3a10e106229e  rollback-protection.sh  (= round 4)
c5f00f4287b0259de91e2ad11a73dac8b052a0d835ee968cb85e3504df520adf  proof.yml               (= round 4)
85078371c8b64ecdbaaf3c223d13c49faf20bb2f64f0461d4caf429ff97e0f5b  RUNBOOK.md              (= round 7)
d80cf62d883c39da771f6ed977b61c04d17a287debb972b2a9d07299fb16bf54  DESIGN.md               (= round 7)
e97c3c2883915f7e8caf77ab46d6cefda1f1966a43629a51105baa9d1d89d28e  door-app-manifest.json  (= round 7)
fd7049bb137229f83bbece5e39089bd31a425541bb1ce081652cec5cc94b44af  manifest-form.html      (= round 7)
```

One file moved. Movement (2) is not a new change — the manifest and the page are at
the **same digests I recorded in round 7**, where I found the `contents: write` grant
undeclared. So (2) is a retroactive declaration of that finding, correctly owned. The
distinction matters for the record: nothing widened again this round.

`bash -n`: OK. And the two declared hunks are provably the only edit — inverting them
reproduces `a40638301e3785cf18cef64190116b0c46d3cfbb94d5f9d140ebdedda9efe61c`,
byte-identical to the round-7 file.

## (1a) The header's marker sentence — R6-2's last piece, cured

```
# The marker is written only when Q1 is APPROVED and merged AND Q2 either posted
# a review by the App or was deferred to platform (no model key in the proving
# shell).
```

True of both modes now. The file no longer denies the path its own run took.

One crumb remains: the Usage block eight lines below still reads
`export DOOR_APP_ID=… DOOR_APP_PRIVATE_KEY_FILE=… ANTHROPIC_API_KEY=…` with no mark
that the third is optional, while the comment at line 45 and RUNBOOK step 5 both say
it is. Advisory now, not a defect — two of three statements are right and the
authoritative one is the runbook.

## (1b) The new guard, driven hard

```sh
runsB=$(gh run list … --json databaseId -q length 2>/dev/null || echo unknown)
say "   door runs on B's branch: $runsB (informational: …)"
revB=$(gh api "repos/$REPO/pulls/$NB/reviews" --jq 'length' 2>/dev/null || echo unknown)
say "   reviews on B before proof.yml (must be 0): $revB"
[ "$revB" = 0 ] || refuse "B already carries $revB review(s) before the proof workflow posted — …"
```

**The empty-list case prints `0`, not empty.** This is the exact class that was R2-1,
so I measured it rather than assumed:

```
  platform PR 140 (0 reviews): raw=[0]        raw body: []
  the guard's comparison: PASSES (correct: no reviews)
```

`length` returns a JSON *number*, and gh's `--jq` flattens only `null` to an empty
string — so the round-2 trap cannot recur here. Contrast, on a pull request that does
have reviews: `cli/cli #14397 -> length=2 -> guard would REFUSE`.

**Every value, under `set -euo pipefail`:** `0` dispatches; `1`, `3`, `unknown` and
empty all refuse. The string test (`=`, not `-eq`) is again the right choice — a
numeric test would throw on the non-numeric fallback.

**Is it a better guard than the one it replaces? Yes, and for the right reason.** The
old one counted a *proxy* (door workflow runs on B's branch); this one counts the
*observable that matters* (reviews on B). It therefore catches a contaminating review
from any source, not only from a door run, and it cannot false-positive on a run that
posted nothing. The coupling it exists for — a review by the App on B before
`proof.yml` posts — is exactly what it measures.

Residual, and covered four ways over: the check is point-in-time, so a review arriving
after it would not be caught. But no door run can occur on B (round 3's measurement,
and I re-checked that **neither** the landed nor the staged `door.yml` uses
`pull_request_target` — `grep -c` is 0 in both, they are `on: pull_request` only); in
deferred mode the throwaway's door is unconfigured and posts nothing; `list_reviews`
prints every review with its `submitted_at` after the dispatch, so contamination would
be in the record; and `DEC` is read afterwards, so any `CHANGES_REQUESTED` shows up as
not-APPROVED → NOT PROVED → no marker. The informational line naming
`pull_request_target` describes the design deferred in (3), not anything that exists —
correctly labelled.

### R8-1 · DEFECT — `|| echo …` never yields the fallback alone, and one use of the idiom is fail-OPEN

Driving the fallback path rather than simulating it turned up something the earlier
rounds missed. **`gh api` writes the error response body to STDOUT on failure**; only
the friendly line goes to stderr, which `2>/dev/null` eats:

```
--- stdout only ---
{"message":"Not Found","documentation_url":"…","status":"404"}
--- stderr only ---
gh: Not Found (HTTP 404)
```

So on an HTTP error the idiom yields **body + fallback**, concatenated:

```
  revB-style = [{"message":"Not Found","documentation_url":"https://docs.github.com/re…]
             -> equals 0? no — REFUSES
```

For `revB` and `runsB` the outcome is still right: the comparison is against `0`, a
blob is not `0`, and the guard fails closed. The only cost is a refusal message with a
JSON body inlined — noisy, and in fact informative.

**But the same idiom is fail-open where the test is `-n`**, and it is used that way in
both scripts:

```sh
sel=$(gh api "orgs/$ORG/installations" --jq '…' 2>/dev/null || true)
[ -n "$sel" ] || refuse "libration-door is not installed on $ORG (RUNBOOK step 3)"
```

`prove-on-throwaway.sh` line 67 and `flip-protection.sh` line 43, identically.
Measured against a failing call:

```
  sel-style = [{"message":"Not Found",…]
  pre-flight [ -n "$sel" ] would: PASS (fail-OPEN: 'not installed' undetected)
```

The guard written to catch "the App is not installed" cannot fire when the API call
itself fails — a 403 from a token that lost `read:org`, a 404, a network stall. It
still fires correctly on the ordinary case (call succeeds, App absent → jq selects
nothing → `sel=""` → refuse), so this is about the error path only.

What it costs in each place:

- **In the proof:** `sel` is a JSON blob, so `[ "$sel" != "all" ]` is true, the script
  prints the "selected repositories only" instruction and blocks on `read -r -p`. The
  founder presses Enter, the run proceeds, and the token minting fails later — a
  wasted run with a misleading diagnostic. Fail-safe (no marker), not dangerous.
- **In the flip:** it is pre-flight #2 of the most dangerous command in the campaign.
  Here defence in depth saves it: the other four gates are independent, and pre-flight
  #4 — a verdict by the App on a platform pull request — *cannot* pass unless the
  installation really does cover `platform`. So the fail-open cannot reach the PUT on
  its own. That is design doing its job, not luck; but the guard should still say what
  it means.

The lazy fix is to stop swallowing the failure: `sel=$(gh api … 2>/dev/null) || refuse
"could not read $ORG's installations"`, then test `-n`. Two lines, both scripts, and
the idiom stops lying about what it returns.

## (2) The manifest

Unchanged since round 7 and re-declared. `contents: write` in both files, the HTML's
embedded object still parses byte-equal to the JSON, and the **live App is still
`contents: read`** — this remains staged intent awaiting his click.

## (3) Is the deferral honest as recorded? Yes.

I held it to six things a deferral has to do, and it does all six.

1. **It names the hole**, in the workflow's own not-defended paragraph: *"THE DEGREE
   CHANGED on 2026-09-10 … a pull request that edits this file can now, with the token
   it mints on its own terms, approve AND merge itself, and no key need leak."*
2. **It names the cure**: run the judgement from `main`'s copy — `pull_request_target`,
   or a `workflow_run` from the default branch.
3. **It says the cure is not taken**, three times and without hedging: *"it is NOT
   taken here"*, *"**not taken in this campaign**"*, *"Named, not defended, until
   then."*
4. **The stated reason is true, and I verified it rather than accepting it.**
   `exchange/THE_HANDOFF.md` §4.5 (line 1072) reads check runs for
   `sha=$(gh pr view <n> --json headRefOid -q .headRefOid)` — the pull request's **head
   commit** — and requires *"All nine runs … `completed|success`"*, enumerated by name.
   A trigger that attaches the door's check run to the base commit instead would break
   that count and any required status check keyed on it. The reason is a real
   interaction with a real, quoted rule, not a pretext for not doing the work.
5. **The reason is labelled unverified, not asserted.** It does not claim the cure
   would break §4.5; it says *"whether the pull request still carries the run must be
   settled by an experiment on a throwaway before the ceremony is changed to match."*
   That is the same epistemics that just caught `contents: read` — answer by test, not
   by reading — applied to the thing that would otherwise be an excuse.
6. **It assigns an owner and a place in the queue**: *"the founder decides when the
   experiment runs. This is the first open item the buildout inherits."*

Where it is written: the staged `door.yml`, item 9 of the ruling, and
`build/banner-model-draft.md` lines 33–34 (*"gained `contents: write` on 2026-09-10, a
pull request that edits the workflow file can approve and merge itself with the token
it mints, and no key need leak"*). The banner itself, `build/banner-model.txt`, does
not exist yet — it is generated from that draft at landing time — so "in that
landing's banner" is true of its source, which is the checkable thing today.

### R8-2 · DEFECT (carried from R7-2) — the one document that does not carry it is the one whose rule requires it

`DESIGN.md` is unchanged this round (`d80cf62d…`), and:

```
$ grep -c "contents: write" DESIGN.md
0
```

Its `## THE RESIDUAL HOLE, NAMED RATHER THAN PAPERED OVER` still reads only *"A maker
with write access can add a NEW workflow file that reads secrets…"* and closes with
**"Do not let this file, or any banner drawn from it, claim more than that."**

So the paragraph that governs what every banner may claim is now the weakest statement
of the hole in the campaign, while the workflow, the ruling and the banner draft all
carry the stronger one. Banners are drawn *from* this file. Cure it there and the
three downstream statements are consistent with their own source; leave it and the
next banner has a licence to claim less than the record.

## The round-8 account

**BLOCKING: none. DEFECT: two** — R8-1 the `|| true` fail-open on `sel`, in both
scripts; R8-2 `DESIGN.md`'s residual-hole paragraph, carried from round 7.
**ADVISORY:** the Usage block's third variable, the JSON-blob refusal message, and the
standing set from rounds 3–7.

The declared change is provably the only edit, and the new guard is the better of the
two on the axis that matters: it measures the thing that can contaminate the
measurement instead of a proxy for it, and I confirmed on live data that its
empty-case reads `0` rather than falling into round 2's null trap. Driving its error
path rather than simulating it is what produced R8-1 — a finding that turns out to sit
in the flip's pre-flight too, where four independent gates keep it from reaching the
PUT.

On the deferral: it is honest, and better than honest. It names a hole it created,
names the cure, refuses to pretend the cure is free, gives a reason I could check
against a quoted rule, marks that reason unverified, and hands the experiment to the
founder as the first inherited item. That is what a deferral should look like. The
only thing left undone is that the design document still describes the smaller hole.

SCRIPTS SAFE

---

# ROUND 9

Digests, run here:

```
835acf0b227b1239ad4bbb7523a7f8b6c4a6a59a9968ac4d3b11930cca21b7cf  prove-on-throwaway.sh   (CHANGED; was b72ebc61…)  219 → 223
76af793e29e49cc0f0ae8a5ae9d851300b30d2b3ead1623eba8f20a528a736f9  flip-protection.sh      (CHANGED; was 295ec72d…)  107 → 110
2c2e943a2ba4939172fc4bc34c20ffee7815c0273875cec9ed6f3a10e106229e  rollback-protection.sh  (= round 4)
c5f00f4287b0259de91e2ad11a73dac8b052a0d835ee968cb85e3504df520adf  proof.yml               (= round 4)
85078371c8b64ecdbaaf3c223d13c49faf20bb2f64f0461d4caf429ff97e0f5b  RUNBOOK.md              (= round 7)
b7f94193a56f25c6d9ee70bf896b136f265cfa4e42e67d8098633003c87abdaa  DESIGN.md               (CHANGED; was d80cf62d…)
e97c3c2883915f7e8caf77ab46d6cefda1f1966a43629a51105baa9d1d89d28e  door-app-manifest.json  (= round 7)
fd7049bb137229f83bbece5e39089bd31a425541bb1ce081652cec5cc94b44af  manifest-form.html      (= round 7)
```

Three movements, three declared. `bash -n` passes on all three scripts. And the
declared hunks are provably the only edits — reverting them reproduces both round-8
digests exactly:

```
  prove: 223 -> 219 lines | b72ebc61…  >>> MATCH
  flip : 110 -> 107 lines | 295ec72d…  >>> MATCH
```

## R8-1 cured at both sites, and the cure disconfirmed rather than assumed

```sh
# `gh api` prints the ERROR BODY to stdout on failure (measured by the scripts
# door), so a `|| true` fallback would leave a non-empty value that `-n` reads as
# "installed". The exit status decides; a failed call is an empty value.
if ! sel=$(gh api "orgs/$ORG/installations" --jq '…' 2>/dev/null); then sel=""; fi
[ -n "$sel" ] || refuse "libration-door is not installed on $ORG, or the installations read failed (RUNBOOK step 3)"
```

Identical in both files. I ran the coordinator's disconfirmation myself, with real
calls, under `set -euo pipefail`:

```
  failed call  -> sel=[] len=0 ; [ -n ] would: REFUSE-correct
  real call    -> sel=[all]    ; [ -n ] would: pass ; sel==all? yes
  revB real    -> [0]          -> dispatch
  revB failed  -> [unknown]    -> REFUSE-correct
  survived set -e: yes   exit=0
```

Three things that had to hold, and do. The assignment inside the `if` condition is
exempt from `set -e` — the script ran to completion. The exit status tested is the
*command's*, not the assignment's — the failed endpoint took the `then` branch. And
the `then var=""` is doing real work: the failed substitution **did** put the error
body in `sel`, and the branch cleared it. Had the cure been written
`sel=$(…) || sel=""` the same would hold, but the `if !` form makes the intent
readable at 3am, which is the point of the comment above it.

The refuse text now says *"not installed … **or the installations read failed**"*,
which is the honest disjunction: after the cure the guard genuinely cannot tell those
two apart, and it no longer pretends to.

### No fail-open fallback survives — grepped, both files

Every `gh` capture in either script, classified:

| site | fallback | tested by | verdict |
|---|---|---|---|
| prove 75 / flip 46 · `sel` | `if !` → `""` | `-n` | **cured** |
| prove 178 · `revB` | `if !` → `unknown` | `= 0` | **cured** |
| prove 58 · `st` (`wait_run`) | `\|\| echo none` | `= completed` | fail-closed (loops on) |
| prove 176 · `runsB` | `\|\| echo unknown` | not tested | informational since round 8 |
| flip 50 · `posted` (GraphQL) | none — `\|\| refuse` | `-ge 1` | **right shape already** |
| prove 51 · `Q2_MODE` | `&&`/`\|\|` on `[ -n ]` | — | not a `gh` capture |

No `-n`-tested capture with a swallowing fallback remains. The root cause was fixed at
both sites rather than patched at the one I found it in.

**flip's GraphQL shape confirmed, including the case the message did not name.** It has
no `2>/dev/null` and no fallback: `posted=$(gh api graphql …) || refuse "could not read
…"`. HTTP failure refuses. And GraphQL-level failure — which returns HTTP 200 with an
`errors` array, so it is not obvious that it would — refuses too; I checked both shapes:

```
  bad-field query    exit=1
  missing-repo query exit=1 (data.repository null)
```

`refuse` exits immediately, so the error body that lands in `posted` is never read.

### One advisory that survives, on record quality not safety

`st` and `runsB` still carry `|| echo`, and by round 8's measurement a persistent `gh`
failure would put a JSON error body in them rather than `none`/`unknown`. Neither is a
safety problem — `st` only ever fails the `= completed` test and loops, `runsB` is
printed and not tested. But `stA` is written into the marker (`Q2 door run on A: $stA`)
and into the record, so a bad run could leave a JSON blob in an evidence file. The same
`if !` shape would fix both in one line each.

## The two advisories

**Usage block** — cured, and cured the right way: the variable is bracketed and the
optionality gets its own line rather than being buried.

```
# Usage:  export DOOR_APP_ID=…  DOOR_APP_PRIVATE_KEY_FILE=…  [ANTHROPIC_API_KEY=…]
#   (the model key is OPTIONAL: absent, Q2 is deferred to platform — see below)
```

**DESIGN.md** — R7-2/R8-2 cured. The amendment preserves the original paragraph and
appends a dated note, the same shape as the key amendment, so what was claimed survives
alongside what corrected it. Held against the two documents it must not exceed:

| claim in the amendment | door.yml / item 9 |
|---|---|
| approval did not count with `contents: read`, measured on a throwaway | both say it |
| a `pull_request` workflow runs from the PR's own ref → edit `door.yml`, mint the token, approve **and merge**, no key need leak | door.yml's paragraph, near-verbatim |
| the cure is judging from `main`'s copy; **NOT taken**; pending a throwaway experiment on check attachment | both say it; the amendment points at them rather than restating §4.5 |

It says no more than they do. It says slightly less — it omits §4.5's role and item 9's
"first open item the buildout inherits" — but the defect I raised was understatement,
and that is gone. The paragraph that governs what banners may claim is no longer the
weakest statement of the hole.

## R9-1 · DEFECT — two documents say the permission *was granted*; the live App still holds `contents: read`

Measured this minute:

```
$ gh api orgs/librationhq/installations --jq '.installations[] | {app_slug, permissions}'
{"app_slug":"libration-door","permissions":{"checks":"read","contents":"read","metadata":"read","pull_requests":"write"}}

  manifest (staged intent): write
```

Against what the documents say:

- `DESIGN.md` line 98: *"the founder **granted** `contents: write`"*
- staged `door.yml` line 32: *"THE DEGREE CHANGED on 2026-09-10 when the founder
  **granted** the App `contents: write`"*
- ruling item 9: *"**His selection, as recorded:** 'Grant the App Contents write;
  re-prove'"*

Item 9 has it right — a selection. The other two state as accomplished a change to live
security state that has not been applied; the manifest is staged intent and the click
has not happened. It is a tense, and it will become true the moment he clicks, so the
fix is one word in two files, not a retraction.

**Why it is a defect and not a nit.** Item 9 pre-commits the campaign on the next
measurement: *"If the re-run still does not count, the second route is taken and this
record says so."* If the proof is re-run **before** the click — and two of the three
documents describing the state say the grant already happened — it will return exactly
`reviewDecision=REVIEW_REQUIRED` again, for the old reason, and that result reads as
"write does not help either." That would route the campaign to the fallback ruling on
evidence that measured nothing new.

**And the guard against it is nearly free.** `prove-on-throwaway.sh`'s pre-flight
already calls `orgs/$ORG/installations`, and that exact response carries
`.permissions.contents` beside the `.repository_selection` it reads. One more field in
the same call, and a re-run before the click refuses with the reason instead of
producing a misleading negative. Given that the whole apparatus exists so that a
permission question is answered by test rather than by reading, the pre-flight should
confirm the permission under test is actually in force.

Until that exists: **check `contents: write` is live before re-running the proof.**

## The round-9 account

**BLOCKING: none. DEFECT: one (R9-1).** **ADVISORY:** the `st`/`runsB` blob in the
record, plus the standing set from rounds 3–8.

The cure is the right kind — the root cause fixed at both sites, with the measurement
that motivated it quoted in the comment so the next reader does not have to rediscover
why `|| true` was wrong. Both reconstructions confirm nothing else moved. Everything the
message asked me to check holds, including the GraphQL shape, where I checked the
non-obvious case (a GraphQL error inside an HTTP 200) as well as the obvious one.

What is left is the same pattern this door has found in most rounds, and it is worth
naming plainly at the end of nine: the executable work is now careful, and the drift
lives in the sentences around it. This round the drift is one verb tense — but it sits
on the state the next measurement depends on, and the record already commits to a
ruling based on that measurement.

SCRIPTS SAFE

---

# ROUND 10

Digests, run here:

```
434d7359818d26642bec8ff5a3bed9d354625554bb6cac6a84fe41ab7f9bfeb9  prove-on-throwaway.sh   (CHANGED; was 835acf0b…)  223 → 229
76af793e29e49cc0f0ae8a5ae9d851300b30d2b3ead1623eba8f20a528a736f9  flip-protection.sh      (= round 9)
2c2e943a2ba4939172fc4bc34c20ffee7815c0273875cec9ed6f3a10e106229e  rollback-protection.sh  (= round 4)
c5f00f4287b0259de91e2ad11a73dac8b052a0d835ee968cb85e3504df520adf  proof.yml               (= round 4)
85078371c8b64ecdbaaf3c223d13c49faf20bb2f64f0461d4caf429ff97e0f5b  RUNBOOK.md              (= round 7 — unchanged; see R10-2)
8cb2cd04a987ae804dd3c90558a0ffcdfea43ea12cdb2957b944f5afb6ca9484  DESIGN.md               (CHANGED; was b7f94193…)
e97c3c2883915f7e8caf77ab46d6cefda1f1966a43629a51105baa9d1d89d28e  door-app-manifest.json  (= round 7)
fd7049bb137229f83bbece5e39089bd31a425541bb1ce081652cec5cc94b44af  manifest-form.html      (= round 7)
d9aa0aed0a579ab740c1a0c6b933fe611e3e48c9039b38935d3495c6c331cd3e  build/model/pkg/…/door.yml  (declared, outside charge)
```

`bash -n`: OK.

## A note on my own instrument, because it nearly produced a false finding

My first reverse reconstruction of round 9 did **not** match, and my second did not
either. Read at face value that says an undeclared change moved — the R5-1/R7-1
pattern, and I was one sentence from reporting it.

It was my script that was wrong. Deleting the six guard lines shifts every index below
them, and I then addressed the summary line by its *new* number — an off-by-six in the
tool, not a drift in the file. The reliable instrument is to build **forward** from a
baseline whose digest I have already verified:

```
  /tmp/prove-r8.sh (219 lines, verified = b72ebc61…)  + round 9's four declared hunks
  -> 835acf0b227b1239ad4bbb7523a7f8b6c4a6a59a9968ac4d3b11930cca21b7cf   >>> this IS round 9
```

Diffed against that, the real change is **two hunks, both declared**: the six-line
guard, and `· contents: $perm` added to the pre-flight summary line — which the message
names. **Nothing undeclared moved.** Recording the near-miss because a door that only
reports other people's errors is not measuring itself.

## The guard

```sh
# Item 9 of the record (2026-09-10): the App's approval did not count with
# contents: read, and the founder chose to grant write and re-prove. A re-run
# before that grant is accepted on the installation would measure nothing new
# and misroute the record's contingency, so the proof refuses until it is live.
if ! perm=$(gh api "orgs/$ORG/installations" --jq '… | .permissions.contents' 2>/dev/null); then perm=""; fi
[ "$perm" = write ] || refuse "the App's Contents permission on the installation is '${perm:-unreadable}', not write — the founder's item-9 grant has not been accepted on the installation yet; a re-run now measures nothing new"
```

**Placement — correct, and on the same side of the boundary as the other pre-flight
guards.** The refusal is at line 82; `T="$(mktemp -d)"` is at 94, `trap cleanup EXIT`
at 106, `gh repo create` at 109, `CREATED=1` at 110. It fires twelve lines before the
trap is installed and twenty-seven before the repository exists, so there is nothing to
clean up and nothing to delete — the same shape as round 4's A3 guard, and the opposite
side from the `revB` guard, which correctly sits where the trap can clean up.

**The field is the one I verified.** `.installations[] | select(.app_slug=="libration-door")
| .permissions.contents` reads the same response I printed in round 9
(`{"app_slug":"libration-door","permissions":{"checks":"read","contents":"read",…}}`),
and it is the *installation's* effective permission — the thing that actually governs —
not the manifest's staged intent. Ran the exact jq: `perm today = [read]`.

**All three paths, exact script shapes, under `set -euo pipefail`:**

```
  real endpoint   -> perm=[read]  -> REFUSE          | msg says: 'read'
  broken endpoint -> perm=[]      -> REFUSE-correct  | msg says: 'unreadable'
  after the click -> perm=[write] -> PASS-correct
  survived set -e: yes   exit=0
```

An unreadable response refuses rather than passes — `${perm:-unreadable}` substitutes
on empty as well as unset, and the cured `if !` shape guarantees empty rather than the
error body that `|| true` would have left. The R8-1 lesson is applied at the new site
rather than re-learned there, which is the right sign: the cure went into the idiom, not
into the one place I found it.

**The refuse text is true**, clause by clause, against measurement: the permission *is*
`read`; it is *not* `write`; and *"a re-run now measures nothing new"* is exactly the
R9-1 harm — item 9 pre-commits the campaign to its fallback route on the next negative
result, so a proof run before the grant is live would produce that negative for the old
reason and misroute the ruling. That clause is the load-bearing one and it is right.

## R10-1 · ADVISORY — the refusal names one of the two states that produce it

*"has not been accepted on the installation yet"* describes one cause. Two produce
`contents: read` on the installation: the App's own default permissions have not been
changed at all, or they have and the installation has not accepted the new grant. The
sentence is true in both — nothing has been accepted either way — but the founder's next
click differs: edit the App's permissions, versus approve a pending request on the
installations page.

The script cannot tell them apart, and neither can I: reading the App's *configured*
permissions needs the App's own JWT or its settings page, neither available to this
token. So this is not a missing check, only a missing clause — *"not yet changed on the
App, or not yet accepted on the installation"* — which would send him to the right page
first time.

## R10-2 · DEFECT — RUNBOOK step 5 is owed a sentence, and this is the strongest instance of a pattern I have raised since round 3

```
$ grep -c "contents" RUNBOOK.md
0
```

Step 5's "What it does, in order" still reads: *"refuses unless the scope, the
installation and the door files on platform's `main` are all present and your local
`main` is the server's `main`"*. Nothing about the permission guard.

**Yes, a sentence is owed, and more plainly than in the earlier cases.** Every previous
omission I raised described a guard that would pass silently; this one **refuses today**.
The founder's literal next action is step 5's command block, and today it stops at
pre-flight with a message his runbook does not predict — the fourth such stop after his
three in the record, and the first that is by design. Step 5 is also the paragraph that
*was* updated for round 4's guard (*"and your local `main` is the server's `main`"*), so
the convention exists and this one simply missed it.

One clause carries it: *"…and the App's Contents permission on the installation reads
`write` — item 9's grant, live only once accepted; until then the proof refuses, because
a re-run would measure nothing new."*

## The tense cures

Both in, and both now say the conditional thing rather than the accomplished one:

- `DESIGN.md`: *"the founder **chose to grant** `contents: write`, **live once accepted
  on the installation**"*. No occurrence of "granted" survives in the file.
- staged `door.yml`: *"THE DEGREE **CHANGES** with `contents: write`, which the founder
  **chose to grant** the App on 2026-09-10 … and **which is live once accepted on the
  installation**"*. The one remaining "granted" in that file is line 55, about a
  workflow permission that was removed — unrelated.
- ruling item 9 needed no change; it always said *"His selection, as recorded"*.

All three documents now agree with the live state I measured, and the guard enforces the
same distinction in code. R9-1 is cured in the sentences **and** in the mechanism, which
is more than I asked for.

## The round-10 account

**BLOCKING: none. DEFECT: one (R10-2). ADVISORY: one new (R10-1)**, plus the standing
set from rounds 3–9.

The guard is small, correctly placed, built on the idiom cured last round rather than a
fresh variant of it, and driven on all three of its paths against the live API. Its
reason is the one that matters — not "the permission is wrong" but "the measurement
would be worthless, and the record has pre-committed to acting on that measurement". A
guard that protects the *epistemics* of the next experiment, rather than its mechanics,
is an unusual thing to find in a shell script and the right thing to have here.

The set is safe to run, and today it will refuse — correctly, and for a reason the
runbook should say out loud before he types the command.

SCRIPTS SAFE

---

# ROUND 11

Digests, run here:

```
aea4a1631aa2129cf46aa5732d7f0edb8b6b78f69019dad2517676c01cbf910d  prove-on-throwaway.sh   (CHANGED; was 434d7359…)
3247fb31cc6207a03da612c7ef51e55a4646b3ee3dee5ca07c6a1e582ed54116  RUNBOOK.md              (CHANGED; was 85078371…)
76af793e29e49cc0f0ae8a5ae9d851300b30d2b3ead1623eba8f20a528a736f9  flip-protection.sh      (= round 9)
2c2e943a2ba4939172fc4bc34c20ffee7815c0273875cec9ed6f3a10e106229e  rollback-protection.sh  (= round 4)
c5f00f4287b0259de91e2ad11a73dac8b052a0d835ee968cb85e3504df520adf  proof.yml               (= round 4)
8cb2cd04a987ae804dd3c90558a0ffcdfea43ea12cdb2957b944f5afb6ca9484  DESIGN.md               (= round 10)
e97c3c2883915f7e8caf77ab46d6cefda1f1966a43629a51105baa9d1d89d28e  door-app-manifest.json  (= round 7)
fd7049bb137229f83bbece5e39089bd31a425541bb1ce081652cec5cc94b44af  manifest-form.html      (= round 7)
d9aa0aed0a579ab740c1a0c6b933fe611e3e48c9039b38935d3495c6c331cd3e  build/model/pkg/…/door.yml  (= round 10)
```

Two moved, two declared, nothing else. `bash -n` passes on all three scripts.

## The script change is one line, and I can say exactly what part of it moved

Forward-built round 10 from the verified round-9 baseline — it reproduced
`434d7359…` exactly — then diffed the current file against it. **One hunk, line 82.**

The message calls it "no executable change". That is the right substance and slightly
the wrong words, and after ten rounds of holding everyone to sentence-level precision I
should return the favour: line 82 *is* an executable line, and it did change. What did
not change is anything that decides anything:

```
  r10 condition : '[ "$perm" = write ]'      r10 msg bytes : 196
  r11 condition : '[ "$perm" = write ]'      r11 msg bytes : 279
  >>> condition IDENTICAL   both end with the closing quote: True
```

The test, the operator, the variable, the `||`, the call to `refuse` and the line's
termination are byte-identical; only the string argument grew. A comment-stripped diff
still flags it — correctly — because the changed bytes live inside code rather than in a
comment. So: **no change to any condition, operator, variable or control path.**

**The exit path is unchanged**, and it is the one I cleared in round 10:

```
53: refuse() { say "REFUSE: $*"; exit 1; }
82: [ "$perm" = write ] || refuse "…"
94: T="$(mktemp -d)"
106: trap cleanup EXIT
```

Refusal prints through `say` — which since line 44 is tee'd into
`proof-run-<utc>.txt` — then `exit 1`, with no trap installed, no temp directory and no
repository. The founder gets a record file containing the REFUSE line and nothing else,
exactly the shape of his three earlier records.

## The two sentences, against each other and against the guard

Script, line 82:

> the App's Contents permission on the installation is '`${perm:-unreadable}`', not
> write — **either the App's permissions were not changed yet, or the change was not
> yet accepted on the installation (this script cannot tell which; check both pages)**;
> a re-run now measures nothing new

RUNBOOK step 5:

> …**and the installation's Contents permission reads `write`** — the 2026-09-10 proof
> showed an App's approval does not count without it, so a run before your item-9 grant
> is accepted on the installation would measure nothing new and **the script says so and
> stops** (the message cannot tell "not yet changed on the App" from "changed but not
> yet accepted on the installation"; check both pages)

Point by point:

| | script | RUNBOOK | agrees? |
|---|---|---|---|
| which object is read | "on the installation" | "the installation's" | yes — and both are right; the jq reads `.installations[].permissions.contents` |
| required value | `write` | `write` | yes |
| the two states | "not changed yet" / "not yet accepted" | "not yet changed on the App" / "changed but not yet accepted" | same two, same order |
| the limit | "this script cannot tell which" | "the message cannot tell" | yes |
| what to do | "check both pages" | "check both pages" | verbatim |
| why | "a re-run now measures nothing new" | "would measure nothing new" | yes, and the RUNBOOK adds the ground (the 2026-09-10 proof) |
| that it stops | implicit in `refuse` | "the script says so and stops" | yes, explicit |

All four things I asked step 5 for are there: the guard, why it exists, what the message
cannot distinguish, and that stopping is by design. R10-1 and R10-2 are both cured, and
cured consistently — the runbook does not describe a guard the script does not have, nor
soften one it does.

One mild asymmetry, not a defect: the RUNBOOK's main clause says "before **your item-9
grant** is accepted", which presumes state (b), while its own parenthetical keeps both
states open. The script's phrasing is the more careful of the two. It reads as "the
expected path, then the caveat", which is fair prose.

RUNBOOK elsewhere: I have no byte-baseline for it at `85078371…` (I never recorded that
digest's length), so I cannot state a line delta honestly — only that the ten step
headings and both section headers are present and in order, and that seven passages I
hold verbatim from rounds 5–9 are each still present exactly once: the intro's "covenant,
not mechanism", step 1's "GitHub's own form", step 3's "Neither script looks up", step 8's
"a COMMENT does not", step 9's "never a COMMENT" and "from that saved file", and the
closing "accident and drift".

## A second near-miss by my own hand, recorded

Running the pre-flight read-only, my check for the `.pem` reported it missing — which
would have meant the re-proof could not run at all. It was my test that was broken:
`K=~/Downloads/libration-door.*.private-key.pem` does not glob inside an assignment, and
the literal survived into `ls`. The file is there:

```
  [ -r "$P" ] on the real path: PASSES (readable, 1679 bytes)
  my earlier glob-in-a-variable test: FAILED — my test was wrong, not the file
```

Twice in two rounds my own instrument produced a false negative about someone else's
work, and both times the discipline that caught it was the same: re-measure with the
exact shape the script uses before writing the sentence. Recording it for the same reason
as last round.

## Are these the bytes it is safe to run with when the click lands? Yes — and here is where it stops today

Every pre-flight check, run read-only in script order, against the world as it is now:

```
  1 .pem readable            : PASS   (1679 bytes)
  2 delete_repo scope        : PASS
  3 installation exists      : PASS   (selection: all)
  4 contents == write        : REFUSE  <<< STOPS HERE ('read')
  — beyond the stop, all still true —
  5 throwaway absent         : absent (ok)      6 door files at main : yes
  7 proof.yml present        : yes              8 local main == server main : yes (2ab12f4)
  9 secrets on platform      : DOOR_APP_ID DOOR_APP_PRIVATE_KEY
 10 marker present           : no  → the flip refuses, as it must
```

So today the script stops at check 4, cleanly, before the temp directory and before the
trap, with a message naming both possible causes and both pages. **The moment the
permission goes live on the installation, checks 1–3 and 5–8 are already satisfied**, and
the run proceeds to create the throwaway — which is the state this round was meant to
reach.

Plainly, since it was asked plainly: **these bytes are safe to run as they stand.** The
only change since the set I cleared in round 10 is a string inside a refusal, the
condition and control path are byte-identical to the ones I have checked in three
successive rounds, the guard fires on the right side of every boundary, and every failure
path I have been able to construct across eleven rounds ends at *no marker, no flip*, with
`rollback-protection.sh` — unchanged since round 4 and verified working on the real run of
2026-09-10 — as the way back.

## The round-11 account

**BLOCKING: none. DEFECT: none. ADVISORY: none new.** R10-1 and R10-2 are cured; the
standing advisories from rounds 3–9 are unchanged and none of them touches this hunk.

Eleven rounds ends where it should: the last movement is a sentence, the sentence agrees
with the code it describes and with the runbook that sends the founder to it, and the code
it describes has not changed. What remains open is not in these files — it is the click
that has not happened, the re-proof it unblocks, and the check-attachment experiment item 9
hands to the buildout.

SCRIPTS SAFE

# ROUND 12

**2026-09-10 · Opus 5 (`claude-opus-5[1m]`), subagent, run under a max-effort
charge, ponytail full.** Successor to round 11. One delta, declared:
`build/identity/flip-protection.sh`, the `required_status_checks` hunk in the
Python builder, after the founder's run took an HTTP 422 from the live PUT.

Everything below is measured today, read-only, against `librationhq/platform` and
against the two files themselves. No write of any kind was issued by this door.

## The event this round exists for, and the fact that the door predicted it

Round 3, item (4), lines 1408–1420 of this file, carrying a hedge against round
2's own recommendation:

> *"On sending both: I asked the reference directly whether they are mutually
> exclusive or whether one takes precedence — 'No such statement exists in the
> provided documentation.' So this is **unsettled read-only, and I am carrying it
> as a hedge against my own round-2 recommendation** — I asked for both forms; I
> cannot prove the pair is accepted. … If the combination is rejected it is a 422:
> loud, and the protection is untouched."*

Also A2 in round 3's open list, line 1467: *"`contexts` + `checks` together is
unverified. See (4). Loud if rejected."*

That is what happened, in the shape it was predicted to happen. The founder's run
took the 422, the protection was untouched, and the cure follows the measurement
rather than the reference. The hedge did its job; this round settles it.

## (1) The diff — exactly one hunk, and `bash -n` passes

```
--- flip-protection.pre-422.sh   2026-09-10 12:46:07
+++ flip-protection.sh           2026-09-10 12:46:07
@@ -80,7 +80,10 @@
 body = {
     "required_status_checks": None if rsc is None else {
         "strict": bool(rsc.get("strict")),
-        "contexts": [c["context"] for c in checks],
+        # ONE FORM ONLY. The GET returns both the deprecated `contexts` list and the
+        # `checks` list; the PUT schema takes one or the other (oneOf) and refused
+        # both with HTTP 422 on 2026-09-10 ("More than one subschema in oneOf
+        # matched"). `checks` carries the app_id, so it is the form kept.
         "checks": [{"context": c["context"], "app_id": c.get("app_id")} for c in checks]},
     "enforce_admins": on("enforce_admins"),
```

One hunk. One line removed, four added, all four comment. `diff` reports nothing
else in the file. No other file in `build/identity/` was touched in this delta:

```
2026-09-10 12:46:07  flip-protection.sh     <-- the delta
2026-09-10 06:53:54  RUNBOOK.md
2026-09-10 05:57:24  prove-on-throwaway.sh
2026-09-10 03:33:33  DESIGN.md
2026-09-09 16:44:14  rollback-protection.sh
```

`bash -n flip-protection.sh` — **passes.**

```
sha256  3cf2bd353186025ba34217e0700c6a37739ed73be43420e3249c887dd8edb987  flip-protection.sh (live)
sha256  79b6e6a5c509f74eef6097ac70ece37495cc9f2e42409c80395bef48844900bf  flip-protection.pre-422.sh
```

R5-1's failure mode — an undeclared second file in the delta — does not recur here.

## (2) What the reference actually says, fetched today, twice

`https://docs.github.com/en/rest/branches/branch-protection`, and again at
`?apiVersion=2022-11-28`. Quoted, not paraphrased:

> **`required_status_checks`** (object or null) (required) — *"Require status
> checks to pass before merging. Set to null to disable."*
>
> **`strict`** (boolean) (required) — *"Require branches to be up to date before
> merging."*
>
> **`contexts`** (array of strings) (required) — *"Closing down notice: The list of
> status checks to require in order to merge into this branch. If any of these
> checks have recently been set by a particular GitHub App, they will be required
> to come from that app in future for the branch to merge. **Use checks instead of
> contexts for more fine-grained control.**"*
>
> **`checks`** (array of objects) — *"The list of status checks to require in order
> to merge into this branch."*
>
> **`checks[].context`** (string) (required) — *"The name of the required check"*
>
> **`checks[].app_id`** (integer) — *"The ID of the GitHub App that must provide
> this check. Omit this field to automatically select the GitHub App that has
> recently provided this check, or any app if it was not set by a GitHub App. Pass
> -1 to explicitly allow any app to set the status."*

**Is `checks`-only with `app_id` the documented current form?** Half. It is the
form the page's own Closing down notice steers you to, and `app_id` exists in no
other form — but by the letter of the same page `contexts` is still labelled
*(required)*, and the page's example request body uses `contexts` alone, with no
`checks` key. The reference contradicts itself: a parameter cannot be both
required and the one you are told to stop using. This is R2-4 unchanged — that
finding was raised and hedged on exactly this sentence and it is still open on the
page.

**Is sending both documented as invalid? No.** Neither fetch found any note,
callout or sentence about mutual exclusivity, precedence, or a `oneOf`. The
constraint the server enforces is not written down anywhere on the endpoint's
page. So the cure rests on the measurement and not on the reference — which is
precisely what the new comment says, and why the comment naming the date and the
error string is the right shape for it. A reader who checks the docs to see
whether the comment is true will find nothing; the comment is the record.

Two hedges I am obliged to carry rather than launder:

- The example-body detail comes from a summarising fetch that contradicted itself
  inside one answer (it opened *"contains both"* and then printed a JSON block with
  `contexts` only and corrected itself). I treat the quoted JSON block as the
  evidence and the first sentence as noise. **Low confidence on the example; high
  confidence on the two things both fetches agreed on** — `contexts` still marked
  required with the Closing down notice, and no mutual-exclusivity language.
- I did not observe the 422 myself. What I can corroborate read-only:
  `protection-put.json` on disk carries both forms, and the live object still reads
  `required_pull_request_reviews: null` and is byte-identical to the saved
  before-object. That is consistent with the reported 422 and inconsistent with a
  partial write. The exact error text is the founder's run's testimony, carried
  verbatim, not re-measured — and re-measuring it would require the write this door
  is forbidden to make.

**The remaining uncertainty, stated plainly: `checks`-only is unmeasured.** Nothing
in this campaign has ever PUT a non-null `required_status_checks` to any endpoint —
`prove-on-throwaway.sh` line 147 sends `"required_status_checks": null`, so the
throwaway rehearsal never exercised either form. The inference that `checks`-only
will be accepted rests on the 422's own words, *"More than one subschema in oneOf
matched"*, which says a `oneOf` exists and that both branches matched. One branch
should match. That is sound but it is an inference. **Its failure mode is another
422: loud, protection untouched, `set -e` stops at line 104, exactly today's
outcome.** That is what makes the retry safe to run rather than proven to succeed.

## (3) The dry body, re-derived by this door from the saved before-object

I extracted the heredoc from the live script myself rather than trusting the
supplied `flip-builder.py`, and then diffed the two: **identical**, so the builder
handed to me is verbatim. Running my extraction against
`protection-before-20260910T071438Z.json`:

```
required_status_checks keys : ['checks', 'strict']
required_pull_request_reviews: {count 1, dismiss_stale true, code_owner false, last_push false}
```

and my output file diffs clean against the supplied `flip-put-dry.json`. Field for
field against the live object:

```
field                                 live (unwrapped)                          put        judgement
enforce_admins                        true                                      true       RESTATED
required_linear_history               true                                      true       RESTATED
allow_force_pushes                    false                                     false      RESTATED
allow_deletions                       false                                     false      RESTATED
block_creations                       false                                     false      RESTATED
required_conversation_resolution      false                                     false      RESTATED
lock_branch                           false                                     false      RESTATED
allow_fork_syncing                    false                                     false      RESTATED
required_status_checks.strict         true                                      true       RESTATED
required_status_checks.checks         [{"context":"success-condition (the oracle)","app_id":15368}]
                                                                                identical  RESTATED, app_id pin kept
required_status_checks.contexts       ["success-condition (the oracle)"]        absent     DROPPED — the cure
restrictions                          <key absent>                              null       restated (absent == null)
required_pull_request_reviews         <key absent>                              {...}      *** THE ONLY ADDITION ***

live-only keys not in put : ['required_signatures', 'url']
put-only keys not in live : ['required_pull_request_reviews', 'restrictions']
rsc live-only sub-keys    : ['contexts', 'contexts_url', 'url']
rsc put-only sub-keys     : []
```

Every one of the nine fields the charge names is restated as it stands. The two
live-only top-level keys are the correct omissions this file already ruled on at
lines 1169 and 1303: `url` is not a parameter, and `required_signatures` is a
separate sub-resource this PUT cannot touch. `contexts_url` and the nested `url`
are read-only GET decoration. **The only addition is
`required_pull_request_reviews`**, and it is the four-field object the RUNBOOK
describes.

Both builder guards still stand ahead of the PUT and both refuse under `set -e`
before line 104 is reached: a reviews rule already present, and any non-null
`restrictions` — a shape this transform does not restate.

One thing round 2.4 said the flip could not see, it can now see. The after-print at
line 110 reads `.required_status_checks.checks`, which is now the exact structure
the PUT sends; a dropped `app_id` would print as `null` on screen the moment it
happened. Round 3 line 1418 anticipated this. Under the old both-forms body the
print and the payload were different shapes; they now agree. **2.4 is closed by
construction, not by assertion.**

`c.get("app_id")` would send `"app_id": null` for an unpinned context, which the
reference does not document (it documents omission, and `-1`). It does not arise:
the one check on `main` today carries `app_id: 15368`. Already ruled at line 1420;
no new finding.

## (4) Does anything still assume the `contexts` form?

`grep -n contexts flip-protection.sh` returns two lines. Line 83 is the new
comment. Line 24 is this, in the script's own header, unchanged by the delta:

> `# and restates every other field as it is — the status checks in both the`
> `` # `checks` form (which keeps the app_id pin) and the `contexts` form the REST ``
> `# reference still marks required. The body is printed before it is sent.`

And `RUNBOOK.md` step 9, lines 222–226, unchanged:

> *"restating every field as it is, the status checks in **both** the `checks` form
> that keeps the `app_id` pin and the `contexts` form the reference still marks
> required"*

No executable line assumes `contexts`. Nothing else in `build/` outside
`build/identity/` mentions it in a script. `DESIGN.md` is clean.

### R12-1 · DEFECT — the header and the RUNBOOK still describe the body that took the 422

Two sentences now say the script sends both forms. It sends one. Neither is code
and neither can misroute a run, so this does not block the retry — but the header
is the paragraph a future hand reads before touching this builder, and what it
tells that hand to do is restore the line that produced today's 422. The RUNBOOK
sentence is the one the founder reads at the moment of the flip.

**This is the fifth instance of one pattern this door has raised, and here are the
four before it** — R6-1 (header, RUNBOOK and DESIGN.md asserting an invariant the
run had inverted), R6-2 (steps 8 and 9 caught up, step 5 not), R9-1 (two documents
saying a permission was granted that the live App did not hold), R10-2 (step 5
owed a sentence). The cure is the
same each time and it is two lines: the code moved, the prose describing the code
did not move with it. It should move in the same edit as the code, not in the next
round's cure.

Suggested wording, so it costs nothing to apply: *"…restates every other field as
it is — the status checks in the `checks` form alone, which keeps the `app_id` pin;
the deprecated `contexts` form is not sent, because the PUT schema refuses both
together (HTTP 422, measured 2026-09-10)."*

### `rollback-protection.sh` — read, unchanged, and still correct for the flipped object

Line 16–17 reads the **parent** object and `--jq`s
`.required_pull_request_reviews | if . == null then "none" else …` — the parent,
not the sub-resource, which is the whole point of §2.2's phantom finding and is
still the shape on disk. Line 24 DELETEs only
`…/protection/required_pull_request_reviews`. That is a sub-resource DELETE, not a
whole-object PUT, so nothing it does can restate or lose `required_status_checks`;
the `app_id: 15368` pin cannot be dropped by the rollback path at all. Line 26–28
re-reads the parent and refuses if the rule survived — 4.1's inverted check stays
cured. Line 30–31 prints back `.required_status_checks.checks`, `.strict`,
`.enforce_admins.enabled` and `.required_linear_history.enabled`, which is exactly
the set the flip restates, so a reader can compare the rollback's print against the
saved before-object directly.

Under the cured flip the rollback's print is now *more* informative than it was:
it reads `.checks`, and `.checks` is now the form the flip actually wrote, so the
two agree. **Rollback is sound for a rollback of the flipped object.** It was also
exercised for real on 2026-09-10 per round 11.

## (5) What a second run does — and the two things a re-run can spoil

In script order, for the retry that is about to happen (protection still unflipped):

1. **Pre-flight, lines 37–62 — all reads.** `gh secret list` (names only), the org
   installations read, the `door.yml` contents read, the GraphQL reviews query, and
   two local file reads of `proof-passed.marker`. Nothing writes. All five passed
   this morning and the live facts behind them have not moved.
2. **Line 64–65 — a NEW `protection-before-<utc>.json`** beside the first. Both stay.
   The name is second-resolution UTC, so it sorts after `…071438Z` lexicographically
   and therefore chronologically. `fill-banner-proof.py:70` takes `sorted(...)[-1]`
   and `fill-banner-ruling.py:120–124` takes `sorted(glob(...))[-1]` — both pick the
   newest, which is the right one. Both snapshots will record identical content
   (protection unchanged), and both carry the same UTC date, so `FLIPDATE` is
   `2026-09-10` from either. **No hazard on this run.**
3. **Line 67 — `protection-put.json`, a fixed name, overwritten.**
4. **Lines 68–103 — the builder.** Both guards can still refuse here; both refuse
   before any write.
5. **Line 104 — the PUT.** The only write in the file.
6. **Lines 105–112 — read-back and the rollback pointer.**

**Is there anything that could turn a re-run destructive?** Nothing that can damage
the repository: there is exactly one write, it is guarded by five live reads and two
builder refusals, and every failure path ends at *no flip*. But two things a re-run
spoils on disk, one of them silently:

### R12-2 · DEFECT — a run *after* a successful flip silently moves the ruling banner's FLIPDATE

Trace it. Once `main` carries the rule, a further `bash flip-protection.sh`:
pre-flight passes (it re-reads facts that are all still true) → line 65 writes
`protection-before-<new utc>.json`, **and that snapshot carries the reviews rule**
→ the builder refuses at line 71–72 → `set -e` stops. Protection untouched, exit
non-zero. Correct behaviour by the script.

The stray file is the problem. It is now the newest by name, and both fills take
`[-1]`:

- `fill-banner-proof.py` lines 75–77 opens it and refuses loudly: *"REFUSE: the
  saved 'before' object already carries a reviews rule — that is not the object the
  flip read."* Good. That guard exists and it catches this exactly.
- `fill-banner-ruling.py` lines 120–124 **never opens the file.** It regexes the
  date out of the basename and calls `note("FLIPDATE", …)`. Grepped: `_snaps` appears
  at 120, 121 and 123 and nowhere else; no `json.load` of any protection snapshot
  in that file. So if the aborted re-run happens on a later day than the flip, the
  ruling banner prints the aborted run's date as the day `main` was flipped, with
  no refusal and nothing on screen to say so.

A landed record carrying a wrong date, arrived at silently, is worse than a loud
stop. The lazy cure is one line, copied from the file that already has it: load the
newest snapshot in `fill-banner-ruling.py` and refuse if
`required_pull_request_reviews` is not `None`. Failing that, one sentence in the
RUNBOOK: *after the flip succeeds, do not run `flip-protection.sh` again; if you
did, delete the snapshot it left.* Out of the script's own scope, which is why it is
graded here and not against the delta.

### R12-3 · ADVISORY — a failed GET leaves a zero-byte snapshot that becomes the newest by name

`gh api … > "$LIVE"` truncates `$LIVE` before `gh` runs. If that read fails —
network, token, rate limit — `set -e` stops the script, correctly, but a zero-byte
`protection-before-<utc>.json` is left on disk and it sorts newest. Both fills then
take it: `fill-banner-ruling.py` would regex a date out of the name and carry on
with a snapshot that is empty; `fill-banner-proof.py` would raise
`JSONDecodeError` at line 75 rather than refuse cleanly. Low probability — it needs
the fifth read to fail after four have succeeded — and the consequence is a
traceback or a wrong date rather than a bad flip. Naming it because it is the same
family as R12-2 and one guard covers both.

### R12-4 · ADVISORY — the retry destroys the only on-disk artefact of the 422

`protection-put.json` is a fixed name and the copy sitting there right now is the
both-forms body the server refused. Grepped: nothing in the campaign reads that
file except line 67 of the script itself, so nothing downstream breaks — but it is
the only place outside this report where the refused body survives verbatim. If it
is wanted as evidence beside the door reports, copy it aside before the retry.
Thirty seconds, and it is the artefact that makes R12's comment checkable later.

## Are these the bytes it is safe to run with when the click lands? Yes

The delta is four comment lines and the deletion of one key from one dict. The dry
body built from the real saved object restates every field the charge names, adds
exactly one, and drops exactly the key the server refused. The two builder refusals
still stand ahead of the only write. The read-back now prints the same structure
the PUT sends, so a loss is visible. `rollback-protection.sh` is unchanged, reads
the parent, and cannot touch the status checks at all. The one thing that is not
proven — that `checks`-only is accepted — fails the way today failed: a 422, loud,
protection untouched, and the founder back where he now stands with a snapshot on
disk and nothing changed on `main`.

Against that, R12-1 is prose that misdescribes the code, and R12-2 is a wrong date
in a banner that has not been filled yet. Neither can make the run destructive.
Both should be cured before the record lands.

## A correction on the count I was handed

The charge said twelve rounds exist and mine is round twelve's successor. The file
carries **eleven** — round 1 at line 1 and `# ROUND 2` … `# ROUND 11`, with eleven
verdict lines at 748, 1237, 1512, 1648, 1894, 2182, 2400, 2630, 2812, 2969, 3131
(two `SCRIPTS REFUSED`, nine `SCRIPTS SAFE`). This is **ROUND 12**, and the header
above says so. Recording it because a count restated rather than measured is how a
stale number gets into a banner, which is the same failure R12-2 describes.

## The round-12 account

**BLOCKING: none. DEFECT: two (R12-1, R12-2). ADVISORY: two (R12-3, R12-4).**

Neither defect is in the executable path of the delta. R12-1 is the fifth
appearance of one habit — the code moves, the paragraph describing the code stays —
and it is the one I would fix in the same edit rather than the next round. R12-2 is
outside `build/identity/` and is the only silent-wrong-number path I found anywhere
near this flip.

The standing advisories from rounds 3–9 are unchanged and none of them touches this
hunk. R2-4 stays open on GitHub's page rather than on this script: the reference
still marks a deprecated parameter required and still declines to say what the
server enforces. Round 3's A2 is now **closed by measurement** — the pair is
refused, and the refusal was loud and harmless, exactly as it was hedged.

The delta is the smallest correct response to a measurement, it carries its own
provenance in four lines of comment, and it leaves the failure mode where every
other path in this script leaves it: at *no flip*.

SCRIPTS SAFE
