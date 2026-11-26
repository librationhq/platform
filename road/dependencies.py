"""Check Python wheel hashes, Dockerfile base images and the test database image."""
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
IMAGE = re.compile(r"[^@\s]+@sha256:[0-9a-f]{64}")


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


def external_images(dockerfile):
    """External sources in the repository's FROM declarations, excluding earlier stage names."""
    # Accept Docker's LF and CRLF physical lines and first-line BOM.
    text = dockerfile.removeprefix("\ufeff").replace("\r\n", "\n")
    if "\r" in text:
        raise ValueError("Dockerfile dependency checks require LF or CRLF line endings")
    lines = text.split("\n")
    if any(line.lstrip() != line.lstrip(" \t") for line in lines):
        raise ValueError("Dockerfile dependency checks require spaces or tabs for indentation")
    escape = "\\"
    directives = set()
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
    # Docker drops full-line comments and blank continuations, then joins without an added space.
    instructions = "\n".join(line for line in lines if line.strip() and not line.lstrip().startswith("#"))
    token = re.escape(escape)
    if re.search(rf"{token}{{2,}}[ \t]*(?:\n|\Z)", instructions):
        raise ValueError("Dockerfile dependency checks cannot read a repeated escape at the end of a line")
    logical = re.sub(rf"{token}[ \t]*\n", "", instructions)
    if "<<" in logical:
        raise ValueError("Dockerfile dependency checks require instructions without here-documents or << tokens")
    stages = {"scratch"}
    images = []
    declared = False
    for line in logical.split("\n"):
        words = line.split(None, 1)
        if not words or words[0].lower() != "from":
            continue
        declared = True
        source = re.fullmatch(r"[ \t]*FROM[ \t]+(?:--platform=\S+[ \t]+)?(\S+)"
                              r"(?:[ \t]+AS[ \t]+((?a:[a-z][a-z0-9_.-]*)))?[ \t]*",
                              line, re.I)
        if not source:
            raise ValueError("unrecognized Dockerfile base image declaration")
        if source[1].lower() not in stages:
            images.append(source[1])
        if source[2]:
            stages.add(source[2].lower())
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
