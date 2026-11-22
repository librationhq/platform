"""Check Python wheel hashes, Dockerfile base images and the test database image."""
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
IMAGE = re.compile(r"[^@\s]+@sha256:[0-9a-f]{64}")


def locked_packages(path):
    options = set()
    pins = {}
    text = path.read_text(encoding="utf-8").replace("\\\n", " ")
    for number, line in enumerate(text.splitlines(), 1):
        words = line.split()
        if not words or words[0].startswith("#"):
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


def check_locks(tree):
    tree = Path(tree)
    try:
        locked_packages(tree / CI_LOCK)
    except (OSError, ValueError) as exc:
        return "FAIL", f"{CI_LOCK}: {exc}"
    dockerfile = (tree / "Dockerfile").read_text(encoding="utf-8")
    declarations = re.findall(r"^[ \t]*FROM[ \t]+(.*)$", dockerfile, re.I | re.M)
    if not declarations:
        return "FAIL", "Dockerfile has no base image declaration"
    stages = {"scratch"}
    for declaration in declarations:
        source = re.fullmatch(r"(?:--platform=\S+\s+)?(\S+)(?:\s+AS\s+([a-z][a-z0-9_.-]*))?",
                              declaration.strip(), re.I | re.ASCII)
        if not source or (source[1].lower() not in stages and not IMAGE.fullmatch(source[1])):
            return "FAIL", "Dockerfile external base images need a SHA-256 digest"
        if source[2]:
            stages.add(source[2].lower())
    try:
        database = suite.image(tree)
    except (OSError, SyntaxError, SystemExit):
        return "FAIL", "the test database image must be a static image reference with a SHA-256 digest"
    if not IMAGE.fullmatch(database):
        return "FAIL", "the test database image needs a SHA-256 digest"
    return "ok", "the CI lock requires wheel hashes and the base and test database images carry digests"
