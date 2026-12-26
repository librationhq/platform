# THE ONE IMAGE — DEPLOY_RUNBOOK §III.1.
#
# *"Pins a single interpreter (recommendation: 3.14 — the one the witnesses
# ran; CI moves to match), installs the four pinned deps from
# `packages/spine/pyproject.toml`, ships `web/dist` (the 320 KB console
# build), runs as non-root. The SAME image serves all three processes — only
# the command differs — so what the API runs is byte-identical to what the
# workers run."*
#
# THE THREE PROCESSES, ONE IMAGE, ONLY THE COMMAND DIFFERS:
#
#   API              (default CMD)  uvicorn packages.spine.api.app:app \
#                                     --host 0.0.0.0 --port 8000 \
#                                     --no-access-log
#   heartbeat worker                python3 -m packages.spine.worker
#   intake worker                   python3 -m packages.spine.intake.worker
#
# "Byte-identical" is a property of NOT PARAMETERISING THIS FILE. There is no
# build arg that selects a role, no conditional install, no per-process
# variant tag: three services, one digest, and the only difference a reader
# has to hold in their head is the argv. Adding a role ARG would give the
# same words a different meaning — three images that were built alike.

# ── stage 1: the console build ─────────────────────────────────────────────
# `web/dist` is GIT-IGNORED (`web/.gitignore:2`) and therefore absent from
# every clean checkout — measured, not assumed. So this stage is not a
# preference about layering; without it the image has no console to ship.
#
# Node is pinned to the version that produced the measured build (v26 local),
# and it is BUILD-ONLY: nothing from this stage but `dist/` reaches the
# runtime, and no node process exists in the deployed image.
FROM node:26-slim@sha256:e6bedef217677b276c591795e169840edd9096dbf13f29df8ef8d1856b8820bc AS console

WORKDIR /web

# Manifest first, so a source-only change does not re-resolve the tree.
# `npm ci` (not `install`) — the lockfile is the declaration, and `ci` fails
# on a lockfile that disagrees with `package.json` instead of quietly
# rewriting it.
COPY web/package.json web/package-lock.json ./
RUN npm ci

COPY web/ ./
# `tsc -b && vite build` (web/package.json). The typecheck is INSIDE the
# image build deliberately: a console that does not typecheck must not
# become an artifact that a deploy can reach for.
RUN npm run build


# ── stage 2: the runtime ───────────────────────────────────────────────────
# 3.14 — the interpreter the witnesses ran (dev measured 3.14.3). The
# declared floor is `>=3.14` (packages/spine/pyproject.toml). The required
# product checks use this interpreter.
#
# `-slim` (Debian) and NOT `-alpine`, for a measured reason: `psycopg[binary]`
# ships manylinux (glibc) wheels. On musl there is no wheel, so the build
# would fall back to compiling libpq — a C toolchain in the runtime image and
# a different psycopg than the one every witness ran against.
FROM python:3.14-slim@sha256:9aaa474097d094040649f2162a627c0049b408f52138d980916788d80f04802f

# Unbuffered stdout/stderr: without it the process's own log lines sit in a
# 8 KB pipe buffer and the CloudWatch stream is empty during exactly the
# incident someone is reading it for.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# The runtime lock holds the declared dependencies and their transitive wheels.
#
# The test-only dep (`httpx==0.28.1`) is deliberately NOT installed: it is
# `[project.optional-dependencies].test`, nothing in `packages/` imports it at
# runtime, and a production image carrying its test tooling is a bigger
# attack surface pretending to be convenience.
COPY packages/spine/requirements-runtime.txt /tmp/spine-requirements.txt
# Keep pip's artifact receipt for the image check. The hosted probe reads package names, versions and hashes.
RUN pip install --no-cache-dir --require-hashes --report /usr/local/share/spine-runtime-install.json \
      -r /tmp/spine-requirements.txt

# The spine itself. `packages/` is copied whole and WORKDIR is its parent, so
# `packages.spine.api.app` resolves exactly as it does for every witness
# (which puts this same directory on `sys.path`).
COPY packages/ ./packages/

# The console, from stage 1. `app.py` looks for it at `<repo root>/web/dist`
# — `parents[3]` from `packages/spine/api/app.py` — which is `/app/web/dist`
# here. The mount is skipped with an honest log line if this is missing, so a
# broken copy degrades to an API-only process rather than a crash loop; the
# COPY is what makes that branch not happen.
COPY --from=console /web/dist ./web/dist

# NON-ROOT. Created with no login shell and no password; it owns nothing,
# because nothing in this image is written at runtime — the process reads
# code and static files (0644 from the COPYs) and writes only to the
# database and to stdout. A writable app directory would be a place for a
# compromised process to keep something.
#
# ALSO WHY THERE IS NO `db/`: the production migration step (§III.3) is a
# separate, gated release act. ⟢ EVENT (2026-08-23): this sentence read "that
# does not exist yet" and the Gate A scaffold arc made it stale — the act now
# exists as `infra/migrate.sh` (reviewed text, double-gated, un-appliable
# until his §II + go). **NOTHING IN THIS IMAGE REFERENCES IT** — measured
# repo-wide by that arc's door — so the reason below is unchanged and the
# ride-the-image decision is still open, docketed on the Gate A review
# sheet rather than taken here. Whoever takes it edits one COPY line.
# Shipping the migration corpus today would put DDL in the container that
# serves the public internet, for no caller.
RUN useradd --create-home --shell /usr/sbin/nologin spine
USER spine

# App Runner's health check points at `GET /healthz` — public, no session, no
# internals, and it measures ONLY that this process answers (see the route's
# own docstring for the list of what it does not measure). 8000 is the port
# `web/vite.config.ts` already proxies to in dev.
EXPOSE 8000

# No access log: its line holds the request path, and `/r/{receipt}`, `/n/{token}` and `/ask/{token}` each open
# a person's page (issue #1196). The product's own log lines and the server's errors are still written.
CMD ["uvicorn", "packages.spine.api.app:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
