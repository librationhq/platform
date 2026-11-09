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
| 9 | 2026-10-25 | 2026-11-09 | the founder | 6 | A41: his standing order for autonomy in his absence, under which a stand-in for him settles each fork | W/6319/FOUNDER-DIRECTIVE-A41-FULL-AUTONOMY.md | null | 3a059fd243c0eb8eb64806c1bdd130395f768ded4f507d4ae126b77dbb01e543 |
| 10 | 2026-10-29 | 2026-11-09 | the founder | 6 | A42.1: credentials for the CI door, the subscription token now and an API key later | W/6319/FOUNDER-DIRECTIVE-A42-UNBLOCK-AND-DELEGATE.md:12 | null | 154cc987cd55cea7e36f8272d5cf7b32bf08d721d4a7c9cc2d63512b657cf701 |
| 11 | 2026-10-29 | 2026-11-09 | the founder | 6 | A42.2: product tests against a live model permitted, under guardrails | W/6319/FOUNDER-DIRECTIVE-A42-UNBLOCK-AND-DELEGATE.md:13 | null | 9f95914545d651ed014a94dc68bf03ec4059141f1e1365bf93b739ba81e5eea9 |
| 12 | 2026-10-29 | 2026-11-09 | the founder | 6 | A42.3: a monthly spending cap on each key | W/6319/FOUNDER-DIRECTIVE-A42-UNBLOCK-AND-DELEGATE.md:14 | null | 16513705c96d8a280d8780fbcbbb761af522aee790e40b5f2c05580754725c5e |
| 13 | 2026-10-29 | 2026-11-09 | the founder | 6 | A42.10(a): root may fix a sealed comment once a measurement shows it false | W/6319/FOUNDER-DIRECTIVE-A42-UNBLOCK-AND-DELEGATE.md:22 | null | b976d9d32cfda2bcf75cb3604ecd8449025415a6c12b386381c5a05169fa29e5 |
| 14 | 2026-10-29 | 2026-11-09 | the founder | 6 | A42.10(b): a ruling by the stand-in founder becomes final if he lets the time to object to it run out | W/6319/FOUNDER-DIRECTIVE-A42-UNBLOCK-AND-DELEGATE.md:23 | null | 496a85a969e2cac7d1232928f4efb54fd4c8e158e17ecdc8dbaea50f2624b8cf |
| 15 | 2026-10-29 | 2026-11-09 | the founder | 6 | A42.10(c): root may rebase, re-cut and order landings without asking | W/6319/FOUNDER-DIRECTIVE-A42-UNBLOCK-AND-DELEGATE.md:24 | null | 457d188b86e28416915e48277eda4607867cf53df26d05a74d81770f8af5d7d9 |
| 16 | 2026-10-29 | 2026-11-09 | the founder | 6 | A42.10(d): root may schedule or postpone North Star follow-up work | W/6319/FOUNDER-DIRECTIVE-A42-UNBLOCK-AND-DELEGATE.md:25 | null | 8297a4f88b6f925bbc7bd82befb030b83551725662886ec10327a29fc2ce363b |
| 17 | 2026-10-31 | 2026-11-09 | the founder | 6 | A43.3: the founder chose to make A41 lawful on main | W/6319/FOUNDER-RULINGS-A43-2026-10-31.md:15 | null | e5aed29281166b61bcfb007b2b39976820e7066a28af21e5c9dca01127a0e211 |
| 18 | 2026-10-31 | 2026-11-09 | the founder | 6 | A43.6: re-seal batch 1 named, and with it a class of re-seals that stands | W/6319/FOUNDER-RULINGS-A43-2026-10-31.md:23 | null | 0832d7f4b25e46b86b43821dae7c5b1f495e1ec1107a2f88c0c19c06aa328682 |
| 19 | 2026-10-31 | 2026-11-09 | the founder | 6 | A43.18: root may update the founder's checkout from main and prune its worktree manifest | W/6319/FOUNDER-RULINGS-A43-2026-10-31.md:53 | null | f24edcaa9f3f8666523a7affe86bfb89687a295b202dcd18b8a0269f0868a0c4 |
| 20 | 2026-10-31 | 2026-11-09 | the founder | 8 | A43.21: who writes the trail and where it lives decided: an enforced chained ledger in this repository | W/6319/FOUNDER-RULINGS-A43-2026-10-31.md:70 | null | 833cb32822681191cbb4f547dfb4b86a38aa3d4150da550b00c3540a6f271f55 |
| 21 | 2026-10-31 | 2026-11-09 | the founder | 6 | A43.22: a keeper's line to be added to A41 before it lands | W/6319/FOUNDER-RULINGS-A43-2026-10-31.md:79 | null | b82b2689a115ff2f2d4fb323ba76ebd15c00a144d0d23ed8d8209a4935535e33 |
| 22 | 2026-10-31 | 2026-11-09 | the founder | 8 | A43.23: that class of re-seals to be reconciled through an amendment to E8.12 and to check_pins | W/6319/FOUNDER-RULINGS-A43-2026-10-31.md:81 | null | 53815b059d124d43d6a70267c351f14bd40d98050729f5022d4d4cc568fa4ac0 |
| 23 | 2026-10-31 | 2026-11-09 | the founder | 6 | credential set; class and reach: a subscription OAuth token for the CI door, repository secret CLAUDE_CODE_OAUTH_TOKEN, reaches model requests only | W/STREAMS/DECISIONS.md, entry stamped 2026-10-31 18:57 IST | null | 4baea0d2d8cabdf07a40c077c0a1eefe4039b74fe501a99fc8b420b820096a83 |
| 24 | 2026-11-01 | 2026-11-09 | the founder | 6 | A44.1: one red local leg, a state-spec timeout and nothing else, may be answered by CI's green run on the pull request, for a bounded time | W/6319/FOUNDER-RULINGS-A44-2026-11-01.md:5 | null | 154e5e4d57d908fcdd329dcf05d7233e80bab3a3af45d6ddc700dba14fb6186e |
| 25 | 2026-11-01 | 2026-11-09 | the founder | 6 | A44.3: a restart of the container app by root, when no container is up, counts as routine | W/6319/FOUNDER-RULINGS-A44-2026-11-01.md:9 | null | 2e29e4ddd422f7a2bc4fdc28771a88a0c8e14df2b8ea47dc7ce82fa4365e5e7f |
| 26 | 2026-11-03 | 2026-11-09 | the accountable hand (pull request 352) | 6 | the rulings file holding rulings 315-324 landed on main, before check 6 existed and so with no row of its own | main:ead2fdcb2 | n/a | ef8f4f3f1ff54d05d18b72440e9e2015fd2da1d7d290ec2e5195f4f3cd3547fd |
| 27 | 2026-11-03 | 2026-11-09 | the founder | 6 | A46.1: the A44.1 exception continues for runs that widen to the full gate, until the local state-spec leg fits its limit | W/6319/FOUNDER-RULINGS-A46-2026-11-03.md:5 | null | 642c1146337aa5620fc6de9b0e851c0324108d3bb5d7997a8590393840d4fd50 |
| 28 | 2026-11-03 | 2026-11-09 | the founder (applied by the hand) | 6 | A46.2: the hand's standing instructions re-written to name the fleet's new model and effort, and nothing else in them | W/6319/FOUNDER-RULINGS-A46-2026-11-03.md:14 | null | 7542cb7d7b57f3083c53ae281386e3eedb2936dadaa3fc325e2feed5a4e98522 |
| 29 | 2026-11-03 | 2026-11-09 | the founder | 6 | A47.1: a substitute founder now rules on the second door refusal of a unit outside the matters the founder keeps for himself, one more cure or parked, open to his reversal for a week; those matters stay with him | W/6319/FOUNDER-RULINGS-A47-2026-11-03.md:5 | null | f4be5144753b6a3d818f4c2bddfc99a4c01fdb33d844bf3bf671d5d64744fa2a |
| 30 | 2026-11-03 | 2026-11-09 | the founder (applied by the hand) | 6 | A47.8: a one-time exception under which root itself wrote a named set of allow-rules, environment lines and one start hook into the harness settings | W/6319/FOUNDER-RULINGS-A47-2026-11-03.md:33 | null | 7a9aab2f5633f4cc76d94266a255fd9a9331a9dd9ce9d4f79bb6d5f74c19b61e |
| 31 | 2026-11-03 | 2026-11-09 | the founder | 6 | the session moved to a different Claude account of his, replacing the earlier account's pool; class and reach: the Claude login under which the session and its fleet run; git, gh and the CI door's credential sit apart from it and did not change | W/STREAMS/DECISIONS.md, entry stamped 2026-11-03 20:39 IST | null | f29c7239ca5cbf882df0c3f06e6c4d2b3414868963deb990aaa0efbb90344ad7 |
