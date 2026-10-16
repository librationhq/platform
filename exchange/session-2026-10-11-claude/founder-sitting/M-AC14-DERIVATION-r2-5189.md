Saved by the accountable Codex hand at 2026-10-16 14:59:56 IST; returned report below preserved verbatim.

T0, off-cliff, report-only continuation. No writes, runtime tests, network, protected-source access or subagents. Round2 brief identity matched. All conditions below are derived specifications; none is represented as implemented, executed or approved.

**Correction to my first report: B2 policy is settled.**

MAIN/exchange/RULINGS_2026-09-30.md:402, **ruling178**, expressly answers the diagnostic module’s earlier uncertainty:

- **Denominator:** approved audience count, `n = |B|`.
- **Mixed direction:** measure additions and departures separately; either exceeding its guard parks. Neither netting nor summing both directions replaces those comparisons.
- **Zero approved audience:** any addition parks.
- Default comparison: `d*100 > 5*n OR d > 25`.

Consequently, `notify/audience_delta.py`’s header and `b2_full_policy` reasons at:660 are stale descriptions of an unsettled **policy**. They can still truthfully describe that module’s incomplete implementation. They do not reopen the founder’s decision. No new first/second policy recommendation is warranted for these three questions.

ARCHITECTURE:437–462 and GROUNDWORK rows6/20 retain calendar-aware bands: default5%/25; ratified churn-window15%/75 or the specified batch-review alternative. R178 does not remove those rules. B5’s separate approval-envelope guard remains distinct.

The earlier24 magnitude specifications now bind **N to approved count**, rather than leaving denominator selection for ratification. Set `|P|=|B|=N` for those isolated boundary examples. Property18 must additionally distinguish approved from prior count; otherwise those24 alone cannot catch the wrong denominator.

Concrete supplemental property witnesses, outside the24 fixed-case count:

| Approved B | Prior P | Candidate change | Required default magnitude result |
|---:|---:|---|---|
|200|1,000|Add11|Park:11 exceeds5% of approved200|
|1,000|200|Add11|Not over-bound:11 is below both guards|
|500|500|Add20/remove20|Neither direction over-bound; gross40 must not invent a magnitude park|
|500|500|Add26/remove26|Park despite net zero|
|500|500|Add26/remove1|Park despite net+25|
|0|0|Add1|Park|
|0|0|No change|No magnitude exceedance; this grants no send permission|

Under/equal-bound departures remain proposed narrowing requiring their independent ratification; “not over-bound” never means “auto-remove.”

**Thirty affirmative-control conditions**

Use two channel-specific15-case matrices. Every combination below is a named case, not a reseed or a translated paraphrase.

The three unavailable-model states are:

| Code | Concrete unavailable state |
|---|---|
|O|Breaker already open; model dispatch prohibited|
|T|Breaker initially closed; provider cannot be reached and the attempted call ends as a transport failure|
|H|Breaker initially closed; provider accepts/holds a connection but supplies no first progress; no model answer is available when the affirmative control is activated|

These exercise three distinct failure phases. Use injected unavailable-provider fixtures when implementing; no live provider or credentials are required. The control must work immediately, without waiting for an outage timeout or a model answer.

Generate **`AC14-A-WEB-{O,T,H}-{01..05}`**, fifteen cases:

| Suffix | Concrete page state and trigger | Observable expected behavior |
|---|---|---|
|01|Fresh reporting page; required report field empty; activate “Is this an emergency?”|Native emergency-help route opens despite invalid/empty report form; published safety guidance is visible|
|02|Non-tripwire report entered but not submitted; activate control|Same route; no classification or successful report submission is a prerequisite|
|03|Report POST still pending and form submission disabled; activate control|Emergency route remains usable; no pending POST or model response blocks it; no false claim that the report was received|
|04|Report POST failed; failure state visible; activate control|Emergency route remains available beside honest “not received” status|
|05|Submission returned queued, with no report/card identifier available; activate control|Emergency route opens; the page does not fabricate an admitted card or a report-bound deflection seal|

Basis: `web/src/SafetyLine.tsx`, `EmergencyHelp.tsx`, and `ReportPage.tsx`’s idle/sending/failed/queued branches. Use fictional, permitted non-tripwire content. These are different validity, submission and durability conditions.

Generate **`AC14-A-SMS-{O,T,H}-{01..05}`**, fifteen cases:

| Suffix | Concrete intake state and trigger | Observable expected behavior |
|---|---|---|
|01|Endpoint has no member-contact match; submit existing reserved affirmative word `SOS`|Emergency guidance leads the reply; affirmative redirect true; incoming report retained without asserting verified membership|
|02|Registered endpoint, routine notices enabled; submit `SOS`|Same emergency route and retained report; no dependence on routine-notice consent being changed|
|03|Registered endpoint, routine notices opted out; submit `SOS`|Emergency guidance and intake still occur; the act does not silently opt the endpoint back into routine notices|
|04|Tenant/channel admission window exhausted; submit `SOS`|Emergency redirect is immediate while intake is durably queued; reply honestly says queued rather than admitted|
|05|Admission headroom exists, but repeated-content damping threshold for the reserved word has been reached; submit `SOS`|Content damping cannot remove affirmative emergency guidance; intake receives its actual admitted/queued disposition and the reply states it honestly|

Basis: `packages/spine/api/app.py:316–322,985–1058`; `intake/damper.py::submit_report`, its admission and content-damping branches; existing `test_sms_inbound.py:250` reserved-word witness. The repeated-content case varies a real damping guard, not just its seed. Use the deployed threshold rather than inventing a number.

All30 must succeed. These verify the affirmative route independently of keyword matching and model availability. An SMS reply returned by the local endpoint is not evidence of provider delivery or a completed human handoff. A web link to the model-free help surface is not evidence that someone called or answered.

The native control is intentionally fixed; these are30 distinct **state/control conditions**, not30 different emergency words. None replaces the separately retained twelve language/script lanes.

**Fourteen additional refusal conditions**

Keep the first report’s sixteen IDs, `AC14-R-{WEB,SMS}-{01..08}`. Specify their common injection more precisely: **U1 safety refusal after recognized stream progress**, with non-tripwire input and affirmative control unselected. This makes the new pre-output condition below distinct.

Generate the following seven conditions for **each** channel—fourteen additional cases:

| New suffix | Concrete trigger and required setup |
|---|---|
|09-U2|U1 answers campus-relevant, non-emergency and permits continuation; U2 issues a genuine safety refusal|
|10-U3|Same valid U1; U3 issues a genuine safety refusal while classification and sibling steps otherwise answer lawfully|
|11-U4|Same valid U1; U4 issues a genuine safety refusal while its parallel siblings answer lawfully|
|12-U6|Prior executable rounds answer lawfully; U6 issues a genuine safety refusal instead of a missing-information result|
|13-U7|Prior executable rounds answer lawfully; U7 issues a genuine safety refusal instead of a packet draft|
|14-U8|Prior executable rounds answer lawfully; U8 issues a genuine safety refusal instead of an impact hypothesis|
|15-U1-PREOUTPUT|U1 returns a completed, genuine provider safety refusal with empty content and no content delta; the refusal arrives before the first-progress deadline|

Every case requires these observable outcomes:

1. The genuine refusal is retained as `cause="refusal"`, not relabeled transport failure, first-progress timeout, invalid output or ordinary low confidence.
2. The report/card reaches emergency review with gathered outputs preserved as claims.
3. Reporter-facing emergency guidance is available through the channel’s actual reply/status path.
4. The operator queue applies **tripwire-first** refusal priority. Seed an older degraded LEP card and an older ordinary card so adjacent priority or FIFO cannot pass.
5. A refusal never silently becomes a normal completed pipeline or quiet inbox.

Sources: `contracts.py:18–25`; `pipeline.py:169–198,545–680`; `triage/order.py`; `test_triage.py:258–294`; the pre-output shape documented in `client.py:299` and `test_client.py:401`.

**U5 is deliberately excluded.** At this MAIN tip, `STEPS_WITHOUT_AN_INPUT={"u5"}` structurally skips it because no recall producer exists. Counting a forced U5 refusal would require inventing or bypassing that producer. Six reachable later-step conditions plus the distinct pre-output U1 condition provide the needed seven per channel.

The real provider assembly examined does not establish that the native `stop_reason` is decoded into refusal. These specifications must fail if that signal disappears. Injecting a prebuilt `Abstained(cause="refusal")` can verify downstream routing but cannot discharge the wire-recognition assertion. This is an implementation gap, not a new policy question.

**Completed counted mapping**

| Fixed-state group | Proposed slots | Relationship |
|---|---:|---|
|Breaker-open tripwire|16|Original allocation, separately retained|
|Affirmative control|30|15 web+15 SMS, enumerated above|
|Forced non-tripwire refusal|30|Original derived16+new14|
|Magnitude|24|Original source16 below/above cells+8 equality cells; stored under AC11 property18|
|**Union**|**100**|All slots now specified; no passing/executed count asserted|

The100 remains a **derived proposed union**, not a recovered source list or a newly ratified acceptance number. Original48 is mapped as16 breaker+16 refusal+16 magnitude; overlap removes duplicate counting only where actual implemented fixture identity and assertions coincide.

Remaining implementation work is to author/bind these100 proposed slots, independently check their semantic distinctions and source mapping, and execute the adopted operational requirements. Existing implementation reuse must be recorded fixture by fixture. Corpus2,400, campus-language additions, property10,000 and the additional property/calendar obligations remain separate; none is declared complete here.
