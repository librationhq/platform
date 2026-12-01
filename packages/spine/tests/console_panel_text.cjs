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
const { window } = new JSDOM('')
const displays = new Map()
const sentences = new Intl.Segmenter('en', { granularity: 'sentence' })
const element = '__console_panel_element'
const fragment = '__console_panel_fragment'
const JSX_PRAGMA = /@jsx(?:Runtime|ImportSource|Frag)?(?=\s|$|\*)/i
const HTML_HOLE = '\uE000'
const CLAUSE_SEP = /[:;?!](?:\s+|$)|[—–·]\s*|\(\s*|\s*\)|“\s*|\s*”/g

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
  const unwrapped = ts.skipOuterExpressions(node)
  if (ts.isStringLiteralLike(unwrapped)) return unwrapped.text
  if (ts.isBinaryExpression(unwrapped) && unwrapped.operatorToken.kind === ts.SyntaxKind.PlusToken) {
    const left = literal(unwrapped.left)
    const right = literal(unwrapped.right)
    if (left !== undefined && right !== undefined) return left + right
  }
}

function propertyName(nameNode) {
  if (ts.isIdentifier(nameNode) || ts.isStringLiteralLike(nameNode)) return nameNode.text
  if (ts.isComputedPropertyName(nameNode)) return literal(nameNode.expression)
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
    if (display !== 'inline') chunks.push(null)
    for (const child of domNode.childNodes) walkDom(child)
    if (display !== 'inline') chunks.push(null)
  }
  for (const child of tpl.content.childNodes) walkDom(child)
  return chunks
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

  function stringBranches(expression, onExpr) {
    const node = ts.skipOuterExpressions(expression)
    const value = literal(node)
    if (value !== undefined) return [[value]]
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

  function collectHtmlProp(expr) {
    const node = ts.skipOuterExpressions(expr)
    if (ts.isObjectLiteralExpression(node)) {
      for (const prop of node.properties) {
        if (ts.isSpreadAssignment(prop)) {
          collectHtmlProp(prop.expression)
          continue
        }
        if (!ts.isPropertyAssignment(prop)) continue
        if (propertyName(prop.name) !== '__html') continue
        const htmlBranches = stringBranches(prop.initializer)
        if (htmlBranches !== undefined) {
          recordBranches(htmlBranches.map(htmlBranchToChunks))
        }
      }
      return
    }
    if (ts.isConditionalExpression(node)) {
      collectHtmlProp(node.whenTrue)
      collectHtmlProp(node.whenFalse)
      return
    }
    if (ts.isBinaryExpression(node)) {
      const op = node.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) {
        collectHtmlProp(node.right)
      } else if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        collectHtmlProp(node.left)
        collectHtmlProp(node.right)
      }
    }
  }

  function collectProps(expr, propChildren) {
    const node = ts.skipOuterExpressions(expr)
    if (ts.isObjectLiteralExpression(node)) {
      for (const prop of node.properties) {
        if (ts.isSpreadAssignment(prop)) {
          collectProps(prop.expression, propChildren)
          continue
        }
        if (!ts.isPropertyAssignment(prop)) continue
        const key = propertyName(prop.name)
        if (key === undefined) continue
        if (textAttributes.has(key)) {
          const branches = stringBranches(prop.initializer)
          if (branches !== undefined) recordBranches(branches)
        } else if (key === 'children') {
          propChildren.push(prop.initializer)
        } else if (key === 'dangerouslySetInnerHTML') {
          collectHtmlProp(prop.initializer)
        }
      }
      return
    }
    if (ts.isConditionalExpression(node)) {
      collectProps(node.whenTrue, propChildren)
      collectProps(node.whenFalse, propChildren)
      return
    }
    if (ts.isBinaryExpression(node)) {
      const op = node.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) {
        collectProps(node.right, propChildren)
      } else if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        collectProps(node.left, propChildren)
        collectProps(node.right, propChildren)
      }
    }
  }

  function collectChild(expression) {
    const child = ts.skipOuterExpressions(expression)
    if (isElement(child)) return collectElement(child)
    if (ts.isConditionalExpression(child)) {
      visit(child.condition)
      return unionBranches([collectChild(child.whenTrue), collectChild(child.whenFalse)], child)
    }
    if (ts.isBinaryExpression(child)) {
      const op = child.operatorToken.kind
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

  function collectElement(node) {
    const [tag, props, ...children] = node.arguments
    const display = ts.isStringLiteral(tag) ? displayOf(tag.text) : undefined
    if (display === 'none') return [[null]]
    const propChildren = []
    if (props) collectProps(props, propChildren)
    const propChildBranches = []
    for (const propChild of propChildren) {
      handledNodes.add(propChild)
      propChildBranches.push(collectChild(propChild))
    }
    // An inline event handler can supply the same refusal as a named one.
    if (props) visit(props)
    if (ts.isStringLiteral(tag) && tag.text === 'br') {
      for (const b of propChildBranches) recordBranches(b)
      return [[' ']]
    }
    let branches = [[]]
    if (children.length) {
      for (const b of propChildBranches) recordBranches(b)
      for (const child of children) {
        branches = concatBranches(branches, collectChild(child), node)
      }
    } else if (propChildBranches.length === 1) {
      branches = propChildBranches[0]
    } else if (propChildBranches.length > 1) {
      branches = unionBranches(propChildBranches, node)
    }
    if (display === 'inline' || (ts.isIdentifier(tag) && tag.text === fragment)) return branches
    recordBranches(branches)
    return [[null]]
  }

  function visit(node) {
    if (handledNodes.has(node)) return
    if (isElement(node)) {
      recordBranches(collectElement(node))
      return
    }
    if (ts.isNewExpression(node) || ts.isCallExpression(node)) {
      const call = ts.skipOuterExpressions(node.expression)
      const name = ts.isPropertyAccessExpression(call) ? call.name : call
      if (ts.isIdentifier(name) &&
          (name.text === 'Error' ||
           (ts.isCallExpression(node) &&
            (name.text === 'setRefused' || name.text === 'setInputError'))) &&
          node.arguments?.length) {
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
