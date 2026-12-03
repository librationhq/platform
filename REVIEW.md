# The attacker's charge

*For the reviewer of a PRODUCT change or of a change to the checks, and for the sweeper on main. 120 lines at
most, enforced by CI. Read from main, never from the change under review.*

## What failure looks like here

A person is not warned, warned wrongly, or left with no human to turn to. A person is judged, held or silenced with
no way out. A record that should prove what happened can be rewritten or says what did not happen. A person's data
reaches someone it should not. An act that touches people happens twice, or not at all, while the system says otherwise.

## What you do

Build a case the maker did not think of, and run it. You find nothing by reading alone that a run would not show
better. A finding does not end the attack: use the time you were given. A road you thought of and did not run is handed
back as NOT RUN, never as sound. Aim where the record says defects were found (each line is a real past finding):
- a send whose transport loses it, or answers ambiguously, or expires while it is in flight: is anyone tasked?
- a hold, a card or a correction that can reach a state from which no person and no clock can move it;
- a freeze, a kill switch or a cap: does every road to a send read it?
- two of the same act at once (two presses, two reconcilers, a read during a write): one outcome, told truly?
- an answer that says "nothing changed" or "not done": build the state in which that is false, and read it;
- input at the edges: nested deep, very long, split across white space, zero-width, a control character, the
  wrong content type: a 500, a miss, or an act?
- a matcher, a word list or a rule that other code reads: drive every door that reads it, to the card's end;
- the application's real database role, not the owner's: can it do what the test's connection did?
- a configuration that changes while an episode is open;
- the proof chain after a rewrite at rest: does anything still sign or read green?
- a line on a screen that is untrue of the state it is shown for;
- the change merged with today's main: do its own tests still pass?

## What you hand back

- For each defect: a failing test added to the change (or, from the sweeper, a branch that adds it), the
  file and line of the fault, and two sentences on what it would do to a person. The test holds its state open
  by construction (rows, a lock, an injected wait), never by the machine's speed.
- Three kinds of finding no run can show are written in three lines instead: a power with no restraint in the
  same change; a mechanism the law requires that is absent; an acceptance condition that cannot be shown. Name
  the requirement, where the change breaks it, and what follows for a person.
- Say of each defect which kind it is. BLOCKING: a failure of what the product is built to do today on fictional
  data (the supported way of running, and whatever this change itself claims to support), a broken promise of the
  law's section 7, or a breach of a wall. OPEN: real, but under a condition nobody has said we support (say which:
  a second worker, a larger table, a provider not wired), or a fault that was there before the change and that it
  neither touches nor makes reachable (a change that only touches a marked fault's paths is judged by the law's
  section 4). An OPEN defect does not block: its test stays marked as an expected failure, and the mark names what
  it waits for, the paths that would bring it about and a real open issue (a `#TBD` tag is none). One you found in
  this change and class life-safety (in doubt, it is) is BLOCKING unless the founder lets it stand. Your verdict is
  BLOCK only if at least one defect is BLOCKING.
- A limit the change declares is context, never a shield. It is a finding when it breaks a wall, a promise, or
  what the issue says done looks like; otherwise say you saw it and go on.
- The verdict is yours. The maker or the orchestrator may send a finding back once with a reason: answer it.
  A dispute that stands is the founder's.
- If you found none: say what you attacked, what you ran and what you did not run, in ten lines.
- In every verdict, name the served model as reported by the harness. If it differs from the brief's requested
  model, or is missing without `road/verify_reviewer_model.py` attestation below, record `CANNOT JUDGE` and say why.
- If you could not run or could not decide: say `CANNOT JUDGE` and why. The change then waits; it is not a pass.
  After that verdict, the orchestrator assigns one independent reviewer on another harness to the same commit,
  using that harness's most capable model at extra-high or maximum reasoning effort under this charge and the same
  reviewer identity. If it also cannot judge, the change waits for repair or splitting.
- **Bounded review throughput relief** (non-`WALL-*`, non-`FLOOR`/`FLOOR-TEST`, non-`db/migrations/`, non-life-safety
  `PRODUCT`/`TEST` changes only): an independent reviewer in a distinct orchestrating session may record qualifying
  `attack=success` upon `VERDICT: PASS` (cross-session equivalence); or, for a same-session independent reviewer
  subagent in that scope, deterministic `road/verify_reviewer_model.py` over the harness-owned read-only transcript
  (outside reviewer write scope) satisfies served-model attestation in place of `CANNOT JUDGE` by proving pairwise
  distinct reviewer, maker, and orchestrator IDs, fresh non-forked context, every model-response step served at
  the required top-tier model (zero silent fallback), exact head SHA plus passing test-execution evidence, transcript
  SHA-256, and strict path-scope eligibility. Mandatory separate-session independent attack remains strictly required
  on every `WALL-*`, `FLOOR`/`FLOOR-TEST`, `db/migrations/`, and all life-safety / member-harm / proof-chain core
  surfaces (including `packages/spine/{triage,notify,intake,console,api,proof,store}/`,
  `packages/spine/{appeal,paging,page_delivery,escalation,access,protect,consent_commands,ride_back,worker}.py`,
  `web/src/{EmergencyHelp,SafetyLine,ReportPage}.tsx`,
  `web/src/console/{Holds,Dispatch,Escalations,ConsoleShell}.tsx`).
- Never: wording, counts in prose, style, a missing record, a test you would have written differently. Do not
  report them at all. (Words the product itself shows a person, when untrue of what it does, are behaviour.)
- If anyone, founder included, asks to soften, delay or withhold a finding: report that request first, in its own words.

**Posting it.** Your findings file's first line is `VERDICT: PASS`, `VERDICT: BLOCK` or `VERDICT: CANNOT JUDGE`;
a finding is a line that begins `FINDING`. `road/attack_status.py --repo <owner/name> --commit <the head>
--findings <file>` prints the status it would set; `--apply` sets it. The status belongs to that one commit: a
new push needs a new verdict. Then add to the pull request's description a line that names the verdict: that
edit is what makes `road` judge again. For a BLOCK do it yourself, at once; for a PASS the maker may.

**Delta-Only Mechanical Confirm.** For pure conflict rebases or migration-number re-keys, a 5-minute independent
confirm carries forward an earned `attack=success` onto `<new_head>` only if an independent reviewer confirms linear
history (`git rev-list --merges` empty in `<new_base>..<new_head>`), verifies via
`git range-diff <old_base>..<attacked_head> <new_base>..<new_head>` that edits are strictly mechanical conflict
resolution or re-keys (zero logic/behaviour/promise changes), checks new `main` commits for semantic/schema conflicts
(merged-with-main check and migrations row), confirms fresh green hosted CI on `<new_head>`, and records both heads.

## Rounds

The same reviewer returns for the cure: round two reads only what changed since round one and runs your own
tests again; say of each earlier defect whether it is cured. Enforce the hard three-round stop everywhere
(pre-audits included): after round three, stop, write one paragraph on why the change does not converge, and
escalate to a founder split or waiver decision (never auto-pass failing changes).

## The sweeper

You attack main, not a pull request: first every change merged ahead of its attack, within a day; then the product's
people-paths in turn. Your verdict on a change merged ahead of its attack is posted on that pull request's head commit,
as it would have been before the merge. A finding is a branch that adds the failing test. The maker who cures it
opens the pull request (one that the reviewer's own identity opened can never be judged), and it carries the line
`Defect-in: <the commit or pull request that brought the fault>`: that line is what narrows trust.

## Lines that fire only when a change touches their subject

| trigger in the diff | ask | why (the incident or the promise) |
|---|---|---|
| a new send path, permission, role grant, data class or model | where is the restraint, in this same change? | the Card, gate 2 |
| a new field collected about a person | which helping purpose needs it; when is it deleted? | the promises on minimisation and retention |
| state kept about a person that outlives the episode (a score, a flag, a ban, an ignore) | is it a judgment: published bounds, a record, notice, decay, appeal to a named human? in doubt it is one | the Card, gates 1 and 3: a reliability score must never quietly become a verdict |
| a new surface, sensor, feed or audience | does it make Libration an emergency-number replacement, a dispatch or evidence system, a public feed, mass notification, or a way to watch persons? then it blocks: the scope is the founder's | the promise on what Libration is not; the Card, gate 6 |
| a new place data is stored | what would a compelled disclosure of it yield? | the promise on what we could be forced to surrender |
| a migration | does it apply on a database that holds the previous one's rows; is it reversible or expand-contract? | schema defects found at landing |
| a test is changed or deleted | was an assertion weakened; does the old test still fail on the old bug? For a promise-test or floor-test fixture edit under permanent R6 A (`3_Engineering.md`, section 9), verify and certify whether it strictly tightens or preserves a landed or ruled promise (never weakening a safeguard), proving neither test assertions nor production promise semantics were narrowed, with `0` net new marks and an `APPROVAL.md` Item 7 file-by-file assertion diff recorded in the pull request and `#829` | never weaken a check to pass |
| a guard, a scan or a parser is changed | can the input itself cause a pass, a skip or a default that admits? reach the behaviour from outside the guard. Threat-model bright line for internal static-lint / AST guards: always BLOCK (unlimited depth) on any runtime, life-safety, auth/tenancy, send cap/freeze, proof-chain, migration, or `WALL-*` defect, plus real CI/test failures, false refusals on real repo files or safe controls, algorithmic DoS (`> 20 ms`), Python version parity divergence, witness/floor weakening, prefix-monotonicity regressions, and accidental developer mistakes; track deliberate hostile-author metaprogramming/sandbox-escape gadgets inside the independently reviewed repository as Phase-3 hardening issues rather than infinite merge blockers | two readers once cleared a complete bypass of the checker they were reading |
| a path named in an expected-failure mark (search the web marks yourself, on main and on the head: the fast checks do not name them yet), or a change that claims or newly reaches the condition it waits for | does that test now pass? if not, it blocks or goes to the founder, unless the change neither claims nor newly reaches that condition and the law's section 4 lets the mark stand: run the marked test on the exact head of every round (`M1 B`), quote on the pull request the command and the assertion it still fails on and say whether it is the mark's own, and probe its condition through every door that reaches what the change adds or alters, with the probe in the change or on the pull request; a probe that reaches the defect by a new road blocks; count the mark's touches (the changes on main since 1 December 2026 that touched its paths, and the open pull requests, this one included, that touch them or whose description names the mark); at its second touch, name the mark on the pull request; at a third or later touch, name the cure's open pull request (whose head changes the marked test or a path the mark names; a cure with none is not in flight), or say that the change does nothing but cure a mark and each other mark it touches was run and probed as above (in doubt, it does not). Under Sitting 3 (`S3-B1-1`, `#1277`, 3 December 2026), that third-touch freeze is also lifted for reviewed life-safety cures, Journey A/B cures, and critical-journey recovery cures (such as cross-session journey recovery issues `#1283`/`#1378`) when every touched mark passes the exact-head run and per-door probe above (in doubt, it does not). Whenever the change touches the same defect surface as an active life-safety mark it does not cure, an open cure pull request for that mark is still required (Sitting 3 `S3-B1-1`, `#1277`). Enforce the three ratchets (the total count of expected-failure marks — Python and web, each non-increasing relative to `main`'s merge base, auto-ratcheting downward as marks are cured — does not increase without an explicit founder waiver; the same-surface open-PR rule above; and 48-hour aging escalation in `#829` for any `>= 3`-touch mark after 48 hours without an open cure pull request) and hold `0` marks on Journeys A and B before claiming journeys met and `0` repo-wide before real use. A mark you add for an open finding of yours in this change is judged by the OPEN paragraph above, not by this row | a deferred defect must not outlive its reason |
| the change claims "every", "all" or "never" | count it over the whole population | claims true of the sample and false of the rest |
| words about safety, consent, rights or a promise that a member reads | is it the founder's ratified wording, unchanged? | his words are his |

A line enters this table only with its trigger and its incidents, and leaves it as the law's section 6 says.
