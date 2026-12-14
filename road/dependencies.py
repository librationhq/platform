"""Check Python wheel hashes, Dockerfile base images and the test database image."""
import csv
from pathlib import Path
import re

if __package__:
    from . import suite
else:
    import suite  # road/check-fast runs as a script


CI_LOCK = "road/requirements.txt"
OPTIONS = {"--require-hashes", "--only-binary=:all:"}
PIN = re.compile(r"([A-Za-z0-9_.-]+)(?:\[[A-Za-z0-9_,.-]+\])?==([0-9][A-Za-z0-9_.!+-]*)")
HASH = re.compile(r"--hash=sha256:[0-9a-f]{64}")
IMAGE = re.compile(r"[^@\s$]+@sha256:[0-9a-f]{64}")
_STAGE_INDEX = re.compile(r"0|[1-9][0-9]*")


def locked_packages(path):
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
        pins[name] = pin[2]
    if options != OPTIONS or not pins:
        raise ValueError(f"{path.name} needs pinned wheels and hash-required installation")
    return pins


def _unquote(value):
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1]
    return value


def _leading_options(rest):
    """Parse leading `--flag` / `--flag=value` tokens before the first non-option argument."""
    options = []
    i, n = 0, len(rest)
    while i < n:
        while i < n and rest[i] in (" ", "\t"):
            i += 1
        if i >= n or not rest.startswith("--", i):
            break
        if i + 2 == n or rest[i + 2] in (" ", "\t"):
            break  # end-of-options `--`
        start = i
        quote = None
        while i < n:
            ch = rest[i]
            if quote is not None:
                if ch == quote:
                    quote = None
                i += 1
            elif ch in ("'", '"'):
                quote = ch
                i += 1
            elif ch in (" ", "\t"):
                break
            else:
                i += 1
        if quote is not None:
            raise ValueError("Dockerfile dependency checks cannot parse an unclosed quote in instruction options")
        options.append(rest[start:i])
    return options


def _mount_from_refs(spec):
    """Extract any `from=<ref>` values from a Dockerfile `RUN --mount=<spec>` option."""
    raw = _unquote(spec.strip())
    if not raw:
        raise ValueError("Dockerfile RUN --mount requires mount options")
    try:
        fields = next(csv.reader([raw]))
    except csv.Error as exc:
        raise ValueError(f"Dockerfile RUN --mount options could not be parsed: {exc}") from None
    refs = []
    for field in fields:
        key, sep, value = field.partition("=")
        if key.strip().lower() == "from":
            ref = _unquote(value.strip())
            if not sep or not ref:
                raise ValueError("Dockerfile RUN --mount from= requires an image or stage reference")
            refs.append(ref)
    return refs


def external_images(dockerfile):
    """External image references in Dockerfile `# syntax=`, `FROM`, `COPY --from=`, and `RUN --mount=...from=`."""
    # Accept Docker's LF and CRLF physical lines and first-line BOM.
    text = dockerfile.removeprefix("\ufeff").replace("\r\n", "\n")
    if "\r" in text:
        raise ValueError("Dockerfile dependency checks require LF or CRLF line endings")
    lines = text.split("\n")
    escape = "\\"
    images = []
    for line in lines:
        directive = re.fullmatch(r"\s*#\s*(syntax|escape|check)\s*=\s*(.*?)\s*", line, re.I)
        if not directive:
            break
        kind = directive[1].lower()
        if kind == "escape" and directive[2] in ("\\", "`"):
            escape = directive[2]
        elif kind == "syntax":
            if not directive[2]:
                raise ValueError("Dockerfile syntax directive needs a pinned image reference")
            images.append(directive[2])
    # Docker drops full-line comments and blank continuations, then joins without an added space.
    instructions = "\n".join(line for line in lines if line.strip() and not line.lstrip().startswith("#"))
    token = re.escape(escape)
    if re.search(rf"{token}{{2,}}[ \t]*(?:\n|\Z)", instructions):
        raise ValueError("Dockerfile dependency checks cannot read a repeated escape at the end of a line")
    logical = re.sub(rf"{token}[ \t]*\n", "", instructions)
    if "<<" in logical:
        raise ValueError("Dockerfile dependency checks require instructions without here-documents or << tokens")
    declarations = re.findall(r"^[ \t]*FROM[ \t]+(.*)$", logical, re.I | re.M)
    if not declarations:
        raise ValueError("Dockerfile has no base image declaration")
    stages = {"scratch"}
    named_stages = set()
    for declaration in declarations:
        source = re.fullmatch(r"(?:--platform=\S+\s+)?(\S+)(?:\s+AS\s+([a-z][a-z0-9_.-]*))?",
                              declaration.strip(), re.I | re.ASCII)
        if not source:
            raise ValueError("unrecognized Dockerfile base image declaration")
        if source[1].lower() not in stages:
            images.append(source[1])
        if source[2]:
            stage_name = source[2].lower()
            stages.add(stage_name)
            named_stages.add(stage_name)
    stage_count = len(declarations)

    def _is_defined_stage(ref):
        if ref.lower() in named_stages:
            return True
        return bool(_STAGE_INDEX.fullmatch(ref)) and int(ref) < stage_count

    for line in logical.splitlines():
        match = re.match(r"^[ \t]*(COPY|RUN)[ \t]+(.*)$", line, re.I)
        if not match:
            continue
        verb, rest = match[1].upper(), match[2]
        for option in _leading_options(rest):
            opt_name, sep, opt_value = option.partition("=")
            opt_lower = opt_name.lower()
            if verb == "COPY" and opt_lower == "--from":
                ref = _unquote(opt_value.strip())
                if not sep or not ref:
                    raise ValueError("Dockerfile COPY --from requires an image or stage reference")
                if not _is_defined_stage(ref):
                    images.append(ref)
            elif verb == "RUN" and opt_lower == "--mount":
                if not sep:
                    raise ValueError("Dockerfile RUN --mount requires mount options")
                for ref in _mount_from_refs(opt_value):
                    if not _is_defined_stage(ref):
                        images.append(ref)
    return images


def check_locks(tree):
    tree = Path(tree)
    try:
        locked_packages(tree / CI_LOCK)
    except (OSError, ValueError) as exc:
        return "FAIL", f"{CI_LOCK}: {exc}"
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
    return "ok", "the CI lock requires wheel hashes and the base and test database images carry digests"
