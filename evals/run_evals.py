#!/usr/bin/env python3
"""
run_evals.py — the oracle / success condition, with zero dependencies.
Materialized from 3_Engineering.md.

This file defines, in machine-checkable form, what "done and correct" means.
The loop runs it after every iteration; CI runs the same thing on every PR.
Exit 0 = green. Anything else = keep working.

Five layers:

  0.   DRIFT  — every materialized executable must byte-match its embedded block in
                the canon (3_Engineering.md). "Edit here, never fork,"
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
# Wire each as the product repo gains the surface it guards. Placeholders warn
# and never count as a pass — like GATES, an unwired check is not a green check.
GATE_CHECKS: list[tuple[str, str]] = [
    ("notice-invariants",   "<schema test: every notice carries owner, approval, expiry>"),
    ("judgment-invariants", "<schema test: every adverse judgment carries authority citation + bounds-check + reason + appeal path>"),
    ("action-plane-typed",  "<structural test: no action endpoint accepts unvalidated model output>"),
    ("policy-floors",       "<floors test: the 4 ratified floors fail closed (E5.3)>"),
    ("pii-lint",            "<lint: no person-data in prompts, logs, or agent memory>"),
    ("exit-drill",          "<Gate 4: export + rebuild drill fresh within the quarter>"),
]

# ── Layer 2: scored behavioral cases (optional; grow over time) ───────────────
# Each case: (name, fn) where fn() returns True on pass. Keep them fast and hermetic.
def _example_case() -> bool:
    # Replace with a real check, e.g. call your function/endpoint and assert on output.
    return True

CASES: list[tuple[str, "callable"]] = [
    # ("response includes specific detail, not just a count", _example_case),
]
PASS_THRESHOLD = 1.0  # fraction of CASES that must pass (1.0 = all)

# ── Layer 0.5: the Card — covenant kernel, present and untampered ────────────
# sha256 of the canon's Card block (between the CARD markers, exclusive).
# Changes ONLY when 1_Truth/3_Engineering.md §0 changes via its amendment process.
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
_CB = "<!-- CARD:" + "BEGIN -->"
_CE = "<!-- CARD:" + "END -->"

def run_card_guard() -> bool:
    canon = os.environ.get("CANON_FILE", "3_Engineering.md")
    try:
        text = open(canon, encoding="utf-8").read()
        block = text.split(_CB)[1].split(_CE)[0]
    except (FileNotFoundError, IndexError):
        print("• card:  ✗ Card block missing from the canon"); return False
    h = hashlib.sha256(block.encode("utf-8")).hexdigest()
    if h == CARD_SHA256:
        print("• card:  ✓ intact"); return True
    print("• card:  ✗ TAMPERED or out of date — restore verbatim from 1_Truth/3_Engineering.md §0;")
    print("          the Card is amended only through the constitution's process, never here.")
    return False

# ── Layer 0: drift guard — materialized files must match this canon ──────────
CANON = os.environ.get("CANON_FILE", "3_Engineering.md")
_BEGIN = re.compile(r"^<!-- EXECUTABLE: (\S+) BEGIN -->$")
_END = re.compile(r"^<!-- EXECUTABLE: \S+ END -->$")

def run_drift_guard() -> bool:
    if not os.path.exists(CANON):
        print(f"• drift: ✗ canon not found: {CANON} (set CANON_FILE)"); return False
    blocks, path, buf = {}, None, []
    with open(CANON, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.rstrip("\n")
            m = _BEGIN.match(line)
            if m:
                path, buf = m.group(1), []; continue
            if path and _END.match(line):
                blocks[path] = "\n".join(buf) + "\n"; path = None; continue
            if path and not line.startswith("```"):
                buf.append(line)
    if not blocks:
        print("• drift: ✗ no EXECUTABLE blocks found in the canon"); return False
    ok = True
    for p, want in blocks.items():
        try:
            with open(p, encoding="utf-8") as fh:
                have = fh.read()
        except FileNotFoundError:
            ok = False; print(f"• drift: ✗ {p} missing — re-run the bootstrap"); continue
        if have == want:
            print(f"• drift: ✓ {p}")
        else:
            ok = False; print(f"• drift: ✗ {p} diverged — edit the embedded block in {CANON}, then re-materialize")
    return ok

# ─────────────────────────────────────────────────────────────────────────────
def run_command_list(items: list[tuple[str, str]], kind: str) -> tuple[bool, int]:
    ok, executed = True, 0
    for label, cmd in items:
        print(f"• {kind}: {label:<22} $ {cmd}")
        try:
            r = subprocess.run(shlex.split(cmd), capture_output=True, text=True, timeout=1800)
        except FileNotFoundError:
            print(f"  ⚠ command not found — NOT counted as a pass (wire this up): {cmd}")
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
    checks_ok, checks_executed = run_command_list(GATE_CHECKS, "gate-check")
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
