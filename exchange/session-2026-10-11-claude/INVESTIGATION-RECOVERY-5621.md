# 5621 — investigation of the stopped unknown-reap prelaunch attempt

**Investigation complete. The original freshness refusal is supported and remains STOP. No existing authority or current renewal path permits its replacement. A concrete bounded standing-policy proposal and a one-time alternative are prepared for independent factual/authority review and the founder's decision. No implementation or execution is authorized by this report.**

T2 off-cliff STATIC investigation, report-only. I am the retained agent `/root/readiness_bypass_5602`, separately registered as investigator 5621. My earlier 5617 maker work is closed and unrelated to this proposal. I did not examine its successor or any current sibling work. This report does not independently approve my own proposal.

## 1. Outcome and recommendation

The failed 5598 run did not exercise unknown reaping. It refused before helper entry because the load evidence was already older than the admitted limit. The qualifier never launched. This leaves the unknown-reap case outstanding, while preserving the correctly stopped invocation.

My preferred course is a narrowly bounded standing recovery policy for exactly the eight required local fictional qualifier selectors, with independently checked eligibility and one replacement opportunity per immutable canonical source basis and selection. The alternative is the same mechanism limited to the one exact current refusal. Both are proposed founder decisions, not readings of existing permission.

Standing is my first recommendation because the founder explicitly wants to remove recurring decisions from the development path and this failure class is distinguishable without weakening the launch condition. An eligibility error or a resettable attempt counter would defeat that purpose; the proposal therefore requires independent case classification, source/authority review, durable shared origin accounting, complete manual reads and no automatic stage advancement. It remains a bounded exception to a valid stop, not a finding that the stop should be removed.

A one-time grant is the least authority sufficient for today's problem and has a smaller future classification surface. It is the second recommendation because it leaves the same founder dependency for another eligible expiry. The relative advantage is a judgment about the stated autonomy goal, not a claim of measured repeated failures: this investigation established only the single current expiry. The founder can reasonably choose the narrower alternative.

The exact decision text and implementation/review conditions are in `FOUNDER-PROPOSAL.md`. It must receive another agent's factual and authority review before root asks the founder. The grant, if chosen, must explicitly distinguish preparation, source implementation and conditional execution; no one should infer those later powers from approval to investigate.

## 2. Verified original evidence

W means `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16`. All paths in this section are under W. I freshly read the complete original selection, all three request/tool envelopes, all case captures and completed run tool, and the refusal note. I independently verified every one of the 21 rows in `5616/CASE-unknown-reap-HASHES.json` against the actual bytes and SHA256.

| Observation | Verified value |
|---|---|
|Original selection|`unknown-reap`, separately selected quiet/load/run, one attempt each|
|Original B|`70270d64c54b3607978a1850c9af05a66d1531d36456396563610dd4e748b60f`|
|Original root adoption A|`02ddf3c865b57fba2527c18c85ce8f81891346f7986162f440bb4092d192ed92`|
|Quiet completion|Tool 0, child 0, complete streams, restored handlers `[2,15]`, no error/debt; `oracle processes []` and `recent []` in its actual output|
|Load completion|Tool 0, child 0, complete streams, restored handlers `[2,15]`, no error/debt; first load average 3.26|
|Load end epoch|1792518555.2919219|
|Run wrapper start epoch|1792518575.796393|
|Load age at wrapper start|20.50447106361389 seconds|
|Run wrapper end epoch|1792518576.006583|
|Load age at wrapper end|20.714661121368408 seconds|
|Run actual tool result|125, no live session handle|
|Primary error|`ValueError: quiet/load ordering or freshness refusal`|
|Failure locus|First `prerequisites(...)` call in `root_capture.py:749`, guard at lines 214–215|
|Helper entry / child exit|`false` / `null`|
|Run directory|Exactly `START.json`, `TERMINAL.json`, `stderr.bin`, `stdout.bin`|
|Run child streams|Both zero bytes|
|Run pending signals / later errors / debt|All empty|
|Actual restored handlers|`[2,15]`|

`FACTUAL-VERIFICATION.json` records the arithmetic directly from the complete JSON objects. The coarse request-before clock was 17:49:30 UTC and request-after was 17:49:36 UTC. They do not identify how much delay occurred inside approval, dispatch, scheduling or orchestration. I do not attribute the miss to an unobserved component. Nor does the saved preflight establish the host's present load.

The two true initial flags `direct_child_reaped` and `direct_group_empty` are default values before creation. They do not mean a child was actually waited for or a group was physically observed. The never-launched conclusion rests on the complete source/control-flow path, false helper-entry flag, no child identity/exit or launch record, empty streams, complete tool completion, and absence of contradictory output.

The wrapper installs and restores its own signal handlers and imports the fixed core before the first prerequisites call. Reading the complete core confirms its module-level code defines helpers/classes and constants; it does not launch the guest at import. In the reached branch, actual child creation occurs only after `helper_entered` is set and the call to `core.supervise`. The guard stopped before that point. No process inspection, probe or signal was needed or performed to reach this conclusion.

This evidence is not a native unknown-reap result, a test pass, a resource qualification or platform acceptance. It is a complete stopped prelaunch attempt.

## 3. Why the current mechanism cannot recover it

I read complete `5598/root_capture.py`, `5598/qualify_recovery.py`, `5504/candidate/capture_core.py` and `5598/qual_guest.py`, plus the full command plan, receipt specification, source adoption, current equivalence map and both original complete source reviews. `SOURCE-REFERENCES.json` gives independently derived AST source spans and segment hashes.

The blocking relationships are concrete:

1. `capture_path` at lines 136–141 gives a renewal a different quiet/load directory only. Even with `--renew-preflight`, run still means the original `captures/<selection>/run`.
2. `claim_capture` at lines 144–149 uses exclusive directory creation. A failed collision leaves `main.base` unassigned, so finalization cannot append to an old capture. Preserving that behavior is necessary.
3. `renewal_safety` at lines 181–191 rejects an existing selection run before renewed quiet or load. It also refuses resource admission/work/owner states. The special run branch assumes main has just exclusively acquired the one original run directory; it is not a retry exception.
4. `renewal_admission` at lines 194–208 requires successful, actually completed and expired original preflight. That alone cannot override the earlier-run prohibition.
5. `prerequisites` at lines 211–217 requires ordered observations, quiet age in `[0,180)`, load age in `[0,20)`, with original tool/stream/source identity checks supplied by `preflight_observation`. The observed 20.504471 seconds violates this rule. No source defect or invalid threshold was established.
6. `qualify_recovery.main` at lines 279–382 constructs its own original run and target directory. Changing only the outer capture path would leave the qualifier writing into the wrong evidence location. Its actual unknown-reap injection happens after a genuine controlled guest launch; the current refusal reached none of that code.
7. `qualification_admission` at lines 659–674 requires every required case and its actual terminal/result/tool at its fixed path with the stated binding. A new output directory or raw result cannot satisfy this gate without a reviewed change that truthfully records its origin.

The original 5477 renewal maker handback was read whole as historical provenance. It expressly describes one expired-successful-preflight renewal before work, no failed/refused/unknown/unfinished retry, and retention of the single original run path. The current complete source reviews 5601 and 5602 repeat those limits. They were original frozen reviews, not current sibling consultation, and their now-historical statements that receipts or runtime captures did not yet exist were not treated as current facts.

The existing documents and implementation agree. This is not a mismatch to cure under an already specified recovery contract. It needs an explicitly bounded new recovery permission and then a source mechanism that implements it.

## 4. Authority determination

The handoff's exact SHA256 remains `7a44a2fe1ff223a069ff71f40a067742cd9a39f5c7b8b32a9d013355699a0d15`. Its relevant refusal, cost, ceremony and host provisions were freshly read, recovering clipped output through smaller ranges. The operative constraint is explicit: a refusal stops the affected step; another actor, command, path or destination cannot route around it. The complete current goal also preserves reserved decisions and holds. CONTINUE is continuation inside those boundaries.

The dated authority read is:

- R64, `exchange/RULINGS_2026-09-24.md:78`: instrument changes require independent bypass scrutiny, a change register, revert path and digest, while reserved files/authority remain reserved.
- R89 in that same file, lines 989–1035: the lighter process retains an ordinary non-builder review and an additional bypass review for instruments. Maker and checker remain separate.
- R123, `exchange/RULINGS_2026-09-30.md:15`: re-binding a lawfully changed source contract is an instrument change, with ordinary review and a second reviewer answering the unreviewed-bytes/weakening question, the refusal recorded first, per-file digests, register, revert and digest. Its own reading says a fresh guard refusal must be reported and not routed around.
- R124 immediately afterward preserves the earlier holds while allowing independent new work. It does not convert a stopped invocation into a new one by naming it differently.

R64/R89/R123 are the applicable review road for a new implementation; they are not evidence that this valid freshness refusal has already received retry authority. The current 5598 root source-adoption receipt authorizes the exact frozen source, whose no-retry behavior is deliberate. It contains no recovery exception.

The founder's separate accepted CI policy allows one subscription-only retry per unchanged PR head after complete diagnostics prove zero model work and failure before judgment, excluding ambiguous telemetry, judged refusals, size refusal and known caps. I read its R305 local candidate record only as context and retain the direct user response as the authority supplied in this conversation. I do not claim that candidate file is current landed authority. Its scope is CI review, not this native qualifier. Zero child work is a useful analogous distinction, not a transfer of its grant.

The cost discipline favors a coherent reusable mechanism over repeated ad hoc approval, but does not authorize it. The founder's expressly bounded source-review replacement grant for 5520/5521 also does not authorize this different native action. None of the prior publication, records, attribution or specialist-planning decisions applies.

There is therefore a concrete missing permission: an express exception allowing a qualified replacement of a proved prelaunch-expiry refusal. The new proposal asks for that decision while retaining all other stops. It does not ask to weaken the 20-second limit, disregard a refusal, change executor or retry an actual failed test.

## 5. Best and second-best courses

| Decision point | First: bounded standing policy | Second: one exact exception |
|---|---|---|
|Scope|Only the eight named local fictional qualifier selectors, already independently authorized for their original work|Only the original pinned 5598 unknown-reap refusal|
|Allowance|One replacement per immutable canonical basis and selector; all source/path descendants share it|One replacement for this exact refusal for its lifetime|
|Eligibility|Complete actual evidence, independently classified; future typed guard evidence needed|Exact retained 21-member packet plus independent factual review|
|Autonomy benefit|Avoids a founder decision for another qualifying expiry within the explicitly granted scope|Closes this fork; a later qualifying expiry still needs founder attention|
|Additional burden|General eligibility and origin accounting need a stronger negative-case suite and audit|Smaller classification surface; still needs coherent disjoint capture and evidence admission|
|Common restraint|Manual completed-actual reads; separately selected quiet/load/run; unchanged thresholds, source/custody safeguards; no second replacement|Same|
|If the replacement also expires|Stop, preserve it and the consumed allowance; no further renewal or alternate route|Same|

The standing policy does not cover all future native work. Core modes, observers, resource controls, product tests, optional cleanup-escape, paid/model work and other actors/routes are excluded. A genuinely new canonical source basis must have its separate authorized substantive qualification purpose, registered and independently justified before its first attempt. A re-cut made to overcome this refusal inherits the old allowance. Ambiguity means no new allowance, not a convenient reset.

This explicit distinction matters: keying only on a new file hash would silently provide unlimited retries. Keying on the original logical obligation and preserving every descendant makes the permission bounded. The founder's standing choice would authorize the principle; source reviewers must verify that the implementation actually enforces it.

The one-time option's appeal is real. It is simpler to explain and mechanically tie to this evidence, and it is sufficient now. I prefer standing only because of the founder's stated long-term operating goal and because both routes already need an immutable attempt identity, path-consistent qualification and exact source adoption. It is not chosen because it is easier to implement.

## 6. The required successor mechanism

The exact proposed implementation contract is included in `FOUNDER-PROPOSAL.md`; its important integration consequences are:

- Change only successor capture/qualifier routing, eligibility and evidence-origin admission plus their bindings, plans, schemas and focused qualification. Keep originals unchanged. Preserve actual resolver/core/guest/fault and control-custody behavior, including permanent retirement after uncertain or consumed waits and the original error.
- Consume the opportunity at a single exclusive durable claim before fresh quiet. A duplicate, partial claim or crash cannot be erased or converted into another opportunity. Each quiet/load/run stage is also exclusive. No replacement preflight-renewal lane is admitted.
- Add an exact fixed attempt literal and consistent internally derived paths through wrapper, qualifier, target, tool/result writers and admission. No arbitrary path, generation, argv or “latest” selector.
- Check no-launch/no-resource/no-custody facts from complete positive evidence, not merely a missing LAUNCH file or false flag. The existing combined error string is insufficient for future cases. Future typed observational records must establish expiry, valid ordering and valid clocks at the exact prelaunch guard. Preserve the unchanged limits and final launch check.
- Keep root's actual full read before every next selection. Preparing request syntax earlier can reduce avoidable delay; joining the preflight and run into one automatic command would remove the required judgment and is not proposed.
- Keep historical original B/A/path/actual identities on every other completed case. A successor cannot treat them as newly executed under its own B. Any reuse needs explicit source/custody equivalence and independent per-origin acceptance. Changed path/admission logic needs new focused evidence. All eight required cases and two core obligations remain. No new receipt exists yet.
- Require source ordinary/bypass judgments, implementation qualification, register/revert/digest, origin/authority review and exact new source adoption before native use. The founder's policy decision does not replace any of those.

Source re-binding is unavoidable if the mechanism changes. Simply editing an adoption hash or writing a permissive receipt would not make it valid. Conversely, rerunning unchanged successful cases merely to obtain new labels is not the default plan: inspect and independently justify their exact reusable scope, with truthful origins and no invented observations.

Neither path promises success inside 20 seconds. Another expiry or any new refusal stops the replacement. This is especially important if orchestration latency proves systematic: the next task would be a separate investigation of that cause, not a second attempt or a wider threshold.

## 7. Verification coverage and limits

Fresh full semantic reads were the brief, current goal, supplied door/START_HERE/adapter, refusal note, original selection and actual records, complete root/qualifier/core/guest source, command/receipt plans, root adoption, equivalence, original renewal handback and both complete frozen source reviews. Dated authority was read in the precise sections above. The constitution Card/E2 span was read; the remaining constitution was not re-audited. The Vision was opaque hashing only.

I independently verified all 17 current local BINDING-MANIFEST members. The complete manifest JSON was parsed and its 330 external input entries counted, but I did not freshly revalidate all 330 external inputs or re-review all product/SQL source. No claim rests on such a fresh comprehensive validation. The source reviews' larger prior verification remains attributed historical evidence, not my current work.

The marker-exclusive Card span is 3,212 bytes and hashes to `e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a`. Vision is 24,786 bytes with SHA256 `512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21`. The brief pin matches `d49c2ca77602e3dbfda119503d4e2778311b771797cd888d1b66828bdcb015ff`.

`READ-PROVENANCE.json` distinguishes 46 input records by complete read, selected-range read, metadata or opaque identity. `INPUT-IDENTITIES.json` pins those records, the 17 local binding members and 21 original case records. `SOURCE-REFERENCES.json` derives function/class spans without importing or executing the target. The factual artifact is file/JSON/arithmetic evidence only, not a test result or acceptance.

Two display issues were recovered: overbroad file inventory and aggregate output clipped; bounded exact reads supplied the relevant full source and records. A search named a nonexistent top-level `RULINGS_2026-10-16.md`; the actual local candidate was then located and explicitly treated as a candidate. This was a missing-file read, not a security or execution refusal. No automatic approval rejection occurred in this investigation. No failed target invocation was attempted.

I did not read protected inputs, hidden cases, prompts text, vault content, credentials or current sibling work. I did not import/evaluate/compile/run a target, helper, scanner or test; inspect/probe/signal any process; access SQL/DB/Docker/provider/network/browser; change a host/account/billing route; publish, commit, push or merge. All writes are inert artifacts under 5621. Original 5598/5616 evidence was preserved.

## 8. Timing and explicit handback

Fresh start: 2026-10-20 18:00:31 UTC. Allocation: 35 minutes. Deadline: 18:35:31 UTC. Required handback: no later than 18:30:31 UTC. `TIMING.json` records actual completion and verifies that boundary.

Root's next action is independent factual/authority review of this exact report and proposal, followed by its own adjudication. If supported, root can present the concrete first and second recommendations to the founder. Until a grant and all applicable prerequisites exist, unknown-reap remains STOP. Continue independent authorized platform work.

**No replacement, renewal, source change, receipt, adoption or execution is armed. Investigator STOP at handback.**

Root update received before final freeze: root reports that 5616 now preserves seven completed distinct cases, while unknown-reap remains stopped and no all-eight receipt exists. I did not inspect those seven complete actuals or consult their current independent reviewer. This attributed update neither supplies their independent acceptance nor changes the proposed permission. In the present 5598 packet, only the one unknown-reap prelaunch refusal is established as eligible by this investigation; the standing recommendation concerns future legitimately required qualification as well as this current case.
