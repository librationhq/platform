*Saved verbatim by the orchestrating hand from maker 5100's round-10c SubagentHandback message (STAGING-1's package: message :58 points back to the carried round-3 header; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:05 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. Not carried by the round-10 cut.*

MAKER 5100, STAGING-1, round 10c: one sentence in the message changed, and the window and SUMS were re-pinned to match. Nothing else moved.
- Package only: nothing written in H or W, nothing pushed or fetched, no `gh`, no module, no container, no `cd` in a chain.
- Branch sha pushed: none. claude/staging1-5100 stays at fcffe8192.

**State**
- Clock (local system clock, `date`): opened 2026-10-14 12:03:31 IST, closed 12:04:30 IST.
- H was at e5c77353c at open and at close. Its porcelain count was 5 both times, all the hand's own work.
- I copied round 10b's three files to <L>/round10b/ before editing (window f682b642, message 64994f62, SUMS 6e69ed49).
- The before → after text is in <L>/r10c-edits.txt.
- The 1-minute load before the checks was 4.76.

**Message :58**
- Before: "- banner door 5121's door-round-3 A1 is taken in maker round 10, the window refusing any MAKER_R7 but the maker-round-7 report by name, and its A2 is a note under the append-only law;"
- After: "- banner door 5121's door-round-3 A1, left as named when the hand saved that report (its header says so), is taken in maker round 10, the window refusing any MAKER_R7 but the maker-round-7 report by name; its A2 is a note under the append-only law;"

**No other text names that advisory.** `grep -c -i -E 'round-3 A1|door-round-3|round 3.{0,20}A1'` over the banner, both READMEs and the entry gives 0 in each file, and grep exits 1.

**Re-pins**
- PIN_MSG: 64994f62360d865a… → 75a0a79f5ef9a785410df06825da8af6191b8eeab9724fb73b2c3bb10bc9405d.
  - This is the window's only changed line (`diff` against round10b: line 51).
  - The other PIN_* values are unchanged.
- SUMS: the message and window rows moved, and so did the header line.
  - The new SUMS sha is 109d37bc8f257f11ec14554036128c7d4f9c8ee18ccda118c074b956ff812f63 (sha16 109d37bc8f257f11).
  - `shasum -c` over its 8 package rows gives 8 OK.

| file | lines | bytes (r10b → r10c) | sha16 |
|---|---|---|---|
| land-msg-staging1.txt | 71 → 71 | 14624 → 14689 | 75a0a79f5ef9a785 |
| free-tree-window-staging1.sh | 331 → 331 | 31556 → 31556 | f4dff8f508dfc632 |
| SUMS-staging1.txt | 38 → 38 | 3652 → 3660 | 109d37bc8f257f11 |

**Checks**
- `bash -n` → "bash -n exit 0".
- **The fill maps back.** I filled a copy, dryrun/msg-b.txt (14,756 bytes), with 1b983a141, evidence/doors/staging-1-2026-10-13/DOOR-STAGING1-banner-5140.md and M-STAGING-1-5100-round7-report.md. I then ran the window's own pin check, its lines 104–111 extracted verbatim into dryrun/pincheck.py, against the new PIN_MSG. Output: "pin holds: the three fills found once each; the filled copy with its fills reverted hashes to PIN_MSG", "pin check exit 0".
- descriptors_5100.py → "descriptors exit 0", "5 descriptor(s), 0 failing; package round 10".
- The quotes check → "quotes exit 0", "0 quotation(s) not found verbatim", 33 FOUND.
- The guard (probe-b's pii.py, with bytecode writing off):
  - the message (75a0a79f5ef9a785) → raw ['email'], net [], 1 at-sign (the trailer), ssh 0;
  - the filled copy (33cffae8fd108476) → raw ['email'], net [].
- `check_landing.py --message dryrun/msg-b.txt` → "check_landing exit 0", printing "founder 2026-10-13 · ruling 262 (exchange/RULINGS_2026-10-13.md:13 — the record's reading stands; STAGING-1 lands) · …".
- `git interpret-trailers --parse` → "interpret-trailers exit 0", with three keys: Landing-Basis, Claude-Session, Co-Authored-By.
  - They are the message's last three lines, contiguous, with a blank line only before Landing-Basis.
- probe-b's porcelain, including ignored files, is still 0 afterwards.

I ran no dry run: a one-sentence message change does not need one, as the brief says.

Branch sha pushed: none.
