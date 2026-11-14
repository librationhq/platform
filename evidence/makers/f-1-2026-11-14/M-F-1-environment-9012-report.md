*Saved verbatim from the report of maker 9012 on F-1; nothing below this line is added or removed.*

# F-1 environment preparation

The Python 3.12 and 3.14 virtual environments are ready under `envs/python312` and `envs/python314`. Each contains the five exact runtime pins from `.github/workflows/ai-code-gates.yml` and `psycopg-binary` at the matching version. Their pip installation logs are in this directory.

Official Node.js `v22.23.4` for macOS arm64 is installed under `envs/node22`. Its archive matched the official SHA-256 manifest. `npm ci` completed in `platform-resume-20261111/web` using this local Node and npm, with the npm cache under `envs/npm-cache`. The package lock hash was identical before and after the install. npm reported 7 audit vulnerabilities (2 moderate, 4 high, 1 critical); no audit fix was run.

A read-only Docker container-name check found none of `spine-intake-test-pg-9000`, `spine-intake-test-pg-9001`, or `spine-intake-test-pg-9002`. The gate marker `STREAMS/GATE-ACTIVE` was absent at the time of this check. No tests, database apply, evals, service changes, or commits were run in this preparation pass.
