# THE SEALED-WORKFLOW CHANGE FOR THE FOUNDER'S HAND — Q9 (align CI to 3.14) + Q12 (node into the Python shard), rulings of 2026-09-02

`.github/workflows/ai-code-gates.yml` is §22-sealed: this hand never edits it. What follows is the exact change, re-derived from the file's own text at main `1452382`, for him to apply and commit himself. The house rule from Q12 (i) — a guard that cannot run fails closed — is CODE, not workflow: the loop's step 9 changes the witness; this file only makes the check able to run.

## Facts re-derived (read-only)
- The `gates` job (`shard ${{ matrix.shard }} of 6`, six shards) sets up the interpreter with `actions/setup-python@v5` and `python-version: "3.12"`; the runtime image is `FROM python:3.14-slim` (Dockerfile stage 2); the local gate and every door ran 3.14.3; `evals/check_pins.py` pins no interpreter version (no `3.12`/`3.14`/`python-version` in it), so the change reds no pin check.
- The `gates` job has NO `setup-node` and NO `npm ci`; `web/node_modules` is gitignored with zero tracked files; the `web-tests` job uses `actions/setup-node@v4` with `node-version: "22"` — the same setup the Python shard needs so the console's reason-gate witness can run instead of certifying its own negation (Q12).

## The change (two hunks in the `gates` job's `steps:`)

```yaml
      # Interpreter for the oracle executable itself.
      - uses: actions/setup-python@v5
        with:
-          python-version: "3.12"
+          python-version: "3.14"   # Q9, ruled 2026-09-02: one oracle, the production one (Dockerfile: python:3.14-slim)

+      # Q12, ruled 2026-09-02 (ii): the console's reason-gate witness runs in this
+      # shard and needs node + web/node_modules; without them it passes without
+      # checking. Same toolchain as the web-tests job.
+      - uses: actions/setup-node@v4
+        with:
+          node-version: "22"
+      - name: Install web toolchain for the reason-gate witness
+        run: npm --prefix web ci
```

## After applying (his checks, in this order)
1. Push; watch the six shards + `success-condition (the oracle)`: a red that appears ONLY under 3.14 is a real finding of the oracle split (D-37's class), to be read, not retried.
2. The loop's step 9 then lands the code half: the reason-gate witness FAILS CLOSED when `node` or `web/node_modules` is absent (the house rule), so the shard can never again certify a negation silently.
3. If `npm ci` lengthens the shard past its timeout budget (the workflow's own header refuses raising the cap), the alternative Q12 priced and refuted twice — moving the witness to the JS job — stays refuted; the honest fallback is (i) alone: fail closed, and say so in the shard's name.
