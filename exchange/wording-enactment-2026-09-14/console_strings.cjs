/* Syntax extraction only. Authority/classification remains in the Python guard.
 * Uses the repository's existing TypeScript devDependency. No transpilation,
 * evaluation, network, import following, runtime execution, or optional skip.
 */
const ts = require(require.resolve('typescript', { paths: [process.cwd() + '/web'] }))
const fs = require('node:fs')

function scan(text, name = 'surface.tsx', commentsOnly = false) {
  const path = '/surface.tsx'
  const file = ts.createSourceFile(path, text, ts.ScriptTarget.Latest, true, ts.ScriptKind.TSX)
  if (file.parseDiagnostics.length) {
    throw new Error(`${name}: invalid TSX: ${file.parseDiagnostics.map(d => ts.flattenDiagnosticMessageText(d.messageText, ' ')).join('; ')}`)
  }
  // No imports or libraries are read: only local declarations can introduce
  // fixed copy here. Data arriving from other modules/the wire stays dynamic.
  const host = {
    getSourceFile: p => p === path ? file : undefined,
    getDefaultLibFileName: () => '', writeFile: () => {}, getCurrentDirectory: () => '/',
    getDirectories: () => [], fileExists: p => p === path,
    readFile: p => p === path ? text : undefined, getCanonicalFileName: p => p,
    useCaseSensitiveFileNames: () => true, getNewLine: () => '\n',
  }
  const program = ts.createProgram([path], { noLib: true, noResolve: true, jsx: ts.JsxEmit.Preserve }, host)
  const checker = program.getTypeChecker()
  const visible = text.split('')
  const removeComments = n => {
    if (ts.isJsxExpression(n) && !n.expression) {
      for (let at = n.getStart(file); at < n.end; at++) if (visible[at] !== '\n') visible[at] = ' '
    }
    const ranges = [...(ts.getLeadingCommentRanges(text, n.pos) || []),
      ...(ts.getTrailingCommentRanges(text, n.end) || [])]
    for (const {pos, end} of ranges) for (let at = pos; at < end; at++) if (visible[at] !== '\n') visible[at] = ' '
    for (const child of n.getChildren(file)) removeComments(child)
  }
  removeComments(file)
  const uncommented = visible.join('')
  if (commentsOnly) return uncommented
  const out = []
  const emitted = new Set()
  const source = n => uncommented.slice(n.getStart(file), n.end)
  const hasJSX = n => {
    if (ts.isJsxElement(n) || ts.isJsxSelfClosingElement(n) || ts.isJsxFragment(n)) return true
    return !!ts.forEachChild(n, c => hasJSX(c) || undefined)
  }
  const emit = (n, value) => {
    const key = `${n.pos}:${n.end}:${value}`
    if (value.trim() && !emitted.has(key)) { emitted.add(key); out.push(value) }
  }
  const literal = n => ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)
  const structural = new Set(['className', 'id', 'key', 'htmlFor', 'type', 'role',
    'method', 'action', 'href', 'src', 'name', 'autoComplete', 'inputMode', 'variant',
    'aria-describedby', 'aria-labelledby', 'aria-hidden', 'aria-live',
    'aria-atomic', 'aria-relevant', 'aria-controls', 'aria-expanded', 'aria-pressed'])

  function values(n, seen = new Set()) {
    if (!n || seen.has(n)) return []
    seen = new Set(seen).add(n)
    if (literal(n)) return [[n, n.text]]
    if (ts.isTemplateExpression(n)) return [[n, source(n).slice(1, -1)]]
    if (ts.isParenthesizedExpression(n) || ts.isAsExpression(n) || ts.isNonNullExpression(n)
        || ts.isTypeAssertionExpression(n) || ts.isSatisfiesExpression(n)) return values(n.expression, seen)
    if (ts.isConditionalExpression(n)) return [...values(n.whenTrue, seen), ...values(n.whenFalse, seen)]
    if (ts.isBinaryExpression(n)) {
      if ([ts.SyntaxKind.PlusToken, ts.SyntaxKind.BarBarToken, ts.SyntaxKind.QuestionQuestionToken].includes(n.operatorToken.kind)) {
        return [...values(n.left, seen), ...values(n.right, seen)]
      }
      if (n.operatorToken.kind === ts.SyntaxKind.AmpersandAmpersandToken) return values(n.right, seen)
      return [] // comparisons produce booleans, not their operands' prose
    }
    if (ts.isArrayLiteralExpression(n)) return n.elements.flatMap(e => values(e, seen))
    if (ts.isArrowFunction(n) || ts.isFunctionExpression(n) || ts.isFunctionDeclaration(n)) {
      if (n.body && !ts.isBlock(n.body)) return values(n.body, seen)
      const found = []
      const returns = p => {
        if (p !== n.body && ts.isFunctionLike(p)) return
        if (ts.isReturnStatement(p)) found.push(...values(p.expression, seen))
        else ts.forEachChild(p, returns)
      }
      if (n.body) returns(n.body)
      return found
    }
    if (ts.isCallExpression(n)) {
      if (ts.isIdentifier(n.expression) && n.expression.text === 'sentence') return [] // separately guarded lexicon
      // URL query parameter names are schema keys, not displayed values.
      if (ts.isPropertyAccessExpression(n.expression) && n.expression.name.text === 'get'
          && ts.isNewExpression(n.expression.expression)
          && ts.isIdentifier(n.expression.expression.expression)
          && n.expression.expression.expression.text === 'URLSearchParams') return []
      if (ts.isPropertyAccessExpression(n.expression) && n.expression.name.text === 'join') {
        return [...values(n.expression.expression, seen), ...n.arguments.flatMap(a => values(a, seen))]
      }
      return [...values(n.expression, seen), ...n.arguments.flatMap(a => values(a, seen))]
    }
    if (ts.isIdentifier(n) || ts.isPropertyAccessExpression(n) || ts.isElementAccessExpression(n)) {
      const symbol = checker.getSymbolAtLocation(ts.isPropertyAccessExpression(n) ? n.name : n)
      const found = []
      for (const d of symbol?.declarations || []) {
        if (d.getSourceFile() !== file) continue
        if (d.initializer) found.push(...values(d.initializer, seen))
        else if (ts.isFunctionLike(d)) found.push(...values(d, seen))
        if (ts.isBindingElement(d) && ts.isArrayBindingPattern(d.parent)
            && d.parent.elements[0] === d) {
          const binding = d.parent.parent
          const call = binding.initializer
          if (call && ts.isCallExpression(call) && ts.isIdentifier(call.expression)
              && call.expression.text === 'useState') {
            found.push(...values(call.arguments[0], seen))
            const setter = d.parent.elements[1]
            const setterSymbol = setter && checker.getSymbolAtLocation(setter.name)
            const assignments = at => {
              if (ts.isCallExpression(at) && checker.getSymbolAtLocation(at.expression) === setterSymbol && setterSymbol) {
                found.push(...values(at.arguments[0], seen))
              }
              ts.forEachChild(at, assignments)
            }
            assignments(file)
          }
        }
      }
      // Arrays used to compose a displayed value can acquire constant pieces
      // after their initializer (the existing kicker uses parts.push).
      if (symbol) {
        const additions = at => {
          if (ts.isBinaryExpression(at) && [ts.SyntaxKind.EqualsToken, ts.SyntaxKind.PlusEqualsToken].includes(at.operatorToken.kind)
              && checker.getSymbolAtLocation(at.left) === symbol) {
            found.push(...values(at.right, seen))
          }
          if (ts.isCallExpression(at) && ts.isPropertyAccessExpression(at.expression)
              && ['push', 'unshift'].includes(at.expression.name.text)
              && checker.getSymbolAtLocation(at.expression.expression) === symbol) {
            found.push(...at.arguments.flatMap(a => values(a, seen)))
          }
          ts.forEachChild(at, additions)
        }
        additions(file)
      }
      return found
    }
    return []
  }

  function children(parent) {
    let pending = []
    const flush = () => {
      if (pending.length) {
        const raw = pending.map(n => ts.isJsxExpression(n) ? source(n) : text.slice(n.pos, n.end)).join('')
        // A region with only dynamic data/punctuation is not an authored sentence.
        const fixed = pending.flatMap(n => ts.isJsxText(n) ? [[n, text.slice(n.pos, n.end)]] : values(n.expression))
        if (fixed.some(([, s]) => /[A-Za-z]{3,}/.test(s))) emit(pending[0], raw)
        for (const n of pending) if (ts.isJsxExpression(n)) {
          // Resolve local constants/helpers too, so moving a literal behind
          // a variable does not remove it from the inventory.
          for (const [at, s] of values(n.expression)) emit(at, s)
        }
        pending = []
      }
    }
    for (const child of parent.children) {
      if (ts.isJsxText(child)) pending.push(child)
      else if (ts.isJsxExpression(child) && child.expression && !hasJSX(child.expression)) pending.push(child)
      else if (ts.isJsxExpression(child) && !child.expression) { /* comment */ }
      else flush()
    }
    flush()
  }

  function visit(n) {
    if (ts.isTypeNode(n) || ts.isImportDeclaration(n) || ts.isExportDeclaration(n)) return
    if (ts.isJsxElement(n) || ts.isJsxFragment(n)) children(n)
    if (ts.isJsxAttribute(n) && !structural.has(n.name.getText(file))
) {
      const value = n.initializer && (ts.isJsxExpression(n.initializer) ? n.initializer.expression : n.initializer)
      for (const [at, s] of values(value)) emit(at, s)
    }
    if ((ts.isNewExpression(n) && ts.isIdentifier(n.expression) && n.expression.text === 'Error')
        || (ts.isCallExpression(n) && ts.isIdentifier(n.expression) && n.expression.text === 'setRefused')) {
      for (const a of n.arguments || []) for (const [at, s] of values(a)) emit(at, s)
    }
    ts.forEachChild(n, visit)
  }
  visit(file)
  return out
}

function pieces(fragment) {
  const found = [fragment]
  const trials = [
    `function Copy() { return (<>${fragment}</>) }`,
    `function Copy() { throw new Error(${fragment}) }`,
    `function Copy() { return <Copy ${fragment} /> }`,
  ]
  for (const trial of trials) {
    try { found.push(...scan(trial, 'authority fragment')) }
    catch (error) {
      if (!error.message.includes('invalid TSX:')) throw error
      // A table fragment may be JSX, an attribute, or an expression. The
      // original remains held by presence; only syntactically valid wrappers
      // contribute extracted pieces. Production source never uses this mode.
    }
  }
  return found
}
module.exports = { scan, pieces }
if (require.main === module) {
  const request = JSON.parse(fs.readFileSync(0, 'utf8'))
  process.stdout.write(JSON.stringify(request.map(({text, name, mode}) => mode === 'fragment' ? pieces(text) : scan(text, name, mode === 'comments'))))
}
