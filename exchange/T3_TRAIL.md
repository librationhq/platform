# T3_TRAIL — the T3 trail

This file is the T3 trail: the interim log 3_Engineering.md:2248 requires for each on-cliff action, giving its date, actor, cliff class and action. It is kept in this repository because, after rulings 68 and 82 (exchange/RULINGS_2026-09-24.md:293-296 and :785), the vault copy has no agent writer. The founder's act of 2026-10-31 that chose this home is recorded as row 20.

**Who writes it.** The accountable hand, through the landing ceremony: a row reaches main only inside a landed change. A maker may draft a row on its branch; the landing is what writes it.

**It only grows, and each row is chained to the one before.** Once on main, a row never changes and never moves. Each row carries the SHA-256 of the previous row. Check 6 of evals/check_landing.py refuses a range that changes the bytes this file had at its base (an edited, dropped, reordered or inserted row, or a header edit), deletes this file, breaks the chain, or touches a governed path without adding a row. evals/t3_trail.py is the verifier.

**The canonical bytes of a row.** One line: `| `, then the nine fields joined by ` | `, then ` |`, in UTF-8. A row's hash is the SHA-256 of those bytes without the line feed. A field is never empty, never starts or ends with a space and never holds a `|`; there is no escape, so a field that would need one is reworded. Lines end with LF only. Row 1's predecessor hash is the constant of 64 zeros.

**The fields.**
- seq: the row's position, counting from 1, with no gap.
- act date: the UTC date of the act, from its own record's stamp.
- captured: the UTC date the row was written, taken from `date -u` at writing. It is never earlier than the act date, nor than the previous row's captured date. A late row therefore shows both dates and is never backdated.
- actor: who acted. A founder act's actor begins with "the founder".
- cliff: the cliff number from 3_Engineering.md's E2.1 (:102-103), or genesis for row 1.
- act: one line, in the writer's own words.
- citation: a path:line or a commit on main (main:<sha>), or a W/ path.
- record: on a founder row, the cited loop-record hash (64 hex) or the explicit null, written null. On a self-approval, chain: followed by its convergence chain, items separated by semicolons. Otherwise n/a.
- prev: the SHA-256 of the previous row's canonical bytes.

**W/ paths.** A citation that begins W/ names the campaign's private record directory outside this repository. It is a locator only: cited by path, never reproduced here, and it confers no authority in this repository.

**Recomputing the chain with standard tools.** For the row on file line L (any row after row 1), its prev is the output of

    printf '%s' "$(sed -n "$((L-1))p" exchange/T3_TRAIL.md)" | shasum -a 256

(sha256sum works the same). Row 1's prev is 64 zeros. `python3 evals/t3_trail.py` checks the whole file and prints the row count and the last row's hash.

| seq | act date | captured | actor | cliff | act | citation | record | prev |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-10-31 | 2026-10-31 | the accountable hand (row drafted by maker 7026) | genesis | the trail is created in this repository with its verifier and check 6 of evals/check_landing.py | main:3_Engineering.md:2248 | n/a | 0000000000000000000000000000000000000000000000000000000000000000 |
| 2 | 2026-08-29 | 2026-10-31 | the founder (keyed by the hand) | 8 | the section 22 pins re-sealed to 631793ab | main:05002713 | null | 18acf71d24822bd660c7f8d55aa7ecb233f33dfad2938ae465597664bd62fc56 |
| 3 | 2026-09-24 | 2026-10-31 | the founder (enacting commit, keyed by the hand) | 8 | Vision Amendment 4 enacted | main:bd1f50a9, exchange/RULINGS_2026-09-24.md:1399-1469 | null | 42854adf66a831e676637718d55062f6f6c78066f8c0337e12e626640f8f3338 |
| 4 | 2026-09-24 | 2026-10-31 | the founder (enacting commit, keyed by the hand) | 8 | the section 22 pins re-sealed to ae2e290f | main:bd1f50a9, exchange/RULINGS_2026-09-24.md:1399-1469 | null | b6b20458c909cc85b4c2cced507e72dc0d32cbf470357b93b9abf97f3c1fa973 |
| 5 | 2026-09-24 | 2026-10-31 | the founder (enacting commit, keyed by the hand) | 8 | floors law 4 enacted | main:bd1f50a9, exchange/RULINGS_2026-09-24.md:1399-1469 | null | 3a053e906b05c8a880896a26b3dc51987efc9ea69dbf982e3e7226dd52a1a09a |
| 6 | 2026-09-24 | 2026-10-31 | the founder (vault commit, per the witness) | 8 | the master covenant entered in the vault | W/6319/witness-20261031/REPORT.md:180-183 (vault commit 15246b2, not opened, not verified) | null | ab1616af9a3a8402cc96363e575ed1acbee6215bd571dd3362362e2428f4ed5a |
| 7 | 2026-09-24 | 2026-10-31 | the founder (vault commit, per the witness) | 8 | the section 18 covenant pin and its seal row | W/6319/witness-20261031/REPORT.md:180-183 (vault commit 15246b2, not opened, not verified) | null | 41791faeed67bb38585dfdfe096d73438ace3192b065b845cad214bbfb35d329 |
| 8 | 2026-09-24 | 2026-10-31 | the founder (vault commit, per the witness) | 8 | the guard constant in the vault's verify-pins.sh | W/6319/witness-20261031/REPORT.md:180-183 (vault commit 15246b2, not opened, not verified) | null | b4cd56a68516177eddb7a469cbda4c652b5a61dd644f483889385b03987917f6 |
| 9 | 2026-10-25 | 2026-10-31 | the founder | 6 | A41: a standing autonomy directive, with a substitute founder deciding forks while he is away | W/6319/FOUNDER-DIRECTIVE-A41-FULL-AUTONOMY.md | null | 172084d65627409a48e034acc630d01e3aa02ff5fb248d2d312818de40b2d5a9 |
| 10 | 2026-10-29 | 2026-10-31 | the founder | 6 | A42.1: credentials for the CI door, the subscription token now and an API key later | W/6319/FOUNDER-DIRECTIVE-A42-UNBLOCK-AND-DELEGATE.md:12 | null | 555c5ccac6f4868d4ff03adc10d29ebc899a88191a69c3d9517a2926b17af1fd |
| 11 | 2026-10-29 | 2026-10-31 | the founder | 6 | A42.2: product tests against a live model permitted, under guardrails | W/6319/FOUNDER-DIRECTIVE-A42-UNBLOCK-AND-DELEGATE.md:13 | null | 8bec02fa2f1daaa9f72e04388ccf48291c0a9cddfefe1274dbb898bb66e336b1 |
| 12 | 2026-10-29 | 2026-10-31 | the founder | 6 | A42.3: a monthly spending cap on each key | W/6319/FOUNDER-DIRECTIVE-A42-UNBLOCK-AND-DELEGATE.md:14 | null | e7bd33f12eedb5b521bb530d26ad7898b83334a3d0f4dab72e3fd932a90b5094 |
| 13 | 2026-10-29 | 2026-10-31 | the founder | 6 | A42.10(a): root may fix a sealed comment once a measurement shows it false | W/6319/FOUNDER-DIRECTIVE-A42-UNBLOCK-AND-DELEGATE.md:23 | null | d182aad51a0828af41ede7360c5ab60a417521263ef4850c99c09b74eeee6ebf |
| 14 | 2026-10-29 | 2026-10-31 | the founder | 6 | A42.10(b): a substitute decision stands as final unless he objects within the window | W/6319/FOUNDER-DIRECTIVE-A42-UNBLOCK-AND-DELEGATE.md:24 | null | fac84be83f004543e494a2829e7801b99da7cdc3aa5fda65d891f74299a1e1b6 |
| 15 | 2026-10-29 | 2026-10-31 | the founder | 6 | A42.10(c): root may rebase, re-cut and order landings without asking | W/6319/FOUNDER-DIRECTIVE-A42-UNBLOCK-AND-DELEGATE.md:25 | null | bff24025e0de7af16eaa8906a4c64109e843d751b5e24a77c4abefec6e3e1d05 |
| 16 | 2026-10-29 | 2026-10-31 | the founder | 6 | A42.10(d): root may schedule or postpone North Star follow-up work | W/6319/FOUNDER-DIRECTIVE-A42-UNBLOCK-AND-DELEGATE.md:26 | null | 85057418964ce4ff2c857c569def0e2d1c2dd0f3bc537a40650921bcafca9525 |
| 17 | 2026-10-31 | 2026-10-31 | the founder | 6 | A43.3: the founder chose to make A41 lawful on main | W/6319/FOUNDER-RULINGS-A43-2026-10-31.md:15 | null | 3ea578e29221b73d4e55ff2eda33d8e5dc46da0e498db442b240fee2bb35f991 |
| 18 | 2026-10-31 | 2026-10-31 | the founder | 6 | A43.6: re-seal batch 1 named, which creates a standing re-seal class | W/6319/FOUNDER-RULINGS-A43-2026-10-31.md:23 | null | c1bd869040341be883bd8ffb7dd4903a6b486a941de9e2143f8e9e7477874512 |
| 19 | 2026-10-31 | 2026-10-31 | the founder | 6 | A43.18: root may update the founder's checkout from main and prune its worktree manifest | W/6319/FOUNDER-RULINGS-A43-2026-10-31.md:53 | null | b6c149e8365daba9d81da5363c7a7492b1a2d38add7a9ca72fa8bb7f16e160b4 |
| 20 | 2026-10-31 | 2026-10-31 | the founder | 8 | A43.21: the trail's writer and home named, an enforced chained ledger in this repository | W/6319/FOUNDER-RULINGS-A43-2026-10-31.md:70 | null | 55844bfdc6d9e178aab295d86bdfbb8fbf6c21f3dae3ee8104d8745f436fad5d |
| 21 | 2026-10-31 | 2026-10-31 | the founder | 6 | A43.22: a keeper's line to be added to A41 before it lands | W/6319/FOUNDER-RULINGS-A43-2026-10-31.md:79 | null | c17ab9c3c4f3d8783ebc42ec776fd460ca7f92bda90c1535913eb5f2dd3446d1 |
| 22 | 2026-10-31 | 2026-10-31 | the founder | 8 | A43.23: the standing re-seal class to be reconciled by amending E8.12 and check_pins | W/6319/FOUNDER-RULINGS-A43-2026-10-31.md:81 | null | 2054801d0731c0c188e5c52db277936045a6cdb0951266b4c63f161fdd9bc8d6 |
| 23 | 2026-10-31 | 2026-10-31 | the founder | 6 | credential set; class and reach: a subscription OAuth token for the CI door, repository secret CLAUDE_CODE_OAUTH_TOKEN, reaches model requests only | W/STREAMS/DECISIONS.md, entry stamped 2026-10-31 18:57 IST | null | 0c8a658a2fc138618446869f5c0f09548f849dd273d56f34758d49a23e16ba85 |
