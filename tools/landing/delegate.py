"""The oracle with its statespec leg delegated to CI: `python3 -I tools/landing/delegate.py evals/run_evals.py`.

`scripts/land.sh` runs this in place of `python3 evals/run_evals.py` only when `SWITCH` holds the index tree it is about
to verify; the gate verb sets it in land.sh's environment (`gate.gate`), never for a landing that moves this file
(`gate.ci_defined_moves`), and refuses to run with it already set. It loads the tree's own `evals/run_evals.py`,
refuses unless `GATES` holds the row `ROW` exactly once and no other row of `GATES` or `GATE_CHECKS` names that label or
that script, then runs the oracle's own `main()` with that one row not run: where the row would run, it prints
`LINE`. Every other leg runs as the oracle runs it. A plain `python3 evals/run_evals.py` and CI's shard jobs read
neither the switch nor this file. Its argv names `evals/run_evals.py`, so `gate.oracle_running` sees it as an oracle.
"""
import importlib.util
import sys

SWITCH = "LANDING_STATESPEC_TO_CI"
ROW = ("spine-statespec", "python3 evals/statespec_shards.py")
LINE = f"• gate: {ROW[0]:<22} → DELEGATED TO CI: not run here; CI's shard jobs run it on the pull request"


def main(argv) -> int:
    if argv != ["evals/run_evals.py"]:
        print("usage: python3 -I tools/landing/delegate.py evals/run_evals.py")
        return 2
    sys.dont_write_bytecode = True                  # the tree being verified gains no bytecode from this load
    spec = importlib.util.spec_from_file_location("run_evals", argv[0])
    oracle = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(oracle)
    rows = [r for r in oracle.GATES + oracle.GATE_CHECKS if r[0] == ROW[0] or "evals/statespec_shards.py" in r[1]]
    if rows != [ROW] or ROW not in oracle.GATES:
        print(f"✗ DELEGATION REFUSED: the oracle's rows naming {ROW[0]} or its script are {rows!r}, not exactly the one "
              f"GATES row {ROW!r}")
        print("== RESULT: RED ❌ ==")
        return 1
    real = oracle.run_command_list

    def run_command_list(items, kind):
        ok, executed = True, 0
        for row in items:
            if row == ROW:
                print(LINE)
                continue
            o, n = real([row], kind)
            ok, executed = ok and o, executed + n
        return ok, executed
    oracle.run_command_list = run_command_list      # `main` reads it from the module's globals at the call
    return oracle.main()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
