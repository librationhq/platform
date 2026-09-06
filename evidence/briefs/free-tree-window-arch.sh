#!/usr/bin/env bash
# THE WINDOW for the harness-agnostic architecture landing.
#
# It copies the staged package into the repository, moves the maker reports and
# the new door reports into evidence/, deletes the superseded checker, and
# inserts the banner at the top of fix_plan.md's ## Now.
#
# Two disciplines this campaign paid for are built in:
#   * THE FILE LIST IS DERIVED, NEVER ENUMERATED. Whatever is under build/arch/
#     is what lands, in the same layout. A file added to the package cannot be
#     forgotten here.
#   * EVERY COPY IS COLLISION-GUARDED. A previous window clobbered three files
#     by copying without checking. Overwriting a tracked file is allowed only
#     when this script says the file is EXPECTED to change.
#
# Usage: SHA=<7hex of main> bash free-tree-window-arch.sh
set -euo pipefail

W="/Users/deepankerseth/Work/libration-campaign"
A="$W/build/arch"
# LIBRATION_REPO lets this script be dry-run against a throwaway clone before it
# is ever pointed at the real tree. A window that fails for the first time on
# the real tree is a window nobody tested.
D="${LIBRATION_REPO:-/Users/deepankerseth/Work/Libration AI Platform}"
: "${SHA:?SHA required — the short sha of main this window opens on}"
cd "$D"

# ---- refuse unless the world is exactly as expected -------------------------
[ "$(git branch --show-current)" = main ] || { echo "REFUSE: not on main"; exit 1; }
[ "$(git rev-parse --short HEAD)" = "$SHA" ] || { echo "REFUSE: HEAD $(git rev-parse --short HEAD) != $SHA"; exit 1; }
[ -z "$(git status --porcelain)" ] || { echo "REFUSE: the tree is not clean:"; git status --porcelain; exit 1; }
if [ "${LIBRATION_DRYRUN:-0}" = 1 ]; then
  echo "-- DRY RUN: skipping the open-pull-request check"
else
  [ "$(timeout 90 gh pr list --repo librationhq/platform --state open --json number -q length)" = 0 ] \
    || { echo "REFUSE: a pull request is open — ONE LAND AT A TIME"; exit 1; }
fi
test -d "$A" || { echo "REFUSE: the staged package $A is not there"; exit 1; }

# THE BANNER THAT LANDS MUST BE THE BANNER THAT WAS DOORED. A records door
# refused PR #132 because `banner-arch-as-doored.txt` was 12,173 bytes against a
# landed banner of 19,914 — ~15 changed figures and a whole extra paragraph —
# while a record landing in the same diff asserted the snapshot was refreshed and
# the banner re-doored after the last cure. It had not been, and no banner door
# for the landing existed. That ordering was covenantal; this makes it mechanical.
DOORED="$W/build/briefs-arch/banner-arch-as-doored.txt"
test -f "$DOORED" || { echo "REFUSE: $DOORED is missing — the banner has no doored snapshot"; exit 1; }
if ! cmp -s "$W/build/banner-arch.txt" "$DOORED"; then
  echo "REFUSE: the banner has changed since it was doored."
  echo "        banner  $(wc -c < "$W/build/banner-arch.txt" | tr -d ' ') bytes"
  echo "        doored  $(wc -c < "$DOORED" | tr -d ' ') bytes"
  echo "        Re-door the banner against the bytes that will land, land the"
  echo "        report, then copy banner-arch.txt over the snapshot. Do not copy"
  echo "        the snapshot forward without a door reading those bytes."
  exit 1
fi
# This landing sits ON TOP of the evidence landing and writes into its
# directories. If they are not in the tree, that landing has not merged and this
# one must not run: ONE LAND AT A TIME, in order.
for d in evidence/doors evidence/captures evidence/landings evidence/briefs; do
  test -d "$D/$d" || { echo "REFUSE: $d is not in the tree — the evidence landing has not merged yet"; exit 1; }
done
test -f "$W/build/banner-arch.txt" || { echo "REFUSE: the banner is not written"; exit 1; }
test -f "$W/build/land-msg-arch.txt" || { echo "REFUSE: the land message is not written"; exit 1; }
if grep -qE '__[A-Z][A-Z0-9_]*__' "$W/build/banner-arch.txt" "$W/build/land-msg-arch.txt"; then
  echo "REFUSE: a fill marker survives in the banner or the land message:"
  grep -onE '__[A-Z][A-Z0-9_]*__' "$W/build/banner-arch.txt" "$W/build/land-msg-arch.txt"; exit 1
fi
# The sweep is scoped to the HAND-WRITTEN STATE FILES, not the whole package.
# Measured on the first dry run: a package-wide sweep flags `tools/session.py`,
# which contains the marker pattern inside the code that implements this very
# check, and `test_session_tool.py`, whose fixtures are markers on purpose. A
# checker that cries wolf on its own implementation is a checker someone turns
# off. This list is the same one `session.py verify`'s FILL family watches.
for rel in START_HERE.md session/STATE.toml; do
  if grep -qE '__[A-Z][A-Z0-9_]*__' "$A/$rel" 2>/dev/null; then
    echo "REFUSE: a fill marker survives in $rel:"
    grep -noE '__[A-Z][A-Z0-9_]*__' "$A/$rel"; exit 1
  fi
done
# session/HANDOFF_LOG.md is the exception: three of its four markers are FILLED BY
# MEASUREMENT below, after the copy, because a commit sha and a tree state typed by
# a hand are exactly the kind of claim this architecture exists to stop. The fourth,
# __UNFINISHED__, is prose and no measurement can write it, so it must already be
# gone before the window runs.
if grep -q '__UNFINISHED__' "$A/session/HANDOFF_LOG.md"; then
  echo "REFUSE: session/HANDOFF_LOG.md still carries __UNFINISHED__. That line says what"
  echo "        the pausing hand left half-made. No measurement can write it. Write it."
  exit 1
fi

# ---- the paths this landing is ALLOWED to overwrite --------------------------
# Everything else under build/arch/ must be a new path. If the package ever
# starts overwriting something not on this list, the window stops.
EXPECTED_OVERWRITE=$'CLAUDE.md\nAGENTS.md\nexchange/THE_HANDOFF.md'

copied=0; created=0; overwritten=0
while IFS= read -r src; do
  rel="${src#$A/}"
  dst="$D/$rel"
  if [ -e "$dst" ]; then
    if ! printf '%s\n' "$EXPECTED_OVERWRITE" | grep -qxF "$rel"; then
      echo "REFUSE: $rel already exists and is not on the expected-overwrite list"; exit 1
    fi
    overwritten=$((overwritten+1))
  else
    created=$((created+1))
  fi
  mkdir -p "$(dirname "$dst")"
  cp "$src" "$dst"
  copied=$((copied+1))
done < <(find "$A" -type f ! -name '.DS_Store' ! -path '*/__pycache__/*' ! -name '*.pyc' | sort)
echo "-- package: $copied file(s) copied — $created new, $overwritten overwritten"

# ---- the maker reports and the new door reports ------------------------------
mkdir -p "$D/evidence/makers"
[ -e "$D/evidence/makers/README.md" ] && { echo "REFUSE: evidence/makers/README.md already exists"; exit 1; }
cp "$W/build/makers-README.md" "$D/evidence/makers/README.md"
m=0
# The glob catches the makers' reports; the three named files are the
# coordinator's own records, which match no glob and would otherwise land
# nowhere — the exact defect a door caught in an earlier draft of this script.
#
# TWO ARE WITHHELD, and the reason is the record's own subject. Two documents
# about the person-data pin quote the mutation fixtures that pin was built to
# catch — addresses at realuniversity.edu, example.app and anthropic.com, chosen
# precisely because the guard fires on them. Landing them under evidence/ puts
# those addresses in the repository, where only the one commit-trailer address is
# admitted, and the guard reds. DRIVEN in a fresh clone before this was written:
# `python3 -m unittest packages.spine.tests.test_fictional_register` named both
# files by path. Widening is not available — the founder ruled the narrowest
# possible pin on this exact question today and refused two wider ones — and
# editing a record to make a test green is the thing this campaign refused twice
# tonight. So they are withheld, the gap is named, and the question goes to him.
WITHHELD='pii-pin-report.md
code-door-pii-pin.md'

# NOT_LANDED is the other half of WITHHELD, on a door's recommendation. Refusing on
# "matches no rule" would fire on a dozen legitimate files — snapshots, drafts, the
# previous landing's texts — and a check that cries wolf gets commented out. So
# instead: every file under build/ must match a copy rule, WITHHELD, or this list,
# and the window refuses on any that matches none. That gives "deliberately not
# landing" the same treatment "withheld" already gets, and inverts the failure
# direction: a new record that nobody wired up stops the landing instead of being
# dropped in silence. Two records were dropped that way already tonight.
# HOLD_2026-09-05.md is the operational record of the seventh killed gate: the six
# measurements taken while they were fresh, and the resume conditions. Its
# conditions are spent — the founder freed memory and the retry went GREEN — and
# its lasting half is carried into the tree by
# `evidence/captures/README-the-seventh-kill.md`, which lands beside the capture it
# explains. So the hold record itself stays out, deliberately and by name.
NOT_LANDED='HOLD_2026-09-05.md
HOLD_2026-09-06-memory.md
LANDED_evidence_2026-09-06.md
banner-arch-draft.md
HANDOFF_LOG.template.md
makers-README.md
RULINGS_2026-09-05.md
FORK_FOR_THE_FOUNDER_2026-09-05.md
ACCOUNTING.md'
for f in "$W/build/"*-report.md "$W/build/ARCH_FINDINGS_MINE.md" \
         "$W/build/CURE_VERIFICATION_MINE.md" "$W/build/ROUNDTRIP_FINDINGS.md" \
         "$W/build/PAIRDOOR_FINDINGS.md" "$W/build/COORD-"*.md; do
  [ -e "$f" ] || continue
  b="$(basename "$f")"
  if printf '%s\n' "$WITHHELD" | grep -qxF "$b"; then
    echo "-- WITHHELD from evidence/makers/: $b (addresses outside the fictional register)"
    continue
  fi
  [ -e "$D/evidence/makers/$b" ] && { echo "REFUSE: evidence/makers/$b already exists"; exit 1; }
  cp "$f" "$D/evidence/makers/$b"; m=$((m+1))
done
echo "-- makers: $m report(s) into evidence/makers/"

# The accounting is addressed to the founder, so it lands in his lane, not among
# the makers' reports.
if [ -f "$W/build/ACCOUNTING.md" ]; then
  [ -e "$D/exchange/ACCOUNTING_2026-09-05.md" ] && { echo "REFUSE: exchange/ACCOUNTING_2026-09-05.md already exists"; exit 1; }
  cp "$W/build/ACCOUNTING.md" "$D/exchange/ACCOUNTING_2026-09-05.md"
  echo "-- accounting into exchange/ACCOUNTING_2026-09-05.md"
else
  echo "REFUSE: build/ACCOUNTING.md is not written"; exit 1
fi

# Every RECORD under build/ must be accounted for: copied, withheld, or named as
# not landing. Anything else is a record nobody wired up.
#
# This loop read *.md only, and so could not see `prove-pause-resume.sh` — the
# script that proves this landing's whole claim. It would have stayed in the
# campaign's scratch directory and landed nowhere, silently, which is exactly
# the failure this guard exists to prevent. It now reads every file and exempts
# the machinery by name.
UNACCOUNTED=""
for f in "$W/build/"*; do
  [ -f "$f" ] || continue
  n="$(basename "$f")"
  case "$n" in *-report.md) continue;; esac
  # machinery: what the window, the gate and the banner consume, which is not a
  # record of anything and does not land.
  case "$n" in
    banner-*.txt|land-msg-*|fill-banner-*.py|free-tree-window-*.sh|measure-gate-runs.sh)
      continue;;
  esac
  # superseded working copies. The versions that land are under build/arch/ and
  # DIFFER from these; a hand that edits one of these edits nothing.
  case "$n" in session.py|STATE.toml|test_session_tool.py) continue;; esac
  printf '%s\n' "$WITHHELD" | grep -qxF "$n" && continue
  printf '%s\n' "$NOT_LANDED" | grep -qxF "$n" && continue
  case "$n" in ARCH_FINDINGS_MINE.md|CURE_VERIFICATION_MINE.md|ROUNDTRIP_FINDINGS.md|PAIRDOOR_FINDINGS.md) continue;; esac
  # The coordinator's own records of this round, copied by the makers rule above.
  case "$n" in COORD-*.md) continue;; esac
  UNACCOUNTED="$UNACCOUNTED $n"
done
if [ -n "$UNACCOUNTED" ]; then
  echo "REFUSE: these records under build/ match no copy rule, no WITHHELD entry and"
  echo "        no NOT_LANDED entry, so they would land nowhere and nobody would know:"
  for n in $UNACCOUNTED; do echo "          $n"; done
  exit 1
fi

d=0
if [ -d "$W/build/doors-arch" ]; then
  for f in "$W/build/doors-arch/"*.md; do
    [ -e "$f" ] || continue
    b="$(basename "$f")"
    if printf '%s\n' "$WITHHELD" | grep -qxF "$b"; then
      echo "-- WITHHELD from evidence/doors/: $b (carries addresses outside the fictional register)"
      continue
    fi
    [ -e "$D/evidence/doors/$b" ] && { echo "REFUSE: evidence/doors/$b already exists"; exit 1; }
    cp "$f" "$D/evidence/doors/$b"; d=$((d+1))
  done
fi
echo "-- doors: $d new report(s) into evidence/doors/"

b=0
if [ -d "$W/build/briefs-arch" ]; then
  # NOT *.md — evidence/briefs/ already holds .py and .sh, so a brief that is not
  # markdown would drop in silence, which is the failure direction the UNACCOUNTED
  # guard exists to invert. A door caught one: banner-arch-as-doored.txt.
  for f in "$W/build/briefs-arch/"*; do
    [ -e "$f" ] || continue
    n="$(basename "$f")"
    [ -e "$D/evidence/briefs/$n" ] && { echo "REFUSE: evidence/briefs/$n already exists"; exit 1; }
    cp "$f" "$D/evidence/briefs/$n"; b=$((b+1))
  done
fi
echo "-- briefs: $b dispatch brief(s) into evidence/briefs/"

# THE INSTRUMENTS LAND WITH THE RECORDS THEY PRODUCE. `evidence/doors/README.md`
# claims this script refuses to run on a name it cannot classify, and the banner
# claims no number in it is typed by hand — both are claims about instruments. A
# records door refused PR #131 because neither instrument was in any branch's
# history, while 13 sibling windows had landed. Copying the live files rather
# than keeping a second checked-in copy means what lands is what ran.
for SELF in "$W/build/free-tree-window-arch.sh" "$W/build/fill-banner-arch.py"; do
  sn="$(basename "$SELF")"
  test -f "$SELF" || { echo "REFUSE: $SELF is missing"; exit 1; }
  [ -e "$D/evidence/briefs/$sn" ] && { echo "REFUSE: evidence/briefs/$sn already exists"; exit 1; }
  cp "$SELF" "$D/evidence/briefs/$sn"
  echo "-- instrument landed: evidence/briefs/$sn"
done

# Captures and the note that explains one of them. The seventh killed gate is the
# first this campaign can name a cause for, and the note belongs beside the capture
# it is about rather than among the door reports — the doors classifier refused it,
# correctly, which is the classifier working rather than failing.
c=0
if [ -d "$W/build/captures-arch" ]; then
  for f in "$W/build/captures-arch/"*; do
    [ -e "$f" ] || continue
    n="$(basename "$f")"
    [ -e "$D/evidence/captures/$n" ] && { echo "REFUSE: evidence/captures/$n already exists"; exit 1; }
    cp "$f" "$D/evidence/captures/$n"; c=$((c+1))
  done
fi
echo "-- captures: $c file(s) into evidence/captures/"

# Adding files to a directory whose README counts its contents is the same
# mechanism this campaign has now been caught by six times. Say it in the README,
# in the landing that does it, rather than leave the next reader to find a count
# that was true when written.
if [ "$c" -gt 0 ]; then
python3 - "$D" "$c" <<'PY6'
import os, sys
D, added = sys.argv[1], int(sys.argv[2])
p = os.path.join(D, "evidence", "captures", "README.md")
s = open(p, encoding="utf-8").read()
key = "**This directory holds 51 files: this README, and 50 others.**"
assert key in s, "the captures README's population sentence moved; this landing must not guess"
note = ("*A LATER LANDING HAS ADDED %d FILE(S) HERE — two gate captures from the evidence\n"
        "landing's own fifth and sixth attempts, and a note explaining the first killed\n"
        "gate this campaign can name a cause for. **Every count in this file is a set\n"
        "measured on 2026-09-05, not a description of the directory today.** Count the\n"
        "directory if you want today's answer; the counts here are right about the day\n"
        "they name. Every disclosure is also an insertion, and so is every landing.*\n\n"
        % added)
assert note not in s
open(p, "w", encoding="utf-8").write(s.replace(key, note + key, 1))
print("-- captures README: its counts are now named as a fixed set")
PY6
fi

# The doors README carries a count of its own directory, which this landing has
# just made false. Re-measure AND re-classify it rather than edit a number by
# hand: the classifier below refuses on any filename it cannot place, so a future
# report with a new kind of name stops the window instead of being miscounted.
python3 - "$D" <<'PY2'
import os, re, sys, datetime
D = sys.argv[1]
doors = os.path.join(D, "evidence", "doors")
p = os.path.join(doors, "README.md")
s = open(p, encoding="utf-8").read()

RULES = [
    # door-manifest-rows-report is a RECORDS door — its own first line says so —
    # and was filed as a code door in this table and in the README until the
    # records door of pull request #120 opened the file. Its name is the whole
    # reason: every other records door is named `records-door-`.
    ("records doors",      r"^(records-door-|freeze-remainder-records-door-|door-manifest-rows-report)"),
    ("banner doors",       r"^(banner-door-|freeze-remainder-banner-door-)"),
    ("code doors",         r"^(code-door-|freeze-remainder-door-report)"),
    ("cold exams",         r"^(cold-exam-|arch-cold-exam-)"),
    ("architecture doors", r"^arch-door-"),
]
here = sorted(f for f in os.listdir(doors) if f.endswith(".md") and f != "README.md")
kinds, unplaced = {k: [] for k, _ in RULES}, []
for f in here:
    for kind, pat in RULES:
        if re.match(pat, f):
            kinds[kind].append(f)
            break
    else:
        unplaced.append(f)
if unplaced:
    sys.exit("REFUSE: evidence/doors holds files this window cannot classify: %s\n"
             "        Name a door report for its kind, or teach the classifier." % unplaced)
n = len(here)
assert sum(len(v) for v in kinds.values()) == n

old_prose = "called a *door*, and these fourteen files are what the doors wrote."
assert s.count(old_prose) == 1, "the doors README prose sentence moved"
# WHO WROTE THE FILES HERE? DECLARE IT PER FILE, AND REFUSE ON ANY FILE NOT
# DECLARED. Three drafts of this sentence were refused, each by a door, each for
# the same reason: the split was a property of something the coordinator
# remembered rather than of the population.
#   #133 — a typed universal, "the files here are what the doors wrote", false of
#          three coordinator records.
#   #134 — an HTML marker on line one; three more files disclosed the same relay
#          on lines 3-6 and were counted on the wrong side.
#   #135 — five disclosure phrases; two cold exams disclosed the same relay in
#          words none of the five matched, so the net widened without ever
#          becoming a property of the directory.
# A fourth guess would fail the same way. THE COORDINATOR CANNOT DERIVE A TRUE
# CLAIM ABOUT ITS OWN HAND FROM ITS OWN PROSE. What it can do is declare, once,
# per file, and let the window refuse if the declaration is not exhaustive — so
# no report enters this directory undeclared — and say plainly that each entry is
# a claim a door may check by opening the file.
#
# The conservative rule for filling this in: DOOR only where the coordinator
# dispatched the door with the output path in this session and the door wrote the
# file itself. Anything inherited from an earlier landing is UNESTABLISHED, not
# door-written: an authorship claim about work this landing did not witness is
# exactly the kind that has been refused three times.
PROV_DOOR, PROV_COORD, PROV_UNSET = "door", "coordinator", "unestablished"
PROVENANCE = {
    # Dispatched this session with the output path; the door wrote the file.
    "banner-door-arch.md": PROV_DOOR,
    "banner-door-arch-cures.md": PROV_DOOR,
    "banner-door-arch-round3.md": PROV_DOOR,
    "banner-door-arch-round4.md": PROV_DOOR,
    "banner-door-arch-round5.md": PROV_DOOR,
    # The coordinator's assembly or transcription; each says so in its own header.
    "arch-door-pair-and-handoff.md": PROV_COORD,
    "arch-door-round-trip.md": PROV_COORD,
    "banner-door-evidence-cures.md": PROV_COORD,
    "records-door-119.md": PROV_COORD,
    "records-door-120.md": PROV_COORD,
    "records-door-121.md": PROV_COORD,
    # A read-only `codex exec` session against a different clone cannot write
    # here; the frame, the appended exam and the scoring rubric are the
    # coordinator's. A records door established this on PR #135.
    "arch-cold-exam-codex-run1.md": PROV_COORD,
    "arch-cold-exam-codex-run2.md": PROV_COORD,
    # Added by this landing but produced in an earlier session, so this landing
    # did not witness who typed the bytes.
    "arch-door-cures.md": PROV_UNSET,
    "banner-door-evidence.md": PROV_UNSET,
}
# Everything inherited from an earlier landing is UNESTABLISHED by default, and
# is listed explicitly rather than defaulted, so the refusal below has teeth.
for _f in ("banner-door-handoff-cure.md", "banner-door-handoff.md",
           "banner-door-letter-records.md", "cold-exam-run1.md", "cold-exam-run2.md",
           "door-manifest-rows-report.md", "freeze-remainder-banner-door-report.md",
           "freeze-remainder-door-report-round2.md", "freeze-remainder-door-report.md",
           "freeze-remainder-records-door-114.md", "records-door-115.md",
           "records-door-116.md", "records-door-117.md", "records-door-118.md"):
    PROVENANCE[_f] = PROV_UNSET

undeclared = sorted(f for f in here if f not in PROVENANCE)
if undeclared:
    sys.exit("REFUSE: evidence/doors holds file(s) whose provenance is undeclared: "
             "%s\n        Add each to PROVENANCE in this script. A report may not "
             "enter this directory undeclared -- three refusals came from a split "
             "that guessed instead of declaring." % undeclared)
by = {PROV_DOOR: [], PROV_COORD: [], PROV_UNSET: []}
for f in here:
    by[PROVENANCE[f]].append(f)
assert sum(len(v) for v in by.values()) == len(here)

new_prose = (
    "called a *door*. **Who typed the bytes here is declared per file, not "
    "inferred**: of the %d files, **%d were written by the door itself** — each "
    "dispatched with its output path and each having written its own report; "
    "**%d are the coordinator's record** of a door that reported by message, or "
    "an assembly around a read-only session that could not write here (%s); and "
    "**%d were landed by earlier landings, and this landing does not claim to "
    "know whose hand typed them**. **The coordinator is the hand that makes the "
    "landings**, so nothing in the second group is independent bytes, and nothing "
    "in the third is vouched for. The window refuses to run if any file here is "
    "undeclared, so the split is exhaustive by construction — but **each entry is "
    "the coordinator's claim about its own hand, and a door may check any of them "
    "by opening the file**. Three earlier drafts inferred this split instead — "
    "from a universal, then a line-one marker, then a list of phrases — and a "
    "records door refused each one, because every inference was drawn from what "
    "the coordinator remembered writing rather than from the directory."
    % (len(here), len(by[PROV_DOOR]), len(by[PROV_COORD]),
       ", ".join("`%s`" % f[:-3] for f in by[PROV_COORD]), len(by[PROV_UNSET])))
s = s.replace(old_prose, new_prose)

a = s.index("## Counted here, with the definitions")
# Stop at the lesson paragraph, NOT at the section after it. An earlier boundary
# swallowed "A split that sums is not a check." and the note recording that
# door-manifest-rows-report was misfiled — both landed records of doors' findings,
# which this campaign annotates rather than deletes. A door caught it before this
# window ever ran.
b = s.index("**A split that sums is not a check.**")
rows = "\n".join("| %s | %d | %s |" % (k, len(v), ", ".join("`%s`" % f[:-3] for f in v) or "—")
                  for k, _ in RULES for v in [kinds[k]])
block = (
    "## Counted here, with the definitions\n\n"
    "**%d files, measured %s.** *Definition: every `.md` in this directory except\n"
    "this README; one file per door run.* **Re-derive rather than believe this line** —\n"
    "`ls evidence/doors/*.md | grep -vc README` — because a count of a directory that\n"
    "grows is a lie waiting for the next landing. The kinds below are assigned by\n"
    "filename prefix, and the window script that writes this section refuses to run if\n"
    "it meets a name it cannot place, so the table cannot silently omit a file.\n\n"
    "| kind | count | files |\n|---|---|---|\n%s\n\n"
    "**%s = %d.**\n\n"
    % (n, datetime.date.today().isoformat(), rows,
       " + ".join(str(len(kinds[k])) for k, _ in RULES), n))
open(p, "w", encoding="utf-8").write(s[:a] + block + s[b:])
print("-- doors README re-measured and re-classified: %d files across %d kinds"
      % (n, sum(1 for k, _ in RULES if kinds[k])))
PY2

# `evidence/doors/README.md` counts a directory that grows, in FOUR places, and
# the block above reaches only one of them — it stops at the lesson anchor so
# landed door findings survive. The other three were cured by hand after every
# restore-to-clean-main, from memory, and a records door refused the landing
# three rounds running for it: #129b for two stale counts in the verdict recipe,
# #130 for a third cure that replaced a stale count with the word "every".
# A UNIVERSAL IS A COUNT OVER THE WHOLE POPULATION. The failure was never the
# arithmetic; it was state kept in a hand's memory instead of in an artifact —
# the exact thing this landing exists to end. So the window writes all four now,
# and every count it writes is derived from the table the block above just
# measured, cross-checked against the directory on disk.
python3 - "$D" <<'PY2B'
import os, re, sys
D = sys.argv[1]
doors = os.path.join(D, "evidence", "doors")
p = os.path.join(doors, "README.md")
s = open(p, encoding="utf-8").read()

# Derive from the artifact the block above just wrote, not from a second copy of
# RULES that could drift away from the first.
rows = re.findall(r"^\| ([^|]+?) \| (\d+) \| ", s, re.M)
if not rows:
    sys.exit("REFUSE: the doors README has no counted-here table to derive from; "
             "the block that writes it must run before this one.")
kinds, n = len(rows), sum(int(c) for _, c in rows)
on_disk = len([f for f in os.listdir(doors)
               if f.endswith(".md") and f != "README.md"])
if n != on_disk:
    sys.exit("REFUSE: the table sums to %d but %d files are on disk." % (n, on_disk))
WORD = {1:"One",2:"Two",3:"Three",4:"Four",5:"Five",6:"Six",7:"Seven",8:"Eight",
        9:"Nine",10:"Ten",11:"Eleven",12:"Twelve"}
if kinds not in WORD:
    sys.exit("REFUSE: %d kinds is outside the spelled range." % kinds)

CUTS = []
GLOBBED = []

def cut(text, head, tail, new, what):
    CUTS.append(what)
    for a in (head, tail):
        if text.count(a) != 1:
            sys.exit("REFUSE: doors README anchor %r occurs %d times, not once, "
                     "for %s; this window must not guess." % (a, text.count(a), what))
    i, j = text.index(head), text.index(tail)
    if i >= j:
        sys.exit("REFUSE: doors README anchors out of order for %s." % what)
    return text[:i] + new + text[j:]

# (A) the kind count in the prose lead-in
s = cut(s, "Four kinds are here:", "\n\n- **records doors**",
        "%s kinds are here:" % WORD[kinds], "the kinds lead-in")

# (B) the records-doors criterion. Its derivation is history and stays true; only
# its framing was wrong, reading "these six" as if six were the population today.
# No date is invented here: the criterion names its own six commits, and that
# list is the population the five is five of.
s = cut(s, "**The kind is the method, not the landing**:",
        "and they are records doors because of how they check",
        "**The kind is the method, not the landing**: **five of the six doors this\n"
        "  criterion covers** door a landing whose diff contains source files — every\n"
        "  one except the door on pull request #113, whose diff is two records files\n"
        "  and nothing else —\n"
        "  ", "the records-doors framing")

# (C) the kind this landing added — absent from the file it inherits
NEWKIND = (
"- **architecture doors** (`arch-door-*.md`) — check a landing's *design* rather\n"
"  than its records or its code: whether the door file carries state it should\n"
"  not, whether the instrument measures where a document would have remembered,\n"
"  whether a claim about one harness survives being read on another. They are the\n"
"  kind this landing added.\n")
if "- **architecture doors**" not in s:
    tail = "\n## How to read one"
    if s.count(tail) != 1:
        sys.exit("REFUSE: cannot place the architecture-doors bullet.")
    s = s.replace(tail, "\n" + NEWKIND + tail)

# (D) the verdict recipe, and the line-count under the first-line recipe
s = cut(s, "1. **Find the verdict.**", "The vocabulary is",
"1. **Find the verdict.** `grep -in 'verdict' <file>` — **case-insensitively**,\n"
"   because `records-door-115.md` writes `**Verdict: SAFE.**`, which neither\n"
"   case-sensitive form returns. **Read what it returns; do not count what it\n"
"   misses.** Earlier drafts of this line did the opposite and were refused for it\n"
"   more than once — for a miss count taken as a claim about the files, for\n"
"   telling a true story against a command this file never gave, and for replacing\n"
"   a stale count with the word *every*. **A universal is a count over the whole\n"
"   population**, and a count of a directory that grows is a lie waiting for the\n"
"   next landing, so this paragraph states none. Derive the miss lists against\n"
"   today's directory rather than believe a sentence about them:\n"
"   `for f in evidence/doors/*.md; do grep -qi verdict \"$f\" || echo \"$f\"; done`.\n"
"   **Cold exams** answer differently from the other kinds: a cold exam answers\n"
"   questions rather than rendering a verdict of its own, so this grep may return\n"
"   nothing for one — or may return only another door's verdict quoted verbatim\n"
"   inside a blockquote, as `cold-exam-run1.md` does.\n"
"   ", "the verdict recipe")

s = cut(s, "Fourteen lines against the fourteen rows above;",
        " excluding this README is the",
        "**%d** lines, one per door file — the same %d the table above names across\n"
        "its %d kinds, and a number that grows every time a door writes, so count the\n"
        "table rather than trust this sentence;" % (n, n, kinds),
        "the first-line recipe")

# (G) THE SEVENTH COUNTING PLACE, found by the records door of PR #131. The
# criterion's arithmetic drives clean; its classification does not. This
# repository has ZERO merge commits — it squash-merges — so "the five merge
# commits" named a thing that does not exist, and the prose put #117's branch
# head last when `d176d10` is fifth and `b677677` is #118's squash commit. A
# maker's report landing in the same diff said so at mirror-report.md:203.
s = cut(s, "over `b1084c1", "returning 0, 2, 3, 1, 1, 1 in that order.",
        "over `b1084c1 ec5fb3d e5291be c1e30c2 d176d10 b677677` — five squash\n"
        "  commits on `main` (#113, #114, #115, #116 and #118) and, **fifth in that\n"
        "  list**, `d176d10`, the branch head of #117, which closed unmerged.\n"
        "  **This repository has no merge commits at all**: it squash-merges, so\n"
        "  `git log --merges main` returns nothing. An earlier draft called these six\n"
        "  *the five merge commits and the branch head of #117* and placed #117's sha\n"
        "  last, where #118's sits —\n"
        "  ", "the records-doors criterion classification")

# (H) the last bullet still enumerating by name. Correct today, stale the moment
# a `code-door-` file arrives — which the classifier already admits.
for what, old, new in [
    ("code doors", "(`freeze-remainder-door-report.md`, `-round2.md`)",
                   "(`code-door-*.md`, `freeze-remainder-door-report*.md`)"),
]:
    if s.count(old) != 1:
        sys.exit("REFUSE: the %s enumeration occurs %d times, not once."
                 % (what, s.count(old)))
    s = s.replace(old, new)
    GLOBBED.append(what)

# (E,F) two bullets enumerate their kind by name and so go stale the moment the
# kind gains a file: records doors read "115 \u2026 118" while 119-121 existed, and
# cold exams named two of four. The other bullets already glob. Match RULES.
for what, old, new in [
    ("records doors", "`records-door-115.md` \u2026 `-118.md`,", "`records-door-*.md`,"),
    ("cold exams", "(`cold-exam-run1.md`, `-run2.md`)",
                   "(`cold-exam-*.md`, `arch-cold-exam-*.md`)"),
]:
    if s.count(old) != 1:
        sys.exit("REFUSE: the %s enumeration occurs %d times, not once."
                 % (what, s.count(old)))
    s = s.replace(old, new)
    GLOBBED.append(what)

# (I) THE VERDICT VOCABULARY WAS A UNIVERSAL, AND ITS POPULATION REFUTED IT.
# The list omitted `PASS`, which occurs across the directory and is used as an
# item verdict in headings like "## 8. NOTHING OF HIS - PASS". The previous
# round "cured" this place by adding the two words a door happened to name --
# a sample, not the population -- which is the same error one layer down.
# Driven over all 24 files, the words in use are NOT a closed set: doors coin
# `CURED`, `SURVIVED`, `BANNER SAFE`, `DOES NOT BLOCK` and more for what they
# find. A definition here can only be wrong again, so this is no longer one.
s = cut(s, "The vocabulary is", "2. **Read the refutations first.**",
"The vocabulary is **not a closed set**, and this sentence no longer pretends\n"
"   to be a definition. `SAFE`, `DO NOT LAND` and `BANNER SAFE` / `BANNER\n"
"   REFUSED` are landing-level calls; per item you will meet `VERIFIED`,\n"
"   `REFUTED`, `PASS`, `CONFIRMED`, `FLAGGED`, `PARTIAL`, `COULD NOT VERIFY`\n"
"   and `NOT ANSWERABLE` among others, because a door coins the word that fits\n"
"   what it found. **Read the line, not the label.** An earlier draft gave this\n"
"   as a closed list and a records door refuted it with `PASS`, which the list\n"
"   had never held — the list having been checked against the two words a\n"
"   previous door happened to name, which is a sample and not a population. To\n"
"   see the words actually in use, and their counts today:\n"
"\n"
"   ```sh\n"
"   grep -ohE '[*][*][A-Z][A-Z ]{2,}[*][*]' evidence/doors/*.md \\\n"
"     | LC_ALL=C sort | uniq -c | sort -rn\n"
"   ```\n"
"\n"
"   `LC_ALL=C` is not decoration: this campaign lost a count once because the\n"
"   default locale collated distinct marks as equal and `sort -u` kept one. And\n"
"   that recipe finds only the **bolded** form: a door that writes its verdict\n"
"   bare in a heading tail — `## 8. NOTHING OF HIS — PASS` — will not appear in\n"
"   its output, which is why `PASS` and `FLAGGED` are named above but absent\n"
"   below. Drop the asterisks from the pattern to catch those too.\n",
"the verdict vocabulary")

open(p, "w", encoding="utf-8").write(s)
print("-- doors README: %d kinds / %d files written into %d re-measured place(s) "
      "plus %d globbed enumeration(s): %s"
      % (kinds, n, len(CUTS), len(GLOBBED), ", ".join(CUTS + GLOBBED)))
PY2B

# EVERY DISCLOSURE IS ALSO AN INSERTION — a banner door's sentence, and this
# landing is the largest instance of it in the campaign. It transcribes five door
# reports into the tree those reports describe, and measured before the window
# ran, the records it places carry 14 e-mail occurrences, 5 register-shaped
# telephone numbers, 38 `sk-` and 10 IP addresses into `evidence/`. Every figure
# the manifest states "over the 163 that land" is therefore about to become false
# of a grep over `evidence/`, while staying true of the set it names. So say it,
# in the manifest, in this landing, rather than let the next reader find it.
python3 - "$D" <<'PY5'
import os, sys
D = sys.argv[1]
p = os.path.join(D, "evidence", "MANIFEST.md")
s = open(p, encoding="utf-8").read()
key = "**Re-swept after staging, over 161 of the 163 files that land**"
assert key in s, "the re-swept anchor moved; this landing must not guess"
note = ("*A LATER LANDING HAS SINCE ADDED FILES TO `evidence/`. Every population named\n"
        "in this section — the 156, the 161, the 163, the 172 — is a set fixed on\n"
        "2026-09-05 by this migration, not a description of the directory's contents.\n"
        "A grep over `evidence/` today returns more than any figure here, and that is\n"
        "the figures being right rather than wrong: the 156 are the rows of\n"
        "`manifest.tsv`, which `shasum -c` still proves un-drifted. **Every disclosure\n"
        "is also an insertion** — the landing that added this note also added door\n"
        "reports quoting the very strings this section counts.*\n\n")
assert note not in s
open(p, "w", encoding="utf-8").write(s.replace(key, note + key, 1))
print("-- manifest: the sweep's populations are now named as fixed sets")
PY5

# The evidence README's directory table counts THE FILES THE MIGRATION MOVED,
# not the directories' live contents, and never said so. This landing adds files
# to two of those directories, so the ambiguity becomes a wrong answer. Say it.
python3 - "$D" <<'PY3'
import os, sys
D = sys.argv[1]
p = os.path.join(D, "evidence", "README.md")
s = open(p, encoding="utf-8").read()
head = "| directory | holds | count |\n"
assert s.count(head) == 1, "the evidence README table header moved"
note = ("*The counts below are of the files the 2026-09-05 migration **moved**, which is\n"
        "the set `manifest.tsv` pins and `shasum -c` proves. They are not the directories'\n"
        "live contents: the navigation files written for this migration are excluded, and\n"
        "later landings add files here that no manifest row covers. To count what is\n"
        "actually in a directory today, count it.*\n\n")
assert note not in s
open(p, "w", encoding="utf-8").write(s.replace(head, note + head, 1))
print("-- evidence README: the table's population is now named")
PY3

# ---- the superseded checker --------------------------------------------------
if [ -e "$D/exchange/check_handoff.py" ]; then
  # PLAIN rm, NOT `git rm`. Driven in a throwaway repository 2026-09-05:
  #   plain rm      -> ` D path`, and land.sh's
  #                    `git add --pathspec-from-file` stages the deletion, exit 0
  #   git rm        -> `D  path`, and the same command dies
  #                    `fatal: pathspec ':(literal)path' did not match any files`
  # which kills the gate. That is the identical failure land.sh's own comment
  # records for renames: once a change is already IN THE INDEX the path is gone
  # from disk and `git add :(literal)<gone>` takes the whole staging step down.
  # Leave the deletion UNSTAGED and let the gate stage it, like every other path.
  rm "$D/exchange/check_handoff.py"
  echo "-- removed exchange/check_handoff.py from the tree, deletion left UNSTAGED for the gate"
else
  echo "REFUSE: exchange/check_handoff.py is already gone — was this window run twice?"; exit 1
fi

# ---- the handoff log, filled BY MEASUREMENT, never by hand --------------------
HL="$D/session/HANDOFF_LOG.md"
HEAD_SHA="$(git rev-parse --short HEAD)"
# --untracked-files=all, NOT the default. `git status --porcelain` collapses an
# untracked DIRECTORY into one line, so a landing that creates `session/`,
# `tools/`, `.cursor/`, `.devin/`, `.windsurf/` and `evidence/makers/` counts six
# where it means dozens. Measured on the dry run: 29 by the default, 54 with
# --untracked-files=all. That understatement is the exact mutation the
# instrument's maker cured in session.py hours earlier, and it was about to be
# written into that instrument's own log under a note saying every line is
# measured.
DIRTY="$(git status --porcelain --untracked-files=all | wc -l | tr -d ' ')"
STAMP="$(date '+%Y-%m-%dT%H:%M:%S%z')"
TREE="clean at $HEAD_SHA when this landing opened; $DIRTY dirty path(s) at the moment this entry was written, all of them this landing's own"
python3 - "$HL" "$STAMP" "$HEAD_SHA" "$TREE" <<'PY4'
import sys
path, stamp, sha, tree = sys.argv[1:5]
s = open(path, encoding="utf-8").read()
for marker, value in (("__STAMP__", stamp), ("__SHA__", sha), ("__TREE__", tree)):
    assert marker in s, "%s is not in the handoff log — was it filled already?" % marker
    s = s.replace(marker, value)
open(path, "w", encoding="utf-8").write(s)
print("-- handoff log filled by measurement: %s at %s, %s" % (stamp, sha, tree[:40] + "..."))
PY4
if grep -qE '__[A-Z][A-Z0-9_]*__' "$HL"; then
  echo "REFUSE: a fill marker survived the measurement pass in session/HANDOFF_LOG.md:"
  grep -noE '__[A-Z][A-Z0-9_]*__' "$HL"; exit 1
fi

# ---- the banner --------------------------------------------------------------
python3 - "$W" "$D" <<'PY'
import sys, textwrap
W, D = sys.argv[1], sys.argv[2]
p = f"{D}/fix_plan.md"
s = open(p, encoding="utf-8").read()
anchor = "## Now (top unchecked item = next pass's work)\n\n"
assert s.count(anchor) == 1, "the ## Now anchor is not unique"
t = open(f"{W}/build/banner-arch.txt", encoding="utf-8").read().strip()
assert t.startswith("**⟢ 2026-09-05 · THE CAMPAIGN BECOMES HARNESS-AGNOSTIC"), \
    "the banner does not open with its own head"
# The banner is several paragraphs. Wrap EACH one and join with a bare `>`, which
# is how every banner already in this ledger is shaped; wrapping the whole thing
# at once would collapse them into one wall of text.
paras = [p for p in t.split("\n\n") if p.strip()]
b = "\n>\n".join(
    textwrap.fill(p, width=78, initial_indent="> ", subsequent_indent="> ",
                  break_long_words=False, break_on_hyphens=False)
    for p in paras) + "\n\n"
open(p, "w", encoding="utf-8").write(s.replace(anchor, anchor + b, 1))
print("-- banner inserted at the top of ## Now")
PY

# ---- read back, wrap-safe ----------------------------------------------------
echo "=== read-back ==="
python3 - "$W" "$D" <<'PY'
import re, sys
W, D = sys.argv[1], sys.argv[2]
def norm(t):
    t = re.sub(r'^\s*>\s?', '', t, flags=re.M)
    return re.sub(r'\s+', ' ', t).strip()
plan = norm(open(f"{D}/fix_plan.md", encoding="utf-8").read())
want = norm(open(f"{W}/build/banner-arch.txt", encoding="utf-8").read())
print("   banner present in fix_plan, whole and wrap-safe:", want in plan)
PY
echo "   fix_plan: $(git diff --numstat fix_plan.md | awk '{print "+"$1" -"$2}')  (removed must be 0)"
# --untracked-files=all, like the handoff-log fill above: the default collapses a
# new directory into one line, and this landing creates six of them.
echo "   dirty paths: $(git status --porcelain --untracked-files=all | wc -l | tr -d ' ')"
echo "   deletions, unstaged as the gate needs them: $(git status --porcelain | grep -c '^ D')  (expect 1)"
echo "   deletions already staged: $(git status --porcelain | grep -c '^D ')  (MUST be 0 — a staged deletion kills the gate's staging step)"
# THE PERSON-DATA GUARD, HERE AND NOT ONLY IN THE GATE. The instrument's maker
# argued against duplicating this rule into `session.py verify` and was right:
# `verify` holds invariants, a copy of the register would fork its definition,
# and the real rule already runs in under a second with no database. So the
# window runs THE rule rather than a copy — and it runs it before the gate does,
# because a person-data defect found here costs a re-copy and one found there
# costs a ten-minute gate. This landing was going to red on three files until
# this check was written.
echo "   the person-data guard, the real rule and not a copy:"
# ONLY the register suite here, not test_pii: driven 2026-09-05, test_pii imports
# psycopg and connects to db_util.DSN in setUpClass, so it needs a container. The
# register suite is the one that catches this class and it needs nothing. The gate
# runs both a few minutes later.
if python3 -m unittest packages.spine.tests.test_fictional_register > /tmp/pii-window.$$ 2>&1; then
  echo "     $(tail -3 /tmp/pii-window.$$ | tr '\n' ' ')"
else
  echo "REFUSE: the person-data guard is RED on the tree this window just built."
  tail -30 /tmp/pii-window.$$
  rm -f /tmp/pii-window.$$
  exit 1
fi
rm -f /tmp/pii-window.$$
echo "   session.py verify (repo-relative, pre-gate):"
# The instrument is EXPECTED to fail one check here: the tree is dirty and the
# state file this window just placed declares in_flight = "none" — right for the
# state that lands, wrong for this moment. It prints BELIEVE THE WORLD, which is
# the instrument working. Under `set -e` that truthful non-zero exit killed the
# window at its own final line, every round, so this read-back never once
# printed with its READY line. A report step must not be able to fail the run.
python3 tools/session.py verify 2>&1 | tail -3 | sed 's/^/     /' || true
echo
echo "READY — gate with:"
echo "  nohup scripts/land.sh $W/build/land-msg-arch.txt > $W/captures/land-capture-arch.txt 2>&1"
