# Quarantine protocol preparation

15 September 2026. T0/off-cliff, delegated report-only. No product or implementation code changed; no services, runtime tests, full oracle or landing.

Read [PROTOCOL-PROPOSAL.md](PROTOCOL-PROPOSAL.md) for the source-backed current behavior, proposed server/client wire, transaction and session requirements, pending/unknown handling, copy classification candidates, and discriminating acceptance cases. The coupled contract needs root agreement before implementation.

The recommended shape retains the existing redacted queue and re-entry performer, adds an authenticated preparation plus opaque commitment, validates the actual admitted/overflowed result, and uses the existing native confirmation/session/retained-attempt mechanisms. Reauthenticate after intake's possible lock waits while the entire operation remains rollbackable. Never expose the payload or promise a preselected capacity outcome.

Two specific limits remain explicit: the current UI checks only the GET's outer array, and the existing producer stages no reversal event for overflow. Even an admitted response establishes staging, not completed folding. The current unconditional `sealed` suffix cannot qualify the proposed interface. Parent memory is not durable cross-unmount reconciliation.

## Evidence boundary

`source-verification.json` binds all 61 client-composition files, 31 server-composition files and 14 additional named sources. It verifies bytes, not behavior. `verify_sources.py` independently rechecks those exact named inputs; it does not scan the repository or start services. Run from the repository with:

```text
python3 exchange/quarantine-review-binding-2026-09-15/verify_sources.py
```

Actual source/test inspection is distinguished from execution throughout the proposal. Source selection came from the supplied manifests, Quarantine's imports and named producer dependencies. Initial narrow lookups for `intake/report.py` and `0002_event_grammar.sql` reported no such file; the imports/named migration inventory resolved them to `intake/intake.py` and `0002_sealed_store.sql`. No behavior conclusion relies on a nonexistent source. No other reviewer's conclusion was used as a substitute for the present source investigation.

The exact Q6 design and label packets were reread; the founder's selected Q6 response is in the task conversation, and enactment is still separate. The selected D10 packet was read without opening its linked protected sentence sheets. Proposed new routine copy still owes two independent exact classifications; no new founder question or policy decision is posed here.

After root agrees the contract, separate maker work can prepare candidate source and genuine failing-first tests. This packet makes no claim that the proposed protocol already works, is independently approved, or completes durable reconciliation and overflow proof.
