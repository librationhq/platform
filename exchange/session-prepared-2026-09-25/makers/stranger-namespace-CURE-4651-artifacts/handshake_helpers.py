
def marker_bytes(value):
    return (json.dumps(value, sort_keys=True) + "\n").encode()


def exact(value, expected):
    require(type(value) is type(expected), "marker JSON type")
    if isinstance(expected, dict):
        require(set(value) == set(expected), "marker fields")
        for key in expected:
            exact(value[key], expected[key])
    else:
        require(value == expected, "marker binding")


def make_ready(context, leader, prefix):
    return {"schema": 1, **{k: context[k] for k in (
        "attempt", "nonce", "source_sha256", "scenario", "namespace", "supervisor")},
        "phase": "child-acknowledged-unreleased", "leader": leader,
        "prefix_bytes": len(prefix), "prefix_sha256": hashlib.sha256(prefix).hexdigest(),
        "prefix_records": len(prefix.splitlines())}


def validate_ready(marker, context, leader, prefix):
    require(isinstance(marker, dict), "ready object")
    identity(marker.get("supervisor"), init=True)
    identity(marker.get("leader"))
    require(isinstance(context.get("nonce"), str) and re.fullmatch(
        r"[0-9a-f]{32}", context["nonce"]), "nonce")
    require(context["scenario"] == "held", "held profile")
    exact(marker, make_ready(context, leader, prefix))


def validate_release(marker, ready, ready_raw):
    require(ready_raw == marker_bytes(ready), "noncanonical ready bytes")
    exact(marker, {**ready, "phase": "release-held-child",
                   "ready_sha256": hashlib.sha256(ready_raw).hexdigest()})


def file_identity(stat):
    return stat.st_dev, stat.st_ino


def check_path(path, owned):
    current = Path(path).lstat()
    require(stat.S_ISREG(current.st_mode) and file_identity(current) == owned,
            "owned path missing or replaced")


def read_owned(path):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        observed = os.fstat(fd)
        require(stat.S_ISREG(observed.st_mode), "owned path must be regular")
        owned = file_identity(observed)
        check_path(path, owned)
        with os.fdopen(fd, "rb", closefd=False) as stream:
            raw = stream.read()
        check_path(path, owned)
        return raw, owned
    finally:
        os.close(fd)


def publish_once(path, raw):
    """Same-directory no-replace publication; file+directory fsync, no host-loss promise."""
    path = Path(path)
    temporary = path.with_name('.' + path.name + '.' + secrets.token_hex(16))
    try:
        with temporary.open('xb') as stream:
            stream.write(raw); stream.flush(); os.fsync(stream.fileno())
        os.link(temporary, path, follow_symlinks=False)  # fails if destination exists
        temporary.unlink()
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if temporary.exists():
            temporary.unlink()


def remaining(deadline, now):
    require(now < deadline, "handshake deadline")
    return deadline - now


def accept_ack(raw, live):
    require(raw == b"READY\n" and live is True, "child readiness/EOF/bytes")


def child_live(pid):
    return os.waitid(os.P_PID, pid, os.WEXITED | os.WNOHANG | os.WNOWAIT) is None


def await_ack(fd, child):
    deadline, raw = time.monotonic() + 3, b""
    while True:
        require(child_live(child.pid), "child died before ready")
        timeout = remaining(deadline, time.monotonic())
        readable, _, _ = select.select([fd], [], [], min(.05, timeout))
        if not readable:
            continue
        part = os.read(fd, 7)
        if not part:
            accept_ack(raw, child_live(child.pid)); return
        raw += part
        require(len(raw) <= 6, "invalid acknowledgement bytes")


def held_handshake(output, context, leader, child, ack_fd, release_fd, emit, prefix):
    await_ack(ack_fd, child)
    ready = make_ready(context, leader, prefix)
    ready_raw = marker_bytes(ready)
    release_path, ready_path = output / 'release.json', output / 'ready.json'
    require(not os.path.lexists(release_path), "preexisting release")
    require(child_live(child.pid), "child died before publication")
    publish_once(ready_path, ready_raw)
    _, ready_owned = read_owned(ready_path)
    ready_ctime = ready_path.lstat().st_ctime_ns
    emit('ready', marker=ready)
    deadline = time.monotonic() + 15
    while True:
        remaining(deadline, time.monotonic())
        require(child_live(child.pid), "held child died before release")
        check_path(ready_path, ready_owned)
        observed_ready, _ = read_owned(ready_path)
        require(observed_ready == ready_raw, "ready changed")
        if os.path.lexists(release_path):
            release_raw, release_owned = read_owned(release_path)
            require(release_path.lstat().st_ctime_ns > ready_ctime, "release predates ready")
            release = strict_json(release_raw)
            require(release_raw == marker_bytes(release), "noncanonical release bytes")
            validate_release(release, ready, ready_raw)
            check_path(release_path, release_owned)
            require(child_live(child.pid), "held child died at release")
            emit('release', marker=release)
            require(os.write(release_fd, b"GO\n") == 3, "short release pipe write")
            return
        time.sleep(.01)

