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

function stringChunks(node, onExpr) {
  const value = literal(node)
  if (value !== undefined) return [value]
  if (ts.isTemplateExpression(node)) {
    const chunks = []
    if (node.head.text) chunks.push(node.head.text)
    for (const span of node.templateSpans) {
      if (onExpr) onExpr(span.expression)
      chunks.push(null)
      if (span.literal.text) chunks.push(span.literal.text)
    }
    return chunks.length ? chunks : [null]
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

  function recordRun(run) {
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
      compare(index, index + segment.length)
      for (const match of segment.matchAll(/[:;—–]\s+/g)) {
        compare(index + match.index + match[0].length, index + segment.length)
      }
    }
    for (const wording of found.values()) counts.set(wording, (counts.get(wording) ?? 0) + 1)
  }

  function record(chunks) {
    let group = []
    for (const chunk of [...chunks, null]) {
      if (chunk === null) {
        if (group.length) recordRun(group)
        group = []
      } else {
        group.push(chunk)
      }
    }
  }

  function collectChild(expression) {
    const child = ts.skipOuterExpressions(expression)
    if (isElement(child)) return collectElement(child)
    if (ts.isConditionalExpression(child)) {
      visit(child.condition)
      return [...collectChild(child.whenTrue), null, ...collectChild(child.whenFalse)]
    }
    if (ts.isBinaryExpression(child)) {
      const op = child.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) {
        // The right operand contributes its text when the guard is true.
        visit(child.left)
        return collectChild(child.right)
      }
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        return [...collectChild(child.left), null, ...collectChild(child.right)]
      }
    }
    const chunks = stringChunks(child, visit)
    if (chunks !== undefined) return chunks
    visit(child)
    return [null]
  }

  function collectElement(node) {
    const [tag, props, ...children] = node.arguments
    const display = ts.isStringLiteral(tag) ? displayOf(tag.text) : undefined
    if (display === 'none') return [null]
    if (ts.isObjectLiteralExpression(props)) {
      for (const prop of props.properties) {
        if (ts.isPropertyAssignment(prop) && textAttributes.has(prop.name.text)) {
          const chunks = stringChunks(ts.skipOuterExpressions(prop.initializer), visit)
          if (chunks !== undefined) record(chunks)
        }
      }
    }
    // An inline event handler can supply the same refusal as a named one.
    visit(props)
    const chunks = children.flatMap(collectChild)
    if (display === 'inline' || (ts.isIdentifier(tag) && tag.text === fragment)) return chunks
    record(chunks)
    return [null]
  }

  function visit(node) {
    if (isElement(node)) {
      record(collectElement(node))
      return
    }
    if (ts.isNewExpression(node) || ts.isCallExpression(node)) {
      const call = node.expression
      const name = ts.isPropertyAccessExpression(call) ? call.name : call
      if (ts.isIdentifier(name) &&
          ((ts.isNewExpression(node) && name.text === 'Error') ||
           (ts.isCallExpression(node) && name.text === 'setRefused')) && node.arguments?.length) {
        const chunks = stringChunks(ts.skipOuterExpressions(node.arguments[0]), visit)
        if (chunks !== undefined) record(chunks)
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
