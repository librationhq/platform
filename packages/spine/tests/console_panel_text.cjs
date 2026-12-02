'use strict'

const fs = require('node:fs')
const ts = require('../../../web/node_modules/typescript')
const { JSDOM } = require('../../../web/node_modules/jsdom')

const { sources, protectedWords, attributes } = JSON.parse(fs.readFileSync(0, 'utf8'))
const rawBudget = process.env.CONSOLE_PANEL_MAX_BRANCHES
const MAX_BRANCHES = rawBudget === undefined ? 4096 : Number(rawBudget)
if (!Number.isInteger(MAX_BRANCHES) || MAX_BRANCHES < 1) {
  throw new Error(`console_panel_text.cjs: invalid CONSOLE_PANEL_MAX_BRANCHES=${JSON.stringify(rawBudget)}`)
}
const words = new Set(protectedWords)
const textAttributes = new Set([...attributes, 'defaultValue'])
const htmlTextAttributes = new Set([...Array.from(textAttributes, (a) => a.toLowerCase()), 'value'])
const { window } = new JSDOM('')
const displays = new Map()
const sentences = new Intl.Segmenter('en', { granularity: 'sentence' })
const element = '__console_panel_element'
const fragment = '__console_panel_fragment'
const REACT_MODULES = new Set(['react', 'react/jsx-runtime', 'react/jsx-dev-runtime'])
const FACTORY_KINDS = new Map([
  [element, 'createElement'],
  ['createElement', 'createElement'],
  ['jsx', 'jsx'],
  ['jsxs', 'jsx'],
  ['jsxDEV', 'jsx'],
  ['cloneElement', 'cloneElement'],
])
const ERROR_NAMES = new Set([
  'Error',
  'TypeError',
  'RangeError',
  'ReferenceError',
  'SyntaxError',
  'URIError',
  'EvalError',
  'AggregateError',
  'DOMException',
])
const SETTER_NAMES = new Set(['setRefused', 'setRefusal', 'setRetired', 'setInputError', 'setSaid'])
const JSX_PRAGMA = /@jsx(?:Runtime|ImportSource|Frag)?(?=\s|$|\*)/i
const HTML_HOLE = '\uE000'
const CLAUSE_SEP = /[:;?!](?:\s+|$)|[—–·]\s*|\(\s*|\s*\)|“\s*|\s*”/g

function displayOf(tag) {
  if (tag === 'dialog' || tag === 'title' || tag === 'head') return 'block'
  if (!displays.has(tag)) {
    let display
    if (typeof tag === 'string' && /^[a-zA-Z][a-zA-Z0-9-]*$/.test(tag)) {
      try {
        display = window.getComputedStyle(window.document.createElement(tag)).display
      } catch {
        display = undefined
      }
    }
    displays.set(tag, display)
  }
  return displays.get(tag)
}

function isInlineDisplay(display) {
  return (
    typeof display === 'string' &&
    (display.startsWith('inline') || display === 'contents' || display === 'ruby' || display.startsWith('ruby-'))
  )
}

function unwrapExpression(expr) {
  let node = ts.skipOuterExpressions(expr)
  while (ts.isBinaryExpression(node) && node.operatorToken.kind === ts.SyntaxKind.CommaToken) {
    node = ts.skipOuterExpressions(node.right)
  }
  return node
}

function visitCommaLefts(expr, visitor) {
  let node = ts.skipOuterExpressions(expr)
  while (ts.isBinaryExpression(node) && node.operatorToken.kind === ts.SyntaxKind.CommaToken) {
    visitor(node.left)
    node = ts.skipOuterExpressions(node.right)
  }
}

function collectCommaLefts(expr, out) {
  visitCommaLefts(expr, (left) => out.push(left))
}

function expandArrayElements(elements, extraVisited) {
  const out = []
  for (const el of elements) {
    if (ts.isOmittedExpression(el)) {
      out.push(undefined)
    } else if (ts.isSpreadElement(el)) {
      collectCommaLefts(el.expression, extraVisited)
      const inner = unwrapExpression(el.expression)
      if (ts.isArrayLiteralExpression(inner)) {
        out.push(...expandArrayElements(inner.elements, extraVisited))
      } else {
        extraVisited.push(el.expression)
      }
    } else {
      out.push(el)
    }
  }
  return out
}

function literal(node) {
  const unwrapped = ts.skipOuterExpressions(node)
  if (ts.isStringLiteralLike(unwrapped)) return unwrapped.text
  if (ts.isBinaryExpression(unwrapped) && unwrapped.operatorToken.kind === ts.SyntaxKind.PlusToken) {
    const left = literal(unwrapped.left)
    const right = literal(unwrapped.right)
    if (left !== undefined && right !== undefined) return left + right
  }
}

function returnExpressions(body) {
  if (!body) return []
  const exprs = []
  function walk(node) {
    if (ts.isReturnStatement(node)) {
      if (node.expression) exprs.push(node.expression)
      return
    }
    if (ts.isFunctionLike(node) || ts.isClassLike(node)) return
    ts.forEachChild(node, walk)
  }
  ts.forEachChild(body, walk)
  return exprs
}

function getterExpressions(getter) {
  return returnExpressions(getter.body)
}

function functionReturnExpressions(expr) {
  const fn = unwrapExpression(expr)
  if (ts.isArrowFunction(fn)) {
    return ts.isBlock(fn.body) ? returnExpressions(fn.body) : [fn.body]
  }
  if (ts.isFunctionExpression(fn)) {
    return returnExpressions(fn.body)
  }
  return []
}

function rejectJsxPragmas(file, text) {
  const raw = ts.createSourceFile(file, text, ts.ScriptTarget.Latest, true)
  if (raw.pragmas) {
    for (const [key, entry] of raw.pragmas.entries()) {
      if (/^jsx/i.test(key)) {
        const first = Array.isArray(entry) ? entry[0] : entry
        const pos = first?.range?.pos ?? 0
        const line = raw.getLineAndCharacterOfPosition(pos).line + 1
        throw new Error(
          `console_panel_text.cjs: ${file}:${line}: JSX pragma @${key} is not permitted in console sources`,
        )
      }
    }
  }
  const seen = new Set()
  function checkRange(range) {
    if (seen.has(range.pos)) return
    seen.add(range.pos)
    const comment = text.slice(range.pos, range.end)
    const match = comment.match(JSX_PRAGMA)
    if (match) {
      const line = raw.getLineAndCharacterOfPosition(range.pos).line + 1
      throw new Error(
        `console_panel_text.cjs: ${file}:${line}: JSX pragma ${match[0]} is not permitted in console sources`,
      )
    }
  }
  function walkComments(node) {
    const leading = ts.getLeadingCommentRanges(text, node.pos)
    if (leading) leading.forEach(checkRange)
    const trailing = ts.getTrailingCommentRanges(text, node.end)
    if (trailing) trailing.forEach(checkRange)
    ts.forEachChild(node, walkComments)
  }
  walkComments(raw)
}

function htmlBranchToChunks(branch) {
  const html = branch.map((chunk) => (chunk === null ? HTML_HOLE : chunk)).join('')
  const tpl = window.document.createElement('template')
  tpl.innerHTML = html
  const chunks = []
  const attrChunks = []
  function walkDom(domNode) {
    if (domNode.nodeType === 3) {
      const parts = (domNode.nodeValue ?? '').split(HTML_HOLE)
      for (let i = 0; i < parts.length; i++) {
        if (i > 0) chunks.push(null)
        if (parts[i]) chunks.push(parts[i])
      }
      return
    }
    if (domNode.nodeType !== 1) return
    const tag = domNode.tagName.toLowerCase()
    if (tag === 'script' || tag === 'style' || tag === 'template') return
    if (tag === 'br') {
      chunks.push(' ')
      return
    }
    const display = displayOf(tag)
    if (display === 'none') return
    for (const attr of domNode.attributes) {
      if (!htmlTextAttributes.has(attr.name.toLowerCase())) continue
      const parts = (attr.value ?? '').split(HTML_HOLE)
      attrChunks.push(null)
      for (let i = 0; i < parts.length; i++) {
        if (i > 0) attrChunks.push(null)
        if (parts[i]) attrChunks.push(parts[i])
      }
      attrChunks.push(null)
    }
    if (!isInlineDisplay(display)) chunks.push(null)
    for (const child of domNode.childNodes) walkDom(child)
    if (!isInlineDisplay(display)) chunks.push(null)
  }
  for (const child of tpl.content.childNodes) walkDom(child)
  return { chunks, attrChunks }
}

function scan(file, text) {
  rejectJsxPragmas(file, text)
  // TypeScript's JSX emit supplies the same decoded text and line joining
  // as the web build. Read that syntax without executing the application.
  const { outputText } = ts.transpileModule(text, {
    fileName: file,
    compilerOptions: {
      jsx: ts.JsxEmit.React,
      jsxFactory: element,
      jsxFragmentFactory: fragment,
      target: ts.ScriptTarget.ESNext,
      allowJs: true,
      removeComments: true,
    },
  })
  const source = ts.createSourceFile(file + '.js', outputText, ts.ScriptTarget.Latest, true)
  const counts = new Map()
  const handledNodes = new Set()
  const factoryAliases = new Map()

  function failBudget(node, count) {
    const line = node ? source.getLineAndCharacterOfPosition(node.getStart(source)).line + 1 : 1
    throw new Error(
      `console_panel_text.cjs: ${file}:${line}: expression exceeds ${MAX_BRANCHES} text branches (${count}); simplify or split`,
    )
  }

  function unionBranches(lists, node) {
    const seen = new Set()
    const out = []
    for (const list of lists) {
      for (const branch of list) {
        const key = JSON.stringify(branch)
        if (seen.has(key)) continue
        seen.add(key)
        out.push(branch)
        if (out.length > MAX_BRANCHES) failBudget(node, out.length)
      }
    }
    return out
  }

  function concatBranches(left, right, node) {
    const seen = new Set()
    const out = []
    for (const a of left) {
      for (const b of right) {
        const merged = [...a, ...b]
        const key = JSON.stringify(merged)
        if (seen.has(key)) continue
        seen.add(key)
        out.push(merged)
        if (out.length > MAX_BRANCHES) failBudget(node, out.length)
      }
    }
    return out
  }

  function staticString(expr) {
    const lit = literal(expr)
    if (lit !== undefined) return lit
    const branches = stringBranches(expr)
    if (branches && branches.length === 1 && branches[0].every((chunk) => chunk !== null)) {
      return branches[0].join('')
    }
  }

  function memberName(node) {
    if (ts.isPropertyAccessExpression(node)) return node.name.text
    if (ts.isElementAccessExpression(node) && node.argumentExpression) {
      return staticString(node.argumentExpression)
    }
  }

  function isGlobalNamed(expr, name) {
    const node = unwrapExpression(expr)
    if (ts.isIdentifier(node)) return node.text === name
    if (ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node)) {
      const obj = unwrapExpression(node.expression)
      if (ts.isIdentifier(obj) &&
          (obj.text === 'globalThis' || obj.text === 'window' || obj.text === 'self')) {
        return memberName(node) === name
      }
    }
    return false
  }

  function isStringRaw(expr) {
    const node = unwrapExpression(expr)
    if (ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node)) {
      return isGlobalNamed(node.expression, 'String') && memberName(node) === 'raw'
    }
    return false
  }

  function calleeName(expr) {
    const node = unwrapExpression(expr)
    if (ts.isIdentifier(node)) return node.text
    if (ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node)) {
      return memberName(node)
    }
  }

  function unwrapInvocation(node) {
    const extraVisited = []
    collectCommaLefts(node.expression, extraVisited)
    let callee = unwrapExpression(node.expression)
    let args = expandArrayElements(node.arguments ?? [], extraVisited)
    if (!ts.isCallExpression(node)) {
      return { callee, args, extraVisited }
    }
    let guard = 0
    while (guard++ < 32) {
      if (ts.isCallExpression(callee)) {
        const innerExpr = unwrapExpression(callee.expression)
        if ((ts.isPropertyAccessExpression(innerExpr) || ts.isElementAccessExpression(innerExpr)) &&
            memberName(innerExpr) === 'bind') {
          collectCommaLefts(callee.expression, extraVisited)
          collectCommaLefts(innerExpr.expression, extraVisited)
          const bindArgs = expandArrayElements(callee.arguments ?? [], extraVisited)
          if (bindArgs.length && bindArgs[0]) extraVisited.push(bindArgs[0])
          args = [...bindArgs.slice(1), ...args]
          callee = unwrapExpression(innerExpr.expression)
          continue
        }
        break
      }
      if (!(ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee))) {
        break
      }
      const prop = memberName(callee)
      if (isGlobalNamed(callee.expression, 'Reflect')) {
        if (prop === 'construct' && args.length >= 2) {
          if (args.length > 2) {
            for (const extraArg of args.slice(2)) if (extraArg) extraVisited.push(extraArg)
          }
          const rawArgList = args[1]
          const argList = rawArgList ? unwrapExpression(rawArgList) : undefined
          if (rawArgList) collectCommaLefts(rawArgList, extraVisited)
          if (rawArgList && (!argList || !ts.isArrayLiteralExpression(argList))) {
            extraVisited.push(rawArgList)
          }
          if (args[0]) collectCommaLefts(args[0], extraVisited)
          callee = args[0] ? unwrapExpression(args[0]) : callee
          args = argList && ts.isArrayLiteralExpression(argList)
            ? expandArrayElements(argList.elements, extraVisited)
            : []
          continue
        }
        if (prop === 'apply' && args.length >= 3) {
          if (args[1]) extraVisited.push(args[1])
          const rawArgList = args[2]
          const argList = rawArgList ? unwrapExpression(rawArgList) : undefined
          if (rawArgList) collectCommaLefts(rawArgList, extraVisited)
          if (rawArgList && (!argList || !ts.isArrayLiteralExpression(argList))) {
            extraVisited.push(rawArgList)
          }
          if (args[0]) collectCommaLefts(args[0], extraVisited)
          callee = args[0] ? unwrapExpression(args[0]) : callee
          args = argList && ts.isArrayLiteralExpression(argList)
            ? expandArrayElements(argList.elements, extraVisited)
            : []
          continue
        }
        break
      }
      if (prop === 'call' || prop === 'bind') {
        collectCommaLefts(callee.expression, extraVisited)
        if (args.length && args[0]) extraVisited.push(args[0])
        callee = unwrapExpression(callee.expression)
        args = args.slice(1)
        continue
      }
      if (prop === 'apply') {
        collectCommaLefts(callee.expression, extraVisited)
        if (args.length && args[0]) extraVisited.push(args[0])
        const rawArgList = args[1]
        const argList = rawArgList ? unwrapExpression(rawArgList) : undefined
        if (rawArgList) collectCommaLefts(rawArgList, extraVisited)
        if (rawArgList && (!argList || !ts.isArrayLiteralExpression(argList))) {
          extraVisited.push(rawArgList)
        }
        callee = unwrapExpression(callee.expression)
        args = argList && ts.isArrayLiteralExpression(argList)
          ? expandArrayElements(argList.elements, extraVisited)
          : []
        continue
      }
      break
    }
    return { callee, args, extraVisited }
  }

  function factoryKindOfExpr(expr) {
    const node = unwrapExpression(expr)
    if (ts.isIdentifier(node)) {
      return FACTORY_KINDS.get(node.text) ?? factoryAliases.get(node.text)
    }
    if (ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node)) {
      const prop = memberName(node)
      if (!prop || prop === element) return undefined
      if (prop === 'createElement') {
        const obj = unwrapExpression(node.expression)
        if (ts.isIdentifier(obj) && obj.text === 'document') return undefined
      }
      return FACTORY_KINDS.get(prop)
    }
  }

  function elementCall(node) {
    if (!ts.isCallExpression(node)) return undefined
    const { callee, args, extraVisited } = unwrapInvocation(node)
    const kind = factoryKindOfExpr(callee)
    if (kind) return { kind, args, extraVisited }
  }

  function objectStaticCall(node, method) {
    if (!ts.isCallExpression(node)) return undefined
    const { callee, args } = unwrapInvocation(node)
    if ((ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee)) &&
        isGlobalNamed(callee.expression, 'Object') &&
        memberName(callee) === method) {
      return args
    }
  }

  function isObjectAssignCall(node) {
    return objectStaticCall(node, 'assign')
  }

  function keyExprNames(expr) {
    const branches = stringBranches(expr)
    if (branches === undefined) return { names: [], dynamic: true }
    const names = []
    let dynamic = false
    for (const branch of branches) {
      if (branch.includes(null)) {
        dynamic = true
      } else {
        names.push(branch.join(''))
      }
    }
    return { names, dynamic }
  }

  function propertyNames(nameNode) {
    if (ts.isIdentifier(nameNode) || ts.isStringLiteralLike(nameNode) || ts.isNumericLiteral(nameNode)) {
      return { names: [nameNode.text], dynamic: false }
    }
    if (ts.isComputedPropertyName(nameNode)) {
      return keyExprNames(nameNode.expression)
    }
    return { names: [], dynamic: false }
  }

  function descriptorValues(expr) {
    const node = ts.skipOuterExpressions(expr)
    if (ts.isObjectLiteralExpression(node)) {
      const out = []
      for (const prop of node.properties) {
        if (ts.isSpreadAssignment(prop)) {
          out.push(...descriptorValues(prop.expression))
          continue
        }
        const { names, dynamic } = propertyNames(prop.name)
        const isValue = names.includes('value') || dynamic
        const isGet = names.includes('get') || dynamic
        if (ts.isPropertyAssignment(prop)) {
          if (isValue) out.push(prop.initializer)
          if (isGet) out.push(...functionReturnExpressions(prop.initializer))
        } else if (ts.isMethodDeclaration(prop)) {
          if (isGet) out.push(...returnExpressions(prop.body))
        } else if (ts.isGetAccessorDeclaration(prop)) {
          if (isValue) out.push(...getterExpressions(prop))
          if (isGet) {
            for (const ret of getterExpressions(prop)) {
              out.push(...functionReturnExpressions(ret))
            }
          }
        }
      }
      return out
    }
    const assignArgs = isObjectAssignCall(node)
    if (assignArgs) {
      const out = []
      for (const arg of assignArgs) if (arg) out.push(...descriptorValues(arg))
      return out
    }
    if (ts.isConditionalExpression(node)) {
      return [...descriptorValues(node.whenTrue), ...descriptorValues(node.whenFalse)]
    }
    if (ts.isBinaryExpression(node)) {
      const op = node.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken || op === ts.SyntaxKind.CommaToken) {
        return descriptorValues(node.right)
      }
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        return [...descriptorValues(node.left), ...descriptorValues(node.right)]
      }
    }
    return []
  }

  function collectFactoryAliases(node) {
    if (ts.isImportDeclaration(node) &&
        ts.isStringLiteralLike(node.moduleSpecifier) &&
        REACT_MODULES.has(node.moduleSpecifier.text)) {
      const bindings = node.importClause?.namedBindings
      if (bindings && ts.isNamedImports(bindings)) {
        for (const spec of bindings.elements) {
          const imported = (spec.propertyName ?? spec.name).text
          const kind = FACTORY_KINDS.get(imported)
          if (kind) factoryAliases.set(spec.name.text, kind)
        }
      }
    } else if (ts.isVariableDeclaration(node) && node.initializer) {
      if (ts.isIdentifier(node.name)) {
        const kind = factoryKindOfExpr(node.initializer)
        if (kind) factoryAliases.set(node.name.text, kind)
      } else if (ts.isObjectBindingPattern(node.name)) {
        for (const binding of node.name.elements) {
          if (!ts.isIdentifier(binding.name)) continue
          const propKey = binding.propertyName
            ? (ts.isIdentifier(binding.propertyName) || ts.isStringLiteralLike(binding.propertyName)
                ? binding.propertyName.text
                : (ts.isComputedPropertyName(binding.propertyName)
                    ? staticString(binding.propertyName.expression)
                    : undefined))
            : binding.name.text
          const kind = propKey ? FACTORY_KINDS.get(propKey) : undefined
          if (kind) factoryAliases.set(binding.name.text, kind)
        }
      }
    }
    ts.forEachChild(node, collectFactoryAliases)
  }

  function stringBranches(expression, onExpr) {
    const node = ts.skipOuterExpressions(expression)
    const value = literal(node)
    if (value !== undefined) return [[value]]
    if (ts.isTaggedTemplateExpression(node) && isStringRaw(node.tag)) {
      if (onExpr) visitCommaLefts(node.tag, onExpr)
      const tpl = node.template
      if (ts.isNoSubstitutionTemplateLiteral(tpl)) {
        return [[tpl.rawText ?? tpl.text]]
      }
      if (ts.isTemplateExpression(tpl)) {
        const headText = tpl.head.rawText ?? tpl.head.text
        let branches = headText ? [[headText]] : [[]]
        for (const span of tpl.templateSpans) {
          const inner = stringBranches(span.expression, onExpr)
          if (inner !== undefined) {
            branches = concatBranches(branches, inner, node)
          } else {
            if (onExpr) onExpr(span.expression)
            branches = concatBranches(branches, [[null]], node)
          }
          const litText = span.literal.rawText ?? span.literal.text
          if (litText) {
            branches = concatBranches(branches, [[litText]], node)
          }
        }
        return branches.some((branch) => branch.length) ? branches : [[null]]
      }
    }
    if (ts.isCallExpression(node)) {
      const { callee, args, extraVisited } = unwrapInvocation(node)
      if (isGlobalNamed(callee, 'String') && args.length >= 1 && args[0]) {
        if (onExpr) {
          for (const extra of extraVisited) if (extra) onExpr(extra)
          for (const extraArg of args.slice(1)) if (extraArg) onExpr(extraArg)
        }
        return stringBranches(args[0], onExpr)
      }
    }
    if (ts.isTemplateExpression(node)) {
      let branches = node.head.text ? [[node.head.text]] : [[]]
      for (const span of node.templateSpans) {
        const inner = stringBranches(span.expression, onExpr)
        if (inner !== undefined) {
          branches = concatBranches(branches, inner, node)
        } else {
          if (onExpr) onExpr(span.expression)
          branches = concatBranches(branches, [[null]], node)
        }
        if (span.literal.text) {
          branches = concatBranches(branches, [[span.literal.text]], node)
        }
      }
      return branches.some((branch) => branch.length) ? branches : [[null]]
    }
    if (ts.isConditionalExpression(node)) {
      const whenTrue = stringBranches(node.whenTrue, onExpr)
      const whenFalse = stringBranches(node.whenFalse, onExpr)
      if (whenTrue === undefined && whenFalse === undefined) return undefined
      if (onExpr) onExpr(node.condition)
      const parts = []
      if (whenTrue !== undefined) parts.push(whenTrue)
      else {
        if (onExpr) onExpr(node.whenTrue)
        parts.push([[null]])
      }
      if (whenFalse !== undefined) parts.push(whenFalse)
      else {
        if (onExpr) onExpr(node.whenFalse)
        parts.push([[null]])
      }
      return unionBranches(parts, node)
    }
    if (ts.isBinaryExpression(node)) {
      const op = node.operatorToken.kind
      if (op === ts.SyntaxKind.CommaToken) {
        if (onExpr) onExpr(node.left)
        return stringBranches(node.right, onExpr)
      }
      if (op === ts.SyntaxKind.PlusToken) {
        const left = stringBranches(node.left, onExpr)
        const right = stringBranches(node.right, onExpr)
        if (left === undefined && right === undefined) return undefined
        let leftBranches
        if (left !== undefined) leftBranches = left
        else {
          if (onExpr) onExpr(node.left)
          leftBranches = [[null]]
        }
        let rightBranches
        if (right !== undefined) rightBranches = right
        else {
          if (onExpr) onExpr(node.right)
          rightBranches = [[null]]
        }
        return concatBranches(leftBranches, rightBranches, node)
      }
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) {
        const right = stringBranches(node.right, onExpr)
        if (right === undefined) return undefined
        if (onExpr) onExpr(node.left)
        return right
      }
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        const left = stringBranches(node.left, onExpr)
        const right = stringBranches(node.right, onExpr)
        if (left === undefined && right === undefined) return undefined
        const parts = []
        if (left !== undefined) parts.push(left)
        else {
          if (onExpr) onExpr(node.left)
          parts.push([[null]])
        }
        if (right !== undefined) parts.push(right)
        else {
          if (onExpr) onExpr(node.right)
          parts.push([[null]])
        }
        return unionBranches(parts, node)
      }
    }
  }

  function countRun(run) {
    let text = ''
    const ends = []
    for (const chunk of run) {
      text += chunk
      ends.push(text.length)
    }
    const found = new Map()
    function compare(start, end) {
      const raw = text.slice(start, end)
      const wording = raw.trim().replace(/\s+/g, ' ')
      if (words.has(wording)) {
        const first = start + raw.length - raw.trimStart().length
        const last = start + raw.trimEnd().length
        found.set(`${first}:${last}`, wording)
      }
    }
    // The same text may qualify both as an adjacent JSX run and as a
    // sentence. Its span within the run counts only once.
    ends.forEach((_, first) => {
      for (let last = first; last < ends.length; last++) {
        compare(first ? ends[first - 1] : 0, ends[last])
      }
    })
    const allStarts = new Set()
    const allStops = new Set()
    for (const { index, segment } of sentences.segment(text)) {
      allStarts.add(index)
      allStops.add(index + segment.length)
      for (const match of segment.matchAll(CLAUSE_SEP)) {
        allStops.add(index + match.index)
        allStarts.add(index + match.index + match[0].length)
      }
    }
    for (const start of allStarts) {
      for (const stop of allStops) {
        if (stop > start) compare(start, stop)
      }
    }
    const runCounts = new Map()
    for (const wording of found.values()) {
      runCounts.set(wording, (runCounts.get(wording) ?? 0) + 1)
    }
    return runCounts
  }

  function recordBranches(branches) {
    const merged = new Map()
    for (const chunks of branches) {
      const branchCounts = new Map()
      let group = []
      for (const chunk of [...chunks, null]) {
        if (chunk === null) {
          if (group.length) {
            for (const [wording, n] of countRun(group)) {
              branchCounts.set(wording, (branchCounts.get(wording) ?? 0) + n)
            }
          }
          group = []
        } else {
          group.push(chunk)
        }
      }
      for (const [wording, n] of branchCounts) {
        if (n > (merged.get(wording) ?? 0)) merged.set(wording, n)
      }
    }
    for (const [wording, n] of merged) {
      counts.set(wording, (counts.get(wording) ?? 0) + n)
    }
  }

  function recordHtmlPropValues(names, dynamic, values, propHtmlBranches) {
    if (!names.includes('__html') && !dynamic) return
    for (const valExpr of values) {
      if (!valExpr) continue
      const htmlBranches = stringBranches(valExpr)
      if (htmlBranches !== undefined) {
        const parsed = htmlBranches.map(htmlBranchToChunks)
        propHtmlBranches.push(parsed.map((p) => p.chunks))
        recordBranches(parsed.map((p) => p.attrChunks))
      }
    }
  }

  function collectHtmlProp(expr, propHtmlBranches) {
    const node = ts.skipOuterExpressions(expr)
    if (ts.isObjectLiteralExpression(node)) {
      for (const prop of node.properties) {
        if (ts.isSpreadAssignment(prop)) {
          collectHtmlProp(prop.expression, propHtmlBranches)
          continue
        }
        const values = ts.isPropertyAssignment(prop)
          ? [prop.initializer]
          : (ts.isGetAccessorDeclaration(prop) ? getterExpressions(prop) : undefined)
        if (!values) continue
        const { names, dynamic } = propertyNames(prop.name)
        recordHtmlPropValues(names, dynamic, values, propHtmlBranches)
      }
      return
    }
    const assignArgs = isObjectAssignCall(node)
    if (assignArgs) {
      for (const arg of assignArgs) if (arg) collectHtmlProp(arg, propHtmlBranches)
      return
    }
    const fromEntriesArgs = objectStaticCall(node, 'fromEntries')
    if (fromEntriesArgs && fromEntriesArgs[0]) {
      const entries = unwrapExpression(fromEntriesArgs[0])
      if (ts.isArrayLiteralExpression(entries)) {
        for (const entry of expandArrayElements(entries.elements, [])) {
          const entryNode = entry ? unwrapExpression(entry) : undefined
          if (entryNode && ts.isArrayLiteralExpression(entryNode)) {
            const pair = expandArrayElements(entryNode.elements, [])
            if (pair[0] && pair[1]) {
              const { names, dynamic } = keyExprNames(pair[0])
              recordHtmlPropValues(names, dynamic, [pair[1]], propHtmlBranches)
            }
          }
        }
      }
      return
    }
    const defineArgs = objectStaticCall(node, 'defineProperty')
    if (defineArgs && defineArgs.length >= 1) {
      if (defineArgs[0]) collectHtmlProp(defineArgs[0], propHtmlBranches)
      if (defineArgs[1] && defineArgs[2]) {
        const { names, dynamic } = keyExprNames(defineArgs[1])
        recordHtmlPropValues(names, dynamic, descriptorValues(defineArgs[2]), propHtmlBranches)
      }
      return
    }
    const definePropsArgs = objectStaticCall(node, 'defineProperties')
    if (definePropsArgs && definePropsArgs.length >= 1) {
      if (definePropsArgs[0]) collectHtmlProp(definePropsArgs[0], propHtmlBranches)
      if (definePropsArgs[1]) {
        const descs = unwrapExpression(definePropsArgs[1])
        if (ts.isObjectLiteralExpression(descs)) {
          for (const prop of descs.properties) {
            if (!ts.isPropertyAssignment(prop)) continue
            const { names, dynamic } = propertyNames(prop.name)
            recordHtmlPropValues(names, dynamic, descriptorValues(prop.initializer), propHtmlBranches)
          }
        }
      }
      return
    }
    if (ts.isConditionalExpression(node)) {
      collectHtmlProp(node.whenTrue, propHtmlBranches)
      collectHtmlProp(node.whenFalse, propHtmlBranches)
      return
    }
    if (ts.isBinaryExpression(node)) {
      const op = node.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken || op === ts.SyntaxKind.CommaToken) {
        collectHtmlProp(node.right, propHtmlBranches)
      } else if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        collectHtmlProp(node.left, propHtmlBranches)
        collectHtmlProp(node.right, propHtmlBranches)
      }
    }
  }

  function recordPropValues(names, dynamic, values, propChildren, propHtmlBranches) {
    let handledText = false
    let handledChild = false
    let handledHtml = false
    for (const key of names) {
      if (textAttributes.has(key) && !handledText) {
        handledText = true
        for (const valExpr of values) {
          if (!valExpr) continue
          const branches = stringBranches(valExpr)
          if (branches !== undefined) recordBranches(branches)
        }
      } else if (key === 'children' && !handledChild) {
        handledChild = true
        for (const valExpr of values) if (valExpr) propChildren.push(valExpr)
      } else if (key === 'dangerouslySetInnerHTML' && !handledHtml) {
        handledHtml = true
        for (const valExpr of values) if (valExpr) collectHtmlProp(valExpr, propHtmlBranches)
      }
    }
    if (dynamic) {
      if (!handledChild) {
        for (const valExpr of values) if (valExpr) propChildren.push(valExpr)
      }
      if (!handledHtml) {
        for (const valExpr of values) if (valExpr) collectHtmlProp(valExpr, propHtmlBranches)
      }
    }
  }

  function collectProps(expr, propChildren, propHtmlBranches) {
    const node = ts.skipOuterExpressions(expr)
    if (ts.isObjectLiteralExpression(node)) {
      for (const prop of node.properties) {
        if (ts.isSpreadAssignment(prop)) {
          collectProps(prop.expression, propChildren, propHtmlBranches)
          continue
        }
        const values = ts.isPropertyAssignment(prop)
          ? [prop.initializer]
          : (ts.isGetAccessorDeclaration(prop) ? getterExpressions(prop) : undefined)
        if (!values) continue
        const { names, dynamic } = propertyNames(prop.name)
        recordPropValues(names, dynamic, values, propChildren, propHtmlBranches)
      }
      return
    }
    const assignArgs = isObjectAssignCall(node)
    if (assignArgs) {
      for (const arg of assignArgs) if (arg) collectProps(arg, propChildren, propHtmlBranches)
      return
    }
    const fromEntriesArgs = objectStaticCall(node, 'fromEntries')
    if (fromEntriesArgs && fromEntriesArgs[0]) {
      const entries = unwrapExpression(fromEntriesArgs[0])
      if (ts.isArrayLiteralExpression(entries)) {
        for (const entry of expandArrayElements(entries.elements, [])) {
          const entryNode = entry ? unwrapExpression(entry) : undefined
          if (entryNode && ts.isArrayLiteralExpression(entryNode)) {
            const pair = expandArrayElements(entryNode.elements, [])
            if (pair[0] && pair[1]) {
              const { names, dynamic } = keyExprNames(pair[0])
              recordPropValues(names, dynamic, [pair[1]], propChildren, propHtmlBranches)
            }
          }
        }
      }
      return
    }
    const defineArgs = objectStaticCall(node, 'defineProperty')
    if (defineArgs && defineArgs.length >= 1) {
      if (defineArgs[0]) collectProps(defineArgs[0], propChildren, propHtmlBranches)
      if (defineArgs[1] && defineArgs[2]) {
        const { names, dynamic } = keyExprNames(defineArgs[1])
        recordPropValues(names, dynamic, descriptorValues(defineArgs[2]), propChildren, propHtmlBranches)
      }
      return
    }
    const definePropsArgs = objectStaticCall(node, 'defineProperties')
    if (definePropsArgs && definePropsArgs.length >= 1) {
      if (definePropsArgs[0]) collectProps(definePropsArgs[0], propChildren, propHtmlBranches)
      if (definePropsArgs[1]) {
        const descs = unwrapExpression(definePropsArgs[1])
        if (ts.isObjectLiteralExpression(descs)) {
          for (const prop of descs.properties) {
            if (!ts.isPropertyAssignment(prop)) continue
            const { names, dynamic } = propertyNames(prop.name)
            recordPropValues(names, dynamic, descriptorValues(prop.initializer), propChildren, propHtmlBranches)
          }
        }
      }
      return
    }
    if (ts.isConditionalExpression(node)) {
      collectProps(node.whenTrue, propChildren, propHtmlBranches)
      collectProps(node.whenFalse, propChildren, propHtmlBranches)
      return
    }
    if (ts.isBinaryExpression(node)) {
      const op = node.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken || op === ts.SyntaxKind.CommaToken) {
        collectProps(node.right, propChildren, propHtmlBranches)
      } else if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        collectProps(node.left, propChildren, propHtmlBranches)
        collectProps(node.right, propChildren, propHtmlBranches)
      }
    }
  }

  function resolveElementTag(expr) {
    const unwrapped = unwrapExpression(expr)
    const call = elementCall(unwrapped)
    if (!call) return undefined
    if (call.kind === 'cloneElement') {
      return call.args[0] ? resolveElementTag(call.args[0]) : undefined
    }
    return call.args[0]
  }

  function collectChild(expression) {
    const child = ts.skipOuterExpressions(expression)
    const call = elementCall(child)
    if (call) return collectElement(child, call)
    if (ts.isConditionalExpression(child)) {
      visit(child.condition)
      return unionBranches([collectChild(child.whenTrue), collectChild(child.whenFalse)], child)
    }
    if (ts.isBinaryExpression(child)) {
      const op = child.operatorToken.kind
      if (op === ts.SyntaxKind.CommaToken) {
        visit(child.left)
        return collectChild(child.right)
      }
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) {
        // The right operand contributes its text when the guard is true.
        visit(child.left)
        return collectChild(child.right)
      }
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        return unionBranches([collectChild(child.left), collectChild(child.right)], child)
      }
    }
    const branches = stringBranches(child, visit)
    if (branches !== undefined) return branches
    visit(child)
    return [[null]]
  }

  function tagInfo(tag) {
    if (!tag) return { isInline: false, isAllNone: false, isBr: false }
    const branches = stringBranches(tag)
    if (!branches || !branches.length) {
      return { isInline: false, isAllNone: false, isBr: false }
    }
    const names = []
    let hasDynamic = false
    for (const branch of branches) {
      if (branch.includes(null)) {
        hasDynamic = true
      } else {
        names.push(branch.join(''))
      }
    }
    if (!names.length) {
      return { isInline: false, isAllNone: false, isBr: false }
    }
    const displaysForTags = names.map((name) => displayOf(name))
    const isInline = displaysForTags.some((d) => isInlineDisplay(d))
    const isAllNone = !hasDynamic && displaysForTags.every((d) => d === 'none')
    const isBr = !hasDynamic && names.every((name) => name === 'br')
    return { isInline, isAllNone, isBr }
  }

  function collectElement(node, call) {
    const { kind, args, extraVisited } = call
    for (const extra of extraVisited) if (extra) visit(extra)
    let tag
    let props
    let children = []
    let extraArgs = []
    let baseEl
    if (kind === 'createElement') {
      ;[tag, props, ...children] = args
    } else if (kind === 'jsx') {
      ;[tag, props, ...extraArgs] = args
    } else if (kind === 'cloneElement') {
      ;[baseEl, props, ...children] = args
      tag = baseEl ? resolveElementTag(baseEl) : undefined
    }
    if (tag && kind !== 'cloneElement') visit(tag)
    const { isInline, isAllNone, isBr } = tagInfo(tag)
    if (isAllNone) {
      if (baseEl) visit(baseEl)
      if (props) visit(props)
      for (const arg of extraArgs) if (arg) visit(arg)
      for (const child of children) if (child) visit(child)
      return [[null]]
    }
    let baseBranches
    if (baseEl) {
      handledNodes.add(baseEl)
      baseBranches = collectChild(baseEl)
    }
    const propChildren = []
    const propHtmlBranches = []
    if (props) collectProps(props, propChildren, propHtmlBranches)
    const propChildBranches = []
    for (const propChild of propChildren) {
      handledNodes.add(propChild)
      const unwrappedChild = ts.skipOuterExpressions(propChild)
      if (kind === 'jsx' && ts.isArrayLiteralExpression(unwrappedChild)) {
        const spreadVisited = []
        const items = expandArrayElements(unwrappedChild.elements, spreadVisited)
        for (const extra of spreadVisited) if (extra) visit(extra)
        let joined = [[]]
        for (const item of items) {
          if (item) joined = concatBranches(joined, collectChild(item), unwrappedChild)
        }
        propChildBranches.push(joined)
      } else {
        propChildBranches.push(collectChild(propChild))
      }
    }
    // An inline event handler can supply the same refusal as a named one.
    if (props) visit(props)
    for (const arg of extraArgs) if (arg) visit(arg)
    if (isBr) {
      if (baseBranches !== undefined) recordBranches(baseBranches)
      for (const b of propChildBranches) recordBranches(b)
      for (const b of propHtmlBranches) recordBranches(b)
      return [[' ']]
    }
    let branches = [[]]
    if (children.length) {
      if (baseBranches !== undefined) recordBranches(baseBranches)
      for (const b of propChildBranches) recordBranches(b)
      for (const b of propHtmlBranches) recordBranches(b)
      for (const child of children) {
        if (child) branches = concatBranches(branches, collectChild(child), node)
      }
    } else if (propChildBranches.length || propHtmlBranches.length) {
      if (baseBranches !== undefined) recordBranches(baseBranches)
      const combined = [...propChildBranches, ...propHtmlBranches]
      branches = combined.length === 1 ? combined[0] : unionBranches(combined, node)
    } else if (baseBranches !== undefined) {
      branches = baseBranches
    }
    if (isInline || (tag && ts.isIdentifier(tag) && tag.text === fragment)) return branches
    recordBranches(branches)
    return [[null]]
  }

  function visit(node) {
    if (handledNodes.has(node)) return
    const call = elementCall(node)
    if (call) {
      recordBranches(collectElement(node, call))
      return
    }
    if (ts.isNewExpression(node) || ts.isCallExpression(node)) {
      const { callee, args } = unwrapInvocation(node)
      const name = calleeName(callee)
      const isError = name !== undefined && ERROR_NAMES.has(name)
      const isSetter = ts.isCallExpression(node) && name !== undefined && SETTER_NAMES.has(name)
      if ((isError || isSetter) && args.length) {
        const msgIndexes = name === 'AggregateError' ? [0, 1] : [0]
        for (const idx of msgIndexes) {
          if (idx < args.length && args[idx]) {
            const branches = stringBranches(args[idx])
            if (branches !== undefined) recordBranches(branches)
          }
        }
      }
    }
    ts.forEachChild(node, visit)
  }

  collectFactoryAliases(source)
  visit(source)
  return Object.fromEntries(counts)
}

console.log(JSON.stringify(Object.fromEntries(
  Object.entries(sources).map(([file, text]) => [file, scan(file, text)]),
)))
