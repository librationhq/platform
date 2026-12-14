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
_HWS = " \t\v\f"
_HWS_CLASS = r"[ \t\v\f]"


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
    """Unwrap one layer of outer double quotes only when the opening quote spans the entire value."""
    if len(value) >= 2 and value[0] == '"' and value[-1] == '"' and '"' not in value[1:-1]:
        return value[1:-1]
    return value


def _leading_options(rest):
    """Parse leading `--flag` / `--flag=value` tokens before the first non-option argument.

    Matches BuildKit's horizontal whitespace (`[ \\t\\v\\f]`) and never treats `'` as a quote delimiter.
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


def _mount_from_refs(spec):
    """Extract any `from=<ref>` values from a Dockerfile `RUN --mount=<spec>` option."""
    raw = spec.strip(_HWS)
    if not raw:
        raise ValueError("Dockerfile RUN --mount requires mount options")
    try:
        fields = next(csv.reader([raw], strict=True))
        if len(fields) == 1 and "," in fields[0] and raw.startswith('"') and raw.endswith('"'):
            fields = next(csv.reader([fields[0]], strict=True))
    except csv.Error as exc:
        raise ValueError(f"Dockerfile RUN --mount options could not be parsed: {exc}") from None
    if not fields or not any(field.strip(_HWS) for field in fields):
        raise ValueError("Dockerfile RUN --mount requires mount options")
    refs = []
    for field in fields:
        key, sep, value = field.partition("=")
        if _unquote(key.strip(_HWS)).lower() == "from":
            ref = _unquote(value.strip(_HWS))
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
    if any(ch.isspace() and not ch.isascii() for ch in text):
        raise ValueError("Dockerfile dependency checks require ASCII whitespace")
    lines = text.split("\n")
    escape = "\\"
    images = []
    seen_directives = set()
    ambiguous_prefix = False
    for line in lines:
        directive = re.fullmatch(r"(\s*)#(\s*)([A-Za-z][A-Za-z0-9]*)(\s*)=(\s*)(.*)", line)
        if not directive:
            break
        if directive[1]:
            raise ValueError("Dockerfile parser directive cannot have leading whitespace")
        raw_val = directive[6]
        value = raw_val.rstrip()
        trailing_ws = raw_val[len(value):]
        ws = directive[2] + directive[4] + directive[5] + trailing_ws
        if any(ch not in " \t\f" for ch in ws):
            raise ValueError("Dockerfile parser directive whitespace must be space, tab, or form feed")
        kind = directive[3].lower()
        if kind in ("syntax", "escape", "check"):
            if ambiguous_prefix:
                raise ValueError(f"Dockerfile #{kind} directive cannot follow an unknown or empty parser directive")
            if kind in seen_directives:
                raise ValueError(f"Dockerfile repeats the #{kind} parser directive")
            seen_directives.add(kind)
            if kind == "escape":
                if not line.isascii() or value not in ("\\", "`"):
                    raise ValueError("Dockerfile escape directive must be \\ or `")
                escape = value
            elif kind == "syntax":
                if not value:
                    raise ValueError("Dockerfile syntax directive needs a pinned image reference")
                images.append(value)
            elif not value:
                raise ValueError("Dockerfile check directive requires a value")
        else:
            ambiguous_prefix = True
            seen_directives.add(kind)
    # Docker drops full-line comments and blank continuations, then joins without an added space.
    inst_lines = [line for line in lines if line.strip(_HWS) and not line.lstrip(_HWS).startswith("#")]
    logical_parts = []
    last_idx = len(inst_lines) - 1
    for idx, inst_line in enumerate(inst_lines):
        trimmed = inst_line.rstrip(_HWS)
        if trimmed.endswith(escape * 2):
            raise ValueError("Dockerfile dependency checks cannot read a repeated escape at the end of a line")
        if trimmed.endswith(escape) and any(ch in "\v\f" for ch in inst_line[len(trimmed):]):
            raise ValueError("Dockerfile dependency checks cannot read vertical whitespace after a line-continuation escape")
        if idx < last_idx and trimmed.endswith(escape):
            logical_parts.append(trimmed[:-1])
        else:
            logical_parts.append(inst_line + ("\n" if idx < last_idx else ""))
    logical = "".join(logical_parts)
    if "<<" in logical:
        raise ValueError("Dockerfile dependency checks require instructions without here-documents or << tokens")
    logical_lines = logical.split("\n")
    declarations = []
    for line in logical_lines:
        from_match = re.fullmatch(rf"{_HWS_CLASS}*FROM{_HWS_CLASS}+(.*)", line, re.I | re.ASCII)
        if from_match:
            declarations.append(from_match[1])
    if not declarations:
        raise ValueError("Dockerfile has no base image declaration")
    stages = {"scratch"}
    named_stages = set()
    for declaration in declarations:
        source = re.fullmatch(
            rf"(?:--platform=[^{_HWS}]+{_HWS_CLASS}+)?([^{_HWS}]+)(?:{_HWS_CLASS}+AS{_HWS_CLASS}+([a-z][a-z0-9_.-]*))?",
            declaration.strip(_HWS),
            re.I | re.ASCII,
        )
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

    for line in logical_lines:
        match = re.fullmatch(
            rf"{_HWS_CLASS}*((?:ONBUILD{_HWS_CLASS}+)+)?(COPY|RUN){_HWS_CLASS}+(.*)",
            line,
            re.I | re.ASCII,
        )
        if not match:
            continue
        is_onbuild, verb, rest = bool(match[1]), match[2].upper(), match[3]
        for option in _leading_options(rest):
            opt_name, sep, opt_value = option.partition("=")
            opt_lower = opt_name.lower()
            if verb == "COPY" and opt_lower == "--from":
                ref = _unquote(opt_value.strip(_HWS))
                if not sep or not ref:
                    raise ValueError("Dockerfile COPY --from requires an image or stage reference")
                if is_onbuild or not _is_defined_stage(ref):
                    images.append(ref)
            elif verb == "RUN" and opt_lower == "--mount":
                if not sep:
                    raise ValueError("Dockerfile RUN --mount requires mount options")
                for ref in _mount_from_refs(opt_value):
                    if is_onbuild or not _is_defined_stage(ref):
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
