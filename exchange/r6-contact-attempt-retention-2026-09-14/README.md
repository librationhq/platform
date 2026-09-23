# Contact-task retention and identity cure — 2026-09-14

Root-authored, exchange-only candidate preparation. The candidate concerns
person-data and a named human's recorded act, so it requires review appropriate
to those T3 paths. This preparation uses fiction and changes no actual product
file, authority, gate, repository state or deployment. Q11/Q12 remain deferred;
neither was required for these bounded tests. Q13 remains unanswered and no
full oracle ran.

## Frozen subject and behavior

The cumulative six-target patch is
`2ada0a92c3507cbff49daa31ac119f290f280d3c88d115bdf8e648ce6e129077`.
The three-target delta from contact v6 is
`7906d86a0d3617604c327466be3f545ce9de639393fc3cd3eddb15c88a4ba6df`.
`source-manifest.json` is
`7e05650f7794e7da77baa99dad5d836345d3056ada659879b827174e900f3094`;
`verification.json` is
`4ce1f6fe218c15d23338214c46ff7bf6e99344b5a1fdab9885c5de4de3e41f0c`.
The unchanged predecessor patch is `73f81f6c…` under
`../r6-native-confirmation-2026-09-14/`. Its shared ReviewConfirm, shared tests,
CSS and three support files are hash-checked and unchanged here. Only
Escalations.tsx, its existing tests and the new EscalationsRetention tests differ
from that predecessor. No prior independent approval transfers to these bytes.

An action row's local state was insufficient: another task's successful close
could unmount it, discard an uncertain result and reopen the same intent. The
parent now retains one synchronous attempt per campus/task. Pending, uncertain
and validated completed results survive queue refreshes and row recreation.
An empty open queue does not establish the outcome of an uncertain request.
A definite application refusal releases the parent attempt; the existing
review control still requires a fresh review before retrying.

The actual ConsoleShell passes changing WhoAmI state without remounting this
lane. Its old read effect ignored identity changes. The candidate binds each
visit to all five identity fields and a fresh scope object: cached details are
removed during render, old responses are ignored, and returning to an earlier
identity does not revive an earlier read. Late results update their original
attempt internally; they cannot refresh another visit, erase its draft or
attribute its completion to the current operator.

GET, review POST and final POST 401s revoke the current visit and remove its
cached details and reviews. Older in-flight reads cannot requalify that visit.
No automatic read follows revocation; an observed new identity visit is
required. A refusal belonging to an old visit cannot revoke a new one. Action
refusal moves focus to the existing neutral admission after the old control is
removed. An initial GET refusal does not automatically seize focus.

A successful current read qualifies retained context through an ordinary read
outage. A changed identity or actual 401 redacts it. Another operator in the
same campus encounters the retained task lock with neutral limitation text;
the original reason and actor-bearing result are not republished to them.
When the original exact identity returns and reads successfully, its own
retained result may be shown without a late callback taking focus.

## Evidence and corrections

`final03.txt`: **126 passing component cases in 2.38 seconds**, using existing
Node 22.23.2, Vitest 4.1.10 and jsdom. The population is 109 predecessor cases
plus 17 new cases: six sibling/reread retention cases and eleven identity,
revocation and late-response cases. Strict finite TypeScript exited 0
(`types-final03.txt`). `git apply --check --whitespace=error` exited 0. These
are component witnesses with fictional HTTP responses, not a real browser,
real cookie/server integration, full assistive-technology check or full oracle.
Axe still reports color contrast incomplete; it is not counted as passing.

Red evidence is preserved rather than overwritten:

- `red04.txt`: the six retention witnesses against unchanged v6 yield four
  failures and two passes. The immediately answered rereads can be batched by
  React; the held-reread witness explicitly observes actual row disconnection.
- `identity-red.txt`: three new identity/read witnesses fail against the
  pre-identity cure, including initial401→sign-in and a late former-campus read.
- `action401-red.txt`: both action-route401 redaction witnesses fail before
  the revocation cure. The analogous Dispatch defect was independently found;
  root reproduced it in contact before changing this candidate.
- `focus-red.txt`: both action401 cases fail the focused-admission assertion
  before focus restoration. These are stronger versions of existing cases,
  not two extra cases added to the total.

Five predecessor actor-change tests originally required a saved DOM button's
`disabled` property to become true. Removing all old private context detaches
that button instead. `identity-green01.txt` preserves those five failures.
The maintained tests now accept disabled or detached old controls and add
explicit absence of stale confirmation, zero final POST, and fresh empty,
disabled review state. No safety obligation was removed; independent review
must assess the changed assertions, rather than treating the old total as
109 byte-unchanged tests.

Earlier locator ambiguities and the config loader's attempted external Vite
cache are preserved in their captures. The first patch generator omitted the
Git new-file mode header: its read-only patch check failed on `dev/null`.
`first-freeze-attempt/` preserves those exact outputs and generator. Adding the
header corrected serialization without changing any tested source byte.

`prepare.py NAME` freezes a finite test overlay; the final reproducible config
is `overlays/final03/vitest.config.mjs`, run with `--configLoader runner`.
`freeze.py` checks actual originals, predecessor/dependency hashes and patch
applicability. Its output is evidence of those checks, not gate approval.

## Copy, limits and next work

The only newly introduced sentence beyond predecessor copy is:
“A previous request in this campus session still needs its recorded outcome
checked.” This is proposed D10 routine limitation copy; two independent
classifications remain necessary. The existing ratified 401 admission is
reused for all three route classes. No new safety instruction, consequence,
authority, privacy promise or founder-authored wording is asserted.

The attempt map lasts only for this mounted parent. Navigation, full-page
reload, another device/tab and process loss still require durable outcome
reconciliation. Historical reconstruction of the exact HMAC-reviewed snapshot
is also absent. This cure does not complete those obligations or all R6 paths.
The shared v6 primitive has a newly found Dispatch-only pending-cancellation
focus defect when no edit-focus target exists; contact supplies that target.
Its separate versioned cure must be integrated and retested without silently
replacing these frozen dependencies. Two independent reviews of this contact
delta are requested. No discretionary source edits after this freeze; a
material finding requires preserved predecessor evidence and a new candidate.


## Independent reviews of the frozen cure

Root read both complete reports and checked their final digests. Reviewer one
`reviewer-one/REPORT.md`, SHA
`d1622de28a17a9b2e3bc71908cb301d581306d9438d613ac82312ee055d00dbb`,
accepts this bounded cure after independently executing all126 maintained cases,
strict TypeScript and four additional race probes. Its appended provenance
correction distinguishes an earlier requested model label from an unestablished
served model/effort; no instrument established the original flat label.
Reviewer two `reviewer-two/independent-review.md`, SHA
`b99d4fa7b7aa691d1434723bccf468b8a1215a7fde75b9cbe8037e3b54c20fe8`,
independently reconstructs both patches and passes six additional privacy/race
probes. Both classify the new limitation sentence within the selected D10
boundary. Neither supplies a full oracle, actual door identity, enactment or
landing. These reviews bind the exact frozen cure and v6 dependencies above.
