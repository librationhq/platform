"""Check Python wheel hashes, Dockerfile base images and the test database image."""
import os
from pathlib import Path
import re

if __package__:
    from . import suite
else:
    import suite  # road/check-fast runs as a script


LOCKS = ("road/requirements.txt", "packages/spine/requirements-runtime.txt")
CI_LOCK = LOCKS[0]
OPTIONS = {"--require-hashes", "--only-binary=:all:"}
_PEP508_NAME = r"(?:[A-Za-z0-9]|[A-Za-z0-9][A-Za-z0-9._-]*[A-Za-z0-9])"
_PEP440_PUBLIC = (
    r"(?:[1-9][0-9]*!)?"
    r"[0-9]+(?:\.[0-9]+)*"
    r"(?:(?:a|b|rc)[0-9]+)?"
    r"(?:\.post[0-9]+)?"
    r"(?:\.dev[0-9]+)?"
)
PIN = re.compile(rf"({_PEP508_NAME})(?:\[{_PEP508_NAME}(?:,{_PEP508_NAME})*\])?==({_PEP440_PUBLIC})")
HASH = re.compile(r"--hash=sha256:[0-9a-f]{64}")
IMAGE = re.compile(r"[^@\s$'\"]+@sha256:[0-9a-f]{64}")
_BOMS = (b"\xef\xbb\xbf", b"\xff\xfe", b"\xfe\xff", b"\x00\x00\xfe\xff")
_PEP263_COOKIE = re.compile(r"coding\s*[:=]", re.I)
_STAGE_INDEX = re.compile(r"0|[1-9][0-9]*")
_HWS = " \t\v\f\r"
_FLAG_WHITESPACE = _HWS
DOCKERFILE_VERBS = frozenset({
    "from", "run", "cmd", "label", "maintainer", "expose", "env",
    "add", "copy", "entrypoint", "volume", "user", "workdir", "arg",
    "onbuild", "stopsignal", "healthcheck", "shell",
})


def locked_wheels(path):
    if isinstance(path, (str, os.PathLike)):
        path = Path(path)
        raw = path.read_bytes()
    elif hasattr(path, "read_bytes"):
        raw = path.read_bytes()
    elif hasattr(path, "read_text"):
        raw = path.read_text(encoding="utf-8").encode("utf-8")
    else:
        raise TypeError(f"unsupported lock path object: {type(path).__name__}")
    label = getattr(path, "name", str(path))
    if raw.startswith(_BOMS):
        raise ValueError(f"{label} must not contain a byte order mark")
    if any(not (0x20 <= b <= 0x7E or b in (0x09, 0x0A)) for b in raw):
        raise ValueError(f"{label} must contain only printable ASCII, tab, and LF bytes")
    decoded = raw.decode("ascii")
    if _PEP263_COOKIE.search(decoded):
        raise ValueError(f"{label} must not declare a PEP-263 encoding cookie")
    lines = decoded.split("\n")
    for line in lines:
        if line.lstrip(" \t").startswith("#") and (line.endswith("\\") or line.rstrip(" \t").endswith("\\")):
            raise ValueError(f"{label} comment line must not end with a line continuation")
    options = set()
    pins = {}
    # pip joins continued lines before stripping whitespace-delimited inline comments.
    text = "\n".join("" if line.lstrip(" \t").startswith("#") else line for line in lines).replace("\\\n", "")
    for number, line in enumerate(text.split("\n"), 1):
        words = re.sub(r"(?:^|\s+)#.*$", "", line).split()
        if not words:
            continue
        if len(words) == 1 and words[0] in OPTIONS:
            options.add(words[0])
            continue
        pin = PIN.fullmatch(words[0])
        if not pin or len(words) < 2 or any(not HASH.fullmatch(word) for word in words[1:]):
            raise ValueError(f"{label} logical line {number} needs an exact version and SHA-256 hashes")
        name = re.sub(r"[-_.]+", "-", pin[1]).lower()
        if name in pins:
            raise ValueError(f"{label} repeats {name}")
        pins[name] = (pin[2], {word.removeprefix("--hash=sha256:") for word in words[1:]})
    if options != OPTIONS or not pins:
        raise ValueError(f"{label} needs pinned wheels and hash-required installation")
    return pins


def locked_packages(path):
    return {name: version for name, (version, _) in locked_wheels(path).items()}


def _is_prior_stage(ref, prior_stages, prior_stage_count):
    if ref.lower() in prior_stages:
        return True
    if _STAGE_INDEX.fullmatch(ref):
        return int(ref) < prior_stage_count
    return False


def _unquote(value):
    """Unwrap one layer of outer double quotes only when the opening quote spans the entire value."""
    if len(value) >= 2 and value[0] == '"' and value[-1] == '"' and '"' not in value[1:-1]:
        return value[1:-1]
    return value


def _leading_options(rest):
    """Parse leading `--flag` / `--flag=value` tokens before the first non-option argument.

    Matches BuildKit's horizontal whitespace (`[ \\t\\v\\f\\r]`) and never treats `'` as a quote delimiter.
    Double quotes stay bounded within a single option; any unclosed `"` or quoted span containing
    whitespace followed by `--` fails closed.
    """
    options = []
    i, n = 0, len(rest)
    while i < n:
        while i < n and rest[i] in _HWS:
            i += 1
        if i >= n or not rest.startswith("--", i):
            break
        if i + 2 == n or rest[i + 2] in _HWS:
            break  # end-of-options `--`
        start = i
        in_dquote = False
        while i < n:
            ch = rest[i]
            if ch == '"':
                in_dquote = not in_dquote
                i += 1
            elif ch in _HWS:
                if not in_dquote:
                    break
                j = i
                while j < n and rest[j] in _HWS:
                    j += 1
                if rest.startswith("--", j):
                    raise ValueError("Dockerfile dependency checks cannot read an ambiguous quoted instruction option")
                i = j
            else:
                i += 1
        if in_dquote:
            raise ValueError("Dockerfile dependency checks cannot parse an unclosed quote in instruction options")
        options.append(rest[start:i])
    return options


_leading_flags = _leading_options


def _parse_csv_fields(spec):
    """Parse a single strict CSV record for `--mount=`; reject bare, internal, or unbalanced double quotes.

    Allows either a whole RFC-4180 double-quoted field (`"type=bind"`) or an unquoted key with a
    clean double-quoted value (`from="console"`, `target="/tmp/a b"`).
    """
    if not spec:
        raise ValueError("unrecognized Dockerfile --mount option")
    fields = []
    i, n = 0, len(spec)
    while True:
        if i >= n:
            raise ValueError("unrecognized Dockerfile --mount option")
        buf = []
        if spec[i] == '"':
            i += 1
            closed = False
            while i < n:
                ch = spec[i]
                if ch == '"':
                    if i + 1 < n and spec[i + 1] == '"':
                        buf.append('"')
                        i += 2
                    else:
                        i += 1
                        closed = True
                        break
                else:
                    buf.append(ch)
                    i += 1
            if not closed or (i < n and spec[i] != ","):
                raise ValueError("unrecognized Dockerfile --mount option")
        else:
            seen_eq = False
            while i < n and spec[i] != ",":
                ch = spec[i]
                if ch == "=" and not seen_eq:
                    seen_eq = True
                    buf.append(ch)
                    i += 1
                    if i < n and spec[i] == '"':
                        i += 1
                        closed = False
                        while i < n:
                            if spec[i] == '"':
                                i += 1
                                closed = True
                                break
                            if spec[i] == ",":
                                raise ValueError("unrecognized Dockerfile --mount option")
                            buf.append(spec[i])
                            i += 1
                        if not closed or (i < n and spec[i] != ","):
                            raise ValueError("unrecognized Dockerfile --mount option")
                        break
                elif ch == '"':
                    raise ValueError("unrecognized Dockerfile --mount option")
                else:
                    buf.append(ch)
                    i += 1
        fields.append("".join(buf))
        if i == n:
            break
        i += 1
    return fields


def _mount_from_sources(mount_value):
    spec = mount_value.strip(_HWS)
    if not spec:
        raise ValueError("unrecognized Dockerfile --mount option")
    fields = _parse_csv_fields(spec)
    if len(fields) == 1 and len(spec) >= 2 and spec[0] == spec[-1] == '"':
        inner = spec[1:-1]
        if not inner or '"' in inner:
            raise ValueError("unrecognized Dockerfile --mount option")
        fields = _parse_csv_fields(inner)
    elif len(spec) >= 2 and spec[0] == spec[-1] == "'" and "'" not in spec[1:-1]:
        inner = spec[1:-1]
        if not inner or '"' in inner:
            raise ValueError("unrecognized Dockerfile --mount option")
        fields = _parse_csv_fields(inner)
    sources = []
    for field in fields:
        if '"' in field:
            raise ValueError("unrecognized Dockerfile --mount option")
        field = field.strip()
        if not field:
            raise ValueError("unrecognized Dockerfile --mount option")
        key, sep, value = field.partition("=")
        key = key.strip()
        if not key or any(q in key for q in ('"', "'")):
            raise ValueError("unrecognized Dockerfile --mount option")
        if key.lower() == "from":
            src = value.strip()
            if not sep or not src:
                raise ValueError("unrecognized Dockerfile --mount from option")
            sources.append(src)
    return sources


def external_images(dockerfile):
    """External OCI image references in a Dockerfile, excluding earlier build stages."""
    # Accept Docker's LF and CRLF physical lines and first-line BOM.
    text = dockerfile.removeprefix("\ufeff").replace("\r\n", "\n")
    if "\r" in text:
        raise ValueError("Dockerfile dependency checks require LF or CRLF line endings")
    if any((ord(ch) < 0x20 and ch not in ("\t", "\n")) or ord(ch) == 0x7F for ch in text):
        raise ValueError("Dockerfile dependency checks forbid ASCII control characters")
    if any(ch.isspace() and not ch.isascii() for ch in text):
        raise ValueError("Dockerfile dependency checks require ASCII whitespace (spaces or tabs) for indentation")
    lines = text.split("\n")
    for line in lines:
        stripped = line.lstrip(" \t")
        if stripped.startswith("#!"):
            raise ValueError("Dockerfile dependency checks forbid shebang lines")
        if stripped.startswith("//"):
            raise ValueError("Dockerfile dependency checks forbid C-style comment directives")
    escape = "\\"
    seen_directives = set()
    images = []
    directive_re = re.compile(r"([ \t]*)#([ \t]*)([A-Za-z][A-Za-z0-9]*)([ \t]*)=([ \t]*)(.*)")
    directive_like = re.compile(r"(?a)(?:syntax|escape|check)[ \t]*=", re.I)
    in_directives = True
    for line in lines:
        stripped = line.lstrip(" \t")
        if not stripped:
            in_directives = False
            continue
        if not stripped.startswith("#"):
            break
        directive = directive_re.fullmatch(line)
        if directive is not None:
            leading_ws, kind, raw_val = directive[1], directive[3].lower(), directive[6]
            value = raw_val.rstrip(" \t")
            if kind in ("syntax", "escape", "check"):
                if not in_directives:
                    raise ValueError("Dockerfile parser directive must appear contiguously at the top of the file")
                if leading_ws:
                    raise ValueError("Dockerfile parser directive cannot have leading whitespace")
                if kind in seen_directives:
                    raise ValueError(f"Dockerfile repeats the #{kind} parser directive")
                seen_directives.add(kind)
                if kind == "escape":
                    if not line.isascii() or value not in ("\\", "`"):
                        raise ValueError("Dockerfile escape directive must be \\ or `")
                    escape = value
                elif kind == "syntax":
                    if not value or any(ch.isspace() for ch in value):
                        raise ValueError("Dockerfile syntax directive needs a pinned image reference")
                    images.append(value)
                elif not value:
                    raise ValueError("Dockerfile check directive requires a value")
                continue
            in_directives = False
        else:
            in_directives = False
        if directive_like.search(stripped):
            raise ValueError("Dockerfile parser directive must appear contiguously at the top of the file")
    # Docker drops full-line comments and blank continuations, then joins without an added space.
    inst_lines = [line for line in lines if line.strip(" \t") and not line.lstrip(" \t").startswith("#")]
    logical_parts = []
    last_idx = len(inst_lines) - 1
    for idx, inst_line in enumerate(inst_lines):
        trimmed = inst_line.rstrip(" \t")
        if trimmed.endswith(escape * 2):
            raise ValueError("Dockerfile dependency checks cannot read a repeated escape at the end of a line")
        if idx < last_idx and trimmed.endswith(escape):
            logical_parts.append(trimmed[:-1])
        else:
            logical_parts.append(inst_line + ("\n" if idx < last_idx else ""))
    logical = "".join(logical_parts)
    if "<<" in logical:
        raise ValueError("Dockerfile dependency checks require instructions without here-documents or << tokens")
    prior_stages = set()
    prior_stage_count = 0
    current_stage_name = None
    declared = False
    for line in logical.split("\n"):
        words = line.split(None, 1)
        if not words:
            continue
        verb = words[0].lower()
        rest = words[1] if len(words) > 1 else ""
        if verb == "onbuild":
            raise ValueError("Dockerfile dependency checks require instructions without ONBUILD")
        if verb not in DOCKERFILE_VERBS:
            raise ValueError(f"unrecognized Dockerfile instruction: {words[0]}")
        if verb == "from":
            if declared:
                prior_stage_count += 1
                if current_stage_name is not None:
                    prior_stages.add(current_stage_name)
            declared = True
            source = re.fullmatch(
                r"[ \t]*FROM[ \t]+(?:--platform=\S+[ \t]+)?(\S+)"
                r"(?:[ \t]+AS[ \t]+((?a:[a-z][a-z0-9_.-]*)))?[ \t]*",
                line,
                re.I | re.ASCII,
            )
            if not source:
                raise ValueError("unrecognized Dockerfile base image declaration")
            ref = source[1]
            if ref.lower() != "scratch" and ref.lower() not in prior_stages:
                images.append(ref)
            current_stage_name = source[2].lower() if source[2] else None
        elif verb in ("copy", "add"):
            for option in _leading_options(rest):
                opt_name, sep, opt_value = option.partition("=")
                if opt_name.lower() == "--from":
                    ref = _unquote(opt_value.strip(_HWS))
                    if not sep or not ref:
                        raise ValueError("Dockerfile COPY --from requires an image or stage reference")
                    if not _is_prior_stage(ref, prior_stages, prior_stage_count):
                        images.append(ref)
        elif verb == "run":
            for option in _leading_options(rest):
                opt_name, sep, opt_value = option.partition("=")
                if opt_name.lower() == "--mount":
                    if not sep or not opt_value.strip(_HWS):
                        raise ValueError("Dockerfile RUN --mount requires mount options")
                    for src in _mount_from_sources(opt_value):
                        if not _is_prior_stage(src, prior_stages, prior_stage_count):
                            images.append(src)
    if not declared:
        raise ValueError("Dockerfile has no base image declaration")
    return images


def check_locks(tree):
    tree = Path(tree)
    for name in LOCKS:
        try:
            locked_packages(tree / name)
        except (OSError, ValueError) as exc:
            return "FAIL", f"{name}: {exc}"
    try:
        images = external_images((tree / "Dockerfile").read_bytes().decode("utf-8"))
    except (OSError, ValueError) as exc:
        return "FAIL", str(exc)
    if any(not IMAGE.fullmatch(image) for image in images):
        return "FAIL", "Dockerfile external base images need a SHA-256 digest"
    try:
        database = suite.image(tree)
    except (OSError, SyntaxError, SystemExit):
        return "FAIL", "the test database image must be a static image reference with a SHA-256 digest"
    if not IMAGE.fullmatch(database):
        return "FAIL", "the test database image needs a SHA-256 digest"
    return "ok", "both Python locks require wheel hashes and the base and test database images carry digests"
