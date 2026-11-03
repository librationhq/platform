# T3_TRAIL — the T3 trail

This file is the T3 trail: the interim log 3_Engineering.md:2248 requires for each on-cliff action, giving its date, actor, cliff class and action. It is kept in this repository because the vault copy has had no agent writer since exchange/RULINGS_2026-09-24.md:293-296 (ruling 68) and :785 (ruling 82). The founder's act of 2026-10-31 that chose this home is recorded as row 20.

**Who adds a row, and when.** The hand accountable for the campaign adds each row to the trail on main, and only by landing it: a row enters the trail on main inside a landed change, by the campaign's landing steps, and in no other way. Before that, the row's bytes are written on the branch that carries it to main, by that hand or by a maker working for it. The landing commit, in main's history, dates the row's arrival on main, and it is never earlier than the row's captured date.

**It only grows, and each row is chained to the one before.** Once on main, a row never changes and never moves. Each row carries the SHA-256 of the previous row. Check 6 of evals/check_landing.py refuses a range that changes the bytes this file had at its base (an edited, dropped, reordered or inserted row, or a header edit), deletes this file, breaks the chain, or touches a governed path without adding a row; the limits of that check are stated with it, in evals/check_landing.py. evals/t3_trail.py is the verifier.

**The canonical bytes of a row.** One line: `| `, then the nine fields joined by ` | `, then ` |`, in UTF-8. A row's hash is the SHA-256 of those bytes without the line feed. A field is never empty, never starts or ends with a space and never holds a `|`; there is no escape, so a field that would need one is reworded. Lines end with LF only. Row 1's predecessor hash is the constant of 64 zeros.

**The fields.**
- seq: the row's position, counting from 1, with no gap.
- act date: the UTC date of the act, from its own record's stamp.
- captured: the UTC date on which the row's bytes are written on the branch that carries it to main, taken from `date -u` at that writing. A row rewritten before it lands takes the date of its rewriting. It is never earlier than the act date, nor than the previous row's captured date. A late row therefore shows both dates and is never backdated.
- actor: who acted. A founder act's actor begins with "the founder".
- cliff: the cliff number from 3_Engineering.md's E2.1 (:102-103), or genesis for row 1.
- act: one line, in the writer's own words.
- citation: a path:line or a commit on main (main:<sha>), or a W/ path.
- record: on a founder row, the cited loop-record hash (64 lower-case hex) or the explicit null, written null. On a self-approval, chain: followed by its convergence chain, items separated by semicolons. Otherwise n/a.
- prev: the SHA-256 of the previous row's canonical bytes.

**W/ paths.** A citation that begins W/ points into the campaign's own records, kept apart from the repository. It is a locator only: cited by path, never reproduced here, and it confers no authority in this repository.

**Recomputing the chain with standard tools.** For the row on file line L (any row after row 1), its prev is the output of

    printf '%s' "$(sed -n "$((L-1))p" exchange/T3_TRAIL.md)" | shasum -a 256

(sha256sum works the same). Row 1's prev is 64 zeros. `python3 evals/t3_trail.py` checks the whole file and prints the row count and the last row's hash.

| seq | act date | captured | actor | cliff | act | citation | record | prev |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-11-03 | 2026-11-03 | the accountable hand (row written by maker 7075, from maker 7026's draft) | genesis | the genesis row is written, to land together with the trail's verifier and check 6 of evals/check_landing.py | main:029dfb7f, 3_Engineering.md:2248 | n/a | 0000000000000000000000000000000000000000000000000000000000000000 |
| 2 | 2026-08-29 | 2026-11-03 | the founder (keyed by the hand) | 8 | the section 22 pins re-sealed to 631793ab | main:05002713 | null | 977c2ffac77a9816f563268ed90f0bf16117809a82672fa9f5b21ac79eebcd54 |
| 3 | 2026-09-24 | 2026-11-03 | the founder (enacting commit, keyed by the hand) | 8 | Vision Amendment 4 enacted | main:bd1f50a9, exchange/RULINGS_2026-09-24.md:1399-1469 | null | 96a0bee0c238117305f5eff57d67f79b9d30829b68067625dba0807d5154f8a8 |
| 4 | 2026-09-24 | 2026-11-03 | the founder (enacting commit, keyed by the hand) | 8 | the section 22 pins re-sealed to ae2e290f | main:bd1f50a9, exchange/RULINGS_2026-09-24.md:1399-1469 | null | f1ec31ab4426253dcd788a3c15e60642256b079fa811e91e0208362f0914a1fc |
| 5 | 2026-09-24 | 2026-11-03 | the founder (enacting commit, keyed by the hand) | 8 | floors law 4 enacted | main:bd1f50a9, exchange/RULINGS_2026-09-24.md:1399-1469 | null | c519c767a672f484111d0c6b5e0feabd1bc2e0c3a7594df05b6446a6f76cd790 |
| 6 | 2026-09-24 | 2026-11-03 | the founder (vault commit, per the witness) | 8 | the master covenant entered in the vault | W/6319/witness-20261031/REPORT.md:180-183 (vault commit 15246b2, not opened, not verified) | null | 38c861c58972a7a3b19e59e1ccc8f11b20121598c1f81dd1efd243000fd804c8 |
| 7 | 2026-09-24 | 2026-11-03 | the founder (vault commit, per the witness) | 8 | the section 18 covenant pin and its seal row | W/6319/witness-20261031/REPORT.md:180-183 (vault commit 15246b2, not opened, not verified) | null | d075d0f3e454792081f5cf0edd87afcae390078c6051d7a6a7ae899490ae88f7 |
| 8 | 2026-09-24 | 2026-11-03 | the founder (vault commit, per the witness) | 8 | the guard constant in the vault's verify-pins.sh | W/6319/witness-20261031/REPORT.md:180-183 (vault commit 15246b2, not opened, not verified) | null | 209e892e60eef83a80165c3fef47972d8b162c6f4f3ce81d6ce1a6da1d071c6e |
| 9 | 2026-10-25 | 2026-11-03 | the founder | 6 | A41: a standing autonomy directive, with a substitute founder deciding forks while he is away | W/6319/FOUNDER-DIRECTIVE-A41-FULL-AUTONOMY.md | null | 3a059fd243c0eb8eb64806c1bdd130395f768ded4f507d4ae126b77dbb01e543 |
| 10 | 2026-10-29 | 2026-11-03 | the founder | 6 | A42.1: credentials for the CI door, the subscription token now and an API key later | W/6319/FOUNDER-DIRECTIVE-A42-UNBLOCK-AND-DELEGATE.md:12 | null | 9332b2153ace145de3d8bb9ede2a444681e50207ce273b0934ffce13cba84756 |
| 11 | 2026-10-29 | 2026-11-03 | the founder | 6 | A42.2: product tests against a live model permitted, under guardrails | W/6319/FOUNDER-DIRECTIVE-A42-UNBLOCK-AND-DELEGATE.md:13 | null | 2e28828a6a0552eaf86276b0160f477415d54d6eabbae63927c4927aa44191f0 |
| 12 | 2026-10-29 | 2026-11-03 | the founder | 6 | A42.3: a monthly spending cap on each key | W/6319/FOUNDER-DIRECTIVE-A42-UNBLOCK-AND-DELEGATE.md:14 | null | fd09fea1f06f1f09d0d3449d83a367326541d1eb5ebe61ff8e01dc6ed56e8574 |
| 13 | 2026-10-29 | 2026-11-03 | the founder | 6 | A42.10(a): root may fix a sealed comment once a measurement shows it false | W/6319/FOUNDER-DIRECTIVE-A42-UNBLOCK-AND-DELEGATE.md:22 | null | 65a8920dcf24bd1d9065900f04bf4806e2d5a48b0682ee9ae2d3765c96e36cf4 |
| 14 | 2026-10-29 | 2026-11-03 | the founder | 6 | A42.10(b): a decision of the substitute founder binds once his objection period lapses | W/6319/FOUNDER-DIRECTIVE-A42-UNBLOCK-AND-DELEGATE.md:23 | null | 3e0cc40c25bb655a43ee55ca9e87764a1d6e3dddda973dd9c09c5607411b1937 |
| 15 | 2026-10-29 | 2026-11-03 | the founder | 6 | A42.10(c): root may rebase, re-cut and order landings without asking | W/6319/FOUNDER-DIRECTIVE-A42-UNBLOCK-AND-DELEGATE.md:24 | null | 19c2975f780307eaa220ba3aacfef5062cd8f55f8949c885e62f9ee323e4db68 |
| 16 | 2026-10-29 | 2026-11-03 | the founder | 6 | A42.10(d): root may schedule or postpone North Star follow-up work | W/6319/FOUNDER-DIRECTIVE-A42-UNBLOCK-AND-DELEGATE.md:25 | null | 14b7f349a789dd6118201bd5e5e7f3ba75bbfeff09a023c0537e9cce4cf31787 |
| 17 | 2026-10-31 | 2026-11-03 | the founder | 6 | A43.3: the founder chose to make A41 lawful on main | W/6319/FOUNDER-RULINGS-A43-2026-10-31.md:15 | null | 4d073300cb34dc448ae66df62fe3ddfae7702957a5a86803e5fe4ca2f1004749 |
| 18 | 2026-10-31 | 2026-11-03 | the founder | 6 | A43.6: re-seal batch 1 named, and with it a class of re-seals that stands | W/6319/FOUNDER-RULINGS-A43-2026-10-31.md:23 | null | df2eac8777d74129ae71bf4b8e1061884e3a1ab0ced97c34c449d74c1fbb69f8 |
| 19 | 2026-10-31 | 2026-11-03 | the founder | 6 | A43.18: root may update the founder's checkout from main and prune its worktree manifest | W/6319/FOUNDER-RULINGS-A43-2026-10-31.md:53 | null | f73592dfcd462db27edb7f1dd62f40902ac9499e315d24278c38363a837d8723 |
| 20 | 2026-10-31 | 2026-11-03 | the founder | 8 | A43.21: who writes the trail and where it lives decided: an enforced chained ledger in this repository | W/6319/FOUNDER-RULINGS-A43-2026-10-31.md:70 | null | 8ed2d56ef6c09551beaa85221660c37a0e2534def938d502beb010044ed91cce |
| 21 | 2026-10-31 | 2026-11-03 | the founder | 6 | A43.22: a keeper's line to be added to A41 before it lands | W/6319/FOUNDER-RULINGS-A43-2026-10-31.md:79 | null | 34ed547d5c95e26ee292ff22e08778e3b9e376cb432f0d570e018c90eb49c360 |
| 22 | 2026-10-31 | 2026-11-03 | the founder | 8 | A43.23: that class of re-seals to be reconciled through an amendment to E8.12 and to check_pins | W/6319/FOUNDER-RULINGS-A43-2026-10-31.md:81 | null | 1b4608b20a797b0918e939eef60976d2a1e7592ea4178849418ba8a337c529ce |
| 23 | 2026-10-31 | 2026-11-03 | the founder | 6 | credential set; class and reach: a subscription OAuth token for the CI door, repository secret CLAUDE_CODE_OAUTH_TOKEN, reaches model requests only | W/STREAMS/DECISIONS.md, entry stamped 2026-10-31 18:57 IST | null | e6c1ae77993e78d1c8cee7a39e285c3b0bc32988b0b9c33fa7fd621ba1106e90 |
| 24 | 2026-11-01 | 2026-11-03 | the founder | 6 | A44.1: one red local leg, a state-spec timeout and nothing else, may be answered by CI's green run on the pull request, for a bounded time | W/6319/FOUNDER-RULINGS-A44-2026-11-01.md:5 | null | a21f7c37d66062aef7469caf5a1888b0bae665b1fdc673a15289393567118cbe |
| 25 | 2026-11-01 | 2026-11-03 | the founder | 6 | A44.3: a restart of the container app by root, when no container is up, counts as routine | W/6319/FOUNDER-RULINGS-A44-2026-11-01.md:9 | null | 16366d3381ac53dc716244d23e47670ea4ab0f061c0aea9752c3585110f976f1 |
| 26 | 2026-11-03 | 2026-11-03 | the accountable hand (pull request 352) | 6 | the rulings file holding rulings 315-324 landed on main, before check 6 existed and so with no row of its own | main:ead2fdcb2 | n/a | b8e885c6a0fcfd0af5b864246c76e2569f76b0393a07b75b4dbe3d13fdae8065 |
| 27 | 2026-11-03 | 2026-11-03 | the founder | 6 | A46.1: the A44.1 exception continues for runs that widen to the full gate, until the local state-spec leg fits its limit | W/6319/FOUNDER-RULINGS-A46-2026-11-03.md:5 | null | 6f9434c88c12831afd2c576e714f985bb7061f78cd97b2d31a1d4f1a2a3785ad |
| 28 | 2026-11-03 | 2026-11-03 | the founder (applied by the hand) | 6 | A46.2: the hand's standing instructions re-written to name the fleet's new model and effort, and nothing else in them | W/6319/FOUNDER-RULINGS-A46-2026-11-03.md:14 | null | c3bc9945f4a4a22a0f3630f1c30363398ade8cd7c026a5e25f9144b03c4734cb |
| 29 | 2026-11-03 | 2026-11-03 | the founder | 6 | A47.1: a substitute founder now rules on the second door refusal of a unit outside the matters the founder keeps for himself, one more cure or parked, open to his reversal for a week; those matters stay with him | W/6319/FOUNDER-RULINGS-A47-2026-11-03.md:5 | null | e1bca905a66d19d66a2ca082abf0013cb640123579cf657472fa25581b3f3f34 |
| 30 | 2026-11-03 | 2026-11-03 | the founder (applied by the hand) | 6 | A47.8: a one-time exception under which root itself wrote a named set of allow-rules, environment lines and one start hook into the harness settings | W/6319/FOUNDER-RULINGS-A47-2026-11-03.md:33 | null | 39ed66ec96d7b13855adcce5b930532942b15f923f3777102b7622775d3f99ec |
| 31 | 2026-11-03 | 2026-11-03 | the founder | 6 | the session moved to a different Claude account of his, replacing the earlier account's pool; class and reach: the Claude login under which the session and its fleet run; git, gh and the CI door's credential sit apart from it and did not change | W/STREAMS/DECISIONS.md, entry stamped 2026-11-03 20:39 IST | null | e52ed7a5f7942ac836e55e0f9a73502b758554a29787703286a12035978bb6de |
