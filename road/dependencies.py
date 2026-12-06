"""Check Python wheel hashes, Dockerfile base images and the test database image."""
import csv
from pathlib import Path
import re

if __package__:
    from . import suite
else:
    import suite  # road/check-fast runs as a script


LOCKS = ("road/requirements.txt", "packages/spine/requirements-runtime.txt")
OPTIONS = {"--require-hashes", "--only-binary=:all:"}
PIN = re.compile(r"([A-Za-z0-9_.-]+)(?:\[[A-Za-z0-9_,.-]+\])?==([0-9][A-Za-z0-9_.!+-]*)")
HASH = re.compile(r"--hash=sha256:[0-9a-f]{64}")
IMAGE = re.compile(r"[^@\s$'\"]+@sha256:[0-9a-f]{64}")


def locked_wheels(path):
    options = set()
    pins = {}
    # pip joins continued lines before stripping whitespace-delimited inline comments.
    lines = path.read_text(encoding="utf-8").splitlines()
    text = "\n".join("" if line.lstrip().startswith("#") else line for line in lines).replace("\\\n", "")
    for number, line in enumerate(text.splitlines(), 1):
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


def _mount_from_sources(mount_value):
    spec = mount_value
    if not spec:
        raise ValueError("unrecognized Dockerfile --mount option")
    try:
        rows = list(csv.reader([spec], strict=True))
    except csv.Error as exc:
        raise ValueError("unrecognized Dockerfile --mount option") from exc
    if len(rows) != 1 or not rows[0]:
        raise ValueError("unrecognized Dockerfile --mount option")
    fields = rows[0]
    if len(fields) == 1 and len(spec) >= 2 and spec[0] == spec[-1] == '"':
        inner = fields[0]
        if not inner:
            raise ValueError("unrecognized Dockerfile --mount option")
        try:
            rows = list(csv.reader([inner], strict=True))
        except csv.Error as exc:
            raise ValueError("unrecognized Dockerfile --mount option") from exc
        if len(rows) != 1 or not rows[0]:
            raise ValueError("unrecognized Dockerfile --mount option")
        fields = rows[0]
    elif len(spec) >= 2 and spec[0] == spec[-1] == "'" and "'" not in spec[1:-1]:
        inner = spec[1:-1]
        if not inner:
            raise ValueError("unrecognized Dockerfile --mount option")
        try:
            rows = list(csv.reader([inner], strict=True))
        except csv.Error as exc:
            raise ValueError("unrecognized Dockerfile --mount option") from exc
        if len(rows) != 1 or not rows[0]:
            raise ValueError("unrecognized Dockerfile --mount option")
        fields = rows[0]
    sources = []
    for field in fields:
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
    escape = "\\"
    directives = set()
    images = []
    declaration = r"\s*#\s*(syntax|escape|check)\s*=\s*(.*?)\s*"
    for line in lines:
        directive = re.fullmatch(declaration, line, re.I)
        if directive is None:
            break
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
