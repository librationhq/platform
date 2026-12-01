'use strict'

const fs = require('node:fs')
const ts = require('../../../web/node_modules/typescript')
const { JSDOM } = require('../../../web/node_modules/jsdom')

const { sources, protectedWords, attributes } = JSON.parse(fs.readFileSync(0, 'utf8'))
const words = new Set(protectedWords)
const textAttributes = new Set(attributes)
const { window } = new JSDOM('')
const displays = new Map()
const sentences = new Intl.Segmenter('en', { granularity: 'sentence' })
const element = '__console_panel_element'
const fragment = '__console_panel_fragment'

function displayOf(tag) {
  if (tag === 'dialog') return 'block'
  if (!displays.has(tag)) {
    displays.set(tag, window.getComputedStyle(window.document.createElement(tag)).display)
  }
  return displays.get(tag)
}

function isElement(node) {
  return ts.isCallExpression(node) && ts.isIdentifier(node.expression) &&
    node.expression.text === element
}

function literal(node) {
  if (ts.isStringLiteralLike(node)) return node.text
  if (ts.isBinaryExpression(node) && node.operatorToken.kind === ts.SyntaxKind.PlusToken) {
    const left = literal(node.left)
    const right = literal(node.right)
    if (left !== undefined && right !== undefined) return left + right
  }
}

const MAX_BRANCHES = 64

function concatBranches(left, right) {
  const out = []
  for (const a of left) {
    for (const b of right) {
      out.push([...a, ...b])
      if (out.length >= MAX_BRANCHES) return out
    }
  }
  return out
}

function stringBranches(expression, onExpr) {
  const node = ts.skipOuterExpressions(expression)
  const value = literal(node)
  if (value !== undefined) return [[value]]
  if (ts.isTemplateExpression(node)) {
    let branches = node.head.text ? [[node.head.text]] : [[]]
    for (const span of node.templateSpans) {
      const inner = stringBranches(span.expression, onExpr)
      if (inner !== undefined) {
        branches = concatBranches(branches, inner)
      } else {
        if (onExpr) onExpr(span.expression)
        branches = concatBranches(branches, [[null]])
      }
      if (span.literal.text) {
        branches = concatBranches(branches, [[span.literal.text]])
      }
    }
    return branches.some((branch) => branch.length) ? branches : [[null]]
  }
  if (ts.isConditionalExpression(node)) {
    const whenTrue = stringBranches(node.whenTrue, onExpr)
    const whenFalse = stringBranches(node.whenFalse, onExpr)
    if (whenTrue === undefined && whenFalse === undefined) return undefined
    if (onExpr) onExpr(node.condition)
    const out = []
    if (whenTrue !== undefined) out.push(...whenTrue)
    else {
      if (onExpr) onExpr(node.whenTrue)
      out.push([null])
    }
    if (whenFalse !== undefined) out.push(...whenFalse)
    else {
      if (onExpr) onExpr(node.whenFalse)
      out.push([null])
    }
    return out.slice(0, MAX_BRANCHES)
  }
  if (ts.isBinaryExpression(node)) {
    const op = node.operatorToken.kind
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
      const out = []
      if (left !== undefined) out.push(...left)
      else {
        if (onExpr) onExpr(node.left)
        out.push([null])
      }
      if (right !== undefined) out.push(...right)
      else {
        if (onExpr) onExpr(node.right)
        out.push([null])
      }
      return out.slice(0, MAX_BRANCHES)
    }
  }
}

function scan(file, text) {
  // TypeScript's JSX emit supplies the same decoded text and line joining
  // as the web build. Read that syntax without executing the application.
  const { outputText } = ts.transpileModule(text, {
    fileName: file,
    compilerOptions: {
      jsx: ts.JsxEmit.React,
      jsxFactory: element,
      jsxFragmentFactory: fragment,
      target: ts.ScriptTarget.ESNext,
      removeComments: true,
    },
  })
  const source = ts.createSourceFile(file + '.js', outputText, ts.ScriptTarget.Latest, true)
  const counts = new Map()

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
    for (const { index, segment } of sentences.segment(text)) {
      const starts = [0]
      const stops = [segment.length]
      for (const match of segment.matchAll(/[:;](?:\s+|$)|[—–]\s*|\(\s*|\s*\)/g)) {
        stops.push(match.index)
        starts.push(match.index + match[0].length)
      }
      for (const start of starts) {
        for (const stop of stops) {
          if (stop > start) compare(index + start, index + stop)
        }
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

  function collectChild(expression) {
    const child = ts.skipOuterExpressions(expression)
    if (isElement(child)) return collectElement(child)
    if (ts.isConditionalExpression(child)) {
      visit(child.condition)
      return [...collectChild(child.whenTrue), ...collectChild(child.whenFalse)].slice(0, MAX_BRANCHES)
    }
    if (ts.isBinaryExpression(child)) {
      const op = child.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) {
        // The right operand contributes its text when the guard is true.
        visit(child.left)
        return collectChild(child.right)
      }
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        return [...collectChild(child.left), ...collectChild(child.right)].slice(0, MAX_BRANCHES)
      }
    }
    const branches = stringBranches(child, visit)
    if (branches !== undefined) return branches
    visit(child)
    return [[null]]
  }

  function collectElement(node) {
    const [tag, props, ...children] = node.arguments
    const display = ts.isStringLiteral(tag) ? displayOf(tag.text) : undefined
    if (display === 'none') return [[null]]
    if (ts.isObjectLiteralExpression(props)) {
      for (const prop of props.properties) {
        if (ts.isPropertyAssignment(prop) && textAttributes.has(prop.name.text)) {
          const branches = stringBranches(prop.initializer)
          if (branches !== undefined) recordBranches(branches)
        }
      }
    }
    // An inline event handler can supply the same refusal as a named one.
    visit(props)
    let branches = [[]]
    for (const child of children) {
      branches = concatBranches(branches, collectChild(child))
    }
    if (display === 'inline' || (ts.isIdentifier(tag) && tag.text === fragment)) return branches
    recordBranches(branches)
    return [[null]]
  }

  function visit(node) {
    if (isElement(node)) {
      recordBranches(collectElement(node))
      return
    }
    if (ts.isNewExpression(node) || ts.isCallExpression(node)) {
      const call = node.expression
      const name = ts.isPropertyAccessExpression(call) ? call.name : call
      if (ts.isIdentifier(name) &&
          ((ts.isNewExpression(node) && name.text === 'Error') ||
           (ts.isCallExpression(node) && name.text === 'setRefused')) && node.arguments?.length) {
        const branches = stringBranches(node.arguments[0])
        if (branches !== undefined) recordBranches(branches)
      }
    }
    ts.forEachChild(node, visit)
  }

  visit(source)
  return Object.fromEntries(counts)
}

console.log(JSON.stringify(Object.fromEntries(
  Object.entries(sources).map(([file, text]) => [file, scan(file, text)]),
)))
