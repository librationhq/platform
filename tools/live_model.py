"""The live-model runner: the opt-in suite's one door to the real API, and
the one home of its money (ruling 316 (A42.2), ruling 317 (A42.3)).

Run it from the repository root:

    python3 -P tools/live_model.py                                # off
    python3 -P tools/live_model.py --dry-run --fake-port N [-- ARGS]  # dry
    python3 -P tools/live_model.py [-- ARGS]                      # live

`ARGS` after `--` go to the cases module's `unittest`, and only as
`-k PATTERN` pairs, PATTERN non-empty and not beginning with `-` (for
example `-k L1 -k L2 -k L3` runs the adapter cases without the database).
Anything else after `--` is refused with exit 2 before any ledger, key or
spawn: an allowlist, because `unittest` takes any unique prefix of a long
option (`--lo` is `--locals`), and a traceback's locals can hold the
adapter's headers. The cases module checks the same allowlist, and runs
its tests through a runner built with traceback locals off, so no argument
can turn them on there either. A usage refusal names an argument's
position (and which of this runner's flags), never its text.

VARIABLES (read from this runner's own environment):
  LIBRATION_LIVE_MODEL=1   opt in. Without it the runner reads no key,
                           needs no ledger, writes nothing, and runs the
                           cases module, whose live cases all skip.
  LIBRATION_LIVE_LEDGER    the cost ledger: an absolute path that resolves
                           (symlinks followed) outside this repository, to
                           a regular file; it is created 0600 if absent.
                           Anything else (/dev/null, a FIFO) is refused
                           with exit 3, never waited on. Dry-run rows count
                           toward the month like live ones.
  SPINE_TEST_WORKER        the database worker id the understand case
                           (L4) uses through `db_util` (Docker required).
  ANTHROPIC_API_KEY        NEVER read here: the child's copy is always set
                           by this runner (Keychain, sentinel or absent).

THE ORDER, OPTED IN: validate the ledger path, then refuse a month already
at or above the stop, then read the key (live: the macOS Keychain item
`libration-live-tests-anthropic` through `/usr/bin/security`; dry: a
sentinel minted from a random core), then spawn the child with that key
in the child's environment only. A capped month never reaches the
Keychain. The child's stdout and stderr are captured and scanned for the
key before they are relayed; a hit is redacted and fails the run.

EXIT CODES: 0 every case passed (or all skipped, off) · 1 a case failed or
the child died · 2 usage (refused before anything is read, written or
spawned) · 3 ledger path refused · 4 ledger unreadable or
malformed · 5 the month is at or above the stop · 6 key unavailable (no
Keychain tool, no item) or malformed (empty, or a character outside
printable ASCII; `check_key`, which the cases module run directly applies
too, with the same code) · 7 the key reached the child's output
(redacted; the run fails).

THE STOP: a run is refused at start when the current UTC calendar month's
ledger total is at or above $160.00 (80% of the $200 cap, ruling 317
(A42.3)); a call is admitted only when the month total plus its
reservation stays strictly below $160.00. Money is integer micro-dollars.
Prices: claude-opus-5-5 at $4.00 per million input tokens and $20.00 per
million output tokens, every input token at the uncached rate
(`packages/spine/understand/router.py:139-145`).

WORST-CASE SPEND OF ONE RUN: at most `MAX_CALLS` = 17 calls, each
refused above `MAX_RESERVATION_MICRO` = $0.200000, so at most 17 x
$0.200000 = $3.400000 notional. Both bounds are enforced per run id by
`reserve` below, under the ledger's lock, before any row is appended: it
refuses a reservation above the per-call bound, and any reservation for a
run id that already has 17 reserve rows in the ledger, for every call
wrapper and every process that writes under that run id, from either
entry (this runner's child, or the cases module run directly). The cases
need fewer: L1 makes one call and L4 two cases times seven dispatched
steps (`u5` takes no input), 15 in all.

Ruling 10 stands everywhere else: nothing in the worker, the API, the
ordinary suite or CI imports or spawns this file as a live call.
"""
from __future__ import annotations

import fcntl
import json
import os
import secrets
import stat
import subprocess
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path

#: Derived from this file's own location, never from the environment, so
#: a run cannot be pointed at one tree while guarding another.
REPO = Path(__file__).resolve().parents[1]
CASES = REPO / "tools" / "live_model_cases.py"

SERVICE = "libration-live-tests-anthropic"   # the key LABEL in every row
SECURITY = "/usr/bin/security"
MODEL = "claude-opus-5-5"

#: Integer micro-dollars per token: $4.00 / 1e6 tokens is 4 micro-dollars a
#: token, $20.00 / 1e6 is 20. Exact, so no float ever touches the money.
PRICE_IN_MICRO = 4
PRICE_OUT_MICRO = 20
STOP_MICRO = 160_000_000                     # $160.000000
# ponytail: the stop counts one ledger file; a second path starts at zero.
# Pinning the path, or reading the workspace's own spend, is the upgrade.
MAX_CALLS = 17
MAX_RESERVATION_MICRO = 200_000              # $0.200000
SENTINEL_PREFIX = "sentinel-dry-"
REDACTED = b"[REDACTED]"

EXIT_OK, EXIT_FAILED, EXIT_USAGE = 0, 1, 2
EXIT_LEDGER_PATH, EXIT_LEDGER, EXIT_CAPPED = 3, 4, 5
EXIT_KEY, EXIT_LEAK = 6, 7

KINDS = ("run_start", "run_end", "reserve", "settle")


class Refused(Exception):
    """A named refusal with its exit code. The message never holds a key."""

    def __init__(self, code: int, reason: str):
        super().__init__(reason)
        self.code = code


class CapReached(Refused):
    def __init__(self, reason: str):
        super().__init__(EXIT_CAPPED, reason)


def usd(micro: int) -> str:
    return f"${micro // 1_000_000}.{micro % 1_000_000:06d}"


def cost_micro(tokens_in: int, tokens_out: int) -> int:
    return tokens_in * PRICE_IN_MICRO + tokens_out * PRICE_OUT_MICRO


def reservation_tokens(system: str | None, user: str) -> int:
    """The UTF-8 byte length of system plus user: a token is at least one
    byte, so this bounds the input tokens from above."""
    return len((system or "").encode("utf-8")) + len(user.encode("utf-8"))


def reservation_micro(system: str | None, user: str, max_tokens: int) -> int:
    return cost_micro(reservation_tokens(system, user), max_tokens)


# ── the ledger path ──────────────────────────────────────────────────

def validate_ledger_path(raw: str | None, repo: Path = REPO) -> Path:
    """The ledger, validated and created 0600 if absent; refuses otherwise."""
    if not raw:
        raise Refused(EXIT_LEDGER_PATH, "LIBRATION_LIVE_LEDGER is unset")
    given = Path(raw)
    if not given.is_absolute():
        raise Refused(EXIT_LEDGER_PATH,
                      "LIBRATION_LIVE_LEDGER is not an absolute path")
    resolved = given.resolve()
    home = repo.resolve()
    if resolved == home or home in resolved.parents:
        raise Refused(EXIT_LEDGER_PATH,
                      "LIBRATION_LIVE_LEDGER resolves inside the repository")
    # O_NONBLOCK: a FIFO with no reader fails to open (ENXIO) instead of
    # blocking the run; the fstat below stays the one refusal of every
    # other non-regular file (/dev/null, a device, a FIFO with a reader)
    try:
        try:
            fd = os.open(resolved, os.O_WRONLY | os.O_CREAT | os.O_EXCL
                         | os.O_APPEND | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
            os.fchmod(fd, 0o600)
        except FileExistsError:
            fd = os.open(resolved, os.O_WRONLY | os.O_APPEND | os.O_NOFOLLOW
                         | os.O_NONBLOCK)
        try:
            mode = os.fstat(fd).st_mode
        finally:
            os.close(fd)
    except OSError as exc:
        raise Refused(EXIT_LEDGER_PATH, "the ledger cannot be opened "
                      f"({type(exc).__name__})") from None
    if not stat.S_ISREG(mode):
        raise Refused(EXIT_LEDGER_PATH, "the ledger is not a regular file")
    return resolved


# ── the ledger rows ──────────────────────────────────────────────────

def _no_constant(name: str):
    raise ValueError(f"non-finite number {name}")


def _count(row: dict, field: str) -> int:
    value = row.get(field)
    if type(value) is not int or value < 0:   # bool, float, str, None: no
        raise ValueError(f"{field} is not a non-negative integer")
    return value


def parse_rows(data: bytes) -> list[dict]:
    """Every row, read fail-closed: one bad line refuses the whole ledger."""
    rows = []
    for number, line in enumerate(data.split(b"\n"), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line, parse_constant=_no_constant)
            if not isinstance(row, dict) or row.get("kind") not in KINDS:
                raise ValueError("not a ledger row")
            when = datetime.fromisoformat(row["t"])
            if when.tzinfo is None:
                raise ValueError("a naive time")
            for field in ("tokens_in", "tokens_out", "micro"):
                _count(row, field)
            for field in ("run", "mode", "key_label"):
                if not isinstance(row.get(field), str) or not row[field]:
                    raise ValueError(f"{field} missing")
            if row["kind"] in ("reserve", "settle") and not (
                    isinstance(row.get("call"), str) and row["call"]):
                raise ValueError("call id missing")
        except (ValueError, KeyError, TypeError) as exc:
            raise Refused(EXIT_LEDGER, f"ledger line {number} is malformed "
                          f"({exc})") from None
        rows.append(row)
    return rows


def _month(when: str) -> tuple[int, int]:
    utc = datetime.fromisoformat(when).astimezone(timezone.utc)
    return utc.year, utc.month


def month_total(rows: list[dict], now: datetime) -> int:
    """Per call id: the settle amount when one exists, else the full
    reservation (a killed run counts in full). A call belongs to the UTC
    month of its reserve row (of its settle row when no reserve exists)."""
    now = now.astimezone(timezone.utc)
    calls: dict[str, dict] = {}
    for row in rows:
        if row["kind"] in ("reserve", "settle"):
            slot = calls.setdefault(row["call"], {})
            prior = slot.get(row["kind"])
            # a duplicated row never lowers what is counted
            if prior is None or row["micro"] > prior["micro"]:
                slot[row["kind"]] = row
    total = 0
    for slot in calls.values():
        basis = slot.get("reserve") or slot["settle"]
        if _month(basis["t"]) != (now.year, now.month):
            continue
        total += (slot["settle"] if "settle" in slot else slot["reserve"])[
            "micro"]
    return total


def run_totals(rows: list[dict], run_id: str) -> tuple[int, int, int]:
    """(tokens_in, tokens_out, micro) for one run's calls, settle-or-
    reservation per call, as `month_total` counts them."""
    calls: dict[str, dict] = {}
    for row in rows:
        if row["kind"] in ("reserve", "settle") and row["run"] == run_id:
            calls.setdefault(row["call"], {})[row["kind"]] = row
    tin = tout = micro = 0
    for slot in calls.values():
        row = slot.get("settle") or slot["reserve"]
        tin, tout, micro = (tin + row["tokens_in"], tout + row["tokens_out"],
                            micro + row["micro"])
    return tin, tout, micro


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


class _Locked:
    """The ledger under an exclusive `flock`: every read-decide-append is
    one critical section, across threads and processes alike."""

    def __init__(self, ledger: Path):
        self.ledger = ledger

    def __enter__(self):
        self.fd = os.open(self.ledger, os.O_RDWR | os.O_APPEND
                          | os.O_NOFOLLOW)
        fcntl.flock(self.fd, fcntl.LOCK_EX)
        return self

    def rows(self) -> list[dict]:
        os.lseek(self.fd, 0, os.SEEK_SET)
        chunks = []
        while True:
            chunk = os.read(self.fd, 1 << 16)
            if not chunk:
                break
            chunks.append(chunk)
        return parse_rows(b"".join(chunks))

    def append(self, row: dict) -> None:
        line = (json.dumps(row, sort_keys=True) + "\n").encode("utf-8")
        os.write(self.fd, line)
        os.fsync(self.fd)

    def __exit__(self, *exc):
        os.close(self.fd)          # closing releases the lock
        return False


def _row(kind: str, *, run: str, mode: str, call: str | None = None,
         served: str | None = None, tokens_in: int = 0, tokens_out: int = 0,
         micro: int = 0, **extra) -> dict:
    row = {"t": now_utc().isoformat(), "kind": kind, "run": run,
           "mode": mode, "key_label": SERVICE, "model_requested": MODEL,
           "model_served": served, "tokens_in": tokens_in,
           "tokens_out": tokens_out, "micro": micro, **extra}
    if call is not None:
        row["call"] = call
    return row


def read_month_total(ledger: Path) -> int:
    with _Locked(ledger) as book:
        return month_total(book.rows(), now_utc())


def reserve(ledger: Path, *, run: str, call: str, mode: str,
            tokens_in: int, tokens_out: int, micro: int) -> int:
    """Append a reserve row unless a bound refuses it; returns the month
    total after. Every bound is checked here, under the ledger's lock and
    before anything is appended, and a refusal (`CapReached`) writes
    nothing: a reservation above `MAX_RESERVATION_MICRO`; a reservation for
    a run id that already has `MAX_CALLS` reserve rows anywhere in the
    ledger (every month counts, whichever wrapper or process wrote them);
    a reservation that would take the month to the stop."""
    with _Locked(ledger) as book:
        rows = book.rows()
        if micro > MAX_RESERVATION_MICRO:
            raise CapReached(
                f"a reservation of {usd(micro)} exceeds the per-call bound "
                f"{usd(MAX_RESERVATION_MICRO)}")
        made = sum(1 for row in rows
                   if row["kind"] == "reserve" and row["run"] == run)
        if made >= MAX_CALLS:
            raise CapReached(f"this run has made its {MAX_CALLS} calls")
        total = month_total(rows, now_utc())
        if total + micro >= STOP_MICRO:
            raise CapReached(
                f"this call's reservation ({usd(micro)}) would take the "
                f"month from {usd(total)} to the stop ({usd(STOP_MICRO)})")
        book.append(_row("reserve", run=run, mode=mode, call=call,
                         tokens_in=tokens_in, tokens_out=tokens_out,
                         micro=micro))
        return total + micro


def settle(ledger: Path, *, run: str, call: str, mode: str,
           served: str | None, tokens_in: int, tokens_out: int, micro: int,
           estimated: bool) -> None:
    with _Locked(ledger) as book:
        book.append(_row("settle", run=run, mode=mode, call=call,
                         served=served, tokens_in=tokens_in,
                         tokens_out=tokens_out, micro=micro,
                         estimated=estimated))


def record_run(ledger: Path, kind: str, *, run: str, mode: str,
               **extra) -> None:
    with _Locked(ledger) as book:
        if kind == "run_end":
            tin, tout, micro = run_totals(book.rows(), run)
            extra.update(tokens_in=tin, tokens_out=tout, micro=micro)
        book.append(_row(kind, run=run, mode=mode, **extra))


# ── the key ──────────────────────────────────────────────────────────

def check_key(key: str) -> str:
    """The key's one shape check, used at both entries (`postprocess_key`
    here, `open_run` in the cases module): non-empty, and every character
    printable ASCII other than the space (U+0021 to U+007E). No such key
    can trip http.client's header checks, which raise an error carrying the
    whole value on an interior CR or LF and naming the character on one
    latin-1 cannot encode. The refusal names no part of the key."""
    if not key or not all("!" <= c <= "~" for c in key):
        raise Refused(EXIT_KEY, "the key is empty or carries a character "
                      "outside printable ASCII (a space, a control "
                      "character or a non-ASCII one)")
    return key


def postprocess_key(raw: bytes) -> str:
    """What `security -w` prints, as a key: one trailing newline stripped,
    then `check_key` (nothing printed)."""
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        raise Refused(EXIT_KEY, "the key is not UTF-8") from None
    if text.endswith("\n"):
        text = text[:-1]
    return check_key(text)


def read_key(security: str = SECURITY) -> str:
    """The Keychain key, by the one command; stderr discarded, no shell,
    nothing in any argument but the service name."""
    if not (os.path.isfile(security) and os.access(security, os.X_OK)):
        raise Refused(EXIT_KEY, f"no Keychain tool at {security} (live mode "
                      "is macOS only)")
    try:
        proc = subprocess.run(
            [security, "find-generic-password", "-s", SERVICE, "-w"],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, timeout=60, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise Refused(EXIT_KEY, "the Keychain tool did not answer "
                      f"({type(exc).__name__})") from None
    if proc.returncode != 0:
        raise Refused(EXIT_KEY, f"the Keychain item {SERVICE} is absent or "
                      f"locked (exit {proc.returncode})")
    return postprocess_key(proc.stdout)


def mint_sentinel() -> tuple[str, str]:
    """(key, core): a sentinel from a random core, through the same post-
    processing as the live key, trailing newline included."""
    core = secrets.token_hex(24)
    return postprocess_key((SENTINEL_PREFIX + core + "\n").encode()), core


def acquire_key(*, dry: bool) -> tuple[str, list[str]]:
    """(key, needles the scan must refuse)."""
    if dry:
        key, core = mint_sentinel()
        return key, [key, core]
    key = read_key()
    return key, [key]


# ── the child ────────────────────────────────────────────────────────

def child_env(environ, *, key: str | None, ledger: Path | None,
              port: int | None, run: str | None) -> dict:
    """The child's environment, explicit where it matters: the key and the
    opt-in variables are only ever what this runner sets, never inherited."""
    env = {k: v for k, v in environ.items()
           if k != "ANTHROPIC_API_KEY" and not k.startswith("LIBRATION_LIVE")}
    if key is not None:
        env.update(ANTHROPIC_API_KEY=key, LIBRATION_LIVE_MODEL="1",
                   LIBRATION_LIVE_LEDGER=str(ledger), LIBRATION_LIVE_RUN=run)
    if port is not None:
        env["LIBRATION_LIVE_FAKE_PORT"] = str(port)
    return env


def spawn(argv: list[str], env: dict) -> subprocess.CompletedProcess:
    # ponytail: output is relayed after the child exits, so a long run is
    # silent until then; stream through the scan if that ever matters.
    try:
        return subprocess.run(argv, env=env, cwd=str(REPO),
                              stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              timeout=3600, check=False)
    except subprocess.TimeoutExpired as exc:
        return subprocess.CompletedProcess(argv, EXIT_FAILED,
                                           exc.stdout or b"",
                                           exc.stderr or b"")


def scan(data: bytes, needles: list[str]) -> tuple[bytes, int]:
    """(redacted data, hit count)."""
    # ponytail: whole-key (and dry-core) matches only; a windowed scan for
    # fragments of a live key is the upgrade if a partial leak ever matters.
    hits = 0
    for needle in sorted((n.encode() for n in needles if n), key=len,
                         reverse=True):
        hits += data.count(needle)
        data = data.replace(needle, REDACTED)
    return data, hits


def relay(proc: subprocess.CompletedProcess, needles: list[str]) -> int:
    """Relay the child's output, redacted; return the leak count."""
    out, hits_out = scan(proc.stdout or b"", needles)
    err, hits_err = scan(proc.stderr or b"", needles)
    sys.stdout.buffer.write(out)
    sys.stdout.flush()
    sys.stderr.buffer.write(err)
    sys.stderr.flush()
    return hits_out + hits_err


def _say(message: str) -> None:
    print(f"live_model: {message}", file=sys.stderr, flush=True)


def parse_args(argv: list[str]) -> tuple[bool, int | None, list[str]]:
    """(dry, port, forwarded). Own flags: exactly `--dry-run` and
    `--fake-port N`. Forwarded (after `--`): only `-k PATTERN` pairs, an
    allowlist. Every refusal names a position, never an argument's text,
    since a key pasted as an argument must not be copied into the output.
    The cases module calls this with `["--", *its argv]`."""
    forward: list[str] = []
    if "--" in argv:
        cut = argv.index("--")
        argv, forward = argv[:cut], argv[cut + 1:]
    dry, port = False, None
    at = flag_at = 0
    while at < len(argv):
        arg, at = argv[at], at + 1
        flag_at = flag_at or at
        if arg == "--dry-run":
            dry = True
        elif arg == "--fake-port":
            value, at = (argv[at] if at < len(argv) else ""), at + 1
            if not (value.isascii() and value.isdigit()
                    and 0 < int(value) < 65536):
                raise Refused(EXIT_USAGE, f"argument {at}: --fake-port "
                              "needs a port number from 1 to 65535")
            port = int(value)
        else:
            raise Refused(EXIT_USAGE, f"argument {at} is neither --dry-run "
                          "nor --fake-port")
    if dry != (port is not None):
        raise Refused(EXIT_USAGE, f"argument {flag_at}: --dry-run and "
                      "--fake-port go together")
    for at in range(0, len(forward), 2):
        pattern = forward[at + 1] if at + 1 < len(forward) else ""
        if forward[at] != "-k":
            bad = at + 1
        elif not pattern or pattern.startswith("-"):
            bad = at + 2
        else:
            continue
        raise Refused(EXIT_USAGE, f"forwarded argument {bad} is refused: "
                      "only -k PATTERN pairs are forwarded (PATTERN "
                      "non-empty, not beginning with -)")
    return dry, port, forward


def main(argv: list[str] | None = None, environ=None) -> int:
    environ = os.environ if environ is None else environ
    try:
        dry, port, forward = parse_args(
            sys.argv[1:] if argv is None else argv)
    except Refused as exc:
        _say(f"REFUSED: {exc}")
        return exc.code
    child = [sys.executable, "-P", str(CASES), *forward]
    if environ.get("LIBRATION_LIVE_MODEL") != "1":
        # OFF: no key, no ledger, nothing written; the cases all skip.
        proc = spawn(child, child_env(environ, key=None, ledger=None,
                                      port=None, run=None))
        relay(proc, [])
        return EXIT_OK if proc.returncode == 0 else EXIT_FAILED
    mode = "dry" if dry else "live"
    try:
        ledger = validate_ledger_path(environ.get("LIBRATION_LIVE_LEDGER"))
        total = read_month_total(ledger)
        if total >= STOP_MICRO:
            raise CapReached(f"the month's ledger total {usd(total)} is at or "
                             f"above the stop {usd(STOP_MICRO)}")
        key, needles = acquire_key(dry=dry)
    except Refused as exc:
        _say(f"REFUSED: {exc}")
        return exc.code
    run = uuid.uuid4().hex
    record_run(ledger, "run_start", run=run, mode=mode)
    proc = spawn(child, child_env(environ, key=key, ledger=ledger,
                                  port=port, run=run))
    del key
    leaks = relay(proc, needles)
    record_run(ledger, "run_end", run=run, mode=mode,
               status=proc.returncode, leaked=bool(leaks))
    _say(f"run {run} ({mode}) ended: child exit {proc.returncode}; month "
         f"total now {usd(read_month_total(ledger))}")
    if leaks:
        _say("LEAK: the run's key appeared in the child's output; every "
             "occurrence was redacted and this run fails")
        return EXIT_LEAK
    return EXIT_OK if proc.returncode == 0 else EXIT_FAILED


if __name__ == "__main__":
    sys.exit(main())
