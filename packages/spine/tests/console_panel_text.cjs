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
    if (ts.isBinaryExpression(child) && child.operatorToken.kind === ts.SyntaxKind.AmpersandAmpersandToken) {
      // The right operand contributes its text when the guard is true.
      return collectChild(child.right)
    }
    const value = literal(child)
    if (value !== undefined) return [value]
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
          const value = literal(prop.initializer)
          if (value !== undefined) record([value])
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
        const value = literal(node.arguments[0])
        if (value !== undefined) record([value])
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
