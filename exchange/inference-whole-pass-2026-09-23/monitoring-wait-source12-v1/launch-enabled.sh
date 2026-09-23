#!/bin/bash
# The ONE authorized enabled source12 worker run. Refuses unless every precondition holds, in this order:
# enabling review -> latency probe -> pre-check -> pre-warm -> exec. Run it as
#   bash launch-enabled.sh 2>&1 | tee launch-terminal.txt
# with a supervisor allowing at least 700 s (the instrument bounds itself: child 480 s within parent 600 s).
# DRY_RUN=1 passes every gate except the probe and the launch (it starts no container).
set -u
W="$(cd "$(dirname "$0")" && pwd -P)"
cd "$W/../../.." || exit 2
PY=/private/tmp/libration-living-loop-runtime-a616srbn/venv/bin/python
BREW=/opt/homebrew/Cellar/python@3.12/3.12.14/Frameworks/Python.framework/Versions/3.12/bin/python3.12
RUNNER_SHA=833c050edcaed9c4e336d71770b14562b99de6ae1fe14c1ebf0571a86d5281bf
SELECTION_SHA=bd68aa8c5f1864df7e237e3303a9142ce8ad391b7e3c2b1fa48e24f3ed140778
PREFLIGHT_RESULT_SHA=e308fe85acd58feb3c922abec4a09bde4a1ddf23a10ad5254664397479217132
PROBE_WORKER=4412 PROBE_PORT=9899
refuse() { echo "REFUSE: $*"; exit 1; }

# 1. The exact bytes, the gating review naming them, and the untouched run slot.
[ -e "$W/run01" ] && refuse "run01 already exists: the run has happened"
[ "$(shasum -a 256 "$W/run_db-enabled.py" | cut -c1-64)" = "$RUNNER_SHA" ] || refuse "runner bytes changed"
[ "$(shasum -a 256 "$W/SELECTION-enabled.json" | cut -c1-64)" = "$SELECTION_SHA" ] || refuse "selection bytes changed"
tail -1 "$W/ENABLING-REVIEW.md" 2>/dev/null | grep -qx 'SAFE TO ENABLE' || refuse "enabling review is not SAFE TO ENABLE"
grep -q "$RUNNER_SHA" "$W/ENABLING-REVIEW.md" && grep -q "$SELECTION_SHA" "$W/ENABLING-REVIEW.md" \
  || refuse "the enabling review does not name these exact runner and selection bytes"
echo "enabling review: $(shasum -a 256 "$W/ENABLING-REVIEW.md" | cut -c1-64) SAFE TO ENABLE"

# 2. The host latency state (worker-latency-analysis H3), recorded before anything else runs.
if [ "${DRY_RUN:-0}" != 1 ]; then
  echo "latency probe: $PY -I -B $W/latency_probe.py $PROBE_WORKER $PROBE_PORT"
  "$PY" -I -B "$W/latency_probe.py" "$PROBE_WORKER" "$PROBE_PORT"; PROBE_RC=$?
  [ "$PROBE_RC" -eq 0 ] || refuse "latency probe exit $PROBE_RC: not a recorded fast state (3 = slower than the gate)"
fi

# 3. The out-of-instrument pre-check, immediately before (it writes its own timestamped report).
PRE="$("$BREW" -I -B exchange/inference-whole-pass-2026-09-23/precheck/precheck_instrument.py \
  exchange/inference-whole-pass-2026-09-23/monitoring-wait-source12-v1 run_db-enabled.py "$RUNNER_SHA" \
  SELECTION-enabled.json "$SELECTION_SHA")"; PRE_RC=$?
printf "%s\n" "$PRE" | head -1
printf "%s\n" "$PRE" | grep "^report:"
[ "$PRE_RC" -eq 0 ] || refuse "pre-check NOT CLEAN: see the report named above"

# 4. Pre-warm AND measure the child's start-to-first-read with the child's exact flags (lens condition 1):
#    three runs, the warm (last) one must be under 150 ms. The timed command is printed verbatim (audit P3-1).
PREWARM_PREFIX="/private/tmp/claude-501/prewarm-pycache-absent-$$"
PREWARM_CMD="$PY -I -S -B -X pycache_prefix=$PREWARM_PREFIX -c 'import hashlib,sys; sys.stdin.buffer.read()' < /dev/null"
WARM_MS="$("$BREW" -I -c '
import subprocess, sys, time
ms = []
for _ in range(3):
    t = time.monotonic()
    subprocess.run([sys.argv[1], "-I", "-S", "-B", "-X", "pycache_prefix=" + sys.argv[2], "-c",
                    "import hashlib,sys; sys.stdin.buffer.read()"], stdin=subprocess.DEVNULL, check=True)
    ms.append((time.monotonic() - t) * 1000)
print(" ".join(f"{m:.0f}" for m in ms))' "$PY" "$PREWARM_PREFIX")" || refuse "pre-warm measurement failed"
[ -e "$PREWARM_PREFIX" ] && refuse "pre-warm wrote a pycache ($PREWARM_PREFIX)"
echo "pre-warm command, timed three times: $PREWARM_CMD"
echo "child start-to-first-read (ms): $WARM_MS"
[ "${WARM_MS##* }" -lt 150 ] || refuse "warm start-up ${WARM_MS##* } ms >= 150 ms: the stdin-retry control is inadequate"

# 5. The one invocation.
echo "launching at $(date -u +%Y-%m-%dT%H:%M:%SZ) from $W"
echo "invocation: $PY -I -S -B -X pycache_prefix=$W/parent-pycache-absent $W/run_db-enabled.py --runner-sha $RUNNER_SHA --preflight-result-sha $PREFLIGHT_RESULT_SHA"
[ "${DRY_RUN:-0}" = 1 ] && { echo "DRY RUN: every gate passed; not launching"; exit 0; }
exec "$PY" -I -S -B -X "pycache_prefix=$W/parent-pycache-absent" "$W/run_db-enabled.py" \
  --runner-sha "$RUNNER_SHA" --preflight-result-sha "$PREFLIGHT_RESULT_SHA"
