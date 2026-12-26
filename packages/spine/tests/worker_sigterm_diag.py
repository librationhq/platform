"""Zero-DB diagnostic helper for hung fictional-test worker subprocesses."""
from __future__ import annotations

import pathlib
import signal
import subprocess


_PROC_STATUS_KEYS = frozenset({
    "State",
    "Threads",
    "SigQ",
    "SigPnd",
    "ShdPnd",
    "SigBlk",
    "SigIgn",
    "SigCgt",
    "voluntary_ctxt_switches",
    "nonvoluntary_ctxt_switches",
})


def _tail_text(value, *, limit=2000):
    if value is None or limit <= 0:
        return ""
    if isinstance(value, bytes):
        text = value[-(limit * 4):].decode("utf-8", errors="replace")
    else:
        text = str(value)[-(limit * 4):]
    cleaned = text.replace("\r\n", "\n").replace("\r", "\\r").replace("\x00", "\\x00")
    return cleaned[-limit:]


def _close_stdio_streams(proc):
    for attr in ("stdout", "stderr"):
        stream = getattr(proc, attr, None)
        if stream is not None and not getattr(stream, "closed", False):
            try:
                stream.close()
            except OSError:
                pass


def _reap_child(proc, *, timeout=5):
    wait_fn = getattr(proc, "wait", None)
    if callable(wait_fn):
        try:
            wait_fn(timeout=timeout)
        except (subprocess.TimeoutExpired, OSError):
            pass


def diagnose_hung_worker(proc, conn, *, timeout_seconds, proc_root=pathlib.Path("/proc"),
                         reap_seconds=5):
    """Collect kernel signal/wait state, pg_stat_activity, and bounded stdio
    tails for a hung fictional-test worker subprocess, then SIGKILL and reap it.
    Only invoked after wait(timeout=...) raises TimeoutExpired."""
    pid = getattr(proc, "pid", None)
    status_lines = []
    wchan_text = "unavailable"
    if type(pid) is int and pid > 0:
        pdir = pathlib.Path(proc_root) / str(pid)
        try:
            with open(pdir / "status", "r", encoding="utf-8", errors="replace") as f:
                raw_status = f.read(16384)
            for line in raw_status.splitlines():
                key = line.split(":", 1)[0].strip()
                if key in _PROC_STATUS_KEYS:
                    status_lines.append(line.strip())
        except OSError:
            pass
        try:
            with open(pdir / "wchan", "r", encoding="utf-8", errors="replace") as f:
                raw_wchan = f.read(256).strip()
            wchan_text = raw_wchan.replace("\r", " ").replace("\n", " ") or "empty"
        except OSError:
            pass

    pg_lines = []
    if conn is None:
        pg_lines.append("unavailable (no connection)")
    else:
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT pid, state, wait_event_type, wait_event, "
                    "age(clock_timestamp(), state_change)::text, left(query, 160) "
                    "FROM pg_stat_activity "
                    "WHERE datname = current_database() "
                    "ORDER BY pid LIMIT 32"
                )
                rows = cur.fetchall()
            if not rows:
                pg_lines.append("none")
            else:
                for row in rows:
                    r_pid, r_state, r_wet, r_we, r_age, r_query = row
                    q_clean = str(r_query if r_query is not None else "").replace("\r", " ").replace("\n", " ")[:160]
                    pg_lines.append(f"pid={r_pid} state={r_state} wait={r_wet}/{r_we} age={r_age} query={q_clean}")
        except Exception as exc:  # noqa: BLE001 — never mask the worker timeout
            pg_lines.append(f"unavailable ({type(exc).__name__})")

    try:
        if proc.poll() is None:
            proc.send_signal(signal.SIGKILL)
    except ProcessLookupError:
        pass

    try:
        out, err = proc.communicate(timeout=reap_seconds)
        out_tail = _tail_text(out)
        err_tail = _tail_text(err)
    except subprocess.TimeoutExpired as exc:
        marker = f"<communicate timed out after {reap_seconds}s>"
        body_limit = max(0, 2000 - len(marker) - 1)
        partial_out = _tail_text(exc.stdout, limit=body_limit)
        partial_err = _tail_text(exc.stderr, limit=body_limit)
        out_tail = f"{marker}\n{partial_out}" if partial_out else marker
        err_tail = f"{marker}\n{partial_err}" if partial_err else marker
        _close_stdio_streams(proc)
        _reap_child(proc, timeout=reap_seconds)
    except (OSError, ValueError) as exc:
        out_tail = f"<communicate failed: {type(exc).__name__}>"
        err_tail = ""
        _close_stdio_streams(proc)
        if proc.poll() is None:
            _reap_child(proc, timeout=reap_seconds)

    returncode = proc.poll()
    status_block = "\n  ".join(status_lines) if status_lines else "unavailable"
    pg_block = "\n  ".join(pg_lines)
    return (
        f"timeout_seconds={timeout_seconds} pid={pid} returncode_after_kill={returncode}\n"
        f"proc_status:\n  {status_block}\n"
        f"proc_wchan: {wchan_text}\n"
        f"pg_stat_activity:\n  {pg_block}\n"
        f"stdout_tail (last 2000 chars, len={len(out_tail)}):\n{out_tail}\n"
        f"stderr_tail (last 2000 chars, len={len(err_tail)}):\n{err_tail}"
    )


_diagnose_hung_worker = diagnose_hung_worker
