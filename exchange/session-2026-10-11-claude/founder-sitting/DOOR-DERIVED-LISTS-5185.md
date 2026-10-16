# Private parent save — independent worker5185 report, verbatim.

**Verdict: not ready as a combined founder ratification packet.** Two concrete defects require correction. The remaining observations below preserve qualifications; they are not acceptance claims.

T0, off-cliff, independent report-only review. Supplied brief, candidate and report digests matched; MAIN tip and standard pins matched. I made no edits, ran no product runtime, used no network, opened no protected source and spawned no agents. Source authenticity and actual acceptance remain unverified.

Aliases: `D83` = WORK/5183/REPORT.md; `D84` = WORK/5184/REPORT.md; `ENUM` = H/exchange/FLOOR-ENUMERATIONS.md; `MERGED` = MAIN/exchange/MERGED_FLOORS_PROPOSAL.md; `ARCH` = MAIN/ARCHITECTURE.md.

1. **P1 — AC-3 would ratify the SMS behavior that ruling 161 expressly rejected.**

   **Location:** D83:51–62, especially A3-D01, D02 and D12; propagated into its proposed ratification clause at D83:154.

   The draft makes provider acceptance advance SMS to `gateway_accepted`, then carrier delivery advance it to `carrier_delivered`. Successful ambiguous-outcome lookup likewise earns SMS `gateway_accepted`.

   **Contrary authority:** MAIN/exchange/RULINGS_2026-09-30.md, ruling 161:302–305 requires provider acceptance to mean `dispatched`; only the carrier’s delivered report earns `gateway_accepted`, the SMS ceiling. ARCH §5.6a:843 says the same. R71 chooses channels and does not displace R161.

   **Implementation agreement is insufficient:** MAIN/packages/spine/tests/delivery_receipt_model.py:16–21 explicitly discloses that its acceptance constants describe the built send path, and that its upward-coercion model does not establish agreement with canon’s evidence table. MAIN/packages/spine/notify/send.py:165 and its DLR table retain the older SMS ladder. D83 therefore adopts a disclosed implementation/canon conflict as an acceptance expectation.

   **Falsifiable consequence:** a provider-accepted SMS with no carrier delivery report satisfies D01’s proposed `gateway_accepted` expectation. R161 says that message must remain `dispatched`, preserving the unreached clock and last-inch duty. A harness can pass this draft while certifying the precise false-reach condition R161 rejected.

   **Cure shape:** rederive the SMS expectations and relevant pair/guard coverage against R161. Keep the implementation discrepancy explicit and uncounted pending its lawful cure. Preserve email’s separate ESP/MX/bounce physics. Do not ratify the existing SMS table merely because a local model reproduces it.

2. **P1 — AC-7’s mandatory profile application makes its proposed allocation unexecutable or falsely creditable.**

   **Location:** D84:42–59 and :74; proposed ratification clause :84.

   Suffix 06 assigns both surfaces `VS, NC` with P6. Line 74 requires the assigned profile during **all three** modality runs and defines P6 as low-end mobile. This consequently requires NVDA/Chrome as a low-end-mobile run. NVDA is a Windows desktop screen reader; a desktop browser with a mobile viewport and throttling does not establish low-end-mobile device performance.

   P3 also reaches VoiceOver/Safari through suffixes 03 and 09. The draft supplies neither an OS/device assignment nor the actual forced-colors or high-contrast facility being exercised. Those are distinct capability questions: simulated CSS, an OS contrast preference and native forced-color rendering cannot silently substitute for one another.

   **Source obligation:** candidate §5 requires six profiles represented on each surface, four specified AT/browser pairs on each surface and 72 manual journeys. ENUM AC-7 additionally preserves NVDA/Chrome task completions. Neither requires every profile to accompany every modality of a particular journey; that stronger coupling is the draft’s invention.

   **Falsifiable consequence:** literal execution cannot supply the NC/P6 run as described. An implementation can instead credit desktop emulation as mobile, or count an unsupported contrast simulation, and still report 72 completed runs without the claimed coverage.

   **Cure shape:** replace the suffix-level coupling with an explicit per-run device/OS/browser/AT/profile allocation. Retain each journey’s keyboard run and two independent AT/browser runs, every mandatory pair and all eight public task completions. Assign mobile and contrast profiles to demonstrably supported environments; add runs when necessary. Keep 72 as the minimum, not a reason to credit incompatible combinations. Browser/OS support remains qualified until evidenced; I did not verify vendors over the network.

**Other reviewed obligations and retained limits**

- **AC-1:** D83:23, :30 and :41 retain full shielded reporter ride-back and explicitly leave D05 uncounted. MERGED AC-1 and ENUM:19 do not permit an operator-attested substitute. The 30 executions are correctly distinguished from eight semantic scenarios, and the two public negative legs remain outside successful-run credit. No supported reduction found.

- **AC-9:** D83:97–102 correctly distinguishes selected effective facts `F(V,S)` from cumulative knowledge `K(S)`. Its fixed table and additional generation strata do not conflate 24 comparisons with 32 domain/shape cells. However, **retain an explicit implementation prerequisite**: ruling 132 at MAIN/exchange/RULINGS_2026-09-30.md:75–79 requires database-stamped belief clocks, histories written in real-time order and stamps read back. D83’s abstract S5/S30/S40 convention does not itself establish that basis. Bind its abstract S boundaries to observed database stamps before building counted histories. Its disclaimer that current selectors do not establish a complete historical oracle is correct. Approval references must remain distinguishable from dispatch authority; a newly approved S3 must never authorize a send at its backdated effective time. Likewise, instantiate overlap rejection against each domain’s lawful constrained key rather than treating generic supersession as permission to bypass exclusions.

- **AC-13:** D84:99–101 explicitly presents the record-present/established-omission specialization as a proposed derivation. It is suitable for an explicit founder list decision, not recovered source meaning. The 12×10 structure and privacy/proofing obligations remain visible. During concrete fixture construction, require actual applicability evidence for every variant/cell—especially V03’s stale-federation adversary in a **current** identity cell. Do not turn that cell into a departed identity or count unchanged current access as a stale-data challenge.

- **AC-15:** D84:158, :179 and :183–190 preserve all eleven perturbations in every incident, deterministic `3×16=48` separately from 120 randomized schedules, 40/40/40 kill strata and H-5 binding both sets. No numerical reduction found. The boundary table remains a **derived scheduling specification**, not demonstrated feasibility: its own requirement to bind real fences and reject impossible prerequisite orderings must survive the packet. Before claiming exact runnable schedules, supply the guard/fence identifiers and legal dependency graph; generic “actual guard” wording cannot be execution evidence.

- **AC-5:** D84:194–204 correctly withholds an arbitrary numeric allocation and supplies a bounded engineering follow-up. No founder-preference question is justified by the current shape/mode ambiguity.

R156’s independent-check and founder-ratification boundary remains in force. Correct the AC-3 and AC-7 defects, preserve the stated qualifications, and return the changed derivations for independent checking. **Explicit stop: no lists ratified, no floor implementation authorized by this review, and no acceptance counted.**
