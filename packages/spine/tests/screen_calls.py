"""Strict positive-subset TypeScript AST verifier for step 0s (`screen_calls`).

Parses `web/src/` screens with TypeScript's real compiler AST and type checker
(`web/node_modules/typescript` via `node`) and enforces a compact positive
`SyntaxKind` + semantic allowlist matching the clean React/TS subset our live
screens use. Anything outside that positive subset fails closed with
`UnverifiableScreenError` (`UNVERIFIABLE`), failing step 0s immediately.
"""
import json
import os
import pathlib
import shutil
import subprocess

REPO = pathlib.Path(__file__).resolve().parents[3]
TIMEOUT = 120


class UnverifiableScreenError(ValueError):
    """Raised when a screen steps outside the verifiable positive TS/JSX subset."""


def _toolchain(node_modules):
    node = shutil.which("node")
    typescript = pathlib.Path(node_modules) / "typescript"
    if node is None:
        raise RuntimeError("no `node` on PATH: screen_calls requires Node + TypeScript")
    if not (typescript / "package.json").is_file():
        raise RuntimeError(f"no TypeScript under {typescript.name}: run `npm ci` in web/")
    return node, typescript


def screen_calls_many(files, *, node_modules=None):
    """Verify and extract `[(method, path_template)]` for `{path: source}`."""
    if not files:
        return {}
    nm = pathlib.Path(os.path.abspath(node_modules or REPO / "web" / "node_modules"))
    node, typescript = _toolchain(nm)
    payload = json.dumps({
        "typescript": os.fspath(typescript),
        "files": [{"path": p, "source": s} for p, s in files.items()],
    })
    run = subprocess.run(
        [node, "-e", _VERIFIER], input=payload, capture_output=True, text=True, timeout=TIMEOUT,
    )
    if run.returncode != 0:
        raise RuntimeError(f"screen_calls AST verifier failed: {run.stderr[-800:]}")
    out = json.loads(run.stdout)
    issues = [f"{e['path']}:{m}" for e in out["files"] for m in e["unverifiable"]]
    if issues:
        raise UnverifiableScreenError("UNVERIFIABLE: " + "; ".join(issues[:12]))
    return {e["path"]: [(m, t) for m, t in e["calls"]] for e in out["files"]}


def screen_calls(text, *, path="screen.tsx", node_modules=None):
    """Verify one screen source and return its `[(method, path_template)]` calls."""
    return screen_calls_many({path: text}, node_modules=node_modules)[path]


_VERIFIER = r"""
const input = JSON.parse(require('fs').readFileSync(0, 'utf8'))
const ts = require(input.typescript), K = ts.SyntaxKind, S = (s) => new Set(s.trim().split(/\s+/))

const BIN_OPS = new Set([
  K.EqualsEqualsEqualsToken, K.ExclamationEqualsEqualsToken, K.GreaterThanToken, K.GreaterThanEqualsToken,
  K.LessThanToken, K.LessThanEqualsToken, K.AmpersandAmpersandToken, K.BarBarToken, K.QuestionQuestionToken,
  K.PlusToken, K.MinusToken, K.SlashToken, K.AmpersandToken, K.InKeyword, K.InstanceOfKeyword,
  K.EqualsToken, K.PlusEqualsToken,
])
const KINDS = new Set([
  K.SourceFile, K.EndOfFileToken, K.ImportDeclaration, K.ImportClause, K.NamedImports, K.ImportSpecifier,
  K.ExportDeclaration, K.NamedExports, K.ExportSpecifier, K.VariableStatement, K.VariableDeclarationList,
  K.VariableDeclaration, K.FunctionDeclaration, K.Parameter, K.Block, K.ArrayBindingPattern,
  K.ObjectBindingPattern, K.BindingElement, K.ExpressionStatement, K.ReturnStatement, K.IfStatement,
  K.SwitchStatement, K.CaseBlock, K.CaseClause, K.ForStatement, K.ForOfStatement, K.TryStatement,
  K.CatchClause, K.ThrowStatement, K.Identifier, K.StringLiteral, K.NoSubstitutionTemplateLiteral,
  K.TemplateExpression, K.TemplateHead, K.TemplateMiddle, K.TemplateTail, K.TemplateSpan, K.NumericLiteral,
  K.RegularExpressionLiteral, K.TrueKeyword, K.FalseKeyword, K.NullKeyword, K.ArrayLiteralExpression,
  K.ObjectLiteralExpression, K.PropertyAssignment, K.ShorthandPropertyAssignment, K.SpreadAssignment,
  K.SpreadElement, K.PropertyAccessExpression, K.ElementAccessExpression, K.CallExpression, K.NewExpression,
  K.ArrowFunction, K.ParenthesizedExpression, K.PrefixUnaryExpression, K.BinaryExpression,
  K.ConditionalExpression, K.AwaitExpression, K.TypeOfExpression, K.VoidExpression, K.AsExpression,
  K.NonNullExpression, K.JsxElement, K.JsxSelfClosingElement, K.JsxOpeningElement, K.JsxClosingElement,
  K.JsxFragment, K.JsxOpeningFragment, K.JsxClosingFragment, K.JsxAttributes, K.JsxAttribute,
  K.JsxExpression, K.JsxText, K.ExportKeyword, K.AsyncKeyword, K.DotDotDotToken, K.QuestionDotToken,
  K.QuestionToken, K.ColonToken, K.EqualsGreaterThanToken, ...BIN_OPS,
])
const UNARY = new Set([K.ExclamationToken, K.MinusToken, K.PlusPlusToken])
const PROP_WRITES = S('current textContent count show confirmed pending')
const REACT_IMPS = S('Fragment createContext useCallback useContext useEffect useId useMemo useRef useState useSyncExternalStore')
const ROUTER_IMPS = S('Link Outlet RouterProvider createRootRoute createRoute createRouter')
const NEW_GLOBALS = S('AbortController Date Error Map MutationObserver Set URLSearchParams')
const TAGS = S('a article aside b button dd details div dl dt form h1 h2 h3 h4 header input label li main option p section select small span strong summary textarea time ul')
const ATTRS = S('aria-describedby aria-hidden aria-invalid aria-label aria-labelledby aria-live autoComplete className data-emergency-help data-safety-motion data-standing-safety-fallback dateTime disabled download href htmlFor id key maxLength min noValidate onBlur onChange onClick onFocus onKeyDown onKeyUp onPointerCancel onPointerDown onPointerLeave onPointerUp onSubmit ref required role rows spellCheck tabIndex type value')
const METHODS = S('abort add addChildren addEventListener at catch closest compareDocumentPosition contains createRoot delete disconnect endsWith every filter find findIndex floor focus get getAttribute getElementById getTime has hasAttribute hasOwn includes isArray isFinite isInteger isNaN join json keys map matches max navigate now observe parse parseInt preventDefault push querySelector querySelectorAll reject removeEventListener render replace send sending set show slice some startsWith stringify subscribe test then toLowerCase toTimeString trim')
const FORBIDDEN_PROPS = S('constructor __proto__ prototype call apply bind __defineGetter__ __defineSetter__ __lookupGetter__ __lookupSetter__ innerHTML outerHTML insertAdjacentHTML dangerouslySetInnerHTML srcDoc srcdoc formAction formaction xlinkHref eval')
const RESERVED = S('fetch encodeURIComponent Object Array JSON Math Number Date Promise window document globalThis self eval Function Reflect Proxy React ReactDOM setTimeout clearTimeout queueMicrotask')
const DIRECT_GLOBALS = S('fetch encodeURIComponent setTimeout clearTimeout queueMicrotask Boolean String')
const STATIC_GLOBALS = { Array: S('isArray'), JSON: S('stringify'), Math: S('floor max'), Object: S('hasOwn'), Promise: S('reject'), Number: S('isFinite isInteger isNaN parseInt'), Date: S('now parse') }
const HTTP = S('GET POST PUT PATCH DELETE HEAD OPTIONS')
const DEP_HOOKS = S('useEffect useCallback useMemo')
const HOFS = S('useEffect useCallback useMemo setTimeout queueMicrotask once then catch addEventListener removeEventListener map filter every some find findIndex')
const ROUTER_CB_PROPS = S('component notFoundComponent errorComponent defaultNotFoundComponent defaultErrorComponent')
const JSX_PARENTS = new Set([K.ReturnStatement, K.ArrowFunction, K.ParenthesizedExpression, K.JsxElement, K.JsxFragment, K.JsxExpression, K.ConditionalExpression, K.BinaryExpression])

const HOME = '/__sc__/', given = new Map(input.files.map((f) => [HOME + f.path, f]))
const host = {
  getSourceFile: (n, t) => given.has(n) ? ts.createSourceFile(n, given.get(n).source, t, true, /\.ts$/.test(given.get(n).path) ? ts.ScriptKind.TS : ts.ScriptKind.TSX) : undefined,
  getDefaultLibFileName: () => HOME + '__nolib__.d.ts', writeFile: () => {}, getCurrentDirectory: () => HOME,
  getDirectories: () => [], getCanonicalFileName: (n) => n, useCaseSensitiveFileNames: () => true,
  getNewLine: () => '\n', fileExists: (n) => given.has(n), readFile: (n) => given.get(n)?.source,
}
const program = ts.createProgram({
  rootNames: [...given.keys()], host,
  options: { noLib: true, noResolve: true, allowJs: true, jsx: ts.JsxEmit.Preserve, types: [], noEmit: true, target: ts.ScriptTarget.Latest, moduleDetection: ts.ModuleDetectionKind.Force },
})
const checker = program.getTypeChecker()

function verifyFile(path) {
  const sf = program.getSourceFile(HOME + path), unverifiable = [], calls = []
  if (!sf) return { path, unverifiable: ['0: TypeScript did not load file'], calls }
  const lineOf = (n) => sf.getLineAndCharacterOfPosition(typeof n === 'number' ? n : n.getStart(sf)).line + 1
  const fail = (n, msg) => unverifiable.push(`${lineOf(n)}: ${msg}`)
  for (const d of sf.parseDiagnostics || []) fail(d.start || 0, 'parse error: ' + ts.flattenDiagnosticMessageText(d.messageText, ' '))
  if (unverifiable.length) return { path, unverifiable, calls }

  const symOf = (id) => (ts.isShorthandPropertyAssignment(id.parent) && id.parent.name === id ? checker.getShorthandAssignmentValueSymbol(id.parent) : checker.getSymbolAtLocation(id))
  const isAssign = (op) => op === K.EqualsToken || op === K.PlusEqualsToken
  const isConstLit = (e) => { while (ts.isParenthesizedExpression(e)) e = e.expression; return e.kind === K.FalseKeyword || e.kind === K.TrueKeyword || e.kind === K.NullKeyword || ts.isNumericLiteral(e) || ts.isStringLiteral(e) || (ts.isIdentifier(e) && e.text === 'undefined') }
  const isStrOrNull = (e) => ts.isStringLiteral(e) || e.kind === K.NullKeyword || (ts.isBinaryExpression(e) && e.operatorToken.kind === K.PlusToken && isStrOrNull(e.left) && isStrOrNull(e.right))
  const isFlatStrObj = (e, numOnly = false) => !!e && ts.isObjectLiteralExpression(e) && e.properties.every((p) => ts.isPropertyAssignment(p) && (numOnly ? ts.isNumericLiteral(p.name) : (ts.isIdentifier(p.name) || ts.isStringLiteral(p.name) || ts.isNumericLiteral(p.name))) && isStrOrNull(p.initializer))
  const isStrTupleArr = (e) => !!e && ts.isArrayLiteralExpression(e) && e.elements.every((el) => ts.isArrayLiteralExpression(el) && el.elements.every((x) => ts.isStringLiteral(x)))
  const constInitOf = (sym) => { const d = sym?.declarations?.[0]; return d && ts.isVariableDeclaration(d) && (d.parent.flags & ts.NodeFlags.Const) ? d.initializer : null }
  const isDepArr = (a) => ts.isArrayLiteralExpression(a) && ts.isCallExpression(a.parent) && ts.isIdentifier(a.parent.expression) && DEP_HOOKS.has(a.parent.expression.text) && a.parent.arguments[1] === a
  const unwrap = (e) => { while (e && (ts.isParenthesizedExpression(e) || ts.isAsExpression(e) || ts.isNonNullExpression(e))) e = e.expression; return e }
  const isTypeDecl = (n) => ts.isTypeAliasDeclaration(n) || ts.isInterfaceDeclaration(n) || ts.isTypeParameterDeclaration(n) || (ts.isModuleDeclaration(n) && (ts.getModifiers(n) || []).some((m) => m.kind === K.DeclareKeyword) && n.body && ts.isModuleBlock(n.body) && n.body.statements.every((s) => ts.isInterfaceDeclaration(s) || ts.isTypeAliasDeclaration(s)))
  const isValueRef = (id) => {
    const p = id.parent
    if (!p || ts.isImportSpecifier(p) || ts.isImportClause(p) || ts.isExportSpecifier(p) || ts.isCatchClause(p)) return false
    if ((ts.isPropertyAccessExpression(p) || ts.isPropertyAssignment(p) || ts.isJsxAttribute(p) || ts.isVariableDeclaration(p) || ts.isParameter(p) || ts.isFunctionDeclaration(p)) && p.name === id) return false
    if ((ts.isJsxOpeningElement(p) || ts.isJsxSelfClosingElement(p) || ts.isJsxClosingElement(p)) && p.tagName === id && /^[a-z]/.test(id.text)) return false
    return !(ts.isBindingElement(p) && (p.name === id || p.propertyName === id))
  }

  const localFns = new Map(), topDecls = new Map(), imported = new Map(), allRefs = new Map(), rootSyms = new Set()
  const fetchCalls = [], hrefAttrs = [], jsxUsages = [], callSites = []
  const isImportedAs = (id, mod, name) => { const imp = imported.get(symOf(id)); return !!imp && imp.mod === mod && imp.name === name }
  const stateVarOfSetter = (sym) => {
    const d = sym?.declarations?.[0]
    if (!d || !ts.isBindingElement(d) || !ts.isArrayBindingPattern(d.parent) || d.parent.elements[1] !== d) return null
    const vd = d.parent.parent
    if (!ts.isVariableDeclaration(vd) || !vd.initializer || !ts.isCallExpression(vd.initializer) || !ts.isIdentifier(vd.initializer.expression) || !isImportedAs(vd.initializer.expression, 'react', 'useState')) return null
    const st = d.parent.elements[0]
    return st && ts.isBindingElement(st) && ts.isIdentifier(st.name) ? checker.getSymbolAtLocation(st.name) : null
  }

  function checkGlobal(id) {
    const name = id.text, p = id.parent
    if (name === 'undefined') return
    if (DIRECT_GLOBALS.has(name)) { if (!(ts.isCallExpression(p) && p.expression === id)) fail(id, `ambient '${name}' must be called directly`); return }
    if (STATIC_GLOBALS[name]) {
      const ok = (name === 'Number' && ts.isCallExpression(p) && p.expression === id) || (name === 'Date' && ts.isNewExpression(p) && p.expression === id)
        || (ts.isPropertyAccessExpression(p) && p.expression === id && STATIC_GLOBALS[name].has(p.name.text) && ts.isCallExpression(p.parent) && p.parent.expression === p)
      if (!ok) fail(id, `disallowed use of '${name}'`); return
    }
    if (NEW_GLOBALS.has(name)) {
      if (!((ts.isNewExpression(p) && p.expression === id) || (name === 'Error' && ts.isBinaryExpression(p) && p.operatorToken.kind === K.InstanceOfKeyword && p.right === id))) fail(id, `disallowed use of '${name}'`); return
    }
    if (name === 'Element' && ts.isBinaryExpression(p) && p.operatorToken.kind === K.InstanceOfKeyword && p.right === id) return
    if (name === 'Node' && ts.isPropertyAccessExpression(p) && p.expression === id && S('DOCUMENT_POSITION_FOLLOWING DOCUMENT_POSITION_CONTAINED_BY').has(p.name.text)) return
    if (name === 'document' && ((ts.isPropertyAccessExpression(p) && p.expression === id && S('activeElement body visibilityState getElementById addEventListener removeEventListener').has(p.name.text) && !(ts.isBinaryExpression(p.parent) && p.parent.left === p && isAssign(p.parent.operatorToken.kind))) || (ts.isBinaryExpression(p) && p.operatorToken.kind === K.QuestionQuestionToken && p.right === id))) return
    if (name === 'window' && ((ts.isPropertyAccessExpression(p) && p.expression === id && S('addEventListener removeEventListener').has(p.name.text) && ts.isCallExpression(p.parent) && p.parent.expression === p) || (ts.isPropertyAccessExpression(p) && p.expression === id && p.name.text === 'location' && ts.isPropertyAccessExpression(p.parent) && p.parent.expression === p && p.parent.name.text === 'search' && !(ts.isBinaryExpression(p.parent.parent) && p.parent.parent.left === p.parent)))) return
    fail(id, `disallowed ambient '${name}'`)
  }

  function checkElementAccess(n) {
    const p = n.parent, arg = n.argumentExpression
    if ((ts.isCallExpression(p) && p.expression === n) || (ts.isElementAccessExpression(p) && p.expression === n) || (ts.isBinaryExpression(p) && p.left === n && isAssign(p.operatorToken.kind))) { fail(n, 'disallowed element access'); return }
    if (ts.isNumericLiteral(arg) && ts.isCallExpression(n.expression) && ts.isPropertyAccessExpression(n.expression.expression) && n.expression.expression.name.text === 'find' && ts.isIdentifier(n.expression.expression.expression) && isStrTupleArr(constInitOf(symOf(n.expression.expression.expression)))) return
    const idx = ts.isIdentifier(arg) ? arg : (ts.isBinaryExpression(arg) && arg.operatorToken.kind === K.MinusToken && ts.isIdentifier(arg.left) && ts.isNumericLiteral(arg.right) ? arg.left : null)
    if (idx && ts.isPropertyAccessExpression(p) && p.expression === n && (p.name.text === 'el' || p.name.text === 'before')) {
      const init = constInitOf(symOf(idx))
      if (init && ts.isCallExpression(init) && ts.isPropertyAccessExpression(init.expression) && init.expression.name.text === 'findIndex') return
    }
    if (ts.isIdentifier(arg)) {
      const d = symOf(arg)?.declarations?.[0]
      if (d && ts.isParameter(d) && ts.isArrowFunction(d.parent) && ts.isCallExpression(d.parent.parent) && ts.isPropertyAccessExpression(d.parent.parent.expression) && d.parent.parent.expression.name.text === 'every' && ts.isArrayLiteralExpression(d.parent.parent.expression.expression) && d.parent.parent.expression.expression.elements.every((el) => ts.isStringLiteral(el) && !FORBIDDEN_PROPS.has(el.text)) && ((ts.isBinaryExpression(p) && p.operatorToken.kind === K.EqualsEqualsEqualsToken) || ts.isTypeOfExpression(p))) return
    }
    if (ts.isIdentifier(n.expression) && isFlatStrObj(constInitOf(symOf(n.expression)))) {
      if (ts.isConditionalExpression(p) && p.whenTrue === n && ts.isCallExpression(p.condition) && ts.isPropertyAccessExpression(p.condition.expression) && ts.isIdentifier(p.condition.expression.expression) && p.condition.expression.expression.text === 'Object' && p.condition.expression.name.text === 'hasOwn' && p.condition.arguments.length === 2 && ts.isIdentifier(p.condition.arguments[0]) && symOf(p.condition.arguments[0]) === symOf(n.expression) && ts.isIdentifier(arg) && ts.isIdentifier(p.condition.arguments[1]) && symOf(p.condition.arguments[1]) === symOf(arg)) return
      if (ts.isPropertyAccessExpression(arg) && ts.isIdentifier(arg.expression) && ts.isBinaryExpression(p) && p.operatorToken.kind === K.BarBarToken && p.left === n && (ts.isJsxExpression(p.parent) || (ts.isCallExpression(p.parent) && ts.isIdentifier(p.parent.expression) && !!stateVarOfSetter(symOf(p.parent.expression)) && isFlatStrObj(constInitOf(symOf(n.expression)), true)))) return
    }
    fail(n, 'element access outside strict positive subset')
  }

  function checkImport(n) {
    if (!ts.isStringLiteral(n.moduleSpecifier)) { fail(n, 'non-literal import'); return }
    const mod = n.moduleSpecifier.text
    if (!n.importClause) { if (!/^\.\/[\w/-]+\.css$/.test(mod)) fail(n, `disallowed side-effect import '${mod}'`); return }
    if (n.importClause.isTypeOnly) return
    const { name: def, namedBindings: nb } = n.importClause
    if (nb && !ts.isNamedImports(nb)) { fail(n, 'namespace import disallowed'); return }
    const regDef = () => { const s = checker.getSymbolAtLocation(def); if (s) imported.set(s, { mod, name: 'default', isDefault: true }) }
    const regNamed = (allow) => { for (const el of nb.elements) { if (el.isTypeOnly) continue; if (el.propertyName || (allow && !allow.has(el.name.text))) { fail(el, `disallowed import '${el.name.text}' from '${mod}'`); continue }; const s = checker.getSymbolAtLocation(el.name); if (s) imported.set(s, { mod, name: el.name.text, isDefault: false }) } }
    if (mod === 'react') { if (def) regDef(); if (nb) regNamed(REACT_IMPS); return }
    if (mod === 'react-dom/client') { if (!def || def.text !== 'ReactDOM' || nb) fail(n, 'disallowed react-dom/client import'); else regDef(); return }
    if (mod === '@tanstack/react-router') { if (def || !nb) fail(n, 'disallowed router import'); else regNamed(ROUTER_IMPS); return }
    if (mod.startsWith('./')) { if (def) { if (!mod.endsWith('.json')) { fail(def, `default import disallowed for '${mod}'`); return }; regDef() }; if (nb) regNamed(null); return }
    fail(n, `disallowed module import '${mod}'`)
  }

  function walk(n, ctx) {
    if (isTypeDecl(n)) return
    if (ts.isImportDeclaration(n)) { checkImport(n); return }
    if (ts.isExportDeclaration(n)) {
      if (n.isTypeOnly) return
      if (n.moduleSpecifier || !n.exportClause || !ts.isNamedExports(n.exportClause)) { fail(n, 'disallowed export'); return }
      for (const el of n.exportClause.elements) { const s = checker.getExportSpecifierLocalTargetSymbol(el) || checker.getSymbolAtLocation(el.propertyName || el.name); if (s) rootSyms.add(s) }
      return
    }
    if (!KINDS.has(n.kind)) { fail(n, `disallowed SyntaxKind ${K[n.kind]}`); return }
    const mods = ts.canHaveModifiers(n) ? (ts.getModifiers(n) || []) : []
    if (mods.some((m) => m.kind === K.DeclareKeyword)) { fail(n, 'ambient declare disallowed'); return }
    if (ts.isVariableDeclarationList(n) && (n.flags & (ts.NodeFlags.Const | ts.NodeFlags.Let)) === 0) fail(n, 'var disallowed')

    if (ts.isFunctionDeclaration(n) && n.name) {
      const s = checker.getSymbolAtLocation(n.name), exp = n.parent === sf && mods.some((m) => m.kind === K.ExportKeyword)
      if (RESERVED.has(n.name.text) || (n.name.text === 'useConsoleRead' && !exp)) fail(n.name, `shadowing '${n.name.text}' disallowed`)
      if (s) { localFns.set(s, { node: n, name: n.name.text, exported: exp }); if (n.parent === sf) topDecls.set(s, n); if (exp) rootSyms.add(s) }
    }
    if (ts.isVariableDeclaration(n) && ts.isIdentifier(n.name)) {
      if (RESERVED.has(n.name.text) || n.name.text === 'useConsoleRead') fail(n.name, `shadowing '${n.name.text}' disallowed`)
      const st = n.parent.parent, exp = st.parent === sf && (ts.getModifiers(st) || []).some((m) => m.kind === K.ExportKeyword), s = checker.getSymbolAtLocation(n.name)
      if (s && st.parent === sf) topDecls.set(s, n); if (s && exp) rootSyms.add(s)
      if (s && n.initializer && ts.isArrowFunction(n.initializer)) localFns.set(s, { node: n.initializer, name: n.name.text, exported: exp })
    }
    if ((ts.isParameter(n) || ts.isBindingElement(n)) && ts.isIdentifier(n.name) && (RESERVED.has(n.name.text) || n.name.text === 'useConsoleRead')) fail(n.name, `shadowing '${n.name.text}' disallowed`)
    const pn = ts.isPropertyAccessExpression(n) || ts.isShorthandPropertyAssignment(n) ? n.name.text : ts.isPropertyAssignment(n) && (ts.isIdentifier(n.name) || ts.isStringLiteral(n.name)) ? n.name.text : ts.isBindingElement(n) && ts.isIdentifier(n.name) ? ((n.propertyName && ts.isIdentifier(n.propertyName)) ? n.propertyName.text : n.name.text) : null
    if (pn && FORBIDDEN_PROPS.has(pn)) fail(n, `forbidden property '${pn}'`)

    if (ts.isBinaryExpression(n)) {
      const op = n.operatorToken.kind
      if (!BIN_OPS.has(op)) fail(n, `disallowed operator ${K[op]}`)
      if ((op === K.AmpersandAmpersandToken || op === K.BarBarToken) && isConstLit(n.left)) fail(n, 'constant short-circuit disallowed')
      if (isAssign(op)) {
        if (ts.isIdentifier(n.left)) { const d = symOf(n.left)?.declarations?.[0]; if (!(d && ts.isVariableDeclaration(d) && (d.parent.flags & ts.NodeFlags.Let))) fail(n, `assignment to non-let '${n.left.text}'`) }
        else if (ts.isPropertyAccessExpression(n.left) && ts.isIdentifier(n.left.expression)) { const bs = symOf(n.left.expression); if (!(bs && bs.declarations?.length > 0 && !imported.has(bs) && PROP_WRITES.has(n.left.name.text))) fail(n, `property write '${n.left.getText(sf)}' disallowed`) }
        else fail(n, 'disallowed assignment target')
      }
    }
    if (ts.isPrefixUnaryExpression(n)) {
      if (!UNARY.has(n.operator)) fail(n, `disallowed unary ${K[n.operator]}`)
      if (n.operator === K.PlusPlusToken) {
        const okRef = ts.isPropertyAccessExpression(n.operand) && ts.isIdentifier(n.operand.expression) && n.operand.name.text === 'current' && (symOf(n.operand.expression)?.declarations?.length || 0) > 0
        const okLet = ts.isIdentifier(n.operand) && (() => { const d = symOf(n.operand)?.declarations?.[0]; return !!(d && ts.isVariableDeclaration(d) && (d.parent.flags & ts.NodeFlags.Let)) })()
        if (!okRef && !okLet) fail(n, '++ only allowed on local let or ref .current')
      }
    }
    if ((ts.isIfStatement(n) && isConstLit(n.expression)) || (ts.isConditionalExpression(n) && isConstLit(n.condition))) fail(n, 'constant branch disallowed')
    if (ts.isBlock(n)) for (let i = 0; i < n.statements.length - 1; i++) if (ts.isReturnStatement(n.statements[i]) || ts.isThrowStatement(n.statements[i])) fail(n.statements[i + 1], 'unreachable statement')
    if (ts.isElementAccessExpression(n)) checkElementAccess(n)
    if (ts.isNewExpression(n) && !(ts.isIdentifier(n.expression) && NEW_GLOBALS.has(n.expression.text))) fail(n, 'disallowed new expression')
    if (ts.isCallExpression(n)) {
      callSites.push({ node: n, inLoop: ctx.inLoop })
      if (ts.isIdentifier(n.expression)) { if (n.expression.text === 'fetch') fetchCalls.push({ node: n, inLoop: ctx.inLoop }) }
      else if (ts.isPropertyAccessExpression(n.expression)) {
        const m = n.expression.name.text
        if (!METHODS.has(m)) fail(n, `disallowed method '.${m}()'`)
        if (m === 'at' && !(n.arguments.length === 1 && ts.isPrefixUnaryExpression(n.arguments[0]) && n.arguments[0].operator === K.MinusToken && ts.isNumericLiteral(n.arguments[0].operand) && n.arguments[0].operand.text === '1' && !ts.isCallExpression(n.parent) && !ts.isElementAccessExpression(n.parent) && !ts.isPropertyAccessExpression(n.parent))) fail(n, 'disallowed .at()')
      } else fail(n, `disallowed callee kind ${K[n.expression.kind]}`)
    }
    if (ts.isJsxElement(n) || ts.isJsxSelfClosingElement(n) || ts.isJsxFragment(n)) {
      if (ctx.inJsxAttr) fail(n, 'JSX inside JsxAttribute disallowed')
      const p = n.parent, okRender = ts.isCallExpression(p) && ts.isPropertyAccessExpression(p.expression) && p.expression.name.text === 'render'
      if ((!JSX_PARENTS.has(p.kind) && !okRender) || (ts.isBinaryExpression(p) && ![K.AmpersandAmpersandToken, K.BarBarToken, K.QuestionQuestionToken].includes(p.operatorToken.kind))) fail(n, `JSX in non-rendered parent ${K[p.kind]}`)
    }
    if (ts.isJsxOpeningElement(n) || ts.isJsxSelfClosingElement(n)) {
      const attrs = n.attributes.properties
      const checkIntrinsic = (tag) => {
        if (!TAGS.has(tag)) fail(n, `disallowed intrinsic tag <${tag}>`)
        for (const a of attrs) {
          if (!ts.isJsxAttribute(a)) { fail(a, 'JSX spread attribute disallowed'); continue }
          const an = a.name.text
          if (!ATTRS.has(an)) fail(a, `disallowed intrinsic attribute '${an}'`)
          if (tag === 'input' && an === 'type' && (!a.initializer || !ts.isStringLiteral(a.initializer) || !S('text password number').has(a.initializer.text))) fail(a, 'disallowed <input type>')
          if (tag === 'a' && an === 'href') hrefAttrs.push({ attr: a, inLoop: ctx.inLoop })
        }
      }
      if (ts.isIdentifier(n.tagName) && /^[a-z]/.test(n.tagName.text)) checkIntrinsic(n.tagName.text)
      else if (ts.isIdentifier(n.tagName)) {
        const s = symOf(n.tagName), strBr = (e) => !e ? null : ts.isStringLiteral(e) ? [e.text] : ts.isConditionalExpression(e) ? (() => { const a = strBr(e.whenTrue), b = strBr(e.whenFalse); return a && b ? [...a, ...b] : null })() : null
        const dyn = strBr(constInitOf(s))
        if (dyn) for (const t of dyn) checkIntrinsic(t)
        else if (!s || !(s.declarations?.length)) fail(n, `undeclared JSX component <${n.tagName.text}>`)
        else jsxUsages.push({ tagNode: n, tagSym: s, attrs, inLoop: ctx.inLoop })
      } else if (ts.isPropertyAccessExpression(n.tagName) && ts.isIdentifier(n.tagName.expression)) {
        const bs = symOf(n.tagName.expression), prop = n.tagName.name.text, imp = imported.get(bs)
        if (!((imp?.mod === 'react' && imp.isDefault && prop === 'StrictMode') || (prop === 'Provider' && (bs?.declarations?.length || 0) > 0))) fail(n, `disallowed JSX member tag`)
      } else fail(n, 'disallowed JSX tag expression')
    }
    if (ts.isIdentifier(n) && isValueRef(n)) {
      const s = symOf(n)
      if (!s || !(s.declarations?.length)) checkGlobal(n)
      else {
        if (!allRefs.has(s)) allRefs.set(s, []); allRefs.get(s).push(n)
        if (!ctx.enclosingTop) rootSyms.add(s)
        const imp = imported.get(s), p = n.parent
        if (imp?.mod === 'react' && imp.isDefault && !(ts.isPropertyAccessExpression(p) && p.expression === n && p.name.text === 'StrictMode' && (ts.isJsxOpeningElement(p.parent) || ts.isJsxClosingElement(p.parent) || ts.isJsxSelfClosingElement(p.parent)))) fail(n, 'React default import may only be <React.StrictMode>')
        if (imp?.mod === 'react-dom/client' && imp.isDefault && !(ts.isPropertyAccessExpression(p) && p.expression === n && p.name.text === 'createRoot' && ts.isCallExpression(p.parent) && p.parent.expression === p)) fail(n, 'ReactDOM may only be ReactDOM.createRoot(...)')
      }
    }
    const isTop = (ts.isFunctionDeclaration(n) && n.parent === sf) || (ts.isVariableDeclaration(n) && n.parent.parent.parent === sf)
    const next = { inLoop: ctx.inLoop || ts.isForStatement(n) || ts.isForOfStatement(n), inJsxAttr: ctx.inJsxAttr || ts.isJsxAttribute(n), enclosingTop: isTop ? n : ctx.enclosingTop }
    ts.forEachChild(n, (c) => {
      if (ts.isTypeNode(c) || (ts.isAsExpression(n) && c === n.type) || ((ts.isCallExpression(n) || ts.isNewExpression(n)) && n.typeArguments?.includes(c)) || ((ts.isVariableDeclaration(n) || ts.isParameter(n) || ts.isFunctionDeclaration(n) || ts.isArrowFunction(n)) && c === n.type)) return
      walk(c, next)
    })
  }
  walk(sf, { inLoop: false, inJsxAttr: false, enclosingTop: null })

  const reachable = new Set(), q = [...rootSyms]
  while (q.length) {
    const s = q.pop(); if (reachable.has(s)) continue; reachable.add(s)
    const dn = topDecls.get(s)
    if (dn) { const scan = (nd) => { if (ts.isIdentifier(nd) && isValueRef(nd)) { const d = symOf(nd); if (d && !reachable.has(d)) q.push(d) }; ts.forEachChild(nd, scan) }; scan(dn) }
  }
  for (const [s, info] of localFns) {
    if (!reachable.has(s) && topDecls.has(s)) fail(info.node, `unreachable function '${info.name}'`)
    if (!info.exported && !(allRefs.get(s)?.length)) fail(info.node, `unused function '${info.name}'`)
  }
  if (unverifiable.length) return { path, unverifiable, calls }

  // ── Phase 2: Fail-closed URL extraction, span origin safety & helper propagation ──
  const DANGEROUS_SPAN = /[/?#%\\]|\.\./
  const exprHasLit = (e, prop, seen = new Set()) => {
    e = unwrap(e); if (!e || seen.has(e)) return false; seen.add(e)
    if (e.kind === K.NullKeyword || e.kind === K.TrueKeyword || e.kind === K.FalseKeyword || ts.isNumericLiteral(e)) return false
    if (ts.isStringLiteral(e)) return prop ? false : e.text.length > 0
    if (ts.isNoSubstitutionTemplateLiteral(e) || ts.isTemplateExpression(e)) return !prop
    if (ts.isAwaitExpression(e)) return exprHasLit(e.expression, prop, seen)
    if (ts.isArrowFunction(e)) {
      if (!ts.isBlock(e.body)) return exprHasLit(e.body, prop, seen)
      let bad = false; const r = (x) => { if (ts.isReturnStatement(x) && x.expression && exprHasLit(x.expression, prop, seen)) bad = true; ts.forEachChild(x, r) }; r(e.body); return bad
    }
    if (ts.isConditionalExpression(e)) return exprHasLit(e.whenTrue, prop, seen) || exprHasLit(e.whenFalse, prop, seen)
    if (ts.isBinaryExpression(e)) return exprHasLit(e.left, prop, seen) || exprHasLit(e.right, prop, seen)
    if (ts.isArrayLiteralExpression(e)) return e.elements.some((el) => exprHasLit(ts.isSpreadElement(el) ? el.expression : el, prop, seen))
    if (ts.isObjectLiteralExpression(e)) return !prop || e.properties.some((p) => (ts.isSpreadAssignment(p) && exprHasLit(p.expression, prop, seen)) || (ts.isPropertyAssignment(p) && (ts.isIdentifier(p.name) || ts.isStringLiteral(p.name)) && p.name.text === prop && exprHasLit(p.initializer, null, seen)) || (ts.isShorthandPropertyAssignment(p) && p.name.text === prop && symHasLit(symOf(p.name), null, seen)))
    if (ts.isPropertyAccessExpression(e)) return ts.isIdentifier(e.expression) ? symHasLit(symOf(e.expression), e.name.text, seen) : false
    if (ts.isIdentifier(e)) return e.text === 'undefined' ? false : symHasLit(symOf(e), prop, seen)
    if (ts.isCallExpression(e) && ts.isIdentifier(e.expression)) {
      const fn = localFns.get(symOf(e.expression)); if (!fn) return false
      let bad = false; const r = (x) => { if (ts.isReturnStatement(x) && x.expression && exprHasLit(x.expression, prop, seen)) bad = true; ts.forEachChild(x, r) }; r(fn.node); return bad
    }
    return !(ts.isCallExpression(e) && ts.isPropertyAccessExpression(e.expression))
  }
  const symHasLit = (sym, prop, seen = new Set()) => {
    if (!sym || seen.has(sym)) return false; seen.add(sym)
    const d = sym.declarations?.[0]; if (!d) return false
    if (ts.isVariableDeclaration(d)) return (d.parent.flags & ts.NodeFlags.Let) ? true : (d.initializer ? exprHasLit(d.initializer, prop, seen) : false)
    if (ts.isBindingElement(d)) {
      if (d.initializer || d.dotDotDotToken) return true
      const pat = d.parent
      if (ts.isArrayBindingPattern(pat) && ts.isVariableDeclaration(pat.parent) && pat.parent.initializer && ts.isCallExpression(pat.parent.initializer) && ts.isIdentifier(pat.parent.initializer.expression)) {
        const cal = pat.parent.initializer.expression, isState = isImportedAs(cal, 'react', 'useState'), isDraft = isImportedAs(cal, './session', 'useDraft')
        if (!isState && !isDraft) return true
        if (isState && pat.parent.initializer.arguments[0] && exprHasLit(pat.parent.initializer.arguments[0], prop, seen)) return true
        const se = pat.elements[1]
        if (se && ts.isBindingElement(se) && ts.isIdentifier(se.name)) {
          for (const ref of allRefs.get(checker.getSymbolAtLocation(se.name)) || []) {
            const rp = ref.parent
            if (ts.isCallExpression(rp) && rp.expression === ref) { if (rp.arguments[0] && exprHasLit(rp.arguments[0], prop, seen)) return true }
            else if (!(ts.isCallExpression(rp) && ts.isIdentifier(rp.expression) && isImportedAs(rp.expression, './session', 'useAct'))) return true
          }
        }
        return false
      }
      if (ts.isObjectBindingPattern(pat) && ts.isParameter(pat.parent)) {
        const fe = [...localFns.entries()].find(([, i]) => i.node === pat.parent.parent); if (!fe) return true
        const [fs] = fe, pk = (d.propertyName && ts.isIdentifier(d.propertyName)) ? d.propertyName.text : d.name.text
        for (const u of jsxUsages) if (u.tagSym === fs) {
          const a = u.attrs.find((x) => ts.isJsxAttribute(x) && x.name.text === pk)
          if (a?.initializer && ((ts.isStringLiteral(a.initializer) && (!prop || DANGEROUS_SPAN.test(a.initializer.text))) || (ts.isJsxExpression(a.initializer) && a.initializer.expression && exprHasLit(a.initializer.expression, prop, seen)))) return true
        }
        for (const c of callSites) if (ts.isIdentifier(c.node.expression) && symOf(c.node.expression) === fs && c.node.arguments[0] && exprHasLit(c.node.arguments[0], prop ? null : pk, seen)) return true
        return false
      }
      return true
    }
    if (ts.isParameter(d)) {
      if (d.initializer || d.dotDotDotToken) return true
      const fnNode = d.parent, idx = fnNode.parameters.indexOf(d), fe = [...localFns.entries()].find(([, i]) => i.node === fnNode)
      if (fe) return callSites.some((c) => ts.isIdentifier(c.node.expression) && symOf(c.node.expression) === fe[0] && c.node.arguments[idx] && exprHasLit(c.node.arguments[idx], prop, seen))
      if (ts.isArrowFunction(fnNode) && ts.isCallExpression(fnNode.parent)) {
        if (ts.isPropertyAccessExpression(fnNode.parent.expression) && S('map filter find some every then').has(fnNode.parent.expression.name.text)) return exprHasLit(fnNode.parent.expression.expression, prop, seen)
        if (ts.isIdentifier(fnNode.parent.expression)) { const sv = stateVarOfSetter(symOf(fnNode.parent.expression)); if (sv) return symHasLit(sv, prop, seen) }
      }
      return true
    }
    return true
  }

  const extractUrl = (expr) => {
    if (ts.isStringLiteral(expr) || ts.isNoSubstitutionTemplateLiteral(expr)) return [expr.text]
    if (ts.isTemplateExpression(expr)) {
      let out = expr.head.text, inQ = out.includes('?')
      for (const sp of expr.templateSpans) {
        if (!inQ) {
          let e = sp.expression
          if (ts.isCallExpression(e) && ts.isPropertyAccessExpression(e.expression) && e.expression.name.text === 'trim' && e.arguments.length === 0) e = e.expression.expression
          const bad = ts.isIdentifier(e) ? symHasLit(symOf(e), null) : (ts.isPropertyAccessExpression(e) && ts.isIdentifier(e.expression)) ? symHasLit(symOf(e.expression), e.name.text) : true
          if (bad) { fail(sp, `unsafe path span '${sp.expression.getText(sf)}'`); return null }
          out += '{}'
        }
        out += sp.literal.text; if (sp.literal.text.includes('?')) inQ = true
      }
      return [out]
    }
    if (ts.isConditionalExpression(expr)) { const a = extractUrl(expr.whenTrue), b = extractUrl(expr.whenFalse); return a && b ? [...a, ...b] : null }
    if (ts.isIdentifier(expr)) { const init = constInitOf(symOf(expr)); if (init) return extractUrl(init) }
    return null
  }
  const fetchMethod = (fc) => {
    if (fc.arguments.length < 1 || fc.arguments.length > 2) { fail(fc, 'fetch arg count'); return null }
    const opt = fc.arguments[1]; if (!opt) return 'GET'
    if (!ts.isObjectLiteralExpression(opt)) { fail(opt, 'fetch options must be inline object'); return null }
    let m = 'GET'
    for (const p of opt.properties) {
      if (ts.isSpreadAssignment(p) || (ts.isShorthandPropertyAssignment(p) && p.name.text === 'method')) { fail(p, 'dynamic fetch options disallowed'); return null }
      if (ts.isPropertyAssignment(p) && (ts.isIdentifier(p.name) || ts.isStringLiteral(p.name)) && p.name.text === 'method') {
        if (!ts.isStringLiteral(p.initializer) || !HTTP.has(p.initializer.text)) { fail(p, 'fetch method must be static HTTP verb'); return null }
        m = p.initializer.text
      }
    }
    return m
  }

  const readSyms = new Set(), urlHelpers = new Map(), netFnSyms = new Set(), netAnonArrows = new Set()
  const enclosingFns = (nd) => { const out = []; for (let c = nd.parent; c; c = c.parent) if (ts.isFunctionDeclaration(c) || ts.isArrowFunction(c)) { const e = [...localFns.entries()].find(([, i]) => i.node === c); if (e) out.push(e); else if (ts.isArrowFunction(c)) netAnonArrows.add(c) }; return out }
  const paramSlot = (sym, fn) => {
    const d = sym?.declarations?.[0]; if (!d || d.initializer || d.dotDotDotToken) return null
    if (ts.isParameter(d) && d.parent === fn && ts.isIdentifier(d.name)) return { kind: 'pos', key: fn.parameters.indexOf(d) }
    if (ts.isBindingElement(d) && ts.isObjectBindingPattern(d.parent) && ts.isParameter(d.parent.parent) && d.parent.parent.parent === fn) return { kind: 'prop', key: (d.propertyName && ts.isIdentifier(d.propertyName)) ? d.propertyName.text : d.name.text }
    return null
  }
  const recordSink = (urlExpr, method, inLoop, sink) => {
    if (inLoop) { fail(sink, 'network call inside loop disallowed'); return }
    const encs = enclosingFns(sink); for (const [fs] of encs) netFnSyms.add(fs)
    const direct = extractUrl(urlExpr)
    if (direct) { for (const u of direct) if (!u.startsWith('/')) fail(urlExpr, `non-relative URL '${u}'`); else calls.push([method, u.split('?')[0]]); return }
    if (ts.isIdentifier(urlExpr)) {
      const sym = symOf(urlExpr)
      if (encs.some(([, i]) => i.name === 'useConsoleRead' && i.exported) && method === 'GET') return
      for (const [fs, fi] of encs) {
        const slot = paramSlot(sym, fi.node)
        if (slot) {
          const prev = urlHelpers.get(fs)
          if (prev && (prev.kind !== slot.kind || prev.key !== slot.key || prev.method !== method)) fail(sink, 'ambiguous fetching helper')
          else urlHelpers.set(fs, { ...slot, method })
          return
        }
      }
    }
    fail(urlExpr, `unresolvable URL expression '${urlExpr.getText(sf)}'`)
  }

  for (const { node: c } of callSites) {
    if (ts.isIdentifier(c.expression) && c.expression.text === 'useConsoleRead') {
      if (!isImportedAs(c.expression, './session', 'useConsoleRead')) { fail(c, 'useConsoleRead must come from ./session'); continue }
      const p = c.parent
      if (!(ts.isVariableDeclaration(p) && p.initializer === c && ts.isIdentifier(p.name) && (p.parent.flags & ts.NodeFlags.Const))) fail(c, 'useConsoleRead() must bind to const')
      else { const rs = checker.getSymbolAtLocation(p.name); readSyms.add(rs); for (const r of allRefs.get(rs) || []) if (!((ts.isCallExpression(r.parent) && r.parent.expression === r) || isDepArr(r.parent))) fail(r, 'useConsoleRead binding escapes') }
    } else if (ts.isIdentifier(c.expression)) {
      const imp = imported.get(symOf(c.expression))
      if (imp && !(imp.mod === './session' && imp.name === 'useInFlight') && imp.mod !== 'react' && imp.mod !== '@tanstack/react-router') {
        for (const a of c.arguments) if (ts.isStringLiteral(a) || ts.isNoSubstitutionTemplateLiteral(a) || ts.isTemplateExpression(a)) { const h = ts.isTemplateExpression(a) ? a.head.text : a.text; if (h.startsWith('/api/') || h.startsWith('/r/')) fail(a, `URL passed to imported '${c.expression.text}'`) }
      }
    }
  }
  for (const { node: fc, inLoop } of fetchCalls) { const m = fetchMethod(fc); if (m) recordSink(fc.arguments[0], m, inLoop, fc) }
  for (const { node: c, inLoop } of callSites) if (ts.isIdentifier(c.expression) && readSyms.has(symOf(c.expression))) { if (c.arguments.length !== 1) fail(c, 'consoleRead arg count'); else recordSink(c.arguments[0], 'GET', inLoop, c) }

  // Fixed-point propagation through local calls, JSX url props, and callback-prop forwarding
  const cbProps = new Map(), resolved = new Set()
  const propagateSym = (sym, meta, label) => {
    let ch = false
    for (const ref of allRefs.get(sym) || []) {
      const p = ref.parent
      if (meta.kind === 'pos' && ts.isCallExpression(p) && p.expression === ref) {
        if (resolved.has(p)) continue; resolved.add(p); ch = true
        const arg = p.arguments[meta.key], site = callSites.find((x) => x.node === p)
        if (!arg) fail(p, `missing URL arg to '${label}'`); else recordSink(arg, meta.method, site?.inLoop || false, p)
      } else if (meta.kind === 'prop' && (ts.isJsxOpeningElement(p) || ts.isJsxSelfClosingElement(p)) && p.tagName === ref) {
        if (resolved.has(p)) continue; resolved.add(p); ch = true
        const u = jsxUsages.find((x) => x.tagNode === p), a = u.attrs.find((x) => ts.isJsxAttribute(x) && x.name.text === meta.key)
        const ex = a?.initializer && ts.isJsxExpression(a.initializer) ? a.initializer.expression : a?.initializer
        if (!ex) fail(p, `missing '${meta.key}' prop`); else recordSink(ex, meta.method, u.inLoop, a)
      } else if (meta.kind === 'pos' && ts.isJsxExpression(p) && ts.isJsxAttribute(p.parent) && p.expression === ref) {
        const cs = ts.isIdentifier(p.parent.parent.parent.tagName) ? symOf(p.parent.parent.parent.tagName) : null, ci = localFns.get(cs), pn = p.parent.name.text
        if (!ci) { fail(ref, 'fetching helper passed to non-local component'); continue }
        const p0 = ci.node.parameters[0], be = p0 && ts.isObjectBindingPattern(p0.name) && p0.name.elements.find((e) => ((e.propertyName && ts.isIdentifier(e.propertyName)) ? e.propertyName.text : e.name.text) === pn)
        if (!be || !ts.isIdentifier(be.name) || be.initializer || be.dotDotDotToken) { fail(ci.node, 'invalid callback prop'); continue }
        const ps = checker.getSymbolAtLocation(be.name)
        if (!cbProps.has(ps)) { cbProps.set(ps, { meta, label: pn }); ch = true }
      } else if (!((ts.isJsxClosingElement(p) && p.tagName === ref) || isDepArr(p))) fail(ref, `fetching helper '${label}' escapes`)
    }
    return ch
  }
  for (let pass = 0; pass < 6; pass++) {
    let ch = false
    for (const [fs, meta] of [...urlHelpers.entries()]) if (propagateSym(fs, meta, localFns.get(fs)?.name)) ch = true
    for (const [ps, { meta, label }] of [...cbProps.entries()]) if (propagateSym(ps, meta, label)) ch = true
    if (!ch) break
  }

  for (const u of jsxUsages) if (imported.has(u.tagSym)) for (const a of u.attrs) {
    if (!ts.isJsxAttribute(a) || !a.initializer) continue
    const ex = ts.isJsxExpression(a.initializer) ? a.initializer.expression : a.initializer
    if (ex && (ts.isStringLiteral(ex) || ts.isNoSubstitutionTemplateLiteral(ex) || ts.isTemplateExpression(ex))) { const h = ts.isTemplateExpression(ex) ? ex.head.text : ex.text; if (h.startsWith('/api/') || h.startsWith('/r/')) fail(a, 'URL prop passed to imported component') }
  }
  for (const { attr, inLoop } of hrefAttrs) {
    if (inLoop) { fail(attr, '<a href> inside loop disallowed'); continue }
    for (const [fs] of enclosingFns(attr)) netFnSyms.add(fs)
    const ex = attr.initializer && ts.isJsxExpression(attr.initializer) ? attr.initializer.expression : attr.initializer
    const urls = ex ? extractUrl(ex) : null
    if (!urls) { fail(attr, 'unresolvable href'); continue }
    for (const u of urls) if (u.startsWith('/')) calls.push(['GET', u.split('?')[0]]); else if (!u.startsWith('tel:')) fail(attr, `disallowed href '${u}'`)
  }
  const checkPropUsed = (jsxAttr) => {
    const tn = jsxAttr.parent.parent.tagName
    if (!ts.isIdentifier(tn) || /^[a-z]/.test(tn.text)) return true
    const ci = localFns.get(symOf(tn)); if (!ci) return true
    const p0 = ci.node.parameters[0], pn = jsxAttr.name.text
    const be = p0 && ts.isObjectBindingPattern(p0.name) && p0.name.elements.find((e) => ((e.propertyName && ts.isIdentifier(e.propertyName)) ? e.propertyName.text : e.name.text) === pn)
    return !!be && ts.isIdentifier(be.name) && (allRefs.get(checker.getSymbolAtLocation(be.name))?.length || 0) > 0
  }
  const okCallbackParent = (nd) => {
    const p = nd.parent
    if (ts.isJsxExpression(p) && ts.isJsxAttribute(p.parent) && p.expression === nd) return checkPropUsed(p.parent)
    if (ts.isCallExpression(p) && p.arguments.includes(nd) && ((ts.isIdentifier(p.expression) && HOFS.has(p.expression.text)) || (ts.isPropertyAccessExpression(p.expression) && HOFS.has(p.expression.name.text)))) return true
    if (ts.isPropertyAssignment(p) && ts.isIdentifier(p.name) && ROUTER_CB_PROPS.has(p.name.text)) return true
    return false
  }
  for (const af of netAnonArrows) if (!okCallbackParent(af)) fail(af, 'anonymous network arrow in non-invoked position')
  for (const fs of netFnSyms) {
    if (localFns.get(fs)?.exported) continue
    for (const ref of allRefs.get(fs) || []) {
      const p = ref.parent, okCall = ts.isCallExpression(p) && p.expression === ref
      const okJsx = (ts.isJsxOpeningElement(p) || ts.isJsxSelfClosingElement(p) || ts.isJsxClosingElement(p)) && p.tagName === ref
      if (!okCall && !okJsx && !okCallbackParent(ref) && !isDepArr(p)) fail(ref, `network fn '${localFns.get(fs)?.name}' in non-invoked position`)
      if (okCall && callSites.find((x) => x.node === p)?.inLoop) fail(p, `network fn '${localFns.get(fs)?.name}' called inside loop`)
    }
  }
  return { path, unverifiable, calls }
}

process.stdout.write(JSON.stringify({ files: input.files.map((f) => verifyFile(f.path)) }))
"""
