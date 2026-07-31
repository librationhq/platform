# fix_plan.md — THE BUILD's rolling plan + escalation queue (§21 template · E19.5)

*The campaign ledger's file half (the task tracker mirrors it). One goal in
flight at a time; a goal opens here by name before work and closes only on
pasted proof. Contract: `CAMPAIGN_CONTRACT.md` (pinned; D-077). Priority-
sorted; checked items are pruned once their proof is in the record.*

## Now (top unchecked item = next pass's work)

- [x] **G-1 · §8c items 1–2 — the GROUNDWORK doc restructure** — CLOSED
      2026-07-31 on pasted proof: moved body (1,288 lines, §8–§10)
      byte-identical by diff against `git show HEAD`; kept head (1–846)
      identical; digest + §0 reading map seated; README + AGENTS +
      CANONICAL updated same-change; oracle green. Prune next pass.
- [ ] **G-2 · LAUNCHED 2026-07-31, running** — Witness-Codex inaugural
      governance foreign exam in flight (gpt-5.6-sol, xhigh reasoning;
      brief = launch preamble + charter byte-verbatim, sha `67f6d5c2…`;
      sandbox write confined to `audits/`; the hand-launch wall stated in
      the brief; model-id probed MODEL-OK before launch). The office runs
      BESIDE the campaign (E19.8 rides along): the BUILD lane's
      one-in-flight discipline continues — next pass takes G-4. On
      completion: verify the report landed append-only as
      `2026-07-31_codex-inaugural.md` + nothing else written, archive the
      launch brief to `audits/briefs/`, trail row, commit; P0s page the
      founder immediately per the charter.

## Next

- [ ] **G-2 · Witness week 1 (charter §I.5)**: Witness-Codex inaugural run =
      the governance foreign exam (charter `1_Truth/6_Witness-Codex.md`);
      due ≤2026-08-07; cross-attests the first office's chain head.
- [ ] **G-3 · Witness 2026-08-03**: first office monthly deep audit — must
      close witness P0-1's mechanical-rule half + quote the P0-2
      memorialization (C5). Standing run per §18 (seated 2026-07-31).
- [ ] **G-4 · H-5 executable state-machine model BEFORE any schema code**
      (ARCHITECTURE §5.9/§5.10; tool pick = a §14 record; ~24–48h). Includes
      the pre-schema reads owed by the charter: `exchange/
      MERGED_DRAFTS_PROPOSAL.md` IN FULL + ARCHITECTURE §5 stage-by-stage
      deep (§5.0–§5.8, §5.7 proof store).
- [ ] **G-5 · Migration zero** from its eight named sources; `FORCE RLS`
      from the first migration, one synthetic tenant seeded (D-019; ~16–24h).
- [ ] **G-6 · Queue-library one-day spike** (D-004's named procedure; result
      = a §14 record).
- [ ] **G-7 · Demo-as-reference practice** (2–4h; D-009 item 3 — `npm run
      dev` + `src/fixtures/*` + guard scripts; reference, never alibi).
- [ ] **G-8 · §8c item 3**: AC-1..16 as a table in §6 (ID · property ·
      negative test · source cure); then §8c items 4–12 as later goals.

## Queue (E19.5 — parked for the founder; he drains asynchronously; acting on a parked item before resolution = campaign P0)

- 2026-07-31 | **Q-1 · TOKEN BUDGET** — E19.1's one open contract field (no
  ruled number exists anywhere in the record) | rec 1: a weekly
  (calibration-cycle) all-in envelope of ~25M tokens, renewable per E19.3
  health, honest approximate accounting in every digest; rec 2: no numeric
  cap — E19.3 health as the sole governor, spend still reported per digest.
  Until ruled, rec-2's posture operates de facto WITH the digest accounting
  (the contract says so honestly). | status: open
- 2026-07-31 | **Q-2 · REQUIRED STATUS CHECK on `main`** — §22's instruction;
  his ~1-minute settings act | state read 2026-07-31 (pasted in session):
  classic protection EXISTS (enforce_admins · linear history · no
  force-push/deletions) but `required_status_checks` is ABSENT and the
  effective-rules read returned `[]` — the check `success-condition (the
  oracle)` still needs selecting under Settings → Branches → the `main`
  rule → "Require status checks to pass". If GitHub asks for the Team plan
  (private repo), that fork is his: upgrade (~$4/mo) or defer to
  first-agent-PR flow. | status: open

## Flags (Card/Gate conflicts and cliff stops — escalate to the owner; never delete)

- (none)

## Failures / discoveries (structured, newest first)

- 2026-07-31 | failed: G-2 first launch — the harness background task was
  KILLED ~2 min in (task lifecycle, not the office; log showed it mid-
  exploration) | state verified clean: no partial report in audits/, vault
  tree clean, no orphan process | follow-up: RELAUNCHED DETACHED (nohup +
  pid file, pid 59439, log in session scratchpad; heartbeat polls each
  pass) — durable lesson: long foreign-office runs launch detached, never
  as harness background tasks.

## Notes (durable observations; prune when shipped)

- 2026-07-31: §8c item 12's stub ledger, current truth — (a) the VOID check
  vests in the Phase-1 product oracle (AC-8's family); (b) the founder P0
  push channel VESTED 2026-07-30 (§18); (c) the convergence-stall runner
  vests at the build's first STANDING scheduler (a session heartbeat is not
  one) — wire it when CI gains a scheduled workflow, and retire the §18
  confession in the same dated note.
- 2026-07-31: traveling-copy law meets §22 wiring — a future master→copy
  refresh of `3_Engineering.md` will overwrite the per-repo GATES wiring;
  re-wire + re-run the bootstrap is a named step of every refresh here.
