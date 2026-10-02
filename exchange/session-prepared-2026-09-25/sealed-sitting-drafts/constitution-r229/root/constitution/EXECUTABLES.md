## §22 Embedded Executables

*The machine teeth — materialized once, edited here, never forked, enforced by the oracle's drift and Card guards (E4.2). Commands live only in the GATES list (E4.3); the covenant's machine shadow beside it in GATE_CHECKS; runtime knobs in `loop.sh` env vars.*

The sole active five-block source is this companion (E4.5). In a public clone carrying the root, Vision, companion, independent enforcement root and exact history snapshot, use this reproduction recipe after lawful seating:
```text
python3 evals/check_pins.py
python3 - <<'MATERIALIZE'
import runpy
from pathlib import Path
gate = runpy.run_path("evals/check_pins.py", run_name="constitution_bootstrap")
if gate["main"]() != 0:
    raise SystemExit("refusing extraction: incomplete, unpinned or over-budget package")
blocks = gate["section22_blocks"]()
for path, body in blocks.items():
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(body.encode("utf-8"))
MATERIALIZE
chmod +x loop.sh
```
All five bodies are validated before any materialized write. The enforcement-root adjustment below is a prerequisite to this recipe; the old extractor is insufficient. Commands remain in this companion's embedded GATES. Edit the selected source, then reproduce every affected materialized target; no hand-edited target becomes source.

<!-- EXECUTABLE: loop.sh BEGIN -->
```
#!/usr/bin/env bash
#
# loop.sh — the minimal agentic feedback loop. Materialized from constitution/EXECUTABLES.md (E4.5).
#
# Each iteration:
#   1. feed the per-loop instruction (extracted from the canon) to your agent —
#      it orients, does ONE item, tests it, verifies it, commits
#   2. run the oracle (the success condition the agent can't fake)
#   3. stop only when the agent signalled completion AND the oracle is green
#
# Usage:
#   export AGENT_CMD="<your agent CLI, headless/non-interactive>"
#   ./loop.sh
#
set -uo pipefail

# --- config (override via env) ----------------------------------------------
AGENT_CMD="${AGENT_CMD:?Set AGENT_CMD to your agent CLI headless command}"
# THE CANON IS A FIXED PATH, NEVER AN ENV OVERRIDE. An environment variable that
# repoints the reference document is a bypass with no logging. A plain assignment,
# so an exported value cannot reach it. Removed here, at `evals/run_evals.py`'s
# Card guard, and at its drift guard — all three sites, because the class is the
# bypass, not any one line. THIS THIRD SITE IS RATIFIED ON THE RECORD at
# `1_Truth/decisions/2026-08-19-amendment-1-the-four-rulings-the-seal-act-needed.md`
# (vault `f17bd89`): FO-1 order 5 covered the two oracle sites and expressly
# DEFERRED this one, and an earlier draft of this comment cited it anyway. A
# citation that does not resolve to a committed record is the defect that door
# caught; it is corrected here rather than quietly dropped.
CANON="3_Engineering.md"
# Verify the complete package before relying on its fixed-root loop instruction.
python3 evals/check_pins.py || exit 1
PROMPT_FILE="${PROMPT_FILE:-}"          # optional override; default = extract from canon
SUCCESS_CMD="${SUCCESS_CMD:-python evals/run_evals.py}"   # must exit 0 when "done"
MAX_ITERS="${MAX_ITERS:-25}"            # hard iteration cap so you never run away
MAX_WALL_SECS="${MAX_WALL_SECS:-0}"     # wall-clock budget in seconds; 0 = no cap
# Token budgets cannot be metered tool-agnostically from bash — enforce them via your
# agent CLI budget flag. The wall-clock cap is the loop-level backstop.
SLEEP_SECS="${SLEEP_SECS:-2}"           # small backoff between loops
DONE_FILE="${DONE_FILE:-.loop_done}"    # agent writes this when it believes it is finished

# Sub-agent caps — exported so the per-loop instruction / harness policy can honor them.
export SUBAGENT_MAX_DEPTH="${SUBAGENT_MAX_DEPTH:-5}"
export SUBAGENT_MAX_CONCURRENT="${SUBAGENT_MAX_CONCURRENT:-8}"
export SUBAGENT_MAX_TOTAL="${SUBAGENT_MAX_TOTAL:-100}"
# ---------------------------------------------------------------------------

command -v git >/dev/null || { echo "git is required"; exit 1; }

# Resolve the per-loop instruction: PROMPT_FILE override, else the single source of
# truth — the markered block inside the canon. Exact-line matches so the embedded
# copy of this script inside the canon can never confuse the extraction.
MB='<!-- PER-LOOP-INSTRUCTION:BEGIN -->'
ME='<!-- PER-LOOP-INSTRUCTION:END -->'
get_prompt() {
  if [[ -n "$PROMPT_FILE" ]]; then
    cat "$PROMPT_FILE"
  else
    awk -v b="$MB" -v e="$ME" '$0==b{f=1;next} $0==e{f=0} f' "$CANON" \
      | grep -v '^```'
  fi
}
PROMPT_TEXT="$(get_prompt)"
[[ -n "$PROMPT_TEXT" ]] || { echo "✗ Could not resolve the per-loop instruction (markers missing in $CANON?)"; exit 1; }

rm -f "$DONE_FILE"
echo "▶ loop.sh | agent: $AGENT_CMD | cap: $MAX_ITERS iters | canon: $CANON"

for ((i=1; i<=MAX_ITERS; i++)); do
  echo ""
  echo "──────────── iteration $i/$MAX_ITERS ─────────────────────────────────"

  # Wall-clock budget check (the loop-level cost backstop).
  if [[ "$MAX_WALL_SECS" != "0" && "$SECONDS" -ge "$MAX_WALL_SECS" ]]; then
    echo "⛔ Hit wall-clock budget (${MAX_WALL_SECS}s) after $((i-1)) iterations."
    echo "   Inspect fix_plan.md and the diff; recover with: git reset --hard <good-commit>"
    exit 1
  fi

  # Checkpoint the current state so a bad iteration is always recoverable.
  git add -A >/dev/null 2>&1 || true
  git commit -m "loop: checkpoint before iteration $i" >/dev/null 2>&1 || true

  # 1) One agent pass. The trailing guard means a single agent error does not kill
  #    the loop — the next iteration recovers from durable state.
  printf '%s\n' "$PROMPT_TEXT" | $AGENT_CMD || true

  # 2) The oracle (independent of the agent claims).
  if $SUCCESS_CMD; then
    EVALS_PASS=1; echo "✓ oracle PASSED"
  else
    EVALS_PASS=0; echo "✗ oracle failed — will iterate"
  fi

  # 3) Two-key stop: agent completion signal AND a green oracle.
  if [[ -f "$DONE_FILE" && "$EVALS_PASS" == "1" ]]; then
    echo ""
    echo "✅ LOOP COMPLETE after $i iterations (agent signalled done + oracle green)."
    git add -A >/dev/null 2>&1 || true
    git commit -m "loop: complete after $i iterations" >/dev/null 2>&1 || true
    exit 0
  fi

  # Agent claimed done but the oracle disagrees: clear the claim and keep going.
  [[ -f "$DONE_FILE" && "$EVALS_PASS" != "1" ]] && { rm -f "$DONE_FILE"; echo "↺ agent said done but oracle red — continuing"; }

  sleep "$SLEEP_SECS"
done

echo ""
echo "⛔ Hit iteration cap ($MAX_ITERS) without completing. Inspect fix_plan.md and the diff."
echo "   Recover a known-good state with:  git reset --hard <good-commit>"
exit 1
```
<!-- EXECUTABLE: loop.sh END -->

<!-- EXECUTABLE: evals/run_evals.py BEGIN -->
```
#!/usr/bin/env python3
"""
run_evals.py — the oracle / success condition, with zero dependencies.
Materialized from constitution/EXECUTABLES.md (E4.5).

This file defines, in machine-checkable form, what "done and correct" means.
The loop runs it after every iteration; CI runs the same thing on every PR.
Exit 0 = green. Anything else = keep working.

Five layers:

  0.   DRIFT  — every materialized executable must byte-match its embedded block in
                the companion (constitution/EXECUTABLES.md). "Edit here, never fork,"
                machine-enforced: any divergence or missing file fails RED.
  0.5  CARD   — the covenant kernel embedded in the canon must hash-match the pinned
                constant below. The Card changes only via the constitution's
                amendment process; tampering or drift fails RED.
  1.   GATES  — the repo's REAL commands (tests, typecheck, lint, build), each of which
                must exit 0. This is the ONLY place real commands live — the canon
                never names them in prose. Wire them in the canon's embedded block,
                then re-run the bootstrap.
  1.5  GATE_CHECKS — the covenant's machine-representable shadow (§E3.4):
                schema invariants, action-plane typing, policy floors, PII lint,
                exit-drill freshness. Wire as the repo gains the surfaces; unwired
                entries warn and never count as a pass.
  2.   SCORED — plain-language assertions scored by a check function with a pass
                threshold, for behavior a unit test can't express. Start with
                exact/contains checks; swap in a model-graded check later if needed.

An UNWIRED oracle fails RED by design: if no gate executes and no scored case exists,
the result is a failure — an empty oracle must never look green.

Edit GATES, GATE_CHECKS, and CASES in the canon's embedded block, re-materialize, then:
python evals/run_evals.py
"""
from __future__ import annotations
import hashlib, os, re, subprocess, sys, shlex

# ── Layer 1: deterministic gates — put your repo's REAL commands here ─────────
GATES: list[tuple[str, str]] = [
    # ("label", "shell command that must exit 0")
    # Wired 2026-07-31, Build Phase 1 first commit (D-009 item 1 / D-076):
    # the repo's real surface today is its canon — the one real gate is the
    # pin + canonical-set check. Workspace rows (tests, typecheck, lint,
    # build) land as D-009 items 2–4 create the surfaces they run against.
    ("canon-pins", "python3 evals/check_pins.py"),
    # Wired 2026-07-31 (G-4 / D-079 — anchor-branch riding the founder's
    # written completion command as its amendment, disclosed there): the H-5
    # state-spec suite — the explicit-state model checker + every law-pinned
    # case, stdlib-only; the spine's first real test gate.
    # SHARDED 2026-08-11 (the founder's ruled lever 2). The suite's ~19
    # minutes were never its assertions: 64 `start_db()` call sites each
    # stand up a container and apply 88 migrations before their first
    # assert, one after another, and two constants in db_util.py were the
    # only reason that was serial. Measured on a 10-core machine: 19 min
    # serial → 291s at 6 workers, the same 968 tests.
    # The runner splits the modules across worker processes, each
    # with its OWN container and port (SPINE_TEST_WORKER) — which KEEPS the
    # one-test-process law rather than bending it: the law asks for DATABASE
    # ISOLATION PER PROCESS, and there is still exactly one process per
    # database. Same modules, same asserts, same discovery pattern; only the
    # process count changed. The runner REFUSES to start unless every
    # discovered module is assigned to exactly one shard, because a shard
    # that quietly drops a module runs faster and prints the same word.
    ("spine-statespec", "python3 evals/statespec_shards.py"),
    # Wired 2026-07-31 (G-5; D-079's disclosed anchor-branch authority;
    # wire-AFTER-proof — the harness ran GREEN on real PostgreSQL before this
    # row existed): the LIVE migration apply + catalog-level RLS proof +
    # sealed-store teeth, via the Live-rule Docker protocol. A daemon-down
    # machine reads an honest RED; CI's runners carry docker natively.
    ("db-apply", "python3 db/apply_harness.py"),
]

# ── Layer 1.5: covenant gate checks (§E3.4) ─────────────────────
# Wire each as the product repo gains the surface it guards. A placeholder is
# NOT a warning any more — since the 2026-08-19 amendment a command that does
# not exist FAILS the run (E3.3), so a row here is a promise that something
# real runs.
#
# WIRED AND WAIVED-IN-PLACE 2026-08-19, by the founder's ruling recorded at
# `1_Truth/decisions/2026-08-19-amendment-1-the-four-rulings-the-seal-act-needed.md`
# (vault `f17bd89`) — RECORDED BEFORE IT TOUCHED THESE BYTES.
#
# ALL SIX STAY DECLARED. Three had a real referent in this tree, MEASURED on
# 2026-08-19, and are wired to it. Three had none; they keep their row and
# carry a founder-dated waiver in GATE_CHECK_WAIVERS below. Nothing is deleted.
#
# WHY IN PLACE RATHER THAN DELETED, in the founder's terms:
#   · it is what the door literally says — GROUNDWORK AC-8 permits "a
#     founder-dated waiver PER UNWIRED CHECK": per check, in place;
#   · it keeps every PINNED floor true with no amendment —
#     `exchange/MERGED_FLOORS_PROPOSAL.md`'s AC-8 reads "24 oracle meta-tests
#     (6 GATE_CHECKS × 4)" and is a START MANIFEST member under FLOORS_SHA256,
#     so six declared keeps that arithmetic exact and the pin does NOT move;
#   · it keeps CONTINUITY_CHARTER.md's definition of campaign-done — "the six
#     GATE_CHECKS wired and proven to have executed" — REACHABLE, where
#     deletion would have made it permanently unreachable;
#   · it leaves E19.7 unstrained: nothing weakened, deleted, skipped, bypassed.
#     The three waived checks stay visible as debts, in every run's output.
#
# A WAIVER IS NOT THE FAIL-OPEN WEARING A NEW HAT. The branch that excused any
# missing command now FAILS (E3.3). A waiver excuses exactly one named row, is
# dated, cites its record, prints on every single run, and is refused for any
# row that is not in the dict. An unwired check with no waiver is RED.
#
# CEILING, NAMED: the three wired rows run modules `spine-statespec` already
# runs, so their assertions execute twice per gate. That is the price of E3.4's
# covenant layer being a NAMED, separately-verdicted surface instead of a line
# item inside a 1,500-test suite — and of AC-8's "actually EXECUTED" being
# observable. Collapse it only if the cost is measured, never to shorten output.
#
# AMENDED 2026-08-29 (this ceremony). The three counts above — "Three had a
# real referent … Three had none", "The three waived checks", "the three
# wired rows" — describe 2026-08-19 and are KEPT EXACTLY AS WRITTEN, because
# this file corrects by appending and never by rewriting. AS OF TODAY IT IS
# FOUR WIRED AND TWO WAIVED: `policy-floors` was wired the hour its debt was
# paid, per the record on its own row below, and its assertions join the ones
# that execute twice per gate. SIX STILL STAY DECLARED, so AC-8's
# "6 GATE_CHECKS × 4" arithmetic holds and FLOORS_SHA256 does not move.
GATE_CHECKS: list[tuple[str, str]] = [
    # WIRED: asserts a notice's owner_ref, its approval (approver_ref + reason
    # + approved_at) and its expiry — E3.4's "every notice carries owner,
    # approval, expiry", with the DB's own `expiry_in_flight` constraint under it.
    ("notice-invariants",   "python3 -m unittest packages.spine.tests.test_console_notices"),
    ("judgment-invariants", "<schema test: every adverse judgment carries authority citation + bounds-check + reason + appeal path>"),
    # WIRED: G-14 drives §5.1's typed edge — "no U-step output reaches the
    # action plane except through the typed decision layer (E5.2 — the
    # injection firewall, by architecture)" — including the ValidationError leg.
    ("action-plane-typed",  "python3 -m unittest packages.spine.tests.test_understand"),
    # WIRED 2026-08-29 (the batched §22 re-seal, D-123 ruling 6): E5.3's four
    # floors asserted AS A SET — the exact command this row has always claimed —
    # under a totality binding (no floor without a probe, no probe without a
    # declared floor) with per-floor names, so a RED says WHICH floor fell. The
    # probes drive real Postgres for the floors whose rules live in schema, in a
    # grant and in a policy row. Landed by D-121; floor 3's schema half by D-124.
    # WIRED IN PLACE, NOT MOVED TO GATES: the row stays declared here because
    # six is load-bearing — AC-8's "24 oracle meta-tests (6 GATE_CHECKS × 4)" is
    # pinned under FLOORS_SHA256, and CONTINUITY_CHARTER's campaign-done ("the
    # six GATE_CHECKS wired and proven to have executed") must stay reachable.
    ("policy-floors",       "python3 -m unittest packages.spine.tests.test_policy_floors"),
    # WIRED: the static repo-wide person-data scan (no person-data LITERAL in
    # the tree) plus its runtime companion (no person-data reaches the model in
    # a prompt built from live data). Both read `packages/spine/pii.py`, so
    # they cannot drift from each other.
    ("pii-lint",            "python3 -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii"),
    ("exit-drill",          "<Gate 4: export + rebuild drill fresh within the quarter>"),
]

# The founder-dated waivers AC-8's door asks for — one per unwired check, each
# naming what it is, why it is unwired, and that it is WAIVED, NOT REMOVED.
# Only a label present here is excused; every other row must run a real command.
# A waiver is lifted by wiring the row, never by deleting it.
GATE_CHECK_WAIVERS: dict[str, str] = {
    "judgment-invariants":
        "WAIVED (founder, 2026-08-19, amendment 1 / vault f17bd89) — NOT REMOVED. "
        "No adverse-judgment surface exists in this repo yet: no authority-citation "
        "field, no bounds-check, no appeal path, and §18 still records the "
        "Judge-Agent charter as owed before the first feature that can judge a "
        "person. The waiver lifts in the act that builds that surface — a judgment "
        "the machine can make is what Gate 1 exists for, and may not ship unguarded.",
    # "policy-floors" — WAIVER RETIRED 2026-08-29. HIS RULING (Eighth Council
    # ruling 6, re-affirmed with the §22 re-seal risk seen); THIS HAND EXECUTED
    # it under his 2026-08-29 exemption, on his live command — his word, not his
    # keystrokes, and the record says so rather than dressing one as the other.
    # The 2026-08-19 amendment-1 text said the debt was "OWED, and visibly owed
    # on every run": D-121 landed `test_policy_floors.py` — the four floors
    # failing closed AS A SET, the command this row always claimed — and D-124
    # made floor 3's second half real in schema (0112). The row above is WIRED
    # and now EXECUTES.
    # THE FORM MATTERS, AND THE SHEET'S FIRST OPTION WOULD HAVE BROKEN IT: a
    # struck "retire-form" left as a VALUE here keeps the label in this dict, and
    # the runner below filters every waived label OUT of execution. The row would
    # have printed a retirement sentence while never running — the fail-open
    # wearing a new hat, which the comment above this dict refuses by name.
    "exit-drill":
        "WAIVED (founder, 2026-08-19, amendment 1 / vault f17bd89) — NOT REMOVED. "
        "There is no deployment, no infrastructure to rebuild and no restore "
        "target; DEPLOY_COUNCIL.md names IaC as what will make the drill's "
        "'rebuild' a command, and it does not exist yet. test_proof_export.py "
        "round-trips a sealed proof through a file — the verifier half, carrying no "
        "freshness clock — so naming it here would report a quarterly operational "
        "drill as done by running a unit test. Lifts at the first environment; "
        "Gate 4 is 'built to be left', and an undrilled exit is a lock-in.",
}

# ── Layer 2: scored behavioral cases (optional; grow over time) ───────────────
# Each case: (name, fn) where fn() returns True on pass. Keep them fast and hermetic.
def _example_case() -> bool:
    # Replace with a real check, e.g. call your function/endpoint and assert on output.
    return True

CASES: list[tuple[str, "callable"]] = [
    # ("response includes specific detail, not just a count", _example_case),
]
PASS_THRESHOLD = 1.0  # fraction of CASES that must pass (1.0 = all)

# ── The canon: a FIXED path, read by both guards below ───────────────────────
# NOT an environment override. `CANON_FILE` used to sit here and at the Card
# guard, and it let the reference document be repointed at run time with no
# logging — a bypass of the two guards that read it. REMOVED at all three sites
# by the founder's written amendment of 2026-08-19: the two oracle sites under
# FO-1 order 5, and `loop.sh` — which FO-1 expressly DEFERRED — ratified at
# `1_Truth/decisions/2026-08-19-amendment-1-the-four-rulings-the-seal-act-needed.md`
# (vault `f17bd89`). A hand that wants a different canon edits this line in the
# embedded block and re-materializes, which the §22 seal then sees.
CANON = "constitution/EXECUTABLES.md"

# ── Layer 0.5: the Card — covenant kernel, present and untampered ────────────
# sha256 of the canon's Card block (between the CARD markers, exclusive).
# Changes ONLY when 1_Truth/3_Engineering.md §0 changes via its amendment process.
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
_CB = "<!-- CARD:" + "BEGIN -->"
_CE = "<!-- CARD:" + "END -->"

def run_card_guard() -> bool:
    try:
        data = open("3_Engineering.md", "rb").read()
        begin, end = _CB.encode(), _CE.encode()
        source_lines = data.splitlines()
        if source_lines.count(begin) != 1 or source_lines.count(end) != 1:
            raise ValueError("missing or duplicate fixed-root Card marker")
        if source_lines.index(begin) >= source_lines.index(end):
            raise ValueError("reversed fixed-root Card markers")
        block = data.split(begin, 1)[1].split(end, 1)[0]
    except (OSError, ValueError) as exc:
        print(f"• card: ✗ incomplete fixed-root Card: {exc}")
        return False
    good = hashlib.sha256(block).hexdigest() == CARD_SHA256
    print("• card: ✓ intact" if good else "• card: ✗ Card content differs from its pin")
    return good

# ── Layer 0: drift guard — materialized files must match this canon ──────────
def extract_blocks(text: str) -> dict[str, str]:
    """Read the complete fixed five-block set; refuse ambiguous structure."""
    expected = {".github/workflows/ai-code-gates.yml", ".gitignore",
                "evals/run_evals.py", "evals/statespec_shards.py", "loop.sh"}
    begin = re.compile(r"^<!-- EXECUTABLE: (\S+) BEGIN -->$")
    blocks, name, state, buf = {}, None, "outside", []
    fence = chr(96) * 3
    if not text.endswith("\n") or "\r" in text:
        raise ValueError("executable source must be UTF-8 with LF endings")
    for number, line in enumerate(text.split("\n")[:-1], 1):
        marker = line.lstrip().startswith("<!-- EXECUTABLE")
        if state == "outside":
            match = begin.fullmatch(line)
            if match:
                name = match.group(1)
                if name not in expected or name in blocks:
                    raise ValueError(f"unexpected/duplicate executable at {number}")
                state, buf = "opening", []
            elif marker:
                raise ValueError(f"malformed/orphan executable marker at {number}")
        elif state == "opening":
            if line != fence:
                raise ValueError(f"missing exact opening fence at {number}")
            state = "body"
        elif state == "body":
            if line == fence:
                state = "ending"
            elif marker or line.startswith(fence):
                raise ValueError(f"nested marker or malformed fence at {number}")
            else:
                buf.append(line)
        else:
            if line != f"<!-- EXECUTABLE: {name} END -->" or not buf:
                raise ValueError(f"mismatched end or empty executable at {number}")
            blocks[name] = "\n".join(buf) + "\n"
            name, state = None, "outside"
    if state != "outside" or set(blocks) != expected:
        raise ValueError("incomplete executable structure or missing five-block member")
    return blocks

def run_drift_guard() -> bool:
    try:
        text = open(CANON, "rb").read().decode("utf-8")
        blocks = extract_blocks(text)
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"• drift: ✗ incomplete executable source: {exc}")
        return False
    ok = True
    for path, want in sorted(blocks.items()):
        try:
            have = open(path, "rb").read()
        except OSError:
            have = None
        good = have == want.encode("utf-8")
        ok = good and ok
        print(f"• drift: {'✓' if good else '✗'} {path}")
    return ok

# ─────────────────────────────────────────────────────────────────────────────
def run_command_list(items: list[tuple[str, str]], kind: str) -> tuple[bool, int]:
    ok, executed = True, 0
    for label, cmd in items:
        print(f"• {kind}: {label:<22} $ {cmd}")
        try:
            r = subprocess.run(shlex.split(cmd), capture_output=True, text=True, timeout=1800)
        except FileNotFoundError:
            # AMENDED 2026-08-19 by the founder's written amendment (v1.21).
            # This branch used to `continue` WITHOUT touching `ok`: a gate whose
            # command did not exist reported as not-a-failure, and all six
            # GATE_CHECKS did exactly that for the whole campaign (the first
            # office measured it against itself, `audits/2026-08-03_monthly.md`).
            # E3.3: "An unwired oracle fails red. Absence of verification is
            # failure, not pass." A missing gate is now a FAILURE.
            ok = False
            print(f"  ✗ command not found — a missing gate is a FAILURE, not a skip: {cmd}")
            continue
        except subprocess.TimeoutExpired:
            print("  ✗ TIMEOUT"); ok = False; executed += 1; continue
        executed += 1
        if r.returncode == 0:
            print("  ✓ pass")
        else:
            ok = False
            print(f"  ✗ FAIL (exit {r.returncode})")
            tail = (r.stdout + r.stderr).strip().splitlines()[-15:]
            print("    " + "\n    ".join(tail))
    return ok, executed

def run_cases() -> bool:
    if not CASES:
        return True
    passed = 0
    for name, fn in CASES:
        try:
            good = bool(fn())
        except Exception as e:
            good = False; print(f"• case: {name} — raised {e!r}")
        print(f"• case: {name:<40} {'✓' if good else '✗'}")
        passed += good
    frac = passed / len(CASES)
    print(f"  scored: {passed}/{len(CASES)} = {frac:.0%} (threshold {PASS_THRESHOLD:.0%})")
    return frac >= PASS_THRESHOLD

def main() -> int:
    print("== run_evals: the oracle ==")
    drift_ok = run_drift_guard()
    card_ok = run_card_guard()
    gates_ok, executed = run_command_list(GATES, "gate")
    # A WAIVED CHECK IS PRINTED, NEVER SKIPPED SILENTLY. The row stays declared
    # (six, always), its waiver is dated and cites its record, and a reader of
    # any run sees the debt. Only labels in GATE_CHECK_WAIVERS are held back;
    # every other row goes to run_command_list, where a command that does not
    # exist is a FAILURE (E3.3) rather than the old warning.
    for label, _ in GATE_CHECKS:
        if label in GATE_CHECK_WAIVERS:
            print(f"• gate-check: {label:<22} ⊘ {GATE_CHECK_WAIVERS[label]}")
    checks_ok, checks_executed = run_command_list(
        [row for row in GATE_CHECKS if row[0] not in GATE_CHECK_WAIVERS],
        "gate-check")
    cases_ok = run_cases()
    ok = drift_ok and card_ok and gates_ok and checks_ok and cases_ok
    if executed == 0 and not CASES:
        ok = False
        print("✗ ORACLE UNWIRED: no gate executed and no scored cases exist.")
        print("  Edit GATES in evals/run_evals.py — an empty oracle must never be green.")
    print("== RESULT:", "GREEN ✅" if ok else "RED ❌", "==")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
```
<!-- EXECUTABLE: evals/run_evals.py END -->

<!-- EXECUTABLE: .github/workflows/ai-code-gates.yml BEGIN -->
```
# CI gate: the same oracle the loop runs locally blocks the merge.
# Materialized from constitution/EXECUTABLES.md (E4.5).
# Make this workflow a REQUIRED status check in your branch protection.

name: ai-code-gates

on:
  pull_request:
    branches: [ main ]
  push:
    branches: [ main ]

permissions:
  contents: read
  pull-requests: write   # only needed for the optional AI-review job

jobs:
  # THE SHARDS RUN IN PARALLEL, ONE JOB EACH — the founder's ruling
  # 2026-08-19 (`1_Truth/decisions/2026-08-19-amendment-2-the-gate-runs-its-
  # shards-in-parallel.md`). CI derives its shard count from CPU count, so a
  # small runner collapsed the suite to ONE shard: 1544s against the ruled
  # 1800s cap, and v1.21's added tests pushed it over — `spine-statespec: ✗
  # TIMEOUT`. Raising the cap was weighed and REFUSED, with the reason
  # recorded: it preserves the serial/parallel divergence between CI and every
  # local run, which is exactly the condition that hid a partition-dependent
  # defect for the length of the campaign.
  #
  # **EACH JOB RUNS THE WHOLE ORACLE, NOT A PIECE OF IT** — `run_evals.py`,
  # the same command `loop.sh` runs, with only SPINE_SHARD_INDEX narrowing the
  # SUITE. That is deliberate and it is the expensive choice: drift, the Card
  # guard, canon-pins, db-apply and the gate-checks each run six times. The
  # cheap alternative — one job for the suite, one for "the rest" — needs the
  # oracle to learn how to omit a gate, and an oracle with an off-switch for
  # one of its own rows is a fork of "done" waiting for the day someone sets
  # it. Actions minutes are the thing the founder budgeted; the oracle's
  # single meaning is not.
  #
  # `fail-fast: false` because six shards that all fail should report six
  # failures, not the first one and five cancellations.
  gates:
    name: shard ${{ matrix.shard }} of 6
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        shard: [1, 2, 3, 4, 5, 6]
    steps:
      - uses: actions/checkout@v4

      # Interpreter for the oracle executable itself.
      - uses: actions/setup-python@v5
        with:
          python-version: "3.14"

      - name: Install toolchain
        run: |
          # D-081.4: runtime deps enter by declared install; a missing dep
          # FAILS the suite, never skips. Pins mirror
          # packages/spine/pyproject.toml (the human-readable declaration).
          python -m pip install --quiet "psycopg[binary]==3.3.4" \
            "fastapi==0.141.1" "uvicorn==0.52.0" "procrastinate==3.9.0" \
            "httpx==0.28.1"

      # D10 keeps the copy tooth in the standalone Python oracle and gives
      # its single syntax extractor the same locked toolchain as web-tests.
      # Missing Node/TypeScript refuses; no skip or second copy definition.
      - uses: actions/setup-node@v4
        with:
          node-version: "22"
          cache: npm
          cache-dependency-path: web/package-lock.json
      - name: Install the console syntax toolchain for the oracle
        run: npm ci
        working-directory: web

      # THE MATRIX AND THE PARTITION WIDTH MUST BE THE SAME NUMBER, and one
      # of the two ways they can disagree is SILENT. A matrix LARGER than
      # SPINE_SHARDS already refuses loudly — the runner rejects an index
      # outside 1..n with exit 1. A matrix SMALLER does not: shards 5 and 6
      # would simply never run, every leg would be green, and the aggregate
      # would be green over a suite missing a third of itself. That is the
      # false green this whole amendment exists to stop, so it is checked
      # rather than trusted to a comment. `strategy.job-total` is the leg
      # count this job ACTUALLY belongs to, which is why it is read here
      # instead of restating the literal in the matrix above.
      - name: The matrix must be exactly the partition width
        env:
          SPINE_SHARDS: 6
          JOB_TOTAL: ${{ strategy.job-total }}
        run: |
          if [ "$JOB_TOTAL" != "$SPINE_SHARDS" ]; then
            echo "✗ the matrix has $JOB_TOTAL legs but SPINE_SHARDS=$SPINE_SHARDS."
            echo "  A matrix narrower than the partition width drops shards"
            echo "  silently and still reports green. Change both together."
            exit 1
          fi
          echo "✓ matrix legs ($JOB_TOTAL) = partition width ($SPINE_SHARDS)"

      # The SAME command loop.sh uses. One source of truth for "done".
      # SPINE_SHARDS is the partition WIDTH and must equal the matrix's own
      # size; SPINE_SHARD_INDEX is this job's 1-based slice of it. The runner
      # computes the whole partition and audits it whole before running one
      # slice, so CI's partition IS the local one rather than a second scheme.
      - name: Run the oracle
        env:
          SPINE_SHARDS: 6
          SPINE_SHARD_INDEX: ${{ matrix.shard }}
        run: python evals/run_evals.py

  # THE CONSOLE'S OWN WITNESSES — wired 2026-08-29 by the Ninth Council's
  # ruling 2 (the maximal ceremony); his ruling, this hand's execution under
  # his 2026-08-29 exemption. They had NEVER run in CI before this job
  # (the crucible manifest's V-O02). MEASURED AT WIRING, not quoted from the
  # sheet: 226 tests across 9 files, 24.3s, all green (`npx vitest run` in
  # `web/`, 2026-08-29). The sheet said 191/7; measured at wiring it is 226/9,
  # and the measured number is what a sealed byte may carry. One job, not sharded: the
  # whole suite runs in well under a minute. vitest is a devDependency and is
  # named directly rather than through `npm test`, so this workflow states
  # exactly what executes.
  web-tests:
    name: console witnesses (vitest)
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: "22"
          cache: npm
          cache-dependency-path: web/package-lock.json
      - name: Install the console's dependencies
        run: npm ci
        working-directory: web
      - name: The console's witnesses must be green
        run: npx vitest run
        working-directory: web

  # THE ONE STABLE CONTEXT. Branch protection names THIS, not six matrix legs
  # that renumber the moment the shard count changes. `needs.gates.result` is
  # the aggregate of every leg — `success` only when all six were green — and
  # `if: always()` is what makes this job run (and fail) when a leg failed
  # instead of being skipped into a green-looking absence.
  #
  # **A SKIPPED REQUIRED CHECK CAN READ AS A PASS**, so every non-success
  # result is named and refused explicitly rather than falling through.
  success-condition:
    name: success-condition (the oracle)
    runs-on: ubuntu-latest
    needs: [gates, web-tests]
    if: always()
    steps:
      - name: Every shard must be green
        run: |
          result='${{ needs.gates.result }}'
          echo "aggregate of the six shard jobs: $result"
          if [ "$result" != "success" ]; then
            echo "✗ the sharded oracle did not come back green ($result)."
            echo "  Open the 'shard N of 6' jobs above: the failing shard"
            echo "  prints its own tail. This context is the aggregate and"
            echo "  carries no verdict of its own."
            exit 1
          fi
          web='${{ needs['web-tests'].result }}'
          echo "the console's own witnesses: $web"
          if [ "$web" != "success" ]; then
            echo "✗ the console's witnesses did not come back green ($web)."
            echo "  Open the 'console witnesses (vitest)' job above. A"
            echo "  skipped or cancelled result is NAMED here and refused,"
            echo "  never allowed to read as a pass — adding a job to"
            echo "  needs: without judging its result here would have made"
            echo "  this gate decorative."
            exit 1
          fi
          echo "✓ all six shards green AND the console's witnesses green —"
          echo "  the suite's verdict, which no single job is entitled to print."

  ai-review:
    name: AI code review (advisory)
    runs-on: ubuntu-latest
    needs: success-condition
    if: github.event_name == 'pull_request'
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0

      - name: Review diff against rubric
        env:
          BASE_SHA: ${{ github.event.pull_request.base.sha }}
          HEAD_SHA: ${{ github.sha }}
        run: |
          # Wire your reviewer agent here; keep it ADVISORY until you trust the signal.
          echo "git diff $BASE_SHA...$HEAD_SHA  →  feed to your reviewer agent"
          echo "Rubric: correctness, security (injection/authz/secrets), error handling,"
          echo "        test coverage of new behavior, Card/Gate conflicts (flag, never fix silently)."
```
<!-- EXECUTABLE: .github/workflows/ai-code-gates.yml END -->

<!-- EXECUTABLE: .gitignore BEGIN -->
```
# Loop artifacts — never commit these
.loop_done

# Bytecode caches
__pycache__/
*.pyc

# Session-orientation markers (E8.1 hook; per-machine)
.claude/.oriented/
.env
*.env
```
<!-- EXECUTABLE: .gitignore END -->

<!-- EXECUTABLE: evals/statespec_shards.py BEGIN -->
```
#!/usr/bin/env python3
"""statespec_shards.py — the state-spec suite, run as N sharded processes.

**THE NEAREST CLAUSE IS E8.8, AND WHAT FOLLOWS IS A READING OF IT, NOT A
QUOTE.** E8.8 is the multi-agent doctrine; the words that touch this runner
are "exactly one process builds and tests at a time", written about how many
AGENTS may build and test concurrently — not about how many processes one
test suite may use inside one build. This runner READS that intent, applied
to a suite, as DATABASE ISOLATION PER PROCESS: no test may ever see another
test's rows, so each module builds a PRISTINE database in `setUpClass` and
owns it alone. Giving each worker process its OWN container and its OWN port
preserves that reading exactly — there is still precisely ONE process per
database. What changed is how many (process, database) pairs are alive at
once, which is a throughput fact the clause never spoke to. If a future
change ever puts two processes on one database, THAT breaks the reading;
this does not. **It is written as a reading so it can be overruled:** if
E8.8's "one process" is meant literally and globally, the cure is the
founder stopping this runner, not this runner re-reading the law until it
agrees.

WHY IT EXISTS (the founder's ruled lever 2, 2026-08-11): the suite's ~19
minutes is not its assertions. 56 of its modules stand up a PRISTINE
container and apply 88 migrations before their first assert — 64 `start_db()`
call sites in all, because several modules build one per TestCase — at
roughly 20 seconds each, one after another after another. That is the
overwhelming majority of the wall clock, it was embarrassingly parallel, and
it was serialized by exactly two constants in
`packages/spine/tests/db_util.py`.

WORKERS ARE NUMBERED FROM 1. Worker 0 is the legacy identity
(`spine-intake-test-pg` on 5501) and is deliberately left free, so a hand-run
`python3 -m unittest discover -s packages/spine/tests -t .` on the same
machine cannot collide with a shard run — and so the un-sharded path stays
byte-for-byte what it always was.

**WHOSE NUMBERS THOSE ARE.** 19 min → ~5 min was measured on the founder's
10-core machine, where `min(6, cpus - 2)` gives 6 workers (1021s serial
control vs 291s at N=6, identical 968 tests). A GitHub `ubuntu-latest`
runner has 4 vCPUs, so the same formula gives **2 shards** there — expect
roughly half the serial wall on CI, never five minutes. Memory is why the
default is capped at 6 rather than the core count: a fresh container idles
around 38 MiB, settles near 80 MiB once the 88 migrations are in, and PEAKS
at ~179 MiB while they apply (measured live here 2026-08-11 by `docker
stats`, 1s sampling; the reviewing lens measured ~129 MiB on the same shape —
the peak depends on when the sampler catches the migration, so read it as
150-180 MiB, not a constant). Six workers migrating at once is therefore
about 1 GiB of postgres before the suite's own processes.

ONE SHARDED RUN AT A TIME, BY FILE LOCK. `start_db()` opens with an
unconditional `docker rm -f`, so two concurrent sharded runs on one machine
would eat each other's databases mid-test and report the wreckage as test
failures. The runner holds an exclusive `flock` on SPINE_SHARD_LOCK for the
run's duration; a second sharded run REFUSES LOUDLY, naming the holder's
pid, rather than blocking — a gate that silently waits looks exactly like a
gate that is slow. **HONEST RESIDUAL:** a hand-run single worker
(`SPINE_TEST_WORKER=3 python3 -m unittest ...`, the door-lens pattern) stays
OUTSIDE this lock by convention, and nothing stops two hand-runs from
choosing the same N and destroying each other. The lock guards this runner
against ITSELF; it is not a machine-wide mutex on the container names.

**AND THE RESIDUAL THAT WALKED IN WHILE THIS WAS BEING WRITTEN — MEASURED,
NOT IMAGINED.** A lock binds only the runs that GO THROUGH IT. On
2026-08-11 a second worktree sitting at the pre-lock commit ran ITS copy of
this runner concurrently: its `start_db()` removed this run's
`spine-intake-test-pg-1` mid-test, shard 1 died on a docker name conflict,
and the gate read RED with three errors that were not test failures. That
is this paragraph's own failure mode, arriving unbidden, the same day the
reviewing lens predicted it. No file lock can bind a copy of the file
that predates the lock; until every worktree carries this version, the
guard is a human knowing not to run two gates at once on one machine.

WHAT A SIGNAL CAN AND CANNOT SAVE. Each shard child starts in its own
session (its own process group), and the runner kills those groups and
sweeps the containers on SIGTERM/SIGINT — so a Ctrl-C, or a cap that TERMs,
cannot leave six unittest processes and six postgres containers behind.
**MEASURED, and the hole is real:** `run_evals.py` enforces its 1800s cap
with `subprocess.run(timeout=...)`, whose timeout path calls
`process.kill()` — SIGKILL, which no handler may catch. At tip a SIGKILLed
runner left its shard child alive (measured live: the child outlived its
parent). That path still orphans children after this change; what limits the
damage is that container names are STABLE, so the next run's `start_db()`
(`docker rm -f CONTAINER`) and this runner's own sweep reclaim them by name.
Curing the SIGKILL path means teaching `run_evals` to TERM before it KILLs,
and that file is canon-embedded — a change to make in the canon's block,
under review, not here.

Knobs:
  SPINE_SHARDS      worker count (default: min(6, cpus - 2), at least 1;
                    clamped to min(modules, 16), with a note on stderr)
  SPINE_TESTS_ROOT  import root to run from (default: this repo)
  SPINE_SHARD_LOCK  the one-run-at-a-time lock (default /tmp/spine-shard-gate.lock)
  SPINE_SHARD_INDEX run ONLY shard K (1-based) of the SPINE_SHARDS-wide
                    partition, in this process. The knob the CI matrix
                    drives; unset, every shard runs here as before.
"""
from __future__ import annotations

import ast
import fcntl
import os
import pathlib
import re
import signal
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

REPO = pathlib.Path(__file__).resolve().parents[1]
#: `.resolve()` on BOTH sides or `REAL_SUITE` below is a spelling test, not
#: an identity test: REPO is resolved, so an unresolved SPINE_TESTS_ROOT
#: naming the same directory through a symlink (macOS `/var` →
#: `/private/var` is the one that caught this) would compare unequal and
#: quietly turn the lock, the sweep and the HEAVY guard OFF for a real run.
ROOT = pathlib.Path(os.environ.get("SPINE_TESTS_ROOT", REPO)).resolve()
TESTS = ROOT / "packages" / "spine" / "tests"
PKG = "packages.spine.tests"
LOCK = pathlib.Path(os.environ.get("SPINE_SHARD_LOCK",
                                  "/tmp/spine-shard-gate.lock"))

#: **AM I THE REAL GATE?** Three behaviours hang on this one question — the
#: container sweep, the concurrency lock, and the HEAVY guard — and all three
#: are wrong for a scratch-root run, which builds no container, owns no lock
#: and has no heavy modules. The witnesses in `test_gate_shards.py` spawn
#: scratch-root runs FROM INSIDE A SHARD, so this predicate is what stops a
#: witness wrecking the run that is witnessing it.
REAL_SUITE = ROOT == REPO

#: A hard ceiling on workers. Each one is a postgres container, not a
#: thread; past this the machine starts swapping and the "faster" gate gets
#: slower and flakier — a failure that reads like a bad test.
MAX_SHARDS = 16

#: **`test*.py`, NOT `test_*.py`.** That is `unittest discover`'s OWN default
#: pattern, and the one-character gap `test_suite_integrity.py` was written
#: about: a `testfoo.py` is RUN by discovery and MISSED by the narrower
#: spelling. This runner REPLACES discovery, so anything narrower here would
#: silently drop a module out of the gate — the exact failure that file exists
#: to make impossible.
GLOB = "test*.py"

#: Seeded first, largest first, so the known-heavy modules land on DIFFERENT
#: workers instead of stacking behind one another.
#:
#: **MEASURED — and it corrects the assumption this list was built on.** At
#: six workers the wall is NOT set by the slowest single module. It is set by
#: a worker's share of the 64 container builds — about 11 modules at ~20s of
#: setup apiece — so the floor is roughly (64 × 20s) / N, not the length of
#: `test_pipeline`. Spreading the heavy modules still earns its keep (it is
#: what stops one shard carrying two of them), but the way to go materially
#: faster from here is more workers or fewer rebuilds, never a cleverer order.
#: File size is also only a proxy for cost; the honest weight would be each
#: module's `start_db()` count, which is left for the founder to rule on
#: rather than swapped in silently.
HEAVY = ("test_pipeline", "test_workorder", "test_console", "test_damper",
         "test_confession")

_RAN = re.compile(r"^Ran (\d+) tests? in ", re.M)

#: Live children, by pid. Each is a session leader, so pid == process-group
#: id and one `killpg` takes its whole tree (unittest, psql, docker CLI).
_CHILD_PIDS: set[int] = set()
#: Worker numbers this run started — i.e. whose container may exist. Never
#: shrinks: the sweep must still name a worker whose process has exited.
_STARTED: set[int] = set()
#: The flock's open file, held for the process's life. The lock dies with
#: the process, however it dies — which is the only cleanup guarantee that
#: survives SIGKILL.
_LOCK_FH = None


def _init_runnables(tree: ast.AST) -> list[str]:
    """Names a tests-package `__init__.py` would put in front of the loader:
    a `def load_tests`/`def test_*` (a `class T(TestCase): def test_x` among
    them — the walk descends into the ClassDef), OR a `load_tests` bound by
    ASSIGNMENT rather than `def`.

    **THE ASSIGNMENT FORM — the cheap half of the runtime axis.** A
    `load_tests = <callable>` (or annotated `load_tests: X = <callable>`)
    binds the SAME package hook a `def load_tests` binds — unittest honours
    the name however it was bound, and `discover` RUNS it identically — so a
    def-only walk was a false pass over it. `setattr(cls, "test_x", fn)` and
    `type("D", (TestCase,), {...})` bind a runnable at RUNTIME; no source
    analysis will ever see it — the DISCLOSED ceiling, not a half-guard (the
    same runtime-binding hole `_scan` in test_suite_integrity discloses). The
    natural shapes and the load_tests assignment are caught; a 0-byte
    __init__ has none of these.
    """
    names = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and (
                node.name == "load_tests" or node.name.startswith("test_")):
            names.append(node.name)
        elif isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id == "load_tests"
                for t in node.targets):
            names.append("load_tests")
        elif isinstance(node, ast.AnnAssign) and isinstance(
                node.target, ast.Name) and node.target.id == "load_tests":
            names.append("load_tests")
    return sorted(names)


def discover() -> list[str]:
    """Every module the suite would run, by module name.

    AST-parsed before a single container is built: a module that no longer
    parses is otherwise an import error fifteen seconds into a worker, and a
    syntax error should cost nothing.

    **AND IT REFUSES A SUBPACKAGE RATHER THAN WALKING PAST ONE.** This glob
    does not recurse; `unittest discover -t .` DOES, into any directory
    carrying an `__init__.py` (3.11 dropped namespace-package discovery, so
    that file is exactly the recursion condition). A test module under
    `tests/foo/` would therefore be RUN by the legacy path and INVISIBLE
    here — and `check_complete` could never catch it, because it compares
    this discovery against a partition OF this discovery: a blind spot
    auditing itself. Measured at tip, 30 seconds: a failing test in a
    scratch subpackage read RED under `unittest discover` and GREEN under
    this runner, exit 0.

    There is no such subpackage today (`golden/` holds fixtures and no
    `__init__.py`), so the honest minimum is a LOUD STOP, not dotted-name
    plumbing for a shape that does not exist. Whoever adds the first one is
    told at the door, before any container builds, that this runner must
    learn dotted module names first.

    **AND THE SECOND DIVERGENCE AXIS, ONE DIRECTION OVER: the tests
    package's OWN `__init__.py`.** A TestCase — or a `load_tests` hook — in
    `packages/spine/tests/__init__.py` ITSELF is RUN by `unittest discover`
    (it imports the start package and honours its load_tests) and INVISIBLE
    to this flat glob, which never names `__init__` as a module. It is the
    same blind spot as the subpackage, one axis over, and `check_complete`
    is as blind to it as to the first — both compare this discovery to a
    partition OF this discovery. Same cure: a LOUD STOP, because the file is
    0 bytes today and dotted-name plumbing for a hook nobody has written is
    the wrong shape. The check below refuses the moment it is non-trivial.
    """
    if subpkgs := sorted(p.parent.name for p in TESTS.glob("*/__init__.py")):
        raise SystemExit(
            f"statespec-shards: ✗ REFUSING TO RUN — test SUBPACKAGE(S) "
            f"{subpkgs} under {TESTS}. `unittest discover` recurses into a "
            "directory with an `__init__.py`; this runner's flat glob does "
            "not, so those tests would be silently missing from the gate "
            "while it printed GREEN. Teach discover() and partition() dotted "
            "module names before adding one.")
    init = TESTS / "__init__.py"
    if init.exists() and (runnable := _init_runnables(
            ast.parse(init.read_text(encoding="utf-8"), filename=str(init)))):
        raise SystemExit(
            f"statespec-shards: ✗ REFUSING TO RUN — the package __init__ "
            f"{init} is NON-TRIVIAL ({runnable}). `unittest discover -t .` "
            "RUNS a TestCase or a load_tests hook defined in the tests "
            "package's OWN __init__.py; this runner names modules by a flat "
            "glob and never loads the __init__ as a test module, so those "
            "tests would be MISSING from the gate while it printed GREEN — "
            "the SECOND divergence axis, and check_complete is as blind to it "
            "as to the first. Move them into a test*.py module (measured "
            "2026-08-12: a failing TestCase in __init__.py reads RED under "
            "`unittest discover` and GREEN here at tip).")
    modules = []
    for path in sorted(TESTS.glob(GLOB)):
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        modules.append(path.stem)
    return modules


def partition(modules: list[str], n: int) -> list[list[str]]:
    """Deterministic split: heavy modules first (largest first, name as the
    tie-break), then the rest alphabetically, dealt round-robin.

    Deterministic on purpose — the same tree must produce the same shards on
    every run and on every machine, or a flake becomes unreproducible and a
    green run stops meaning the same thing twice.
    """
    heavy = sorted((m for m in HEAVY if m in modules),
                   key=lambda m: (-(TESTS / f"{m}.py").stat().st_size, m))
    rest = sorted(set(modules) - set(heavy))
    shards: list[list[str]] = [[] for _ in range(n)]
    for i, module in enumerate(heavy + rest):
        shards[i % n].append(module)
    return shards


def check_complete(modules: list[str], shards: list[list[str]]) -> list[str]:
    """EVERY discovered module in EXACTLY ONE shard, or the runner refuses.

    A sharded gate that quietly drops a module reports precisely what a gate
    that ran everything reports: silence. Refusing to start is the only
    honest answer, because a partial run that prints GREEN is worse than no
    run at all.

    **ITS CEILING, NAMED:** "discovered" here means THIS FILE's discovery.
    A module neither side can see is invisible to both — which is why the
    traversal itself is guarded in `discover()`, not audited here.
    """
    assigned = [m for shard in shards for m in shard]
    problems = []
    if missing := sorted(set(modules) - set(assigned)):
        problems.append(f"discovered but assigned to NO shard: {missing}")
    if dupes := sorted({m for m in assigned if assigned.count(m) > 1}):
        problems.append(f"assigned to MORE THAN ONE shard: {dupes}")
    if extra := sorted(set(assigned) - set(modules)):
        problems.append(f"assigned but NOT discovered: {extra}")
    return problems


def take_the_lock() -> None:
    """ONE sharded run at a time, or a REFUSAL that names the holder.

    Not a queue: the second run does not wait, it stops and says whose pid
    to look for. Blocking would make a wrecked machine look like a slow one,
    and the honest thing to tell a human is which process to go and find.

    **LOCK-PATH RESIDUALS, NAMED NOT FIXED — the threat model is a dev box
    and a CI runner, not a shared multi-user host.** The default lives at a
    FIXED /tmp path in a world-writable directory; `open(LOCK, "a+")`
    FOLLOWS a symlink planted at that path; and a lockfile PRE-CREATED by a
    FOREIGN OWNER is opened as-is (we would flock it and write our pid into
    someone else's file, or fail on its permissions). Hardening — a per-user
    runtime dir, `O_NOFOLLOW`, an owner check — is real but disproportionate
    here, and SPINE_SHARD_LOCK already lets a caller move the lock somewhere
    private if the host is actually hostile.
    """
    global _LOCK_FH
    fh = open(LOCK, "a+")
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        fh.seek(0)
        holder = fh.read().strip() or "unknown"
        raise SystemExit(
            f"statespec-shards: ✗ REFUSING TO RUN — another sharded run "
            f"holds {LOCK} (pid {holder}). Both runs share the container "
            "names and `start_db()` opens with `docker rm -f`, so the second "
            "would destroy the first's databases mid-test and report it as "
            "test failures. Wait for it to finish, or run a single worker by "
            "hand with SPINE_TEST_WORKER=N — hand-runs stay outside this "
            "lock by convention.")
    fh.seek(0)
    fh.truncate()
    fh.write(f"{os.getpid()}\n")
    fh.flush()
    _LOCK_FH = fh


def run_shard(worker: int, modules: list[str]):
    """One worker: its own process, its own container, its own port — and
    its own SESSION, so `killpg` reaches everything it spawned (unittest,
    psql, the docker CLI) and not only its first child."""
    env = dict(os.environ, SPINE_TEST_WORKER=str(worker))
    started = time.monotonic()
    proc = subprocess.Popen(
        [sys.executable, "-m", "unittest", *(f"{PKG}.{m}" for m in modules)],
        cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, start_new_session=True)
    _STARTED.add(worker)
    _CHILD_PIDS.add(proc.pid)          # session leader ⇒ pgid == pid
    try:
        out, err = proc.communicate()
    finally:
        _CHILD_PIDS.discard(proc.pid)
    done = subprocess.CompletedProcess(proc.args, proc.returncode, out, err)
    return worker, modules, done, time.monotonic() - started


def sweep() -> None:
    """Remove the containers THIS run's workers own.

    **THE SUITE HAS 64 `start_db()` CALL SITES AND 29 `stop_db()` ONES** —
    35 classes never stop the container they started. Under ONE container
    name that leaked exactly one, and the next run's `docker rm -f` ate it.
    Under N workers it leaks N, every run, and they sit there holding memory
    and a port until something removes them (measured: four survivors after
    a GREEN run). Sweeping the workers THIS runner owns is safe — the flock
    above means no other sharded run can be holding these names. Worker 0,
    the hand-run legacy container, is never named here and never touched.

    **ONLY AFTER THE REAL SUITE.** A scratch-root run builds no container,
    so it has nothing to clean — and the witness in `test_gate_shards.py`
    spawns exactly such a run FROM INSIDE A SHARD. Unguarded, that nested
    run would delete `spine-intake-test-pg-1` while shard 1 was still using
    it: a green suite made red by its own witness. That witness now stands
    permanently, against a decoy `docker` on PATH.

    **`-v` ADDED 2026-08-19** by the founder's written amendment (v1.21).
    `docker rm -f` DETACHES a container's anonymous volume and leaves it, so
    the same argument the docstring above makes about containers was true one
    layer down and unswept: each shard's PostgreSQL data directory outlived
    its container, ~4 per green run. `-v` removes only the anonymous volumes
    of the containers being removed, and this call names only the workers THIS
    run started — never worker 0 — so `-v` inherits both guards unchanged and
    reaches nothing the sweep was not already removing. `db_util._RM` has
    carried `-v` since it was written; this is the sibling that did not.
    """
    if REAL_SUITE and _STARTED:
        subprocess.run(["docker", "rm", "-f", "-v",
                        *(f"spine-intake-test-pg-{w}" for w in sorted(_STARTED))],
                       capture_output=True)


def _die(signum, _frame) -> None:
    """SIGTERM/SIGINT: kill the shard groups, sweep, then leave loudly.

    The children are in their OWN sessions, so a Ctrl-C at the terminal
    reaches only this process; forwarding is not politeness here, it is the
    only thing standing between a cancelled run and six orphaned unittest
    processes still holding ports and containers.
    """
    for pid in sorted(_CHILD_PIDS):
        try:
            os.killpg(pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
    sweep()
    raise SystemExit(f"statespec-shards: ✗ signal {signum} — killed "
                     f"{len(_STARTED)} shard group(s) and swept their "
                     "containers")


def main() -> int:
    for sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(sig, _die)

    modules = discover()
    # **A RENAMED HEAVY MODULE FAILS NOTHING — it just stops being spread,
    # and the shard ceiling rises with nobody told.** The list is a hint,
    # which is exactly why it rots silently; a hint that is checked cannot.
    # **THIS CHECK IS ONE-DIRECTIONAL, AND THE OTHER DIRECTION IS THE
    # LIKELIER ROT (named, not fixed):** it catches a HEAVY name the suite
    # LOST, but a NEW slow module nobody added to HEAVY is silent — it just
    # stacks behind another slow one and lengthens a shard. Catching that
    # needs a ground truth for "slow" (a per-module start_db() count or a
    # timing budget), which is a founder call, not a proxy this file may
    # invent; owned here rather than left to be re-discovered.
    if REAL_SUITE and (lost := sorted(set(HEAVY) - set(modules))):
        raise SystemExit(
            f"statespec-shards: ✗ REFUSING TO RUN — HEAVY names {lost}, "
            "which the suite no longer has. Renaming a heavy module breaks "
            "no test and prints no warning; it only makes one shard carry "
            "two of the slow ones. Update HEAVY in this file.")

    requested = os.environ.get("SPINE_SHARDS")
    n = int(requested) if requested else min(6, (os.cpu_count() or 3) - 2)
    n = max(1, min(n, len(modules), MAX_SHARDS))
    if requested and n != int(requested):
        print(f"statespec-shards: SPINE_SHARDS={requested} clamped to {n} "
              f"({len(modules)} modules, hard cap {MAX_SHARDS} — a worker is "
              "a postgres container, not a thread)", file=sys.stderr)

    shards = partition(modules, n)
    if problems := check_complete(modules, shards):
        print("statespec-shards: ✗ REFUSING TO RUN — the partition is not "
              "the suite:")
        for problem in problems:
            print(f"    {problem}")
        return 2

    # **ONE SHARD PER PROCESS — the knob the CI matrix drives** (the founder's
    # ruling 2026-08-19, `1_Truth/decisions/2026-08-19-amendment-2-the-gate-
    # runs-its-shards-in-parallel.md`: *matrix the shards as parallel CI
    # jobs*). The partition is computed WHOLE above and `check_complete`
    # audits it WHOLE first, so a matrix job runs a slice of THIS runner's
    # partition — not a second scheme that could quietly disagree with it.
    # Worker numbering is the slice's own index, so container names and ports
    # are exactly what an unsliced run would use.
    #
    # **A SLICE MUST NEVER PRINT THE SUITE'S VERDICT.** A job that ran 16 of
    # 93 modules and printed `GREEN · 93 modules` would be this campaign's
    # most-hunted defect — a proof quietly about something other than what it
    # claims — reintroduced BY the cure for it. So the scope is named in the
    # verdict below, and the SUITE's green is the aggregating job's, never any
    # single shard's.
    only = os.environ.get("SPINE_SHARD_INDEX")
    if only:
        try:
            k = int(only)
        except ValueError:
            raise SystemExit(
                f"statespec-shards: ✗ SPINE_SHARD_INDEX={only!r} is not an "
                "integer. It is a 1-based shard NUMBER, not a count — the "
                "count is SPINE_SHARDS.")
        # An index outside the partition would run NOTHING and exit 0:
        # silence that reads exactly like a pass, which is the one failure
        # this runner refuses everywhere else too.
        if not 1 <= k <= n:
            raise SystemExit(
                f"statespec-shards: ✗ SPINE_SHARD_INDEX={k} is outside "
                f"1..{n}. A matrix job asking for a shard this partition does "
                "not have would run no tests and report success. Set "
                "SPINE_SHARDS to the matrix's own size.")
        chosen = [(k, shards[k - 1])]
    else:
        chosen = list(enumerate(shards, 1))

    if REAL_SUITE:
        take_the_lock()

    print(f"statespec-shards: {len(modules)} modules across {n} workers "
          f"(containers spine-intake-test-pg-1..{n}, ports 5502..{5501 + n})")
    if only:
        print(f"statespec-shards: RUNNING SHARD {chosen[0][0]} OF {n} ONLY "
              f"({len(chosen[0][1])} modules) — this process's verdict covers "
              "its own slice and NOTHING ELSE; the suite's verdict is the "
              "aggregating job's")
    wall = time.monotonic()
    results = []
    # **THE SWEEP MUST RUN ON THE WAY OUT, HOWEVER WE LEAVE.** `_die` covers
    # SIGTERM/SIGINT, but a bare exception in the pool — a `future.result()`
    # re-raising a worker's crash, a bug in the summary below — would skip
    # the sweep and leak N containers, the exact resource it exists to
    # reclaim. A `finally` is the one path that covers the normal return,
    # the raise, and the signal's SystemExit alike (the last makes it an
    # idempotent second `docker rm -f`, which is harmless).
    try:
        with ThreadPoolExecutor(max_workers=len(chosen)) as pool:
            futures = [pool.submit(run_shard, worker, shard)
                       for worker, shard in chosen]
            for future in as_completed(futures):
                worker, mods, proc, seconds = future.result()
                ran = sum(int(m) for m in _RAN.findall(proc.stdout + proc.stderr))
                ok = proc.returncode == 0
                print(f"• shard {worker}/{n}: {len(mods):>2} modules  "
                      f"{ran:>4} tests  {seconds:7.1f}s  "
                      f"{'✓' if ok else f'✗ FAIL (exit {proc.returncode})'}")
                if not ok:
                    tail = (proc.stdout + proc.stderr).strip().splitlines()[-25:]
                    print("    " + "\n    ".join(tail))
                results.append((worker, ran, seconds, ok))

        results.sort()
        total_tests = sum(r[1] for r in results)
        times = [r[2] for r in results]
        # A shard that ran NOTHING is a shard whose silence reads like a pass.
        ok = all(r[3] for r in results) and total_tests > 0
        scope = (f"SHARD {chosen[0][0]}/{n} ONLY · "
                 f"{len(chosen[0][1])} of {len(modules)} modules"
                 if only else f"{len(modules)} modules")
        print(f"statespec-shards: {'GREEN ✅' if ok else 'RED ❌'} · "
              f"{scope} · {total_tests} tests · "
              f"{n} shards · wall {time.monotonic() - wall:.1f}s · "
              f"per-shard {'/'.join(f'{t:.1f}' for t in times)}s "
              f"(slowest {max(times):.1f}s, idlest {min(times):.1f}s)")
        return 0 if ok else 1
    finally:
        sweep()


if __name__ == "__main__":
    sys.exit(main())
```
<!-- EXECUTABLE: evals/statespec_shards.py END -->

---

### Proposed independent extraction and loading adjustments

These literal snippets are reviewable candidates for the independent enforcement root and session loader. They are not sixth EXECUTABLE blocks and the bootstrap does not write them. Their actual materialization, full-file review, same-act pins and independent witnesses remain prerequisites; no implementation result is claimed.

In `evals/check_pins.py` replace original lines 178–221 with the following code. Set its fixed `CANON_PATH` to `constitution/EXECUTABLES.md`; preserve Vision/floors pins; add the unchanged `CARD_SHA256` and the two source-manifest constants listed outside this companion in the proposal manifest. Add the companion to `CANONICAL`. Call `check_constitution_package()` in `main` before `check_section22()`.
```python
def _strict_section22(text: str) -> dict[str, str]:
    """Read the complete fixed five-block set; refuse ambiguous structure."""
    expected = {".github/workflows/ai-code-gates.yml", ".gitignore",
                "evals/run_evals.py", "evals/statespec_shards.py", "loop.sh"}
    begin = re.compile(r"^<!-- EXECUTABLE: (\S+) BEGIN -->$")
    blocks, name, state, buf = {}, None, "outside", []
    fence = chr(96) * 3
    if not text.endswith("\n") or "\r" in text:
        raise ValueError("executable source must be UTF-8 with LF endings")
    for number, line in enumerate(text.split("\n")[:-1], 1):
        marker = line.lstrip().startswith("<!-- EXECUTABLE")
        if state == "outside":
            match = begin.fullmatch(line)
            if match:
                name = match.group(1)
                if name not in expected or name in blocks:
                    raise ValueError(f"unexpected/duplicate executable at {number}")
                state, buf = "opening", []
            elif marker:
                raise ValueError(f"malformed/orphan executable marker at {number}")
        elif state == "opening":
            if line != fence:
                raise ValueError(f"missing exact opening fence at {number}")
            state = "body"
        elif state == "body":
            if line == fence:
                state = "ending"
            elif marker or line.startswith(fence):
                raise ValueError(f"nested marker or malformed fence at {number}")
            else:
                buf.append(line)
        else:
            if line != f"<!-- EXECUTABLE: {name} END -->" or not buf:
                raise ValueError(f"mismatched end or empty executable at {number}")
            blocks[name] = "\n".join(buf) + "\n"
            name, state = None, "outside"
    if state != "outside" or set(blocks) != expected:
        raise ValueError("incomplete executable structure or missing five-block member")
    return blocks


def section22_blocks() -> dict[str, str]:
    return _strict_section22(open(CANON_PATH, "rb").read().decode("utf-8"))

def section22_manifest() -> str:
    return "".join(f"{hashlib.sha256(body.encode()).hexdigest()}  {path}\n"
                   for path, body in sorted(section22_blocks().items()))

def _manifest_members(text: str, expected: set[str]) -> dict[str, str]:
    rows = {}
    if not text.endswith("\n"):
        raise ValueError("manifest requires a final LF")
    for line in text.split("\n")[:-1]:
        match = re.fullmatch(r"([0-9a-f]{64})  (\S+)", line)
        if not match or match[2] in rows or match[2] not in expected:
            raise ValueError("malformed, duplicate or unexpected manifest member")
        rows[match[2]] = match[1]
    if set(rows) != expected or list(rows) != sorted(expected):
        raise ValueError("missing or unsorted manifest member")
    return rows

def _marked(data: bytes, kind: str) -> bytes:
    begin = ("<!-- " + kind + ":BEGIN -->").encode()
    end = ("<!-- " + kind + ":END -->").encode()
    lines = data.splitlines()
    if lines.count(begin) != 1 or lines.count(end) != 1:
        raise ValueError(f"{kind}: missing/duplicate marker")
    if lines.index(begin) >= lines.index(end):
        raise ValueError(f"{kind}: reversed marker")
    return data.split(begin, 1)[1].split(end, 1)[0]

def constitution_index(data: bytes) -> dict:
    """Complete fresh root index; code headings are never law headings."""
    rows, seen, fenced = [], set(), False
    for number, raw in enumerate(data.decode("utf-8").splitlines(), 1):
        if raw.startswith(chr(96) * 3):
            fenced = not fenced
            continue
        if fenced:
            continue
        section = re.match(r"^## §(\d+) ", raw)
        clause = re.match(r"^\*\*E(\d+\.\d+) ", raw)
        key = ("S" + section[1]) if section else ("E" + clause[1]) if clause else None
        if key:
            if key in seen:
                raise ValueError(f"duplicate section/clause ID: {key}")
            seen.add(key)
            rows.append({"id": key, "start": number})
    if fenced or {k for k in seen if k.startswith("S")} != {f"S{i}" for i in range(23)}:
        raise ValueError("incomplete root section index or unclosed fence")
    for i, row in enumerate(rows):
        following = [r for r in rows[i + 1:]
                     if row["id"].startswith("E") or r["id"].startswith("S")]
        row["end"] = following[0]["start"] - 1 if following else len(data.splitlines())
    return {"root_sha256": hashlib.sha256(data).hexdigest(), "entries": rows}

def check_constitution_package() -> bool:
    try:
        expected = {"3_Engineering.md", "constitution/EXECUTABLES.md"}
        pins = _manifest_members(CANON_PACKAGE_MANIFEST, expected)
        if hashlib.sha256(CANON_PACKAGE_MANIFEST.encode()).hexdigest() != CANON_PACKAGE_SHA256:
            raise ValueError("package manifest and pin disagree")
        sources = {path: open(path, "rb").read() for path in sorted(expected)}
        for path, data in sources.items():
            if hashlib.sha256(data).hexdigest() != pins[path]:
                raise ValueError(f"source differs from its independent pin: {path}")
            cap = 256 * 1024 if path == "3_Engineering.md" else 96 * 1024
            if len(data.splitlines()) > 1500 or len(data) > cap:
                raise ValueError(f"component budget overflow: {path}")
            if not data.endswith(b"\n") or b"\r" in data:
                raise ValueError(f"source requires LF endings: {path}")
            if any(len(line) > 32768 for line in data.splitlines(keepends=True)):
                raise ValueError(f"source has an unreadable oversized line: {path}")
        if sum(len(b.splitlines()) for b in sources.values()) > 3000 or sum(map(len, sources.values())) > 320 * 1024:
            raise ValueError("combined source budget overflow")
        root = sources["3_Engineering.md"]
        if hashlib.sha256(_marked(root, "CARD")).hexdigest() != CARD_SHA256:
            raise ValueError("fixed-root Card content mismatch")
        _marked(root, "PER-LOOP-INSTRUCTION")
        _marked(root, "GOAL-DIGEST")
        if any(line.lstrip().startswith(b"<!-- EXECUTABLE") for line in root.splitlines()):
            raise ValueError("root declares a second active executable source")
        section22_blocks()
        index = constitution_index(root)
        index["companion_sha256"] = pins["constitution/EXECUTABLES.md"]
        history = open("exchange/constitution-history/3_Engineering.f05c1bc6.md", "rb").read()
        if hashlib.sha256(history).hexdigest() != "e305f312586468e3c459ac0142d92be40b5b572e233cb4dd5fe34ce9b2d7a82e":
            raise ValueError("missing or changed admitted public history")
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"• constitution package: ✗ {exc}")
        return False
    print("• constitution package: ✓ exact source identities, budgets, Card, structure and fresh index")
    return True
```
In `check_section22()` insert this exact block immediately after the existing label assignment, preserving the subsequent pin/seal comparison:
```python
    try:
        _manifest_members(CANON_SECTION22_MANIFEST, {
            ".github/workflows/ai-code-gates.yml", ".gitignore",
            "evals/run_evals.py", "evals/statespec_shards.py", "loop.sh"})
    except ValueError as exc:
        print(f"• {label}: ✗ invalid complete manifest: {exc}")
        return False
```
Replace its existing extraction try/except with this block; only validated manifests may reach the unchanged mismatch diff:
```python
    try:
        got = section22_manifest()
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"• {label}: ✗ incomplete executable source: {exc}")
        return False
```
Insert this exact line in `main` immediately before its existing section22 check:
```python
    ok = check_constitution_package() and ok
```


In `tools/session.py` replace original lines 869–888 inside `pins.go` with the following block. Add `constitution/EXECUTABLES.md` to `SEALED`. Complete package verification must precede an orientation-complete claim; this Card-content fix alone is insufficient.
```python
            eng = os.path.join(self.repo, "3_Engineering.md")
            got, reason = None, None
            try:
                with open(guard_path(eng), "rb") as fh:
                    data = fh.read()
                begin = ("<!-- CARD:" + "BEGIN -->").encode()
                end = ("<!-- CARD:" + "END -->").encode()
                rows = data.splitlines()
                if rows.count(begin) != 1 or rows.count(end) != 1:
                    raise ValueError("missing/duplicate Card markers")
                if rows.index(begin) >= rows.index(end):
                    raise ValueError("reversed Card markers")
                got = hashlib.sha256(data.split(begin, 1)[1].split(end, 1)[0]).hexdigest()
            except (OSError, ValueError) as exc:
                reason = str(exc)
            out["card"] = {"want": CARD_SHA256, "got": got,
                           "ok": got == CARD_SHA256, "why": reason,
                           "how": "sha256 of the exact exclusive fixed-root Card content"}
            rc, stdout, stderr = sh(
                [sys.executable, "evals/check_pins.py"], cwd=self.repo, timeout=60)
            out["constitution_package"] = {
                "ok": rc == 0,
                "why": None if rc == 0 else (stdout + stderr).strip(),
                "how": "fixed-path independent source, pin, budget and index verification"}
```
No candidate code above has been executed. Fresh section/clause indexing uses the exact verified root bytes and companion hash; persistent cached indices are not accepted as authority or completion evidence.
