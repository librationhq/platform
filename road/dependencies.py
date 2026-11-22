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
        pins[name] = (pin[2], {word.removeprefix("--hash=sha256:") for word in words[1:]})
    if options != OPTIONS or not pins:
        raise ValueError(f"{path.name} needs pinned wheels and hash-required installation")
    return pins


def locked_packages(path):
    return {name: version for name, (version, _) in locked_wheels(path).items()}


def check_locks(tree):
    tree = Path(tree)
    for name in LOCKS:
        try:
            locked_packages(tree / name)
        except (OSError, ValueError) as exc:
            return "FAIL", f"{name}: {exc}"
    dockerfile = (tree / "Dockerfile").read_text(encoding="utf-8")
    images = re.findall(r"^[ \t]*FROM[ \t]+(?:--platform=\S+[ \t]+)?(\S+)", dockerfile, re.I | re.M)
    if not images or any(image.lower() != "scratch" and not IMAGE.fullmatch(image) for image in images):
        return "FAIL", "Dockerfile base images need a SHA-256 digest"
    try:
        database = suite.image(tree)
    except (OSError, SyntaxError, SystemExit):
        return "FAIL", "the test database image must be a static image reference with a SHA-256 digest"
    if not IMAGE.fullmatch(database):
        return "FAIL", "the test database image needs a SHA-256 digest"
    return "ok", "both Python locks require wheel hashes and the base and test database images carry digests"
