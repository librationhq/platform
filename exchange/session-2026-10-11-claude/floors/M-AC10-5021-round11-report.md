*Saved verbatim by the orchestrating hand from maker 5021's round-11 SubagentHandback message (AC-10's package, fifth cut: door 5075's round 8 carried as its re-issue 8b; the dry run whole; the filled texts for the banner door; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 21:50 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5021: AC-10 round 11, the package's fifth cut at `<S>/5021/land/`. Branch unchanged at `dd03c699c`.

Dry run (b) now runs through to the read-back and the inserted-bytes line, with door 5075's round 8 carried as its re-issue 8b. All three controls refuse as intended, and every carried file passes the person-data guard. The package is ready for the banner door; what the hand fills at landing is at the end.

`<S>` = `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad`.

**State**
- W HEAD `dd03c699c6cd655817424d6db86c9a7ef0fd74cb`, porcelain 0, 0 containers named 5021.
- Nothing pushed, no fetch, no `gh` write, nothing in H, no module runs, no `cd` in any chain.
- Clock 21:44:50 → 21:47:40 IST.

**The re-issued report.** I read `DOOR-AC10-b-r8b-5075.md` whole: 124 lines, 11,315 bytes, sha256 `4f113008e4b714b3ea9bcd5df1aa25efe303c58f7d346b4af1461d52224804e2`.
- It ends `SAFE`. The person-data guard returns `[]`, with or without the trailer exemption.
- Its head note names the original `7df9dcfc…`.
- Its verdict is now at line 7, with the same words: "**Verdict: SAFE, and I sign `dd03c699c`.**"
- One walled name appears, at its line 15: the sparse-checkout exclusion list, names only.

## Changes, before → after (diffs in `land/dryrun11/*.r10-to-r11.diff`)

**Window** (`456529b6…` → `aff88f6a4d420a1f54062b465068c1fe324fe0ec5d09de0d21c42f98bc1bd618`; resolver unchanged, `84eeedcf…`)
- `CARRY_FIXED`:
  - before: `7df9dcfc3189b435a7642d2f3346ceb57cdaa9c21f3a419420c553444e680e5a $F/DOOR-AC10-b-r8-5075.md $ED SAFE`
  - after: `4f113008e4b714b3ea9bcd5df1aa25efe303c58f7d346b4af1461d52224804e2 $F/DOOR-AC10-b-r8b-5075.md $ED SAFE`
- The basename-collision list: `DOOR-AC10-b-r8-5075.md` → `DOOR-AC10-b-r8b-5075.md`.
- The header comment says the round-8 report is carried as its re-issue 8b, and why.
- Pins:
  - banner `ef067ac9…` → `37dca1b5156422880f45995b7a7738d114dfe8b7f744bde62666de495e8a39a1`;
  - entry `fa4becfa…` → `828c156278d886526b3389691918374363b73840e8318b88408ffc3676a6c6bb`;
  - message `91cb73dc…` → `b20064314af643f16fe4301ca8782d50d20f53840f5c310f3ef459f15cd02b04`;
  - doors README `019e500b…` → `6621d0f302cc3c95401791b41f3e780168b4ca7f88e4443b4befb2833cc40bac`;
  - makers README unchanged, `f8f82d2d…`.

**Message**, round 8 line:
- Before: `door 5075 (evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r8-5075.md) "**Verdict: SAFE, and I sign `dd03c699c`.**" (:5)`
- After: `door 5075 (evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r8b-5075.md, its round-8 report re-issued with the GitHub SSH remote described rather than spelled) "**Verdict: SAFE, and I sign `dd03c699c`.**" (:7)`

**Banner**
- `door 5075 in `evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r8-5075.md` SAFE.` → `…/DOOR-AC10-b-r8b-5075.md` SAFE.`
- Wrapped: 65 lines, longest 78, 0 bad, under three sets of fills.

**Entry** (one correction found while re-reading)
- "Doors 5074 (ordinary) and 5075 (bypass and ruling 123) read rounds 1 to 7:" → "…read rounds 1 to 8:". Both doors read round 8.

**Doors README**
- The row: `DOOR-AC10-b-r8-5075.md` | door 5075, round 8 | … | SAFE | `7df9dcfc3189b435` → `DOOR-AC10-b-r8b-5075.md` | door 5075, round 8, re-issued as 8b | … | SAFE | `4f113008e4b714b3`.
- New paragraph: "**Door 5075's round 8 is carried as its re-issue, 8b.**"
  - `DOOR-AC10-b-r8b-5075.md` is the same report with the three literal spellings of the GitHub SSH remote written descriptively, and its own dated head note says so and names the original.
  - The original (sha256 `7df9dcfc3189b435a7642d2f3346ceb57cdaa9c21f3a419420c553444e680e5a`) stays in the session's records as history and is not carried. The person-data guard reads that user-at-host spelling as an email address, and it applies to every file under `evidence/`.
  - The verdict, the signature of `dd03c699c`, the RULING 123 line and the last line are the same words in both.
- The person-data line adds "For door 5075's round 8b it returned `[]`."

## Dry run (b), whole

On the `0c39ea2ea` stand-in (`659efeedd` plus the rulings file; local, never pushed).
- Inputs:
  - `DOOR_5074_R8=…/floors/DOOR-AC10-a-r8-5074.md` and `MAKER_R9=…/floors/M-AC10-5021-round9-report.md`, the real ones;
  - `BANNER_DOOR=…/floors/DOOR-AC10-a-r4-5074.md`, a stand-in, because the banner door has not run. Its path appears in the inserted banner below only for that reason.
- Exit 0. `<L>` = `<S>/5021/land`.
```
  origin: <L>/stand/github.com/librationhq/platform.git — a real run would REFUSE it (anchored: ^(https://github\.com/|git@github\.com:)librationhq/platform(\.git)?$); a dry run goes on
  push: <L>/stand/github.com/librationhq/platform.git — a real run would REFUSE them; a dry run goes on
  rule 36: 17 cited lines open as cited, on main at this base
exchange/CHECKER_CHANGES.md hunk 1: ours 34 lines, theirs 245 lines -> 280 lines
  map Total: main's | **Total** | **65** | **92** | **233** | **64** | **52** | | unit's kept: | **Total** | **65** | **95** | **234** | **64** | **52** |
ARCHITECTURE_MAP.md hunk 1: ours 2 lines, theirs 2 lines -> 3 lines
packages/spine/tests/test_migrations.py hunk 1: ours 18 lines, theirs 79 lines -> 97 lines
packages/spine/tests/test_migrations.py hunk 2: ours 4 lines, theirs 12 lines -> 16 lines
packages/spine/tests/test_migrations.py hunk 3: ours 6 lines, theirs 22 lines -> 29 lines
  anchor: main's assertion dropped:                 for s in stripped), 107,
packages/spine/tests/test_migrations.py hunk 4: ours 5 lines, theirs 12 lines -> 14 lines
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
  = tip's blob: db/apply_harness.py
  = tip's blob: db/migrations/0130_an_ambiguous_send_reconciles_or_resends.sql
  = tip's blob: design/console/DESIGN.md
  = tip's blob: exchange/PROVISIONAL_SETTINGS.md
  = tip's blob: packages/spine/notify/restore_reach.py
  = tip's blob: packages/spine/notify/send.py
  = tip's blob: packages/spine/tests/delivery_receipt_model.py
  = tip's blob: packages/spine/tests/test_ac10_crash_replay.py
  = tip's blob: packages/spine/tests/test_delivery_receipt_matrix.py
  = tip's blob: packages/spine/tests/test_journey_3_recipient_guided.py
  = tip's blob: packages/spine/tests/test_journey_4_maintainer_recovers.py
  = tip's blob: packages/spine/tests/test_send_worker.py
  = tip's blob: packages/spine/tests/test_workorder.py
  = tip's blob: packages/spine/worker.py
  = tip's blob: tools/stranger_sources.json
  = tip's blob: web/src/console/lexicon.ts
  register: HEAD's 196398 bytes are a byte-prefix; the tail is the branch's entry byte for byte (246 lines, 58751 bytes)
  test_migrations.py: one ALWAYS assertion, stripped), 110, — the measured count over 130 migrations (0001–0130) is 110
  ALLOWED_WEAKENINGS: 65 keys, no duplicate, 0129 and 0130 each once
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-a-r6-5074.md  e03722c6b1e70824  pii []  ends SAFE
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-a-r7-5074.md  d066b7315084c08c  pii []  ends REFUSED
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-a-r8-5074.md  96e8dbdbb10e6a8c  pii []  ends SAFE
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r6-5075.md  efd9a258b901d098  pii []  ends SAFE
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r7-5075.md  60a4d556322226e4  pii ['email'] (the trailer address only)  ends SAFE
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r8b-5075.md  4f113008e4b714b3  pii []  ends SAFE
  carried: evidence/doors/ac10-2026-10-13/README.md  41e6676892cd98a2  pii []
  carried: evidence/makers/ac10-2026-10-13/M-AC10-5021-round6-report.md  d20dec9e05588f01  pii []
  carried: evidence/makers/ac10-2026-10-13/M-AC10-5021-round7-report.md  a59862d2b5842e07  pii ['email'] (the trailer address only)
  carried: evidence/makers/ac10-2026-10-13/M-AC10-5021-round8-report.md  af462546aa077192  pii []
  carried: evidence/makers/ac10-2026-10-13/M-AC10-5021-round9-report.md  93fe5a8d20537086  pii []
  carried: evidence/makers/ac10-2026-10-13/README.md  e92bd5331ed9f192  pii []
  staged: 31 paths = 19 branch-side + 12 carried records; the working tree equals the index
banner inserted directly under the Now anchor at fix_plan.md line 19 (65 lines + 1 blank, longest 78; no line opens with a number, a list marker, a heading or a quote; person-data [] for the banner and the entry), above: > **⟢ 2026-10-12 · THE RI HARDENER NAMES ITS CATALOGS AND PI
the entry appended to session/HANDOFF_LOG.md after its line 1621: ## 2026-10-13 — product landing: an ambiguous send reconciles or resends once, and a kille
=== read-back (DRY RUN: in the temporary clone) ===
  fix_plan: +66 -0   log: +6 -0   (removed must be 0)
  residue: 33 lines (the staged branch-side files and carried records + fix_plan + log), as expected
  inserted bytes: fix_plan.md block sha256 a35c0e1ce7d1735f, log entry sha256 a9fb17c54c96f725
diff --git a/fix_plan.md b/fix_plan.md
index 2aaa958c7..71f36dcc9 100644
--- a/fix_plan.md
+++ b/fix_plan.md
@@ -18,0 +19,66 @@ sorted; checked items are pruned once their proof is in the record.*
+> **⟢ 2026-10-13 · A KILLED SEND IS RECOVERED BY THE BEAT, AND AN AMBIGUOUS
+> SEND RECONCILES OR RESENDS ONCE (AC-10).** WHAT IT IS, IN THE UNIT'S OWN
+> WORDS. Its witness, `packages/spine/tests/test_ac10_crash_replay.py`, opens:
+> "AC-10 — a worker killed at each of the five kill points, on both governed
+> wires, and the recovery that must follow"; its migration,
+> `db/migrations/0130_an_ambiguous_send_reconciles_or_resends.sql`, is headed
+> "AN AMBIGUOUS SEND RECONCILES OR RESENDS ONCE". The beat's dispatch organ
+> (`worker._dispatch`) now resumes a notice left `dispatching` that no row has
+> moved for PS-104's PROVISIONAL 60 s, calls a row stranded `sending` that
+> long `outcome_ambiguous`, and reconciles each ambiguous row from the
+> provider's message list onto its own channel's accept rung, or, when its
+> reconciliation window of 15 minutes passes with no evidence, resends it
+> once, sealed `delivery.resent_on_ambiguity` (PS-105, PROVISIONAL); a row
+> still ambiguous after its one resend opens a last-inch task under the reason
+> `outcome_unknown` (ruling 131), whose operator sentence is a DRAFT the
+> console renders raw until he seats one. The migration holds in the schema,
+> for the owner and `spine_app` alike, one resend per row, a resend only while
+> its notice may still be served, its seal, kept by its own guard, and a
+> reconcile only onto the row's own channel's rung; the window and the
+> provider evidence are the code's alone, and its header names the ceilings,
+> among them that a table owner or a superuser can disable any of it. THE
+> FLOOR TABLE. The witness walks 1,000 rows, five kill points by two channels
+> by 100 seeded trials (SEED 20261011); in the maker's runs and in each door's
+> runs of rounds five and six, the outcomes were: 400 rows driven once, 301
+> resent once with the provider never having had the message, 151 reconciled
+> from the provider's message list, and 148 resent with the duplicate visible
+> and linked; no row read FAILED. WHAT IT DOES NOT DO, AS THE CODE NAMES IT.
+> The ratified floor's sealed matrix, twelve durable boundaries by 250, is
+> SEALED — PENDING: the harness walks the five kill points only. The
+> notice-level rail above every intent is not walked: a death after
+> `claim_for_send` leaves the outbox item `claimed`, and one after
+> `proceed_to_wire` leaves it `executed` with the notice `approved`. The
+> reconcile asks the provider's list once per ambiguous row per beat, with no
+> cap and no timeout (latent, since no product adapter has a list), and stamps
+> `accepted_at` at the reconcile, later than the provider's own accept. A row
+> a foreign trigger refuses is counted `refused_other` and said at ERROR on
+> every beat, and it never counts as a closed channel, so no task opens from
+> it. THE NUMBERS. The migration is 0130 and the register entry is 33, because
+> HARDENER-1 holds 0129 and 32 on main; the comment-stripped ENABLE ALWAYS
+> anchor is 110, measured over the merged corpus as main's 107 and the
+> migration's three. THE DOORS. The ordinary door, door 5074, and the bypass
+> and ruling-123 door, door 5075, read rounds one to eight. Door 5074 refused
+> round one and door 5075 round two, and both then signed every round through
+> round six: round six `evidence/doors/ac10-2026-10-13/DOOR-AC10-a-r6-5074.md`
+> SAFE and `evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r6-5075.md` SAFE, the
+> latter signing both journey re-bindings under ruling 123. In round seven
+> door 5075 signed, `evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r7-5075.md`
+> SAFE, and door 5074 refused,
+> `evidence/doors/ac10-2026-10-13/DOOR-AC10-a-r7-5074.md`, its B1 headed "The
+> landing window's origin check is not the hand's decision, and as built it
+> admits a non-GitHub remote." The window was cured in this package's third
+> cut, and in round eight both doors signed `dd03c699c`: door 5074 in
+> `evidence/doors/ac10-2026-10-13/DOOR-AC10-a-r8-5074.md` SAFE, and door 5075
+> in `evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r8b-5075.md` SAFE. The six
+> reports are carried with this landing under rule 38, the refusal as history,
+> beside maker 5021's reports of rounds six to nine under
+> `evidence/makers/ac10-2026-10-13/`; the banner door's report is
+> `exchange/session-2026-10-11-claude/floors/DOOR-AC10-a-r4-5074.md`, a file
+> not on main. A MERGED STATE. This landing is main at its base merged with
+> `claude/ac10-crash-5021` at `dd03c699c`: the register, the map and
+> `test_migrations.py` resolved by one rule, both sides whole and main's
+> first, keeping the one ALWAYS assertion measured on the merged corpus, and
+> the map regenerated. The branch alone fails `test_migrations` by
+> construction. WHAT DOES NOT CHANGE. No sealed file, no ledger row, no
+> activation, no real wire.
+
diff --git a/session/HANDOFF_LOG.md b/session/HANDOFF_LOG.md
index 4107a420e..a8d9dc249 100644
--- a/session/HANDOFF_LOG.md
+++ b/session/HANDOFF_LOG.md
@@ -1621,0 +1622,6 @@ State of the wave at this entry's freeze (15:14:20 IST), from the frozen registe
+
+## 2026-10-13 — product landing: an ambiguous send reconciles or resends once, and a killed send is recovered by the beat (AC-10)
+
+AC-10 lands as a merged state: main at this landing's base merged with `claude/ac10-crash-5021` at `dd03c699c` (37 commits by maker 5021, 19 files, +2819 −43 against `a2eed0dfb`), the register, the map and `test_migrations.py` resolved by one rule (both sides whole, main's first, one ENABLE ALWAYS assertion), and the map regenerated. It adds migration 0130 (`0130_an_ambiguous_send_reconciles_or_resends.sql`; HARDENER-1 holds 0129), whose trigger holds one resend per row, only while its notice may still be served, with its seal kept, and a reconcile only onto the row's own channel's rung; the beat's dispatch organ resumes a stranded notice, calls a row stranded `sending` past PS-104's PROVISIONAL 60 s `outcome_ambiguous`, reconciles it from the provider's list or resends it once after the 15-minute window (PS-105, PROVISIONAL), and a row still ambiguous after that opens a last-inch task under `outcome_unknown` (ruling 131). Its witness `test_ac10_crash_replay` walks 1,000 seeded rows (five kill points, two channels, 100 trials): 400 driven once, 301 resent once, 151 reconciled, 148 resent with the duplicate visible and linked, none FAILED; the sealed twelve-boundary matrix stays SEALED — PENDING, and the notice-level rail above every intent is not walked. The register entry is numbered 33 (HARDENER-1 holds 32), and the ALWAYS anchor is 110, measured over the merged corpus.
+
+Basis: founder 2026-10-11 — ruling 242 (`exchange/RULINGS_2026-10-11.md:33`; AC-10 is the tenth of the sixteen floors, `exchange/MERGED_FLOORS_PROPOSAL.md:62`), landed under his general delegation of 2026-10-13 (rulings 265 and 276, `exchange/RULINGS_2026-10-13.md:21` and `:51`), on ruling 13's three conditions (`exchange/RULINGS_2026-09-12.md:262`); the number 0130 is the hand's under ruling 259, class 7, and the instrument changes stand under rulings 64, 89, 123 and 235. Doors 5074 (ordinary) and 5075 (bypass and ruling 123) read rounds 1 to 8: 5074 refused round 1 and 5075 refused round 2, and both signed rounds 3 to 6; door 5075 signed round 7; door 5074 refused round 7 on the landing window's origin check; both signed round 8 at `dd03c699c`. Under rule 38 the door reports of rounds 6 to 8 are carried under `evidence/doors/ac10-2026-10-13/`, the round-7 refusal as history, and maker 5021's reports of rounds 6 to 9 under `evidence/makers/ac10-2026-10-13/`; the banner door's report is named in the banner, a file not on main. The landing message carries every ruling it cites with its line.
DRY RUN — every refusal passed (the origin as printed above); the merge, the carry, the banner and the entry were made and read back in a temporary clone (deleted); <clone> was not written
```
No `dry.*` directory is left, and the stand-in's porcelain is 0.

## Controls, re-run

The first two are real runs in a throwaway `--shared` copy (fetch URL `https://github.com/librationhq/platform.git`), deleted after. Each refused before any write, with porcelain 0.

| Control | Setup | Exit | Output |
|---|---|---|---|
| Push URL to a mirror | `remote.origin.pushurl` set to a mirror | 1 | `REFUSE: a push URL of origin is not the GitHub remote: https://mirror.example.org/github.com/librationhq/platform.git` |
| `pushInsteadOf` | `url.https://mirror.example.org/.pushInsteadOf https://github.com/`; `get-url --push` printed `https://mirror.example.org/librationhq/platform.git` | 1 | `REFUSE: a push URL of origin is not the GitHub remote: https://mirror.example.org/librationhq/platform.git` |
| Signing report not SAFE (dry run) | `DOOR_5074_R8` set to the round-7 refusal | 1 | `REFUSE: the report does not end SAFE: exchange/session-2026-10-11-claude/floors/DOOR-AC10-a-r7-5074.md` |

## Checks
- `check_landing.py --message` on the filled message: exit 0. It printed the basis "founder 2026-10-11 · ruling 242 (exchange/RULINGS_2026-10-11.md:33 — …", ending "(doors 5074 and 5075 at dd03c699c, carried under evidence/doors/ac10-2026-10-13/) …".
- `git interpret-trailers --parse`: exactly `Landing-Basis:`, `Claude-Session:` and `Co-Authored-By:`.
- **Person-data, over every carried file** in H, with the trailer address set aside in brackets:
  - r6 a `[]`, r6 b `[]`, r7 a `[]`, r8 a `[]`, **r8b `[]`**, M6 `[]`, M8 `[]`, M9 `[]`;
  - r7 b `['email']` (`[]`), M7 `['email']` (`[]`).
- **Person-data, over the texts:** both filled READMEs `[]`, filled banner `[]`, entry `[]`, filled message `['email']` (the trailer only).

## `land/filled/`, refreshed for the banner door

| sha256 | bytes | file | placeholders left |
|---|---|---|---|
| `06e86d1303e648f6bcb08d10cb0566ca7cfe6bcbd9aab0e0c428f1c4b160b7cf` | 14443 | `land-msg-ac10.filled.txt` | `__BASE_SHA__` |
| `bc6654fa4ca2b966406e58e9f33b268479b2b4c3a26df5caa02f6f737411241e` | 4598 | `banner-ac10.filled.txt` | `__BANNER_DOOR__` |
| `41e6676892cd98a2e4b0cee503402074fd00723270d1288a246023aa314f11b1` | 5838 | `README-doors-ac10.filled.md` | none |
| `e92bd5331ed9f192449b781c16af9fee2e50ca53d0128aa0092ae4ade298e5bb` | 3544 | `README-makers-ac10.filled.md` | none |

- `__DOOR_5074_R8__` is filled with `evidence/doors/ac10-2026-10-13/DOOR-AC10-a-r8-5074.md`.
- `__MAKER_R9__` is filled with `M-AC10-5021-round9-report.md`.
- The READMEs are filled as the window fills them. Their sha256/16 equal the dry run's `carried:` lines (`41e6676892cd98a2`, `e92bd5331ed9f192`).
- The entry has no placeholders: the banner door reads `land/log-entry-landing-ac10.txt` (`828c1562…`) as it is.

## SUMS (`land/SUMS-ac10.txt`, 41 lines)
- The 19 branch-side files at `dd03c699c`: unchanged.
- The eight fixed records: r6 a `e03722c6…`, r6 b `efd9a258…`, r7 a `d066b731…`, r7 b `60a4d556…`, **r8b `4f113008e4b714b3ea9bcd5df1aa25efe303c58f7d346b4af1461d52224804e2`**, M6 `d20dec9e…`, M7 `a59862d2…`, M8 `af462546…`.
- The two inputs as saved: r8 a `96e8dbdb…`, M9 `93fe5a8d…`.
- The package: message `b2006431…`, banner `37dca1b5…`, entry `828c1562…`, READMEs `6621d0f3…` and `f8f82d2d…`, window `aff88f6a…`, resolver `84eeedcf…`.
- The four filled texts, as in the table above.

The round-10 copies are kept in `land/round10/`.

## What the hand fills at landing
- **`EXPECT_BASE`** and **`__BASE_SHA__`** in `land-msg-ac10.filled.txt`: main's 9-hex sha once MB-1 (and #328) have landed. The window refuses unless HEAD, the remote's `main` and the message's base sentence agree. It also refuses unless the 2026-10-13 rulings file is on main at `475970897b525c61…`, main's last migration is 0129, and main holds no register entry 33.
- **`BANNER_DOOR`**: the banner door's report path in H, ending SAFE. The window fills `__BANNER_DOOR__` in the banner.
- **`DOOR_5074_R8=exchange/session-2026-10-11-claude/floors/DOOR-AC10-a-r8-5074.md`** and **`MAKER_R9=exchange/session-2026-10-11-claude/floors/M-AC10-5021-round9-report.md`**, already checked by the window: both exist; the door's ends SAFE.
- **The real run** is made in a fresh landing clone whose fetch and push URLs are both GitHub's. Then the gate runs: `scripts/land.sh <filled message>`, from that clone.

**Doors owed:** the banner door on `land/filled/` plus the entry, and then the records door at the pull request.

dd03c699c6cd655817424d6db86c9a7ef0fd74cb
