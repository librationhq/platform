# Support-obligation preparation — independent characterization review

2026-09-14. **Report-only, off-cliff T0. Verdict: ACCEPT THE STATED BOUNDED CHARACTERIZATION.** No material mismatch between the held JSON, the inspected selected source, and independent reproduction. This is neither review of the separately drafted support contract nor evidence of a support implementation, clinical decision, database transaction, authorization boundary or landing readiness.

I reviewed only the two packet artifacts named below and the relevant code within their eight-source public allowlist. All eight paths were validated before opening and their hashes matched. Before importing the probe's two project modules, I also checked filesystem metadata for `packages/__init__.py`, `packages/spine/__init__.py` and `packages/spine/statespec/__init__.py`: each was a nonsymlink zero-byte file. Those bootstrap checks are distinct from the eight-source manifest. No recursive search, protected source, vault, parked package, live database/provider, network, environment/credential value, product/canon edit or git mutation was used. Only this report was written.

## Independent reproduction

I executed the actual script through `runpy.run_path(..., run_name="__main__")` in a separate Python process with bytecode writing disabled. Its stdout was captured in memory, parsed as JSON, and compared with the entire held `characterization.json` object. **Exit 0; exact deterministic JSON equality, with no timestamp or other field excluded.** The held JSON's bytes remained unchanged. Reproduced stdout SHA-256: `8c81c5f293a42520ac14eebb32bee45696e7ed41ea4e001bcef258ce87f5af29`.

The probe AST-selects the actual `_require_an_instant`, `_refuse_a_terminal_card`, `_require_operator_exists`, `_stage`, `reassign` and `acknowledge` function definitions from assignment store source. It supplies the real visible-character predicate and terminal set but replaces the connection/cursor and `commit_action`. It imports the actual state model and directly exercises its pure terminal predicate. It does not import or execute the full assignment store, routing engine or application.

| Case | Observed result |
|---|---|
| Scripted open assignment | Returns the scripted new assignment ID and captures `assign.reassigned` followed by `assign.assigned`, with fictional actor, reason, assignee and deadline payloads. |
| Scripted acknowledged assignment | Raises the current specific ValueError and captures no staged event. |
| Acknowledgment on scripted active/owner_assigned card | Captures `assign.acknowledged` attributed to the returned fictional assignee, and one request for `resolve_ack` with `expect_base=active`, `expect_resolve=owner_assigned`. |
| Otherwise empty active CardState | `terminals_unblocked` returns true. |
| Engaged emergency overlay | The predicate returns false. |
| Existing stale/escalation flag set | The predicate returns false. |

These results agree with the inspected selected functions and the held JSON. The reassign source really emits an UPDATE with `state = 'assigned' AND acknowledged_at IS NULL`, reads state on a missing returned row, refuses the acknowledged state, and constructs the two recorded event arguments after the scripted successful return. The acknowledgment source requests `resolve_ack` only for the active/owner_assigned tuple in this case, then asks about the latest work order. The fake returns no work order, so later resolve-start/work-done branches are not reached.

## What the evidence does not establish

The scripted cursor chooses returned rows from SQL string prefixes and its initial assignment-state flag. It does not execute predicates, apply UPDATEs, maintain relational state, enforce identifiers/constraints or validate SQL parameters. Consequently the open/acknowledged comparison characterizes Python's response to those scripted database answers; it is not an independently driven PostgreSQL compare-and-set result. `FOR SHARE`/`FOR UPDATE` appear in captured SQL but acquire no lock here. The transaction context has no commit, rollback or isolation behavior.

Operator lookup is always scripted active, and the card is always scripted active/owner_assigned. No missing/inactive operator, terminal/foreign card, identity/session authorization, row-level security, concurrent reassignment, deadline validity or rollback case is tested. Positive use of the real visible-character and datetime predicates does not qualify their negative populations. Helpers on other unselected branches are not all present in the extracted environment, so this is not a general replacement harness for the complete functions.

`capture_action` records the requested action and keyword expectations only. It neither executes `route.apply.commit_action` nor captures the positional tenant, card or payload arguments. The acknowledgment result therefore establishes the **request for resolve_ack**, not execution or correctness of a card update, full request attribution, atomicity, engine guard evaluation or proof staging. Its captured assignment event is likewise an argument supplied to a fake cursor, not a committed or folded event.

The terminal predicate examines emergency overlay, audience obligations, live notices and `stale_pending`; the displayed CardState field list has no separate support-obligation field. That bounded observation is correct. A true `terminals_unblocked` result is only one predicate result: it is not a permitted terminal transition, completed proof/export, executed close, or demonstration that a real support card can close. The proposed support object is not represented in these inputs. This check does not prove absence of every possible support concept throughout the repository, nor that a future support obligation may be ignored.

The manifest includes routing, triage release, migrations and architecture as hashed reference files. Hashing those references does not execute their behavior. This review did not test delivery, escalation fulfillment, human responsibility, clinical classification, support acceptance, retention or any proposed obligation lifecycle. The separately drafted obligation contract was not opened or reviewed.

## Final scope finding

The packet explicitly says scripted SQL, captured action request and no actual support close. Those qualifications are necessary and accurate. Its unchanged-source claim is exactly the eight named source files, not a repository-wide integrity assertion or complete interpreter/dependency manifest. I rechecked all eight hashes at report creation; no product or prior packet was changed. The evidence is suitable as a bounded current-control-flow input to later contract work and earns no implementation, clinical or landing conclusion.

## Exact reviewed hashes

Packet artifacts:

| File | SHA-256 |
|---|---|
| `characterize_existing_assignment.py` | `b2d1be6f76262d9bea6af798e9cef4a5c3562a4fba09b7db0ccf9d62f658c6c4` |
| `characterization.json` | `8c81c5f293a42520ac14eebb32bee45696e7ed41ea4e001bcef258ce87f5af29` |

Eight finite source files, all matching `characterization.json`:

| Repository path | SHA-256 |
|---|---|
| `packages/spine/assign/store.py` | `752038c14b313beb32544f50fa0c85fa1fc8450104094683fa60b762aa8a2e48` |
| `packages/spine/reasons.py` | `0ff984fe38264793bc4f9cba3f7ed12436f51ab33514a0abfda49aa7f90e411f` |
| `packages/spine/statespec/model.py` | `73ac43e65480e19d0a848cf74c8483bc8e898ef5aa2248a8a0592e4f17108742` |
| `packages/spine/route/apply.py` | `15f7b40ea925d613d0c101b5bef0f27c20657874c2a9313b1bc038d0bfb37dad` |
| `packages/spine/triage/release.py` | `aea85327a35d79118207b0bcd373d4ec31936876f48a47e5164668daeeecb7f5` |
| `db/migrations/0002_sealed_store.sql` | `784601f174778ec302a3201839f4693f4edd100686395b3fcf0684fff2b23476` |
| `db/migrations/0003_cards_and_tuple.sql` | `4a46525ac69891c490b6a073c730ebfec33c416e3b21abc88b03883298df597d` |
| `ARCHITECTURE.md` | `8131b94d38f838b19c30531cc3f1caf72107cad33f5b13b4201af6c97984215f` |
