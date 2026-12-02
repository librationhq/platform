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
const REACT_MODULES = new Set(['react', 'react/jsx-runtime', 'react/jsx-dev-runtime', 'react-dom'])
const FACTORY_KINDS = new Map([
  [element, 'createElement'],
  ['createElement', 'createElement'],
  ['jsx', 'jsx'],
  ['jsxs', 'jsx'],
  ['jsxDEV', 'jsx'],
  ['cloneElement', 'cloneElement'],
  ['createPortal', 'createPortal'],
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
const NON_PROSE_TAGS = new Set(['script', 'style'])
// Bounded list of pure display-formatting helpers used on runtime data in
// web/src/console/** screens. Any other CallExpression in a JSX child fails
// closed with file:line so unrecognized prose-bearing shapes cannot pass silently.
const BENIGN_CHILD_FORMATTERS = new Set([
  'clock',
  'age',
  'since',
  'chan',
  'sentence',
  'seatLabel',
  'ackState',
  'followUpKicker',
  'words',
  'CONFIRM',
])
const JSX_PRAGMA = /@jsx(?:Runtime|ImportSource|Frag)?(?=\s|$|\*)/i
const HTML_HOLE = '\uE000'
const CLAUSE_SEP = /[:;?!](?:\s+|$)|[—–·]\s*|\(\s*|\s*\)|“\s*|\s*”/g

function displayOf(tag) {
  if (typeof tag !== 'string') return undefined
  const lower = tag.toLowerCase()
  if (lower === 'dialog' || lower === 'title' || lower === 'head') return 'block'
  if (!displays.has(lower)) {
    let display
    if (/^[a-z][a-z0-9-]*$/.test(lower)) {
      try {
        display = window.getComputedStyle(window.document.createElement(lower)).display
      } catch {
        display = undefined
      }
    }
    displays.set(lower, display)
  }
  return displays.get(lower)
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

function collectMemberExtras(node, out) {
  if (!node) return
  if (ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node)) {
    collectCommaLefts(node.expression, out)
    const base = unwrapExpression(node.expression)
    if (ts.isPropertyAccessExpression(base) || ts.isElementAccessExpression(base)) {
      collectMemberExtras(base, out)
    } else if (!ts.isIdentifier(base)) {
      out.push(base)
    }
    if (ts.isElementAccessExpression(node) && node.argumentExpression) {
      out.push(node.argumentExpression)
    }
  }
}

function expandArrayElements(elements, extraVisited) {
  const out = []
  let hasDynamic = false
  for (const el of elements) {
    if (ts.isOmittedExpression(el)) {
      out.push(undefined)
    } else if (ts.isSpreadElement(el)) {
      collectCommaLefts(el.expression, extraVisited)
      const inner = unwrapExpression(el.expression)
      if (ts.isArrayLiteralExpression(inner)) {
        const sub = expandArrayElements(inner.elements, extraVisited)
        out.push(...sub.elements)
        if (sub.hasDynamic) hasDynamic = true
      } else {
        hasDynamic = true
        extraVisited.push(el.expression)
      }
    } else {
      out.push(el)
    }
  }
  return { elements: out, hasDynamic }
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

function isFunctionExpr(expr) {
  const fn = unwrapExpression(expr)
  return ts.isArrowFunction(fn) || ts.isFunctionExpression(fn)
}

function isNullishLiteral(expr) {
  const node = ts.skipOuterExpressions(expr)
  return (
    node.kind === ts.SyntaxKind.NullKeyword ||
    node.kind === ts.SyntaxKind.UndefinedKeyword ||
    (ts.isIdentifier(node) && node.text === 'undefined')
  )
}

function isBenignRuntimeLeaf(expr) {
  const node = ts.skipOuterExpressions(expr)
  if (
    node.kind === ts.SyntaxKind.NullKeyword ||
    node.kind === ts.SyntaxKind.UndefinedKeyword ||
    node.kind === ts.SyntaxKind.TrueKeyword ||
    node.kind === ts.SyntaxKind.FalseKeyword ||
    ts.isNumericLiteral(node) ||
    ts.isIdentifier(node)
  ) {
    return true
  }
  if (ts.isPropertyAccessExpression(node)) {
    return isBenignRuntimeLeaf(node.expression)
  }
  if (ts.isElementAccessExpression(node)) {
    return (
      isBenignRuntimeLeaf(node.expression) &&
      (!node.argumentExpression ||
        isBenignRuntimeLeaf(node.argumentExpression) ||
        ts.isStringLiteralLike(ts.skipOuterExpressions(node.argumentExpression)))
    )
  }
  return false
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
    if (NON_PROSE_TAGS.has(tag)) return
    if (tag === 'br') {
      chunks.push(' ')
      return
    }
    const display = displayOf(tag)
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
    const children = tag === 'template' && domNode.content ? domNode.content.childNodes : domNode.childNodes
    for (const child of children) walkDom(child)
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
  const reactNamespaces = new Set(['React', 'ReactDOM'])

  function failBudget(node, count) {
    const line = node ? source.getLineAndCharacterOfPosition(node.getStart(source)).line + 1 : 1
    throw new Error(
      `console_panel_text.cjs: ${file}:${line}: expression exceeds ${MAX_BRANCHES} text branches (${count}); simplify or split`,
    )
  }

  function failUnsupported(node, category, detail) {
    const line = node ? source.getLineAndCharacterOfPosition(node.getStart(source)).line + 1 : 1
    const kind = node ? ts.SyntaxKind[node.kind] : 'Unknown'
    const suffix = detail ? `: ${detail}` : ''
    throw new Error(
      `console_panel_text.cjs: ${file}:${line}: unsupported ${category} (${kind}${suffix}); ` +
        'placement reader fails closed on unrecognized prose-bearing shapes',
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
      if (
        ts.isIdentifier(obj) &&
        (obj.text === 'globalThis' || obj.text === 'window' || obj.text === 'self')
      ) {
        return memberName(node) === name
      }
    }
    return false
  }

  function isFunctionPrototypeMethod(expr) {
    const node = unwrapExpression(expr)
    if (!(ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node))) return undefined
    const method = memberName(node)
    if (method !== 'call' && method !== 'apply' && method !== 'bind') return undefined
    const proto = unwrapExpression(node.expression)
    if (
      (ts.isPropertyAccessExpression(proto) || ts.isElementAccessExpression(proto)) &&
      isGlobalNamed(proto.expression, 'Function') &&
      memberName(proto) === 'prototype'
    ) {
      return method
    }
    return undefined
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
    const initial = expandArrayElements(node.arguments ?? [], extraVisited)
    let args = initial.elements
    let hasDynamicArgs = initial.hasDynamic
    let isCall = ts.isCallExpression(node)

    function applyFnProto(method, receiver, restArgs) {
      if (receiver) collectCommaLefts(receiver, extraVisited)
      if (method === 'call' || method === 'bind') {
        if (restArgs.length && restArgs[0]) extraVisited.push(restArgs[0])
        callee = receiver ? unwrapExpression(receiver) : callee
        args = restArgs.slice(1)
        return
      }
      if (method === 'apply') {
        if (restArgs.length && restArgs[0]) extraVisited.push(restArgs[0])
        const rawArgList = restArgs[1]
        const argList = rawArgList ? unwrapExpression(rawArgList) : undefined
        if (rawArgList) collectCommaLefts(rawArgList, extraVisited)
        if (rawArgList && (!argList || !ts.isArrayLiteralExpression(argList))) {
          hasDynamicArgs = true
          extraVisited.push(rawArgList)
          callee = receiver ? unwrapExpression(receiver) : callee
          args = []
        } else {
          const expanded = argList
            ? expandArrayElements(argList.elements, extraVisited)
            : { elements: [], hasDynamic: false }
          if (expanded.hasDynamic) hasDynamicArgs = true
          callee = receiver ? unwrapExpression(receiver) : callee
          args = expanded.elements
        }
      }
    }

    let guard = 0
    while (guard++ < 32) {
      // Unwrap chained `.bind(...)` calls on BOTH CallExpression and NewExpression:
      // e.g. `createElement.bind(null, 'p')(...)`, `new (Error.bind(null))('...')`,
      // and `Function.prototype.bind.call(createElement, null, 'p')(...)`.
      if (ts.isCallExpression(callee)) {
        const innerExpr = unwrapExpression(callee.expression)
        if (ts.isPropertyAccessExpression(innerExpr) || ts.isElementAccessExpression(innerExpr)) {
          const innerProp = memberName(innerExpr)
          if (innerProp === 'bind') {
            collectCommaLefts(callee.expression, extraVisited)
            collectMemberExtras(innerExpr, extraVisited)
            const bindExpanded = expandArrayElements(callee.arguments ?? [], extraVisited)
            if (bindExpanded.hasDynamic) hasDynamicArgs = true
            const bindArgs = bindExpanded.elements
            if (bindArgs.length && bindArgs[0]) extraVisited.push(bindArgs[0])
            args = [...bindArgs.slice(1), ...args]
            callee = unwrapExpression(innerExpr.expression)
            isCall = true
            continue
          }
          if (isGlobalNamed(innerExpr.expression, 'Reflect') && innerProp === 'apply') {
            const reflExpanded = expandArrayElements(callee.arguments ?? [], extraVisited)
            if (reflExpanded.hasDynamic) hasDynamicArgs = true
            const reflArgs = reflExpanded.elements
            if (reflArgs.length >= 3 && isFunctionPrototypeMethod(reflArgs[0]) === 'bind') {
              collectCommaLefts(callee.expression, extraVisited)
              collectMemberExtras(innerExpr, extraVisited)
              const targetFn = reflArgs[1]
              const rawList = reflArgs[2]
              const listNode = rawList ? unwrapExpression(rawList) : undefined
              if (rawList) collectCommaLefts(rawList, extraVisited)
              let boundArgs
              if (rawList && (!listNode || !ts.isArrayLiteralExpression(listNode))) {
                hasDynamicArgs = true
                extraVisited.push(rawList)
                boundArgs = []
              } else {
                const exp = listNode
                  ? expandArrayElements(listNode.elements, extraVisited)
                  : { elements: [], hasDynamic: false }
                if (exp.hasDynamic) hasDynamicArgs = true
                if (exp.elements[0]) extraVisited.push(exp.elements[0])
                boundArgs = exp.elements.slice(1)
              }
              if (targetFn) collectCommaLefts(targetFn, extraVisited)
              callee = targetFn ? unwrapExpression(targetFn) : callee
              args = [...boundArgs, ...args]
              isCall = true
              continue
            }
          }
          const fnProtoMethod = isFunctionPrototypeMethod(innerExpr.expression)
          if (fnProtoMethod === 'bind' && (innerProp === 'call' || innerProp === 'apply')) {
            collectCommaLefts(callee.expression, extraVisited)
            collectMemberExtras(innerExpr, extraVisited)
            const outerExpanded = expandArrayElements(callee.arguments ?? [], extraVisited)
            if (outerExpanded.hasDynamic) hasDynamicArgs = true
            const outerArgs = outerExpanded.elements
            const targetFn = outerArgs[0]
            let boundArgs
            if (innerProp === 'call') {
              if (outerArgs[1]) extraVisited.push(outerArgs[1])
              boundArgs = outerArgs.slice(2)
            } else {
              const rawList = outerArgs[1]
              const listNode = rawList ? unwrapExpression(rawList) : undefined
              if (rawList) collectCommaLefts(rawList, extraVisited)
              if (rawList && (!listNode || !ts.isArrayLiteralExpression(listNode))) {
                hasDynamicArgs = true
                extraVisited.push(rawList)
                boundArgs = []
              } else {
                const exp = listNode
                  ? expandArrayElements(listNode.elements, extraVisited)
                  : { elements: [], hasDynamic: false }
                if (exp.hasDynamic) hasDynamicArgs = true
                if (exp.elements[0]) extraVisited.push(exp.elements[0])
                boundArgs = exp.elements.slice(1)
              }
            }
            if (targetFn) collectCommaLefts(targetFn, extraVisited)
            callee = targetFn ? unwrapExpression(targetFn) : callee
            args = [...boundArgs, ...args]
            isCall = true
            continue
          }
        }
        break
      }

      if (!isCall) break
      if (!(ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee))) {
        break
      }

      const prop = memberName(callee)
      if (isGlobalNamed(callee.expression, 'Reflect')) {
        collectMemberExtras(callee, extraVisited)
        if (prop === 'construct' && args.length >= 2) {
          if (args.length > 2) {
            for (const extraArg of args.slice(2)) if (extraArg) extraVisited.push(extraArg)
          }
          const rawArgList = args[1]
          const argList = rawArgList ? unwrapExpression(rawArgList) : undefined
          if (rawArgList) collectCommaLefts(rawArgList, extraVisited)
          if (rawArgList && (!argList || !ts.isArrayLiteralExpression(argList))) {
            hasDynamicArgs = true
            extraVisited.push(rawArgList)
          }
          if (args[0]) collectCommaLefts(args[0], extraVisited)
          callee = args[0] ? unwrapExpression(args[0]) : callee
          if (argList && ts.isArrayLiteralExpression(argList)) {
            const expanded = expandArrayElements(argList.elements, extraVisited)
            if (expanded.hasDynamic) hasDynamicArgs = true
            args = expanded.elements
          } else {
            args = []
          }
          continue
        }
        if (prop === 'apply' && args.length >= 3) {
          const fnProto = isFunctionPrototypeMethod(args[0])
          if (fnProto) {
            const receiver = args[1]
            const rawArgList = args[2]
            const argList = rawArgList ? unwrapExpression(rawArgList) : undefined
            if (rawArgList) collectCommaLefts(rawArgList, extraVisited)
            if (rawArgList && (!argList || !ts.isArrayLiteralExpression(argList))) {
              hasDynamicArgs = true
              extraVisited.push(rawArgList)
              callee = receiver ? unwrapExpression(receiver) : callee
              args = []
            } else {
              const exp = argList
                ? expandArrayElements(argList.elements, extraVisited)
                : { elements: [], hasDynamic: false }
              if (exp.hasDynamic) hasDynamicArgs = true
              applyFnProto(fnProto, receiver, exp.elements)
            }
            continue
          }
          if (args[1]) extraVisited.push(args[1])
          const rawArgList = args[2]
          const argList = rawArgList ? unwrapExpression(rawArgList) : undefined
          if (rawArgList) collectCommaLefts(rawArgList, extraVisited)
          if (rawArgList && (!argList || !ts.isArrayLiteralExpression(argList))) {
            hasDynamicArgs = true
            extraVisited.push(rawArgList)
          }
          if (args[0]) collectCommaLefts(args[0], extraVisited)
          callee = args[0] ? unwrapExpression(args[0]) : callee
          if (argList && ts.isArrayLiteralExpression(argList)) {
            const expanded = expandArrayElements(argList.elements, extraVisited)
            if (expanded.hasDynamic) hasDynamicArgs = true
            args = expanded.elements
          } else {
            args = []
          }
          continue
        }
        break
      }

      const fnProto = isFunctionPrototypeMethod(callee.expression)
      if (fnProto && (prop === 'call' || prop === 'apply')) {
        collectMemberExtras(callee, extraVisited)
        const receiver = args[0]
        if (prop === 'call') {
          applyFnProto(fnProto, receiver, args.slice(1))
          continue
        }
        if (prop === 'apply') {
          const rawArgList = args[1]
          const argList = rawArgList ? unwrapExpression(rawArgList) : undefined
          if (rawArgList) collectCommaLefts(rawArgList, extraVisited)
          if (rawArgList && (!argList || !ts.isArrayLiteralExpression(argList))) {
            hasDynamicArgs = true
            extraVisited.push(rawArgList)
            callee = receiver ? unwrapExpression(receiver) : callee
            args = []
          } else {
            const exp = argList
              ? expandArrayElements(argList.elements, extraVisited)
              : { elements: [], hasDynamic: false }
            if (exp.hasDynamic) hasDynamicArgs = true
            applyFnProto(fnProto, receiver, exp.elements)
          }
          continue
        }
      }

      if (prop === 'call' || prop === 'bind') {
        collectMemberExtras(callee, extraVisited)
        if (args.length && args[0]) extraVisited.push(args[0])
        callee = unwrapExpression(callee.expression)
        args = args.slice(1)
        continue
      }

      if (prop === 'apply') {
        collectMemberExtras(callee, extraVisited)
        if (args.length && args[0]) extraVisited.push(args[0])
        const rawArgList = args[1]
        const argList = rawArgList ? unwrapExpression(rawArgList) : undefined
        if (rawArgList) collectCommaLefts(rawArgList, extraVisited)
        if (rawArgList && (!argList || !ts.isArrayLiteralExpression(argList))) {
          hasDynamicArgs = true
          extraVisited.push(rawArgList)
        }
        callee = unwrapExpression(callee.expression)
        if (argList && ts.isArrayLiteralExpression(argList)) {
          const expanded = expandArrayElements(argList.elements, extraVisited)
          if (expanded.hasDynamic) hasDynamicArgs = true
          args = expanded.elements
        } else {
          args = []
        }
        continue
      }

      break
    }

    collectMemberExtras(callee, extraVisited)
    return { callee, args, extraVisited, hasDynamicArgs }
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
    const { callee, args, extraVisited, hasDynamicArgs } = unwrapInvocation(node)
    const kind = factoryKindOfExpr(callee)
    if (kind) {
      if (hasDynamicArgs) failUnsupported(node, 'dynamic argument spread or apply', kind)
      return { kind, args, extraVisited }
    }
  }

  function objectStaticCall(node, method) {
    if (!ts.isCallExpression(node)) return undefined
    const { callee, args, hasDynamicArgs } = unwrapInvocation(node)
    if (
      (ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee)) &&
      isGlobalNamed(callee.expression, 'Object') &&
      memberName(callee) === method
    ) {
      if (hasDynamicArgs) failUnsupported(node, `dynamic argument spread or apply in Object.${method}`)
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

  function descriptorValues(expr, strict) {
    const node = ts.skipOuterExpressions(expr)
    if (ts.isObjectLiteralExpression(node)) {
      const out = []
      for (const prop of node.properties) {
        if (ts.isSpreadAssignment(prop)) {
          out.push(...descriptorValues(prop.expression, strict))
          continue
        }
        const { names, dynamic } = propertyNames(prop.name)
        const isValue = names.includes('value') || dynamic
        const isGet = names.includes('get') || dynamic
        if (ts.isPropertyAssignment(prop)) {
          if (isValue) out.push(prop.initializer)
          if (isGet) {
            if (!isFunctionExpr(prop.initializer) && strict) {
              failUnsupported(prop.initializer, 'property descriptor getter')
            }
            out.push(...functionReturnExpressions(prop.initializer))
          }
        } else if (ts.isShorthandPropertyAssignment(prop)) {
          if (isValue) out.push(prop.name)
          if (isGet && strict) failUnsupported(prop, 'shorthand descriptor getter')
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
      for (const arg of assignArgs) if (arg) out.push(...descriptorValues(arg, strict))
      return out
    }
    if (ts.isConditionalExpression(node)) {
      return [...descriptorValues(node.whenTrue, strict), ...descriptorValues(node.whenFalse, strict)]
    }
    if (ts.isBinaryExpression(node)) {
      const op = node.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken || op === ts.SyntaxKind.CommaToken) {
        return descriptorValues(node.right, strict)
      }
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        return [...descriptorValues(node.left, strict), ...descriptorValues(node.right, strict)]
      }
    }
    if (strict) failUnsupported(node, 'property descriptor expression')
    return []
  }

  function collectDescriptorMap(expr, recordFn, strict) {
    const node = ts.skipOuterExpressions(expr)
    if (isNullishLiteral(node)) return
    if (ts.isObjectLiteralExpression(node)) {
      for (const prop of node.properties) {
        if (ts.isSpreadAssignment(prop)) {
          collectDescriptorMap(prop.expression, recordFn, strict)
          continue
        }
        const { names, dynamic } = propertyNames(prop.name)
        if (ts.isPropertyAssignment(prop)) {
          recordFn(names, dynamic, descriptorValues(prop.initializer, strict))
        } else if (ts.isGetAccessorDeclaration(prop)) {
          const vals = []
          for (const ret of getterExpressions(prop)) {
            vals.push(...descriptorValues(ret, strict))
          }
          recordFn(names, dynamic, vals)
        } else if (strict) {
          failUnsupported(prop, 'descriptor map property')
        }
      }
      return
    }
    const assignArgs = isObjectAssignCall(node)
    if (assignArgs) {
      for (const arg of assignArgs) if (arg) collectDescriptorMap(arg, recordFn, strict)
      return
    }
    if (ts.isConditionalExpression(node)) {
      collectDescriptorMap(node.whenTrue, recordFn, strict)
      collectDescriptorMap(node.whenFalse, recordFn, strict)
      return
    }
    if (ts.isBinaryExpression(node)) {
      const op = node.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken || op === ts.SyntaxKind.CommaToken) {
        collectDescriptorMap(node.right, recordFn, strict)
        return
      }
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        collectDescriptorMap(node.left, recordFn, strict)
        collectDescriptorMap(node.right, recordFn, strict)
        return
      }
    }
    if (strict) failUnsupported(node, 'descriptor map expression')
  }

  function extractFromEntriesList(arg, strict) {
    const unwrapped = unwrapExpression(arg)
    if (ts.isArrayLiteralExpression(unwrapped)) {
      const exp = expandArrayElements(unwrapped.elements, [])
      if (exp.hasDynamic && strict) failUnsupported(arg, 'dynamic spread in Object.fromEntries')
      return exp.elements
    }
    if (ts.isNewExpression(unwrapped) && isGlobalNamed(unwrapped.expression, 'Map')) {
      const mapArgs = unwrapped.arguments ?? []
      if (mapArgs.length === 0) return []
      const inner = unwrapExpression(mapArgs[0])
      if (ts.isArrayLiteralExpression(inner)) {
        const exp = expandArrayElements(inner.elements, [])
        if (exp.hasDynamic && strict) failUnsupported(mapArgs[0], 'dynamic spread in Map entries')
        return exp.elements
      }
    }
    if (strict) failUnsupported(arg, 'Object.fromEntries iterable')
    return undefined
  }

  function collectFactoryAliases(node) {
    if (
      ts.isImportDeclaration(node) &&
      ts.isStringLiteralLike(node.moduleSpecifier) &&
      REACT_MODULES.has(node.moduleSpecifier.text)
    ) {
      if (node.importClause?.name) {
        reactNamespaces.add(node.importClause.name.text)
      }
      const bindings = node.importClause?.namedBindings
      if (bindings && ts.isNamespaceImport(bindings)) {
        reactNamespaces.add(bindings.name.text)
      } else if (bindings && ts.isNamedImports(bindings)) {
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
            ? ts.isIdentifier(binding.propertyName) || ts.isStringLiteralLike(binding.propertyName)
              ? binding.propertyName.text
              : ts.isComputedPropertyName(binding.propertyName)
                ? staticString(binding.propertyName.expression)
                : undefined
            : binding.name.text
          const kind = propKey ? FACTORY_KINDS.get(propKey) : undefined
          if (kind) factoryAliases.set(binding.name.text, kind)
        }
      }
    }
    ts.forEachChild(node, collectFactoryAliases)
  }

  function isBenignEmbeddedHole(expr) {
    const node = ts.skipOuterExpressions(expr)
    if (isBenignRuntimeLeaf(node)) return true
    if (ts.isConditionalExpression(node)) {
      return isBenignEmbeddedHole(node.whenTrue) && isBenignEmbeddedHole(node.whenFalse)
    }
    if (ts.isBinaryExpression(node)) {
      const op = node.operatorToken.kind
      if (
        op === ts.SyntaxKind.BarBarToken ||
        op === ts.SyntaxKind.QuestionQuestionToken ||
        op === ts.SyntaxKind.PlusToken
      ) {
        return isBenignEmbeddedHole(node.left) && isBenignEmbeddedHole(node.right)
      }
      if (op === ts.SyntaxKind.AmpersandAmpersandToken || op === ts.SyntaxKind.CommaToken) {
        return isBenignEmbeddedHole(node.right)
      }
    }
    if (ts.isCallExpression(node)) {
      const { callee, args, hasDynamicArgs } = unwrapInvocation(node)
      if (hasDynamicArgs) return false
      if (ts.isIdentifier(callee) && BENIGN_CHILD_FORMATTERS.has(callee.text)) return true
      if (
        (ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee)) &&
        memberName(callee) === 'join' &&
        isBenignRuntimeLeaf(callee.expression) &&
        (args.length === 0 || !args[0] || stringBranches(args[0]) !== undefined || isBenignRuntimeLeaf(args[0]))
      ) {
        return true
      }
    }
    return false
  }

  function stringBranches(expression, onExpr, strict = false) {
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
          const inner = stringBranches(span.expression, onExpr, strict)
          if (inner !== undefined) {
            branches = concatBranches(branches, inner, node)
          } else {
            if (strict && !isBenignEmbeddedHole(span.expression)) {
              failUnsupported(span.expression, 'embedded template expression')
            }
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
      const { callee, args, extraVisited, hasDynamicArgs } = unwrapInvocation(node)
      if (isGlobalNamed(callee, 'String')) {
        if (hasDynamicArgs) failUnsupported(node, 'dynamic argument spread or apply in String()')
        if (args.length >= 1 && args[0]) {
          if (onExpr) {
            for (const extra of extraVisited) if (extra) onExpr(extra)
            for (const extraArg of args.slice(1)) if (extraArg) onExpr(extraArg)
          }
          return stringBranches(args[0], onExpr, strict)
        }
      }
      if (ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee)) {
        const method = memberName(callee)
        if (method === 'join') {
          const recv = unwrapExpression(callee.expression)
          if (ts.isArrayLiteralExpression(recv)) {
            if (hasDynamicArgs) failUnsupported(node, 'dynamic argument spread in .join()')
            const expVisited = []
            const exp = expandArrayElements(recv.elements, expVisited)
            if (exp.hasDynamic) failUnsupported(recv, 'dynamic spread in array literal .join()')
            const sepBranches =
              args.length === 0 || (args[0] && isNullishLiteral(args[0]))
                ? [[',']]
                : args[0]
                  ? stringBranches(args[0], onExpr, strict)
                  : [[',']]
            if (sepBranches !== undefined) {
              if (onExpr) {
                for (const extra of [...extraVisited, ...expVisited]) if (extra) onExpr(extra)
              }
              let joined = [[]]
              for (let i = 0; i < exp.elements.length; i++) {
                if (i > 0) joined = concatBranches(joined, sepBranches, node)
                const item = exp.elements[i]
                if (!item || isNullishLiteral(item)) continue
                const itemBranches = stringBranches(item, onExpr, strict)
                if (itemBranches !== undefined) {
                  joined = concatBranches(joined, itemBranches, node)
                } else {
                  if (strict && !isBenignEmbeddedHole(item)) {
                    failUnsupported(item, 'embedded array .join() item')
                  }
                  if (onExpr) onExpr(item)
                  joined = concatBranches(joined, [[null]], node)
                }
              }
              return joined.some((b) => b.length) ? joined : [['']]
            }
          }
        } else if (method === 'concat') {
          const recvBranches = stringBranches(callee.expression, onExpr, strict)
          if (recvBranches !== undefined) {
            if (hasDynamicArgs) failUnsupported(node, 'dynamic argument spread in .concat()')
            if (onExpr) {
              for (const extra of extraVisited) if (extra) onExpr(extra)
            }
            let joined = recvBranches
            for (const arg of args) {
              if (!arg) continue
              const argBranches = stringBranches(arg, onExpr, strict)
              if (argBranches !== undefined) {
                joined = concatBranches(joined, argBranches, node)
              } else if (isBenignEmbeddedHole(arg)) {
                joined = concatBranches(joined, [[null]], node)
              } else {
                failUnsupported(arg, 'String.prototype.concat argument')
              }
            }
            return joined
          }
        }
      }
    }
    if (ts.isTemplateExpression(node)) {
      let branches = node.head.text ? [[node.head.text]] : [[]]
      for (const span of node.templateSpans) {
        const inner = stringBranches(span.expression, onExpr, strict)
        if (inner !== undefined) {
          branches = concatBranches(branches, inner, node)
        } else {
          if (strict && !isBenignEmbeddedHole(span.expression)) {
            failUnsupported(span.expression, 'embedded template expression')
          }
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
      const whenTrue = stringBranches(node.whenTrue, onExpr, strict)
      const whenFalse = stringBranches(node.whenFalse, onExpr, strict)
      if (whenTrue === undefined && whenFalse === undefined) return undefined
      if (onExpr) onExpr(node.condition)
      const parts = []
      if (whenTrue !== undefined) parts.push(whenTrue)
      else {
        if (strict && !isBenignEmbeddedHole(node.whenTrue)) {
          failUnsupported(node.whenTrue, 'conditional prose branch')
        }
        if (onExpr) onExpr(node.whenTrue)
        parts.push([[null]])
      }
      if (whenFalse !== undefined) parts.push(whenFalse)
      else {
        if (strict && !isBenignEmbeddedHole(node.whenFalse)) {
          failUnsupported(node.whenFalse, 'conditional prose branch')
        }
        if (onExpr) onExpr(node.whenFalse)
        parts.push([[null]])
      }
      return unionBranches(parts, node)
    }
    if (ts.isBinaryExpression(node)) {
      const op = node.operatorToken.kind
      if (op === ts.SyntaxKind.CommaToken) {
        if (onExpr) onExpr(node.left)
        return stringBranches(node.right, onExpr, strict)
      }
      if (op === ts.SyntaxKind.PlusToken) {
        const left = stringBranches(node.left, onExpr, strict)
        const right = stringBranches(node.right, onExpr, strict)
        if (left === undefined && right === undefined) return undefined
        let leftBranches
        if (left !== undefined) leftBranches = left
        else {
          if (strict && !isBenignEmbeddedHole(node.left)) {
            failUnsupported(node.left, 'string concatenation operand')
          }
          if (onExpr) onExpr(node.left)
          leftBranches = [[null]]
        }
        let rightBranches
        if (right !== undefined) rightBranches = right
        else {
          if (strict && !isBenignEmbeddedHole(node.right)) {
            failUnsupported(node.right, 'string concatenation operand')
          }
          if (onExpr) onExpr(node.right)
          rightBranches = [[null]]
        }
        return concatBranches(leftBranches, rightBranches, node)
      }
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) {
        const right = stringBranches(node.right, onExpr, strict)
        if (right === undefined) return undefined
        if (onExpr) onExpr(node.left)
        return right
      }
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        const left = stringBranches(node.left, onExpr, strict)
        const right = stringBranches(node.right, onExpr, strict)
        if (left === undefined && right === undefined) return undefined
        const parts = []
        if (left !== undefined) parts.push(left)
        else {
          if (strict && !isBenignEmbeddedHole(node.left)) {
            failUnsupported(node.left, 'fallback prose operand')
          }
          if (onExpr) onExpr(node.left)
          parts.push([[null]])
        }
        if (right !== undefined) parts.push(right)
        else {
          if (strict && !isBenignEmbeddedHole(node.right)) {
            failUnsupported(node.right, 'fallback prose operand')
          }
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

  function recordHtmlStringValue(valExpr, propHtmlBranches, strict, label) {
    if (!valExpr || isNullishLiteral(valExpr)) return
    const htmlBranches = stringBranches(valExpr, undefined, strict)
    if (htmlBranches !== undefined) {
      const parsed = htmlBranches.map(htmlBranchToChunks)
      propHtmlBranches.push(parsed.map((p) => p.chunks))
      recordBranches(parsed.map((p) => p.attrChunks))
      return
    }
    if (strict) failUnsupported(valExpr, label)
  }

  function recordHtmlPropValues(names, dynamic, values, propHtmlBranches, strict) {
    if (!names.includes('__html') && !dynamic) return
    for (const valExpr of values) {
      recordHtmlStringValue(valExpr, propHtmlBranches, strict, 'dangerouslySetInnerHTML.__html expression')
    }
  }

  function collectHtmlProp(expr, propHtmlBranches, strict = true) {
    const node = ts.skipOuterExpressions(expr)
    if (isNullishLiteral(node)) return
    if (ts.isObjectLiteralExpression(node)) {
      for (const prop of node.properties) {
        if (ts.isSpreadAssignment(prop)) {
          collectHtmlProp(prop.expression, propHtmlBranches, strict)
          continue
        }
        const values = ts.isPropertyAssignment(prop)
          ? [prop.initializer]
          : ts.isShorthandPropertyAssignment(prop)
            ? [prop.name]
            : ts.isGetAccessorDeclaration(prop)
              ? getterExpressions(prop)
              : undefined
        if (!values) {
          if (strict) failUnsupported(prop, 'dangerouslySetInnerHTML property')
          continue
        }
        const { names, dynamic } = propertyNames(prop.name)
        recordHtmlPropValues(names, dynamic, values, propHtmlBranches, strict)
      }
      return
    }
    const assignArgs = isObjectAssignCall(node)
    if (assignArgs) {
      for (const arg of assignArgs) if (arg) collectHtmlProp(arg, propHtmlBranches, strict)
      return
    }
    const fromEntriesArgs = objectStaticCall(node, 'fromEntries')
    if (fromEntriesArgs && fromEntriesArgs[0]) {
      const entries = extractFromEntriesList(fromEntriesArgs[0], strict)
      if (entries) {
        for (const entry of entries) {
          const entryNode = entry ? unwrapExpression(entry) : undefined
          if (entryNode && ts.isArrayLiteralExpression(entryNode)) {
            const pairExp = expandArrayElements(entryNode.elements, [])
            if (pairExp.hasDynamic && strict) failUnsupported(entryNode, 'dynamic spread in entry pair')
            const pair = pairExp.elements
            if (pair[0] && pair[1]) {
              const { names, dynamic } = keyExprNames(pair[0])
              recordHtmlPropValues(names, dynamic, [pair[1]], propHtmlBranches, strict)
            }
          } else if (strict && entry) {
            failUnsupported(entry, 'Object.fromEntries entry')
          }
        }
      }
      return
    }
    const defineArgs = objectStaticCall(node, 'defineProperty')
    if (defineArgs && defineArgs.length >= 1) {
      if (defineArgs[0]) collectHtmlProp(defineArgs[0], propHtmlBranches, strict)
      if (defineArgs[1] && defineArgs[2]) {
        const { names, dynamic } = keyExprNames(defineArgs[1])
        recordHtmlPropValues(names, dynamic, descriptorValues(defineArgs[2], strict), propHtmlBranches, strict)
      } else if (strict) {
        failUnsupported(node, 'Object.defineProperty call')
      }
      return
    }
    const definePropsArgs = objectStaticCall(node, 'defineProperties')
    if (definePropsArgs && definePropsArgs.length >= 1) {
      if (definePropsArgs[0]) collectHtmlProp(definePropsArgs[0], propHtmlBranches, strict)
      if (definePropsArgs[1]) {
        collectDescriptorMap(
          definePropsArgs[1],
          (names, dynamic, vals) => recordHtmlPropValues(names, dynamic, vals, propHtmlBranches, strict),
          strict,
        )
      }
      return
    }
    const createArgs = objectStaticCall(node, 'create')
    if (createArgs) {
      if (createArgs[1]) {
        collectDescriptorMap(
          createArgs[1],
          (names, dynamic, vals) => recordHtmlPropValues(names, dynamic, vals, propHtmlBranches, strict),
          strict,
        )
      }
      return
    }
    if (ts.isConditionalExpression(node)) {
      collectHtmlProp(node.whenTrue, propHtmlBranches, strict)
      collectHtmlProp(node.whenFalse, propHtmlBranches, strict)
      return
    }
    if (ts.isBinaryExpression(node)) {
      const op = node.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken || op === ts.SyntaxKind.CommaToken) {
        collectHtmlProp(node.right, propHtmlBranches, strict)
        return
      }
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        collectHtmlProp(node.left, propHtmlBranches, strict)
        collectHtmlProp(node.right, propHtmlBranches, strict)
        return
      }
    }
    if (strict) failUnsupported(node, 'dangerouslySetInnerHTML expression')
  }

  function recordPropValues(names, dynamic, values, propChildren, propHtmlBranches) {
    let handledText = false
    let handledChild = false
    let handledHtml = false
    let handledSrcDoc = false
    for (const key of names) {
      if (textAttributes.has(key) && !handledText) {
        handledText = true
        for (const valExpr of values) {
          if (!valExpr || isNullishLiteral(valExpr)) continue
          const branches = stringBranches(valExpr, undefined, true)
          if (branches !== undefined) {
            recordBranches(branches)
          } else if (!isBenignRuntimeLeaf(valExpr)) {
            failUnsupported(valExpr, `text attribute '${key}'`)
          }
        }
      } else if (key === 'children' && !handledChild) {
        handledChild = true
        for (const valExpr of values) if (valExpr) propChildren.push(valExpr)
      } else if (key === 'dangerouslySetInnerHTML' && !handledHtml) {
        handledHtml = true
        for (const valExpr of values) if (valExpr) collectHtmlProp(valExpr, propHtmlBranches, true)
      } else if (key.toLowerCase() === 'srcdoc' && !handledSrcDoc) {
        handledSrcDoc = true
        for (const valExpr of values) {
          recordHtmlStringValue(valExpr, propHtmlBranches, true, "HTML attribute 'srcDoc'")
        }
      }
    }
    if (dynamic) {
      for (const valExpr of values) {
        if (!valExpr) continue
        if (isFunctionExpr(valExpr)) {
          // A dynamic-key event/ref handler: let visit(props) scan its body.
          continue
        }
        if (!handledChild) propChildren.push(valExpr)
        if (!handledHtml) collectHtmlProp(valExpr, propHtmlBranches, false)
      }
    }
  }

  function collectProps(expr, propChildren, propHtmlBranches) {
    const node = ts.skipOuterExpressions(expr)
    if (isNullishLiteral(node)) return
    if (ts.isObjectLiteralExpression(node)) {
      for (const prop of node.properties) {
        if (ts.isSpreadAssignment(prop)) {
          collectProps(prop.expression, propChildren, propHtmlBranches)
          continue
        }
        const values = ts.isPropertyAssignment(prop)
          ? [prop.initializer]
          : ts.isShorthandPropertyAssignment(prop)
            ? [prop.name]
            : ts.isGetAccessorDeclaration(prop)
              ? getterExpressions(prop)
              : undefined
        if (!values) {
          const { names, dynamic } = propertyNames(prop.name)
          const proseKey =
            dynamic ||
            names.some(
              (k) =>
                textAttributes.has(k) ||
                k === 'children' ||
                k === 'dangerouslySetInnerHTML' ||
                k.toLowerCase() === 'srcdoc',
            )
          if (proseKey) failUnsupported(prop, 'prose-bearing object property')
          continue
        }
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
      const entries = extractFromEntriesList(fromEntriesArgs[0], true)
      if (entries) {
        for (const entry of entries) {
          const entryNode = entry ? unwrapExpression(entry) : undefined
          if (entryNode && ts.isArrayLiteralExpression(entryNode)) {
            const pairExp = expandArrayElements(entryNode.elements, [])
            if (pairExp.hasDynamic) failUnsupported(entryNode, 'dynamic spread in Object.fromEntries pair')
            const pair = pairExp.elements
            if (pair[0] && pair[1]) {
              const { names, dynamic } = keyExprNames(pair[0])
              recordPropValues(names, dynamic, [pair[1]], propChildren, propHtmlBranches)
            } else {
              failUnsupported(entryNode, 'Object.fromEntries pair')
            }
          } else if (entry) {
            failUnsupported(entry, 'Object.fromEntries entry')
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
        recordPropValues(names, dynamic, descriptorValues(defineArgs[2], true), propChildren, propHtmlBranches)
      } else {
        failUnsupported(node, 'Object.defineProperty call')
      }
      return
    }
    const definePropsArgs = objectStaticCall(node, 'defineProperties')
    if (definePropsArgs && definePropsArgs.length >= 1) {
      if (definePropsArgs[0]) collectProps(definePropsArgs[0], propChildren, propHtmlBranches)
      if (definePropsArgs[1]) {
        collectDescriptorMap(
          definePropsArgs[1],
          (names, dynamic, vals) => recordPropValues(names, dynamic, vals, propChildren, propHtmlBranches),
          true,
        )
      }
      return
    }
    const createArgs = objectStaticCall(node, 'create')
    if (createArgs) {
      if (createArgs[1]) {
        collectDescriptorMap(
          createArgs[1],
          (names, dynamic, vals) => recordPropValues(names, dynamic, vals, propChildren, propHtmlBranches),
          true,
        )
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
        return
      }
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        collectProps(node.left, propChildren, propHtmlBranches)
        collectProps(node.right, propChildren, propHtmlBranches)
        return
      }
    }
    failUnsupported(node, 'element props expression')
  }

  function resolveElementTags(expr) {
    const unwrapped = unwrapExpression(expr)
    const call = elementCall(unwrapped)
    if (call) {
      if (call.kind === 'cloneElement') {
        return call.args[0] ? resolveElementTags(call.args[0]) : []
      }
      if (call.kind === 'createPortal') return []
      return call.args[0] ? [call.args[0]] : []
    }
    if (ts.isConditionalExpression(unwrapped)) {
      return [...resolveElementTags(unwrapped.whenTrue), ...resolveElementTags(unwrapped.whenFalse)]
    }
    if (ts.isBinaryExpression(unwrapped)) {
      const op = unwrapped.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) return resolveElementTags(unwrapped.right)
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        return [...resolveElementTags(unwrapped.left), ...resolveElementTags(unwrapped.right)]
      }
    }
    return []
  }

  function tagInfo(tags) {
    const list = Array.isArray(tags) ? tags : tags ? [tags] : []
    if (!list.length) return { isInline: false, isNonProse: false, isBr: false }
    const lowerNames = []
    let hasDynamic = false
    for (const tag of list) {
      const branches = stringBranches(tag)
      if (!branches || !branches.length) {
        hasDynamic = true
        continue
      }
      for (const branch of branches) {
        if (branch.includes(null)) {
          hasDynamic = true
        } else {
          lowerNames.push(branch.join('').toLowerCase())
        }
      }
    }
    if (!lowerNames.length) {
      return { isInline: false, isNonProse: false, isBr: false }
    }
    const displaysForTags = lowerNames.map((name) => displayOf(name))
    const isInline = displaysForTags.some((d) => isInlineDisplay(d))
    const isNonProse = !hasDynamic && lowerNames.every((name) => NON_PROSE_TAGS.has(name))
    const isBr = !hasDynamic && lowerNames.every((name) => name === 'br')
    return { isInline, isNonProse, isBr }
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
    const branches = stringBranches(child, visit, true)
    if (branches !== undefined) return branches
    if (ts.isArrayLiteralExpression(child)) {
      // Collect each array item separately (do not join across items outside
      // jsxs/createPortal, preserving declared OpenShape array-child behavior)
      // while still reading every element/string/call inside the array.
      const spreadVisited = []
      const exp = expandArrayElements(child.elements, spreadVisited)
      if (exp.hasDynamic) failUnsupported(child, 'dynamic spread in JSX child array')
      for (const extra of spreadVisited) if (extra) visit(extra)
      for (const item of exp.elements) {
        if (item) recordBranches(collectChild(item))
      }
      return [[null]]
    }
    if (ts.isCallExpression(child)) {
      const { callee, args, extraVisited, hasDynamicArgs } = unwrapInvocation(child)
      if (ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee)) {
        const method = memberName(callee)
        if (method === 'map' && args.length >= 1 && args[0]) {
          if (hasDynamicArgs) failUnsupported(child, 'dynamic spread in JSX child .map()')
          for (const extra of extraVisited) if (extra) visit(extra)
          visit(callee.expression)
          for (const extraArg of args.slice(1)) if (extraArg) visit(extraArg)
          const cb = args[0]
          if (!isFunctionExpr(cb)) failUnsupported(cb, 'JSX child .map() callback')
          const rets = functionReturnExpressions(cb)
          if (!rets.length) failUnsupported(cb, 'JSX child .map() callback without return')
          for (const ret of rets) {
            recordBranches(collectChild(ret))
            handledNodes.add(ret)
          }
          visit(cb)
          return [[null]]
        }
        if (method === 'join' && isBenignRuntimeLeaf(callee.expression)) {
          if (hasDynamicArgs) failUnsupported(child, 'dynamic spread in JSX child .join()')
          if (args.length === 0 || !args[0] || stringBranches(args[0]) !== undefined || isBenignRuntimeLeaf(args[0])) {
            for (const extra of extraVisited) if (extra) visit(extra)
            for (const arg of args) if (arg) visit(arg)
            return [[null]]
          }
          failUnsupported(args[0], 'JSX child .join() separator')
        }
      }
      if (ts.isIdentifier(callee) && BENIGN_CHILD_FORMATTERS.has(callee.text)) {
        if (hasDynamicArgs) failUnsupported(child, `dynamic spread in formatter ${callee.text}()`)
        for (const extra of extraVisited) if (extra) visit(extra)
        for (const arg of args) if (arg) visit(arg)
        return [[null]]
      }
      failUnsupported(child, 'JSX child call expression', calleeName(callee) || 'anonymous')
    }
    if (isBenignRuntimeLeaf(child)) {
      return [[null]]
    }
    failUnsupported(child, 'JSX child expression')
  }

  function collectElement(node, call) {
    const { kind, args, extraVisited } = call
    for (const extra of extraVisited) if (extra) visit(extra)
    if (kind === 'createPortal') {
      const [portalChildren, ...extraArgs] = args
      for (const arg of extraArgs) if (arg) visit(arg)
      if (portalChildren) {
        const unwrapped = ts.skipOuterExpressions(portalChildren)
        if (ts.isArrayLiteralExpression(unwrapped)) {
          const spreadVisited = []
          const exp = expandArrayElements(unwrapped.elements, spreadVisited)
          if (exp.hasDynamic) failUnsupported(unwrapped, 'dynamic spread in createPortal children')
          for (const extra of spreadVisited) if (extra) visit(extra)
          let joined = [[]]
          for (const item of exp.elements) {
            if (item) joined = concatBranches(joined, collectChild(item), unwrapped)
          }
          recordBranches(joined)
        } else {
          recordBranches(collectChild(portalChildren))
        }
      }
      return [[null]]
    }
    let tag
    let props
    let children = []
    let extraArgs = []
    let baseEl
    let resolvedTags
    if (kind === 'createElement') {
      ;[tag, props, ...children] = args
      resolvedTags = tag ? [tag] : []
    } else if (kind === 'jsx') {
      ;[tag, props, ...extraArgs] = args
      resolvedTags = tag ? [tag] : []
    } else if (kind === 'cloneElement') {
      ;[baseEl, props, ...children] = args
      resolvedTags = baseEl ? resolveElementTags(baseEl) : []
    }
    if (tag && kind !== 'cloneElement') {
      const unwrappedTag = unwrapExpression(tag)
      let inlineComponentFn
      if (isFunctionExpr(unwrappedTag)) {
        inlineComponentFn = unwrappedTag
      } else if (ts.isCallExpression(unwrappedTag)) {
        const tagCallee = calleeName(unwrappedTag.expression)
        if ((tagCallee === 'memo' || tagCallee === 'forwardRef') &&
            unwrappedTag.arguments.length >= 1 && isFunctionExpr(unwrappedTag.arguments[0])) {
          inlineComponentFn = unwrappedTag.arguments[0]
        }
      }
      if (inlineComponentFn) {
        for (const ret of functionReturnExpressions(inlineComponentFn)) {
          recordBranches(collectChild(ret))
          handledNodes.add(ret)
        }
      }
      visit(tag)
    }
    const { isInline, isNonProse, isBr } = tagInfo(resolvedTags)
    if (isNonProse) {
      if (baseEl) visit(baseEl)
      if (props) visit(props)
      for (const arg of extraArgs) if (arg) visit(arg)
      for (const child of children) if (child) visit(child)
      return [[null]]
    }
    let baseBranches
    if (baseEl) {
      baseBranches = collectChild(baseEl)
      handledNodes.add(baseEl)
    }
    const propChildren = []
    const propHtmlBranches = []
    if (props) collectProps(props, propChildren, propHtmlBranches)
    const propChildBranches = []
    for (const propChild of propChildren) {
      const unwrappedChild = ts.skipOuterExpressions(propChild)
      if (kind === 'jsx' && ts.isArrayLiteralExpression(unwrappedChild)) {
        const spreadVisited = []
        const exp = expandArrayElements(unwrappedChild.elements, spreadVisited)
        if (exp.hasDynamic) failUnsupported(unwrappedChild, 'dynamic spread in jsx children array')
        for (const extra of spreadVisited) if (extra) visit(extra)
        let joined = [[]]
        for (const item of exp.elements) {
          if (item) joined = concatBranches(joined, collectChild(item), unwrappedChild)
        }
        propChildBranches.push(joined)
      } else {
        propChildBranches.push(collectChild(propChild))
      }
      handledNodes.add(propChild)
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

  function checkProseArg(argExpr, label, allowUpdater) {
    const node = ts.skipOuterExpressions(argExpr)
    if (isNullishLiteral(node)) return
    if (allowUpdater && isFunctionExpr(node)) {
      const rets = functionReturnExpressions(node)
      if (!rets.length) failUnsupported(node, `${label} updater without return`)
      for (const ret of rets) checkProseArg(ret, label, false)
      return
    }
    const branches = stringBranches(node, undefined, true)
    if (branches !== undefined) {
      recordBranches(branches)
      return
    }
    if (isBenignRuntimeLeaf(node)) return
    if (ts.isCallExpression(node)) {
      const { callee, args, hasDynamicArgs } = unwrapInvocation(node)
      if (isGlobalNamed(callee, 'String') && !hasDynamicArgs && args.length >= 1 && args[0]) {
        checkProseArg(args[0], label, false)
        return
      }
    }
    failUnsupported(node, `${label} argument`)
  }

  function checkObjectErrorProps(expr) {
    const node = ts.skipOuterExpressions(expr)
    if (isNullishLiteral(node)) return
    function recordErrorField(names, dynamic, values) {
      if (!names.includes('error') && !dynamic) return
      for (const valExpr of values) {
        if (!valExpr || isFunctionExpr(valExpr)) continue
        checkProseArg(valExpr, "setRead 'error'", false)
      }
    }
    if (ts.isObjectLiteralExpression(node)) {
      for (const prop of node.properties) {
        if (ts.isSpreadAssignment(prop)) {
          checkObjectErrorProps(prop.expression)
          continue
        }
        const values = ts.isPropertyAssignment(prop)
          ? [prop.initializer]
          : ts.isShorthandPropertyAssignment(prop)
            ? [prop.name]
            : ts.isGetAccessorDeclaration(prop)
              ? getterExpressions(prop)
              : undefined
        if (!values) continue
        const { names, dynamic } = propertyNames(prop.name)
        recordErrorField(names, dynamic, values)
      }
      return
    }
    const assignArgs = isObjectAssignCall(node)
    if (assignArgs) {
      for (const arg of assignArgs) if (arg) checkObjectErrorProps(arg)
      return
    }
    const fromEntriesArgs = objectStaticCall(node, 'fromEntries')
    if (fromEntriesArgs && fromEntriesArgs[0]) {
      const entries = extractFromEntriesList(fromEntriesArgs[0], true)
      if (entries) {
        for (const entry of entries) {
          const entryNode = entry ? unwrapExpression(entry) : undefined
          if (entryNode && ts.isArrayLiteralExpression(entryNode)) {
            const pair = expandArrayElements(entryNode.elements, []).elements
            if (pair[0] && pair[1]) {
              const { names, dynamic } = keyExprNames(pair[0])
              recordErrorField(names, dynamic, [pair[1]])
            }
          } else if (entry) {
            failUnsupported(entry, 'setRead Object.fromEntries entry')
          }
        }
      }
      return
    }
    const defineArgs = objectStaticCall(node, 'defineProperty')
    if (defineArgs && defineArgs.length >= 1) {
      if (defineArgs[0]) checkObjectErrorProps(defineArgs[0])
      if (defineArgs[1] && defineArgs[2]) {
        const { names, dynamic } = keyExprNames(defineArgs[1])
        recordErrorField(names, dynamic, descriptorValues(defineArgs[2], true))
      }
      return
    }
    const definePropsArgs = objectStaticCall(node, 'defineProperties')
    if (definePropsArgs && definePropsArgs.length >= 1) {
      if (definePropsArgs[0]) checkObjectErrorProps(definePropsArgs[0])
      if (definePropsArgs[1]) {
        collectDescriptorMap(definePropsArgs[1], recordErrorField, true)
      }
      return
    }
    const createArgs = objectStaticCall(node, 'create')
    if (createArgs) {
      if (createArgs[1]) collectDescriptorMap(createArgs[1], recordErrorField, true)
      return
    }
    if (ts.isConditionalExpression(node)) {
      checkObjectErrorProps(node.whenTrue)
      checkObjectErrorProps(node.whenFalse)
      return
    }
    if (ts.isBinaryExpression(node)) {
      const op = node.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken || op === ts.SyntaxKind.CommaToken) {
        checkObjectErrorProps(node.right)
        return
      }
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        checkObjectErrorProps(node.left)
        checkObjectErrorProps(node.right)
        return
      }
    }
    if (isBenignRuntimeLeaf(node)) return
    const branches = stringBranches(node, undefined, true)
    if (branches !== undefined) {
      recordBranches(branches)
      return
    }
    if (ts.isCallExpression(node) && calleeName(node.expression) === 'checkedLedger') {
      return
    }
    failUnsupported(node, 'setRead argument')
  }

  function checkReadSetterArg(argExpr) {
    const node = ts.skipOuterExpressions(argExpr)
    if (isFunctionExpr(node)) {
      const rets = functionReturnExpressions(node)
      if (!rets.length) failUnsupported(node, 'setRead updater without return')
      for (const ret of rets) checkReadSetterArg(ret)
      return
    }
    checkObjectErrorProps(node)
  }

  function visit(node) {
    if (handledNodes.has(node)) return
    const call = elementCall(node)
    if (call) {
      recordBranches(collectElement(node, call))
      return
    }
    if (ts.isNewExpression(node) || ts.isCallExpression(node)) {
      const rawExpr = unwrapExpression(node.expression)
      const { callee, args, hasDynamicArgs } = unwrapInvocation(node)
      if (isGlobalNamed(callee, 'eval') || isGlobalNamed(callee, 'Function')) {
        failUnsupported(node, 'dynamic code evaluation', calleeName(callee))
      }
      if (ts.isElementAccessExpression(callee)) {
        const base = unwrapExpression(callee.expression)
        if (ts.isIdentifier(base) && reactNamespaces.has(base.text) && memberName(callee) === undefined) {
          failUnsupported(node, 'dynamic React namespace call', base.text)
        }
      }
      const name = calleeName(callee)
      const isError = name !== undefined && ERROR_NAMES.has(name)
      const isSetter = ts.isCallExpression(node) && name !== undefined && SETTER_NAMES.has(name)
      const isReadSetter = ts.isCallExpression(node) && name === 'setRead'
      if (isError || isSetter || isReadSetter) {
        if (hasDynamicArgs) failUnsupported(node, `dynamic argument spread or apply in ${name}`)
        if (isReadSetter && args.length && args[0]) {
          checkReadSetterArg(args[0])
        } else if (isError && name === 'AggregateError') {
          if (args.length >= 1 && args[0]) {
            const firstBranches = stringBranches(args[0])
            if (firstBranches !== undefined) recordBranches(firstBranches)
          }
          if (args.length >= 2 && args[1]) {
            checkProseArg(args[1], name, false)
          }
        } else if ((isError || isSetter) && args.length && args[0]) {
          checkProseArg(args[0], name, isSetter)
        }
      } else if (
        ts.isCallExpression(node) &&
        (ts.isPropertyAccessExpression(rawExpr) || ts.isElementAccessExpression(rawExpr)) &&
        ((isGlobalNamed(rawExpr.expression, 'Reflect') &&
          (memberName(rawExpr) === 'apply' || memberName(rawExpr) === 'construct')) ||
          isFunctionPrototypeMethod(rawExpr.expression) !== undefined) &&
        !isGlobalNamed(callee, 'String') &&
        !objectStaticCall(node, 'assign') &&
        !objectStaticCall(node, 'fromEntries') &&
        !objectStaticCall(node, 'defineProperty') &&
        !objectStaticCall(node, 'defineProperties') &&
        !objectStaticCall(node, 'create')
      ) {
        failUnsupported(node, 'indirect reflective invocation', name || 'anonymous')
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
