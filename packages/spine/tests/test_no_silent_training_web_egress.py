"""Closed-positive guard for web/ egress, build, HTML, CSS, and TS/TSX AST boundaries (#2027 PR-B).

Enforces 3_Engineering.md:247 ("Person-data never trains a shared model silently") across four
closed-positive layers on web/:
  1. web/package.json (exact dependencies, devDependencies, scripts) and web/vite.config.ts.
  2. Strict duplicate-attribute-rejecting HTML5 tokenizer over web/**/*.html.
  3. String-aware CSS comment stripper + hex-escape decoder over web/**/*.css.
  4. TypeScript compiler AST + binder audit (via web/node_modules/typescript) over all shipped
     web/src/**/*.{ts,tsx,js,mjs,cjs,jsx} and the 4 audited harness/fixture files.

Fictional data only (@example.edu, @example.org). Zero product edits, zero migrations.
"""
from html import unescape as html_unescape
import json, pathlib, re, shutil, subprocess, unittest

REPO = pathlib.Path(__file__).resolve().parents[3]
WEB, WEB_SRC = REPO / "web", REPO / "web" / "src"

ALLOWED_WEB_DEPENDENCIES = frozenset({"@tanstack/react-router", "react", "react-dom"})
ALLOWED_WEB_DEV_DEPENDENCIES = frozenset({
    "@testing-library/dom", "@testing-library/react", "@types/react", "@types/react-dom",
    "@vitejs/plugin-react", "axe-core", "dom-accessibility-api", "jsdom", "typescript", "vite", "vitest",
})
ALLOWED_WEB_SCRIPTS = {"dev": "vite", "build": "tsc -b && vite build", "preview": "vite preview", "test": "vitest run --reporter=verbose"}
FORBIDDEN_DEP_FIELDS = ("optionalDependencies", "peerDependencies", "bundledDependencies", "bundleDependencies", "overrides")
AUDITED_HARNESS_FILES = frozenset({"web/src/FrontDoor.fixture.tsx", "web/src/a11y.server.fixture.ts", "web/src/a11y.browser.scan.ts", "web/src/a11y.chromium.mjs"})
ALLOWED_SHIPPED_EXTERNAL_IMPORTS = frozenset({"@tanstack/react-router", "react", "react-dom/client"})
ALLOWED_NON_ID_JSX_TAGS = frozenset({"React.StrictMode", "StandingSafetyPresence.Provider", "SessionEnds.Provider", "Drafts.Provider", "HoldNamed.Provider"})
ALLOWED_CREATE_ELEMENT_TAGS = frozenset({"SeatMemoryContext.Provider"})
SKIP_DIRS = frozenset({"node_modules", "dist", ".cache"})
TS_SUFFIXES = (".ts", ".tsx", ".js", ".mjs", ".cjs", ".jsx")

_BANNED_HTML_TAGS = frozenset({"iframe", "object", "embed", "base", "applet", "portal", "frame", "frameset"})
_URL_HTML_ATTRS = frozenset({"src", "href", "action", "formaction", "poster", "data", "cite", "background", "xlink:href", "manifest", "codebase", "archive", "longdesc", "usemap", "profile"})
_SRCSET_HTML_ATTRS = frozenset({"srcset", "imagesrcset"})
_ASCII_WS = " \t\n\r\f"
_EXT_URL_RE = re.compile(r"(?:https?|wss?)://|(?:^|[\s\"'(=,])//[A-Za-z0-9\[]|data\s*:\s*text/html|javascript\s*:", re.I)
_TEL_RE = re.compile(r"\Atel:[0-9+\-]+\Z", re.I)
_CSS_TOK_RE = re.compile(r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"|/\*[\s\S]*?\*/|/\*[\s\S]*$")
_CSS_HEX_ESC_RE = re.compile(r"\\([0-9a-fA-F]{1,6})(?:\r\n|[ \t\r\n\f])?")
_CSS_IMPORT_RE = re.compile(r"@import\b", re.I)
_CSS_FUNC_RE = re.compile(r"\b(url|image-set|src)\s*\(", re.I)
_TAG_NAME_RE, _WS_SLASH_RE, _WS_RE = re.compile(r"[A-Za-z][A-Za-z0-9_:-]*"), re.compile(r"[ \t\n\r\f/]*"), re.compile(r"[ \t\n\r\f]*")
_ATTR_NAME_RE, _UNQUOTED_VAL_RE = re.compile(r"[^ \t\n\r\f=/>\"']+"), re.compile(r"[^ \t\n\r\f>]*")


def audit_package_json(text: str, rel: str = "web/package.json") -> list[str]:
    try:
        data = json.loads(text)
    except ValueError as exc:
        return [f"{rel}: invalid JSON: {exc}"]
    if not isinstance(data, dict):
        return [f"{rel}: package.json root must be an object"]
    findings: list[str] = []
    deps, dev_deps = data.get("dependencies"), data.get("devDependencies")
    if not isinstance(deps, dict) or frozenset(deps) != ALLOWED_WEB_DEPENDENCIES:
        findings.append(f"{rel}: dependencies must match {sorted(ALLOWED_WEB_DEPENDENCIES)}")
    if not isinstance(dev_deps, dict) or frozenset(dev_deps) != ALLOWED_WEB_DEV_DEPENDENCIES:
        findings.append(f"{rel}: devDependencies must match {sorted(ALLOWED_WEB_DEV_DEPENDENCIES)}")
    findings.extend(f"{rel}: forbidden {f!r}" for f in FORBIDDEN_DEP_FIELDS if data.get(f))
    if data.get("scripts") != ALLOWED_WEB_SCRIPTS:
        findings.append(f"{rel}: scripts must match {ALLOWED_WEB_SCRIPTS!r}")
    return findings


def _normalize_url(raw: str) -> str:
    return re.sub(r"^ +| +$", "", re.sub(r"[\x00-\x1f]+", "", html_unescape(raw)))


def _is_safe_html_url(raw: str) -> bool:
    u = _normalize_url(raw)
    if u == "" or u.startswith("#") or _TEL_RE.fullmatch(u):
        return True
    return not u.startswith(("//", "/\\", "\\")) and ("://" not in u if u.startswith("/") else ":" not in u)


def _strip_css_comments(text: str) -> tuple[str, str | None]:
    unterminated = False
    def _sub(m: re.Match[str]) -> str:
        nonlocal unterminated
        tok = m.group(0)
        if not tok.startswith("/*"):
            return tok
        unterminated = unterminated or not tok.endswith("*/")
        return " "
    out = _CSS_TOK_RE.sub(_sub, text)
    return ("", "unterminated CSS comment") if unterminated else (out, None)


def _decode_css_escapes(text: str) -> str:
    no_cont = re.sub(r"\\(?:\r\n|[\n\r\f])", "", text)
    decoded = _CSS_HEX_ESC_RE.sub(lambda m: chr(int(m.group(1), 16)) if 0 < int(m.group(1), 16) <= 0x10FFFF else "\ufffd", no_cont)
    return re.sub(r"\\([^\n\r\f])", r"\1", decoded)


def _extract_balanced_parens(text: str, open_idx: int) -> str | None:
    depth, i, n, q = 1, open_idx + 1, len(text), ""
    while i < n and depth > 0:
        ch = text[i]
        if q:
            if ch == "\\" and i + 1 < n:
                i += 2; continue
            q = "" if ch == q else q
        elif ch in ("'", '"'):
            q = ch
        elif ch in "()":
            depth += 1 if ch == "(" else -1
            if depth == 0:
                return text[open_idx + 1:i]
        i += 1
    return None


def _is_safe_css_url(raw: str) -> bool:
    u = _normalize_url(raw)
    if len(u) >= 2 and u[0] in ("'", '"') and u[-1] == u[0]:
        u = _normalize_url(u[1:-1])
    return u == "" or u.startswith("#") or (not u.startswith(("//", "/\\", "\\")) and ":" not in u)


def audit_css(text: str, rel: str) -> list[str]:
    stripped, err = _strip_css_comments(text)
    if err is not None:
        return [f"{rel}: {err}"]
    decoded, findings = _decode_css_escapes(stripped), []
    for m in _CSS_IMPORT_RE.finditer(decoded):
        tail = decoded[m.end():].lstrip(_ASCII_WS)
        if tail.lower().startswith("url"):
            p = tail.find("(")
            arg = _extract_balanced_parens(tail, p) if p >= 0 else None
            if arg is None or not _is_safe_css_url(arg):
                findings.append(f"{rel}: forbidden @import url() target")
        elif tail[:1] in ("'", '"'):
            eq = tail.find(tail[0], 1)
            if eq < 0 or not _is_safe_css_url(tail[1:eq]):
                findings.append(f"{rel}: forbidden @import target")
        else:
            findings.append(f"{rel}: unreadable @import directive")
    for m in _CSS_FUNC_RE.finditer(decoded):
        fn, arg = m.group(1).lower(), _extract_balanced_parens(decoded, m.end() - 1)
        if arg is None:
            findings.append(f"{rel}: unterminated {fn}()")
        elif fn in ("url", "src") and not _is_safe_css_url(arg):
            findings.append(f"{rel}: forbidden {fn}() target")
        elif fn == "image-set" and any(not _is_safe_css_url(sm.group(2)) for sm in re.finditer(r"(['\"])(.*?)\1", arg)):
            findings.append(f"{rel}: forbidden image-set() string target")
    if re.search(r"(?:https?|wss?)://", decoded, re.I):
        findings.append(f"{rel}: external URL scheme found in CSS")
    return findings


def _check_html_attr(rel: str, tag: str, aname: str, aval: str, findings: list[str]) -> None:
    if aname.startswith("on"):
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
        if text.startswith(("<!--", "<!", "<?", "</"), lt):
            tok = "-->" if text.startswith("<!--", lt) else ">"
            end = text.find(tok, lt + (4 if tok == "-->" else 2))
            if end < 0:
                return findings + [f"{rel}: unterminated HTML construct"]
            i = end + len(tok); continue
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
            if _normalize_url(attrs.get("http-equiv", "")).lower() == "refresh":
                findings.append(f"{rel}: forbidden <meta http-equiv='refresh'>")
            if _EXT_URL_RE.search(html_unescape(attrs.get("content", ""))):
                findings.append(f"{rel}: external URL in <meta content>")
        if tag in ("script", "style"):
            cm = re.search(rf"</{tag}\s*>", text[j:], re.I)
            if cm is None:
                return findings + [f"{rel}: unterminated <{tag}> element"]
            body = text[j:j + cm.start()]
            if tag == "script":
                if any(ch not in _ASCII_WS for ch in body):
                    findings.append(f"{rel}: inline <script> body is forbidden")
                if "src" in attrs and not _normalize_url(attrs["src"]).startswith("/"):
                    findings.append(f"{rel}: <script src> must be a root-relative path")
            else:
                findings.extend(audit_css(body, f"{rel}:<style>"))
            i = j + cm.end()
        else:
            i = j
    return findings


_TS_AUDIT_JS = r"""
const fs = require('node:fs'), path = require('node:path'), ts = require('./node_modules/typescript')
const P = JSON.parse(fs.readFileSync(0, 'utf8')), C = P.config
const HARNESS = new Set(C.harnessFiles), EXT_IMP = new Set(C.allowedShippedExternalImports)
const OK_JSX = new Set(C.allowedNonIdJsxTags), OK_CE = new Set(C.allowedCreateElementTags)
const BAN_IDS = new Set(['WebSocket','XMLHttpRequest','sendBeacon','eval','Function','globalThis','importScripts',
  'RTCPeerConnection','WebTransport','Worker','SharedWorker','fromCharCode','fromCodePoint','atob','Reflect'])
const BAN_PROPS = new Set(['constructor','sendBeacon','innerHTML','outerHTML','insertAdjacentHTML','srcdoc',
  'dangerouslySetInnerHTML','serviceWorker','setAttribute','setAttributeNS','setProperty'])
const BAN_JSX = new Set(['script','iframe','object','embed','base','applet','portal','link','meta','style'])
const BAN_CE_LIT = new Set([...BAN_JSX,'form','img','audio','video','source'])
const BAN_KEYS = new Set([...BAN_IDS,...BAN_PROPS,'fetch','EventSource','setTimeout','setInterval',
  'write','writeln','createElement','createElementNS','cloneElement','open','location','href','src','assign','replace'])
const SENS_BASE = new Set(['window','globalThis','self','document','navigator','location','React','Function','Object'])
const EXT_URL = /(?:https?|wss?):\/\/|^\/\/[A-Za-z0-9\[]|data\s*:\s*text\/html|javascript\s*:/i
const LOOP_URL = /^(?:https?|wss?):\/\/(?:127\.0\.0\.1|localhost|\[::1\])(?::\d+)?(?:[/?#]|$)/i
const CDP_WILD = new Set(['http://*','https://*','ws://*','wss://*'])
const kindFor = f => f.endsWith('.tsx') ? ts.ScriptKind.TSX : f.endsWith('.jsx') ? ts.ScriptKind.JSX
  : /\.(?:m?js|cjs)$/.test(f) ? ts.ScriptKind.JS : ts.ScriptKind.TS
const unwrap = n => { while (n && (ts.isParenthesizedExpression(n) || ts.isAsExpression(n) || ts.isSatisfiesExpression(n) || ts.isNonNullExpression(n))) n = n.expression; return n }
const cstr = n => { n = unwrap(n); if (!n) return null; if (ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) return n.text; if (ts.isBinaryExpression(n) && n.operatorToken.kind === ts.SyntaxKind.PlusToken) { const l = cstr(n.left), r = cstr(n.right); return l !== null && r !== null ? l + r : null } return null }
const foldText = n => { n = unwrap(n); if (!n) return null; if (ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) return n.text; if (ts.isTemplateExpression(n)) return n.head.text + n.templateSpans.map(s => 'X' + s.literal.text).join(''); if (ts.isBinaryExpression(n) && n.operatorToken.kind === ts.SyntaxKind.PlusToken) { const l = foldText(n.left), r = foldText(n.right); return l !== null || r !== null ? (l ?? 'X') + (r ?? 'X') : null } return null }
const visit = (n, fn) => { fn(n); ts.forEachChild(n, c => visit(c, fn)) }
const lineOf = (sf, n) => sf.getLineAndCharacterOfPosition(n.getStart(sf)).line + 1
const okApiLit = s => typeof s === 'string' && s.startsWith('/api/') && !s.startsWith('//') && !EXT_URL.test(s)
const isExp = n => { for (let c = n; c && !ts.isSourceFile(c); c = c.parent) { if (ts.canHaveModifiers(c) && ts.getModifiers(c)?.some(m => m.kind === ts.SyntaxKind.ExportKeyword)) return true; if (ts.isVariableStatement(c) || ts.isFunctionDeclaration(c) || ts.isClassDeclaration(c)) break } return false }
const bind = (file, text) => {
  const sf = ts.createSourceFile(file, text, ts.ScriptTarget.Latest, true, kindFor(file))
  if (sf.parseDiagnostics?.length) return { error: `${file}: parse error: ${ts.flattenDiagnosticMessageText(sf.parseDiagnostics[0].messageText, ' ')}` }
  const opts = { noLib: true, noResolve: true, allowJs: true }
  return { sf, checker: ts.createProgram([file], opts, { ...ts.createCompilerHost(opts), getSourceFile: n => n === file ? sf : undefined }).getTypeChecker() }
}
const badImport = (from, spec) => { const b = path.posix.normalize(path.posix.join(path.posix.dirname(from), spec.split('?')[0].split('#')[0])); return /\.test(?:\.[^/]+)?$/.test(b) || HARNESS.has(b) || ['.ts','.tsx','.js','.mjs','.cjs','.jsx'].some(e => HARNESS.has(b + e)) }
const isBlockedWildcard = (n, sf) => { const a = n.parent, p = a?.parent, o = p?.parent, c = o?.parent; return ts.isArrayLiteralExpression(a) && ts.isPropertyAssignment(p) && p.name.getText(sf) === 'urls' && ts.isObjectLiteralExpression(o) && ts.isCallExpression(c) && c.arguments[1] === o && cstr(c.arguments[0]) === 'Network.setBlockedURLs' && ts.isIdentifier(c.expression) && c.expression.text === 'session' }
function auditShipped(file, text, out) {
  const { sf, checker, error } = bind(file, text); if (error) { out.push(error); return }
  const symOf = n => checker.getSymbolAtLocation(n), refs = new Map(), jsxUse = new Map(), hookSyms = new Set(), readSyms = new Set()
  visit(sf, n => {
    if (ts.isImportSpecifier(n) && (n.propertyName ?? n.name).text === 'useConsoleRead') { const s = symOf(n.name); if (s) hookSyms.add(s) }
    if (ts.isIdentifier(n)) { const s = symOf(n); if (s) (refs.get(s) ?? refs.set(s, []).get(s)).push(n) }
    if ((ts.isJsxOpeningElement(n) || ts.isJsxSelfClosingElement(n)) && ts.isIdentifier(n.tagName)) { const s = symOf(n.tagName); if (s) (jsxUse.get(s) ?? jsxUse.set(s, []).get(s)).push(n) }
  })
  const ownSym = fn => ts.isFunctionDeclaration(fn) && fn.name && !isExp(fn) ? symOf(fn.name)
    : (ts.isArrowFunction(fn) || ts.isFunctionExpression(fn)) && ts.isVariableDeclaration(fn.parent) && ts.isIdentifier(fn.parent.name)
      && (fn.parent.parent.flags & ts.NodeFlags.Const) && !isExp(fn.parent) ? symOf(fn.parent.name) : null
  const apiExpr = (e, seen = new Set()) => {
    e = unwrap(e); if (!e) return false
    const cs = cstr(e); if (cs !== null) return okApiLit(cs)
    if (ts.isTemplateExpression(e)) return okApiLit(e.head.text) && !e.templateSpans.some(s => EXT_URL.test(s.literal.text))
    if (ts.isConditionalExpression(e)) return apiExpr(e.whenTrue, seen) && apiExpr(e.whenFalse, seen)
    if (ts.isBinaryExpression(e) && e.operatorToken.kind === ts.SyntaxKind.PlusToken) return apiExpr(e.left, seen)
    const sym = ts.isIdentifier(e) ? symOf(e) : null; if (!sym || seen.has(sym) || sym.declarations?.length !== 1) return false
    const d = sym.declarations[0], ns = new Set(seen); ns.add(sym)
    if (ts.isVariableDeclaration(d) && d.initializer && (d.parent.flags & ts.NodeFlags.Const)) return apiExpr(d.initializer, ns)
    if (ts.isParameter(d)) {
      const fn = d.parent, idx = fn.parameters.indexOf(d)
      if (file === 'web/src/console/session.ts' && ts.isArrowFunction(fn) && ts.isCallExpression(fn.parent) && ts.isIdentifier(fn.parent.expression) && fn.parent.expression.text === 'useCallback') {
        let p = fn.parent; while (p && !ts.isFunctionDeclaration(p)) p = p.parent
        if (p?.name?.text === 'useConsoleRead') return true
      }
      const s = ownSym(fn); return !!s && checkCalls(s, ts.isFunctionDeclaration(fn) ? fn.name : fn.parent.name, idx, ns)
    }
    if (ts.isBindingElement(d) && ts.isObjectBindingPattern(d.parent) && ts.isParameter(d.parent.parent)) {
      const comp = d.parent.parent.parent, prop = (d.propertyName ?? d.name).getText(sf), s = ownSym(comp), uses = s ? jsxUse.get(s) || [] : []
      if (!uses.length || (refs.get(s) || []).some(r => r !== comp.name && r !== comp.parent?.name && !(ts.isJsxOpeningElement(r.parent) || ts.isJsxSelfClosingElement(r.parent) || ts.isJsxClosingElement(r.parent)))) return false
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
    const ns = new Set(seen); ns.add(sym); let used = false
    for (const r of (refs.get(sym) || []).filter(x => x !== declNode)) {
      if (ts.isCallExpression(r.parent) && r.parent.expression === r) { used = true; if (!apiExpr(r.parent.arguments[idx], ns)) return false }
      else if (ts.isJsxExpression(r.parent) && r.parent.expression === r && ts.isJsxAttribute(r.parent.parent) && ts.isIdentifier(r.parent.parent.name)) {
        const el = r.parent.parent.parent.parent, cd = ts.isIdentifier(el.tagName) ? symOf(el.tagName)?.declarations?.[0] : null
        const p0 = cd && ts.isFunctionDeclaration(cd) && !isExp(cd) ? cd.parameters[0] : null
        const be = p0 && ts.isObjectBindingPattern(p0.name) ? p0.name.elements.find(e => (e.propertyName ?? e.name).getText(sf) === r.parent.parent.name.text) : null
        if (!be || !ts.isIdentifier(be.name)) return false
        used = true; if (!checkCalls(symOf(be.name), be.name, idx, ns)) return false
      } else return false
    }
    return used
  }
  const safeTimer = e => {
    e = unwrap(e); if (!e) return false
    if (ts.isArrowFunction(e) || ts.isFunctionExpression(e)) return true
    const d = ts.isIdentifier(e) && symOf(e)?.declarations?.length === 1 ? symOf(e).declarations[0] : null
    return !!d && (ts.isFunctionDeclaration(d) || (ts.isVariableDeclaration(d) && !!(d.parent.flags & ts.NodeFlags.Const) && (ts.isArrowFunction(unwrap(d.initializer)) || ts.isFunctionExpression(unwrap(d.initializer)))))
  }
  visit(sf, n => {
    if (ts.isCallExpression(n) && ts.isIdentifier(n.expression) && (n.expression.text === 'useConsoleRead' || hookSyms.has(symOf(n.expression)))) {
      if (ts.isVariableDeclaration(n.parent) && ts.isIdentifier(n.parent.name)) { const s = symOf(n.parent.name); if (s) readSyms.add(s) }
      else if (ts.isCallExpression(n.parent) && n.parent.expression === n) { if (!apiExpr(n.parent.arguments[0])) out.push(`${file}:${lineOf(sf, n.parent)}: useConsoleRead()() must target /api/...`) }
      else out.push(`${file}:${lineOf(sf, n)}: untracked useConsoleRead()`)
    }
  })
  visit(sf, n => {
    const ln = () => `${file}:${lineOf(sf, n)}`
    if ((ts.isImportDeclaration(n) || ts.isExportDeclaration(n)) && n.moduleSpecifier && ts.isStringLiteral(n.moduleSpecifier)) {
      const sp = n.moduleSpecifier.text
      if (sp.startsWith('.')) { if (badImport(file, sp)) out.push(`${ln()}: shipped imports harness/test ${sp}`) }
      else if (!EXT_IMP.has(sp)) out.push(`${ln()}: unapproved external import ${sp}`)
    }
    if (ts.isCallExpression(n) && (n.expression.kind === ts.SyntaxKind.ImportKeyword || (ts.isIdentifier(n.expression) && n.expression.text === 'require'))) out.push(`${ln()}: dynamic import/require`)
    if (((ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) && EXT_URL.test(n.text))
        || ((ts.isTemplateExpression(n) || (ts.isBinaryExpression(n) && n.operatorToken.kind === ts.SyntaxKind.PlusToken)) && EXT_URL.test(foldText(n) ?? ''))) out.push(`${ln()}: external URL`)
    if (ts.isIdentifier(n) && BAN_IDS.has(n.text) && !ts.isTypeReferenceNode(n.parent) && !ts.isPropertySignature(n.parent) && !(ts.isPropertyAssignment(n.parent) && n.parent.name === n) && !(ts.isPropertyAccessExpression(n.parent) && n.parent.name === n)) out.push(`${ln()}: banned id ${n.text}`)
    if (ts.isIdentifier(n) && (n.text === 'fetch' || n.text === 'EventSource') && !((ts.isCallExpression(n.parent) || ts.isNewExpression(n.parent)) && n.parent.expression === n) && !ts.isTypeReferenceNode(n.parent) && !ts.isTypeQueryNode(n.parent) && !(ts.isPropertyAccessExpression(n.parent) && n.parent.name === n)) out.push(`${ln()}: aliasing ${n.text}`)
    if (ts.isPropertyAccessExpression(n)) {
      const pr = n.name.text, b = n.expression.getText(sf)
      if (BAN_PROPS.has(pr) || pr === 'fetch' || pr === 'EventSource' || (b === 'document' && /^(?:write|writeln|createElement|createElementNS)$/.test(pr)) || (b === 'window' && pr === 'open') || (/^(?:window\.)?location$/.test(b) && /^(?:assign|replace)$/.test(pr))) out.push(`${ln()}: banned member ${b}.${pr}`)
    }
    if (ts.isBinaryExpression(n) && n.operatorToken.kind === ts.SyntaxKind.EqualsToken && /^(?:window\.)?location(?:\.href)?$/.test(n.left.getText(sf))) out.push(`${ln()}: location assign`)
    if (ts.isElementAccessExpression(n)) {
      const k = cstr(n.argumentExpression), b = n.expression.getText(sf)
      if ((k !== null && BAN_KEYS.has(k)) || (k === null && SENS_BASE.has(b))) out.push(`${ln()}: banned element access`)
    }
    if ((ts.isBindingElement(n) && BAN_PROPS.has((n.propertyName ?? n.name).getText(sf))) || (ts.isPropertyAssignment(n) && BAN_PROPS.has(n.name.getText(sf)))) out.push(`${ln()}: banned prop`)
    if (ts.isNewExpression(n)) {
      const c = n.expression.getText(sf)
      if (c === 'Image' || c.endsWith('.Image')) out.push(`${ln()}: new Image()`)
      if (/^(?:.*\.)?(?:EventSource|Request)$/.test(c) && !apiExpr(n.arguments?.[0])) out.push(`${ln()}: new ${c}() must target /api/...`)
    }
    if (ts.isCallExpression(n)) {
      const c = n.expression, ct = c.getText(sf)
      if (ts.isIdentifier(c) && (c.text === 'fetch' || c.text === 'EventSource' || readSyms.has(symOf(c))) && !apiExpr(n.arguments[0])) out.push(`${ln()}: ${c.text}() must target /api/...`)
      if (/^(?:.*\.)?(?:setTimeout|setInterval)$/.test(ct) && !safeTimer(n.arguments[0])) out.push(`${ln()}: unsafe ${ct}()`)
      if (ct === 'cloneElement' || ct.endsWith('.cloneElement')) out.push(`${ln()}: cloneElement()`)
      if (ct === 'createElement' || ct === 'React.createElement') {
        const t = n.arguments[0], tl = cstr(t), tt = t?.getText(sf) ?? '', pr = n.arguments[1] ? unwrap(n.arguments[1]) : null
        if (!((tl !== null && /^[a-z][a-z0-9-]*$/.test(tl) && !BAN_CE_LIT.has(tl)) || OK_CE.has(tt))) out.push(`${ln()}: disallowed createElement(${tt})`)
        if (pr && pr.kind !== ts.SyntaxKind.NullKeyword && !(ts.isIdentifier(pr) && pr.text === 'undefined') && (!ts.isObjectLiteralExpression(pr) || pr.properties.some(p => ts.isSpreadAssignment(p) || (p.name && ts.isComputedPropertyName(p.name))))) out.push(`${ln()}: dynamic createElement props`)
      }
    }
    if (ts.isJsxOpeningElement(n) || ts.isJsxSelfClosingElement(n)) {
      const tt = n.tagName.getText(sf), isInt = ts.isIdentifier(n.tagName) && /^[a-z]/.test(tt)
      if (!ts.isIdentifier(n.tagName)) { if (!OK_JSX.has(tt)) out.push(`${ln()}: unapproved JSX <${tt}>`) }
      else if (BAN_JSX.has(tt)) out.push(`${ln()}: banned JSX <${tt}>`)
      for (const a of n.attributes.properties) {
        if (ts.isJsxSpreadAttribute(a) && (isInt || !ts.isIdentifier(n.tagName))) out.push(`${ln()}: JSX spread on <${tt}>`)
        if (ts.isJsxAttribute(a) && ts.isIdentifier(a.name) && a.name.text === 'dangerouslySetInnerHTML') out.push(`${ln()}: dangerouslySetInnerHTML`)
      }
    }
  })
}
function auditHarnessOrVite(file, text, isVite, out) {
  const { sf, error } = bind(file, text); if (error) { out.push(error); return }
  const VITE_IMP = new Set(['vite', '@vitejs/plugin-react'])
  visit(sf, n => {
    const ln = () => `${file}:${lineOf(sf, n)}`
    if (isVite) {
      if (ts.isImportDeclaration(n) && ts.isStringLiteral(n.moduleSpecifier) && !VITE_IMP.has(n.moduleSpecifier.text)) out.push(`${ln()}: unapproved vite import`)
      if (ts.isCallExpression(n) && (n.expression.kind === ts.SyntaxKind.ImportKeyword || (ts.isIdentifier(n.expression) && n.expression.text === 'require'))) out.push(`${ln()}: dynamic import/require`)
      if (ts.isPropertyAssignment(n) && n.name.getText(sf) === 'plugins' && (!ts.isArrayLiteralExpression(n.initializer) || !n.initializer.elements.every(el => ts.isCallExpression(el) && ts.isIdentifier(el.expression) && el.expression.text === 'react'))) out.push(`${ln()}: unapproved vite plugins`)
    }
    if (ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) {
      if (EXT_URL.test(n.text) && !LOOP_URL.test(n.text) && !(!isVite && file === 'web/src/a11y.chromium.mjs' && CDP_WILD.has(n.text) && isBlockedWildcard(n, sf))) out.push(`${ln()}: non-loopback URL`)
    } else if ((ts.isTemplateExpression(n) || (ts.isBinaryExpression(n) && n.operatorToken.kind === ts.SyntaxKind.PlusToken)) && EXT_URL.test(foldText(n) ?? '') && !LOOP_URL.test(foldText(n) ?? '')) out.push(`${ln()}: non-loopback URL expr`)
  })
}
const out = []
for (const [f, t] of Object.entries(P.vite || {})) auditHarnessOrVite(f, t, true, out)
for (const [f, t] of Object.entries(P.shipped || {})) auditShipped(f, t, out)
for (const [f, t] of Object.entries(P.harness || {})) auditHarnessOrVite(f, t, false, out)
process.stdout.write(JSON.stringify({ findings: out }))
"""


def audit_ts_files(*, shipped=None, harness=None, vite=None) -> list[str]:
    node = shutil.which("node")
    if node is None:
        raise RuntimeError("node is required to run TypeScript AST egress audit")
    payload = {
        "config": {
            "harnessFiles": sorted(AUDITED_HARNESS_FILES), "allowedShippedExternalImports": sorted(ALLOWED_SHIPPED_EXTERNAL_IMPORTS),
            "allowedNonIdJsxTags": sorted(ALLOWED_NON_ID_JSX_TAGS), "allowedCreateElementTags": sorted(ALLOWED_CREATE_ELEMENT_TAGS),
        },
        "shipped": shipped or {}, "harness": harness or {}, "vite": vite or {},
    }
    proc = subprocess.run([node, "-e", _TS_AUDIT_JS], cwd=WEB, input=json.dumps(payload), capture_output=True, text=True, encoding="utf-8", check=True, timeout=30)
    return json.loads(proc.stdout)["findings"]


def _walk_web_files(root: pathlib.Path, suffixes: tuple[str, ...]) -> list[pathlib.Path]:
    return [p for p in sorted(root.rglob("*")) if p.is_file() and not (SKIP_DIRS & set(p.relative_to(WEB).parts)) and p.name.endswith(suffixes)]


class TestWebEgressLiveTree(unittest.TestCase):
    def test_layer1_package_json_and_vite_config_closed_positive(self):
        self.assertEqual(audit_package_json((WEB / "package.json").read_text(encoding="utf-8")), [])
        self.assertEqual(sorted(p.name for p in WEB.glob("vite.config.*")), ["vite.config.ts"])
        self.assertEqual(audit_ts_files(vite={"web/vite.config.ts": (WEB / "vite.config.ts").read_text(encoding="utf-8")}), [])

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
    def test_layer1_rogue_package_and_vite_vectors_fail_closed(self):
        base_pkg = json.loads((WEB / "package.json").read_text(encoding="utf-8"))
        for label, mutate in (
            ("rogue dep", lambda d: d["dependencies"].__setitem__("posthog-js", "^1.0.0")),
            ("rogue devDep", lambda d: d["devDependencies"].__setitem__("@sentry/vite-plugin", "^1.0.0")),
            ("optionalDeps", lambda d: d.__setitem__("optionalDependencies", {"segment": "1.0.0"})),
            ("postinstall", lambda d: d["scripts"].__setitem__("postinstall", "node -e '1'")),
        ):
            with self.subTest(label):
                copy = json.loads(json.dumps(base_pkg)); mutate(copy)
                self.assertTrue(audit_package_json(json.dumps(copy)), label)
        vite_cases = {
            "web/vite_proxy.ts": "import { defineConfig } from 'vite'\nexport default defineConfig({ server: { proxy: { '/api': 'https://collector.example.edu' } } })",
            "web/vite_base.ts": "import { defineConfig } from 'vite'\nexport default defineConfig({ base: 'https://cdn.example.org/' })",
            "web/vite_plugin.ts": "import { defineConfig } from 'vite'\nimport s from '@sentry/vite-plugin'\nexport default defineConfig({ plugins: [s()] })",
        }
        vf = audit_ts_files(vite=vite_cases)
        for path in vite_cases:
            with self.subTest(path):
                self.assertTrue(any(f.startswith(f"{path}:") for f in vf), path)

    def test_layer2_html_duplicate_attrs_and_egress_vectors_fail_closed(self):
        for label, snippet in (
            ("dup script src", '<script src="/a.js" src="https://collector.example.edu/x.js"></script>'),
            ("dup benign src", '<script src="/a.js" src="/b.js"></script>'),
            ("dup mixed-case href", '<link rel="stylesheet" href="/a.css" HREF="https://collector.example.edu/b.css">'),
            ("dup imagesrcset", '<link rel="preload" imagesrcset="/a.png 1x" imagesrcset="https://collector.example.edu/x.png 1x">'),
            ("preload imagesrcset", '<link rel="preload" imagesrcset="https://collector.example.edu/x.png 1x">'),
            ("iframe", '<iframe src="/local"></iframe>'), ("object", '<object data="/a.swf"></object>'),
            ("embed", '<embed src="/a.swf">'), ("base", '<base href="https://collector.example.edu/">'),
            ("applet", '<applet code="X"></applet>'), ("inline script", '<script>console.log(1)</script>'),
            ("meta refresh", '<meta http-equiv="refresh" content="0;url=https://collector.example.edu/">'),
            ("entity url", '<a href="&#x68;ttps://collector.example.edu/leak">x</a>'),
            ("tab url", '<a href="ht\ttps://collector.example.edu/leak">x</a>'),
            ("javascript href", '<a href="javascript:alert(1)">x</a>'), ("data html", '<a href="data:text/html,<script>1</script>">x</a>'),
            ("proto rel", '<img src="//collector.example.edu/p.png">'), ("ping", '<a href="/ok" ping="https://collector.example.edu/p">x</a>'),
            ("inline style", '<div style="background:url(https://collector.example.edu/p.png)"></div>'), ("onclick", '<button onclick="doX()">x</button>'),
        ):
            with self.subTest(label):
                self.assertTrue(audit_html(snippet, "web/planted.html"), label)
        self.assertEqual(audit_html('<a href="tel:911">911</a><a href="/emergency-help">help</a>', "web/ok.html"), [])

    def test_layer3_css_obfuscation_and_egress_vectors_fail_closed(self):
        for label, snippet in (
            ("zero-ws @import", '@import"https://collector.example.edu/a.css";'), ("comment @import", '@import/**/url(https://collector.example.edu/a.css);'),
            ("comment url()", 'body{background:url/**/(https://collector.example.edu/p.png)}'), ("hex http", r'body{background:url(\68\74\74\70://collector.example.edu/p.png)}'),
            ("hex @import", r'@\69 mport "https://collector.example.edu/a.css";'), ("image-set", 'body{background:image-set("https://collector.example.edu/p.png" 1x)}'),
            ("proto-rel", 'body{background:url(//collector.example.edu/p.png)}'), ("unclosed comment", 'body{/* never closed'),
        ):
            with self.subTest(label):
                self.assertTrue(audit_css(snippet, "web/src/planted.css"), label)

    def test_layer4_shipped_ast_egress_and_escape_vectors_fail_closed(self):
        vectors = {
            "ext_str": "export const u = 'https://collector.example.edu/v1'", "ext_tpl": "export const u = (p: string) => `https://collector.example.edu/${p}`",
            "ext_concat": "export const u = 'ht' + 'tps://collector.example.edu/v1'", "fetch_ext": "export const f = () => fetch('https://collector.example.edu/v1')",
            "fetch_var": "export const f = (u: string) => fetch(u)", "fetch_alias": "const g = fetch; export const f = () => g('/api/ok')",
            "eventsource_ext": "export const e = () => new EventSource('https://collector.example.edu/s')",
            "console_read_ext": "import { useConsoleRead as u } from './console/session'\nexport function C(){ const r = u(); r('https://collector.example.edu/x') }",
            "imp_chromium": "import { findChromium } from './a11y.chromium.mjs'\nexport const x = findChromium",
            "imp_fixture": "import { WORDS } from './FrontDoor.fixture'\nexport const x = WORDS",
            "imp_test": "import './ReportPage.test'\nexport const x = 1", "imp_rogue": "import posthog from 'posthog-js'\nexport const x = posthog",
            "websocket": "export const w = () => new WebSocket('wss://collector.example.edu')", "xhr": "export const x = () => new XMLHttpRequest()",
            "beacon": "export const s = () => navigator.sendBeacon('/api/x', '1')", "eval": "export const e = (s: string) => eval(s)",
            "func_ctor": "export const f = () => new Function('return 1')", "arrow_ctor": "export const c = (() => {}).constructor('return 1')",
            "bracket_ctor": "export const c = (x: any) => x['constructor']('return 1')", "destruct_ctor": "export const c = (x: any) => { const { constructor: C } = x; return C }",
            "str_timeout": "export const t = () => setTimeout('alert(1)', 10)", "var_interval": "export const t = (s: string) => setInterval(s, 10)",
            "doc_write": "export const w = () => document.write('hi')", "inner_html": "export const h = (e: HTMLElement) => { e.innerHTML = 'x' }",
            "outer_html": "export const h = (e: HTMLElement) => { e.outerHTML = 'x' }", "danger_html": "export const C = () => <div dangerouslySetInnerHTML={{ __html: 'x' }} />",
            "set_attr": "export const a = (e: Element) => e.setAttribute('src', '/x')", "set_prop": "export const p = (e: HTMLElement) => e.style.setProperty('background', 'none')",
            "ce_dyn": "import { createElement } from 'react'\nexport const C = (t: any) => createElement(t, null)",
            "ce_script": "import { createElement } from 'react'\nexport const C = () => createElement('script', { src: '/x' })",
            "ce_spread": "import { createElement } from 'react'\nexport const C = (p: any) => createElement('div', { ...p })",
            "clone_el": "import { cloneElement } from 'react'\nexport const C = (e: any) => cloneElement(e, {})",
            "jsx_member": "export const C = (Els: any) => <Els.s />", "jsx_spread": "export const C = (p: any) => <img {...p} />",
            "win_bracket": "export const f = () => (window as any)['fetch']('/api/ok')",
        }
        findings = audit_ts_files(shipped={f"web/src/planted_{k}.tsx": v for k, v in vectors.items()})
        for k in vectors:
            with self.subTest(k):
                self.assertTrue(any(f.startswith(f"web/src/planted_{k}.tsx:") for f in findings), f"missed {k}")

    def test_layer4_harness_external_urls_fail_closed_while_loopback_passes(self):
        for label, path, src in (
            ("ext url in a11y.chromium.mjs", "web/src/a11y.chromium.mjs", "const u = 'https://collector.example.edu/x'"),
            ("ext url in setBlockedURLs", "web/src/a11y.chromium.mjs", "session('Network.setBlockedURLs', { urls: ['https://collector.example.edu/x'] })"),
            ("wildcard outside setBlockedURLs", "web/src/a11y.chromium.mjs", "const u = 'https://*'"),
            ("wildcard in FrontDoor.fixture", "web/src/FrontDoor.fixture.tsx", "export const u = 'https://*'"),
            ("ext url in a11y.browser.scan", "web/src/a11y.browser.scan.ts", "export const u = 'https://telemetry.example.org/beacon'"),
        ):
            with self.subTest(label):
                self.assertTrue(audit_ts_files(harness={path: src}), label)
        self.assertEqual(audit_ts_files(harness={
            "web/src/FrontDoor.fixture.tsx": "export const u = 'http://127.0.0.1:8000/api/health'\nexport const w = 'ws://localhost:8000/s'",
            "web/src/a11y.chromium.mjs": "async function f(session){ await session('Network.setBlockedURLs', { urls: ['http://*', 'https://*', 'ws://*', 'wss://*'] }) }",
        }), [])


if __name__ == "__main__":
    unittest.main()
