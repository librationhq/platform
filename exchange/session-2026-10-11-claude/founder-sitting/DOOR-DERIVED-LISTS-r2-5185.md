Saved by the accountable Codex hand at 2026-10-16 14:52:30 IST; returned report below preserved verbatim.

**Verdict: the consolidated packet needs two bounded corrections before the combined R156 specification decision.** The earlier AC-3 and AC-7 defects are corrected. No execution or acceptance is established.

T0, off-cliff, independent text-only review. I read the whole registered round-two brief, consolidated packet and both corrected maker reports, comparing them with the original reports and previously read permitted sources. Supplied digests matched; MAIN remained at the specified tip. No edits, product runtime, network, protected-source access or subagents.

Aliases: `PACKET` = WORK/DERIVED-FLOORS-PACKET-r1.md; `ENUM` = H/exchange/FLOOR-ENUMERATIONS.md.

1. **P2 — AC-9’s recorded-boundary spacing premise does not guarantee its expected answers.**

   **Location:** PACKET:209, :233 and :282; fixture intervals :253–255.

   The protocol requires only `s1 < s2 < s3`. The late-recorded stratum nevertheless requires `{d2}` and cumulative `{d1,d2}` at `S=s2+ε`.

   **Falsifiable consequence:** if observed database stamps satisfy `s3=s2+ε`, every stated ordering premise passes, but the correct answer at that cutoff is `{d3}` with `{d1,d2,d3}`. A correct implementation then fails the proposed oracle. This is a fixture-isolation error, not permission to alter database stamps.

   **Cure shape:** require and check `s3 > s2+ε` for this isolated-boundary fixture, alongside the existing precision and observer-snapshot requirements. If spacing is insufficient, generate a naturally separated fixture; do not edit clock values or change the expected result. Retain adjacent/equal-timestamp histories as separately specified generation strata.

2. **P2 — AC-13’s expiry replacement does not explicitly retain the stale-but-unexpired claim challenge.**

   **Location:** PACKET:313, :338–344. Source: ENUM AC-13:95 requires variants altering **stale federation data**.

   V03 now clearly tests a genuine assertion **after expiry**, preserves current membership and requires lawful continuation. That is useful and correct. It can, however, fail solely at expiry validation before any stale lifecycle or entitlement claim is evaluated. V04 covers a previous-holder binding through “federation **or cached directory**”; it does not expressly require a still-valid federation assertion carrying obsolete lifecycle/entitlement data.

   **Falsifiable consequence:** an implementation that rejects expired assertions but trusts every unexpired stale lifecycle/entitlement claim could satisfy V03, while V04 uses only its cached-directory alternative. The packet could then claim the stale-federation variation covered without challenging that behavior.

   **Cure shape:** retain V03’s expiry/current-continuation test and add an explicit stale-but-unexpired claim subprobe to the applicable case sequences. Identify the real consuming boundary and authoritative lifecycle/entitlement fact. Keep a current identity current; do not manufacture applicability by turning it into a departed identity. A stale claim must not replace authoritative lifecycle facts or historical coverage evidence. Where the actual door offers no lawful binding, retain the cell uncounted pending a checked fixture. Multiple subprobes may remain within the same 120 case denominator.

The whole-packet checks otherwise support these limited conclusions:

- **AC-1:** eight semantic scenarios, 30 successful executions, both public negative legs and full shielded ride-back remain required. D05 stays uncounted until its lawful path is independently witnessed.
- **AC-3:** R161 now governs throughout: provider acceptance means `dispatched`; carrier/MX evidence earns `gateway_accepted`. Legacy implementation agreement cannot supply the oracle. The twelve conditions, exhaustive state-pair/guard coverage and 1,000 sequences per channel remain distinct obligations.
- **AC-7:** the allocation now specifies **72 baseline + 12 additional profile = 84 minimum runs**. Mandatory pairs occur on each surface, the eight public tasks retain keyboard/VoiceOver-Safari/NVDA-Chrome completion, and native contrast and physical low-end-mobile runs have separate evidence requirements. Equipment, versions, licenses and compatibility remain unverified prerequisites.
- **AC-9:** observed database clocks, nonforgeability, independent `F`/`K`, stable past answers, domain-specific constraints and rejection of retroactive approval authority are preserved. The spacing correction above remains necessary.
- **AC-13:** record-present as established eligible-but-omitted coverage remains explicitly proposed and requires the founder’s express choice. Privacy, proofing, uniform failures, human recourse and clocks remain intact.
- **AC-15:** all eleven perturbations occur in every replay; deterministic `3×16=48` assertions remain separate from 120 randomized replays in 40/40/40 strata. H-5 binds both. Concrete fences and legal scheduling feasibility remain future execution prerequisites, openly disclosed.
- **Excluded work:** AC-5’s distribution remains pending; AC-14 remains preparation. Neither is silently admitted by the six-floor decision.

No additional supported source conflict found in this pass. After the two corrections receive independent checking, the packet can return for the founder’s **specification** decision. **Explicit stop: no ratification, implementation approval or acceptance credit is issued by this report.**
