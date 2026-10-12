*Saved verbatim by the orchestrating hand from worker 4960's SubagentHandback message (; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:10 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 4960: disclosure scan of R-2's third freeze

**What I checked.** Six files in the session worktree. I copied each one to `<scratchpad>/4960/payload/` at 15:03 IST (clock: `date`). The table gives each file's bytes and sha256 prefix.

| file | bytes | sha256 prefix |
|---|---|---|
| STATE | 111173 | `0d240bca` |
| BATCH | 38102 | `93da4216` |
| REFUSALS | 9211 | `7e51007f` |
| LEDGER | 269051 | `57ad90c9` |
| RULINGS | 24814 | `ac0f7516` |
| DOOR-R2 redacted | 19018 | `3e12ea7c` |

I read all six whole. The DOOR-R2 hash matches the one recorded in ledger row 4920, re-scan 2.

**Method.** I ran the scan script below, which reads main's `pii.py`, over the six copies. The output on the files as measured, verbatim:
```
UNLISTED STATE-2026-10-11.md:49:FOUNDER-241
UNLISTED FOUNDER-BATCH-2026-10-11.md:52:FOUNDER-241
UNLISTED FOUNDER-BATCH-2026-10-11.md:70:FOUNDER-241
UNLISTED FOUNDER-BATCH-2026-10-11.md:92:FOUNDER-241
UNLISTED REFUSALS-2026-10-11.md:60:NAME
UNLISTED REFUSALS-2026-10-11.md:60:ACCOUNT-PATH
hits 59; unlisted 6
as-measured exit 1
```
After the five redactions below: `hits 53; unlisted 0` / `redacted exit 0`. A planted test line (a fake email, phone number, key, user-info URL, UUID, `~/` path and `/Users/x` path) produced every class it should.

**Results that hold for all six files:**
- **Person-data:** no email or phone outside the fictional register, and no attribution address.
- **Credentials:** none. The only hits are `.env` used as a word.
- **Hold-close:** none.
- **Private coordinates:** no UUID, task id, agent id, tool-call id, `local_` session label or absolute scratchpad path in any file.

## STATE
- **Must change:** `:49` quotes Q94 r3's option text ("only if retained root custody cannot supply the locator"). Withhold by reference.
- **Passes, listed:**
  - `tel:` mentions at :36, :146, :186; `.env` as a word at :202, :226; "tool-results file" (a word) at :298; scratchpad-relative labels.
  - `:330` "distress, interrupted sessions": these words are already on main (`exchange/THE_MEASURING_SYSTEM-2026-09-25.md:38`).
  - `:274` and `:328`, the stop hook's wording: "independent authorized work" appears in 4 files on main.

## FOUNDER-BATCH
- **Must change (withhold by reference):**
  - `:52`: Q94 r3's option text, as at STATE:49.
  - `:70`: Q84 item 2, "Keep native56 in the real normal test path".
  - `:92`: Q84 R284's label, "the full bounded store integration lifecycle".
  - 0 files on main carry any of these.
- **Keep:**
  - `:163`, the section-8 clause. It is a landing basis.
  - `:61`, `:80`, `:88`, the D6 policy text. A delegated investigator wrote it and he approved it; door 4920 judged the file ordinary (A2).
  - `:46`, "GPT-6 Astra": this is what Q92 R2's lifecycle contains, and that approval is a landing basis.
- `:21` and `:93` are text the hand drafted, not his words.

## REFUSALS
- **Must change:** `:60` is new since door 4920 scanned the file. It carries the absolute home path, which names the account.
- **Passes:** `scratchpad/4937/r6-uncommitted.patch` and the worktree name are labels. Port 5595 at :52 is a label.

## Worker register (cost ledger)
- **Founder's words:** none. The failure-path list at :145 is already on main.
- **Labels:** loopback ports of fixtures since removed at :35, :142, :143 (one with a Docker bridge address); generic `/tmp` at :66 and :153; `.env` words at :69, :117, :120; "tool-results" at :138; `tel:` mentions.

## RULINGS
- **I agree the file does not breach ruling 241.** Every "He took the option offered…" quotation and every "Asked:" line follows the form main already carries: `RULINGS_2026-09-30.md` has 40 "He took the option offered" lines, 52 "Asked:" lines and 67 "Not selected" lines.
- `:29` quotes the section-8 clause. It is a landing basis: keep.
- `:61` (ruling 249) repeats Q94 r3's label inside the option description offered today. Keep.
- `:3` names the founder's git identity (A3).

## DOOR-R2 redacted
- **Nothing new.**
- `~/` layouts are all already on main:

  | layout | files on main |
  |---|---|
  | `~/Work/.libration-platform-worktrees` | 169 |
  | `~/Work/Libration AI Platform` | 44 |
  | `~/.codex/` | 117 |
  | `~/.claude/` | 31 |

- `claude-501` appears only as a class name (183 files on main).
- "Libration Docs" at :41 is the name of a search class.
- A placeholder capture path; port 10366 quoted at :64.

## Redactions owed before the freeze
Make these in the frozen copies only; the originals stay local, unedited (append-only). Replace within the line, so line numbers hold. Each copy gets a dated note at the bottom giving the original's sha256 and the number of replacements, without quoting the replaced text.
1. `REFUSALS:60`: `/Users/<name>/` → `/Users/<account>/` (1 occurrence).
2. `STATE:49`: `Q94 r3's "only if retained root custody cannot supply the locator" is undecidable here` → `Q94 r3's custody condition (its option text withheld under ruling 241; cited by reference to the Q94 r3 packet) is undecidable here`.
3. `BATCH:52`: `authorizes one bounded temporary-parent discovery "only if retained root custody cannot supply the locator".` → `authorizes one bounded temporary-parent discovery on a condition about retained root custody (the option text he selected is withheld under ruling 241 and cited by reference to the Q94 r3 packet).`
4. `BATCH:70`: `("Keep native56 in the real normal test path")` → `(its text withheld under ruling 241; cited by reference to the Q84 answer record)`.
5. `BATCH:92`: `Q84 authorized "the full bounded store integration lifecycle", which presumes` → `Q84 authorized the store's lifecycle (R284; its option text withheld under ruling 241 and cited by reference), which presumes`.

## The scan script
Saved as `<scratchpad>/4960/scan-r2-3.sh`, sha256 `21ad0d29ea2ed129`. Run it as `sh scan-r2-3.sh <frozen-root> <repo>`. On the redacted copies the expected output is `hits 53; unlisted 0`, exit 0. Any `UNLISTED` line means refuse.
```sh
#!/bin/sh
# scan-r2-3.sh -- door 4960: R-2 third-freeze disclosure scan. Prints file:line:CLASS, never a value.
# Usage: sh scan-r2-3.sh <payload-root> <repo>   (frozen copies at repo-relative paths; pii.py from <repo>'s main)
# Exit 0 = every hit is one door 4960 listed. Exit 1 = an unlisted hit: refuse.
set -eu
ROOT=${1:?payload root}; REPO=${2:?repository}
T=$(mktemp -d); trap 'rm -rf "${T:?}"' EXIT
mkdir -p "$T/packages/spine"
git -C "$REPO" show main:packages/spine/pii.py > "$T/packages/spine/pii.py"
: > "$T/packages/__init__.py"; : > "$T/packages/spine/__init__.py"
python3 -I - "$T" "$ROOT" "$(id -un)" "$(git -C "$REPO" config user.name || true)" <<'PY'
import re, sys
T, ROOT, ACCT, IDENT = sys.argv[1:5]
sys.path.insert(0, T)
from packages.spine.pii import EMAIL, PHONE, ALLOWED_PHONE, DIALLING_URI, FICTIONAL_LOCAL_PHONE, registered_email
S, D = "exchange/session-2026-10-11-claude/", "exchange/"
FILES = {"STATE": S+"STATE-2026-10-11.md", "BATCH": S+"FOUNDER-BATCH-2026-10-11.md",
         "REFUSALS": S+"REFUSALS-2026-10-11.md", "LEDGER": D+"digests/cost-ledger-2026-10-11.md",
         "RULINGS": D+"RULINGS_2026-10-11.md", "DOORR2": S+"DOOR-R2-restore-point-disclosure.redacted.md"}
LISTED = {  # door 4960's list, after the five redactions it names
 "STATE": {"TEL-URI": [36, 146, 186], "DOTENV-WORD": [202, 226], "HARNESS-ID": [298]},
 "BATCH": {"FOUNDER-BASIS": [163]},
 "REFUSALS": {},
 "LEDGER": {"TEL-URI": [21, 25, 70, 76, 98, 111], "LOOPBACK": [35, 142, 143], "HARNESS-TEMP": [66, 153],
            "DOTENV-WORD": [69, 117, 120], "HARNESS-ID": [138]},
 "RULINGS": {"NAME": [3], "FOUNDER-BASIS": [29], "DOTENV-WORD": [77]},
 "DOORR2": {"HARNESS-TEMP": [38, 67, 120, 154, 163, 240, 291, 294],
            "HOME-RELATIVE": [39, 108, 146, 147, 148, 149, 173, 292], "VAULT": [41],
            "TEL-URI": [49, 95, 276], "DOTENV-WORD": [50, 69, 276], "LOOPBACK": [64],
            "CODEX-PATH": [108, 148, 155, 292]}}
SPANS = ["only if retained root custody", "Keep native56 in the real normal test path",
 "full bounded store integration lifecycle", "within their exact scopes", "Use the release record",
 "complete referenced packets", "Q22 is retired", "single accountable platform orchestrator",
 "under my live command", "agent-count cap", "Request fresh Astra", "Ordinary workers remain",
 "Authorize the exact correction", "Fresh independent Sol/High", "original-actor-only condition",
 "Authorize one qualified successor", "first-principles coordinated redesign",
 "Freeze the whole corrected candidate", "the exact whole proposed change", "sole migration ordering",
 "Authorize one bounded temporary-parent discovery exception"]
names = ([re.compile(re.escape(ACCT.encode()), re.I)] if ACCT else []) + \
        [re.compile(rb"\b" + re.escape(w.encode()) + rb"\b", re.I) for w in IDENT.split() if len(w) >= 3]
C = [("ACCOUNT-PATH", rb"/Users/[A-Za-z0-9._-]|-Users-[A-Za-z0-9]|/home/[A-Za-z0-9]"),
 ("HOME-RELATIVE", rb"~/|\$HOME"),
 ("HARNESS-TEMP", rb"claude-501|/private/tmp|/private/var|/var/folders|(?<![\w.])/tmp/"),
 ("UUID", rb"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"),
 ("HARNESS-ID", rb"local_[0-9a-f]{6}|toolu_\w{6}|\bcall_[A-Za-z0-9]{8}|\bagent[-_][0-9a-f]{6}|\btask[-_][0-9a-f]{6}|tool-results"),
 ("LOOPBACK", rb"127\.0\.0\.1:\d|localhost:\d|0\.0\.0\.0:\d|\b172\.\d+\.\d+\.\d+"),
 ("CODEX-PATH", rb"\.codex/"),
 ("VAULT", rb"Libration Docs|2_Internal|5_Axis|2_Business|3_Data_Governance|1_Truth|CONTINUITY_CHARTER"),
 ("WALLED-NAME", rb"\bsheets/|founder-lane|sealed-lane|DOSSIER|crucible/ANSWERS"),
 ("APIKEY-SHAPE", rb"sk-[A-Za-z0-9_-]{16,}|sk-ant-|gh[po]_[A-Za-z0-9]{8,}|github_pat_|AKIA[0-9A-Z]{12,}|xox[abp]-[0-9A-Za-z-]{8,}|\bAC[0-9a-f]{32}\b|\bSK[0-9a-f]{32}\b"),
 ("PRIVATE-KEY", rb"-----BEGIN|BEGIN [A-Z ]*PRIVATE"),
 ("PASSWORD-ASSIGN", rb"(?i)(password|passwd|pwd)\s*[=:]\s*\S"),
 ("URL-USERINFO", rb"[a-z][a-z0-9+.-]*://[^/\s:@`]+:[^/\s@`]+@"),
 ("BEARER", rb"Bearer [A-Za-z0-9._-]{12,}"),
 ("KEY-ASSIGN", rb"(?i)(api[_-]?key|secret|token)\s*[=:]\s*[A-Za-z0-9]"),
 ("DOTENV-WORD", rb"\.env"),
 ("FOUNDER-241", rb"(?i)" + b"|".join(re.escape(s.encode()) for s in SPANS)),
 ("FOUNDER-BASIS", rb"(?i)disclosure-reviewed payloads")]
got, bad = 0, 0
for key, rel in FILES.items():
    want = {(n, k) for k, ns in LISTED[key].items() for n in ns}
    for n, line in enumerate(open(f"{ROOT}/{rel}", "rb").read().split(b"\n"), 1):
        ph = PHONE.findall(line)
        hits = [k for k, ok in (
            ("PII-EMAIL", any(not registered_email(h) for h in EMAIL.findall(line))),
            ("PII-PHONE", any(not ALLOWED_PHONE.search(h) for h in ph)),
            ("FICTION-PHONE", bool(FICTIONAL_LOCAL_PHONE.search(line)) or any(ALLOWED_PHONE.search(h) for h in ph)),
            ("TEL-URI", bool(DIALLING_URI.search(line))),
            ("NAME", any(r.search(line) for r in names))) if ok]
        hits += [k for k, rx in C if re.search(rx, line)]
        for k in hits:
            got += 1
            if (n, k) in want:
                want.discard((n, k))
            else:
                bad += 1
                print(f"UNLISTED {rel.rsplit('/', 1)[-1]}:{n}:{k}")
    for n, k in sorted(want):
        print(f"NOTE listed-but-absent {rel.rsplit('/', 1)[-1]}:{n}:{k}")
print(f"hits {got}; unlisted {bad}")
sys.exit(1 if bad else 0)
PY
```

## BLOCKING

**None.** This holds once the five redactions above are made. As measured, those five lines may not land.

## Advisory

- **A1. The files kept changing while I read them.**
  - STATE moved from `1379a926` to `0d240bca` and the register from `c52f2826` to `57ad90c9`. REFUSALS gained line 60, the line that must now change.
  - Register rows are completed in place, so the register does not only grow at the end.
  - The script checks the mechanical classes. It cannot catch his words in new text.
  - Diff the frozen copies against `<scratchpad>/4960/payload/`, and have a door read every changed or added line.
- **A2. BATCH:80 says "Both are his words" of the D6 policy text, which a delegated investigator wrote.**
  - If the hand holds that label true, ruling 241 also withholds :61, :80 and :88.
  - Recommend an appended correction.
- **A3. RULINGS:3 names the founder's git identity.**
  - Main already carries it in 12 files, including `3_Engineering.md`, so it passes.
  - "The founder" would be enough.
- **A4. Ruling 251's "Asked:" parenthetical paraphrases his command.**
  - If it is his exact wording, it is a span under ruling 241.
- **A5. The line numbers are built into the script.** Rewording a replacement is fine, but adding or removing a line breaks the match.
- **A6. My own slips.**
  - Two read-only commands began with `cd` (the §8 E-3 class).
  - One `grep -l` touched the home `~/.claude/settings.json`. It printed nothing.
  - I wrote nothing in any worktree.

## Could not verify

- **His continuation command.** It exists only in the session, so I could not compare against it:
  - unquoted phrasing such as BATCH:46 "explicit paid-run approvals remain required";
  - ruling 251's parenthetical;
  - my span list covers only the spans known from DOOR-R1b, DOOR-R1, ARRIVAL and INV-A/C/I/G.
- **Bytes after 15:03 IST.**
- **Whether an automatic push reviewer accepts the payload.**
- **Word count.** The prose is about 1,150 words; with the script the report runs past the 1,200-word limit.

SAFE
