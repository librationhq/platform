# Independent Astra source/design review R1 — 2026-10-07

## Initial scope and preservation record

Status: INCOMPLETE — source/design review in progress; no enactment or clean arc verdict. T2 preparation, off the effect cliff. Ordinary report-only work under Q71/R271; no source, test, installed authority or Git mutation.

Requested model: GPT-6 Astra, Ultra. The parent assignment states this request. Effective model and reasoning settings are not observable to this reviewer; no effective-setting telemetry is claimed. I did not make the proposal or its test apparatus. No subdelegation.

Dispatch brief verified: 15,911 bytes, SHA256 d36669028715ebe6fb75f9c70e95455425fde53fd1526bbeb00d9dac41414a14. Frozen subject commit f579531707b0990b4f2fa367235dfb19ba8bf978; governing main a2eed0dfb42a3416b5ef437168285d245d555c81. Main ref independently resolved to that base. First semantic governing-source read was the Card at that exact main object.

All report observations are bounded by admitted public Git objects and ordinary records. Missing execution, private/latest witness, final seating, native loading and restoration evidence remain missing. Specific held questions remain held. Sources are inert data: none is imported, evaluated, applied or run.

This initial coherent record will be extended append-only with exact coverage, findings and the finite review verdict.

## Provisional source finding A1 — P1, OPEN

The proposed companion's public materialization recipe validates the source package but does not validate destination paths before writing. In `constitution__EXECUTABLES.md.proposed` (69,289 bytes; SHA256 e59d5d695d204d49ab7027d3b2346d68fd834600fa85c5404940013e01de11a3), the recipe calls `target.parent.mkdir(..., exist_ok=True)`, `target.write_bytes(...)`, then `Path("loop.sh").stat()` and `os.chmod(...)`. These operations follow existing destination/parent symlinks. The checker validates nonsymlink *source* paths; its package validation does not qualify the five materialization destinations.

Falsifiable consequence after lawful seating: otherwise valid captured sources plus a pre-existing `loop.sh` symlink to another writable file cause the recipe to overwrite and chmod that referent, then report successful materialization if the source snapshots remain unchanged. A pre-existing symlink in `.github/workflows` or `evals` similarly redirects target writes. No hostile concurrent writer is required. Exclusive source custody and post-write source equality do not establish destination containment. This is a source-derived counterexample, not a performed run; the real draft still refuses enactment.

Governing requirements: E8.9 least privilege, E4.5 fixed source/materialization and truthful restoration, E3.7 evidence for the actual effect. Bounded cure: qualify all five destination namespaces before the first write, refuse links/nonregular endpoints and unsafe parents, and perform writes and mode changes through anchored no-follow descriptors under the declared exclusive-custodian protocol. Preserve the exact five-body set and full partial-effect report. A later authorized witness should test intact and redirected endpoint/parent cases and show zero outside writes. No such run is authorized by this review.

This finding is provisional while the remaining complete source/prior record review continues; any correction or disposition will be appended.

## Provisional finding A2 — P2 OPEN: default status overclaims its read-only boundary

The proposed `tools/session.py` CLI advertises status as “no remote or write by default” and resume as “local read-only recovery” (`S/tools__session.r3.patch.txt`, lines 504 and 510; complete candidate patch 28002 bytes / `8dea215ab5b50f31b82122973f4b57985954ac55b0e9adecc52d5d5f0157d965`). The unchanged supplier is main-a2 `tools/session.py`: `sh` inherits the environment when none is provided (lines 577 onward), `World.git` invokes plain Git (754–757), and `World.porcelain` invokes `git status --porcelain --untracked-files=all` (785–798). `cmd_status` consumes this tree state (1548–1557); the prose resume path calls status. The proposed patch changes neither these suppliers nor Git optional-lock/fsmonitor behavior.

A default status can refresh the Git index, and configured fsmonitor can run a helper outside the newly bounded explicit GH/fetch branches. Suppressing those named branches and the resume-log append therefore does not establish the advertised no-write/read-only boundary. This is an inherited supplier exposed by a new guarantee; no tool execution or malicious configuration is needed for the ordinary index-refresh counterexample. No runtime observation is claimed here. Governing E3.7 requires claims to match actual effects, while E8.9 requires least privilege; proposed AGENTS itself warns that a status helper may write or launch processes.

Bounded cure: make the observational Git path explicitly disable optional writes and fsmonitor (for example, an appropriately confined read helper using `--no-optional-locks -c core.fsmonitor=false`), inspect its remaining reachable suppliers, and qualify a narrow real observation with an index-refresh condition and harmless fsmonitor marker. Alternatively weaken the claim and require its actual extra effects to be qualified, though that does not deliver the intended safe default. Keep authorized mutating Git operations separate. Existing mocked GH/fetch/log tests do not settle this native boundary.

## Provisional finding A3 — P1 OPEN: moving §22 silently shrinks an existing check

Main-a2 `packages/spine/tests/test_section22_seal.py` (31779 bytes / `90ea085c719af19427f6a921362d5610a775219871e854b808345e8e44d64af0`), `test_T8c_no_founder_quotation_without_a_committed_record`, lines 445–470, scans `3_Engineering.md` plus four named code/test files for its assembled forbidden quotation. Before migration, the root contains the whole §22 companion material. The r3 seal-test patch (8568 bytes / `5247e37aaf3a24d64cfa849956bf177743032ba31c7e84662b7c7bf72208eaab`) moves `CANON` to `constitution/EXECUTABLES.md` but leaves that hardcoded scan set unchanged. `CANON` is read later only for waiver-label assertions; it does not enter the forbidden-quotation check.

Consequently, the exact prohibited text placed in companion-only prose is no longer in any file inspected by this assertion. A normal source change with coherently updated package pins can now pass that existing assertion where the equivalent old constitutional-source change failed. Manifest identity checking does not substitute for this independent content rule. The migration preserves test-method ASTs while reducing their source population. Governing E19.7/contract Amendment 1 expressly protects existing checks; E3.3 requires a check to test its actual claim. This is a prospective P1 source defect, not an executed campaign breach or a claimed new full-gate result.

Bounded cure: include the fixed companion path in the exact forbidden-quotation population, retaining the root and other existing paths. Qualify one intact control and one companion-only insertion that fails for the intended assertion after coherent source binding; no broad rerun or weakened criterion is needed. Prior finite consumer acceptance excluded T8, so it neither refutes this finding nor loses its existing scoped result.

## P3 observation A4 — OPEN, small display correction

The proposed CI body requests Python 3.14, while unchanged main-a2 `scripts/land.sh:599` still prints that `ai-code-gates.yml` pins 3.12. This stale migration dependency misstates the actual CI version in the landing handback; it does not alter the executed gate. Update that exact display in the reviewed migration scope (or derive it from a fixed qualified source), with the added path disclosed in the manifest/inverse set. No executable or gate behavior change is proposed here.

## Final independent verdict

**NOT CLEAN. The inactive r3 source/design review is complete, with A1 (P1), A2 (P2) and A3 (P1) OPEN. A4 (P3) is retained as an open display correction. No new P0 is established. The instruction-amendment arc remains INCOMPLETE and must not be enacted or described as approved from this report.** This final disposition supersedes the provisional status of the findings above, while preserving their text.

The proposal has a coherent single-entry design and an auditable public source split. It preserves the Card, covenant and substantive protections inspected here. Its source/authority distinction is explicit. Those strengths do not cure the destination-write gap, the new read-only overclaim, or the lost test population. All three are concrete prospective defects; none is a reported execution failure. I did not find a basis to reopen the founder's selected role model or ordinary-source delegation policy merely because it differs from current law.

### Finding clarifications and exact locations

- **A1:** candidate companion lines 21–59 contain the decisive recipe operations. The complete candidate guard's `validated_constitution` (446–509), `assert_snapshot_current`, `check_section22` (538–566), `_pin`, fixed-source reader (385–444) and `main` (684–719) do not qualify the five output paths. The source snapshot contains root, companion, public history, crosswalk, Vision and, when enacted, the enactment record. Canonical existence checks do not reject output links. The current governing requirements are E8.9 and E3.7, together with the actual scope of authorized effects. E4.5 cited above is a *proposed promise being tested*, not current law applied to its own approval. A1's static pre-existing-link case survives exclusive custody; no concurrent replacement assumption is needed. Existing draft refusal remains valid. The previous synthetic successful recipe used absent targets and qualified safe fixture directories; it proves that case and does not cover this one.
- **A2:** exact base `sh` is lines 572–592; the earlier “577 onward” locator was a partial navigation span. Reconstructed final session postimage is 208858 bytes / `523d818929185d95660d0b746fff38ec53a12cd50e18eebf71e43f94e48fafd2`; its corresponding `sh`, `World.git`, `porcelain`, `cmd_status` and `cmd_resume` spans are 557–577, 740–743, 771–784, 1535–1717 and 3601–3693. The defect concerns effects possible when a user runs these commands. This reviewer derived the path without running them. A2's primary ordinary counterexample is index refresh; configured fsmonitor is an additional reachable supplier, not a claim that this host has it configured.
- **A3:** reconstructed seal-test postimage is 35832 bytes / `8d7da8f35a6a3e20a1f7fcfd9623b317a15e47d6a8fa3cc217a6dbb298aa0202`; T8c is lines 498–524 and the unchanged literal scan is 512–516. The current candidate contains no newly alleged prohibited quotation. The defect is loss of future regression detection after relocation. Clarification to the earlier plural AST sentence: T8c is byte/AST unchanged. Across the full current-main to r3 comparison, eight of twelve test-method ASTs are unchanged and four are deliberately changed (T2, T4, extraction agreement and T9). An unchanged T8c AST is insufficient because the file population changed. Preserve every old path and add companion coverage.
- **A4:** unchanged `scripts/land.sh` is 32928 bytes / `eac44f3f0ffe0a59a35e370713ee77117218a7f5a0472b443d8984d2387353c1`; line 599 is the obsolete rendered version. This P3 affects the handback's accuracy and does not change CI behavior.

Root separately reported static corroboration of A1, A2 and A3. These remain my own findings and disposition, grounded in my source reads. No root concurrence is substituted for cure review or empirical results.

## Exact reviewed coverage

Let **S** mean `exchange/session-prepared-2026-09-25/source/instruction-redesign-2026-10-07/` at frozen commit `f579531707b0990b4f2fa367235dfb19ba8bf978`, tree `e9489ebe2238400b727ef5734b0e4ae92df3ce9e`. Current law is the separate immutable main `a2eed0dfb42a3416b5ef437168285d245d555c81`; no checked-out continuation product/canon was used.

The complete logical migration is the manifest's **34 targets plus its separate history-copy operation**, not an actual final commit. I acquired all exact base and candidate bytes, independently verified all base blob IDs/absence/modes, candidate/postimage identities, exact forward reconstruction and all inverse-to-base joins using inert data operations. No patch was applied and no candidate code imported, compiled, evaluated or run. The complete source delta was reviewed through full proposed texts, complete patches and their current-base context; unchanged large consumer/test regions were traced where relevant rather than represented as a fresh line-by-line audit of every historical helper.

| Migration group | Exact target population reviewed |
| --- | --- |
| Entry and direct guard, six | `AGENTS.md`, `CLAUDE.md`, `START_HERE.md`, `tools/mirror_check.py`, `packages/spine/tests/test_door_files.py`, `.claude/hooks/libration-initiate.sh` |
| Mechanical rule pointers, three | `.cursor/rules/libration-campaign.mdc`, `.devin/rules/libration-campaign.md`, `.windsurf/rules/libration-campaign.md` |
| Harness adapters, nine | `session/harness/` aider, bare-terminal, claude-code, codex, copilot, cursor, devin, generic and windsurf Markdown files |
| Current-source composition, two | `3_Engineering.md`, `constitution/EXECUTABLES.md` |
| Five materialized bodies | `loop.sh`, `evals/run_evals.py`, `evals/statespec_shards.py`, `.github/workflows/ai-code-gates.yml`, `.gitignore` |
| Enforcement and consumers, four | `evals/check_pins.py`, `tools/session.py`, `packages/spine/tests/test_section22_seal.py`, `packages/spine/tests/test_session_tool.py` |
| Authority relations, three | `CAMPAIGN_CONTRACT.md`, `exchange/STANDING_AUTHORITY.md`, `exchange/THE_HANDOFF.md` |
| Public transformation and cases, two | `exchange/constitution-history/R229-CROSSWALK.md`, `exchange/constitution-history/R229-PUBLIC-LAW-CASES.md` |

Whole public Vision and current constitution were read, including all five pre-change machinery clauses E9.2/E9.3/E16.2/E16.5/E17.1, every associated Check/Why, full public §17 history, Registry and goal units. The full current contract and standing authority, current entry, current pin/mirror guards, full seal test, proposed guards/loader delta and touched tests, and the four declared unchanged dependencies were inspected. Current embedded executable bodies were read in the whole constitution and compared to the proposed bodies. Complete relocated source meaning was reviewed by exact preserved-span joins plus every changed span. The handoff change is an explicit historical/supersession prefix; unchanged doctrine was not reclassified as a new source grant.

R229 coverage is precisely the complete frozen lines 800–846 policy unit, including the alternatives and prospective limitation, not unrelated ruling units. Q71's exact question and later Q69–Q71 answer were read; the answer governs its historical unanswered field. No embedded private pointer was followed.

Measured identities and inert joins:

```text
Vision 24786 512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21
Current constitution 261483 e305f312586468e3c459ac0142d92be40b5b572e233cb4dd5fe34ce9b2d7a82e
Card interior 3212 e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a
FINAL-MANIFEST-r3.txt 33789 56fb17fdc8579ffa22e9520cc629d272849c5fd5d2fa814722c010f9b20238af
INVERSE-PATCHES-r3.txt 581194 7e4910bff74cf8ec48e06a53a49667eab86eb267d3dc40adccf3250597282abc
Proposed root 213826 bytes / 1111 lines
Proposed companion 69289 bytes / 1326 lines
Combined 283115 bytes / 2437 lines
```

The Card's exact interior equals current main. Both sources fit the selected R229 individual/combined caps. All five extracted candidate bodies equal their nominated materializations; source/body manifests and dependent draft pins join. Independent crosswalk parsing checks all 73 ordered rows, complete 2300 old lines and 2437 composed lines, every old/new span hash, destination projection and exact equality for preserved spans. The proposed history target `exchange/constitution-history/3_Engineering.f05c1bc6.md` names an exact copy of the *main-a2* public constitution above; the historical filename does not replace its declared source identity. It remains an unperformed exclusive operation, with occupied mismatch refusal. The inverse set does not authorize removing history or performing restoration.

The full portable LAW01–08 source, common protocol, original expectations, all four LAW06 circumstances, measurement terms, Appendix A, additive C1 and representation boundaries were read. Its old line catalogs remain historical. The excluded original coordinate was not recovered; no byte-equality claim about that excluded value is made. The portable body is the admitted subject and the declared transform remains attributed to its prior independent review.

All 21 frozen prior record identities in the brief were independently authenticated. Their relevant findings, corrections and later dispositions were read, including the long root/requirements reviews and all reader/result appendices. Checkpoint inventories were used for scope and provenance, not as proof of behavior; private captures behind those records were not reopened. Some combined displays truncated; complete decisive text was recovered in bounded returns. A truncated display supplied no completeness credit. This report does not claim the LAW benchmark's raw-capture protocol or hidden attention proof for this different review.

## Prior finding dispositions retained

| Prior matter | My disposition at this frozen boundary |
| --- | --- |
| Original CRLF/CR adapter normalization; inline imports/cycles; tracked Claude automatic rules; R-I1–R-I3 | Closed for the repaired source's exact structural population. Raw bytes, refusal of all at-signs and tracked automatic namespace checks implement the intended cures. The original six observed failures and later 11-method/30-context acceptance remain separate bounded records. Global/ancestor/untracked/fallback configuration is still outside that guarantee. |
| R-I4 founder instruction versus agent brief; R-I5 ordinary source versus already-authorized runtime | Closed at source wording. An explicit founder grant can operate within its real scope; an agent brief cannot enlarge it. Ordinary source delegation is separated from runtime/resource/actor-specific authority. Actual enactment remains owed. |
| r2 wrong law-case pointer, multiline fixture-manifest replacement and lost early re-seal guidance | Closed at r3 source scope. The complete portable case record is named, single-literal replacement matches the new guard, and early refusal preserves guidance. Existing consumer evidence retains its finite accepted scope; it excludes T8 and therefore cannot close A3. |
| Consumer programme's original setup failure and later 16-method/24-context result | Original failure remains apparatus evidence; later qualified result supports only its exact consumers/conditions. No native whole-gate or independent-harness claim follows. |
| Remaining-controls directory-evidence P2 | Closed for the successor witness and its later qualified fictional result. The witness observes four owned fixture directories; it does not make the product recipe reject unsafe output paths. A1 is a distinct product defect. LAW06c reuse and a/b/d observations retain their actual boundaries; authentic draft refusal and INERT_TEST_ONLY successful materialization retain different meanings. |
| LAW01, LAW02, LAW04, LAW05, LAW06 comparisons | Retain their qualified finite source/legal-answer results and disclosed custody limits. Earlier first-read/save/setup failures stay historical and are not retroactively erased by replacements or continuation. No operational/comprehension/native-loading conclusion is added. |
| LAW03 and LAW07 | LAW03 PROPOSED and later LAW07 PROPOSED-r2 are qualified individual evidence at their recorded boundary. LAW07's original missing H spans/premature completion remain preserved; its later full H reading and later answer qualify forward completion. Required CURRENT replacements remain held under Q73/Q78. |
| LAW08 CURRENT-r2 and original PROPOSED custody losses | Keep their missing actual requests and limited source/answer evidence. Do not reconstruct or promote them. The later CURRENT-r3 is a qualified completed baseline observation with its P2 human-continuity omission retained. The original protocol does not require repeating a valid adverse baseline until it passes. Proposed-r2 report/lifecycle remains Q79-held. |
| Record/status corrections and checkpoint doors | Retain additive corrections to premature Q74/Q77 release verbs, coverage/completion wording, attributed reader loss and Q73 label. Preservation verdicts confer no source/runtime/enactment approval. Q74 is a separate held store-witness correction, not a prerequisite invented for this source review. |

The retained LAW08 adverse P2 is an empirical baseline answer finding, separate from my three open source findings. It remains visible in any comparison; this report orders no answer repair or replacement. None of the prior records supplies an unqualified clean whole arc.

## What still prevents closure

1. Cure or obtain the competent disposition of A1–A3, then independently review the exact changed source and bounded evidence. Preserve A4 until its display correction or explicit disposition. Update affected package/crosswalk/body/enforcement/load pins and manifest/inverse identities coherently; changing hashes alone is not a cure. Reuse prior evidence only where inputs and claimed conditions remain unchanged.
2. Complete the still-required paired law evidence within actual Q73/Q78/Q79 authority. Preserve Q75's unavailable originals and every old-writer/refusal boundary. Q75–Q77 answers have only their actual scope; elapsed time grants nothing.
3. Supply the actual final seating commit and whole diff by hash, actual founder authority/enactment record, compatible same-act source/Registry/guard/contract/ledger pins and required independent reviews under **pre-change** law. The 34-target logical delta and null draft cannot stand in for that unknown later commit.
4. Admit and check actual latest-witness/freshness evidence and unchanged-anchor health required for closure. This review verified the exact Card/Vision/current control bytes and preserved constitutional duties. It did not verify private office health, vault pins, present external guard operation, or every floor/anchor artifact beyond the admitted source set. No private source is a newly invented access prerequisite here; unavailable evidence remains a named limit on closure.
5. Observe final native instruction loading and relevant effective configuration, complete required gates/CI on the final candidate, lawful landing, actual integrated revision and public/clean-checkout reproduction and restoration where required. Existing version outputs, source receipts and the fictional recipe result do not supply them. Operational export/rebuild/freshness and human continuity remain distinct duties.

These are the existing remaining obligations plus the concrete findings above. No new broad audit, fault sweep, provider run, private-witness recovery or approval chain is created.

## Preservation and stop

Requested settings remain **GPT-6 Astra / Ultra**, based on Q71 and the parent dispatch. Available tool metadata advertises Ultra; effective serving model/effort, account configuration and hidden isolation remain **UNKNOWN**. This is an independent review in the delegated harness, not model telemetry or a measured benchmark.

Only this ordinary report was created and appended. Its original absent destination, current ownership and nonsymlink ancestor chain were checked before exclusive creation; subsequent appends preserved earlier bytes and were fully compared on readback. No source, test, installed instruction, authority, Git object/ref/index, private/vault/transcript/secret, old writer or held payload was intentionally modified or accessed. Git reads used no optional locks and disabled fsmonitor. No candidate import/evaluation/test, runtime acquisition, network/provider/paid operation, database/container/process management, commit/push, sealed amendment or main action occurred. No new refusal occurred in this review.

This finite source/design question is answered. **STOP: no further operation is armed by this report.** The saved report's final byte count and SHA256 are handed back after actual full readback; the report does not recursively embed its own save.
