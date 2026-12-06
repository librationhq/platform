"""Check Python wheel hashes, Dockerfile base images and the test database image."""
from pathlib import Path
import re

if __package__:
    from . import suite
else:
    import suite  # road/check-fast runs as a script


LOCKS = ("road/requirements.txt", "packages/spine/requirements-runtime.txt")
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
DOCKERFILE_VERBS = frozenset({
    "from", "run", "cmd", "label", "maintainer", "expose", "env",
    "add", "copy", "entrypoint", "volume", "user", "workdir", "arg",
    "onbuild", "stopsignal", "healthcheck", "shell",
})


def locked_wheels(path):
    path = Path(path)
    raw = path.read_bytes()
    if raw.startswith(_BOMS):
        raise ValueError(f"{path.name} must not contain a byte order mark")
    if any(not (0x20 <= b <= 0x7E or b in (0x09, 0x0A)) for b in raw):
        raise ValueError(f"{path.name} must contain only printable ASCII, tab, and LF bytes")
    decoded = raw.decode("ascii")
    if _PEP263_COOKIE.search(decoded):
        raise ValueError(f"{path.name} must not declare a PEP-263 encoding cookie")
    lines = decoded.split("\n")
    for line in lines:
        if line.lstrip(" \t").startswith("#") and (line.endswith("\\") or line.rstrip(" \t").endswith("\\")):
            raise ValueError(f"{path.name} comment line must not end with a line continuation")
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
            raise ValueError(f"{path.name} logical line {number} needs an exact version and SHA-256 hashes")
        name = re.sub(r"[-_.]+", "-", pin[1]).lower()
        if name in pins:
            raise ValueError(f"{path.name} repeats {name}")
        pins[name] = (pin[2], {word.removeprefix("--hash=sha256:") for word in words[1:]})
    if options != OPTIONS or not pins:
        raise ValueError(f"{path.name} needs pinned wheels and hash-required installation")
    return pins


def locked_packages(path):
    return {name: version for name, (version, _) in locked_wheels(path).items()}


def _is_prior_stage(ref, prior_stages, prior_stage_count):
    if ref.lower() in prior_stages:
        return True
    if re.fullmatch(r"(?:0|[1-9][0-9]*)", ref):
        return int(ref) < prior_stage_count
    return False


_FLAG_WHITESPACE = " \t\v\f\r"


def _leading_flags(rest):
    """Extract leading Dockerfile --flag tokens matching BuildKit's tokenWhitespace."""
    flags = []
    i, n = 0, len(rest)
    while i < n:
        while i < n and rest[i] in _FLAG_WHITESPACE:
            i += 1
        if not rest.startswith("--", i):
            break
        if i + 2 == n or rest[i + 2] in _FLAG_WHITESPACE:
            break
        start = i
        while i < n and rest[i] not in _FLAG_WHITESPACE:
            i += 1
        flags.append(rest[start:i])
    return flags


def _parse_csv_fields(spec):
    """Parse a single strict RFC-4180 CSV record; reject bare or unbalanced double quotes."""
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
            while i < n and spec[i] != ",":
                if spec[i] == '"':
                    raise ValueError("unrecognized Dockerfile --mount option")
                buf.append(spec[i])
                i += 1
        fields.append("".join(buf))
        if i == n:
            break
        i += 1
    return fields


def _mount_from_sources(mount_value):
    spec = mount_value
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
    lines = text.split("\n")
    if any(line.lstrip() != line.lstrip(" \t") for line in lines):
        raise ValueError("Dockerfile dependency checks require spaces or tabs for indentation")
    for line in lines:
        stripped = line.lstrip(" \t")
        if stripped.startswith("#!"):
            raise ValueError("Dockerfile dependency checks forbid shebang lines")
        if stripped.startswith("//"):
            raise ValueError("Dockerfile dependency checks forbid C-style comment directives")
    escape = "\\"
    directives = set()
    images = []
    declaration = r"\s*#\s*(syntax|escape|check)\s*=\s*(.*?)\s*"
    directive_like = re.compile(r"(?:syntax|escape|check)\s*=", re.I)
    in_directives = True
    for line in lines:
        stripped = line.lstrip(" \t")
        if not stripped:
            in_directives = False
            continue
        if not stripped.startswith("#"):
            break
        if in_directives:
            directive = re.fullmatch(declaration, line, re.I)
            if directive is not None:
                if re.search(r"[^\S \t]", line):
                    raise ValueError("Dockerfile dependency checks require spaces or tabs in parser directives")
                name, value = directive[1].lower(), directive[2]
                if not value or name in directives:
                    raise ValueError("unrecognized or repeated Dockerfile parser directive")
                directives.add(name)
                if name == "escape":
                    if value not in ("\\", "`"):
                        raise ValueError("unrecognized Dockerfile escape directive")
                    escape = value
                elif name == "syntax":
                    if any(ch.isspace() for ch in value):
                        raise ValueError("unrecognized Dockerfile syntax directive")
                    images.append(value)
                continue
            in_directives = False
        if directive_like.search(stripped):
            raise ValueError("Dockerfile parser directive must appear contiguously at the top of the file")
    # Docker drops full-line comments and blank continuations, then joins without an added space.
    instructions = "\n".join(line for line in lines if line.strip() and not line.lstrip().startswith("#"))
    token = re.escape(escape)
    if re.search(rf"{token}{{2,}}[ \t]*(?:\n|\Z)", instructions):
        raise ValueError("Dockerfile dependency checks cannot read a repeated escape at the end of a line")
    logical = re.sub(rf"{token}[ \t]*\n", "", instructions)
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
            source = re.fullmatch(r"[ \t]*FROM[ \t]+(?:--platform=\S+[ \t]+)?(\S+)"
                                  r"(?:[ \t]+AS[ \t]+((?a:[a-z][a-z0-9_.-]*)))?[ \t]*",
                                  line, re.I)
            if not source:
                raise ValueError("unrecognized Dockerfile base image declaration")
            ref = source[1]
            if ref.lower() != "scratch" and ref.lower() not in prior_stages:
                images.append(ref)
            current_stage_name = source[2].lower() if source[2] else None
        elif verb in ("copy", "add"):
            for flag in _leading_flags(rest):
                key, sep, value = flag[2:].partition("=")
                if key.lower() == "from":
                    if not sep or not value:
                        raise ValueError("unrecognized Dockerfile --from option")
                    if not _is_prior_stage(value, prior_stages, prior_stage_count):
                        images.append(value)
        elif verb == "run":
            for flag in _leading_flags(rest):
                key, sep, value = flag[2:].partition("=")
                if key.lower() == "mount":
                    if not sep or not value:
                        raise ValueError("unrecognized Dockerfile --mount option")
                    for src in _mount_from_sources(value):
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
