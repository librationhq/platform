# QG-1 plan erratum 1 — B1–B3

**Append this erratum to the saved QG-1 plan. It supersedes only the passages identified below. All other scope, authority, privacy requirements, holds and ceremonies remain in force. No implementation is authorized.**

## 1. Basis and disposition

I read the complete independent REFUSED report:

- Path: `exchange/session-prepared-2026-09-25/doors/CODEX-QG1-PLAN-DOOR-2026-10-01.md`
- Bytes: **11,313**
- SHA256: **`71e55382a4e4822d56a042d7902fbc6adcaa90802f7492cd58c83fb4d1eec558`**

Main remains **`f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`**. Product source reads used `git -C C show origin/main:<path>`; current records were read directly.

Requested setting remains **GPT-6.1 Sol High** under ruling 219. Independent served-model/effort telemetry is unavailable.

This erratum accepts and cures all three blockers:

1. **B1:** register the new ledger ID without changing the bound checker.
2. **B2:** repair mount-context traversal, with separate witness and instrument implementation ownership.
3. **B3:** explicitly regrade both incumbent PR-34 groups while preserving substantive behavior.

Review and planning remain **T0, off-cliff**. Eventual product change remains **T3, cliffs 3 and 6**; census implementation/witness changes remain instrument work requiring the ordinary and bypass doors.

No new founder question is needed. Bootstrap remains the exact-four interpretation, explicitly PRESUMED under **PR-218**, distinct from reserved founder ruling 218.

## 2. B1 — ledger ID registration

### 2.1 Replace the ledger-path entry in original §4

The hand-owned ledger transaction includes both:

- `exchange/CAPABILITY_LEDGER.md`: add hand-marked RED journey row **`J-QG-1`** in the accepted ruling/basis words.
- `exchange/CAPABILITY_LEDGER_IDS.txt`: append **`J-QG-1`** once, as its own line, using the existing ID-file format.

The `J-` class rule admits the row’s class. It does **not** register this particular ID.

The existing checker’s `_id_refusals:751–767` independently requires:

- preserved pinned prefix;
- every registered ID has a ledger row;
- every row ID occurs in the register;
- no duplicate registered IDs.

Do not edit `test_capability_ledger.py`, its pinned sets or `IDS_PINNED` for this ordinary append.

### 2.2 Preserve the exact pin

The current source declares:

```text
IDS_PINNED = (
  212,
  d32f7bb4d2efb0062f62e213ef049fc209bc3b00779599c5311bb213d2801ed4
)
```

I independently calculated the same digest from main’s first **212 lines joined with LF, without a trailing LF in the hash input**:

```text
d32f7bb4d2efb0062f62e213ef049fc209bc3b00779599c5311bb213d2801ed4
```

This is a source-byte calculation, not a test result.

Preserve those 212 lines exactly. Preserve any later accepted ID appends as well. Do not repin, reorder, remove, replace or duplicate lines.

### 2.3 Serialize with LED-1

Add to original §§4 and 8:

- The hand owns QG-1’s row/ID proposal.
- LED-1 owns its separately approved ledger/accounting work.
- **No concurrent writers** modify the ledger or ID register.
- Whichever candidate integrates second reads the then-current pair, retains the earlier append, and adds only its own accepted entries.
- If `J-QG-1` is already registered by an accepted intervening candidate, verify its corresponding row and basis rather than append a duplicate.
- Generate counts from the final ledger table; do not type a predicted total.

The joint revert includes the QG-1 ledger row, its ID-register append and related record changes. It must preserve later unrelated entries; do not restore an old whole-file snapshot over subsequent accepted work.

### 2.4 Add B1 verification to original §§5 and 8

Future authorized verification must show:

- exact pinned-prefix digest unchanged;
- one `J-QG-1` register line;
- one matching RED journey row before landed evidence permits a later state;
- existing `_id_refusals` and complete ledger checker accept the final pair;
- counts regenerated from the actual table.

Removing the new ID while retaining the row must produce the existing unregistered-ID refusal. Removing the row while retaining its ID must produce the existing missing-row refusal.

These use incumbent teeth. **No bound-checker change and no third source re-binding are introduced.**

## 3. B2 — finite traversal with mount-context coverage

### 3.1 Replace original §1’s census-design paragraph with this addition

Remove `_resolved`’s **global route-object identity suppression**.

Current `_resolved:180`, particularly 238–275, checks one global `seen` set before calculating the effective mount path. A shared subapp mounted first at `/public` and again at `/api/console` can therefore lose its second child occurrence.

The replacement walks **route occurrences in their effective mount contexts**. Reaching the same route object from a different completed branch is not a cycle and must not suppress it.

Use a depth-first traversal with:

- the current effective mount prefix;
- the route occurrence;
- the **current ancestry’s route identities**;
- a shared visit budget.

The ancestry is local to the branch. It is not a global “already classified” set.

### 3.2 Required control flow

Within `_resolved`:

1. Take root routes in the existing app-table order.
2. For each occurrence, determine its effective location using the existing wrapper/mount semantics.
3. If its identity already occurs in the **current ancestry**, append an unclassifiable-cycle record at the effective location and stop that branch.
4. Otherwise extend that branch’s ancestry.
5. For a resolver wrapper:
   - traverse `effective_candidates()` first;
   - then `effective_low_priority_routes()`;
   - retain the inherited mount prefix;
   - use the resolved candidates’ paths and dependant objects.
6. For a route with a dependant:
   - append its existing verb rows with that effective path and dependant.
7. For a mount:
   - extend the effective prefix by the mount path;
   - traverse each child occurrence under that prefix.
8. For raw routes/websockets:
   - retain their verb/WS rows with `None` dependant.
9. Preserve opaque-mount and no-path/no-resolver diagnostics.
10. Preserve duplicate occurrences and their traversal order. Do not collapse rows by object identity, method/path or dictionary assignment.

A repeated route object under the same effective method/path must still reach the duplicate/shadow tooth. A repeated object under a distinct effective path must reach the census separately.

### 3.3 Finite limits and truthful exhaustion

Add proposed local traversal limits inside `_resolved`:

- **10,000 route occurrences/yielded children**
- **256 ancestry levels**

These are **provisional instrument limits**, proposed engineering values rather than measurements. Their reason is to bound pathological route metadata while allowing substantial headroom over the current static console declarations.

Add their values and reason to the hand-owned:

`exchange/PROVISIONAL_SETTINGS.md`

They do not configure campus behavior or grant authority. The ordinary and bypass doors must judge them alongside the traversal.

Required implementation behavior:

- Charge the visit budget while enumerating children; do not first materialize an unbounded iterable into a list.
- Stop enumeration/descent when a bound is reached.
- Append an explicit unclassifiable-budget/depth diagnostic.
- If exhaustion leaves the remainder’s effective reach unknown, record location `None`, so the existing refusal tooth treats it as potentially console-bearing.
- **Never return a truncated traversal as a complete green census.**
- No skip, success fallback or silent omission.
- No clock override or timing assumption.

The budget bounds emitted/traversed metadata. It does not claim to preempt arbitrary nonreturning code inside a resolver method. That ceiling remains disclosed; this plan introduces no general execution sandbox.

The ancestry-cycle check and finite limits are separate teeth. Suppressing the cycle diagnostic must remain detectably wrong even though the depth/visit backstop still prevents infinite descent.

### 3.4 Preserve incumbent semantics

The implementation must retain:

- resolved include-prefix and include-dependency handling;
- effective candidates and low-priority candidates;
- mounted subapps;
- raw routes and websockets;
- opaque and unknown shapes;
- HEAD/OPTIONS-only routes;
- existing treatment of mixed methods;
- lossless duplicate rows and shadow detection;
- totality in both directions;
- vacuity and named positive/negative controls;
- exact-four bootstrap pin;
- empty docket and stale-exemption teeth.

Do not change `_is_gated` to infer authority from a name, prefix or request body. It continues to inspect the resolved dependency tree for the actual `require_operator`.

### 3.5 Replace W6 with the retained controls plus these adversarial controls

The witness maker adds these first in:

`packages/spine/tests/test_console_route_guard.py`

Each temporary route-table alteration restores the original table in `finally`; no probe persists in the real app.

**W6-M1 — shared subapp, public first**

- Build one local subapp with ungated GET `/probe`.
- Mount the same subapp at `/public`, then `/api/console`.
- Prove through the local TestClient that both effective paths return the probe marker without a session.
- Assert `_resolved` contains both effective GET rows.
- Assert the console occurrence is present and classified ungated.

**First expected red on main:** the `/api/console/probe` census-presence assertion. This expectation is source-derived; it has not been measured.

Do not let a setup/import error or the endpoint-serving assertion count as the intended red.

**W6-M2 — reverse mount order**

Repeat with console first and public second. Assert both rows remain present and the console classification is unchanged. This prevents an order-dependent repair.

**W6-M3 — nested effective context**

Reach the shared child through a public branch and a branch whose combined mount prefix reaches `/api/console`. Assert both combined effective paths are represented. This prevents checking only the immediate mount’s spelling.

**W6-M4 — guarded shared child**

Repeat shared mounting with the existing witnessed dependency on the child. Assert the console occurrence is present and gated; unauthenticated local access refuses. Keep the existing included-router dependency control separately.

**W6-M5 — repeated same-path occurrence**

Plant repeated occurrences that resolve to the same console method/path. Assert the lossless rows reach `shadowed_console_routes` and produce its refusal. A repair that deduplicates `(object identity, mount)` globally must not hide this repetition.

**W6-C1 — genuine route-list cycle**

Use a finite in-memory route metadata fixture whose child list refers back to an ancestor, with a noncyclic sibling leaf.

Assert:

- the walk terminates;
- it names the cycle at its effective context;
- the sibling leaf is still classified;
- a cycle whose reach is console-bearing or unknown reaches the refusal tooth.

Current global identity suppression is expected to omit the cycle diagnostic. This is a source-derived expectation.

**W6-C2 — resolver cycle**

Use a finite resolver fixture that yields an ancestor occurrence. Assert a cycle diagnostic rather than silent suppression, and retain the independent resolved-dependency control.

**W6-F1 — visit-budget exhaustion**

Use a finite controlled iterable with more entries than the proposed visit limit. Assert bounded enumeration and an explicit refusal diagnostic. Partial rows must not satisfy the complete-census acceptance.

**W6-F2 — depth exhaustion**

Use a finite chain longer than the proposed ancestry bound. Assert depth refusal rather than recursion failure, silent truncation or green completion.

The witness construction and every iterator are finite. No external app/provider is involved. Test-runner bound exhaustion is failure, never skip.

Retain all original W6 docket/exemption controls and every incumbent mounted, inherited, unknown, duplicate, HEAD/OPTIONS, vacuity and stale-exemption control.

### 3.6 Sabotage additions

Add these one-hunk σ cases to the required future evidence:

- restore global identity suppression;
- omit the effective mount prefix;
- drop low-priority candidate traversal;
- collapse repeated same-path occurrences;
- suppress cycle diagnostics;
- suppress budget/depth diagnostics or treat partial results as complete;
- use the unresolved/pre-include dependant.

Run each against the targeted census controls and the **full then-current admitted E*** list. Record actual E* reds or **NONE**; do not predict E* reach from the fact that JourneyOne uses the census.

The adversarial controls remain the guard’s own KEEP witnesses under PR-17. A σ caught only by the guard’s control remains meaningful; it is not an excuse to remove the control.

## 4. B2 — implementation ownership and allowlist

### 4.1 Replace the original “three product/nine witness paths” shorthand

The cut now contains:

- **Three product implementation paths** from the original plan.
- **One additional instrument implementation path**, also containing witness work:
  `packages/spine/tests/test_console_route_guard.py`.
- The original **nine witness paths**.
- Two added hand-owned record paths:
  `exchange/CAPABILITY_LEDGER_IDS.txt` and
  `exchange/PROVISIONAL_SETTINGS.md`.

These overlapping file counts describe ownership roles, not additional distinct copies of the file.

### 4.2 Exact ownership

**Witness maker**, who builds no product/instrument implementation:

- writes W6-M/C/F adversarial controls red;
- writes exact-four/empty-docket expectations and existing witness regrading;
- owns new/changed test methods and assertions;
- owns the planned exemption/docket data correction;
- does **not** change `_resolved` to cure the new traversal controls.

**Different product/instrument maker:**

- implements the original four API guards and browser boundary;
- changes **`_resolved` implementation only**, including its local traversal limits/helpers and implementation-specific corrective documentation;
- does **not** change witness methods, assertions, expected exemption membership, docket pins or test fixtures to make failures pass.

The two authors edit this shared file **sequentially**, by explicit hunk ownership. The product/instrument maker receives the committed red witness candidate. If an assertion needs correction, it returns to the witness maker and invalidates affected prior review.

No simultaneous writers. No hidden instrument implementation hunk inside “witness-only” work.

The ordinary and bypass doors review the entire resulting file, including the before/after implementation and all assertions.

## 5. B3 — explicit PR-34 UI regrading

### 5.1 Replace W5’s generic “keep and extend PR-34 controls”

The witness maker must explicitly change these two incumbent groups in:

`web/src/console/ConsoleShell.test.tsx`

1. **`PR-34 existing gated reads follow ordinary sign-in`**, beginning at 967.
2. **`PR-34 gated read context lifetime`**, beginning at 1027.

Do not delete either group. Do not reduce them to fetch counts.

### 5.2 Ordinary sign-in group: exact replacement behavior

The current group waits for each signed-out child’s refusal label and expects Storm/CaseRoom/rail nodes to exist before login. It also expects the formerly open reads and nodes to remain unchanged across login.

Replace those expectations with:

**Before login**

- Wait for the existing sign-in form/shell signed-out state.
- Assert protected child panels are absent.
- Assert no protected panel requests, including queue/notices/send-posture and the five existing siblings.
- Assert no child refusal label from a panel that is not mounted.
- Keep the real form interaction: enter the fictional handle/password and click Sign in.

**After login and witnessed whoami**

- Assert the witnessed seat is displayed.
- Assert the selected sibling performs its read.
- Assert its substantive current-state result is displayed.
- Assert the formerly open panels now mount and issue their required reads.
- Do not preserve pre-login panel-node identity: those nodes must not exist before login.
- Assert obsolete refusal text is absent.
- Preserve **no automatic action firing**, including the existing freeze/stamp prohibition. Login itself is the intentional bootstrap action.

Rename the group/test wording as needed to describe guarded reads rather than open reads. No new surface words are seated by a test rename.

### 5.3 Context-lifetime group: exact replacement behavior

At the group’s first parameterized test:

- Loading/out/error all unmount the child.
- Each transition clears previously displayed facts.
- None causes an additional protected child read.
- The signed-out branch no longer increments `expectedReads` or waits for a child refusal label.
- Returning to the same witnessed identity mounts a fresh child and displays its substantive result.

In the pending-prior-read test:

- Remove the signed-out extra-request expectation.
- All three retirement states have the same child-read count: the original request plus the fresh request after return.
- Resolve the old promise while retired and assert it cannot repopulate the old facts.
- Return to the witnessed identity and assert the fresh substantive result.

Retain the remaining controls and their behavioral assertions:

- old success cannot overwrite a newer witnessed seat’s refusal;
- old rejection cannot overwrite a newer witnessed seat’s success;
- settled facts disappear before a changed handle/identity read resolves;
- tenant/operator/handle changes retire the old context;
- card change discards the previous card’s delayed reply;
- returning to a prior card reads it again;
- an unresolved next-card request does not retain the former card’s facts;
- equivalent identity objects preserve the intended dispatch input’s **DOM node and draft value**;
- equal identity does not cause an unnecessary refetch;
- no automatic human act fires.

The newer refusal/success controls remain authenticated-context tests. Do not replace them with signed-out flat-response assertions.

### 5.4 Extend coverage to the three formerly open panels

Keep the shell-level unresolved-read test replacement from original W5.

Add appropriate context controls for Storm, CaseRoom and ThisSeat using the actual panels and existing response shapes:

- loading/out/error: absent panels and no data requests;
- witnessed return: substantive panel result;
- identity change: old context retired;
- delayed prior reply: cannot overwrite the current context;
- CaseRoom card change: old notice content cannot survive or overwrite the newly selected card;
- no automatic approval/freeze action.

Add only the required existing-component imports/test harness branches in this same witness file. No new product path or new abstraction is needed.

Preserve draft/node identity where the existing semantics intentionally preserve it. This erratum does not promise that a draft survives an identity change that deliberately retires its owner.

### 5.5 Source-derived first-red expectations

On current main:

- The revised ordinary-sign-in test should fail because signed-out SessionRead children mount and request data.
- The revised lifecycle test should fail because the `out` transition mounts a child and performs its extra read.
- The unresolved-shell test should fail because the three formerly open panels mount and fetch before whoami resolves.

These are **source-derived expectations, not measured results**. The independent witness maker must establish the actual first behavioral assertion and red output before implementation.

## 6. Ceremony and completion additions

Add to original §8:

1. Preserve the independent REFUSED report and this append-only erratum.
2. Submit the original plan **plus this complete erratum** to a separate independent recheck.
3. No maker dispatch before the resulting plan is accepted.
4. Witness maker commits the B2/B3 adversarial and regraded witnesses red before implementation.
5. Distinct product/instrument maker implements the three product paths and `_resolved` hunk under §4 ownership.
6. Serialize ledger/ID work with LED-1.
7. Ordinary door checks behavioral red/green, every changed assertion and traversal semantics.
8. Bypass door enumerates all census teeth before/after, including budgets and cycle/mount treatment, and writes its bypass judgment.
9. Register the instrument implementation, provisional limits, doors, σ evidence, residuals, digest and joint revert.
10. Keep design door/DRAFT mark, full E* sabotage runs, real-clock acceptance, stranger clone and two independent landing checkers.
11. Recompute actual partition/runtimes at integration. This erratum adds methods in an existing module, not a new module; added seconds remain UNMEASURED.
12. Preserve the two bound journey changes and exact two-digest re-binding dependency. The new ID append and census repair create no third bound source.
13. No stale manifest, pin edit, assertion weakening or partial traversal can produce a claimed green landing.

Add to “done”:

- `J-QG-1` row and ID are paired; the exact 212-line prefix digest remains correct.
- Shared subapps are censused in both mount orders and nested effective contexts.
- Cycles and exhausted traversal limits refuse visibly.
- Duplicate occurrences and all incumbent census teeth remain.
- Both named PR-34 groups satisfy the new signed-out boundary while retaining their substantive context/draft/action controls.
- Independent recheck accepts all B1–B3 cures on the complete plan.
- Runtime evidence comes from the built candidate; this erratum supplies none.

## 7. Limits and closure

The original privacy boundary is unchanged:

- all eighteen console data/identity GET declarations require the witnessed operator;
- exactly four bootstrap/control exceptions remain;
- whoami stays guarded;
- no member-route change;
- observed session-context cleanup remains the UI promise;
- continuous expiry, copied-token revocation, in-flight cancellation and broader authorization concerns remain the named follow-ons under PR-218.

Clocks: start **2026-10-01 14:06:09 UTC**; last read **14:11:28 UTC**.

No files, branches, worktrees, tests, product imports, product runtime, containers, network, providers, paid calls, commits/pushes or agents were created or run. No guard refusal occurred.

**Read-wrapper disclosure:** the initial report read/hash/redaction used Python standard-library imports. That exceeded the literal “no imports” wording; no product module was imported. Subsequent source display used tool-result redaction without Python imports. Every displayed source span was redacted before output; no phone-shaped fixture or provider identifier was displayed in this erratum task.

This erratum is complete for a separate independent recheck. **It is not implementation approval.**