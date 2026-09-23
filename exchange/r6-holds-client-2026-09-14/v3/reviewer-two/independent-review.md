# Independent review two — Holds v3 preparation ownership

2026-09-15. T0/off-cliff, report/test copies only. I made none of this candidate. **The exact v3 preparation-ownership cure passes this bounded technical recheck.** The reproduced v2 cancellation defect is cured; no new material runtime defect was established in the examined change. This is not whole-console qualification, a formal oracle/door review, approval of reserved wording, enactment or landing authority.

## Frozen subject

| Artifact | SHA-256 |
| --- | --- |
| README | `e7b9b8a0342ebf760c075cec2be0a55f55dd29282a988781ab4aba4875cfa492` |
| source-manifest.json | `621120b65227df8a10b6b5bb273d086753f6169671e318031c32f2d774823d7f` |
| three-target ownership-only.patch | `80c29792e3dbe0653de382b8f31ef9691c233fd3df064c691f1d9f13a8f553a6` |
| cumulative 50-target candidate.patch | `4faffd83229e77518ed843c3df4685f3035cf25f7c96ae5dd43ae4cd8b26e092` |
| Holds.tsx | `7d353a74b756226545df90da54159aa9e0b9a9ddec0d4c1704877ca92837fe2b` |
| PROVENANCE-CORRECTION.md | `c5fa846c5fb13059aab7b53d5927e381ee28fc7671b33377163cd62aae6eef0f` |

The one runtime change is Holds.tsx. Two added files contain tests. All other 47 submitted sources are byte-identical v2 dependencies. I read the narrow source diff before relying on maker explanations, independently reconstructed both patches with zero fuzz and checked all resulting hashes. Candidate, predecessor and actual-original presence/absence bindings were checked before and after execution. These are finite manifest-listed files, not a repository scan.

The controlling v2 refusal remains unchanged at `../../v2/reviewer-two/independent-review.md`, hash `8891b2ecde92cdb7bf9ee152038572c01d996fc93ca89bbcbe1bece4c3d7e7a4`. Its independently observed two failures and one valid-old-response control remain evidence for v2; this successor report does not change that verdict. The v1 temporal refusal and its v2 cure likewise retain their separate histories.

## What was cured, and what stayed intact

In v2, shared ReviewConfirm ignored a cancelled preparation's eventual return, but Holds.prepare had already written its parent recovery requirement. A late old 409 or malformed 200 could therefore disable a newer valid review. Identity/current-card checks could not distinguish two preparation attempts within the same visit.

V3 gives each private HoldEditor preparation an ownership serial. New opening, Cancel, revision/ready changes and unmount invalidate the old serial. The revision includes exact actor, action, target, reason and reviewed data. The serial, rather than equality with an earlier revision, prevents A→B→A from restoring old ownership. Parent preparation tests the captured predicate before dispatch, after response headers and after body decoding, before recovery writes. Thus both header-delayed and body-delayed cancelled responses are fenced.

Back to edit after a valid prepared snapshot does not have an outstanding preparation body to cancel. A subsequent opening advances the serial; my Back/edit/reopen test also leaves an older cancelled body outstanding and confirms that it cannot affect the newest valid review. Read removal destroys the editor owner, and recreating the same target gets a distinct owner; an old response cannot revive its earlier draft or recovery state.

A current-visit 401 is deliberately processed before the preparation-ownership check. Cancelling a read is not authorization to ignore loss of session authority. The existing current-origin guard still excludes old identity/generation/card callbacks. All three acts were independently tested with a cancelled preparation returning 401 while a newer final was pending: authority revoked without decoding the private response body; context stayed redacted when the final later returned. An old-generation 401 did not revoke the newly admitted same actor or disturb its draft/focus.

No shared ReviewConfirm, parser, session helper, final protocol or API changed. I also compared the Holds prefix preceding HoldEditor and its complete suffix beginning at confirm: both are byte-identical to v2. The final attempt owns its retained result independently of the editor's preparation token. My delayed-success test confirms that unmounting the editor invalidates old preparation effects while allowing the actual newer final to settle into its retained receipt, without stealing outside focus. Existing UNKNOWN and duplicate protections are not relaxed.

Relevant frozen inherited bindings: holdsReview `a8c36f922ab3ae86ee6ee4982d9ca89a823c13fca117d0285b9a399b51999e4a`; ReviewConfirm `ea36ea82e30dc681d9ece82eee894f2640a28f2b00cdce1d7a0ee96ed5e272e1`; consoleSession `e114ca4e6ae66f7605f91cfaa09f310bad49387981454226942f46e903460f77`; actionResponse `f248f5ded7020663985728f51b8c0beda14b54635df64c200a9049f9a0a5653d`; ConsoleShell `fc0f9978e52408774eea5a80676a16fec7ef7f0cdb7312ee005f559771fc390c`; CampusSends `58bcf70341e5a50ee54babe59122afc981c8f811c86de1710ddf1a213c818ae0`; shared CSS `f04a743e14ab2163ba16b7ee4e34e73fafbb64295b789cd11908c0b08f6dffe0`.

## Own execution and preserved negative evidence

Existing Node 22.23.2 and installed Vitest/jsdom/TypeScript only; finite owned source copies, no services or network. The runner used `--configLoader runner`. Exact commands/configuration, captures and scripts are retained here and bound by verification.json.

| Evidence actually executed by this reviewer | Result |
| --- | --- |
| Exact previously reproduced body-delay cancellation probe; copied byte-for-byte from my v2 adaptation | 3 passed on v3; original v2 capture remains 2 failed / 1 passed |
| Four unchanged prior independent projection/recovery probes | 4 passed |
| Maker's new ownership tests, independently executed | 17 passed |
| Unchanged maintained HoldsRecovery tests | 20 passed |
| Newly authored independent ownership-boundary tests | 8 passed |
| Strict finite TypeScript including all these source/probe copies | exit 0, no diagnostics |

The first four rows are one 44-pass run (`initial-selected-tests.txt`); the eight new probes are a separate pass (`own-boundaries-tests.txt`). I did not adopt the maker's 138 total or repeat the untouched whole composition. The preserved copied three-case probe logs React act warnings after its immediate successful-final request assertion; the independently authored late-success case awaits the response settlement and explicitly checks retained receipt and focus.

The eight new cases cover: body-delayed draft A→B→A without cancellation; Cancel then Back/edit/reopen; same-origin read removal/recreation; current cancelled-preparation 401 during pending final for each of the three acts; old-generation 401; and delayed final success after editor removal. They test the ownership lifetime and its separation from session revocation/final reconciliation, not just the maker's function shape. All strict result/projection and legitimate explicit-read recovery controls selected from v2 remain passing.

## Provenance correction and copy classification

I found an evidence-description mismatch: the frozen manifest's `original_sha256` identifies the strengthened body-delay probe (`75e76a00518ec67e258e864b0e9e5f05bc854eecd1c9d08d3f3f5d012384e735`), whereas the maker's preserved and executed source was the earlier header-delay variant (`af857012c38e298315efcc8b5ffde5b98e464c667e0679de8689a01eb365a31f`). They are not byte-identical versions of one frozen input. The appended PROVENANCE-CORRECTION explicitly distinguishes these revisions and qualifies the README/manifest claims without rewriting frozen evidence. I read and hash-verified that correction; this resolves the provenance finding. My current three-case execution uses my unchanged body-delay adaptation `2214df229dfee30ffb8538a3c325f39e740ba741894a0daafc511313210edee6`, which was independently red on v2.

There is no new product copy in v3. The exact v2 temporal/projection and read-recovery labels keep their previous routine D10 classification. The selected D10 delegation is not by itself enacted guard/catalog authority, and the four consequential approval paragraphs remain reserved and unratified. The token implementation grants no new safety or policy authority; no founder authorship is asserted.

## Unchanged acceptance limits

This report qualifies the exact ownership cure with the stated dependencies. Actual browser/API/PG evidence belongs to the root's separate integration record, not this review. The previously scoped custom-parent 401 focus limitation still depends on the qualified actual Shell fallback; no general arbitrary-parent cure is claimed. Broader session-control focus and suppression-attribution findings are not addressed by this delta.

Parent-lifetime retention is not navigation/remount durability or a reconciliation endpoint. Historical outer-review proof, R3 handoff, complete terminal I1/I5 enforcement, remaining legacy consumers, assistive-technology and whole-platform acceptance, reserved wording/enactment and formal gates remain owed. Cancellation here invalidates preparation-side UI effects; it does not cancel server work or final requests. No product, canon, Git, parked package, protected source/scanner, provider, actual service, oracle, door or landing was advanced.

For only the frozen v3 preparation-ownership technical cure, with these explicit dependencies and limits: SAFE TO LAND
