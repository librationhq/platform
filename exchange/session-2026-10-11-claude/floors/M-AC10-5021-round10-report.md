*Saved verbatim by the orchestrating hand from maker 5021's round-10 SubagentHandback message (AC-10's package, fourth cut: the push-URL check, both doors at `dd03c699c` in the basis, the filled texts; the carry of door 5075's round-8 report refused by the person-data guard on a literal SSH remote; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 21:42 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. The hand's decision: option 1 — door 5075 re-issues its round-8 text with the remote described, saved as round 8b and carried in place of the original.*

MAKER 5021: AC-10 round 10, the package's fourth cut at `<S>/5021/land/`. Branch unchanged at `dd03c699c`.

**The package cannot land yet.** Carrying door 5075's round-8 report byte for byte fails the person-data guard:
- Lines 30 and 36 of `DOOR-AC10-b-r8-5075.md` spell the GitHub SSH remote literally (user `git` at host `github.com`). `pii.non_fictional_pii` reads that as an email address, and it is not the one address `_COMMIT_TRAILER` admits under `evidence/`.
- No tracked file on `659efeedd` contains that spelling.
- So the window refuses to stage the file. The gate's `test_fictional_register` and CI's `check_landing.py` check 5 would refuse it the same way.
- Everything else in the round is done.

The decision on that one record is yours; options are at the end.

`<S>` = `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad`.

**State**
- W HEAD `dd03c699c6cd655817424d6db86c9a7ef0fd74cb`, porcelain 0, 0 containers named 5021.
- Nothing pushed, no fetch, no `gh` write, nothing in H, no module runs, no `cd` in any chain.
- Clock 21:35:49 → 21:40:49 IST.
- I read both round-8 reports whole. 5074 r8 ends SAFE, with A-r8-1. 5075 r8 ends SAFE; its line 5 reads "**Verdict: SAFE, and I sign `dd03c699c`.**"; it has A1 and A2.

## 1. The push URL (5074's A-r8-1; 5075's round-8 A2)

Added right after the fetch-URL check:
```
PUSH_URLS="$(git remote get-url --push --all origin)"
PUSH_BAD="$(grep -Ev "$GITHUB_ORIGIN" <<< "$PUSH_URLS" || true)"
if [ -n "$DRY_RUN" ]; then
  echo "  push: $(tr '\n' ' ' <<< "$PUSH_URLS")— a real run would $( [ -z "$PUSH_BAD" ] && echo PASS || echo REFUSE ) them; a dry run goes on"
else
  [ -z "$PUSH_BAD" ] || { echo "REFUSE: a push URL of origin is not the GitHub remote: $(tr '\n' ' ' <<< "$PUSH_BAD")"; exit 1; }
fi
```
`get-url --push` expands `pushInsteadOf`, measured below.

**Controls** (real runs in a throwaway `--shared` copy, deleted after; each refused before any write, porcelain 0):

| Control | Setup | Exit | Output |
|---|---|---|---|
| push URL to a mirror | fetch URL `https://github.com/librationhq/platform.git`, `remote.origin.pushurl` = `https://mirror.example.org/github.com/librationhq/platform.git` | 1 | `REFUSE: a push URL of origin is not the GitHub remote: https://mirror.example.org/github.com/librationhq/platform.git` |
| `pushInsteadOf` | `url.https://mirror.example.org/.pushInsteadOf https://github.com/`; `get-url --push` printed `https://mirror.example.org/librationhq/platform.git` | 1 | `REFUSE: a push URL of origin is not the GitHub remote: https://mirror.example.org/librationhq/platform.git` |
| fetch URL to a mirror | origin `https://mirror.example.org/github.com/librationhq/platform.git` | 1 | `REFUSE: origin is not the GitHub remote: https://mirror.example.org/github.com/librationhq/platform.git` |
| local-path origin | origin `<S>/5021/land/stand/github.com/librationhq/platform.git` | 1 | `REFUSE: origin is not the GitHub remote: <S>/5021/land/stand/github.com/librationhq/platform.git` |
| wrong SHA (dry) | `EXPECT_BASE=659efeedd` on the `0c39ea2ea` stand-in | 1 | `REFUSE: HEAD 0c39ea2ea != 659efeedd` |
| signing report not SAFE (dry) | `DOOR_5074_R8` set to the round-7 refusal | 1 | `REFUSE: the report does not end SAFE: exchange/session-2026-10-11-claude/floors/DOOR-AC10-a-r7-5074.md` |

## 2. Basis and texts, before → after (full diffs in `land/dryrun10/*.r9-to-r10.diff`)

**Message** (`686cf058…` → `91cb73dce71f07181a7645ecbc1776fff42cc9fb7318daf8641cca379d7af7c3`)
- **Basis parenthesis:** "(door 5075 at 436acf0de and door 5074 at dd03c699c, carried under evidence/doors/ac10-2026-10-13/)" → "**(doors 5074 and 5075 at dd03c699c, carried under evidence/doors/ac10-2026-10-13/)**".
- "read rounds 1 to 7, and door 5074 round 8:" → "read rounds 1 to 8:".
- **Round 8 line:**
  - before: "- round 8, door 5074 alone, on dd03c699c and the package's third cut, which cures its round-7 B1 (…): __DOOR_5074_R8__."
  - after: "- round 8, on dd03c699c and the package's third cut, which cures door 5074's round-7 B1 (…): door 5074 (__DOOR_5074_R8__) "**Verdict: SAFE.**"; door 5075 (evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r8-5075.md) "**Verdict: SAFE, and I sign `dd03c699c`.**" (:5), and on ruling 123 "— NO"."
- **Records paragraph:**
  - "door 5074's round-8 report named above (SAFE)" → "the two round-8 reports named above (SAFE)";
  - "The signing reports are door 5075's round 7 and door 5074's round 8. … these eleven" → "The signing reports are the two doors' round-8 reports, both at dd03c699c. … these twelve".
- **Advisories, one line added:**
  - 5074's A-r8-1 and 5075's round-8 A2 are taken (the push URLs);
  - 5075's round-8 A1 is left as named: a resolver refusal leaves the clone half-resolved, and the hand discards that clone.

**Banner** (`9cd4f164…` → `ef067ac988512c4d0f7cf99351dd702544ca5c475b8746c512d8334decd8113a`; 65 wrapped lines, longest 78, 0 bad under three sets of fills)
- "read rounds one to seven" → "read rounds one to eight".
- Before: "…and door 5074's round eight, `__DOOR_5074_R8__`, signs it SAFE. The five reports are carried…"
- After: "…and in round eight both doors signed `dd03c699c`: door 5074 in `__DOOR_5074_R8__` SAFE, and door 5075 in `evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r8-5075.md` SAFE. The six reports are carried…"

**Entry** (`ce75c09b…` → `fa4becfaf63299908ebfaac7908ff5b12c46514882769c0017d07ceea80a7a54`)
- "door 5074 refused round 7 on the landing window's origin check and signed round 8 once it was cured." → "door 5074 refused round 7 on the landing window's origin check; both signed round 8 at `dd03c699c`."

**Doors README** (`40e4c053…` → `019e500b57aaac58450562c441940351385923832ef948e3831e67ba018f8f0b`)
- Counts: five → six reports; "read rounds 1 to 7, and door 5074 read round 8" → "read rounds 1 to 8".
- "The signing reports are door 5075's round 7 and door 5074's round 8." → "…the two doors' round-8 reports, both at `dd03c699c`."
- A new row: `DOOR-AC10-b-r8-5075.md` | door 5075, round 8 | the package's third cut and `436acf0de..dd03c699c` | SAFE | `7df9dcfc3189b435`.
- Its verdict line is quoted.
- The advisories line gains A-r8-1 and 5075's round-8 A1–A2.

**Makers README:** unchanged (`f8f82d2d…`).

## 3. The two inputs, by the window's own checks

Dry run (b) was run with `DOOR_5074_R8=exchange/session-2026-10-11-claude/floors/DOOR-AC10-a-r8-5074.md` and `MAKER_R9=…/M-AC10-5021-round9-report.md`.
- It passed the input checks (exists in H; ends SAFE; path shapes; no basename collision).
- Each copy was carried `cmp`-equal: `96e8dbdbb10e6a8c` (ends SAFE) and `93fe5a8d20537086`.

## 4. The window diff (`land/dryrun10/free-tree-window-ac10.sh.r9-to-r10.diff`; window `fa332166…` → `456529b6fe6869f2f1f2f24e7147cd722d78cf919b351c862f5af90e70c82b80`)
- The push-URL block above.
- `CARRY_FIXED` gains `7df9dcfc3189b435a7642d2f3346ceb57cdaa9c21f3a419420c553444e680e5a $F/DOOR-AC10-b-r8-5075.md $ED SAFE`.
- `DOOR_5074_R8`'s basename may not be `DOOR-AC10-b-r8-5075.md`.
- The carried records must number 12 (19 + 12 = 31 staged; residue 33).
- New pins: banner, entry, message and doors README. The resolver is unchanged (`84eeedcf…`).
- Header comments updated.

## 5. Dry run (b), pasted

On the `0c39ea2ea` stand-in, with `BANNER_DOOR` as a stand-in (`floors/DOOR-AC10-a-r4-5074.md`). Exit 1:
```
  origin: <S>/5021/land/stand/github.com/librationhq/platform.git — a real run would REFUSE it (anchored: …); a dry run goes on
  push: <S>/5021/land/stand/github.com/librationhq/platform.git — a real run would REFUSE them; a dry run goes on
  rule 36: 17 cited lines open as cited, on main at this base
  (resolver lines unchanged; anchor dropped "… for s in stripped), 107,"; archmap byte-equal; 16 "= tip's blob" lines)
  register: HEAD's 196398 bytes are a byte-prefix; the tail is the branch's entry byte for byte (246 lines, 58751 bytes)
  test_migrations.py: one ALWAYS assertion, stripped), 110, — the measured count over 130 migrations (0001–0130) is 110
  ALLOWED_WEAKENINGS: 65 keys, no duplicate, 0129 and 0130 each once
  carried: …/DOOR-AC10-a-r6-5074.md  e03722c6b1e70824  pii []  ends SAFE
  carried: …/DOOR-AC10-a-r7-5074.md  d066b7315084c08c  pii []  ends REFUSED
  carried: …/DOOR-AC10-a-r8-5074.md  96e8dbdbb10e6a8c  pii []  ends SAFE
  carried: …/DOOR-AC10-b-r6-5075.md  efd9a258b901d098  pii []  ends SAFE
  carried: …/DOOR-AC10-b-r7-5075.md  60a4d556322226e4  pii ['email'] (the trailer address only)  ends SAFE
REFUSE: the person-data guard returns ['email'] for evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r8-5075.md
```
- The count check (12) and the staged-set check (31) sit before the person-data loop, so both held in this run.
- The banner, entry and read-back steps did not run here. Their code is unchanged from round 9's passing dry run except the pins.
- The new banner and entry pass the wrap rule and the person-data guard on their own (`[]`).

**Other checks**
- `check_landing.py --message` on the filled message: exit 0. It printed the basis, including "(doors 5074 and 5075 at dd03c699c, carried under evidence/doors/ac10-2026-10-13/)".
- `git interpret-trailers --parse`: exactly `Landing-Basis:`, `Claude-Session:` and `Co-Authored-By:`.
- Person-data: filled banner `[]`; entry `[]`; filled READMEs `[]`; filled message `['email']`, the trailer only.

## 6. The filled texts for the banner door (`land/filled/`)

| sha256 | bytes | file | placeholders left |
|---|---|---|---|
| `bbb12a96077471895a1e8a1d353f3afd8aa0b92b080892e9a4682d282f533e2a` | 14355 | `land-msg-ac10.filled.txt` | `__BASE_SHA__` only |
| `432c6b013863f302d98aee9493cfa216c5aa5230b5cedd6a85eda856c23f2ebb` | 4597 | `banner-ac10.filled.txt` | `__BANNER_DOOR__` only |
| `cf23045613e0648676eba8cafbb7fedb0ef440734d436ad576da68de44c8ae3b` | 5146 | `README-doors-ac10.filled.md` | none (r8 a: `DOOR-AC10-a-r8-5074.md`, `96e8dbdbb10e6a8c`) |
| `e92bd5331ed9f192449b781c16af9fee2e50ca53d0128aa0092ae4ade298e5bb` | 3544 | `README-makers-ac10.filled.md` | none (r9: `M-AC10-5021-round9-report.md`, `93fe5a8d20537086`) |

- In the message and banner, `__DOOR_5074_R8__` is filled with `evidence/doors/ac10-2026-10-13/DOOR-AC10-a-r8-5074.md`, and in the message `__MAKER_R9__` with `M-AC10-5021-round9-report.md`.
- The READMEs are filled exactly as the window fills them.
- The log entry has no placeholders: the banner door reads `land/log-entry-landing-ac10.txt` as it is.
- **These texts say door 5075's round 8 is "carried … byte for byte".** That is not yet possible (the finding above). They must change if you carry a labelled copy instead.

## 7. SUMS (`land/SUMS-ac10.txt`, 41 lines)
- The 19 branch-side files at `dd03c699c`: unchanged from round 9.
- The eight fixed records:
  - r6 a `e03722c6…`, r6 b `efd9a258…`, r7 a `d066b731…`, r7 b `60a4d556…`;
  - **r8 b `7df9dcfc3189b435a7642d2f3346ceb57cdaa9c21f3a419420c553444e680e5a`**;
  - M6 `d20dec9e…`, M7 `a59862d2…`, M8 `af462546…`.
- The two inputs as saved: r8 a `96e8dbdbb10e6a8c59db3b8696272ca2bd71b935091c0385382cdf25dca84aa9`; M9 `93fe5a8d20537086463d85c79cf0157e327683ed9b4a7c98b7ffb70139686c2c`.
- The package: message `91cb73dc…`, banner `ef067ac9…`, entry `fa4becfa…`, READMEs `019e500b…` and `f8f82d2d…`, window `456529b6…`, resolver `84eeedcf…`.
- The four filled texts, as in section 6.

The round-9 copies are kept in `land/round9/`.

## For you to decide: door 5075's round-8 record, which cannot be carried byte for byte
1. **Recommended: door 5075 re-issues its round-8 text** with the SSH remote written descriptively, as door 5074's round 8 did ("the SSH form (user `git`, host `github.com`, …)"). That is a short, door-only round. The record stays the door's own words and byte-equal, and the window just re-pins it.
2. **A labelled copy made by the hand,** on the precedent of `DOOR-R2-restore-point-disclosure.redacted.md`. The two spellings are replaced, a header names the original's sha256 `7df9dcfc…` and the exact replacements, and the README says so. The window would then pin the copy and check the original in H. This departs from "byte-equal", so it is your word, not mine.
3. **An exemption row** for that literal under `evidence/` in `test_fictional_register.py`. That is a checker change under ruling 64, with a register entry and a bypass door. I would not take it for one quotation.

## What the hand fills at landing
- `EXPECT_BASE`, and `__BASE_SHA__` in `land-msg-ac10.filled.txt`, both with main's 9-hex sha once MB-1 has landed. The window then refuses unless HEAD, the remote's main and the message's base sentence all agree.
- `BANNER_DOOR`, after the banner door signs. The window fills `__BANNER_DOOR__` in the banner.
- `DOOR_5074_R8=exchange/session-2026-10-11-claude/floors/DOOR-AC10-a-r8-5074.md` and `MAKER_R9=exchange/session-2026-10-11-claude/floors/M-AC10-5021-round9-report.md`.
- The real run needs a landing clone whose fetch and push URLs are both GitHub's.
- First, though, the 5075 round-8 record must be settled.

dd03c699c6cd655817424d6db86c9a7ef0fd74cb
