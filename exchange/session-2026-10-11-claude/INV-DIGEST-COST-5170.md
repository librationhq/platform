*Saved verbatim by the Codex hand from worker5170 at 2026-10-16 12:31:46 IST; one save header added, report text unchanged.*

Worker 5170 — digest cost reconciliation  
Cutoff measured: 2026-10-16 12:28:56 IST. T0, off-cliff, read-only.

Brief SHA256 verified: `162e999ad342afdbdff9dd39f8168794955eb4a582a89f02729859f69c7b952c`.

Sources below are relative to HAND, `/Users/deepankerseth/.codex/worktrees/libration-hand-2026-10-16/Libration AI Platform`:

- L = `exchange/digests/cost-ledger-2026-10-11.md`
- S = `exchange/session-2026-10-11-claude/STATE-2026-10-11.md`
- F = `exchange/session-2026-10-11-claude/FOUNDER-BATCH-2026-10-11.md`

The accounting window opens after 2026-10-15 21:22 IST, the prior digest at F:446–479, commit `d7e86c144`. A completed accounting round means an actually dispatched run that returned a report or status; registration and completion supplements are one round. This does not mean implementation, tests, acceptance, or landing completed.

**37 returned rounds are durably established: 36 report rounds plus one stopped-status round.** By role: **13 makers, 21 doors/reviewers, 3 investigators**. By harness: **18 Claude rounds with recorded token figures; 19 Codex rounds with unavailable token figures**.

The 18 completed Claude report rounds total **9,459,870 available tokens**. Separately, terminated worker 5154 has **504,560 tokens at its last notification**, with no report. Thus **9,964,430 tokens are recorded across those 18 completed rounds and that interrupted run**. This is an available subtotal, not total window consumption. No figure is available for the 19 confirmed Codex rounds or the ambiguous initial 5163 round.

Counted Claude rounds; token figures are the ledger’s per-round task-notification `subagent_tokens`:

| Worker | Round | Role | Returned status | Tokens | Source |
|---|---|---|---|---:|---|
| 5143 | 4 | maker | DONE | 636,674 | L:835 |
| 4976 | 16 | maker | DONE | 923,912 | L:837 |
| 5152 | 1 | investigator | REPORTED | 475,505 | L:838 |
| 5146 | 3 | door | REFUSED | 681,479 | L:839 |
| 5147 | 3 | door | SAFE | 709,079 | L:840 |
| 5123 | 3 | door | SAFE | 588,856 | L:841 |
| 4976 | 17 | maker | DONE | 950,226 | L:842 |
| 4976 | 17b | maker | DONE | 967,765 | L:843 |
| 5123 | 4 | door | SAFE | 654,535 | L:844 |
| 5143 | 5 | maker | DONE | 843,817 | L:845 |
| 5137 | 1 | door | REFUSED | 367,308 | L:846 |
| 4976 | 18 | maker | DONE | 371,261 | L:848 |
| 5155 | 1 | door | SAFE | 189,586 | L:849 |
| 5156 | 1 | door | REFUSED | 263,640 | L:850 |
| 5156 | 2 | door | REFUSED | 356,923 | L:851 |
| 5157 | 1 | door | REFUSED | 214,705 | L:852 |
| 5158 | 1 | door | SAFE | 125,282 | L:853 |
| 5158 | 2 | door | SAFE | 139,317 | L:854 |

Maker 5143 round 4 was explicitly **in flight** in the boundary commit’s L:835 and closed afterward, recorded at `b5fe5761e`. Its entire 636,674-token round is attributed here; no unsupported split at 21:22 is attempted. Worker 5151 was already REPORTED with 176,825 tokens at boundary L:836 and is excluded.

Counted Codex rounds; **tokens unavailable for every row**:

| Worker | Round | Role | Returned status | Source |
|---|---|---|---|---|
| 5159 | 1 | door | SAFE, source scope | L:855; S:2024 |
| 5159 | 2 | door | SAFE, standalone report cure | L:858; S:2027 |
| 5160 | 1 | door | SAFE; binding/bypass answers NO | L:856; S:2024 |
| 5160 | 2 | door | SAFE, standalone report cure | L:859; S:2027 |
| 5161 | 1 | maker | DONE, static package | L:857 + 861 |
| 5161 | 2 | maker | DONE, package cure | L:874 + 881 |
| 5162 | 1 | door | REFUSED, static package | L:862 + 873 |
| 5162 | 2 | door | STOPPED STATUS; no final verdict | L:882 + 893; S:2088 |
| 5163 | 2 | maker | DONE, draft cure | L:871 + 876 |
| 5163 | 3 | maker | DONE, draft precision | L:898 + 902; S:2127 |
| 5164 | 1 | door | REFUSED, static preparation | L:866 + 870 |
| 5164 | 2 | door | SAFE, static preparation only | L:877 + 879 |
| 5165 | 1 | investigator | INVESTIGATED | L:884 + 886 |
| 5165 | 2 | door | SAFE, static preparation only | L:890 + 892 |
| 5166 | 1 | maker | PREPARED, no runtime | L:887 + 889 |
| 5166 | 2 | maker | PREPARED, no runtime | L:895 + 902; S:2126 |
| 5167 | 1 | investigator | REPORTED, static pins investigation | L:896 + 902; S:2128 |
| 5168 | 1 | door | STATIC PREPARATION ONLY | L:900 + 902; S:2121, 2126 |
| 5169 | 1 | maker | PREPARED, private register draft | L:904 + 906; S:2137, 2142 |

The 5162 round-2 host-hold and final stop records describe **one dispatched round**, not additional rounds. Its eight runtime commands remain unrun and its final banner signature unwritten. It contributes one returned status, zero completed runtime verification.

Excluded or unresolved:

- **5154 round 1:** dispatched, then TERMINATED with NO REPORT; L:847, registered at `2b0d216bf`, termination recorded at `4a652fe19`. Keep its 504,560 last-notification tokens as separate observed interrupted consumption. No completed RUN-1 judgment or ledger movement follows from leftovers.
- **5163 initial round:** L:864 registers it; S:2033 establishes dispatch; S:2035 and 2037 describe a frozen candidate. I found no completion supplement or saved initial report; only round-2 and round-3 reports are present. Parent cannot confirm a returned initial report from compacted conversation. It remains **one dispatched round with unresolved return/completion and unavailable tokens**, excluded from 37.
- **5170 and 5171:** L:908 and 910 register this digest’s current workers. Neither is pre-counted here. Parent may add each only after its report returns; tokens remain unavailable.
- **5172:** parent reports preparation for a possible fresh appeals checker. No completed round is established at this cutoff; exclude it.

Earlier-window check: comparing ledger snapshots at `d1f8703ae` and `d7e86c144` reproduces **22 newly closed rounds = 9 makers + 12 doors + 1 investigator, totaling 8,446,559 tokens**. The alternate 6/14/2 split printed in F:477 conflicts with that reproducible split and should not be reused. Those earlier rounds are not recounted here.

No runtime, tests, project imports, file writes, settings changes, network operations, or subagents were used. All arithmetic used recorded cost cells and standard-library parsing. Cross-model cumulative goal tokens were not substituted for missing per-agent figures.

**UNCERTAIN — the confirmed subtotal and 37 returned rounds reconcile; initial 5163 completion and total token consumption remain unestablished.**
