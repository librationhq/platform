"""One approved public report copy. Semantic review and runtime grants are external."""

import argparse
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


GUARD_SHA256 = "a7a18a8f8cd5e5b275cbf51f5a92db137355a2e16c42b99dfd2e176c13f1b93e"
GUARD_PATH = "packages/spine/pii.py"
MARKER = b"[sha256 line, transformed at landing] "
EMAIL_MARKER = b"[an address-shaped token the person-data guard refuses, redacted]"
HEX = re.compile(r"[0-9a-f]{64}\Z")
COMMIT = re.compile(r"[0-9a-f]{40}\Z")
DIGEST_LINE = re.compile(rb"[0-9a-fA-F]{64}  [^\r\n]+(?:\r?\n)?\Z")


class Refusal(Exception):
    """Public reason code and optional line, never offending input values."""

    def __init__(self, code, line=None):
        self.code, self.line = code, line
        super().__init__(code if line is None else f"{code} at source line {line}")


@dataclass(frozen=True)
class CopyResult:
    data: bytes
    consumed_lines: int
    counts: dict


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, code, line=None):
    if not ok:
        raise Refusal(code, line)


def closed(obj, keys):
    require(type(obj) is dict and set(obj) == set(keys), "SCHEMA_KEYS")


def integer(value, minimum=0):
    require(type(value) is int and value >= minimum, "SCHEMA_INTEGER")


def digest(value):
    require(type(value) is str and HEX.fullmatch(value), "SCHEMA_DIGEST")


def relative(value):
    require(type(value) is str and value and not value.startswith("/"), "RELATIVE_PATH")
    require(all(part not in ("", ".", "..") for part in value.split("/")), "RELATIVE_PATH")
    require(not any(ord(c) < 32 or ord(c) == 127 or c in "\\:" for c in value), "RELATIVE_PATH")
    return value


def parse_json(data):
    def pairs(items):
        obj = {}
        for key, value in items:
            require(key not in obj, "JSON_DUPLICATE_KEY")
            obj[key] = value
        return obj

    try:
        return json.loads(data.decode("utf-8"), object_pairs_hook=pairs,
                          parse_constant=lambda _: (_ for _ in ()).throw(Refusal("JSON_CONSTANT")))
    except (UnicodeError, ValueError, TypeError) as exc:
        raise Refusal("JSON_FORMAT") from exc


def coordinates(entry, lines):
    integer(entry["line"], 1)
    integer(entry["start_byte"])
    integer(entry["end_byte"], 1)
    n, start, end = entry["line"], entry["start_byte"], entry["end_byte"]
    require(n <= len(lines) and start < end <= len(lines[n - 1]), "SPAN_RANGE", n)
    line = lines[n - 1]
    require(b"\n" not in line[start:end] and b"\r" not in line[start:end], "SPAN_NEWLINE", n)
    try:
        line[:start].decode("utf-8")
        line[start:end].decode("utf-8")
        line[end:].decode("utf-8")
    except UnicodeError as exc:
        raise Refusal("SPAN_UTF8", n) from exc
    return n, start, end


def overlap(a, b):
    return a[0] == b[0] and max(a[1], b[1]) < min(a[2], b[2])


def account_replacement(entry, line, start, end):
    form = entry["form"]
    require(form in ("home_prefix", "scratch_prefix"), "ACCOUNT_FORM", entry["line"])
    prefix = b"/Users/" if form == "home_prefix" else b"-Users-"
    token = line[start:end]
    require(token.startswith(prefix) and len(token) > len(prefix), "ACCOUNT_PREFIX", entry["line"])
    component = token[len(prefix):].decode("utf-8")
    require(not any(c.isspace() or ord(c) < 32 or ord(c) == 127 or c in "/\"'`<>:" for c in component),
            "ACCOUNT_COMPONENT", entry["line"])
    following = line[end:end + 1]
    delimiters = b"/ \t\r\n\"'`[](){}<>:;,!?"
    require(not following or following[0] in delimiters or (form == "scratch_prefix" and following == b"-"),
            "ACCOUNT_BOUNDARY", entry["line"])
    return b"~" if form == "home_prefix" else b"-Users-<user>"


def patch(data, origins, edits):
    output, mapping, pos = bytearray(), [], 0
    for start, end, replacement in sorted(edits):
        require(pos <= start < end <= len(data), "PATCH_OVERLAP")
        output.extend(data[pos:start]); mapping.extend(origins[pos:start])
        output.extend(replacement); mapping.extend([None] * len(replacement))
        pos = end
    output.extend(data[pos:]); mapping.extend(origins[pos:])
    return bytes(output), mapping


def original_interval(origins, start, end, line_number):
    positions = origins[start:end]
    require(positions and all(type(p) is int for p in positions), "PHONE_ORIGIN", line_number)
    require(positions == list(range(positions[0], positions[0] + len(positions))), "PHONE_ORIGIN", line_number)
    return line_number, positions[0], positions[-1] + 1


def mark_machine(run):
    output, digits = bytearray(), 0
    for byte in run:
        output.append(byte)
        if 48 <= byte <= 57:
            digits += 1
            if digits == 5:
                output.extend(b"\xc2\xb7")
    return bytes(output)


def load_guard(guard_bytes, packages_init_bytes, spine_init_bytes):
    require(sha(guard_bytes) == GUARD_SHA256, "GUARD_BINDING")
    require(packages_init_bytes == b"" and spine_init_bytes == b"", "GUARD_INITIALIZERS")
    # Root-approved exact-byte loading. No sys.path, sys.modules or discovery.
    namespace = {"__name__": "packages.spine.pii", "__file__": GUARD_PATH}
    exec(compile(guard_bytes, GUARD_PATH, "exec"), namespace)
    return namespace


def validate_profile(profile, approval, profile_bytes, profile_path, source_bytes, main_bytes):
    closed(profile, ("version", "source_path", "source_sha256", "destination_path", "guard_sha256",
                     "coverage", "spans", "machine_numbers", "digest_lines", "main"))
    closed(approval, ("version", "decision", "profile_path", "profile_sha256", "source_sha256",
                      "destination_path", "guard_sha256", "main_commit", "main_blob_sha256", "checker"))
    require(type(profile["version"]) is int and profile["version"] == 1 and
            type(approval["version"]) is int and approval["version"] == 1, "SCHEMA_VERSION")
    relative(profile_path); relative(profile["source_path"]); relative(profile["destination_path"])
    relative(approval["profile_path"]); relative(approval["destination_path"])
    require(type(approval["checker"]) is str and re.fullmatch(r"[A-Za-z0-9_.-]+", approval["checker"]), "CHECKER_IDENTIFIER")
    for key in ("source_sha256", "guard_sha256"):
        digest(profile[key]); digest(approval[key])
    digest(approval["profile_sha256"])
    require(approval["decision"] == "APPROVE" and approval["profile_path"] == profile_path and
            approval["profile_sha256"] == sha(profile_bytes), "APPROVAL_SUBJECT")
    require(profile["source_sha256"] == sha(source_bytes), "SOURCE_BINDING")
    require(profile["guard_sha256"] == GUARD_SHA256, "GUARD_BINDING")
    main = profile["main"]
    closed(main, ("commit", "blob_sha256", "disclosures"))
    require(type(main["commit"]) is str and COMMIT.fullmatch(main["commit"]), "MAIN_COMMIT")
    if main["blob_sha256"] is not None:
        digest(main["blob_sha256"])
    require((main_bytes is None and main["blob_sha256"] is None) or
            (type(main_bytes) is bytes and main["blob_sha256"] == sha(main_bytes)), "MAIN_BINDING")
    require(approval["source_sha256"] == profile["source_sha256"] and
            approval["destination_path"] == profile["destination_path"] and
            approval["guard_sha256"] == profile["guard_sha256"] and
            approval["main_commit"] == main["commit"] and
            approval["main_blob_sha256"] == main["blob_sha256"], "APPROVAL_BINDING")
    closed(profile["coverage"], ("build_account", "cofounder_name"))
    for coverage in profile["coverage"].values():
        closed(coverage, ("status", "hit_count"))
        require(coverage["status"] == "REVIEWED", "COVERAGE_UNREVIEWED")
        integer(coverage["hit_count"])
    for key in ("spans", "machine_numbers", "digest_lines"):
        require(type(profile[key]) is list, "SCHEMA_LIST")
    require(type(main["disclosures"]) is list, "SCHEMA_LIST")


def disclosure(counts):
    if not any(counts.values()):
        return b""
    return ("*Landed copy: {build_account} build-account prefix(s) replaced; "
            "{cofounder_name} co-founder span(s) replaced; {email} unregistered email token(s) redacted; "
            "{machine} verified machine-number run(s) marked; {digest} digest/path line(s) prefixed with "
            "`[sha256 line, transformed at landing] `; approved transformations and disclosures only.*\n\n"
            ).format(**counts).encode("utf-8")


def align(lines, original_lines, main_bytes, entries):
    if main_bytes is None:
        require(not entries, "ABSENT_MAIN_DISCLOSURES")
        return 0
    require(not main_bytes or main_bytes.endswith(b"\n"), "MAIN_PARTIAL_LINE")
    skips, previous_end = {}, 0
    for entry in entries:
        closed(entry, ("start_byte", "end_byte", "sha256"))
        integer(entry["start_byte"]); integer(entry["end_byte"], 1); digest(entry["sha256"])
        start, end = entry["start_byte"], entry["end_byte"]
        require(previous_end <= start < end <= len(main_bytes), "HISTORY_SPAN")
        text = main_bytes[start:end]
        require((start == 0 or main_bytes[start - 1:start] == b"\n") and
                text.endswith(b"*\n\n") and b"\n" not in text[:-3] and
                text.startswith((b"*Landed copy", b"*Transformed at landing")), "HISTORY_DISCLOSURE")
        require(sha(text) == entry["sha256"], "HISTORY_BINDING")
        skips[start] = end; previous_end = end
    # Explore both exact possibilities; never silently prefer disclosure skipping.
    pending, visited, completions = [(0, 0)], set(), set()
    while pending:
        index, pos = pending.pop()
        if (index, pos) in visited:
            continue
        visited.add((index, pos))
        if pos == len(main_bytes):
            if index == 0 or original_lines[index - 1].endswith(b"\n"):
                completions.add(index)
            continue
        if pos in skips:
            pending.append((index, skips[pos]))
        if index < len(lines) and main_bytes.startswith(lines[index], pos):
            pending.append((index + 1, pos + len(lines[index])))
    require(len(completions) == 1, "MAIN_ALIGNMENT")
    return completions.pop()


def render_report(*, source_bytes, profile_bytes, approval_bytes, approval_sha256, profile_path,
                  main_bytes, guard_bytes, packages_init_bytes=b"", spine_init_bytes=b""):
    """Validate all authenticated bytes, then render; performs no file publication."""
    digest(approval_sha256)
    require(sha(approval_bytes) == approval_sha256, "APPROVAL_BYTES")
    profile, approval = parse_json(profile_bytes), parse_json(approval_bytes)
    validate_profile(profile, approval, profile_bytes, profile_path, source_bytes, main_bytes)
    guard = load_guard(guard_bytes, packages_init_bytes, spine_init_bytes)
    try:
        source_bytes.decode("utf-8")
    except UnicodeError as exc:
        raise Refusal("SOURCE_UTF8") from exc
    lines = source_bytes.splitlines(keepends=True)
    identity, counts_by_line, last_key = {}, [], (0, 0, 0)
    totals = {"build_account": 0, "cofounder_name": 0}
    identity_intervals = []
    for entry in profile["spans"]:
        require(type(entry) is dict, "SCHEMA_KEYS")
        kind = entry.get("class")
        require(type(kind) is str and kind in totals, "SPAN_CLASS")
        closed(entry, ("class", "form", "line", "start_byte", "end_byte") if kind == "build_account"
               else ("class", "line", "start_byte", "end_byte"))
        key = coordinates(entry, lines)
        require(key > last_key and not any(overlap(key, old) for old in identity_intervals), "SPAN_OVERLAP", key[0])
        last_key = key; identity_intervals.append(key)
        n, start, end = key
        replacement = account_replacement(entry, lines[n - 1], start, end) if kind == "build_account" else b"[the co-founder]"
        identity.setdefault(n, []).append((start, end, replacement, kind))
        totals[kind] += 1
    require(all(profile["coverage"][key]["hit_count"] == value for key, value in totals.items()), "COVERAGE_COUNT")
    exceptions = {}
    for entry in profile["machine_numbers"]:
        closed(entry, ("source_sha256", "line", "start_byte", "end_byte", "run_sha256", "kind"))
        digest(entry["source_sha256"]); digest(entry["run_sha256"])
        key = coordinates(entry, lines)
        require(entry["source_sha256"] == profile["source_sha256"], "EXCEPTION_SOURCE", key[0])
        require(entry["kind"] in ("sha256", "timestamp", "counter", "identifier"), "EXCEPTION_KIND", key[0])
        require(key not in exceptions and not any(overlap(key, old) for old in exceptions), "EXCEPTION_DUPLICATE", key[0])
        require(not any(overlap(key, old) for old in identity_intervals), "EXCEPTION_OVERLAP", key[0])
        require(sha(lines[key[0] - 1][key[1]:key[2]]) == entry["run_sha256"], "EXCEPTION_RUN", key[0])
        exceptions[key] = entry
    annotated = {}
    for entry in profile["digest_lines"]:
        closed(entry, ("source_sha256", "line", "line_sha256"))
        digest(entry["source_sha256"]); digest(entry["line_sha256"]); integer(entry["line"], 1)
        n = entry["line"]
        require(n <= len(lines) and n not in annotated, "DIGEST_ANNOTATION", n)
        require(entry["source_sha256"] == profile["source_sha256"] and
                entry["line_sha256"] == sha(lines[n - 1]) and DIGEST_LINE.fullmatch(lines[n - 1]), "DIGEST_BINDING", n)
        annotated[n] = entry
    require(set(annotated) == {i for i, line in enumerate(lines, 1) if DIGEST_LINE.fullmatch(line)}, "DIGEST_COVERAGE")
    transformed, used = [], set()
    for n, original in enumerate(lines, 1):
        counts = {"build_account": 0, "cofounder_name": 0, "email": 0, "machine": 0, "digest": 0}
        edits = []
        for start, end, replacement, kind in identity.get(n, []):
            edits.append((start, end, replacement)); counts[kind] += 1
        data, origins = patch(original, list(range(len(original))), edits)
        emails = []
        for match in guard["EMAIL"].finditer(data):
            if not guard["registered_email"](match.group()):
                interval = original_interval(origins, match.start(), match.end(), n)
                require(not any(overlap(interval, key) for key in exceptions), "EXCEPTION_OVERLAP", n)
                emails.append((match.start(), match.end(), EMAIL_MARKER)); counts["email"] += 1
        data, origins = patch(data, origins, emails)
        phones = []
        for match in guard["PHONE"].finditer(data):
            if guard["ALLOWED_PHONE"].search(match.group()):
                continue
            key = original_interval(origins, match.start(), match.end(), n)
            require(key in exceptions and original[key[1]:key[2]] == match.group() and
                    sha(match.group()) == exceptions[key]["run_sha256"], "PHONE_UNVERIFIED", n)
            used.add(key); counts["machine"] += 1
            phones.append((match.start(), match.end(), mark_machine(match.group())))
        data, origins = patch(data, origins, phones)
        if n in annotated:
            data = MARKER + data; counts["digest"] = 1
        transformed.append(data); counts_by_line.append(counts)
    require(used == set(exceptions), "EXCEPTION_UNUSED")
    consumed = align(transformed, lines, main_bytes, profile["main"]["disclosures"])
    counts = {key: sum(row[key] for row in counts_by_line[consumed:])
              for key in ("build_account", "cofounder_name", "email", "machine", "digest")}
    if main_bytes:
        require(counts["digest"] == 0, "MAIN_FIRST_LINE_DISCLOSURE")
        old_digest_count = sum(row["digest"] for row in counts_by_line[:consumed])
        if old_digest_count:
            first = main_bytes.split(b"\n", 1)[0]
            require(MARKER.rstrip() in first and
                    re.search(rb"(?<![0-9])" + str(old_digest_count).encode() + rb" (?:digest/path )?line\(s\)(?![0-9])", first),
                    "MAIN_FIRST_LINE_DISCLOSURE")
    tail = b"".join(transformed[consumed:])
    data = (main_bytes or b"") + disclosure(counts) + tail
    return CopyResult(data, consumed, counts)


def safe_path(root, rel, allow_missing=False):
    relative(rel)
    path = root
    parts = rel.split("/")
    for index, part in enumerate(parts):
        path = path / part
        require(not path.is_symlink(), "PATH_SYMLINK")
        if not path.exists():
            require(allow_missing, "INPUT_MISSING")
        elif index < len(parts) - 1:
            require(path.is_dir(), "PATH_PARENT")
    return path


def read_main(root, commit, destination):
    require(type(commit) is str and COMMIT.fullmatch(commit), "MAIN_COMMIT")
    relative(destination)
    env = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "GIT_CONFIG_NOSYSTEM": "1",
           "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_NO_REPLACE_OBJECTS": "1", "GIT_OPTIONAL_LOCKS": "0",
           "GIT_NO_LAZY_FETCH": "1", "GIT_ALLOW_PROTOCOL": ""}
    cmd = ["/usr/bin/git", "-c", "protocol.allow=never", "-C", str(root), "cat-file", "--batch"]

    def read_object(oid, kind):
        require(COMMIT.fullmatch(oid), "MAIN_READ")
        result = subprocess.run(cmd, input=(oid + "\n").encode("ascii"),
                                capture_output=True, env=env, check=False)
        require(result.returncode == 0 and b"\n" in result.stdout, "MAIN_OBJECT_UNAVAILABLE")
        header, body = result.stdout.split(b"\n", 1)
        require(header != (oid + " missing").encode("ascii"), "MAIN_OBJECT_UNAVAILABLE")
        fields = header.split()
        require(len(fields) == 3 and fields[0] == oid.encode("ascii") and
                fields[1] == kind and fields[2].isdigit(), "MAIN_READ")
        size = int(fields[2])
        require(len(body) == size + 1 and body[-1:] == b"\n", "MAIN_READ")
        raw = body[:size]
        identity = hashlib.sha1(kind + b" " + str(size).encode("ascii") + b"\0" + raw,
                                usedforsecurity=False).hexdigest()
        require(identity == oid, "MAIN_READ")
        return raw

    def tree_entries(raw):
        entries, pos = {}, 0
        while pos < len(raw):
            space, nul = raw.find(b" ", pos), raw.find(b"\0", pos)
            require(pos < space < nul and nul + 21 <= len(raw), "MAIN_READ")
            mode, name = raw[pos:space], raw[space + 1:nul]
            require(mode in (b"40000", b"040000", b"100644", b"100755", b"120000", b"160000") and
                    name and b"/" not in name and name not in entries, "MAIN_READ")
            entries[name] = (mode, raw[nul + 1:nul + 21].hex())
            pos = nul + 21
        return entries

    committed = read_object(commit, b"commit")
    first = committed.split(b"\n", 1)[0]
    require(re.fullmatch(rb"tree [0-9a-f]{40}", first), "MAIN_READ")
    tree_oid = first[5:].decode("ascii")
    components = destination.split("/")
    for index, component in enumerate(components):
        entries = tree_entries(read_object(tree_oid, b"tree"))
        selected = entries.get(component.encode("utf-8"))
        if selected is None:
            # Only a successfully read, authenticated ancestor tree proves absence.
            return None
        mode, oid = selected
        if index == len(components) - 1:
            require(mode in (b"100644", b"100755"), "MAIN_PATH_TYPE")
            return read_object(oid, b"blob")
        require(mode in (b"40000", b"040000"), "MAIN_PATH_TYPE")
        tree_oid = oid
    raise Refusal("MAIN_READ")


def current_destination(path, expected):
    require(not path.is_symlink(), "PATH_SYMLINK")
    if expected is None:
        require(not path.exists(), "DESTINATION_CHANGED")
    else:
        require(path.is_file() and path.read_bytes() == expected, "DESTINATION_CHANGED")


def publish(destination, data, expected):
    """Single-writer atomic replace; os.replace is the publication point."""
    current_destination(destination, expected)
    for parent in (destination.parent, *destination.parent.parents):
        require(not parent.is_symlink(), "PATH_SYMLINK")
    destination.parent.mkdir(parents=True, exist_ok=True)
    for parent in (destination.parent, *destination.parent.parents):
        require(not parent.is_symlink(), "PATH_SYMLINK")
    fd, temporary = tempfile.mkstemp(prefix=".public-report-copy-", dir=destination.parent)
    temporary = Path(temporary)
    replaced = False
    try:
        with os.fdopen(fd, "wb") as stream:
            os.fchmod(stream.fileno(), 0o644)
            stream.write(data); stream.flush(); os.fsync(stream.fileno())
        current_destination(destination, expected)
        os.replace(temporary, destination)
        replaced = True
    finally:
        if not replaced and temporary.exists():
            temporary.unlink()


def report_success(destination_rel, data):
    print(json.dumps({"outcome": "published", "destination_path": destination_rel,
                      "sha256": sha(data)}, sort_keys=True), flush=True)


class QuietParser(argparse.ArgumentParser):
    def error(self, message):
        raise Refusal("CLI_ARGUMENTS")


def main(argv=None):
    parser = QuietParser(description=__doc__)
    parser.add_argument("source_root"); parser.add_argument("landing_root")
    parser.add_argument("--profile", required=True); parser.add_argument("--approval", required=True)
    parser.add_argument("--approval-sha256", required=True)
    published = False
    try:
        args = parser.parse_args(argv)
        source_root = Path(args.source_root).resolve(strict=True)
        landing_root = Path(args.landing_root).resolve(strict=True)
        require(source_root.is_dir() and landing_root.is_dir(), "ROOT_DIRECTORY")
        profile_bytes = safe_path(source_root, args.profile).read_bytes()
        approval_bytes = safe_path(source_root, args.approval).read_bytes()
        digest(args.approval_sha256)
        require(sha(approval_bytes) == args.approval_sha256, "APPROVAL_BYTES")
        profile = parse_json(profile_bytes)
        approval = parse_json(approval_bytes)
        closed(approval, ("version", "decision", "profile_path", "profile_sha256", "source_sha256",
                          "destination_path", "guard_sha256", "main_commit", "main_blob_sha256", "checker"))
        require(approval["decision"] == "APPROVE" and approval["profile_path"] == args.profile and
                approval["profile_sha256"] == sha(profile_bytes), "APPROVAL_SUBJECT")
        require(type(profile) is dict and "source_path" in profile and "destination_path" in profile and
                "main" in profile and type(profile["main"]) is dict and "commit" in profile["main"], "SCHEMA_KEYS")
        source_bytes = safe_path(source_root, profile["source_path"]).read_bytes()
        destination_rel = relative(profile["destination_path"])
        destination = safe_path(landing_root, destination_rel, allow_missing=True)
        main_bytes = read_main(landing_root, profile["main"]["commit"], destination_rel)
        guard_bytes = safe_path(landing_root, GUARD_PATH).read_bytes()
        packages_init_bytes = safe_path(landing_root, "packages/__init__.py").read_bytes()
        spine_init_bytes = safe_path(landing_root, "packages/spine/__init__.py").read_bytes()
        result = render_report(source_bytes=source_bytes, profile_bytes=profile_bytes,
                               approval_bytes=approval_bytes, approval_sha256=args.approval_sha256,
                               profile_path=args.profile, main_bytes=main_bytes, guard_bytes=guard_bytes,
                               packages_init_bytes=packages_init_bytes, spine_init_bytes=spine_init_bytes)
        current_destination(destination, main_bytes)
        if result.data == main_bytes:
            print(json.dumps({"outcome": "unchanged", "destination_path": destination_rel,
                              "sha256": sha(result.data)}, sort_keys=True), flush=True)
            return 0
        publish(destination, result.data, main_bytes)
        published = True
        report_success(destination_rel, result.data)
        return 0
    except Refusal as exc:
        if published:
            print("published, reporting failed", file=sys.stderr)
            return 4
        print(str(exc), file=sys.stderr)
        return 2
    except Exception:
        if published:
            print("published, reporting failed", file=sys.stderr)
            return 4
        print("prepublication I/O or setup failure", file=sys.stderr)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
