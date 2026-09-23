# Report-origin v2 — independent review two

**BOUNDED APPROVE of the observed report-ancestry cure.** My exact original A→B→C disclosure probe now passes: shredding intermediate B keeps both the retained claim and prompt hash withheld after the source moves to C. I found no new material defect in that bounded mechanism. **Complete migration installation under the supplied narrow owner remains FAILED/unqualified**, and full current-access authorization remains owed. This is not a landing, RDS/current-migration or complete protected-recovery approval.

I authored none of the candidate and read no other current v2 review. I inspected the full README, SQL, two-source successor patch, new tests, runner and recorded migration-role failure. The original report and probe remain unchanged. All writing is within this reviewer directory; no product/canon/Git, protected, parked or provider action occurred.

## Exact subject and static checks

| Artifact | SHA-256 |
|---|---|
| Source manifest | `49fa010fec4dd986d902fece90dc98b458c0325f2f18738da55ff93d48592d58` |
| Candidate0131 SQL | `20406a23b240de40b1fddc7cc6738f7405e62391ce2c666b0ed4cd8970f14b5e` |
| V2-only two-source patch | `4dffa4815ac472e1895a512f9545cc1fc393ec41710a5a4e4b6dc04a942b5056` |
| Own four-source patch | `387c891479b79af5e98d0995020aa7e2a9eaf38241dcedf344733c8c6070dbb2` |
| New test_report_visits.py | `d431beb64b49dd91b45db1167e0048803142e14362d51f52040ffeaa6183c716` |

`verify.py` checked all4 submitted sources, all60 parent bindings and37 preserved evidence hashes. Both patches reverse to the exact recorded originals/predecessor and forward to exact candidates with zero fuzz/offset. All59 Python sources in those finite sets compile. The inherited origin and console test sources are byte-identical. The original multihop probe file remains `8ede51eb3bdd665fce27695010612a637a9884b38f39356e72c66da40474ae4b`; my original report remains `017cbc4e4d224a3c21db87567f95d02a22520e360381f0cb44515460be162bfa`.

## Why the original disclosure is closed

The INSERT-bound origin still identifies the actual birth card. The new immutable `(tenant_id, report_id, card_id)` set records actual later card changes in their transaction. The read predicate requires birth/current membership and examines every retained visit, rather than forgetting intermediate B when current card becomes C. It withholds claim and prompt hash together for a missing or shredded visited card. This adds opaque relationships, not narrative, actor, clock or claimed movement order.

The edge guard requires a current report/card join in the same tenant. Ordinary INSERT/UPDATE producers record visits through ALWAYS INVOKER triggers; origin/identity immutability and the global reservation still prevent rebirth under a reused UUID. Rollback removes tentative visits. Legacy NULL origins remain unknown despite later observations. Arbitrary text copied under new report identities is outside this UUID mechanism; the view is not a complete authorization service.

## Actual independent PostgreSQL probes

`pg01`: **5 methods,4 passes,0 assertion failures,1 reviewer fixture error**,15.500 seconds in unittest. The four passing methods establish:

- **Exact original A→B→C case, unchanged:** actual `shred_envelope(B)` withholds the copy; after movement to C, claim and prompt hash both remain NULL and birth A stays correct.
- **UPSERT and tenant reuse:** `INSERT ... ON CONFLICT(report_id) DO UPDATE SET card_id=...` preserves birth A and records B; subsequent move C keeps all three edges. Shredding B withholds both fields. After permitted raw report deletion, a fresh INSERT of the same UUID under another actual fictional tenant returns generic23505 “Report identity is unavailable”, without a detail disclosing the owner. Edges survive and the copy stays withheld.
- **Rollback:** a multirow move containing a foreign-card target fails without durable changes to either source's ancestry. A separate transaction that actually moves a report and inserts an AI copy is then deliberately aborted; both the tentative visit and copy disappear. Shredding the unvisited candidate card afterward does not incorrectly hide the surviving legitimate claim or hash. No row-order claim is made for the failed multirow statement.
- **Privileges and migration precondition:** effective app table privileges are exactly INSERT on both metadata tables in this frozen composition; SELECT/UPDATE/DELETE/TRUNCATE/REFERENCES/TRIGGER are false. No temporary seed policy remains. The exact migration precondition succeeds for the current source owner, then refuses with its generic42501 when a restrictive source SELECT policy is present. Removing that fictional test policy restores the initial condition; FORCE/ENABLE remain true.

The first missing-card probe attempted to delete a visited birth card after moving the report. The existing card-hold constraint rejected the deletion with23503 “Card hold validation requires its readable parent”. That is an unsupported fixture expectation, not an ancestry-candidate defect; I did not disable the guard. `probes.py` and its error remain intact.

`pg02`: **1 corrected control passed**,15.755 seconds in unittest. A separately named/versioned probe explicitly expects that existing refusal and verifies rollback preserves the card, both ancestry edges, and the prior claim/hash. The missing-visited-card branch is therefore **source-reviewed, not runtime exercised here**. These are two recorded runs, not a claimed single5/5 run. The second run did not repeat the four passing methods.

Both runs used Python3.12.14 and pinned existing PG18 `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, exclusive worker4317/loopback9818,1GiB/2CPU/256PIDs and no pull. Each recorded269 unchanged inputs; candidate-over-historical-alias precedence was explicitly asserted. The migration input list is historical128 plus isolated0131 and two separately identified seed fixtures—131 SQL inputs, not131 gapless migrations. Label-checked volume/container removal and final absence passed. No runtime remains.

## Migration and authority limits

The changed precondition tests source ownership, ENABLE/FORCE, exclusion of the app from the applying role, and absence of restrictive source policies. Under source-table ACCESS EXCLUSIVE locks, temporary owner-only SELECT policies permit complete seeding; a temporary owner-only INSERT policy permits reservation seeding, and all three are dropped in the same transaction. Origins/visits are not guessed from legacy rows. App metadata rights and the existing definer-view owner's limited column reads do not establish human record access.

I inspected the final complete narrow-owner migration probe and frozen result, rather than rerunning it. Its actual NOSUPERUSER/NOBYPASSRLS owner has source-table ownership and the described schema/tenant REFERENCES grants, but fails42501 **“must be owner of table tenants”** in the preexisting RI hardener while creating the new FK. The capture shows full rollback: no origin column, metadata tables or temporary policies remain; FORCE/ENABLE and the event trigger are unchanged, and app reads stay tenant scoped. View ownership is another prerequisite that execution did not reach. No broader privilege, disabled guard or RDS capability is inferred. This applicable install refusal is not overridden by the ancestry passes.

The effective ACL check qualifies the frozen role/default-ACL composition, not arbitrary future PUBLIC or inherited-role grants. Deployment-scale performance, all movement writers, final authorization after waits, officer/zone/purpose rights, retention/DEK immutability, actual merges, complete HTTP recovery, current migration/P0 composition and the full oracle remain unqualified.

## Copy and evidence

New exact diagnostic **“Report ancestry requires its current report card”** is routine factual internal validation under the selected D10 boundary. Its predicate rejects an edge without the actual tenant/report/current-card relation; it echoes no supplied IDs, hidden membership or content, and grants no access. The generic migration diagnostic remains a precondition refusal, not proof that an accepted role can finish installation. These classifications enact neither D10 nor reserved guard authority and attribute no new text to the founder.

| Evidence | SHA-256 |
|---|---|
| Original independent successor probes | `bb20c8ff5b5b5867b9b60d6d4c815b73d6ccc857ba38a18c2a8452555dd59b26` |
| Versioned deletion control | `ae9ef3a6f1e9c7bccccd3311c6f99bc9c31adf4380b560cd4c310e420a800492` |
| Source verification | `a008f69dd7ecbda0f71b4ffc826ba6723aef315ada533bd961d1f02ee95d0118` |
| pg01 test log | `acc668d7738ce1623df8af39060b31fac8b7bc5381b678ef75e0b3f44c79e198` |
| pg01 summary | `dd7838dae48dd406d06a9254c2d304c94213862478016b9af3dba9980268ecfb` |
| pg02 test log | `6097761d6a78f91e92ca8c51f23f56698736efc1445208a98a50876e30d020ed` |
| pg02 summary | `7d7c91a0bc70ffabf780cd5a7a5780ec7485d80cdece9461d291f392b5f50f9c` |

BOUNDED ANCESTRY APPROVAL — installation/access/landing remain unqualified
