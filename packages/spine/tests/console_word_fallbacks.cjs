'use strict'

const path = require('node:path')
const [root, ...files] = process.argv.slice(2)
const ts = require(path.join(root, 'web/node_modules/typescript'))

const program = ts.createProgram(files, {
  module: ts.ModuleKind.ESNext,
  moduleResolution: ts.ModuleResolutionKind.Bundler,
  jsx: ts.JsxEmit.Preserve,
  noLib: true,
  types: [],
})
const checker = program.getTypeChecker()
const sources = new Set(files.map(file => program.getSourceFile(file)))
const consoleLexicon = program.getSourceFile(path.join(root, 'web/src/console/lexicon.ts'))

function unalias(symbol) {
  return symbol && symbol.flags & ts.SymbolFlags.Alias
    ? checker.getAliasedSymbol(symbol)
    : symbol
}

function symbolOf(node) {
  return unalias(checker.getSymbolAtLocation(node))
}

const exportsOfLexicon = checker.getExportsOfModule(symbolOf(consoleLexicon))
const lookup = unalias(exportsOfLexicon.find(symbol => symbol.name === 'sentence'))
const lexicon = unalias(exportsOfLexicon.find(symbol => symbol.name === 'LEXICON'))
if (!lookup || !lexicon) {
  throw new Error('The console lexicon must export sentence and LEXICON.')
}

const fallbackOperators = new Set([
  ts.SyntaxKind.QuestionQuestionToken,
  ts.SyntaxKind.QuestionQuestionEqualsToken,
  ts.SyntaxKind.BarBarToken,
  ts.SyntaxKind.BarBarEqualsToken,
])
const bindings = new Map()
const callerArguments = new Map()
const fallbacks = []

function bind(values, name, value) {
  if (!value) return
  const symbol = symbolOf(name)
  if (!symbol) return
  if (!values.has(symbol)) values.set(symbol, [])
  values.get(symbol).push(value)
}

function localFunction(call) {
  const declaration = checker.getResolvedSignature(call)?.declaration
  return declaration?.body && sources.has(declaration.getSourceFile()) ? declaration : undefined
}

function collect(node) {
  if (ts.isVariableDeclaration(node) || ts.isPropertyAssignment(node)) {
    bind(bindings, node.name, node.initializer)
  }
  if (ts.isParameter(node)) {
    bind(callerArguments, node.name, node.initializer)
  }
  if (ts.isBinaryExpression(node)) {
    if (node.operatorToken.kind === ts.SyntaxKind.EqualsToken) {
      bind(bindings, node.left, node.right)
    }
    if (fallbackOperators.has(node.operatorToken.kind)) fallbacks.push(node)
  }
  if (ts.isCallExpression(node)) {
    localFunction(node)?.parameters.forEach((parameter, index) => {
      if (!parameter.dotDotDotToken && ts.isIdentifier(parameter.name)) {
        bind(callerArguments, parameter.name, node.arguments[index])
      }
    })
  }
  ts.forEachChild(node, collect)
}

for (const source of sources) {
  if (source !== consoleLexicon) collect(source)
}

function returnsFrom(declaration) {
  if (!ts.isBlock(declaration.body)) return [declaration.body]
  const values = []
  function visit(node) {
    if (ts.isFunctionLike(node)) return
    if (ts.isReturnStatement(node) && node.expression) values.push(node.expression)
    ts.forEachChild(node, visit)
  }
  visit(declaration.body)
  return values
}

function argumentFrame(call, declaration, parent) {
  const values = new Map()
  declaration.parameters.forEach((parameter, index) => {
    if (!parameter.dotDotDotToken && ts.isIdentifier(parameter.name)) {
      values.set(symbolOf(parameter.name), call.arguments[index] ?? parameter.initializer)
    }
  })
  return { values, parent }
}

// Follow console bindings and simple helper calls. A symbol represents one
// declaration, so an unrelated binding with the same name adds no provenance.
// When following a return, use that call's arguments. When checking a
// fallback inside a helper, any of its known callers can supply a map word.
function fromLexicon(expression, target, frame, visited = new Set()) {
  const node = ts.skipOuterExpressions(expression)
  if (visited.has(node)) return false
  visited.add(node)

  const symbol = symbolOf(node)
  let match = symbol === target
  if (!match && (ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node))) {
    match = target === 'word' && fromLexicon(node.expression, lexicon, frame, visited)
  }
  if (!match && ts.isCallExpression(node)) {
    const declaration = localFunction(node)
    match = target === 'word' && fromLexicon(node.expression, lookup, frame, visited)
    if (!match && declaration) {
      const args = argumentFrame(node, declaration, frame)
      match = returnsFrom(declaration).some(value => fromLexicon(value, target, args, visited))
    }
  }
  if (!match && ts.isConditionalExpression(node)) {
    match = [node.whenTrue, node.whenFalse].some(value => fromLexicon(value, target, frame, visited))
  }
  if (!match && ts.isBinaryExpression(node) &&
      (fallbackOperators.has(node.operatorToken.kind) || node.operatorToken.kind === ts.SyntaxKind.AmpersandAmpersandToken)) {
    match = [node.left, node.right].some(value => fromLexicon(value, target, frame, visited))
  }
  match ||= (bindings.get(symbol) ?? []).some(value => fromLexicon(value, target, frame, visited))
  if (!match && callerArguments.has(symbol)) {
    let supplyingCall = frame
    while (supplyingCall && !supplyingCall.values.has(symbol)) supplyingCall = supplyingCall.parent
    const values = supplyingCall ? [supplyingCall.values.get(symbol)] : callerArguments.get(symbol)
    const caller = supplyingCall ? supplyingCall.parent : frame
    match = values.some(value => value && fromLexicon(value, target, caller, visited))
  }
  visited.delete(node)
  return match
}

function bareRead(node) {
  if (ts.isIdentifier(node)) return node.text !== 'undefined'
  return ts.isPropertyAccessExpression(node) && !node.questionDotToken && bareRead(node.expression)
}

let checked = 0
for (const fallback of fallbacks) {
  if (!fromLexicon(fallback.left, 'word')) continue
  checked++
  const parent = fallback.parent
  const servesAsCondition = ts.isConditionalExpression(parent) && parent.condition === fallback
  if (bareRead(fallback.right) && !servesAsCondition) continue
  const source = fallback.getSourceFile()
  const offset = fallback.operatorToken.getStart(source)
  const { line } = source.getLineAndCharacterOfPosition(offset)
  const file = path.relative(path.join(root, 'web/src'), source.fileName)
  const snippet = source.text.slice(offset, offset + 70).trim()
  console.error(`${file}:${line + 1} falls back to something other than the wire's own word: ${snippet}`)
  process.exitCode = 1
}
if (!checked) {
  throw new Error('The live lexicon fallback scan read no sites.')
}
