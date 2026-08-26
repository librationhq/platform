# GATE B CHECKLIST — the real-data crossing, enumerated so it never waits on paperwork

**What this sheet is (D-128 ruling 6):** every condition that must be TRUE before
the founder can cross Gate B, gathered from `DEPLOY_RUNBOOK.md` §0/§IV-C, the
vault's E16.7(3), and the council record — with, for each row, WHO owns it and
HOW it is verified. **What it is not:** a crossing. Gate B is one of THE
HANDOFF's three HELD classes; nothing on this sheet is an act by the delegated
hand, and several rows are acts only HIS hands may perform.

Legend: **[HIS]** = only the founder · **[PRE-B BUILD]** = buildable by the
campaign under normal door/PR law before the crossing · **[VERIFY]** = a
measurement either may run.

---

## §1 · Standing preconditions (all must be TRUE before §2 even opens)

- [ ] **Gate A complete through drill #1 dated** — runbook §IV-A rows 1–10,
      including "the deploy is not done until drill #1 is dated" (restore →
      `verify_export` green offline → destroy → date). [VERIFY: the drill's
      dated record exists]
- [ ] **The 62 fired and post-mortemed** — tranche record sealed, stop rows
      diagnosed (`stop_diagnosis` now rides every record), tranche-2 sized at
      his desk (D-128 ruling 5). [VERIFY: `evals/records/` carries the run]
- [ ] **The verifier arc landed** (D-128 ruling 3) — a standalone third-party
      tool proves a sealed export RED-first against a tampered copy. [VERIFY:
      the verifier refuses a mutated export in its own test]
- [ ] **Crucible tip taken** — Gate A attacked the deployed machine before any
      real person stands behind it (§0 ruling: Gate A runs BEFORE the tip;
      the tip precedes B). [VERIFY: tip record in the vault]

## §2 · The witness seat — E16.7(3) vests AT this crossing

> **(3) The outside hand.** At first production deployment — the first time
> Libration stands between a real person and harm — a named external human
> witness exists: not the founder, not under the company's keys, receiving
> the witness reports on §18's cadence; E16.2's solo stand-ins retire for
> that power.

- [ ] **[HIS]** Name the witness — a real human, outside the company's keys.
- [ ] **[HIS]** Seat them: they receive the witness reports on §18's cadence
      (the runbook's conservative posture: "never let Gate B arrive with the
      seat empty").
- [ ] **[HIS]** Record the seating as a §14 decision in the vault; the §18
      keeper-vesting row flips from ⚠ pre-trigger to named-and-dated.
- [ ] **[VERIFY]** A trigger passed unvested is a witness P0 (E16.7 Check) —
      confirm the row flipped BEFORE real data moved, not after.

## §3 · The T1 dial (runbook §IV-C — same home, dialed up; no re-platforming)

- [ ] **[PRE-B BUILD]** RDS single-AZ → **Multi-AZ** (modify-and-reboot;
      window planned, beat-staleness alarm expected to fire once, honestly).
- [ ] **[PRE-B BUILD]** **CloudTrail + RDS/pgAudit logging ON** — the audit
      trail exists before the first real row, never backfilled.
- [ ] **[PRE-B BUILD]** **AWS Organization + SCPs** structure (RD3-1).
- [ ] **[PRE-B BUILD]** **Cross-region backup copies** on.
- [ ] **[PRE-B BUILD]** **RDS Proxy reconsidered** — a decision row either way.
- [ ] **[HIS]** **FERPA paperwork start** — the paperwork is his signature.

## §4 · The anchor beat — the one row D-130 just unlocked

Runbook §II.5 said the heartbeat "honestly does not anchor — lawful at Gate A,
**not a posture to carry into Gate B**." That row was blocked on endpoint
names; it is blocked no longer: **D-130 chartered the TSA act** (DigiCert +
Sectigo, `packages/spine/proof/tsa.py`, verify-offline proven, records at
`evals/records/tsa/`).

- [ ] **[PRE-B BUILD]** Wire the worker's anchor beat to the chartered
      `stamp()`/`verify()` (normal arc: door → PR → CI; touches no sealed path).
- [ ] **[VERIFY]** Observe ≥1 real anchored beat in staging: token verified
      offline against the pinned CA; anchor cadence = the RPO, stated.
- [ ] **[HIS]** Ratify the cadence number (the RPO is a promise to people).

## §5 · Rollback posture AT B (changes shape at this gate)

- [ ] **[VERIFY]** PITR restore rehearsed → **`verify_export` after ANY
      restore** (council §VI.2) — the sealed chain is what makes a restore
      provable; a restore that dropped or reordered a sealed event fails at
      the chain, loudly.
- [ ] **[VERIFY]** DNS TTLs low near cutover; previous image tags named
      (rollback is a fact, not a guess).
- [ ] Fictional-data "destroy and re-apply from zero" is DEAD at B — PITR is
      the only lawful undo once a real row exists.

## §6 · The crossing itself

- [ ] **[HIS]** The explicit per-crossing go, recorded — the runbook's order:
      *witness seated + per-crossing go → Gate B cutover.* No standing
      authorization reaches this line; THE HANDOFF holds it by name.

---
*Prepared under D-128 ruling 6 while the 62 runs. Sources: `DEPLOY_RUNBOOK.md`
§0 (ruled 2026-08-20) · §II.5 · §IV-A/B/C · vault `1_Truth/3_Engineering.md`
E16.7 · E9.3 · THE HANDOFF (`1_Truth/decisions/2026-08-20-THE-HANDOFF.md`) ·
D-130 (TSA chartered). Every row's owner tag is the sheet's claim; his eye is
the check on the tags themselves.*
