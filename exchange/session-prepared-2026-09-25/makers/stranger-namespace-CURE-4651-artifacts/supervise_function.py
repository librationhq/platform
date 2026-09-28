def supervise(output, attempt, scenario, timeout=5.0):
    """Fixed toy commands; source deadlines are not blocking-I/O watchdogs."""
    require_namespace_init()
    require(re.fullmatch(r"[A-Za-z0-9_-]{1,64}", attempt), "attempt")
    require(scenario in SCENARIOS and 0 < timeout <= 30, "bounded scenario/timeout")
    output = Path(output)
    output.mkdir(exist_ok=False)
    digest = source_digest()
    sequence, child, outcome, pipes = 0, None, "failed", []
    journal = output / "events.jsonl"
    with journal.open("xb") as stream:
        owned, written, hashed = file_identity(os.fstat(stream.fileno())), 0, hashlib.sha256()
        def emit(kind, **fields):
            nonlocal sequence, written
            check_path(journal, owned)
            row = {"seq": sequence, "kind": kind, "attempt": attempt,
                   "source_sha256": digest, **fields}
            data = marker_bytes(row)
            stream.write(data); stream.flush(); os.fsync(stream.fileno())
            hashed.update(data); written += len(data); sequence += 1
        def snapshot():
            check_path(journal, owned)
            data, observed = read_owned(journal)
            require(observed == owned and len(data) == written
                    and hashlib.sha256(data).hexdigest() == hashed.hexdigest(), "journal changed")
            return data
        try:
            context = {"attempt": attempt, "source_sha256": digest, "scenario": scenario,
                       "namespace": os.readlink('/proc/self/ns/pid'), "supervisor": process_identity(1)}
            if scenario == "held":
                context["nonce"] = secrets.token_hex(16)
            emit("start", **{k: v for k, v in context.items() if k not in ("attempt", "source_sha256")})
            if scenario == "held":
                ack_r, ack_w = os.pipe(); pipes.extend([ack_r, ack_w])
                release_r, release_w = os.pipe(); pipes.extend([release_r, release_w])
                child = subprocess.Popen([sys.executable, "-I", "-c", SCENARIOS[scenario],
                                          str(ack_w), str(release_r)], pass_fds=(ack_w, release_r))
                for fd in (ack_w, release_r):
                    os.close(fd); pipes.remove(fd)
            else:
                child = subprocess.Popen([sys.executable, "-I", "-c", SCENARIOS[scenario]])
            leader = process_identity(child.pid)
            emit("leader", identity=leader)
            emit("launching_closed")
            if scenario == "held":
                held_handshake(output, context, leader, child, ack_r, release_w, emit, snapshot())
                for fd in (ack_r, release_w):
                    os.close(fd); pipes.remove(fd)
            deadline, leader_done = time.monotonic() + timeout, False
            while True:
                require(time.monotonic() < deadline, "timeout")
                try:
                    info = os.waitid(os.P_ALL, 0, os.WEXITED | os.WNOHANG | os.WNOWAIT)
                except ChildProcessError:
                    require(leader_done, "ECHILD without leader status")
                    emit("empty", basis="waitid-ECHILD", launching_closed=True)
                    emit("complete"); outcome = "complete"; break
                if info is None:
                    time.sleep(.01); continue
                who = process_identity(info.si_pid)
                pid, status = os.waitpid(info.si_pid, 0)
                code = os.waitstatus_to_exitcode(status)
                if pid == child.pid:
                    require(who == leader, "leader identity changed")
                    child.returncode = code; leader_done = True
                emit("reaped", identity=who, exit_code=code)
                require(code == 0, "bad child exit")
        except Exception as exc:
            emit("failure", reason=type(exc).__name__ + ": " + str(exc))
        finally:
            for fd in pipes:
                os.close(fd)
        raw = snapshot()
    receipt = {"schema": 1, "attempt": attempt, "source_sha256": digest,
               "events_bytes": len(raw), "events_sha256": hashlib.sha256(raw).hexdigest(),
               "record_count": sequence, "outcome": outcome}
    check_path(journal, owned)
    publish_once(output / "receipt.json", marker_bytes(receipt))
    check_path(journal, owned)
    return 0 if outcome == "complete" else 2
