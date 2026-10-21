# 5914 final independent bypass review — frozen 5904

**One supported P2 finding:** the dedicated allocator test module imports a
TestCase fixture as a visible module-global class. Standard unittest module
discovery would include its 48 original tests alongside the 20 intended new
tests, predicting 68 cases and duplicate native fixture work. Root 5911 reached
the same finding independently. No additional allocator P0/P1 or production
allocator defect was established in this bounded static review. This is not
operational acceptance; every target test and actual discovery remains UNRUN.

F1's exact source location is
`5904/candidate/packages/spine/tests/test_command_admission_allocation.py:17`.
Helpers are bound at lines 44–53, leaving the imported `Fixture` class visible.
The actual selected 5835 fixture contains 48 test methods. The standard loader
examines all module-global TestCase subclasses without a defining-module
filter; the repository shard runner invokes unittest with module names.
The predicted extra work is therefore source-supported, conditional on actual
imports/setup succeeding. AST count of 20 newly defined methods alone cannot
describe that module's qualification workload. Preserve every original test
in its original selected module; import the fixture module instead or remove
only the temporary class alias after helper binding. Qualified actual
discovery remains required later. The location in the immutable PRIMARY was
one line early and is corrected in LOCATION-PRECISION.md.

The reviewed allocator uses canonical bounded decimal serials and injective
122-bit packing into UUID version 8/variant 10, disjoint from the fully checked
legacy version-4 family within an installation. Migration requires actual
applied current G, no pending intention and header zero, and validates the
complete legacy history. Serial zero preserves exact original G. Planning does
not reserve or mutate. Actual W1, HAG1 marker, extension/root and frontier CAS
share one existing owned K transaction; staged whole state is validated before
COMMIT, with real committed observation and remaining-budget completion after.
Latest exact-I replay uses the original plan without another increment; stale
plans, superseded replay and old capture on active allocation refuse.

The review traced actual owner transaction/operation lifetimes, original full
history/root/frontier/tip joins, exact table/marker agreement and object/schema
guards, old-reader refusal, rollback versus lost-ACK semantics and source-level
fixture causality. Whole K history is still required. Compaction/checkpoint,
new installation caller, actual P/R readiness/drain and selected-restore
lineage are unfinished and explicitly excluded from acceptance. Existing
installation code still uses UUID4/old capture. Test readback DATA is not an
actual P/R or READY witness. Native PRAGMA/DDL/commit/crash behavior and all
prospective test outcomes remain unqualified.

Exact reviewed source: SOURCE-FREEZE.json is 5,013 bytes, SHA256
`b417180c5ad24982fa04cbaaa706c7821bee54c34fc8690ed9c0d4c692fe0024`;
K afterimage 55,346 bytes, SHA256
`b7dc7ca8720256a24940a3ec2e2f52d50ad4d19653002bae1d5cf13c1caf2c19`;
test afterimage 22,661 bytes, SHA256
`a7f744bcaaec05ca2e6d785e141b357352f787e618fc0b3036ad6e55c01598eb`.
All 18 frozen members, 28 selected leaves, symbolic SQL and separate schema
reference verify. Independent nonexecuting AST comparison records five changed
existing K methods and 50 unchanged bodies; canonical/record/W5 bodies remain
unchanged. Both forward and reverse patches independently reconstruct both
files exactly. Twenty own definitions and the 48 imported fixture methods were
counted without importing or running target code. Identity/structure checks
are not behavior or approval.

I did not build 5904. Prior P/protective-storage/catalog authorship, including
5901/5909 and dependencies, is disclosed; those components are not recertified
here. I read the frozen allocator/test source, its interfaces/report/limits,
mechanical contracts and actual preimage/owner/fixture/caller dependencies.
No moving source, 5912 correction or its reviews were assessed. Root's later
report that another reviewed correction exists does not close F1 on 5904's
unchanged bytes.

Actual start: 2026-10-21 22:50:33 UTC. My PRIMARY froze at 22:57:24 UTC, before
any counterpart opinion was read: 8,079 bytes, SHA256
`d4bca949a04d8a289d6a3201f501c60d1f77cc58705df7206253046a1291154b`.
Only then did I read root 5911's 5,340-byte PRIMARY, SHA256
`58e0f19c7056d04f5836733ce1b5ae67af768d50800dd8f2a76a747d63dea94e`,
which had independently frozen at 22:39:31.465337 UTC. COMPARISON.md preserves
that order and agreement. Both primaries remain unchanged.

T2 off-cliff STATIC, own 5914 evidence only. Original mandatory
23:15:01.439165 UTC and hard 23:20:01.439165 UTC never reset. Completion clock
and complete self-excluding INDEX are recorded separately. No target/helper
import or execution, compile, tests, SQL/DB/native/process/network/host/Git,
public/adoption/authority acts or child agents occurred. 5832 STOP, unanswered
5876 and categorical READY restrictions remain unchanged. REPORT equals FINAL.
Explicit STOP follows packaging; no automatic continuation.
