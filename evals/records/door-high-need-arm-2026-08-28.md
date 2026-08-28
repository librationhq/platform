# DOOR RECORD — THE HIGH-NEED ARM (2026-08-28, two doors)

**The artifact:** arm 3 of the page lane — every OPEN
`restore_reach_tasks` row with `high_need = true` pages the on-call
after hours, once, content-minimal — under the founder's same-night
"Both, staged" ruling (the fuse-and-wire council): the on-call leg
wired now, the named-human leg staged for the operator-contacts lane.
0121 (the subject CHECK widened by 0115's discipline + the restated
catalog COMMENT), paging.py arm 3, two witnesses (twelve total), the
weakening ledger + KNOWN_WIDENINGS + the harness probe, the sheets
(PAGE_LANE's ⚑ recorded ANSWERED; THE_ROAD_SITTINGS' sitting-① rider),
the fix_plan entry.

**The authority chain:** 0091's ratified sentence (2026-08-11,
"unreached HIGH-NEED pages the named human immediately at timeout") ·
the page lane's merged ⚑ naming the inversion (#62) · tonight's council
rulings: the fuse-and-wire bundle, then "Both, staged" with the
contact-fabric disclosure heard.

**The discipline:** maker ≠ checker; two fresh doors. Both verdicts
verbatim. One timing disclosure for the record's honesty: the maker
cured `web/src/console/Escalations.tsx` minutes after the re-door
launched; the re-door's read landed on the cured text (its finding 6
quotes it), so the verdict stands on the true state — but the edit was
made while a review was in flight, which the house's own mid-land law
frowns at, and is named here rather than hidden.

---

## DOOR 1 — REFUSE (one finding: the arm falsified four standing surfaces; the machinery confirmed whole)

1. **DISQUALIFYING — the artifact falsifies four standing record surfaces and leaves them standing.** Arm 3 wires the high-need class to the pager and the sheet marks the fork RULED, but the record still asserts the opposite in four places this diff does not touch:
   - `packages/spine/notify/restore_reach.py` (~line 158–165): "the founder's *'pages the named human immediately'* STILL lands only as `restore_reach_tasks.high_need = true` … The high-need mark is NOT wired to the page lane … where that page lands is his fork, staged on sheets/PAGE_LANE.md (⚑)." False on all three counts after this diff.
   - `packages/spine/console/escalation_read.py` (lines 6–16): "the high-need class is deliberately NOT wired to it — its ratified recipient … is his fork … STILL lands only as … a recorded, urgent MARK." False.
   - `packages/spine/api/console_api.py` (~line 561–565): "the high-need class is deliberately NOT wired to it (its ratified recipient is his fork, ⚑ …)." False.
   - The **live catalog COMMENT** on `spine.restore_reach_tasks.high_need` (last restated by 0120 §5): "this class is deliberately NOT wired to it … Do not read it as 'someone was told.'" — 0121 makes this false in every applied database and restates nothing. This violates the corpus's own uniform discipline, stated in 0120 §5 itself ("the live catalog stops contradicting this migration", the 0101 re-issue precedent; 0094 §3 "the table's own words, brought true") — the exact discipline whose DROP+re-ADD half 0121 claims to follow. These are the same paragraphs the 0120 change carefully lifted with dated strikethroughs; this change edits `paging.py`'s docstring and leaves its three mirrors and the catalog asserting the inversion still exists. Consequence is operational, not cosmetic: an operator reading the gated console modules or `\d+` at 3 AM is told the gravest class pages no one and the console is the only watcher — while a page may already be sitting on the on-call's ledger. No test pins this prose (verified), so nothing will ever go red on it. Cure is small and needs no new ruling: restate the COMMENT inside 0121 (file is untracked, still mutable) and lift the three headers in the same change.

2. **AUTHORITY — passes.** 0091's ratified row verified verbatim (`high_need_pages_at_timeout`, "unreached HIGH-NEED pages the named human immediately at timeout"); PAGE_LANE's merged ⚑ present with the inversion named; nothing exceeds "Both, staged" — no new literal, no new table, no contact fabric invented. The named-human leg is genuinely STAGED, not dropped (sheet + `paging.py` docstring + fix_plan all say so, with the 0092 ground verified verbatim: operators carry "NEVER a person's email/phone"; `oncall_contacts` confirmed the only staff-contact store — 0032's fictional campus-desk graph facts are not a staff fabric). On the "immediately vs window-gated" question, my judgment: **disclosure suffices** — the ⚑ he ruled on proposed wiring the class to this pager, whose after-hours charter and window law were already his own ruling; the change strictly increases compliance (zero pages → after-hours pages) while daylight is covered by the office-hours ruling plus the gated escalations read (verified: `escalation_read.py` orders `high_need DESC` behind `require_operator`); and the residual gap is left ⚑ in his flag lane with the one-word lift named. Disclosed, not smuggled.

3. **CONTENT-MINIMALISM — passes.** Arm 3's SELECT never reads `member_ref`; `_page`'s row carries (tenant, kind, task_id, card_id, contact_ref, channel, deadline) and its payload carries extra + ids + contact/channel/deadline/_actor — no member ref anywhere. test_k's assertion is real: `_staged` returns the full jsonb payload dicts, and the test both checks the key absent and `json.dumps` of the whole payload for the fixture value `member-under-test`. Returns are counts only; `contact_ref` stays in the sealed record and out of returns (γ-D2 unchanged).

4. **0121 MECHANICS — pass.** `pages_subject_kind_check` is the correct PG auto-name for 0120's inline column CHECK (table_column_check) and is proven empirically: the harness's un-conditioned DROP succeeded and the named probe refused `bogus_kind` by that exact name (the helper hard-fails on an empty witness). Prior two values byte-identical. Ledger entry, KNOWN_WIDENINGS tuple, and SIX→SEVEN are all covered by real measurement — the widenings test walks the corpus and compares the set whole, not a count. Sentinels unaffected: no new table/FK; `test_tenant_coherence` + `test_access_matrix` run green (12 tests OK).

5. **ARM 3 — passes.** Both joins tenant-pinned; `notice_id` is NOT NULL with a composite-tenant FK (0091), so the inner join can drop nothing; once-ever via the LEFT-JOIN exclusion plus `ON CONFLICT ON CONSTRAINT page_one_per_subject`; the arm sits after the window return and the contact fetch (no unbound-variable path; unconfigured campus still reports itself); `assert_session_tenant` unchanged upstream; test_l genuinely witnesses resolved (0095/0107-conformant resolution), non-high-need, and daylight exclusions.

6. **SHEETS — pass.** Every sentence of the PAGE_LANE ⚑ ANSWERED block checks against code, including the recipients-shape caveat (the unique would indeed refuse a second recipient row); the original flag is kept explicitly as history. The rider's INSERT is valid against 0120's DDL (channel defaults to 'seam'; PK enforces one row per campus; the doubled quote is correct SQL).

7. **RUNS.** `test_paging` 12/12 OK · `test_migrations` 10/10 OK · `apply_harness` GREEN ending "• 0121: the widened subject CHECK holds … a bogus kind refused by name." · fix_plan numstat is 15 0 as claimed.

NOTES (non-disqualifying): (a) `sweep_pages`'s function docstring still lists three return counts — `high_need_pages` missing from the return spec while the module docstring was updated; fold into the cure. (b) The rider's "which today holds only test data" — no seed inserts an `oncall_contacts` row anywhere, so a live deploy holds nothing at all; the meaning is fair, the phrasing slightly loose. (c) `oncall_contacts.contact_ref` has no visible-character/shape constraint enforcing "a NAME, not phone/email" — the rider instruction is the only guard; pre-existing 0120 shape, out of this artifact's scope.

One fault, one cure, no new founder word needed: restate the `high_need` catalog comment in 0121 and lift the three module headers, then this confirms.

---

## THE CURES (maker, between the doors)

The four surfaces lifted with the house's dated form: restore_reach's
header (the wiring told truthfully; mark≠REACHED kept — "the page wakes
the watcher; the member is still unreached until a human closes the
last inch"), escalation_read's header (the daylight-watcher and
identity-surface truths), console_api's `/escalations` docstring
(same), and 0121 gained the restated catalog COMMENT (0120 §5's own
discipline — "THIS MARK PAGES, AND IS STILL NOT 'SOMEONE WAS TOLD'").
Escalations.tsx's sibling block lifted in the same pass. Door-1 notes
(a) and (b) cured (the four-counter return spec; the rider's
no-seed-exists phrasing). The multiline sweep re-run: zero standing
falsified claims.

---

## RE-DOOR — CONFIRM (all cures verified; the sweep clean)

All seven cures verified true against the code, re-derived independently; both door-1 notes cured; the sweep finds no standing falsified claim anywhere in scope; all runs GREEN.

1. **restore_reach.py header — CURED, every clause true**, verified against the artifacts, not the prose: arm 3 selects only `r.task_id, n.card_id, r.notice_id`; the payload carries no member ref; the window gate sits ABOVE arm 3; `spine.oncall_contacts` is the recipient; test_k asserts the key absent AND the ref value absent from the serialized payload.

2. **escalation_read.py — CURED, and the ordering claim is real**: `_OPEN` orders `t.high_need DESC, t.opened_at ASC, t.member_ref`; the identity surface claim true (member_ref behind require_operator); mark≠REACHED kept.

3. **console_api.py — CURED.** Both halves true: the arm is window-gated off during business hours (the read is the only watcher then), and content-minimalism means identity resolves only here.

4. **0121's restated COMMENT — true in every claim, lands GREEN.** Each clause verified: pages the on-call after hours once (window gate + unique + ON CONFLICT); content-minimal; named-human staged (0092:50 verbatim); daylight watcher = the gated read; seam ≠ reached (0120's channel CHECK). The widening exactly as claimed; the ledger + KNOWN_WIDENINGS + harness probe present and correct.

5. **Both door-1 notes cured** — the four-counter return spec; the rider's phrasing, verified by grep: zero oncall_contacts inserts anywhere outside the test fixtures, exactly as disclosed.

6. **The sweep is clean.** Eight hits, every one judged lawful (OIDC "crossing is not wired" posture language — a different, true fact; a breaker test's failure text; PAGE_LANE's explicitly-labeled historical flag under the ANSWERED block). **Escalations.tsx: cured, not strayed** — the lifted block tells the wiring truthfully and keeps "a reader must never take an open task — or a page — for someone having been reached." No "deliberately NOT wired" claim anywhere in web/src. Root standing docs checked; ARCHITECTURE's high-need lines are the ratified law itself, wiring-state-silent. 0120's migration FILE retains the old sentence as immutable history — the corpus's own discipline; the live catalog is what 0121 cures.

7. **All runs GREEN, ledger unchanged.** test_paging 12 OK · test_console_escalations 20 OK · apply_harness GREEN with the 0121 line · fix_plan 15 0.

NOTES (non-disqualifying): N1 — arm 3 INNER-joins notices where the read module LEFT-joins for drop-proofing; equivalent today by 0091's NOT NULL composite FK; one-line hardening available if that ever loosens. N2 — 0091's `high_need_pages_at_timeout = {"immediate": true}` is not read by arm 3 (window-gated like its siblings); this is exactly the ⚑ nuance left for the founder's eye — the record here notes the ratified row and the arm's behavior diverge KNOWINGLY pending his word. N3 — card_id travels as a column, not payload; the surfaces' "task and notice ids" phrasing describes the person-adjacent payload and remains accurate.

---

## CLOSURE

One finding, one cure, two doors. The finding was this day's own law
applied back to the day's last act: wiring a class must lift every
surface that said it was unwired — the maker's earlier lifts were
themselves the falsified surfaces. Carried forward as open
observations: N1's LEFT-JOIN hardening, N2's "immediately" ⚑ (his
word), note (c)'s contact_ref shape guard (pre-existing 0120 scope).
