'use strict'

const crypto = require('node:crypto')
const fs = require('node:fs')
const path = require('node:path')
const ts = require('../../../web/node_modules/typescript')

let jsdomWindow = null
function getJsdomWindow() {
  if (jsdomWindow === null) {
    const { JSDOM } = require('../../../web/node_modules/jsdom')
    jsdomWindow = new JSDOM('').window
  }
  return jsdomWindow
}

// Derived verbatim from jsdom's default-stylesheet.css so tag display lookups
// stay 100% identical to JSDOM without paying JSDOM startup cost (~585ms) when
// no HTML string parsing (dangerouslySetInnerHTML / innerHTML / srcdoc) runs.
const DEFAULT_TAG_DISPLAY = new Map([
  ...[
    'address', 'article', 'aside', 'blockquote', 'body', 'center', 'dd',
    'details', 'dialog', 'dir', 'div', 'dl', 'dt', 'fieldset', 'figcaption',
    'figure', 'footer', 'form', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'head',
    'header', 'hgroup', 'hr', 'html', 'legend', 'listing', 'main', 'menu',
    'nav', 'ol', 'p', 'plaintext', 'pre', 'search', 'section', 'summary',
    'title', 'ul', 'xmp',
  ].map((t) => [t, 'block']),
  ...[
    'area', 'base', 'basefont', 'datalist', 'link', 'meta', 'noembed',
    'noframes', 'param', 'rp', 'script', 'style', 'template',
  ].map((t) => [t, 'none']),
  ...['button', 'input', 'marquee'].map((t) => [t, 'inline-block']),
  ['caption', 'table-caption'],
  ['col', 'table-column'],
  ['colgroup', 'table-column-group'],
  ['li', 'list-item'],
  ['rt', 'ruby-text'],
  ['ruby', 'ruby'],
  ['slot', 'contents'],
  ['table', 'table'],
  ['tbody', 'table-row-group'],
  ['td', 'table-cell'],
  ['tfoot', 'table-footer-group'],
  ['th', 'table-cell'],
  ['thead', 'table-header-group'],
  ['tr', 'table-row'],
])
const sentences = new Intl.Segmenter('en', { granularity: 'sentence' })
const element = '__console_panel_element'
const fragment = '__console_panel_fragment'
const REACT_MODULES = new Set([
  'react',
  'react/jsx-runtime',
  'react/jsx-dev-runtime',
  'react-dom',
  'react-dom/client',
  'react-dom/server',
])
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
const FORBIDDEN_JSX_HTML_TAGS = new Set(['style', 'script'])
const HTML_URL_ATTRS = new Set(['href', 'src', 'action', 'formaction', 'xlink:href', 'data'])
const JSX_URL_ATTR_TAGS = new Map([
  ['href', new Set(['a', 'area', 'link', 'base', 'image', 'use'])],
  ['xlink:href', new Set(['a', 'area', 'link', 'base', 'image', 'use'])],
  ['xlinkhref', new Set(['a', 'area', 'link', 'base', 'image', 'use'])],
  ['src', new Set(['audio', 'embed', 'iframe', 'img', 'input', 'script', 'source', 'track', 'video', 'image', 'feimage'])],
  ['action', new Set(['form'])],
  ['formaction', new Set(['button', 'input'])],
  ['data', new Set(['object'])],
])
const JSX_ALL_URL_TAGS = new Set([...JSX_URL_ATTR_TAGS.values()].flatMap((s) => [...s]))
const JSX_REACT_ACTION_ATTRS = new Set(['action', 'formaction'])
const DOM_URL_PROPS = new Set(['href', 'src', 'action', 'formAction', 'xlinkHref'])
const ITERATOR_THISARG_METHODS = new Set([
  'forEach',
  'map',
  'some',
  'every',
  'filter',
  'find',
  'findIndex',
  'findLast',
  'findLastIndex',
  'flatMap',
])
const ANNEX_B_OBJECT_METHODS = new Set([
  '__lookupSetter__',
  '__lookupGetter__',
  '__defineGetter__',
  '__defineSetter__',
])
const FORBIDDEN_ANY_RECEIVER_OBJECT_METHODS = new Set([
  'assign',
  'defineProperty',
  'defineProperties',
  'setPrototypeOf',
  'getOwnPropertyDescriptor',
  'getOwnPropertyDescriptors',
  'getOwnPropertyNames',
  'getOwnPropertySymbols',
  'getPrototypeOf',
  'fromEntries',
  'entries',
  'values',
  ...ANNEX_B_OBJECT_METHODS,
])
const FORBIDDEN_OBJECT_META_DESTRUCTURE = new Set([
  'assign',
  'defineProperty',
  'defineProperties',
  'setPrototypeOf',
  'getOwnPropertyDescriptor',
  'getOwnPropertyDescriptors',
  'getOwnPropertyNames',
  'getOwnPropertySymbols',
  'getPrototypeOf',
  'fromEntries',
  ...ANNEX_B_OBJECT_METHODS,
])
// Bounded list of pure display-formatting helpers permitted in web/src/console/**,
// keyed by allowed symbol origin (imported module basename or audited home screen).
// Any shadowed or out-of-origin call fails closed, and all arguments are inspected
// so echo-capable helpers (such as `chan`) cannot smuggle prose or dynamic calls.
const FORMATTER_IMPORTS = new Map([
  ['sentence', new Set(['lexicon'])],
  ['chan', new Set(['CaseRoom'])],
])
const FORMATTER_HOME_FILES = new Map([
  ['clock', new Set(['CaseRoom.tsx', 'Ledger.tsx'])],
  ['chan', new Set(['CaseRoom.tsx'])],
  ['age', new Set(['Dispatch.tsx', 'Escalations.tsx', 'Holds.tsx', 'Quarantine.tsx', 'Storm.tsx'])],
  ['since', new Set(['ConsoleShell.tsx'])],
  ['seatLabel', new Set(['ConsoleShell.tsx'])],
  ['ackState', new Set(['Dispatch.tsx'])],
  ['followUpKicker', new Set(['Dispatch.tsx'])],
  ['CONFIRM', new Set(['RecordRequests.tsx'])],
  ['words', new Set(['Storm.tsx'])],
])
const DOM_HTML_PROPS = new Set(['innerHTML', 'outerHTML'])
const DOM_TEXT_PROPS = new Set([
  'textContent',
  'innerText',
  'outerText',
  'nodeValue',
  'data',
  'title',
  'message',
  'value',
  'defaultValue',
  'placeholder',
  'alt',
  'ariaLabel',
  'ariaDescription',
  'ariaRoleDescription',
  'ariaValueText',
  'text',
  'label',
])
const GUARDED_OBJECT_METHODS = new Set([
  'assign',
  'defineProperty',
  'defineProperties',
  'setPrototypeOf',
  'create',
  'fromEntries',
])
const ALLOWED_OBJECT_METHODS = new Set(['hasOwn', 'keys', 'is', 'freeze'])
const FORBIDDEN_DOM_WINDOW_PROPS = new Set([
  'defaultView',
  'ownerDocument',
  'contentWindow',
  'contentDocument',
  'view',
  'source',
  'composedPath',
])
const DOM_TEXT_METHODS = new Set()
const DOM_FORBIDDEN_METHODS = new Set([
  'append',
  'prepend',
  'after',
  'before',
  'replaceChildren',
  'replaceWith',
  'insertAdjacentText',
  'insertAdjacentHTML',
  'appendChild',
  'insertBefore',
  'replaceChild',
  'insertAdjacentElement',
  'setRangeText',
  'appendData',
  'insertData',
  'replaceData',
  'deleteData',
  'remove',
  'removeChild',
  'deleteContents',
  'extractContents',
  'splitText',
  'removeAttribute',
  'removeAttributeNS',
  'removeAttributeNode',
  'normalize',
  'createTextNode',
  'createComment',
  'createElement',
  'createElementNS',
  'createDocumentFragment',
  'createContextualFragment',
  'setAttributeNS',
  'setAttributeNode',
  'setAttributeNodeNS',
  'parseFromString',
  'setHTML',
  'setHTMLUnsafe',
  'write',
  'writeln',
  'insertNode',
  'surroundContents',
  'attachShadow',
  'adoptNode',
  'importNode',
  'open',
])
const ALLOWED_WINDOW_PROPS = new Set(['addEventListener', 'removeEventListener', 'location'])
const FORBIDDEN_BROWSER_DIALOGS = new Set(['alert', 'confirm', 'prompt'])
const FORBIDDEN_TIMER_FUNCS = new Set(['setTimeout', 'setInterval'])
const GLOBAL_OBJECT_NAMES = new Set(['globalThis', 'window', 'self', 'frames', 'top', 'parent', 'opener', 'global'])
const FORBIDDEN_GLOBAL_MEMBERS = new Set([
  'eval',
  'Function',
  'AsyncFunction',
  'GeneratorFunction',
  'Reflect',
  'Proxy',
  'require',
  'atob',
  'btoa',
  'decodeURI',
  'decodeURIComponent',
  'unescape',
])
const FORBIDDEN_DECODE_CALLS = new Set([
  'atob',
  'btoa',
  'fromCharCode',
  'fromCodePoint',
  'decodeURI',
  'decodeURIComponent',
  'unescape',
])
const REACT_BUILTIN_COMPONENTS = new Set(['Fragment', 'StrictMode', 'Suspense', 'Profiler'])
const REACT_WRAPPERS = new Set(['memo', 'forwardRef'])
const REACT_BASE_CLASSES = new Set(['Component', 'PureComponent'])
const ALLOWED_REACT_HOOKS = new Set([
  'useState',
  'useReducer',
  'useEffect',
  'useCallback',
  'useRef',
  'useMemo',
  'useContext',
  'useId',
  'useSyncExternalStore',
])
const REACT_RESERVED_NAMES = new Set([
  ...ALLOWED_REACT_HOOKS,
  ...REACT_BUILTIN_COMPONENTS,
  ...REACT_WRAPPERS,
  ...REACT_BASE_CLASSES,
  'createContext',
  'lazy',
  'startTransition',
  'createElement',
  'cloneElement',
  'isValidElement',
  'Children',
  'React',
  'ReactDOM',
])
const ALLOWED_REACT_IMPORTS = new Set([
  'default',
  ...FACTORY_KINDS.keys(),
  ...REACT_BUILTIN_COMPONENTS,
  'Component',
  'PureComponent',
  'memo',
  'forwardRef',
  'createContext',
  ...ALLOWED_REACT_HOOKS,
])
const CONSOLE_HOOK_IMPORTS = new Map([
  ['useConsoleRead', new Set(['session'])],
  ['useSeatMemory', new Set(['session'])],
  ['useDraft', new Set(['session'])],
  ['useInFlight', new Set(['session'])],
  ['useAct', new Set(['session'])],
])
const CONSOLE_HOOK_HOMES = new Map([
  ['useConsoleRead', new Set(['session.ts'])],
  ['useSeatMemory', new Set(['session.ts'])],
  ['useDraft', new Set(['session.ts'])],
  ['useInFlight', new Set(['session.ts'])],
  ['useAct', new Set(['session.ts'])],
  ['useSeat', new Set(['ConsoleShell.tsx'])],
])
const ALLOWED_NEW_CONSTRUCTORS = new Set([
  'Date',
  'URLSearchParams',
  'Map',
  'Set',
  'RegExp',
  'AbortController',
  'URL',
  'Headers',
  'Request',
  'Response',
  'FormData',
])
const JSX_PRAGMA = /@jsx(?:Runtime|ImportSource|Frag)?(?=\s|$|\*)/i
const HTML_HOLE = '\uE000'
const CLAUSE_SEP = /[:;?!](?:\s+|$)|[—–·]\s*|\(\s*|\s*\)|“\s*|\s*”/g

function isAssignmentOp(kind) {
  return kind >= ts.SyntaxKind.FirstAssignment && kind <= ts.SyntaxKind.LastAssignment
}

function isLogicalAssignmentOp(kind) {
  return (
    kind === ts.SyntaxKind.QuestionQuestionEqualsToken ||
    kind === ts.SyntaxKind.BarBarEqualsToken ||
    kind === ts.SyntaxKind.AmpersandAmpersandEqualsToken
  )
}

function isSimpleDefaultInitializer(expr) {
  const node = ts.skipOuterExpressions(expr)
  if (
    node.kind === ts.SyntaxKind.NullKeyword ||
    node.kind === ts.SyntaxKind.UndefinedKeyword ||
    node.kind === ts.SyntaxKind.TrueKeyword ||
    node.kind === ts.SyntaxKind.FalseKeyword ||
    ts.isNumericLiteral(node) ||
    (ts.isIdentifier(node) && node.text === 'undefined')
  ) {
    return true
  }
  if (
    ts.isPrefixUnaryExpression(node) &&
    (node.operator === ts.SyntaxKind.MinusToken || node.operator === ts.SyntaxKind.PlusToken) &&
    ts.isNumericLiteral(ts.skipOuterExpressions(node.operand))
  ) {
    return true
  }
  if (ts.isObjectLiteralExpression(node) && node.properties.length === 0) return true
  if (ts.isArrayLiteralExpression(node) && node.elements.length === 0) return true
  return false
}

function normalizeRelFile(file) {
  return file.replace(/\\/g, '/')
}

function resolveConsoleImport(fromRelFile, specifier) {
  if (typeof specifier !== 'string' || !(specifier.startsWith('./') || specifier.startsWith('../'))) {
    return undefined
  }
  const dir = path.posix.dirname(fromRelFile)
  const joined = path.posix.normalize(path.posix.join(dir === '.' ? '' : dir, specifier))
  if (joined.startsWith('..') || joined.startsWith('/')) return undefined
  return joined.replace(/\.(?:tsx?|jsx?|mjs|cjs)$/, '')
}

function displayOf(tag) {
  if (typeof tag !== 'string') return undefined
  const lower = tag.toLowerCase()
  if (DEFAULT_TAG_DISPLAY.has(lower)) return DEFAULT_TAG_DISPLAY.get(lower)
  return /^[a-z][a-z0-9-]*$/.test(lower) ? 'inline' : undefined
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

function classRenderReturnExpressions(clsNode) {
  const exprs = []
  for (const member of clsNode.members ?? []) {
    const name = member.name && (ts.isIdentifier(member.name) || ts.isStringLiteralLike(member.name))
      ? member.name.text
      : undefined
    if (name !== 'render') continue
    if (ts.isMethodDeclaration(member) && member.body) {
      exprs.push(...returnExpressions(member.body))
    } else if (ts.isPropertyDeclaration(member) && member.initializer) {
      exprs.push(...functionReturnExpressions(member.initializer))
    } else if (ts.isGetAccessorDeclaration(member)) {
      for (const ret of getterExpressions(member)) {
        exprs.push(...functionReturnExpressions(ret))
      }
    }
  }
  return exprs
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
  if (!/@jsx/i.test(text)) return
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

function transpileConsoleFile(file, text) {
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
      module: ts.ModuleKind.ESNext,
      allowJs: true,
      removeComments: true,
    },
  })
  return ts.createSourceFile(file + '.js', outputText, ts.ScriptTarget.Latest, true)
}

function indexModuleExports(sourceFile) {
  const localDefs = new Map()
  const namedExports = new Map()
  const reExports = []
  const importSpecifiers = []
  const localImports = new Map()
  const namespaceImports = new Map()
  const reactNamespaces = new Set()
  const reactWrappers = new Map()
  const reactBaseClasses = new Map()
  let defaultExport
  function addLocal(name, decl) {
    const list = localDefs.get(name) ?? []
    list.push(decl)
    localDefs.set(name, list)
  }
  function staticPropKey(propName) {
    if (!propName) return undefined
    if (ts.isIdentifier(propName) || ts.isStringLiteralLike(propName)) return propName.text
    if (ts.isComputedPropertyName(propName)) return literal(propName.expression)
  }
  function findStaticObjProp(objLit, key) {
    for (const prop of objLit.properties) {
      if (ts.isPropertyAssignment(prop)) {
        const k = staticPropKey(prop.name)
        if (k === key) return prop.initializer
      } else if (ts.isShorthandPropertyAssignment(prop) && prop.name.text === key) {
        return prop.name
      } else if (ts.isMethodDeclaration(prop)) {
        const k = staticPropKey(prop.name)
        if (k === key) return prop
      }
    }
  }
  function indexBinding(pattern, initExpr, isExported) {
    const initObj = initExpr ? unwrapExpression(initExpr) : undefined
    if (ts.isIdentifier(pattern)) {
      if (initExpr) {
        addLocal(pattern.text, initExpr)
        if (isExported) namedExports.set(pattern.text, initExpr)
      } else if (isExported) {
        namedExports.set(pattern.text, { unresolvedExport: pattern })
      }
      return
    }
    if (ts.isObjectBindingPattern(pattern)) {
      for (const el of pattern.elements) {
        if (!ts.isBindingElement(el)) continue
        const key = el.propertyName
          ? staticPropKey(el.propertyName)
          : ts.isIdentifier(el.name)
            ? el.name.text
            : undefined
        const rhs =
          !el.dotDotDotToken && initObj && ts.isObjectLiteralExpression(initObj) && key
            ? findStaticObjProp(initObj, key)
            : undefined
        if (ts.isIdentifier(el.name)) {
          if (rhs) {
            addLocal(el.name.text, rhs)
            if (isExported) namedExports.set(el.name.text, rhs)
          } else if (isExported) {
            namedExports.set(el.name.text, { unresolvedExport: el })
          }
        } else {
          indexBinding(el.name, rhs, isExported)
        }
      }
      return
    }
    if (ts.isArrayBindingPattern(pattern)) {
      const exp =
        initObj && ts.isArrayLiteralExpression(initObj)
          ? expandArrayElements(initObj.elements, [])
          : { elements: [], hasDynamic: true }
      for (let i = 0; i < pattern.elements.length; i++) {
        const el = pattern.elements[i]
        if (!ts.isBindingElement(el)) continue
        const rhs = !el.dotDotDotToken && !exp.hasDynamic ? exp.elements[i] : undefined
        if (ts.isIdentifier(el.name)) {
          if (rhs) {
            addLocal(el.name.text, rhs)
            if (isExported) namedExports.set(el.name.text, rhs)
          } else if (isExported) {
            namedExports.set(el.name.text, { unresolvedExport: el })
          }
        } else {
          indexBinding(el.name, rhs, isExported)
        }
      }
    }
  }
  for (const stmt of sourceFile.statements) {
    if (ts.isImportDeclaration(stmt) && stmt.moduleSpecifier && ts.isStringLiteral(stmt.moduleSpecifier)) {
      const mod = stmt.moduleSpecifier.text
      importSpecifiers.push(mod)
      if (!stmt.importClause?.isTypeOnly) {
        if (REACT_MODULES.has(mod)) {
          if (stmt.importClause?.name) {
            reactNamespaces.add(stmt.importClause.name.text)
          }
          const bindings = stmt.importClause?.namedBindings
          if (bindings && ts.isNamespaceImport(bindings)) {
            reactNamespaces.add(bindings.name.text)
          } else if (bindings && ts.isNamedImports(bindings)) {
            for (const spec of bindings.elements) {
              if (spec.isTypeOnly) continue
              const imported = (spec.propertyName ?? spec.name).text
              if (imported === 'default') reactNamespaces.add(spec.name.text)
              if (REACT_WRAPPERS.has(imported)) reactWrappers.set(spec.name.text, imported)
              if (REACT_BASE_CLASSES.has(imported)) reactBaseClasses.set(spec.name.text, imported)
            }
          }
        } else {
          if (stmt.importClause?.name) {
            localImports.set(stmt.importClause.name.text, { mod, imported: 'default' })
          }
          const bindings = stmt.importClause?.namedBindings
          if (bindings && ts.isNamespaceImport(bindings)) {
            namespaceImports.set(bindings.name.text, mod)
          } else if (bindings && ts.isNamedImports(bindings)) {
            for (const spec of bindings.elements) {
              if (spec.isTypeOnly) continue
              const imported = (spec.propertyName ?? spec.name).text
              localImports.set(spec.name.text, { mod, imported })
            }
          }
        }
      }
    }
    const mods = ts.canHaveModifiers(stmt) ? ts.getModifiers(stmt) : undefined
    const isExported = Boolean(mods?.some((m) => m.kind === ts.SyntaxKind.ExportKeyword))
    const isDefault = Boolean(mods?.some((m) => m.kind === ts.SyntaxKind.DefaultKeyword))
    if (ts.isFunctionDeclaration(stmt)) {
      if (stmt.name) {
        addLocal(stmt.name.text, stmt)
        if (isExported) {
          if (isDefault) defaultExport = stmt
          else namedExports.set(stmt.name.text, stmt)
        }
      } else if (isExported && isDefault) {
        defaultExport = stmt
      }
    } else if (ts.isClassDeclaration(stmt)) {
      if (stmt.name) {
        addLocal(stmt.name.text, stmt)
        if (isExported) {
          if (isDefault) defaultExport = stmt
          else namedExports.set(stmt.name.text, stmt)
        }
      } else if (isExported && isDefault) {
        defaultExport = stmt
      }
    } else if (ts.isVariableStatement(stmt)) {
      for (const decl of stmt.declarationList.declarations) {
        indexBinding(decl.name, decl.initializer, isExported)
      }
    } else if (ts.isExportAssignment(stmt) && !stmt.isExportEquals) {
      defaultExport = stmt.expression
    } else if (ts.isExportDeclaration(stmt)) {
      if (stmt.isTypeOnly) continue
      const mod = stmt.moduleSpecifier && ts.isStringLiteralLike(stmt.moduleSpecifier)
        ? stmt.moduleSpecifier.text
        : undefined
      if (mod) importSpecifiers.push(mod)
      if (stmt.exportClause && ts.isNamedExports(stmt.exportClause)) {
        for (const spec of stmt.exportClause.elements) {
          if (spec.isTypeOnly) continue
          const local = (spec.propertyName ?? spec.name).text
          const exported = spec.name.text
          if (mod) {
            reExports.push({ mod, imported: local, exported })
          } else {
            namedExports.set(exported, { localRef: local })
          }
        }
      } else if (stmt.exportClause && ts.isNamespaceExport(stmt.exportClause) && mod) {
        reExports.push({ mod, namespaceExport: stmt.exportClause.name.text })
      } else if (mod && !stmt.exportClause) {
        reExports.push({ mod, star: true })
      }
    }
  }
  return {
    localDefs,
    namedExports,
    reExports,
    defaultExport,
    importSpecifiers,
    localImports,
    namespaceImports,
    reactNamespaces,
    reactWrappers,
    reactBaseClasses,
  }
}

const STREAM_PARSE_CACHE_MAX = 256
const STREAM_SCAN_CACHE_MAX = 512

function createStreamCaches() {
  return { parseCache: new Map(), scanCache: new Map() }
}

function boundedSet(map, key, value, maxSize) {
  if (map.size >= maxSize && !map.has(key)) {
    const oldest = map.keys().next().value
    map.delete(oldest)
  }
  map.set(key, value)
}

function analyze(payload, caches = null) {
  const { sources, protectedWords, attributes, maxBranches } = payload
  const rawBudget = maxBranches !== undefined && maxBranches !== null ? maxBranches : process.env.CONSOLE_PANEL_MAX_BRANCHES
  const MAX_BRANCHES = rawBudget === undefined ? 4096 : Number(rawBudget)
  if (!Number.isInteger(MAX_BRANCHES) || MAX_BRANCHES < 1) {
    throw new Error(`console_panel_text.cjs: invalid CONSOLE_PANEL_MAX_BRANCHES=${JSON.stringify(rawBudget)}`)
  }
  const words = new Set(protectedWords)
  const textAttributes = new Set([...attributes, 'defaultValue'])
  const textAttributesLower = new Set(Array.from(textAttributes, (a) => a.toLowerCase()))
  const htmlTextAttributes = new Set([...textAttributesLower, 'value', 'srcdoc'])

  function htmlBranchToChunks(branch, depth = 0) {
    const html = branch.map((chunk) => (chunk === null ? HTML_HOLE : chunk)).join('')
    const tpl = getJsdomWindow().document.createElement('template')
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
      if (FORBIDDEN_JSX_HTML_TAGS.has(tag)) {
        throw new Error(
          `console_panel_text.cjs: unsupported <${tag}> element in HTML string; ` +
            'placement reader fails closed on unrecognized prose-bearing shapes',
        )
      }
      const display = displayOf(tag)
      for (const attr of domNode.attributes) {
        const attrLower = attr.name.toLowerCase()
        if (attrLower.startsWith('on')) {
          throw new Error(
            `console_panel_text.cjs: unsupported inline HTML event handler attribute ${attr.name}; ` +
              'placement reader fails closed on unrecognized prose-bearing shapes',
          )
        }
        if (HTML_URL_ATTRS.has(attrLower)) {
          const rawUrl = attr.value ?? ''
          const normalizedUrl = rawUrl.replace(/[\u0000-\u0020]+/g, '')
          if (rawUrl.includes(HTML_HOLE) || /^(?:javascript|data|vbscript):/i.test(normalizedUrl)) {
            throw new Error(
              `console_panel_text.cjs: unsupported executable/dynamic URL in HTML ${attr.name} attribute; ` +
                'placement reader fails closed on unrecognized prose-bearing shapes',
            )
          }
        }
        if (!htmlTextAttributes.has(attrLower)) continue
        if (attrLower === 'srcdoc') {
          if (depth >= 8) {
            throw new Error(
              `console_panel_text.cjs: unsupported nested srcdoc depth (${depth}); ` +
                'placement reader fails closed on unrecognized prose-bearing shapes',
            )
          }
          const sub = htmlBranchToChunks([attr.value ?? ''], depth + 1)
          attrChunks.push(null, ...sub.chunks, null, ...sub.attrChunks, null)
          continue
        }
        const parts = (attr.value ?? '').split(HTML_HOLE)
        attrChunks.push(null)
        for (let i = 0; i < parts.length; i++) {
          if (i > 0) attrChunks.push(null)
          if (parts[i]) attrChunks.push(parts[i])
        }
        attrChunks.push(null)
      }
      if (tag === 'br') {
        chunks.push(' ')
        return
      }
      if (!isInlineDisplay(display)) chunks.push(null)
      const children = tag === 'template' && domNode.content ? domNode.content.childNodes : domNode.childNodes
      for (const child of children) walkDom(child)
      if (!isInlineDisplay(display)) chunks.push(null)
    }
    for (const child of tpl.content.childNodes) walkDom(child)
    return { chunks, attrChunks }
  }

  const parsedModules = new Map()
  const sourceHashByRel = caches ? new Map() : null
  for (const [file, text] of Object.entries(sources)) {
    const relFile = normalizeRelFile(file)
    let entry
    if (caches) {
      const textHash = crypto.createHash('sha256').update(text).digest('hex')
      sourceHashByRel.set(relFile, textHash)
      const parseKey = `${file}\0${textHash}`
      entry = caches.parseCache.get(parseKey)
      if (!entry) {
        const sf = transpileConsoleFile(file, text)
        entry = { file, relFile, source: sf, ...indexModuleExports(sf) }
        boundedSet(caches.parseCache, parseKey, entry, STREAM_PARSE_CACHE_MAX)
      }
    } else {
      const sf = transpileConsoleFile(file, text)
      entry = { file, relFile, source: sf, ...indexModuleExports(sf) }
    }
    parsedModules.set(relFile, entry)
  }

function resolveParsedModule(fromRelFile, specifier) {
  const base = resolveConsoleImport(fromRelFile, specifier)
  if (!base) return undefined
  for (const cand of [
    base,
    base + '.tsx',
    base + '.ts',
    base + '.jsx',
    base + '.js',
    base + '/index.tsx',
    base + '/index.ts',
    base + '/index.jsx',
    base + '/index.js',
  ]) {
    if (parsedModules.has(cand)) return parsedModules.get(cand)
  }
}

function scan(file, text) {
  const relFile = normalizeRelFile(file)
  const modRecord = parsedModules.get(relFile)
  const source = modRecord ? modRecord.source : transpileConsoleFile(file, text)
  const counts = new Map()
  const handledNodes = new Set()
  const inspectedComponentReturns = new Set()
  const factoryAliases = new Map()
  const boundFactoryAliases = new Map()
  const allowedFactoryNodes = new Set()
  const reactNamespaces = new Set()
  const nonReactDecls = new Map()
  const importedReactBuiltins = new Set()
  const importedFormatters = new Map()
  const formatterLocalDecls = new Map()
  const shadowedFormatters = new Set()
  const checkedLedgerDecls = { count: 0, shadowed: false }
  const componentDefs = new Map()
  const staticMemberDefs = new Map()
  const unresolvedComponentBindings = new Set()
  const importedConsoleComponents = new Map()
  const importedConsoleNamespaces = new Map()
  const importedExternalNames = new Set()
  const contextBindings = new Set()
  const errorClasses = new Set(ERROR_NAMES)
  const classDecls = []
  const getAccessorDecls = []
  const allStateSetters = new Set()
  const useStateSetters = new Set()
  const nonUseStateSetterDecls = new Set()
  const useReducerSetters = new Set()
  const stateTupleVars = new Set()
  const reactHookAliases = new Map()
  const reactWrapperAliases = new Map()
  const reactBaseClassAliases = new Map()
  const allowedHookNodes = new Set()
  const allowedSetterNodes = new Set()
  const allowedReflectNodes = new Set()
  const allowedIndirectNodes = new Set()
  const checkedObjectHelperNodes = new Set()
  const allowedObjectHelperMemberNodes = new Set()
  const localDeclaredNames = new Set()
  const localCallableContainers = new Set()
  const localCallableNames = new Set()
  const guaranteedFnBindings = new Set()
  const unsafeTimerBindingNames = new Set()
  const staticPrimitiveMaps = new Set()
  const unsafeStaticMapNames = new Set()
  const immutableConstStrings = new Map()
  const unsafeConstStringNames = new Set()
  const openPropAliases = new Set()
  const callDestructuredBindings = new Set()
  const importedConsoleHooks = new Map()
  const consoleHookLocalDecls = new Map()
  const shadowedConsoleHooks = new Set()
  const boundStateHookCalls = new Set()
  const allowedProtoNodes = new Set()
  const allowedContextNodes = new Set()
  const useMemoVars = new Set()
  const refCurrentAliases = new Set()
  let activeParamEnv = null

  function failBudget(node, count) {
    const sf = node?.getSourceFile?.() ?? source
    const sfFile = sf === source ? file : sf.fileName.replace(/\.js$/, '')
    const line = node ? sf.getLineAndCharacterOfPosition(node.getStart(sf)).line + 1 : 1
    throw new Error(
      `console_panel_text.cjs: ${sfFile}:${line}: expression exceeds ${MAX_BRANCHES} text branches (${count}); simplify or split`,
    )
  }

  function failUnsupported(node, category, detail) {
    const sf = node?.getSourceFile?.() ?? source
    const sfFile = sf === source ? file : sf.fileName.replace(/\.js$/, '')
    const line = node ? sf.getLineAndCharacterOfPosition(node.getStart(sf)).line + 1 : 1
    const kind = node ? ts.SyntaxKind[node.kind] : 'Unknown'
    const suffix = detail ? `: ${detail}` : ''
    throw new Error(
      `console_panel_text.cjs: ${sfFile}:${line}: unsupported ${category} (${kind}${suffix}); ` +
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
      const arg = unwrapExpression(node.argumentExpression)
      if (ts.isNumericLiteral(arg)) return arg.text
      return staticString(arg)
    }
  }

  function isGlobalNamed(expr, name) {
    const node = unwrapExpression(expr)
    if (ts.isIdentifier(node)) return node.text === name && !isLexicallyBound(node, name)
    if (ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node)) {
      const obj = unwrapExpression(node.expression)
      if (ts.isIdentifier(obj) && GLOBAL_OBJECT_NAMES.has(obj.text) && !isLexicallyBound(obj, obj.text)) {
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

  function isIndirectFnMethod(expr) {
    const fnProto = isFunctionPrototypeMethod(expr)
    if (fnProto) return fnProto
    const node = unwrapExpression(expr)
    if (!(ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node))) return undefined
    const method = memberName(node)
    if (method === 'call' || method === 'apply' || method === 'bind') return method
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
    const reflectNodes = []
    const indirectNodes = []
    const protoNodes = []
    let wasIndirect = false
    collectCommaLefts(node.expression, extraVisited)
    let callee = unwrapExpression(node.expression)
    const initial = expandArrayElements(node.arguments ?? [], extraVisited)
    let args = initial.elements
    let hasDynamicArgs = initial.hasDynamic
    let isCall = ts.isCallExpression(node)

    function recordFnProtoNode(expr) {
      const n = unwrapExpression(expr)
      if (ts.isPropertyAccessExpression(n) || ts.isElementAccessExpression(n)) {
        const p = unwrapExpression(n.expression)
        if (ts.isPropertyAccessExpression(p) || ts.isElementAccessExpression(p)) {
          if (memberName(p) === 'prototype') {
            protoNodes.push(p)
            protoNodes.push(unwrapExpression(p.expression))
          }
        }
      }
    }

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
            wasIndirect = true
            indirectNodes.push(callee)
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
            if (reflArgs.length >= 3 && isIndirectFnMethod(reflArgs[0]) === 'bind') {
              wasIndirect = true
              indirectNodes.push(callee)
              reflectNodes.push(unwrapExpression(innerExpr.expression))
              recordFnProtoNode(reflArgs[0])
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
          const fnProtoMethod = isIndirectFnMethod(innerExpr.expression)
          if (fnProtoMethod === 'bind' && (innerProp === 'call' || innerProp === 'apply')) {
            wasIndirect = true
            indirectNodes.push(callee)
            recordFnProtoNode(innerExpr.expression)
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
          wasIndirect = true
          indirectNodes.push(node)
          reflectNodes.push(unwrapExpression(callee.expression))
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
          wasIndirect = true
          indirectNodes.push(node)
          reflectNodes.push(unwrapExpression(callee.expression))
          const fnProto = isIndirectFnMethod(args[0])
          if (fnProto) {
            recordFnProtoNode(args[0])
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

      const fnProto = isIndirectFnMethod(callee.expression)
      if (fnProto && fnProto !== 'bind' && (prop === 'call' || prop === 'apply')) {
        wasIndirect = true
        indirectNodes.push(node)
        recordFnProtoNode(callee.expression)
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

      if (prop === 'call') {
        wasIndirect = true
        indirectNodes.push(node)
        collectMemberExtras(callee, extraVisited)
        if (args.length && args[0]) extraVisited.push(args[0])
        callee = unwrapExpression(callee.expression)
        args = args.slice(1)
        continue
      }

      if (prop === 'apply') {
        wasIndirect = true
        indirectNodes.push(node)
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
    return { callee, args, extraVisited, hasDynamicArgs, wasIndirect, reflectNodes, indirectNodes, protoNodes }
  }

  function markAllowedIndirect(inv, node) {
    if (node) allowedIndirectNodes.add(node)
    if (!inv) return
    for (const n of inv.indirectNodes ?? []) allowedIndirectNodes.add(n)
    for (const n of inv.reflectNodes ?? []) allowedReflectNodes.add(n)
    for (const n of inv.protoNodes ?? []) allowedProtoNodes.add(n)
  }

  function markAllowedFactoryRef(expr) {
    const node = unwrapExpression(expr)
    allowedFactoryNodes.add(node)
    if (ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node)) {
      allowedFactoryNodes.add(node.expression)
      allowedFactoryNodes.add(unwrapExpression(node.expression))
      if (ts.isPropertyAccessExpression(node)) allowedFactoryNodes.add(node.name)
    }
  }

  function expandCalleeBranches(expr, extraVisited) {
    if (extraVisited) collectCommaLefts(expr, extraVisited)
    const node = unwrapExpression(expr)
    if (ts.isConditionalExpression(node)) {
      if (extraVisited) extraVisited.push(node.condition)
      return [
        ...expandCalleeBranches(node.whenTrue, extraVisited),
        ...expandCalleeBranches(node.whenFalse, extraVisited),
      ]
    }
    if (ts.isBinaryExpression(node)) {
      const op = node.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) {
        if (extraVisited) extraVisited.push(node.left)
        return expandCalleeBranches(node.right, extraVisited)
      }
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        return [
          ...expandCalleeBranches(node.left, extraVisited),
          ...expandCalleeBranches(node.right, extraVisited),
        ]
      }
    }
    return [node]
  }

  function resolveBoundFactoryInit(expr) {
    const node = unwrapExpression(expr)
    if (!ts.isCallExpression(node)) return undefined
    const innerExpr = unwrapExpression(node.expression)
    if (!(ts.isPropertyAccessExpression(innerExpr) || ts.isElementAccessExpression(innerExpr))) return undefined
    const prop = memberName(innerExpr)
    if (prop !== 'bind') return undefined
    const targetExpr = unwrapExpression(innerExpr.expression)
    const baseKind = factoryKindOfExpr(targetExpr)
    const baseBound = !baseKind && ts.isIdentifier(targetExpr) ? boundFactoryAliases.get(targetExpr.text) : undefined
    const kind = baseKind ?? baseBound?.kind
    if (!kind) return undefined
    const exp = expandArrayElements(node.arguments ?? [], [])
    if (exp.hasDynamic) return undefined
    markAllowedFactoryRef(targetExpr)
    allowedIndirectNodes.add(node)
    return {
      kind,
      boundArgs: [...(baseBound?.boundArgs ?? []), ...exp.elements.slice(1)],
    }
  }

  function factoryKindOfExpr(expr) {
    const node = unwrapExpression(expr)
    if (ts.isIdentifier(node)) {
      return FACTORY_KINDS.get(node.text) ?? factoryAliases.get(node.text) ?? boundFactoryAliases.get(node.text)?.kind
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
    const inv = unwrapInvocation(node)
    const { callee, args, extraVisited, hasDynamicArgs } = inv
    const branches = expandCalleeBranches(callee, extraVisited)
    const resolvedKinds = []
    let boundPrefix
    for (const branch of branches) {
      const k = factoryKindOfExpr(branch)
      if (k) {
        markAllowedFactoryRef(branch)
        const b = ts.isIdentifier(branch) ? boundFactoryAliases.get(branch.text) : undefined
        if (b && branches.length > 1) {
          failUnsupported(node, 'conditional bound React factory callee', k)
        }
        if (b) boundPrefix = b.boundArgs
      }
      resolvedKinds.push(k)
    }
    const found = resolvedKinds.filter(Boolean)
    if (found.length) {
      const firstKind = found[0]
      if (found.length !== branches.length || !found.every((k) => k === firstKind)) {
        failUnsupported(node, 'conditional React factory callee', firstKind)
      }
      if (hasDynamicArgs) failUnsupported(node, 'dynamic argument spread or apply', firstKind)
      markAllowedIndirect(inv, node)
      const fullArgs = boundPrefix ? [...boundPrefix, ...args] : args
      return { kind: firstKind, args: fullArgs, extraVisited }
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
        if (names.includes('__proto__')) {
          const protoVals = ts.isPropertyAssignment(prop)
            ? [prop.initializer]
            : ts.isShorthandPropertyAssignment(prop)
              ? [prop.name]
              : ts.isGetAccessorDeclaration(prop)
                ? getterExpressions(prop)
                : []
          for (const pv of protoVals) {
            if (!pv || isNullishLiteral(pv)) continue
            if (strict && isBenignRuntimeLeaf(pv)) {
              failUnsupported(pv, '__proto__ in property descriptor')
            }
            out.push(...descriptorValues(pv, strict))
          }
          continue
        }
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
            const rets = getterExpressions(prop)
            if (!rets.length && strict) failUnsupported(prop, 'property descriptor getter without return')
            for (const ret of rets) {
              if (!isFunctionExpr(ret) && strict) {
                failUnsupported(ret, 'property descriptor getter')
              }
              out.push(...functionReturnExpressions(ret))
            }
          }
        }
      }
      return out
    }
    const assignArgs = isObjectAssignCall(node)
    if (assignArgs) {
      checkedObjectHelperNodes.add(node)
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
        if (names.includes('__proto__')) {
          const protoVals = ts.isPropertyAssignment(prop)
            ? [prop.initializer]
            : ts.isShorthandPropertyAssignment(prop)
              ? [prop.name]
              : ts.isGetAccessorDeclaration(prop)
                ? getterExpressions(prop)
                : []
          for (const pv of protoVals) {
            if (!pv || isNullishLiteral(pv)) continue
            if (strict && isBenignRuntimeLeaf(pv)) {
              failUnsupported(pv, '__proto__ in descriptor map')
            }
            collectDescriptorMap(pv, recordFn, strict)
          }
          continue
        }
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
      checkedObjectHelperNodes.add(node)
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

  function recordFormatterLocalDecl(name, isTopLevel) {
    localDeclaredNames.add(name)
    if (name === 'checkedLedger') {
      checkedLedgerDecls.count += 1
      if (!isTopLevel || checkedLedgerDecls.count > 1) checkedLedgerDecls.shadowed = true
    }
    if (CONSOLE_HOOK_IMPORTS.has(name) || CONSOLE_HOOK_HOMES.has(name)) {
      const prevH = consoleHookLocalDecls.get(name) ?? 0
      consoleHookLocalDecls.set(name, prevH + 1)
      if (!isTopLevel || prevH >= 1 || importedConsoleHooks.has(name)) {
        shadowedConsoleHooks.add(name)
      }
    }
    if (!FORMATTER_IMPORTS.has(name) && !FORMATTER_HOME_FILES.has(name)) return
    const prev = formatterLocalDecls.get(name) ?? 0
    formatterLocalDecls.set(name, prev + 1)
    if (!isTopLevel || prev >= 1 || importedFormatters.has(name)) {
      shadowedFormatters.add(name)
    }
  }

  function isAllowedConsoleHook(name) {
    if (shadowedConsoleHooks.has(name)) return false
    if (importedConsoleHooks.has(name)) return true
    const homes = CONSOLE_HOOK_HOMES.get(name)
    if (homes && homes.has(relFile) && (consoleHookLocalDecls.get(name) ?? 0) === 1) return true
    return false
  }

  function recordNonReactDecl(name, declNode) {
    if (!nonReactDecls.has(name)) nonReactDecls.set(name, declNode)
  }

  function canonicalReactHook(expr) {
    const node = unwrapExpression(expr)
    if (ts.isIdentifier(node)) {
      if (reactHookAliases.has(node.text)) return reactHookAliases.get(node.text)
      return undefined
    }
    if (ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node)) {
      const base = unwrapExpression(node.expression)
      const prop = memberName(node)
      if (ts.isIdentifier(base) && reactNamespaces.has(base.text) && prop) {
        if (ALLOWED_REACT_HOOKS.has(prop) || prop === 'createContext') return prop
      }
    }
    return undefined
  }

  function canonicalReactWrapper(expr, modCtx = null) {
    const node = unwrapExpression(expr)
    const wrapperMap = modCtx ? modCtx.reactWrappers : reactWrapperAliases
    const nsSet = modCtx ? modCtx.reactNamespaces : reactNamespaces
    if (ts.isIdentifier(node)) {
      if (wrapperMap && wrapperMap.has(node.text)) return wrapperMap.get(node.text)
      return undefined
    }
    if (ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node)) {
      const base = unwrapExpression(node.expression)
      const prop = memberName(node)
      if (ts.isIdentifier(base) && nsSet && nsSet.has(base.text) && prop && REACT_WRAPPERS.has(prop)) {
        return prop
      }
    }
    return undefined
  }

  function isReactBaseClass(expr, modCtx = null) {
    const node = unwrapExpression(expr)
    const baseMap = modCtx ? modCtx.reactBaseClasses : reactBaseClassAliases
    const nsSet = modCtx ? modCtx.reactNamespaces : reactNamespaces
    if (ts.isIdentifier(node)) {
      return Boolean(baseMap && baseMap.has(node.text))
    }
    if (ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node)) {
      const base = unwrapExpression(node.expression)
      const prop = memberName(node)
      return Boolean(ts.isIdentifier(base) && nsSet && nsSet.has(base.text) && prop && REACT_BASE_CLASSES.has(prop))
    }
    return false
  }

  function markAllowedHookRef(expr) {
    const node = unwrapExpression(expr)
    allowedHookNodes.add(node)
    if (ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node)) {
      allowedHookNodes.add(node.expression)
      allowedHookNodes.add(unwrapExpression(node.expression))
      if (ts.isPropertyAccessExpression(node)) allowedHookNodes.add(node.name)
    }
  }

  function isReactHookCall(expr, hookName) {
    const node = unwrapExpression(expr)
    if (!ts.isCallExpression(node)) return undefined
    const canonical = canonicalReactHook(node.expression)
    if (canonical === hookName) return node
  }

  function isUseStateCall(expr) {
    return isReactHookCall(expr, 'useState')
  }

  function isUseReducerCall(expr) {
    return isReactHookCall(expr, 'useReducer')
  }

  function isCreateContextCall(expr) {
    return isReactHookCall(expr, 'createContext')
  }

  function findObjectLiteralPropExpr(objLit, key) {
    for (const prop of objLit.properties) {
      if (ts.isPropertyAssignment(prop)) {
        const { names } = propertyNames(prop.name)
        if (names.includes(key)) return prop.initializer
      } else if (ts.isShorthandPropertyAssignment(prop) && prop.name.text === key) {
        return prop.name
      }
    }
  }

  function exprMayBeCallable(expr) {
    if (!expr) return false
    const u = unwrapExpression(expr)
    if (isFunctionExpr(u) || ts.isClassExpression(u)) return true
    if (isReactHookCall(u, 'useCallback')) return true
    const assignArgs = isObjectAssignCall(u)
    if (assignArgs && assignArgs[0] && exprMayBeCallable(assignArgs[0])) return true
    if (ts.isIdentifier(u) && localCallableNames.has(u.text)) return true
    if (ts.isConditionalExpression(u)) {
      return exprMayBeCallable(u.whenTrue) || exprMayBeCallable(u.whenFalse)
    }
    if (ts.isBinaryExpression(u)) {
      const op = u.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) return exprMayBeCallable(u.right)
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        return exprMayBeCallable(u.left) || exprMayBeCallable(u.right)
      }
    }
    return false
  }

  function exprContainsCallable(expr, seen = new Set(), modCtx = null) {
    if (!expr) return false
    const u = unwrapExpression(expr)
    if (seen.has(u)) return false
    seen.add(u)
    if (ts.isFunctionDeclaration(u) || ts.isClassDeclaration(u)) return true
    if (!modCtx && exprMayBeCallable(u)) return true
    if (modCtx && (isFunctionExpr(u) || ts.isClassExpression(u))) return true
    if (ts.isIdentifier(u)) {
      if (modCtx) {
        if (
          modCtx.localImports?.has(u.text) ||
          modCtx.namespaceImports?.has(u.text) ||
          (modCtx.localDefs?.get(u.text) ?? []).some((d) => exprContainsCallable(d, seen, modCtx))
        ) {
          return true
        }
        return false
      }
      if (
        localCallableNames.has(u.text) ||
        localCallableContainers.has(u.text) ||
        importedConsoleComponents.has(u.text) ||
        importedConsoleNamespaces.has(u.text)
      ) {
        return true
      }
      return false
    }
    if (ts.isObjectLiteralExpression(u)) {
      for (const prop of u.properties) {
        if (ts.isMethodDeclaration(prop) || ts.isGetAccessorDeclaration(prop) || ts.isSetAccessorDeclaration(prop)) {
          return true
        }
        if (ts.isPropertyAssignment(prop) && exprContainsCallable(prop.initializer, seen, modCtx)) return true
        if (ts.isShorthandPropertyAssignment(prop) && exprContainsCallable(prop.name, seen, modCtx)) return true
        if (ts.isSpreadAssignment(prop) && exprContainsCallable(prop.expression, seen, modCtx)) return true
      }
      return false
    }
    if (ts.isArrayLiteralExpression(u)) {
      for (const el of u.elements) {
        if (ts.isSpreadElement(el)) {
          if (exprContainsCallable(el.expression, seen, modCtx)) return true
        } else if (exprContainsCallable(el, seen, modCtx)) {
          return true
        }
      }
      return false
    }
    if (ts.isConditionalExpression(u)) {
      return exprContainsCallable(u.whenTrue, seen, modCtx) || exprContainsCallable(u.whenFalse, seen, modCtx)
    }
    if (ts.isBinaryExpression(u)) {
      const op = u.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) return exprContainsCallable(u.right, seen, modCtx)
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        return exprContainsCallable(u.left, seen, modCtx) || exprContainsCallable(u.right, seen, modCtx)
      }
    }
    if (ts.isPropertyAccessExpression(u) || ts.isElementAccessExpression(u)) {
      return exprContainsCallable(u.expression, seen, modCtx)
    }
    if (ts.isCallExpression(u)) {
      const freezeArgs = objectStaticCall(u, 'freeze')
      if (freezeArgs && freezeArgs[0]) {
        return exprContainsCallable(freezeArgs[0], seen, modCtx)
      }
      const assignArgs = isObjectAssignCall(u)
      if (assignArgs) {
        return assignArgs.some((a) => a && exprContainsCallable(a, seen, modCtx))
      }
      const fromEntriesArgs = objectStaticCall(u, 'fromEntries')
      if (fromEntriesArgs && fromEntriesArgs[0]) {
        return exprContainsCallable(fromEntriesArgs[0], seen, modCtx)
      }
      const createArgs = objectStaticCall(u, 'create')
      if (createArgs) {
        return createArgs.some((a) => a && exprContainsCallable(a, seen, modCtx))
      }
    }
    return false
  }

  function isSafeTimerCallbackName(idNode) {
    return (
      ts.isIdentifier(idNode) &&
      isLexicallyBound(idNode, idNode.text) &&
      guaranteedFnBindings.has(idNode.text) &&
      !unsafeTimerBindingNames.has(idNode.text)
    )
  }

  function isPrimitiveLiteralExpr(expr) {
    if (!expr) return false
    const u = unwrapExpression(expr)
    if (
      ts.isStringLiteralLike(u) ||
      ts.isNoSubstitutionTemplateLiteral(u) ||
      ts.isNumericLiteral(u) ||
      u.kind === ts.SyntaxKind.TrueKeyword ||
      u.kind === ts.SyntaxKind.FalseKeyword ||
      u.kind === ts.SyntaxKind.NullKeyword ||
      u.kind === ts.SyntaxKind.UndefinedKeyword ||
      (ts.isIdentifier(u) && u.text === 'undefined')
    ) {
      return true
    }
    if (
      ts.isPrefixUnaryExpression(u) &&
      (u.operator === ts.SyntaxKind.MinusToken || u.operator === ts.SyntaxKind.PlusToken)
    ) {
      return ts.isNumericLiteral(unwrapExpression(u.operand))
    }
    if (ts.isBinaryExpression(u) && u.operatorToken.kind === ts.SyntaxKind.PlusToken) {
      return isPrimitiveLiteralExpr(u.left) && isPrimitiveLiteralExpr(u.right)
    }
    return false
  }

  function isStaticPrimitiveMapLiteral(expr) {
    let u = unwrapExpression(expr)
    while (ts.isCallExpression(u)) {
      const freezeArgs = objectStaticCall(u, 'freeze')
      if (!freezeArgs || freezeArgs.length !== 1 || !freezeArgs[0]) break
      u = unwrapExpression(freezeArgs[0])
    }
    if (!ts.isObjectLiteralExpression(u)) return false
    for (const prop of u.properties) {
      if (!ts.isPropertyAssignment(prop)) return false
      if (
        !(
          ts.isIdentifier(prop.name) ||
          ts.isStringLiteralLike(prop.name) ||
          ts.isNumericLiteral(prop.name)
        )
      ) {
        return false
      }
      const key = prop.name.text
      if (key === '__proto__' || key === 'constructor' || key === 'prototype') return false
      if (!isPrimitiveLiteralExpr(prop.initializer)) return false
    }
    return true
  }

  function isImmutableStaticPrimitiveMap(name) {
    return staticPrimitiveMaps.has(name) && !unsafeStaticMapNames.has(name)
  }

  function collectBindingPattern(pattern, initExpr, isTopLevel, fromCallInit = false) {
    const initObj = initExpr ? unwrapExpression(initExpr) : undefined
    if (initObj && ts.isIdentifier(initObj) && (GLOBAL_OBJECT_NAMES.has(initObj.text) || initObj.text === 'Object')) {
      failUnsupported(pattern, 'destructuring of global or Object builtin', initObj.text)
    }
    const stateHookInit = initObj && (isUseStateCall(initObj) || isUseReducerCall(initObj))
    const isCallLikeInit = Boolean(
      fromCallInit ||
        (initObj &&
          !stateHookInit &&
          (ts.isCallExpression(initObj) || ts.isNewExpression(initObj) || ts.isAwaitExpression(initObj))),
    )
    if (ts.isObjectBindingPattern(pattern)) {
      if (stateHookInit) {
        failUnsupported(pattern, 'object destructuring of state hook')
      }
      if (initObj && ts.isIdentifier(initObj) && contextBindings.has(initObj.text)) {
        failUnsupported(pattern, 'destructuring of React Context', initObj.text)
      }
      const isReactInit = Boolean(initObj && ts.isIdentifier(initObj) && reactNamespaces.has(initObj.text))
      const hasRest = pattern.elements.some((el) => Boolean(el.dotDotDotToken))
      if (isReactInit && hasRest) {
        failUnsupported(pattern, 'rest destructuring of React namespace', initObj.text)
      }
      let allStaticReactProps = isReactInit
      for (const binding of pattern.elements) {
        const propKey = binding.propertyName
          ? ts.isIdentifier(binding.propertyName) ||
            ts.isStringLiteralLike(binding.propertyName) ||
            ts.isNumericLiteral(binding.propertyName)
            ? binding.propertyName.text
            : ts.isComputedPropertyName(binding.propertyName)
              ? staticString(binding.propertyName.expression)
              : undefined
          : ts.isIdentifier(binding.name)
            ? binding.name.text
            : undefined
        if (
          propKey &&
          (FORBIDDEN_GLOBAL_MEMBERS.has(propKey) ||
            GLOBAL_OBJECT_NAMES.has(propKey) ||
            (DOM_FORBIDDEN_METHODS.has(propKey) && !(isReactInit && ALLOWED_REACT_IMPORTS.has(propKey))) ||
            FORBIDDEN_OBJECT_META_DESTRUCTURE.has(propKey) ||
            propKey === 'Object' ||
            propKey === 'constructor' ||
            propKey === 'prototype' ||
            propKey === '__proto__' ||
            propKey === 'location' ||
            propKey === 'open' ||
            propKey === 'customElements' ||
            propKey === 'toPrimitive' ||
            FORBIDDEN_DOM_WINDOW_PROPS.has(propKey) ||
            FORBIDDEN_BROWSER_DIALOGS.has(propKey) ||
            FORBIDDEN_TIMER_FUNCS.has(propKey))
        ) {
          failUnsupported(binding, 'forbidden member destructuring', propKey)
        }
        if (isReactInit && !propKey) allStaticReactProps = false
        if (propKey && FORBIDDEN_DECODE_CALLS.has(propKey)) {
          failUnsupported(binding, 'destructuring of dynamic string decoding function', propKey)
        }
        const rhs =
          initObj && ts.isObjectLiteralExpression(initObj) && propKey
            ? findObjectLiteralPropExpr(initObj, propKey)
            : undefined
        if (ts.isIdentifier(binding.name)) {
          recordFormatterLocalDecl(binding.name.text, isTopLevel)
          nonUseStateSetterDecls.add(binding.name.text)
          unsafeTimerBindingNames.add(binding.name.text)
          unsafeStaticMapNames.add(binding.name.text)
          unsafeConstStringNames.add(binding.name.text)
          if (propKey === 'current' || (rhs && lhsContainsCurrentProp(rhs))) {
            refCurrentAliases.add(binding.name.text)
          }
          if (isReactInit) {
            if (!propKey || !ALLOWED_REACT_IMPORTS.has(propKey)) {
              failUnsupported(binding, 'non-allowlisted React namespace member', propKey || 'dynamic')
            }
            if (FACTORY_KINDS.has(propKey)) {
              factoryAliases.set(binding.name.text, FACTORY_KINDS.get(propKey))
            } else if (REACT_BUILTIN_COMPONENTS.has(propKey)) {
              importedReactBuiltins.add(binding.name.text)
            } else if (ALLOWED_REACT_HOOKS.has(propKey) || propKey === 'createContext') {
              reactHookAliases.set(binding.name.text, propKey)
            } else if (REACT_WRAPPERS.has(propKey)) {
              reactWrapperAliases.set(binding.name.text, propKey)
            } else if (REACT_BASE_CLASSES.has(propKey)) {
              reactBaseClassAliases.set(binding.name.text, propKey)
            }
          } else if (rhs) {
            const kind = factoryKindOfExpr(rhs)
            if (kind) {
              markAllowedFactoryRef(rhs)
              factoryAliases.set(binding.name.text, kind)
            } else {
              const bound = resolveBoundFactoryInit(rhs)
              if (bound) boundFactoryAliases.set(binding.name.text, bound)
            }
            const hookAlias = canonicalReactHook(rhs)
            const wrapperAlias = canonicalReactWrapper(rhs)
            const isBaseClsAlias = isReactBaseClass(rhs)
            if (hookAlias) {
              if (REACT_RESERVED_NAMES.has(binding.name.text)) {
                recordNonReactDecl(binding.name.text, binding)
              }
              markAllowedHookRef(rhs)
              reactHookAliases.set(binding.name.text, hookAlias)
            } else if (wrapperAlias) {
              if (REACT_RESERVED_NAMES.has(binding.name.text)) {
                recordNonReactDecl(binding.name.text, binding)
              }
              reactWrapperAliases.set(binding.name.text, wrapperAlias)
            } else if (isBaseClsAlias) {
              if (REACT_RESERVED_NAMES.has(binding.name.text)) {
                recordNonReactDecl(binding.name.text, binding)
              }
              reactBaseClassAliases.set(binding.name.text, calleeName(rhs) || 'Component')
            } else {
              recordNonReactDecl(binding.name.text, binding)
            }
            if (exprMayBeCallable(rhs)) {
              localCallableNames.add(binding.name.text)
            }
            if (exprContainsCallable(rhs)) {
              localCallableContainers.add(binding.name.text)
            }
            const list = componentDefs.get(binding.name.text) ?? []
            list.push(rhs)
            componentDefs.set(binding.name.text, list)
            if (isCreateContextCall(rhs)) contextBindings.add(binding.name.text)
          } else {
            recordNonReactDecl(binding.name.text, binding)
            const kind = propKey && !initObj?.kind ? undefined : propKey ? FACTORY_KINDS.get(propKey) : undefined
            if (kind) {
              factoryAliases.set(binding.name.text, kind)
            }
            unresolvedComponentBindings.add(binding.name.text)
            if (isCallLikeInit) callDestructuredBindings.add(binding.name.text)
          }
        } else if (ts.isObjectBindingPattern(binding.name) || ts.isArrayBindingPattern(binding.name)) {
          if (isReactInit) {
            failUnsupported(binding, 'nested destructuring of React namespace', initObj.text)
          }
          collectBindingPattern(binding.name, rhs, isTopLevel, isCallLikeInit && !rhs)
        }
      }
      if (isReactInit && allStaticReactProps) {
        allowedFactoryNodes.add(initObj)
      }
      return
    }
    if (ts.isArrayBindingPattern(pattern)) {
      const hookCall = stateHookInit
      if (hookCall) {
        boundStateHookCalls.add(hookCall)
        if (pattern.elements.length > 2) {
          failUnsupported(pattern, 'state hook destructuring beyond 2-tuple')
        }
        for (const el of pattern.elements) {
          if (ts.isOmittedExpression(el)) continue
          if (el.dotDotDotToken) {
            failUnsupported(el, 'rest destructuring of state hook')
          }
          if (!ts.isIdentifier(el.name)) {
            failUnsupported(el, 'nested destructuring of state hook')
          }
        }
        if (pattern.elements.length >= 2) {
          const setterEl = pattern.elements[1]
          if (ts.isBindingElement(setterEl) && ts.isIdentifier(setterEl.name)) {
            allStateSetters.add(setterEl.name.text)
            if (initObj && isUseReducerCall(initObj)) {
              useReducerSetters.add(setterEl.name.text)
            } else if (initObj && isUseStateCall(initObj)) {
              useStateSetters.add(setterEl.name.text)
            }
          }
        }
      }
      if (initObj && ts.isArrayLiteralExpression(initObj)) {
        const exp = expandArrayElements(initObj.elements, [])
        for (let i = 0; i < pattern.elements.length; i++) {
          const el = pattern.elements[i]
          if (!ts.isBindingElement(el)) continue
          const rhs = exp.elements[i]
          if (ts.isIdentifier(el.name)) {
            recordFormatterLocalDecl(el.name.text, isTopLevel)
            nonUseStateSetterDecls.add(el.name.text)
            unsafeTimerBindingNames.add(el.name.text)
            unsafeStaticMapNames.add(el.name.text)
            unsafeConstStringNames.add(el.name.text)
            if (rhs) {
              const kind = factoryKindOfExpr(rhs)
              if (kind) {
                markAllowedFactoryRef(rhs)
                factoryAliases.set(el.name.text, kind)
              } else {
                const bound = resolveBoundFactoryInit(rhs)
                if (bound) boundFactoryAliases.set(el.name.text, bound)
              }
              const hookAlias = canonicalReactHook(rhs)
              const wrapperAlias = canonicalReactWrapper(rhs)
              const isBaseClsAlias = isReactBaseClass(rhs)
              if (hookAlias) {
                if (REACT_RESERVED_NAMES.has(el.name.text)) {
                  recordNonReactDecl(el.name.text, el)
                }
                markAllowedHookRef(rhs)
                reactHookAliases.set(el.name.text, hookAlias)
              } else if (wrapperAlias) {
                if (REACT_RESERVED_NAMES.has(el.name.text)) {
                  recordNonReactDecl(el.name.text, el)
                }
                reactWrapperAliases.set(el.name.text, wrapperAlias)
              } else if (isBaseClsAlias) {
                if (REACT_RESERVED_NAMES.has(el.name.text)) {
                  recordNonReactDecl(el.name.text, el)
                }
                reactBaseClassAliases.set(el.name.text, calleeName(rhs) || 'Component')
              } else {
                recordNonReactDecl(el.name.text, el)
              }
              if (exprMayBeCallable(rhs)) {
                localCallableNames.add(el.name.text)
              }
              if (exprContainsCallable(rhs)) {
                localCallableContainers.add(el.name.text)
              }
              if (lhsContainsCurrentProp(rhs)) {
                refCurrentAliases.add(el.name.text)
              }
              const list = componentDefs.get(el.name.text) ?? []
              list.push(rhs)
              componentDefs.set(el.name.text, list)
              if (isCreateContextCall(rhs)) contextBindings.add(el.name.text)
            } else {
              recordNonReactDecl(el.name.text, el)
              unresolvedComponentBindings.add(el.name.text)
            }
          } else if (ts.isObjectBindingPattern(el.name) || ts.isArrayBindingPattern(el.name)) {
            collectBindingPattern(el.name, rhs, isTopLevel)
          }
        }
      } else {
        for (let i = 0; i < pattern.elements.length; i++) {
          const el = pattern.elements[i]
          if (!ts.isBindingElement(el)) continue
          if (ts.isIdentifier(el.name)) {
            recordFormatterLocalDecl(el.name.text, isTopLevel)
            recordNonReactDecl(el.name.text, el)
            if (!(initObj && isUseStateCall(initObj) && i === 1)) {
              nonUseStateSetterDecls.add(el.name.text)
            }
            unsafeTimerBindingNames.add(el.name.text)
            unsafeStaticMapNames.add(el.name.text)
            unsafeConstStringNames.add(el.name.text)
            if (!hookCall) unresolvedComponentBindings.add(el.name.text)
            if (isCallLikeInit) callDestructuredBindings.add(el.name.text)
          } else if (ts.isObjectBindingPattern(el.name) || ts.isArrayBindingPattern(el.name)) {
            collectBindingPattern(el.name, undefined, isTopLevel, isCallLikeInit)
          }
        }
      }
    }
  }

  function recordObjectAssignMembers(targetName, srcExpr) {
    const src = unwrapExpression(srcExpr)
    if (ts.isObjectLiteralExpression(src)) {
      for (const prop of src.properties) {
        if (ts.isPropertyAssignment(prop)) {
          const { names } = propertyNames(prop.name)
          for (const k of names) {
            const key = `${targetName}.${k}`
            const list = staticMemberDefs.get(key) ?? []
            list.push(prop.initializer)
            staticMemberDefs.set(key, list)
          }
        } else if (ts.isShorthandPropertyAssignment(prop)) {
          const key = `${targetName}.${prop.name.text}`
          const list = staticMemberDefs.get(key) ?? []
          list.push(prop.name)
          staticMemberDefs.set(key, list)
        } else if (ts.isMethodDeclaration(prop)) {
          const { names } = propertyNames(prop.name)
          for (const k of names) {
            const key = `${targetName}.${k}`
            const list = staticMemberDefs.get(key) ?? []
            list.push(prop)
            staticMemberDefs.set(key, list)
          }
        } else if (ts.isSpreadAssignment(prop)) {
          recordObjectAssignMembers(targetName, prop.expression)
        }
      }
    }
  }

  function collectFactoryAliases(node, depth = 0) {
    const isTopLevel = depth === 0
    if (ts.isImportDeclaration(node) && ts.isStringLiteralLike(node.moduleSpecifier)) {
      const mod = node.moduleSpecifier.text
      const resolvedMod = resolveConsoleImport(relFile, mod)
      const targetMod = resolveParsedModule(relFile, mod)
      if (REACT_MODULES.has(mod)) {
        if (node.importClause?.name) {
          reactNamespaces.add(node.importClause.name.text)
        }
        const bindings = node.importClause?.namedBindings
        if (bindings && ts.isNamespaceImport(bindings)) {
          reactNamespaces.add(bindings.name.text)
        } else if (bindings && ts.isNamedImports(bindings)) {
          for (const spec of bindings.elements) {
            const imported = (spec.propertyName ?? spec.name).text
            if (!ALLOWED_REACT_IMPORTS.has(imported)) {
              failUnsupported(spec, 'non-allowlisted React import', imported)
            }
            if (imported === 'default') {
              reactNamespaces.add(spec.name.text)
            }
            const kind = FACTORY_KINDS.get(imported)
            if (kind) factoryAliases.set(spec.name.text, kind)
            if (REACT_BUILTIN_COMPONENTS.has(imported)) importedReactBuiltins.add(spec.name.text)
            if (ALLOWED_REACT_HOOKS.has(imported) || imported === 'createContext') {
              reactHookAliases.set(spec.name.text, imported)
            }
            if (REACT_WRAPPERS.has(imported)) reactWrapperAliases.set(spec.name.text, imported)
            if (REACT_BASE_CLASSES.has(imported)) reactBaseClassAliases.set(spec.name.text, imported)
          }
        }
      } else {
        if (node.importClause?.name) {
          const localName = node.importClause.name.text
          localDeclaredNames.add(localName)
          recordNonReactDecl(localName, node.importClause)
          nonUseStateSetterDecls.add(localName)
          unsafeTimerBindingNames.add(localName)
          unsafeStaticMapNames.add(localName)
          unsafeConstStringNames.add(localName)
          if (localName === 'checkedLedger') checkedLedgerDecls.shadowed = true
          if (targetMod) {
            importedConsoleComponents.set(localName, { targetRelFile: targetMod.relFile, exportName: 'default' })
          } else {
            importedExternalNames.add(localName)
          }
        }
        const bindings = node.importClause?.namedBindings
        if (bindings && ts.isNamespaceImport(bindings)) {
          localDeclaredNames.add(bindings.name.text)
          recordNonReactDecl(bindings.name.text, bindings)
          nonUseStateSetterDecls.add(bindings.name.text)
          unsafeTimerBindingNames.add(bindings.name.text)
          unsafeStaticMapNames.add(bindings.name.text)
          unsafeConstStringNames.add(bindings.name.text)
          if (targetMod) {
            importedConsoleNamespaces.set(bindings.name.text, targetMod.relFile)
          } else {
            importedExternalNames.add(bindings.name.text)
          }
        } else if (bindings && ts.isNamedImports(bindings)) {
          for (const spec of bindings.elements) {
            const imported = (spec.propertyName ?? spec.name).text
            const localName = spec.name.text
            localDeclaredNames.add(localName)
            recordNonReactDecl(localName, spec)
            nonUseStateSetterDecls.add(localName)
            unsafeTimerBindingNames.add(localName)
            unsafeStaticMapNames.add(localName)
            unsafeConstStringNames.add(localName)
            if (localName === 'checkedLedger') checkedLedgerDecls.shadowed = true
            const allowedMods = FORMATTER_IMPORTS.get(imported)
            if (allowedMods && resolvedMod && allowedMods.has(resolvedMod)) {
              importedFormatters.set(localName, imported)
            } else if (FORMATTER_IMPORTS.has(localName) || FORMATTER_HOME_FILES.has(localName)) {
              shadowedFormatters.add(localName)
            }
            const allowedHookMods = CONSOLE_HOOK_IMPORTS.get(imported)
            if (allowedHookMods && resolvedMod && allowedHookMods.has(resolvedMod)) {
              importedConsoleHooks.set(localName, imported)
            } else if (CONSOLE_HOOK_IMPORTS.has(localName) || CONSOLE_HOOK_HOMES.has(localName)) {
              shadowedConsoleHooks.add(localName)
            }
            if (targetMod) {
              importedConsoleComponents.set(localName, { targetRelFile: targetMod.relFile, exportName: imported })
              if (resolvedMod === 'session' && (imported === 'SessionEnds' || imported === 'Drafts')) {
                contextBindings.add(localName)
              }
            } else {
              importedExternalNames.add(localName)
            }
          }
        }
      }
    } else if (ts.isFunctionDeclaration(node) && node.name) {
      recordFormatterLocalDecl(node.name.text, isTopLevel)
      recordNonReactDecl(node.name.text, node)
      nonUseStateSetterDecls.add(node.name.text)
      localCallableNames.add(node.name.text)
      guaranteedFnBindings.add(node.name.text)
      unsafeStaticMapNames.add(node.name.text)
      unsafeConstStringNames.add(node.name.text)
      const list = componentDefs.get(node.name.text) ?? []
      list.push(node)
      componentDefs.set(node.name.text, list)
    } else if (ts.isClassDeclaration(node) && node.name) {
      recordFormatterLocalDecl(node.name.text, isTopLevel)
      recordNonReactDecl(node.name.text, node)
      nonUseStateSetterDecls.add(node.name.text)
      localCallableNames.add(node.name.text)
      unsafeTimerBindingNames.add(node.name.text)
      unsafeStaticMapNames.add(node.name.text)
      unsafeConstStringNames.add(node.name.text)
      const list = componentDefs.get(node.name.text) ?? []
      list.push(node)
      componentDefs.set(node.name.text, list)
      classDecls.push({ name: node.name.text, cls: node })
    } else if ((ts.isFunctionExpression(node) || ts.isClassExpression(node)) && node.name) {
      recordFormatterLocalDecl(node.name.text, false)
      recordNonReactDecl(node.name.text, node)
      nonUseStateSetterDecls.add(node.name.text)
      localCallableNames.add(node.name.text)
      unsafeTimerBindingNames.add(node.name.text)
      unsafeStaticMapNames.add(node.name.text)
      unsafeConstStringNames.add(node.name.text)
      if (ts.isClassExpression(node)) {
        classDecls.push({ name: node.name.text, cls: node })
      }
    } else if (ts.isParameter(node)) {
      if (ts.isIdentifier(node.name)) {
        recordFormatterLocalDecl(node.name.text, false)
        recordNonReactDecl(node.name.text, node)
        nonUseStateSetterDecls.add(node.name.text)
        unresolvedComponentBindings.add(node.name.text)
        unsafeTimerBindingNames.add(node.name.text)
        unsafeStaticMapNames.add(node.name.text)
        unsafeConstStringNames.add(node.name.text)
      } else if (ts.isObjectBindingPattern(node.name) || ts.isArrayBindingPattern(node.name)) {
        collectBindingPattern(node.name, undefined, false)
      }
    } else if (ts.isVariableDeclaration(node)) {
      if (ts.isIdentifier(node.name)) {
        recordFormatterLocalDecl(node.name.text, isTopLevel)
        nonUseStateSetterDecls.add(node.name.text)
        const isConstDecl = Boolean(
          node.parent &&
            ts.isVariableDeclarationList(node.parent) &&
            (node.parent.flags & ts.NodeFlags.Const) !== 0,
        )
        const initForTracking = node.initializer ? unwrapExpression(node.initializer) : undefined
        if (
          isConstDecl &&
          initForTracking &&
          (isFunctionExpr(initForTracking) || Boolean(isReactHookCall(initForTracking, 'useCallback')))
        ) {
          guaranteedFnBindings.add(node.name.text)
        } else {
          unsafeTimerBindingNames.add(node.name.text)
        }
        if (isTopLevel && isConstDecl && initForTracking && isStaticPrimitiveMapLiteral(initForTracking)) {
          staticPrimitiveMaps.add(node.name.text)
        } else {
          unsafeStaticMapNames.add(node.name.text)
        }
        const constStrLit =
          isTopLevel && isConstDecl && initForTracking ? literal(initForTracking) : undefined
        if (constStrLit !== undefined && !immutableConstStrings.has(node.name.text)) {
          immutableConstStrings.set(node.name.text, constStrLit)
        } else {
          unsafeConstStringNames.add(node.name.text)
        }
        const hookAliasForDecl = node.initializer ? canonicalReactHook(node.initializer) : undefined
        const wrapperAliasForDecl = node.initializer ? canonicalReactWrapper(node.initializer) : undefined
        const isBaseClsForDecl = Boolean(node.initializer && isReactBaseClass(node.initializer))
        if (
          (!hookAliasForDecl && !wrapperAliasForDecl && !isBaseClsForDecl) ||
          !isConstDecl ||
          REACT_RESERVED_NAMES.has(node.name.text)
        ) {
          recordNonReactDecl(node.name.text, node)
        }
        if (node.initializer) {
          const unwrappedInit = unwrapExpression(node.initializer)
          const kind = factoryKindOfExpr(node.initializer)
          if (kind) {
            markAllowedFactoryRef(node.initializer)
            factoryAliases.set(node.name.text, kind)
          } else {
            const bound = resolveBoundFactoryInit(node.initializer)
            if (bound) boundFactoryAliases.set(node.name.text, bound)
          }
          if (hookAliasForDecl) {
            markAllowedHookRef(node.initializer)
            reactHookAliases.set(node.name.text, hookAliasForDecl)
          }
          if (wrapperAliasForDecl && isConstDecl) {
            reactWrapperAliases.set(node.name.text, wrapperAliasForDecl)
          }
          if (isBaseClsForDecl && isConstDecl) {
            reactBaseClassAliases.set(node.name.text, calleeName(node.initializer) || 'Component')
          }
          if (
            (ts.isPropertyAccessExpression(unwrappedInit) || ts.isElementAccessExpression(unwrappedInit)) &&
            memberName(unwrappedInit) === 'open'
          ) {
            openPropAliases.add(node.name.text)
          } else if (ts.isIdentifier(unwrappedInit) && openPropAliases.has(unwrappedInit.text)) {
            openPropAliases.add(node.name.text)
          }
          const stateHookCall = isUseStateCall(unwrappedInit) || isUseReducerCall(unwrappedInit)
          if (stateHookCall) {
            boundStateHookCalls.add(stateHookCall)
            stateTupleVars.add(node.name.text)
          }
          if (isReactHookCall(unwrappedInit, 'useMemo')) {
            useMemoVars.add(node.name.text)
          }
          if (isCreateContextCall(unwrappedInit)) {
            contextBindings.add(node.name.text)
          }
          if (exprMayBeCallable(unwrappedInit)) {
            localCallableNames.add(node.name.text)
          }
          if (exprContainsCallable(unwrappedInit)) {
            localCallableContainers.add(node.name.text)
          }
          if (lhsContainsCurrentProp(unwrappedInit)) {
            refCurrentAliases.add(node.name.text)
          }
          if (ts.isClassExpression(unwrappedInit)) {
            classDecls.push({ name: node.name.text, cls: unwrappedInit })
          }
          const list = componentDefs.get(node.name.text) ?? []
          list.push(node.initializer)
          componentDefs.set(node.name.text, list)
        }
      } else if (ts.isObjectBindingPattern(node.name) || ts.isArrayBindingPattern(node.name)) {
        collectBindingPattern(node.name, node.initializer, isTopLevel)
      }
    } else if (ts.isBinaryExpression(node) && isAssignmentOp(node.operatorToken.kind)) {
      const lhs = unwrapExpression(node.left)
      if (ts.isIdentifier(lhs)) {
        nonUseStateSetterDecls.add(lhs.text)
        unsafeTimerBindingNames.add(lhs.text)
        unsafeStaticMapNames.add(lhs.text)
        unsafeConstStringNames.add(lhs.text)
        const uRight = unwrapExpression(node.right)
        if (
          ((ts.isPropertyAccessExpression(uRight) || ts.isElementAccessExpression(uRight)) &&
            memberName(uRight) === 'open') ||
          (ts.isIdentifier(uRight) && openPropAliases.has(uRight.text))
        ) {
          openPropAliases.add(lhs.text)
        }
        const list = componentDefs.get(lhs.text) ?? []
        list.push(node.right)
        componentDefs.set(lhs.text, list)
        if (exprMayBeCallable(node.right)) {
          localCallableNames.add(lhs.text)
        }
        if (exprContainsCallable(node.right)) {
          localCallableContainers.add(lhs.text)
        }
        if (lhsContainsCurrentProp(node.right)) {
          refCurrentAliases.add(lhs.text)
        }
      } else if (ts.isPropertyAccessExpression(lhs) || ts.isElementAccessExpression(lhs)) {
        const base = unwrapExpression(lhs.expression)
        const prop = memberName(lhs)
        if (ts.isIdentifier(base)) {
          unsafeStaticMapNames.add(base.text)
        }
        if (ts.isIdentifier(base) && prop) {
          const key = `${base.text}.${prop}`
          const list = staticMemberDefs.get(key) ?? []
          list.push(node.right)
          staticMemberDefs.set(key, list)
        }
        const chain = extractMemberChain(lhs)
        if (ts.isIdentifier(chain.root)) {
          unsafeStaticMapNames.add(chain.root.text)
          if (exprContainsCallable(node.right)) {
            localCallableContainers.add(chain.root.text)
          }
        }
      }
    } else if (
      (ts.isPrefixUnaryExpression(node) || ts.isPostfixUnaryExpression(node)) &&
      (node.operator === ts.SyntaxKind.PlusPlusToken || node.operator === ts.SyntaxKind.MinusMinusToken)
    ) {
      const op = unwrapExpression(node.operand)
      if (ts.isIdentifier(op)) {
        unsafeTimerBindingNames.add(op.text)
        unsafeStaticMapNames.add(op.text)
      }
    } else if (ts.isCallExpression(node)) {
      const assignArgs = isObjectAssignCall(node)
      if (assignArgs && assignArgs.length >= 2 && assignArgs[0]) {
        const target = unwrapExpression(assignArgs[0])
        if (ts.isIdentifier(target)) {
          unsafeStaticMapNames.add(target.text)
          for (const src of assignArgs.slice(1)) {
            if (src) {
              recordObjectAssignMembers(target.text, src)
              if (exprContainsCallable(src)) {
                localCallableContainers.add(target.text)
              }
            }
          }
        }
      }
    }
    const nextDepth =
      ts.isSourceFile(node) || ts.isVariableStatement(node) || ts.isVariableDeclarationList(node) ? depth : depth + 1
    ts.forEachChild(node, (child) => collectFactoryAliases(child, nextDepth))
  }

  function isExportedClassExtendingError(targetRelFile, exportName, seen = new Set()) {
    const resolved = resolveModuleExportExpr(targetRelFile, exportName, seen)
    if (!resolved) return false
    const { node, modCtx } = resolved
    if (!node || node.unresolvedExport) return false
    const unwrapped = unwrapExpression(node)
    if (!(ts.isClassDeclaration(unwrapped) || ts.isClassExpression(unwrapped))) return false
    for (const clause of unwrapped.heritageClauses ?? []) {
      if (clause.token !== ts.SyntaxKind.ExtendsKeyword) continue
      for (const heritage of clause.types) {
        const baseExpr = unwrapExpression(heritage.expression)
        const baseName = ts.isIdentifier(baseExpr) ? baseExpr.text : calleeName(baseExpr)
        if (!baseName) continue
        if (ERROR_NAMES.has(baseName)) return true
        const localBases = modCtx.localDefs.get(baseName) ?? []
        for (const lb of localBases) {
          const lu = unwrapExpression(lb)
          if (ts.isClassDeclaration(lu) || ts.isClassExpression(lu)) {
            for (const bc of lu.heritageClauses ?? []) {
              if (bc.token !== ts.SyntaxKind.ExtendsKeyword) continue
              for (const bh of bc.types) {
                const bn = ts.isIdentifier(unwrapExpression(bh.expression))
                  ? unwrapExpression(bh.expression).text
                  : calleeName(bh.expression)
                if (bn && ERROR_NAMES.has(bn)) return true
              }
            }
          }
        }
      }
    }
    return false
  }

  function resolveErrorSubclasses() {
    for (const [localName, { targetRelFile, exportName }] of importedConsoleComponents.entries()) {
      if (isExportedClassExtendingError(targetRelFile, exportName)) {
        errorClasses.add(localName)
      }
      const resolved = resolveModuleExportExpr(targetRelFile, exportName, new Set())
      if (resolved?.node && !resolved.node.unresolvedExport) {
        const u = unwrapExpression(resolved.node)
        if (ts.isCallExpression(u)) {
          const c = unwrapExpression(u.expression)
          if (
            (ts.isIdentifier(c) && c.text === 'createContext') ||
            ((ts.isPropertyAccessExpression(c) || ts.isElementAccessExpression(c)) && memberName(c) === 'createContext')
          ) {
            contextBindings.add(localName)
          }
        }
      }
    }
    let changed = true
    let guard = 0
    while (changed && guard++ < 16) {
      changed = false
      for (const { name, cls } of classDecls) {
        if (errorClasses.has(name)) continue
        for (const clause of cls.heritageClauses ?? []) {
          if (clause.token !== ts.SyntaxKind.ExtendsKeyword) continue
          for (const heritage of clause.types) {
            const baseExpr = unwrapExpression(heritage.expression)
            const baseName =
              ts.isIdentifier(baseExpr)
                ? baseExpr.text
                : (ts.isPropertyAccessExpression(baseExpr) || ts.isElementAccessExpression(baseExpr)) &&
                    (isGlobalNamed(baseExpr.expression, 'globalThis') ||
                      isGlobalNamed(baseExpr.expression, 'window') ||
                      isGlobalNamed(baseExpr.expression, 'self'))
                  ? memberName(baseExpr)
                  : undefined
            if (baseName && errorClasses.has(baseName)) {
              errorClasses.add(name)
              changed = true
            }
          }
        }
      }
    }
  }

  function isClassExtendingError(clsNode) {
    for (const clause of clsNode.heritageClauses ?? []) {
      if (clause.token !== ts.SyntaxKind.ExtendsKeyword) continue
      for (const heritage of clause.types) {
        const baseExpr = unwrapExpression(heritage.expression)
        const baseName = ts.isIdentifier(baseExpr) ? baseExpr.text : calleeName(baseExpr)
        if (baseName && errorClasses.has(baseName)) return true
      }
    }
    return false
  }

  function resolvedFormatterOrigin(name) {
    if (shadowedFormatters.has(name)) return undefined
    if (importedFormatters.has(name)) return importedFormatters.get(name)
    const homes = FORMATTER_HOME_FILES.get(name)
    if (homes && homes.has(relFile) && (formatterLocalDecls.get(name) ?? 0) === 1) return name
    return undefined
  }

  function isAllowedFormatter(name) {
    return resolvedFormatterOrigin(name) !== undefined
  }

  function isAllowedCheckedLedger() {
    return relFile === 'Ledger.tsx' && checkedLedgerDecls.count === 1 && !checkedLedgerDecls.shadowed
  }

  function isBenignFormatterArgs(args, strict) {
    for (const arg of args) {
      if (!arg || isNullishLiteral(arg)) continue
      if (isBenignRuntimeLeaf(arg)) continue
      const b = stringBranches(arg, undefined, strict)
      if (b !== undefined) continue
      return false
    }
    return true
  }

  function isJoinReceiverSafe(expr) {
    if (!isBenignRuntimeLeaf(expr)) return false
    const { root } = extractMemberChain(expr)
    if (ts.isIdentifier(root)) {
      if (
        localCallableNames.has(root.text) ||
        localCallableContainers.has(root.text) ||
        callDestructuredBindings.has(root.text)
      ) {
        return false
      }
      const defs = componentDefs.get(root.text) ?? []
      for (const def of defs) {
        const uDef = unwrapExpression(def)
        if (
          ts.isObjectLiteralExpression(uDef) ||
          ts.isCallExpression(uDef) ||
          ts.isNewExpression(uDef) ||
          ts.isAwaitExpression(uDef) ||
          exprContainsCallable(uDef)
        ) {
          return false
        }
      }
    }
    return true
  }

  function isBenignSideExpr(expr) {
    const node = ts.skipOuterExpressions(expr)
    if (isBenignRuntimeLeaf(node) || ts.isStringLiteralLike(node) || ts.isNoSubstitutionTemplateLiteral(node)) {
      return true
    }
    if (ts.isPrefixUnaryExpression(node)) {
      if (node.operator === ts.SyntaxKind.PlusPlusToken || node.operator === ts.SyntaxKind.MinusMinusToken) {
        return false
      }
      return isBenignSideExpr(node.operand)
    }
    if (ts.isTypeOfExpression(node)) {
      return isBenignSideExpr(node.expression)
    }
    if (ts.isTemplateExpression(node)) {
      return node.templateSpans.every((span) => isBenignSideExpr(span.expression))
    }
    if (ts.isConditionalExpression(node)) {
      return (
        isBenignSideExpr(node.condition) &&
        isBenignSideExpr(node.whenTrue) &&
        isBenignSideExpr(node.whenFalse)
      )
    }
    if (ts.isBinaryExpression(node)) {
      if (isAssignmentOp(node.operatorToken.kind)) return false
      return isBenignSideExpr(node.left) && isBenignSideExpr(node.right)
    }
    if (ts.isCallExpression(node)) {
      if (isSessionStoreGet(node)) return true
      const { callee, args, extraVisited, hasDynamicArgs, wasIndirect } = unwrapInvocation(node)
      if (hasDynamicArgs || wasIndirect) return false
      if (!extraVisited.every((e) => !e || isBenignSideExpr(e))) return false
      if (ts.isIdentifier(callee) && isAllowedFormatter(callee.text)) {
        return isBenignFormatterArgs(args, true)
      }
      if (
        ts.isIdentifier(callee) &&
        !isLexicallyBound(callee, callee.text) &&
        (callee.text === 'Boolean' || callee.text === 'isFinite' || callee.text === 'isNaN') &&
        args.every((a) => !a || isBenignSideExpr(a))
      ) {
        return true
      }
      if (
        (ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee)) &&
        ((isGlobalNamed(callee.expression, 'Number') &&
          (memberName(callee) === 'isFinite' || memberName(callee) === 'isNaN' || memberName(callee) === 'isInteger')) ||
          (isGlobalNamed(callee.expression, 'Array') && memberName(callee) === 'isArray')) &&
        args.every((a) => !a || isBenignSideExpr(a))
      ) {
        return true
      }
      if (
        (ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee)) &&
        memberName(callee) === 'join' &&
        isJoinReceiverSafe(callee.expression) &&
        (args.length === 0 || !args[0] || isNullishLiteral(args[0]) || isBenignRuntimeLeaf(args[0]))
      ) {
        return true
      }
    }
    return false
  }

  function isBenignEmbeddedHole(expr) {
    const node = ts.skipOuterExpressions(expr)
    if (isBenignRuntimeLeaf(node)) return true
    if (ts.isConditionalExpression(node)) {
      return (
        isBenignSideExpr(node.condition) &&
        isBenignEmbeddedHole(node.whenTrue) &&
        isBenignEmbeddedHole(node.whenFalse)
      )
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
        return isBenignSideExpr(node.left) && isBenignEmbeddedHole(node.right)
      }
    }
    if (ts.isCallExpression(node)) {
      if (isSessionStoreGet(node)) return true
      const { callee, args, extraVisited, hasDynamicArgs, wasIndirect } = unwrapInvocation(node)
      if (hasDynamicArgs || wasIndirect) return false
      if (!extraVisited.every((e) => !e || isBenignSideExpr(e))) return false
      if (ts.isIdentifier(callee) && isAllowedFormatter(callee.text)) {
        return isBenignFormatterArgs(args, true)
      }
      if (
        ts.isIdentifier(callee) &&
        !isLexicallyBound(callee, callee.text) &&
        (callee.text === 'Boolean' || callee.text === 'isFinite' || callee.text === 'isNaN') &&
        args.every((a) => !a || isBenignSideExpr(a))
      ) {
        return true
      }
      if (
        (ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee)) &&
        ((isGlobalNamed(callee.expression, 'Number') &&
          (memberName(callee) === 'isFinite' || memberName(callee) === 'isNaN' || memberName(callee) === 'isInteger')) ||
          (isGlobalNamed(callee.expression, 'Array') && memberName(callee) === 'isArray')) &&
        args.every((a) => !a || isBenignSideExpr(a))
      ) {
        return true
      }
      if (
        (ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee)) &&
        memberName(callee) === 'join' &&
        isJoinReceiverSafe(callee.expression) &&
        (args.length === 0 || !args[0] || isNullishLiteral(args[0]) || isBenignRuntimeLeaf(args[0]))
      ) {
        return true
      }
    }
    return false
  }

  function extractMemberChain(expr) {
    const path = []
    let cur = unwrapExpression(expr)
    let hasDynamicKey = false
    while (ts.isPropertyAccessExpression(cur) || ts.isElementAccessExpression(cur)) {
      const key = memberName(cur)
      if (key === undefined) hasDynamicKey = true
      path.unshift(key)
      cur = unwrapExpression(cur.expression)
    }
    return { root: cur, path, hasDynamicKey }
  }

  function stringBranches(expression, onExpr, strict = false) {
    const node = ts.skipOuterExpressions(expression)
    const value = literal(node)
    if (value !== undefined) return [[value]]
    if (activeParamEnv) {
      if (ts.isIdentifier(node) && activeParamEnv.has(node.text)) {
        const entry = activeParamEnv.get(node.text)
        if (entry?.branches?.length) return entry.branches
      } else if (ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node)) {
        const { root, path, hasDynamicKey } = extractMemberChain(node)
        if (ts.isIdentifier(root) && activeParamEnv.has(root.text)) {
          const entry = activeParamEnv.get(root.text)
          const fullKey = hasDynamicKey ? undefined : path.join('.')
          if (fullKey !== undefined && entry?.props?.has(fullKey)) {
            return entry.props.get(fullKey)
          }
          if (strict && entry?.hasStringProps) {
            failUnsupported(node, 'unresolvable property access on literal .map() item')
          }
        }
      }
    }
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
      const inv = unwrapInvocation(node)
      const { callee, args, extraVisited, hasDynamicArgs, wasIndirect } = inv
      if (isGlobalNamed(callee, 'String')) {
        if (hasDynamicArgs) failUnsupported(node, 'dynamic argument spread or apply in String()')
        markAllowedIndirect(inv, node)
        if (args.length >= 1 && args[0]) {
          if (onExpr) {
            for (const extra of extraVisited) if (extra) onExpr(extra)
            for (const extraArg of args.slice(1)) if (extraArg) onExpr(extraArg)
          }
          return stringBranches(args[0], onExpr, strict)
        }
      }
      if (ts.isIdentifier(callee) && isAllowedFormatter(callee.text)) {
        if (wasIndirect) {
          if (strict) failUnsupported(node, `indirect call to formatter ${callee.text}()`)
          return undefined
        }
        if (hasDynamicArgs) {
          if (strict) failUnsupported(node, `dynamic spread in formatter ${callee.text}()`)
          return undefined
        }
        const origin = resolvedFormatterOrigin(callee.text)
        let collected = [[null]]
        let directBranches = [[]]
        let hasLiteralArg = false
        for (const arg of args) {
          if (!arg || isNullishLiteral(arg)) continue
          const argBranches = stringBranches(arg, onExpr, strict)
          if (argBranches !== undefined) {
            hasLiteralArg = true
            collected = concatBranches(collected, concatBranches(argBranches, [[null]], node), node)
            directBranches = concatBranches(directBranches, argBranches, node)
          } else if (isBenignRuntimeLeaf(arg)) {
            if (onExpr) onExpr(arg)
          } else if (strict) {
            failUnsupported(arg, `formatter ${callee.text}() argument`)
          } else {
            return undefined
          }
        }
        if (hasLiteralArg) {
          if (onExpr) {
            for (const extra of extraVisited) if (extra) onExpr(extra)
          }
          if (origin === 'chan') {
            return unionBranches([collected, directBranches], node)
          }
          return collected
        }
      }
      if (ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee)) {
        const method = memberName(callee)
        if (method === 'join') {
          if (wasIndirect) {
            if (strict) failUnsupported(node, 'indirect .join() invocation')
            return undefined
          }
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
          } else if (isJoinReceiverSafe(recv)) {
            if (hasDynamicArgs) {
              if (strict) failUnsupported(node, 'dynamic argument spread in .join()')
              return undefined
            }
            if (args.length >= 1 && args[0] && !isNullishLiteral(args[0])) {
              const sepBranches = stringBranches(args[0], onExpr, strict)
              if (sepBranches !== undefined) {
                if (onExpr) {
                  for (const extra of [...extraVisited, ...args.slice(1)]) if (extra) onExpr(extra)
                }
                return unionBranches(
                  [sepBranches, concatBranches([[null]], concatBranches(sepBranches, [[null]], node), node)],
                  node,
                )
              }
              if (!isBenignRuntimeLeaf(args[0]) && strict) {
                failUnsupported(args[0], '.join() separator')
              }
            }
          }
        } else if (method === 'concat') {
          if (wasIndirect) {
            if (strict) failUnsupported(node, 'indirect .concat() invocation')
            return undefined
          }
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
                if (onExpr) onExpr(arg)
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
      if (strict && !isBenignSideExpr(node.condition)) {
        failUnsupported(node.condition, 'side-effecting condition in prose')
      }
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
        if (strict && !isBenignSideExpr(node.left)) {
          failUnsupported(node.left, 'side-effecting comma expression in prose')
        }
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
        if (strict && !isBenignSideExpr(node.left)) {
          failUnsupported(node.left, 'side-effecting guard in prose')
        }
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
        if (names.includes('__proto__')) {
          for (const pv of values) {
            if (!pv || isNullishLiteral(pv)) continue
            if (strict && isBenignRuntimeLeaf(pv)) {
              failUnsupported(pv, '__proto__ in dangerouslySetInnerHTML')
            }
            collectHtmlProp(pv, propHtmlBranches, strict)
          }
          continue
        }
        recordHtmlPropValues(names, dynamic, values, propHtmlBranches, strict)
      }
      return
    }
    const assignArgs = isObjectAssignCall(node)
    if (assignArgs) {
      checkedObjectHelperNodes.add(node)
      for (const arg of assignArgs) if (arg) collectHtmlProp(arg, propHtmlBranches, strict)
      return
    }
    const fromEntriesArgs = objectStaticCall(node, 'fromEntries')
    if (fromEntriesArgs && fromEntriesArgs[0]) {
      checkedObjectHelperNodes.add(node)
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
      checkedObjectHelperNodes.add(node)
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
      checkedObjectHelperNodes.add(node)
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
      checkedObjectHelperNodes.add(node)
      if (createArgs[0] && !isNullishLiteral(createArgs[0])) {
        collectHtmlProp(createArgs[0], propHtmlBranches, strict)
      }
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

  function isJsxUrlAttrForTag(lowerKey, propOpts) {
    const allowedTags = JSX_URL_ATTR_TAGS.get(lowerKey)
    if (!allowedTags) return false
    const tagNames = propOpts?.tagLowerNames
    if (!tagNames || !tagNames.length) return false
    return tagNames.some((t) => allowedTags.has(t))
  }

  function isActionFunctionValue(expr) {
    if (!expr) return false
    const u = unwrapExpression(expr)
    if (isFunctionExpr(u) || Boolean(isReactHookCall(u, 'useCallback'))) return true
    if (isSafeTimerCallbackName(u)) return true
    if (ts.isCallExpression(u)) {
      const callee = unwrapExpression(u.expression)
      if (
        (ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee)) &&
        memberName(callee) === 'bind' &&
        isActionFunctionValue(callee.expression)
      ) {
        return true
      }
    }
    if (ts.isConditionalExpression(u)) {
      return (
        (isActionFunctionValue(u.whenTrue) || isNullishLiteral(u.whenTrue)) &&
        (isActionFunctionValue(u.whenFalse) || isNullishLiteral(u.whenFalse))
      )
    }
    if (ts.isBinaryExpression(u) && u.operatorToken.kind === ts.SyntaxKind.AmpersandAmpersandToken) {
      return isActionFunctionValue(u.right)
    }
    return false
  }

  function resolveUrlBranches(valExpr, strict = true) {
    const u = unwrapExpression(valExpr)
    if (isNullishLiteral(u)) return []
    if (ts.isIdentifier(u) && immutableConstStrings.has(u.text) && !unsafeConstStringNames.has(u.text)) {
      return [[immutableConstStrings.get(u.text)]]
    }
    if (ts.isTemplateExpression(u)) {
      let branches = u.head.text ? [[u.head.text]] : [[]]
      for (const span of u.templateSpans) {
        const inner = resolveUrlBranches(span.expression, strict)
        if (inner !== undefined && inner.length > 0) {
          branches = concatBranches(branches, inner, u)
        } else {
          if (strict && !isBenignEmbeddedHole(span.expression)) {
            failUnsupported(span.expression, 'embedded template expression')
          }
          branches = concatBranches(branches, [[null]], u)
        }
        if (span.literal.text) {
          branches = concatBranches(branches, [[span.literal.text]], u)
        }
      }
      return branches.some((branch) => branch.length) ? branches : [[null]]
    }
    if (ts.isConditionalExpression(u)) {
      const a = resolveUrlBranches(u.whenTrue, strict)
      const b = resolveUrlBranches(u.whenFalse, strict)
      if (a !== undefined && b !== undefined) {
        if (!a.length && !b.length) return []
        if (!a.length) return b
        if (!b.length) return a
        return unionBranches([a, b], u)
      }
      return undefined
    }
    if (ts.isBinaryExpression(u)) {
      const op = u.operatorToken.kind
      if (op === ts.SyntaxKind.PlusToken) {
        const left = resolveUrlBranches(u.left, strict)
        const right = resolveUrlBranches(u.right, strict)
        if (left === undefined && right === undefined) return undefined
        let leftBranches
        if (left !== undefined && left.length > 0) leftBranches = left
        else {
          if (strict && !isBenignEmbeddedHole(u.left)) {
            failUnsupported(u.left, 'string concatenation operand')
          }
          leftBranches = [[null]]
        }
        let rightBranches
        if (right !== undefined && right.length > 0) rightBranches = right
        else {
          if (strict && !isBenignEmbeddedHole(u.right)) {
            failUnsupported(u.right, 'string concatenation operand')
          }
          rightBranches = [[null]]
        }
        return concatBranches(leftBranches, rightBranches, u)
      }
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) return resolveUrlBranches(u.right, strict)
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        const a = resolveUrlBranches(u.left, strict)
        const b = resolveUrlBranches(u.right, strict)
        if (a !== undefined && b !== undefined) {
          if (!a.length && !b.length) return []
          if (!a.length) return b
          if (!b.length) return a
          return unionBranches([a, b], u)
        }
        return undefined
      }
    }
    return stringBranches(valExpr, undefined, strict)
  }

  function checkJsxUrlValue(valExpr, attrKey, strict) {
    if (!valExpr || isNullishLiteral(valExpr)) return
    const branches = resolveUrlBranches(valExpr, strict)
    if (branches === undefined) {
      if (strict) {
        failUnsupported(valExpr, `dynamic/unresolvable URL in JSX '${attrKey}' attribute`)
      }
      return
    }
    if (branches.length === 0) return
    for (const branch of branches) {
      let prefix = ''
      let hasHole = false
      for (const chunk of branch) {
        if (chunk === null) {
          hasHole = true
          break
        }
        prefix += chunk
      }
      const normPrefix = prefix.replace(/[\u0000-\u0020]+/g, '')
      if (/^(?:javascript|data|vbscript):/i.test(normPrefix)) {
        failUnsupported(valExpr, `executable/data URL in JSX '${attrKey}' attribute`)
      }
      if (hasHole) {
        if (!/^(?:\/(?!\/)|\.\/|\.\.\/|#|https?:\/\/|mailto:)/i.test(normPrefix)) {
          if (strict) {
            failUnsupported(valExpr, `dynamic/unresolvable URL in JSX '${attrKey}' attribute`)
          }
        }
      } else if (/^[a-zA-Z][a-zA-Z0-9+.-]*:/.test(normPrefix) && !/^(?:https?|mailto):/i.test(normPrefix)) {
        failUnsupported(valExpr, `non-allowlisted URL scheme in JSX '${attrKey}' attribute`)
      }
    }
  }

  function recordPropValues(names, dynamic, values, propChildren, propHtmlBranches, propOpts = null) {
    const isTextarea = Boolean(propOpts?.isTextarea)
    const isContextProvider = Boolean(propOpts?.isContextProvider)
    const hasUrlAttrTag = Boolean(propOpts?.tagLowerNames?.some((t) => JSX_ALL_URL_TAGS.has(t)))
    let handledText = false
    let handledChild = false
    let handledHtml = false
    let handledSrcDoc = false
    let handledProviderValue = false
    let handledUrl = false
    for (const key of names) {
      const lowerKey = key.toLowerCase()
      if ((textAttributesLower.has(lowerKey) || (isTextarea && lowerKey === 'value')) && !handledText) {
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
      } else if (isJsxUrlAttrForTag(lowerKey, propOpts) && !handledUrl) {
        handledUrl = true
        const allowActionFn = JSX_REACT_ACTION_ATTRS.has(lowerKey)
        for (const valExpr of values) {
          if (allowActionFn && isActionFunctionValue(valExpr)) continue
          checkJsxUrlValue(valExpr, key, true)
        }
      } else if (isContextProvider && key === 'value' && !handledProviderValue) {
        handledProviderValue = true
        for (const valExpr of values) {
          if (!valExpr || isNullishLiteral(valExpr)) continue
          checkContextValue(valExpr, 'Context.Provider value')
        }
      } else if (key === 'children' && !handledChild) {
        handledChild = true
        for (const valExpr of values) if (valExpr) propChildren.push(valExpr)
      } else if (key === 'dangerouslySetInnerHTML' && !handledHtml) {
        handledHtml = true
        for (const valExpr of values) if (valExpr) collectHtmlProp(valExpr, propHtmlBranches, true)
      } else if (lowerKey === 'srcdoc' && !handledSrcDoc) {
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
        if (isContextProvider && !handledProviderValue) {
          checkStateValue(valExpr, 'dynamic Context.Provider value', false)
        }
        if (!handledUrl && hasUrlAttrTag) {
          checkJsxUrlValue(valExpr, 'dynamic', false)
        }
        if (!handledChild) propChildren.push(valExpr)
        if (!handledHtml) collectHtmlProp(valExpr, propHtmlBranches, false)
        if (!handledSrcDoc) {
          recordHtmlStringValue(valExpr, propHtmlBranches, false, 'dynamic HTML attribute')
        }
      }
    }
  }

  function collectProps(expr, propChildren, propHtmlBranches, propOpts = null) {
    const node = ts.skipOuterExpressions(expr)
    if (isNullishLiteral(node)) return
    if (ts.isObjectLiteralExpression(node)) {
      for (const prop of node.properties) {
        if (ts.isSpreadAssignment(prop)) {
          collectProps(prop.expression, propChildren, propHtmlBranches, propOpts)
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
                textAttributesLower.has(k.toLowerCase()) ||
                isJsxUrlAttrForTag(k.toLowerCase(), propOpts) ||
                (propOpts?.isTextarea && k.toLowerCase() === 'value') ||
                (propOpts?.isContextProvider && k === 'value') ||
                k === 'children' ||
                k === 'dangerouslySetInnerHTML' ||
                k === '__proto__' ||
                k.toLowerCase() === 'srcdoc',
            )
          if (proseKey) failUnsupported(prop, 'prose-bearing object property')
          continue
        }
        const { names, dynamic } = propertyNames(prop.name)
        if (names.includes('__proto__')) {
          for (const pv of values) {
            if (!pv || isNullishLiteral(pv)) continue
            if (isBenignRuntimeLeaf(pv)) {
              failUnsupported(pv, '__proto__ in element props')
            }
            collectProps(pv, propChildren, propHtmlBranches, propOpts)
          }
          continue
        }
        recordPropValues(names, dynamic, values, propChildren, propHtmlBranches, propOpts)
      }
      return
    }
    const assignArgs = isObjectAssignCall(node)
    if (assignArgs) {
      checkedObjectHelperNodes.add(node)
      for (const arg of assignArgs) if (arg) collectProps(arg, propChildren, propHtmlBranches, propOpts)
      return
    }
    const fromEntriesArgs = objectStaticCall(node, 'fromEntries')
    if (fromEntriesArgs && fromEntriesArgs[0]) {
      checkedObjectHelperNodes.add(node)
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
              recordPropValues(names, dynamic, [pair[1]], propChildren, propHtmlBranches, propOpts)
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
      checkedObjectHelperNodes.add(node)
      if (defineArgs[0]) collectProps(defineArgs[0], propChildren, propHtmlBranches, propOpts)
      if (defineArgs[1] && defineArgs[2]) {
        const { names, dynamic } = keyExprNames(defineArgs[1])
        recordPropValues(names, dynamic, descriptorValues(defineArgs[2], true), propChildren, propHtmlBranches, propOpts)
      } else {
        failUnsupported(node, 'Object.defineProperty call')
      }
      return
    }
    const definePropsArgs = objectStaticCall(node, 'defineProperties')
    if (definePropsArgs && definePropsArgs.length >= 1) {
      checkedObjectHelperNodes.add(node)
      if (definePropsArgs[0]) collectProps(definePropsArgs[0], propChildren, propHtmlBranches, propOpts)
      if (definePropsArgs[1]) {
        collectDescriptorMap(
          definePropsArgs[1],
          (names, dynamic, vals) => recordPropValues(names, dynamic, vals, propChildren, propHtmlBranches, propOpts),
          true,
        )
      }
      return
    }
    const createArgs = objectStaticCall(node, 'create')
    if (createArgs) {
      checkedObjectHelperNodes.add(node)
      if (createArgs[0] && !isNullishLiteral(createArgs[0])) {
        collectProps(createArgs[0], propChildren, propHtmlBranches, propOpts)
      }
      if (createArgs[1]) {
        collectDescriptorMap(
          createArgs[1],
          (names, dynamic, vals) => recordPropValues(names, dynamic, vals, propChildren, propHtmlBranches, propOpts),
          true,
        )
      }
      return
    }
    if (ts.isConditionalExpression(node)) {
      collectProps(node.whenTrue, propChildren, propHtmlBranches, propOpts)
      collectProps(node.whenFalse, propChildren, propHtmlBranches, propOpts)
      return
    }
    if (ts.isBinaryExpression(node)) {
      const op = node.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken || op === ts.SyntaxKind.CommaToken) {
        collectProps(node.right, propChildren, propHtmlBranches, propOpts)
        return
      }
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        collectProps(node.left, propChildren, propHtmlBranches, propOpts)
        collectProps(node.right, propChildren, propHtmlBranches, propOpts)
        return
      }
    }
    failUnsupported(node, 'element props expression')
  }

  function resolveElementTags(expr, seen = new Set()) {
    const unwrapped = unwrapExpression(expr)
    const call = elementCall(unwrapped)
    if (call) {
      if (call.kind === 'cloneElement') {
        return call.args[0] ? resolveElementTags(call.args[0], seen) : { tags: [], hasUnresolved: true }
      }
      if (call.kind === 'createPortal') return { tags: [], hasUnresolved: true }
      return call.args[0] ? { tags: [call.args[0]], hasUnresolved: false } : { tags: [], hasUnresolved: true }
    }
    if (ts.isIdentifier(unwrapped) && componentDefs.has(unwrapped.text) && !seen.has(unwrapped.text)) {
      seen.add(unwrapped.text)
      const defs = componentDefs.get(unwrapped.text)
      const out = []
      let hasUnresolved = defs.length === 0 || unresolvedComponentBindings.has(unwrapped.text)
      for (const def of defs) {
        const sub = resolveElementTags(def, seen)
        out.push(...sub.tags)
        if (sub.hasUnresolved) hasUnresolved = true
      }
      return { tags: out, hasUnresolved }
    }
    if (ts.isConditionalExpression(unwrapped)) {
      const a = resolveElementTags(unwrapped.whenTrue, seen)
      const b = resolveElementTags(unwrapped.whenFalse, seen)
      return { tags: [...a.tags, ...b.tags], hasUnresolved: a.hasUnresolved || b.hasUnresolved }
    }
    if (ts.isBinaryExpression(unwrapped)) {
      const op = unwrapped.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) return resolveElementTags(unwrapped.right, seen)
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        const a = resolveElementTags(unwrapped.left, seen)
        const b = resolveElementTags(unwrapped.right, seen)
        return { tags: [...a.tags, ...b.tags], hasUnresolved: a.hasUnresolved || b.hasUnresolved }
      }
    }
    return { tags: [], hasUnresolved: true }
  }

  function tagInfo(tags) {
    const list = Array.isArray(tags) ? tags : tags ? [tags] : []
    if (!list.length) return { isInline: false, hasForbiddenTag: false, isBr: false, isTextarea: false, lowerNames: [] }
    const lowerNames = []
    let hasDynamic = false
    function collectTagName(tagExpr, seenIds, curModCtx = null) {
      const branches = stringBranches(tagExpr)
      if (branches && branches.length) {
        for (const branch of branches) {
          if (branch.includes(null)) {
            hasDynamic = true
          } else {
            lowerNames.push(branch.join('').toLowerCase())
          }
        }
        return true
      }
      const u = unwrapExpression(tagExpr)
      if (
        isFunctionExpr(u) ||
        ts.isFunctionDeclaration(u) ||
        ts.isClassDeclaration(u) ||
        ts.isClassExpression(u)
      ) {
        return false
      }
      if (
        ts.isIdentifier(u) &&
        u.text !== fragment &&
        !importedReactBuiltins.has(u.text) &&
        !contextBindings.has(u.text)
      ) {
        const seenKey = `${curModCtx ? curModCtx.relFile : relFile}:${u.text}`
        if (!seenIds.has(seenKey)) {
          seenIds.add(seenKey)
          const defsMap = curModCtx ? curModCtx.localDefs : componentDefs
          if (defsMap.has(u.text)) {
            let matchedStr = false
            for (const def of defsMap.get(u.text)) {
              if (collectTagName(def, seenIds, curModCtx)) {
                matchedStr = true
              }
            }
            if (matchedStr) return true
          }
          if (!curModCtx && importedConsoleComponents.has(u.text)) {
            const { targetRelFile, exportName } = importedConsoleComponents.get(u.text)
            const resolved = resolveModuleExportExpr(targetRelFile, exportName, new Set())
            if (resolved?.node && !resolved.node.unresolvedExport) {
              if (collectTagName(resolved.node, seenIds, resolved.modCtx)) {
                return true
              }
            }
          }
        }
      } else if (ts.isPropertyAccessExpression(u) || ts.isElementAccessExpression(u)) {
        const base = unwrapExpression(u.expression)
        const prop = memberName(u)
        if (ts.isIdentifier(base) && prop) {
          const seenKey = `${curModCtx ? curModCtx.relFile : relFile}:${base.text}.${prop}`
          if (!seenIds.has(seenKey)) {
            seenIds.add(seenKey)
            if (!curModCtx && importedConsoleNamespaces.has(base.text)) {
              const targetRelFile = importedConsoleNamespaces.get(base.text)
              const resolved = resolveModuleExportExpr(targetRelFile, prop, new Set())
              if (resolved?.node && !resolved.node.unresolvedExport) {
                if (collectTagName(resolved.node, seenIds, resolved.modCtx)) {
                  return true
                }
              }
            }
            if (!curModCtx && importedConsoleComponents.has(base.text)) {
              const { targetRelFile, exportName } = importedConsoleComponents.get(base.text)
              const resolved = resolveModuleExportExpr(targetRelFile, exportName, new Set())
              if (resolved?.namespaceMod) {
                const memRes = resolveModuleExportExpr(resolved.namespaceMod.relFile, prop, new Set())
                if (memRes?.node && !memRes.node.unresolvedExport && collectTagName(memRes.node, seenIds, memRes.modCtx)) {
                  return true
                }
              } else if (resolved?.node && !resolved.node.unresolvedExport) {
                const mem = resolveStaticMemberOnDef(unwrapExpression(resolved.node), prop)
                if (mem && collectTagName(mem, seenIds, resolved.modCtx)) {
                  return true
                }
              }
            }
            const defsMap = curModCtx ? curModCtx.localDefs : componentDefs
            let matchedStr = false
            for (const def of defsMap.get(base.text) ?? []) {
              const mem = resolveStaticMemberOnDef(unwrapExpression(def), prop)
              if (mem && collectTagName(mem, seenIds, curModCtx)) {
                matchedStr = true
              }
            }
            if (!curModCtx) {
              for (const rhs of staticMemberDefs.get(`${base.text}.${prop}`) ?? []) {
                if (collectTagName(rhs, seenIds, null)) {
                  matchedStr = true
                }
              }
            }
            if (matchedStr) return true
          }
        }
      }
      hasDynamic = true
      return false
    }
    for (const tag of list) {
      collectTagName(tag, new Set())
    }
    if (!lowerNames.length) {
      return { isInline: false, hasForbiddenTag: false, isBr: false, isTextarea: false, lowerNames: [] }
    }
    const displaysForTags = lowerNames.map((name) => displayOf(name))
    const isInline = displaysForTags.some((d) => isInlineDisplay(d))
    const hasForbiddenTag = lowerNames.some((name) => FORBIDDEN_JSX_HTML_TAGS.has(name))
    const isBr = !hasDynamic && lowerNames.every((name) => name === 'br')
    const isTextarea = lowerNames.includes('textarea')
    return { isInline, hasForbiddenTag, isBr, isTextarea, lowerNames }
  }

  function checkMapParamDefaults(fnNode) {
    if ((fnNode.parameters?.length ?? 0) >= 3) {
      failUnsupported(fnNode.parameters[2], 'JSX child .map() 3rd array parameter')
    }
    function walkName(pat, depth) {
      if (!pat) return
      if (ts.isObjectBindingPattern(pat) || ts.isArrayBindingPattern(pat)) {
        for (const el of pat.elements) {
          if (!ts.isBindingElement(el)) continue
          if (el.dotDotDotToken) {
            failUnsupported(el, 'rest destructuring in JSX child .map() parameter')
          }
          if (el.initializer && !isNullishLiteral(el.initializer)) {
            failUnsupported(el.initializer, 'JSX child .map() parameter default initializer')
          }
          if (ts.isObjectBindingPattern(el.name) || ts.isArrayBindingPattern(el.name)) {
            failUnsupported(el, 'nested destructuring in JSX child .map() parameter')
          }
          if (el.propertyName && ts.isComputedPropertyName(el.propertyName)) {
            const key = staticString(el.propertyName.expression)
            if (key === undefined) {
              failUnsupported(el.propertyName, 'dynamic computed key in JSX child .map() parameter')
            }
          }
          walkName(el.name, depth + 1)
        }
      }
    }
    for (const param of fnNode.parameters ?? []) {
      if (param.dotDotDotToken) {
        failUnsupported(param, 'rest parameter in JSX child .map() callback')
      }
      if (param.initializer && !isNullishLiteral(param.initializer)) {
        failUnsupported(param.initializer, 'JSX child .map() parameter default initializer')
      }
      walkName(param.name, 0)
    }
  }

  function resolveActiveParamArrayItems(expr) {
    if (!activeParamEnv) return null
    const recv = unwrapExpression(expr)
    if (ts.isIdentifier(recv) && activeParamEnv.has(recv.text)) {
      const entry = activeParamEnv.get(recv.text)
      const items = entry?.arrayItems?.get('')
      return { rooted: true, items: items && items.length ? items : null }
    }
    if (ts.isPropertyAccessExpression(recv) || ts.isElementAccessExpression(recv)) {
      const { root, path, hasDynamicKey } = extractMemberChain(recv)
      if (ts.isIdentifier(root) && activeParamEnv.has(root.text)) {
        const entry = activeParamEnv.get(root.text)
        const key = hasDynamicKey ? undefined : path.join('.')
        const items = key !== undefined ? entry?.arrayItems?.get(key) : undefined
        return { rooted: true, items: items && items.length ? items : null }
      }
    }
    return null
  }

  function extractLiteralMapItems(expr, out) {
    const recv = unwrapExpression(expr)
    const activeResolved = resolveActiveParamArrayItems(recv)
    if (activeResolved) {
      if (activeResolved.items) {
        for (const el of activeResolved.items) if (el) out.push(el)
        return true
      }
      return false
    }
    if (ts.isArrayLiteralExpression(recv)) {
      const exp = expandArrayElements(recv.elements, [])
      for (const el of exp.elements) if (el) out.push(el)
      return true
    }
    if (ts.isConditionalExpression(recv)) {
      const a = extractLiteralMapItems(recv.whenTrue, out)
      const b = extractLiteralMapItems(recv.whenFalse, out)
      return a || b
    }
    if (ts.isBinaryExpression(recv)) {
      const op = recv.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) {
        return extractLiteralMapItems(recv.right, out)
      }
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        const a = extractLiteralMapItems(recv.left, out)
        const b = extractLiteralMapItems(recv.right, out)
        return a || b
      }
    }
    return false
  }

  function buildMapParamEnv(recvExpr, cbNode) {
    const items = []
    if (!extractLiteralMapItems(recvExpr, items) || !items.length) return null
    const param = cbNode.parameters?.[0]
    if (!param) return null
    const itemStringBranches = []
    const propMap = new Map()
    const arrayItemsMap = new Map()
    let hasStringProps = false
    function addPathBranch(pathKey, branches) {
      hasStringProps = true
      const list = propMap.get(pathKey) ?? []
      list.push(branches)
      propMap.set(pathKey, list)
    }
    function addArrayItems(pathKey, elements) {
      hasStringProps = true
      const list = arrayItemsMap.get(pathKey) ?? []
      for (const el of elements) if (el) list.push(el)
      arrayItemsMap.set(pathKey, list)
    }
    function collectNestedValue(valExpr, prefix, depth) {
      if (depth > 8) failUnsupported(valExpr, 'deeply nested literal .map() item')
      const u = ts.skipOuterExpressions(valExpr)
      if (!u || isNullishLiteral(u)) return
      const pb = stringBranches(u, undefined, false)
      if (pb !== undefined) {
        addPathBranch(prefix, pb)
        return
      }
      if (ts.isObjectLiteralExpression(u)) {
        collectObjItemProps(u, prefix, depth + 1)
        return
      }
      if (ts.isArrayLiteralExpression(u)) {
        collectArrayItemProps(u, prefix, depth + 1)
      }
    }
    function collectArrayItemProps(arrLit, prefix, depth) {
      const exp = expandArrayElements(arrLit.elements, [])
      if (exp.hasDynamic) failUnsupported(arrLit, 'dynamic spread in nested literal .map() tuple')
      addArrayItems(prefix, exp.elements)
      for (let idx = 0; idx < exp.elements.length; idx++) {
        const el = exp.elements[idx]
        if (!el) continue
        const key = prefix ? `${prefix}.${idx}` : String(idx)
        collectNestedValue(el, key, depth)
      }
    }
    function collectObjItemProps(objLit, prefix, depth) {
      for (const prop of objLit.properties) {
        if (ts.isSpreadAssignment(prop)) {
          const spreadTarget = unwrapExpression(prop.expression)
          if (ts.isObjectLiteralExpression(spreadTarget)) {
            collectObjItemProps(spreadTarget, prefix, depth + 1)
          } else {
            failUnsupported(prop, 'dynamic object spread in literal .map() receiver')
          }
        } else if (ts.isPropertyAssignment(prop)) {
          const { names, dynamic } = propertyNames(prop.name)
          if (dynamic) failUnsupported(prop, 'dynamic property key in literal .map() receiver')
          for (const k of names) {
            const key = prefix ? `${prefix}.${k}` : k
            collectNestedValue(prop.initializer, key, depth)
          }
        } else if (ts.isGetAccessorDeclaration(prop)) {
          const { names, dynamic } = propertyNames(prop.name)
          if (dynamic) failUnsupported(prop, 'dynamic getter key in literal .map() receiver')
          for (const ret of getterExpressions(prop)) {
            for (const k of names) {
              const key = prefix ? `${prefix}.${k}` : k
              collectNestedValue(ret, key, depth)
            }
          }
        } else if (ts.isShorthandPropertyAssignment(prop)) {
          // Shorthand identifier is validated as a benign runtime leaf by collectMapReceiverItem.
        } else {
          failUnsupported(prop, 'unsupported object member in literal .map() receiver')
        }
      }
    }
    for (const rawItem of items) {
      const item = ts.skipOuterExpressions(rawItem)
      if (!item || isNullishLiteral(item)) continue
      const b = stringBranches(item, undefined, false)
      if (b !== undefined) {
        itemStringBranches.push(b)
      } else if (ts.isObjectLiteralExpression(item)) {
        collectObjItemProps(item, '', 0)
      } else if (ts.isArrayLiteralExpression(item)) {
        collectArrayItemProps(item, '', 0)
      }
    }
    if (!itemStringBranches.length && !hasStringProps) return null
    const mergedItem = itemStringBranches.length ? unionBranches(itemStringBranches, recvExpr) : []
    const mergedProps = new Map()
    for (const [k, lists] of propMap) {
      mergedProps.set(k, unionBranches(lists, recvExpr))
    }
    const env = new Map(activeParamEnv ?? [])
    function subPropsFor(prefix) {
      const sub = new Map()
      const dot = `${prefix}.`
      for (const [k, v] of mergedProps) {
        if (k.startsWith(dot)) sub.set(k.slice(dot.length), v)
      }
      return sub
    }
    function subArrayItemsFor(prefix) {
      const sub = new Map()
      const dot = `${prefix}.`
      for (const [k, v] of arrayItemsMap) {
        if (k === prefix) sub.set('', v)
        else if (k.startsWith(dot)) sub.set(k.slice(dot.length), v)
      }
      return sub
    }
    if (ts.isIdentifier(param.name)) {
      env.set(param.name.text, { branches: mergedItem, props: mergedProps, arrayItems: arrayItemsMap, hasStringProps })
    } else if (ts.isObjectBindingPattern(param.name)) {
      for (const el of param.name.elements) {
        if (!ts.isBindingElement(el) || !ts.isIdentifier(el.name)) continue
        const key = el.propertyName
          ? ts.isIdentifier(el.propertyName) || ts.isStringLiteralLike(el.propertyName)
            ? el.propertyName.text
            : ts.isComputedPropertyName(el.propertyName)
              ? staticString(el.propertyName.expression)
              : undefined
          : el.name.text
        if (key) {
          const direct = mergedProps.get(key) ?? []
          const sub = subPropsFor(key)
          const subArr = subArrayItemsFor(key)
          if (direct.length || sub.size || subArr.size) {
            env.set(el.name.text, {
              branches: direct,
              props: sub,
              arrayItems: subArr,
              hasStringProps: sub.size > 0 || subArr.size > 0,
            })
          }
        }
      }
    } else if (ts.isArrayBindingPattern(param.name)) {
      for (let idx = 0; idx < param.name.elements.length; idx++) {
        const el = param.name.elements[idx]
        if (!ts.isBindingElement(el) || !ts.isIdentifier(el.name)) continue
        const key = String(idx)
        const direct = mergedProps.get(key) ?? []
        const sub = subPropsFor(key)
        const subArr = subArrayItemsFor(key)
        if (direct.length || sub.size || subArr.size) {
          env.set(el.name.text, {
            branches: direct,
            props: sub,
            arrayItems: subArr,
            hasStringProps: sub.size > 0 || subArr.size > 0,
          })
        }
      }
    }
    return env.size ? env : null
  }

  function collectMapReceiverItem(expr) {
    const item = ts.skipOuterExpressions(expr)
    if (!item || isNullishLiteral(item)) return
    if (ts.isObjectLiteralExpression(item)) {
      for (const prop of item.properties) {
        if (ts.isSpreadAssignment(prop)) {
          collectMapReceiverItem(prop.expression)
        } else if (ts.isPropertyAssignment(prop)) {
          collectMapReceiverItem(prop.initializer)
        } else if (ts.isShorthandPropertyAssignment(prop)) {
          if (!isBenignRuntimeLeaf(prop.name)) failUnsupported(prop, 'JSX .map() receiver object property')
        } else if (ts.isGetAccessorDeclaration(prop)) {
          for (const ret of getterExpressions(prop)) collectMapReceiverItem(ret)
        } else {
          failUnsupported(prop, 'JSX .map() receiver object member')
        }
      }
      return
    }
    if (ts.isArrayLiteralExpression(item)) {
      const spreadVisited = []
      const exp = expandArrayElements(item.elements, spreadVisited)
      if (exp.hasDynamic) failUnsupported(item, 'dynamic spread in nested JSX .map() receiver array')
      for (const extra of spreadVisited) if (extra) visit(extra)
      for (const el of exp.elements) {
        if (el) collectMapReceiverItem(el)
      }
      return
    }
    recordBranches(collectChild(item))
    handledNodes.add(item)
  }

  function collectMapReceiver(expr) {
    visitCommaLefts(expr, (left) => {
      if (!isBenignSideExpr(left)) {
        failUnsupported(left, 'side-effecting comma expression in JSX .map() receiver')
      }
      visit(left)
    })
    const recv = unwrapExpression(expr)
    const activeResolved = resolveActiveParamArrayItems(recv)
    if (activeResolved) {
      if (activeResolved.items) return
      failUnsupported(recv, 'unresolvable nested .map() over literal .map() item')
    }
    if (isNullishLiteral(recv) || isBenignRuntimeLeaf(recv)) return
    if (ts.isArrayLiteralExpression(recv)) {
      const spreadVisited = []
      const exp = expandArrayElements(recv.elements, spreadVisited)
      if (exp.hasDynamic) failUnsupported(recv, 'dynamic spread in JSX child .map() receiver')
      for (const extra of spreadVisited) if (extra) visit(extra)
      for (const el of exp.elements) {
        if (el) collectMapReceiverItem(el)
      }
      return
    }
    if (ts.isConditionalExpression(recv)) {
      if (!isBenignSideExpr(recv.condition)) {
        failUnsupported(recv.condition, 'side-effecting condition in JSX .map() receiver')
      }
      visit(recv.condition)
      collectMapReceiver(recv.whenTrue)
      collectMapReceiver(recv.whenFalse)
      return
    }
    if (ts.isBinaryExpression(recv)) {
      const op = recv.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) {
        if (!isBenignSideExpr(recv.left)) {
          failUnsupported(recv.left, 'side-effecting guard in JSX .map() receiver')
        }
        visit(recv.left)
        collectMapReceiver(recv.right)
        return
      }
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        collectMapReceiver(recv.left)
        collectMapReceiver(recv.right)
        return
      }
    }
    failUnsupported(recv, 'JSX child .map() receiver')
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
        if (!isBenignSideExpr(child.left)) {
          failUnsupported(child.left, 'side-effecting comma expression in JSX child')
        }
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
      const { callee, args, extraVisited, hasDynamicArgs, wasIndirect } = unwrapInvocation(child)
      if (ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee)) {
        const method = memberName(callee)
        if (method === 'map' && args.length >= 1 && args[0]) {
          if (wasIndirect) failUnsupported(child, 'indirect .map() invocation in JSX child')
          if (hasDynamicArgs) failUnsupported(child, 'dynamic spread in JSX child .map()')
          if (args.length > 1 && args[1] && !isNullishLiteral(args[1])) {
            failUnsupported(args[1], 'JSX child .map() thisArg')
          }
          for (const extra of extraVisited) if (extra) visit(extra)
          collectMapReceiver(callee.expression)
          visit(callee.expression)
          for (const extraArg of args.slice(1)) if (extraArg) visit(extraArg)
          const cb = args[0]
          if (!isFunctionExpr(cb)) failUnsupported(cb, 'JSX child .map() callback')
          const cbNode = unwrapExpression(cb)
          checkMapParamDefaults(cbNode)
          const rets = functionReturnExpressions(cb)
          if (!rets.length) failUnsupported(cb, 'JSX child .map() callback without return')
          const prevEnv = activeParamEnv
          const nextEnv = buildMapParamEnv(callee.expression, cbNode)
          if ((nextEnv || activeParamEnv) && cbNode.body && ts.isBlock(cbNode.body)) {
            failUnsupported(cbNode.body, 'block-body callback in literal .map()')
          }
          if (nextEnv) activeParamEnv = nextEnv
          try {
            for (const ret of rets) {
              recordBranches(collectChild(ret))
              handledNodes.add(ret)
            }
          } finally {
            activeParamEnv = prevEnv
          }
          visit(cb)
          return [[null]]
        }
        if (method === 'join' && isJoinReceiverSafe(callee.expression)) {
          if (wasIndirect) failUnsupported(child, 'indirect .join() invocation in JSX child')
          if (hasDynamicArgs) failUnsupported(child, 'dynamic spread in JSX child .join()')
          for (const extra of extraVisited) if (extra) visit(extra)
          for (const extraArg of args.slice(1)) if (extraArg) visit(extraArg)
          if (args.length === 0 || !args[0] || isNullishLiteral(args[0])) {
            return [[null]]
          }
          const sepBranches = stringBranches(args[0], visit, true)
          if (sepBranches !== undefined) {
            recordBranches(sepBranches)
            return [[null]]
          }
          if (isBenignRuntimeLeaf(args[0])) {
            visit(args[0])
            return [[null]]
          }
          failUnsupported(args[0], 'JSX child .join() separator')
        }
      }
      if (ts.isIdentifier(callee) && isAllowedFormatter(callee.text)) {
        if (wasIndirect) failUnsupported(child, `indirect call to formatter ${callee.text}()`)
        if (hasDynamicArgs) failUnsupported(child, `dynamic spread in formatter ${callee.text}()`)
        for (const extra of extraVisited) if (extra) visit(extra)
        for (const arg of args) {
          if (!arg || isNullishLiteral(arg)) continue
          const argBranches = stringBranches(arg, visit, true)
          if (argBranches !== undefined) {
            recordBranches(argBranches)
          } else if (isBenignRuntimeLeaf(arg)) {
            visit(arg)
          } else {
            failUnsupported(arg, `formatter ${callee.text}() argument`)
          }
        }
        return [[null]]
      }
      failUnsupported(child, 'JSX child call expression', calleeName(callee) || 'anonymous')
    }
    if (isBenignRuntimeLeaf(child)) {
      return [[null]]
    }
    failUnsupported(child, 'JSX child expression')
  }

  function resolveClassRenderExprs(clsNode, seenNames, modCtx) {
    const exprs = []
    for (const member of clsNode.members ?? []) {
      if (ts.isClassStaticBlockDeclaration(member)) {
        failUnsupported(member, 'class static initialization block')
      }
      if (ts.isConstructorDeclaration(member) && member.body) {
        function checkCtorBody(n) {
          if (ts.isFunctionLike(n) || ts.isClassLike(n)) return
          if (ts.isBinaryExpression(n) && isAssignmentOp(n.operatorToken.kind)) {
            const lhs = unwrapExpression(n.left)
            if (
              (ts.isPropertyAccessExpression(lhs) || ts.isElementAccessExpression(lhs)) &&
              unwrapExpression(lhs.expression).kind === ts.SyntaxKind.ThisKeyword
            ) {
              const prop = memberName(lhs)
              if (!prop || prop === 'render') {
                failUnsupported(n, 'class constructor render/dynamic this assignment')
              }
            }
          }
          if (ts.isCallExpression(n)) {
            const assignArgs = isObjectAssignCall(n)
            if (assignArgs && assignArgs[0] && unwrapExpression(assignArgs[0]).kind === ts.SyntaxKind.ThisKeyword) {
              failUnsupported(n, 'class constructor Object.assign(this, ...)')
            }
            const defArgs = objectStaticCall(n, 'defineProperty') || objectStaticCall(n, 'defineProperties')
            if (defArgs && defArgs[0] && unwrapExpression(defArgs[0]).kind === ts.SyntaxKind.ThisKeyword) {
              failUnsupported(n, 'class constructor Object.defineProperty(this, ...)')
            }
          }
          ts.forEachChild(n, checkCtorBody)
        }
        ts.forEachChild(member.body, checkCtorBody)
        continue
      }
      const { names, dynamic } = member.name ? propertyNames(member.name) : { names: [], dynamic: false }
      if (dynamic) failUnsupported(member, 'dynamic class component member name')
      if (!names.includes('render')) continue
      if (ts.isMethodDeclaration(member) && member.body) {
        exprs.push(...returnExpressions(member.body))
      } else if (ts.isPropertyDeclaration(member) && member.initializer) {
        if (!isFunctionExpr(member.initializer)) {
          failUnsupported(member.initializer, 'class component render property')
        }
        exprs.push(...functionReturnExpressions(member.initializer))
      } else if (ts.isGetAccessorDeclaration(member)) {
        const rets = getterExpressions(member)
        if (!rets.length) failUnsupported(member, 'class component render getter without return')
        for (const ret of rets) {
          if (!isFunctionExpr(ret)) failUnsupported(ret, 'class component render getter')
          exprs.push(...functionReturnExpressions(ret))
        }
      }
    }
    for (const clause of clsNode.heritageClauses ?? []) {
      if (clause.token !== ts.SyntaxKind.ExtendsKeyword) continue
      for (const heritage of clause.types) {
        const baseExpr = unwrapExpression(heritage.expression)
        if (isReactBaseClass(baseExpr, modCtx)) continue
        const baseReturns = componentReturnExprsFromExpr(baseExpr, seenNames, modCtx, true)
        exprs.push(...baseReturns)
      }
    }
    return exprs
  }

  function resolveModuleExportExpr(targetRelFile, exportName, seenExports) {
    const key = `${targetRelFile}#${exportName}`
    if (seenExports.has(key)) return undefined
    seenExports.add(key)
    const targetMod = parsedModules.get(targetRelFile)
    if (!targetMod) return undefined
    if (exportName === 'default') {
      if (targetMod.defaultExport) return { node: targetMod.defaultExport, modCtx: targetMod }
    } else if (targetMod.namedExports.has(exportName)) {
      const entry = targetMod.namedExports.get(exportName)
      if (entry && entry.localRef) {
        const defs = targetMod.localDefs.get(entry.localRef)
        if (defs && defs.length) return { node: defs[0], modCtx: targetMod }
        if (targetMod.namespaceImports?.has(entry.localRef)) {
          const nextMod = resolveParsedModule(targetRelFile, targetMod.namespaceImports.get(entry.localRef))
          if (nextMod) return { namespaceMod: nextMod, modCtx: nextMod }
        }
        if (targetMod.localImports?.has(entry.localRef)) {
          const { mod, imported } = targetMod.localImports.get(entry.localRef)
          const nextMod = resolveParsedModule(targetRelFile, mod)
          if (nextMod) return resolveModuleExportExpr(nextMod.relFile, imported, seenExports)
        }
      } else if (entry) {
        return { node: entry, modCtx: targetMod }
      }
    }
    for (const reExp of targetMod.reExports) {
      const nextMod = resolveParsedModule(targetRelFile, reExp.mod)
      if (!nextMod) continue
      if (reExp.star) {
        const found = resolveModuleExportExpr(nextMod.relFile, exportName, seenExports)
        if (found) return found
      } else if (reExp.namespaceExport === exportName) {
        return { namespaceMod: nextMod, modCtx: nextMod }
      } else if (reExp.exported === exportName) {
        const found = resolveModuleExportExpr(nextMod.relFile, reExp.imported, seenExports)
        if (found) return found
      }
    }
  }

  function resolveStaticMemberOnDef(def, propName) {
    if (ts.isObjectLiteralExpression(def)) {
      return findObjectLiteralPropExpr(def, propName)
    }
    if (ts.isClassDeclaration(def) || ts.isClassExpression(def)) {
      for (const member of def.members ?? []) {
        const mods = ts.canHaveModifiers(member) ? ts.getModifiers(member) : undefined
        if (!mods?.some((m) => m.kind === ts.SyntaxKind.StaticKeyword)) continue
        const { names } = member.name ? propertyNames(member.name) : { names: [] }
        if (!names.includes(propName)) continue
        if (ts.isPropertyDeclaration(member) && member.initializer) return member.initializer
        if (ts.isMethodDeclaration(member)) return member
        if (ts.isGetAccessorDeclaration(member)) {
          const rets = getterExpressions(member)
          if (rets.length) return rets[0]
        }
      }
    }
    if (ts.isCallExpression(def)) {
      const freezeArgs = objectStaticCall(def, 'freeze')
      if (freezeArgs && freezeArgs[0]) {
        return resolveStaticMemberOnDef(unwrapExpression(freezeArgs[0]), propName)
      }
      const assignArgs = isObjectAssignCall(def)
      if (assignArgs) {
        for (let idx = assignArgs.length - 1; idx >= 0; idx--) {
          const arg = assignArgs[idx]
          if (!arg) continue
          const found = resolveStaticMemberOnDef(unwrapExpression(arg), propName)
          if (found) return found
        }
      }
    }
  }

  function componentReturnExprsFromExpr(expr, seenNames, modCtx = null, requireResolved = false) {
    const node = unwrapExpression(expr)
    if (ts.isStringLiteralLike(node) || ts.isNoSubstitutionTemplateLiteral(node)) return []
    if (ts.isFunctionDeclaration(node)) return returnExpressions(node.body)
    if (isFunctionExpr(node)) return functionReturnExpressions(node)
    if (ts.isMethodDeclaration(node)) return returnExpressions(node.body)
    if (ts.isClassDeclaration(node) || ts.isClassExpression(node)) {
      return resolveClassRenderExprs(node, seenNames, modCtx)
    }
    if (ts.isCallExpression(node)) {
      const { callee, args } = unwrapInvocation(node)
      const tagCallee = calleeName(callee)
      if (canonicalReactWrapper(callee, modCtx) && args.length >= 1 && args[0]) {
        return componentReturnExprsFromExpr(args[0], seenNames, modCtx, requireResolved)
      }
      if (isObjectAssignCall(node) && args.length >= 1 && args[0]) {
        return componentReturnExprsFromExpr(args[0], seenNames, modCtx, requireResolved)
      }
      failUnsupported(node, 'component wrapper call', tagCallee || 'anonymous')
    }
    if (ts.isConditionalExpression(node)) {
      return [
        ...componentReturnExprsFromExpr(node.whenTrue, seenNames, modCtx, requireResolved),
        ...componentReturnExprsFromExpr(node.whenFalse, seenNames, modCtx, requireResolved),
      ]
    }
    if (ts.isBinaryExpression(node)) {
      const op = node.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) {
        return componentReturnExprsFromExpr(node.right, seenNames, modCtx, requireResolved)
      }
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        return [
          ...componentReturnExprsFromExpr(node.left, seenNames, modCtx, requireResolved),
          ...componentReturnExprsFromExpr(node.right, seenNames, modCtx, requireResolved),
        ]
      }
    }
    if (ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node)) {
      const base = unwrapExpression(node.expression)
      const prop = memberName(node)
      if (!prop) failUnsupported(node, 'dynamic compound component tag')
      if (ts.isIdentifier(base)) {
        if (reactNamespaces.has(base.text) && REACT_BUILTIN_COMPONENTS.has(prop)) {
          return []
        }
        if (!modCtx && importedConsoleNamespaces.has(base.text)) {
          const targetRelFile = importedConsoleNamespaces.get(base.text)
          const resolved = resolveModuleExportExpr(targetRelFile, prop, new Set())
          if (resolved) {
            if (resolved.node?.unresolvedExport) {
              failUnsupported(node, 'unresolved destructured console export component', `${base.text}.${prop}`)
            }
            if (resolved.node) {
              return componentReturnExprsFromExpr(resolved.node, seenNames, resolved.modCtx, true)
            }
          }
          failUnsupported(node, 'unresolved console namespace component tag', `${base.text}.${prop}`)
        }
        if (!modCtx && importedConsoleComponents.has(base.text)) {
          const { targetRelFile, exportName } = importedConsoleComponents.get(base.text)
          const resolved = resolveModuleExportExpr(targetRelFile, exportName, new Set())
          if (resolved?.namespaceMod) {
            const memRes = resolveModuleExportExpr(resolved.namespaceMod.relFile, prop, new Set())
            if (memRes?.node && !memRes.node.unresolvedExport) {
              return componentReturnExprsFromExpr(memRes.node, seenNames, memRes.modCtx, true)
            }
            failUnsupported(node, 'unresolved re-exported namespace component tag', `${base.text}.${prop}`)
          }
          if (resolved?.node && !resolved.node.unresolvedExport) {
            const mem = resolveStaticMemberOnDef(unwrapExpression(resolved.node), prop)
            if (mem) {
              return componentReturnExprsFromExpr(mem, seenNames, resolved.modCtx, true)
            }
          }
        }
        const defsMap = modCtx ? modCtx.localDefs : componentDefs
        const baseDefs = defsMap.get(base.text) ?? []
        const out = []
        let foundMember = false
        for (const def of baseDefs) {
          const mem = resolveStaticMemberOnDef(unwrapExpression(def), prop)
          if (mem) {
            foundMember = true
            out.push(...componentReturnExprsFromExpr(mem, seenNames, modCtx, true))
          }
        }
        if (!modCtx) {
          const assigned = staticMemberDefs.get(`${base.text}.${prop}`) ?? []
          for (const rhs of assigned) {
            foundMember = true
            out.push(...componentReturnExprsFromExpr(rhs, seenNames, modCtx, true))
          }
        }
        if (foundMember) return out
        if (prop === 'Provider' && contextBindings.has(base.text)) {
          return []
        }
        if (prop === 'Consumer' && contextBindings.has(base.text)) {
          failUnsupported(node, 'Context.Consumer render-prop component')
        }
      }
      failUnsupported(node, 'unresolved compound component tag', prop)
    }
    if (ts.isIdentifier(node)) {
      if (node.text === fragment || importedReactBuiltins.has(node.text)) return []
      if (!modCtx && contextBindings.has(node.text)) return []
      const scopeKey = `${modCtx ? modCtx.relFile : relFile}:${node.text}`
      if (seenNames.has(scopeKey)) return []
      const defsMap = modCtx ? modCtx.localDefs : componentDefs
      const defs = defsMap.get(node.text)
      if (defs && defs.length) {
        seenNames.add(scopeKey)
        const out = []
        for (const def of defs) {
          out.push(...componentReturnExprsFromExpr(def, seenNames, modCtx, requireResolved))
        }
        return out
      }
      if (!modCtx && importedConsoleComponents.has(node.text)) {
        seenNames.add(scopeKey)
        const { targetRelFile, exportName } = importedConsoleComponents.get(node.text)
        const resolved = resolveModuleExportExpr(targetRelFile, exportName, new Set())
        if (resolved) {
          if (resolved.node?.unresolvedExport) {
            failUnsupported(node, 'unresolved destructured console export component', `${targetRelFile}#${exportName}`)
          }
          return componentReturnExprsFromExpr(resolved.node, seenNames, resolved.modCtx, true)
        }
        failUnsupported(node, 'unresolved console module component export', `${targetRelFile}#${exportName}`)
      }
      if (!modCtx && unresolvedComponentBindings.has(node.text)) {
        failUnsupported(node, 'unresolved destructured component tag', node.text)
      }
      if (requireResolved && !importedExternalNames.has(node.text)) {
        failUnsupported(node, 'unresolved component tag', node.text)
      }
      return []
    }
    if (requireResolved) {
      failUnsupported(node, 'unrecognized component tag expression')
    }
    return []
  }

  function inspectComponentReturn(expr, modCtx = null, seenIds = new Set()) {
    const node = ts.skipOuterExpressions(expr)
    if (isNullishLiteral(node) || node.kind === ts.SyntaxKind.FalseKeyword) return
    if (handledNodes.has(node) || inspectedComponentReturns.has(node)) return
    // Element returns (`createElement`/`jsx`) are walked directly by `visit(source)`;
    // leaving them to `visit` prevents double-counting components rendered in multiple places.
    if (!modCtx && elementCall(node)) return
    if (modCtx && ts.isIdentifier(node)) {
      const key = `${modCtx.relFile}:${node.text}`
      if (!seenIds.has(key)) {
        const defs = modCtx.localDefs.get(node.text)
        if (defs && defs.length) {
          seenIds.add(key)
          for (const d of defs) inspectComponentReturn(d, modCtx, seenIds)
          return
        }
      }
    }
    if (ts.isConditionalExpression(node)) {
      inspectComponentReturn(node.whenTrue, modCtx, seenIds)
      inspectComponentReturn(node.whenFalse, modCtx, seenIds)
      return
    }
    if (ts.isBinaryExpression(node)) {
      const op = node.operatorToken.kind
      if (op === ts.SyntaxKind.CommaToken) {
        inspectComponentReturn(node.right, modCtx, seenIds)
        return
      }
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) {
        inspectComponentReturn(node.right, modCtx, seenIds)
        return
      }
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        inspectComponentReturn(node.left, modCtx, seenIds)
        inspectComponentReturn(node.right, modCtx, seenIds)
        return
      }
    }
    inspectedComponentReturns.add(node)
    recordBranches(collectChild(node))
    handledNodes.add(node)
  }

  function isContextProviderTag(tagExpr) {
    if (!tagExpr) return false
    const node = unwrapExpression(tagExpr)
    if (ts.isIdentifier(node) && contextBindings.has(node.text)) {
      allowedContextNodes.add(node)
      return true
    }
    if (ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node)) {
      const base = unwrapExpression(node.expression)
      const prop = memberName(node)
      if (ts.isIdentifier(base) && contextBindings.has(base.text) && prop === 'Provider') {
        allowedContextNodes.add(base)
        allowedContextNodes.add(node)
        return true
      }
    }
    return false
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
      const resolved = baseEl ? resolveElementTags(baseEl) : { tags: [], hasUnresolved: false }
      resolvedTags = resolved.tags
      if (baseEl && (resolvedTags.length === 0 || resolved.hasUnresolved)) {
        failUnsupported(node, 'cloneElement on unresolvable target element')
      }
    }
    if (tag && kind !== 'cloneElement') {
      const unwrappedTag = unwrapExpression(tag)
      const isInlineTag =
        isFunctionExpr(unwrappedTag) ||
        ts.isClassExpression(unwrappedTag) ||
        ts.isCallExpression(unwrappedTag) ||
        ts.isConditionalExpression(unwrappedTag) ||
        ts.isBinaryExpression(unwrappedTag)
      const compReturns = componentReturnExprsFromExpr(tag, new Set())
      for (const ret of compReturns) {
        if (isInlineTag) {
          if (!handledNodes.has(ret) && !inspectedComponentReturns.has(ret)) {
            inspectedComponentReturns.add(ret)
            recordBranches(collectChild(ret))
            handledNodes.add(ret)
          }
        } else {
          inspectComponentReturn(ret)
        }
      }
      visit(tag)
    }
    const { isInline, hasForbiddenTag, isBr, isTextarea, lowerNames: tagLowerNames } = tagInfo(resolvedTags)
    const isContextProvider = resolvedTags.some((t) => isContextProviderTag(t))
    if (hasForbiddenTag) {
      failUnsupported(node, 'unsupported <style>/<script> JSX element')
    }
    let baseBranches
    if (baseEl) {
      baseBranches = collectChild(baseEl)
      handledNodes.add(baseEl)
    }
    const propChildren = []
    const propHtmlBranches = []
    if (props) collectProps(props, propChildren, propHtmlBranches, { isTextarea, isContextProvider, tagLowerNames })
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

  function isCallableReference(node, seen = new Set()) {
    if (!node) return false
    const u = unwrapExpression(node)
    if (seen.has(u)) return false
    seen.add(u)
    if (isFunctionExpr(u) || ts.isFunctionDeclaration(u) || ts.isMethodDeclaration(u) || ts.isClassExpression(u)) {
      return true
    }
    if (isReactHookCall(u, 'useCallback') || isReactHookCall(u, 'useContext')) return true
    const assignArgs = isObjectAssignCall(u)
    if (assignArgs && assignArgs[0] && isCallableReference(assignArgs[0], seen)) {
      return true
    }
    if (ts.isConditionalExpression(u)) {
      return isCallableReference(u.whenTrue, seen) || isCallableReference(u.whenFalse, seen)
    }
    if (ts.isBinaryExpression(u)) {
      const op = u.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) return isCallableReference(u.right, seen)
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        return isCallableReference(u.left, seen) || isCallableReference(u.right, seen)
      }
    }
    if (ts.isIdentifier(u)) {
      if (
        localCallableNames.has(u.text) ||
        callDestructuredBindings.has(u.text) ||
        importedConsoleComponents.has(u.text) ||
        importedExternalNames.has(u.text)
      ) {
        return true
      }
      for (const def of componentDefs.get(u.text) ?? []) {
        const uDef = unwrapExpression(def)
        if (ts.isCallExpression(uDef) || isCallableReference(uDef, seen)) {
          return true
        }
      }
      return false
    }
    if (ts.isPropertyAccessExpression(u) || ts.isElementAccessExpression(u)) {
      const { root, path, hasDynamicKey } = extractMemberChain(u)
      if (ts.isIdentifier(root) && useMemoVars.has(root.text)) return true
      if (ts.isIdentifier(root)) {
        let frontier = [...(componentDefs.get(root.text) ?? [])]
        for (let stepIdx = 0; stepIdx < path.length; stepIdx++) {
          const step = path[stepIdx]
          const nextFrontier = []
          const stepSeen = new Set(frontier)
          const nextSeen = new Set()
          const pushNext = (node) => {
            if (node && !nextSeen.has(node)) {
              nextSeen.add(node)
              nextFrontier.push(node)
            }
          }
          for (const cur of frontier) {
            const uCur = unwrapExpression(cur)
            if (ts.isCallExpression(uCur)) return true
            if (ts.isIdentifier(uCur) && componentDefs.has(uCur.text)) {
              for (const aliasDef of componentDefs.get(uCur.text)) {
                if (!seen.has(aliasDef) && !stepSeen.has(aliasDef)) {
                  stepSeen.add(aliasDef)
                  frontier.push(aliasDef)
                }
              }
            }
            if (ts.isArrayLiteralExpression(uCur)) {
              if (step !== undefined && /^\d+$/.test(step)) {
                const idx = Number(step)
                const exp = expandArrayElements(uCur.elements, [])
                if (exp.hasDynamic) return true
                if (exp.elements[idx]) pushNext(exp.elements[idx])
              } else {
                for (const el of uCur.elements) {
                  if (ts.isSpreadElement(el) || exprContainsCallable(el)) return true
                }
              }
            } else if (step !== undefined) {
              const mem = resolveStaticMemberOnDef(uCur, step)
              if (mem) pushNext(mem)
            } else if (exprContainsCallable(uCur)) {
              return true
            }
          }
          if (stepIdx === 0 && step !== undefined) {
            for (const rhs of staticMemberDefs.get(`${root.text}.${step}`) ?? []) {
              pushNext(rhs)
            }
          }
          frontier = nextFrontier
        }
        for (const leaf of frontier) {
          if (isCallableReference(leaf, seen)) return true
        }
        if (hasDynamicKey && localCallableContainers.has(root.text)) return true
      } else if (exprContainsCallable(u.expression)) {
        return true
      }
    }
    return false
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
    if (allowUpdater && isCallableReference(node)) {
      failUnsupported(node, `named callable updater in ${label}`)
    }
    const branches = stringBranches(node, undefined, true)
    if (branches !== undefined) {
      recordBranches(branches)
      return
    }
    if (isBenignRuntimeLeaf(node)) return
    if (ts.isCallExpression(node)) {
      const inv = unwrapInvocation(node)
      const { callee, args, hasDynamicArgs } = inv
      if (isGlobalNamed(callee, 'String') && !hasDynamicArgs && args.length >= 1 && args[0]) {
        markAllowedIndirect(inv, node)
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
        if (names.includes('__proto__')) {
          for (const pv of values) {
            if (!pv || isNullishLiteral(pv)) continue
            if (isBenignRuntimeLeaf(pv)) {
              failUnsupported(pv, '__proto__ in setRead')
            }
            checkObjectErrorProps(pv)
          }
          continue
        }
        recordErrorField(names, dynamic, values)
      }
      return
    }
    const assignArgs = isObjectAssignCall(node)
    if (assignArgs) {
      checkedObjectHelperNodes.add(node)
      for (const arg of assignArgs) if (arg) checkObjectErrorProps(arg)
      return
    }
    const fromEntriesArgs = objectStaticCall(node, 'fromEntries')
    if (fromEntriesArgs && fromEntriesArgs[0]) {
      checkedObjectHelperNodes.add(node)
      const entries = extractFromEntriesList(fromEntriesArgs[0], true)
      if (entries) {
        for (const entry of entries) {
          const entryNode = entry ? unwrapExpression(entry) : undefined
          if (entryNode && ts.isArrayLiteralExpression(entryNode)) {
            const pairExp = expandArrayElements(entryNode.elements, [])
            if (pairExp.hasDynamic) failUnsupported(entryNode, 'dynamic spread in setRead Object.fromEntries pair')
            const pair = pairExp.elements
            if (pair[0] && pair[1]) {
              const { names, dynamic } = keyExprNames(pair[0])
              recordErrorField(names, dynamic, [pair[1]])
            } else {
              failUnsupported(entryNode, 'setRead Object.fromEntries pair')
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
      checkedObjectHelperNodes.add(node)
      if (defineArgs[0]) checkObjectErrorProps(defineArgs[0])
      if (defineArgs[1] && defineArgs[2]) {
        const { names, dynamic } = keyExprNames(defineArgs[1])
        recordErrorField(names, dynamic, descriptorValues(defineArgs[2], true))
      }
      return
    }
    const definePropsArgs = objectStaticCall(node, 'defineProperties')
    if (definePropsArgs && definePropsArgs.length >= 1) {
      checkedObjectHelperNodes.add(node)
      if (definePropsArgs[0]) checkObjectErrorProps(definePropsArgs[0])
      if (definePropsArgs[1]) {
        collectDescriptorMap(definePropsArgs[1], recordErrorField, true)
      }
      return
    }
    const createArgs = objectStaticCall(node, 'create')
    if (createArgs) {
      checkedObjectHelperNodes.add(node)
      if (createArgs[0] && !isNullishLiteral(createArgs[0])) {
        const proto = ts.skipOuterExpressions(createArgs[0])
        if (isBenignRuntimeLeaf(proto)) {
          failUnsupported(proto, 'Object.create prototype in setRead')
        }
        checkObjectErrorProps(proto)
      }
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
    if (ts.isCallExpression(node)) {
      const callExpr = unwrapExpression(node.expression)
      if (ts.isIdentifier(callExpr) && callExpr.text === 'checkedLedger' && isAllowedCheckedLedger()) {
        return
      }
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
    if (isCallableReference(node)) {
      failUnsupported(node, 'named callable updater in setRead')
    }
    checkObjectErrorProps(node)
  }

  function isSessionStoreGet(node) {
    if (relFile !== 'session.ts' || !ts.isCallExpression(node)) return false
    const callee = unwrapExpression(node.expression)
    return (
      (ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee)) &&
      ts.isIdentifier(unwrapExpression(callee.expression)) &&
      unwrapExpression(callee.expression).text === 'store' &&
      memberName(callee) === 'get'
    )
  }

  function isSessionStoreSending(node) {
    if (relFile !== 'session.ts' || !ts.isCallExpression(node)) return false
    const callee = unwrapExpression(node.expression)
    return (
      (ts.isPropertyAccessExpression(callee) || ts.isElementAccessExpression(callee)) &&
      ts.isIdentifier(unwrapExpression(callee.expression)) &&
      unwrapExpression(callee.expression).text === 'store' &&
      memberName(callee) === 'sending'
    )
  }

  function checkStateValue(argExpr, label, allowUpdater) {
    const node = ts.skipOuterExpressions(argExpr)
    if (!node || isNullishLiteral(node)) return
    if (allowUpdater && isFunctionExpr(node)) {
      checkFnFactoryLocals(node, `${label} updater`)
      const rets = functionReturnExpressions(node)
      if (!rets.length) failUnsupported(node, `${label} updater without return`)
      for (const ret of rets) checkStateValue(ret, label, false)
      return
    }
    if (allowUpdater && isCallableReference(node)) {
      failUnsupported(node, `named callable updater in ${label}`)
    }
    if (isSessionStoreGet(node) || isSessionStoreSending(node)) return
    const branches = stringBranches(node, undefined, true)
    if (branches !== undefined) {
      recordBranches(branches)
      return
    }
    if (isBenignRuntimeLeaf(node)) return
    if (ts.isPrefixUnaryExpression(node)) {
      if (node.operator === ts.SyntaxKind.PlusPlusToken || node.operator === ts.SyntaxKind.MinusMinusToken) {
        failUnsupported(node, `${label} value`)
      }
      checkStateValue(node.operand, label, false)
      return
    }
    if (ts.isObjectLiteralExpression(node)) {
      for (const prop of node.properties) {
        if (ts.isSpreadAssignment(prop)) {
          checkStateValue(prop.expression, label, false)
          continue
        }
        if (ts.isPropertyAssignment(prop)) {
          checkStateValue(prop.initializer, label, false)
        } else if (ts.isShorthandPropertyAssignment(prop)) {
          checkStateValue(prop.name, label, false)
        } else if (ts.isGetAccessorDeclaration(prop)) {
          for (const ret of getterExpressions(prop)) checkStateValue(ret, label, false)
        } else {
          failUnsupported(prop, `${label} object property`)
        }
      }
      return
    }
    if (ts.isArrayLiteralExpression(node)) {
      const exp = expandArrayElements(node.elements, [])
      if (exp.hasDynamic) failUnsupported(node, `dynamic spread in ${label}`)
      for (const el of exp.elements) {
        if (el) checkStateValue(el, label, false)
      }
      return
    }
    if (ts.isConditionalExpression(node)) {
      checkStateValue(node.whenTrue, label, false)
      checkStateValue(node.whenFalse, label, false)
      return
    }
    if (ts.isBinaryExpression(node)) {
      const op = node.operatorToken.kind
      if (isAssignmentOp(op)) failUnsupported(node, `${label} assignment expression`)
      if (op === ts.SyntaxKind.CommaToken || op === ts.SyntaxKind.AmpersandAmpersandToken) {
        checkStateValue(node.right, label, false)
        return
      }
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        checkStateValue(node.left, label, false)
        checkStateValue(node.right, label, false)
        return
      }
      checkStateValue(node.left, label, false)
      checkStateValue(node.right, label, false)
      return
    }
    const assignArgs = isObjectAssignCall(node)
    if (assignArgs) {
      checkedObjectHelperNodes.add(node)
      for (const arg of assignArgs) if (arg) checkStateValue(arg, label, false)
      return
    }
    const fromEntriesArgs = objectStaticCall(node, 'fromEntries')
    if (fromEntriesArgs && fromEntriesArgs[0]) {
      checkedObjectHelperNodes.add(node)
      const entries = extractFromEntriesList(fromEntriesArgs[0], true)
      if (entries) {
        for (const entry of entries) {
          const entryNode = entry ? unwrapExpression(entry) : undefined
          if (entryNode && ts.isArrayLiteralExpression(entryNode)) {
            const pairExp = expandArrayElements(entryNode.elements, [])
            if (pairExp.hasDynamic) failUnsupported(entryNode, `dynamic spread in ${label} Object.fromEntries`)
            if (pairExp.elements[1]) checkStateValue(pairExp.elements[1], label, false)
          } else if (entry) {
            failUnsupported(entry, `${label} Object.fromEntries entry`)
          }
        }
      }
      return
    }
    const defineArgs = objectStaticCall(node, 'defineProperty')
    if (defineArgs && defineArgs.length >= 1) {
      checkedObjectHelperNodes.add(node)
      if (defineArgs[0]) checkStateValue(defineArgs[0], label, false)
      if (defineArgs[2]) {
        for (const v of descriptorValues(defineArgs[2], true)) checkStateValue(v, label, false)
      }
      return
    }
    const definePropsArgs = objectStaticCall(node, 'defineProperties')
    if (definePropsArgs && definePropsArgs.length >= 1) {
      checkedObjectHelperNodes.add(node)
      if (definePropsArgs[0]) checkStateValue(definePropsArgs[0], label, false)
      if (definePropsArgs[1]) {
        collectDescriptorMap(definePropsArgs[1], (_names, _dyn, vals) => {
          for (const v of vals) checkStateValue(v, label, false)
        }, true)
      }
      return
    }
    const createArgs = objectStaticCall(node, 'create')
    if (createArgs) {
      checkedObjectHelperNodes.add(node)
      if (createArgs[0] && !isNullishLiteral(createArgs[0])) {
        const proto = ts.skipOuterExpressions(createArgs[0])
        if (isBenignRuntimeLeaf(proto)) failUnsupported(proto, `Object.create prototype in ${label}`)
        checkStateValue(proto, label, false)
      }
      if (createArgs[1]) {
        collectDescriptorMap(createArgs[1], (_names, _dyn, vals) => {
          for (const v of vals) checkStateValue(v, label, false)
        }, true)
      }
      return
    }
    if (ts.isCallExpression(node)) {
      const inv = unwrapInvocation(node)
      const { callee, args, hasDynamicArgs } = inv
      if (isGlobalNamed(callee, 'String') && !hasDynamicArgs && args.length >= 1 && args[0]) {
        markAllowedIndirect(inv, node)
        checkStateValue(args[0], label, false)
        return
      }
    }
    failUnsupported(node, `${label} argument`)
  }

  function isBenignRefAssignExpr(expr) {
    const node = ts.skipOuterExpressions(expr)
    if (isNullishLiteral(node) || isBenignRuntimeLeaf(node)) return true
    if (ts.isPrefixUnaryExpression(node)) {
      if (node.operator === ts.SyntaxKind.PlusPlusToken || node.operator === ts.SyntaxKind.MinusMinusToken) {
        return false
      }
      return isBenignRefAssignExpr(node.operand)
    }
    if (ts.isBinaryExpression(node)) {
      if (isAssignmentOp(node.operatorToken.kind)) return false
      return isBenignRefAssignExpr(node.left) && isBenignRefAssignExpr(node.right)
    }
    if (ts.isCallExpression(node)) {
      const callee = unwrapExpression(node.expression)
      if (ts.isIdentifier(callee) && callee.text === 'Boolean' && !isLexicallyBound(callee, callee.text)) {
        return (node.arguments ?? []).every((a) => isBenignRefAssignExpr(a))
      }
      if (ts.isIdentifier(callee) && (callee.text === 'setTimeout' || callee.text === 'setInterval')) {
        if ((node.arguments ?? []).some((a) => ts.isSpreadElement(a))) return false
        const first = node.arguments?.[0]
        return Boolean(
          first &&
            (isFunctionExpr(first) ||
              (ts.isIdentifier(unwrapExpression(first)) &&
                isSafeTimerCallbackName(unwrapExpression(first)))),
        )
      }
      if (ts.isPropertyAccessExpression(callee) && callee.name.text === 'contains') {
        return (node.arguments ?? []).every((a) => isBenignRefAssignExpr(a))
      }
    }
    return false
  }

  function checkContextValue(argExpr, label) {
    const node = ts.skipOuterExpressions(argExpr)
    if (!node || isNullishLiteral(node)) return
    if (isFunctionExpr(node)) {
      checkFnFactoryLocals(node, label)
      for (const ret of functionReturnExpressions(node)) {
        checkStateValue(ret, label, false)
      }
      return
    }
    if (ts.isIdentifier(node) && localCallableNames.has(node.text)) {
      if (relFile === 'ConsoleShell.tsx' && node.text === 'askSeam') return
      for (const def of componentDefs.get(node.text) ?? []) {
        const u = unwrapExpression(def)
        const cbCall = isReactHookCall(u, 'useCallback')
        if (cbCall && cbCall.arguments?.[0] && isFunctionExpr(cbCall.arguments[0])) {
          checkFnFactoryLocals(cbCall.arguments[0], label)
          for (const ret of functionReturnExpressions(cbCall.arguments[0])) {
            checkStateValue(ret, label, false)
          }
          continue
        }
        if (ts.isFunctionDeclaration(u) || isFunctionExpr(u)) {
          checkFnFactoryLocals(u, label)
        }
        const rets = ts.isFunctionDeclaration(u) ? returnExpressions(u.body) : functionReturnExpressions(u)
        for (const ret of rets) checkStateValue(ret, label, false)
      }
      return
    }
    checkStateValue(node, label, false)
  }

  function checkFnFactoryLocals(fnExpr, label) {
    if (relFile === 'session.ts') return
    const fn = unwrapExpression(fnExpr)
    if (!fn.body || !ts.isBlock(fn.body)) return
    function scanLocals(n) {
      if (ts.isFunctionLike(n) || ts.isClassLike(n)) {
        failUnsupported(n, `nested function/class inside ${label} block body`)
      }
      if (ts.isForOfStatement(n) || ts.isForInStatement(n)) {
        failUnsupported(n, `for-of/for-in loop inside ${label} block body`)
      }
      if (ts.isTryStatement(n) || ts.isThrowStatement(n)) {
        failUnsupported(n, `try/throw statement inside ${label} block body`)
      }
      if (ts.isCallExpression(n) && !isBenignSideExpr(n)) {
        failUnsupported(n, `non-allowlisted call inside ${label} block body`, calleeName(n.expression) || 'anonymous')
      }
      if (ts.isVariableDeclaration(n) && n.initializer) {
        checkStateValue(n.initializer, `${label} local binding`, false)
      } else if (ts.isBinaryExpression(n) && isAssignmentOp(n.operatorToken.kind)) {
        failUnsupported(n, `local mutation/assignment inside ${label} block body`)
      } else if (
        (ts.isPrefixUnaryExpression(n) || ts.isPostfixUnaryExpression(n)) &&
        (n.operator === ts.SyntaxKind.PlusPlusToken || n.operator === ts.SyntaxKind.MinusMinusToken)
      ) {
        failUnsupported(n, `local increment/decrement inside ${label} block body`)
      }
      ts.forEachChild(n, scanLocals)
    }
    ts.forEachChild(fn.body, scanLocals)
  }

  function checkUseMemoReturn(expr) {
    const node = ts.skipOuterExpressions(expr)
    if (!node || isNullishLiteral(node)) return
    if (relFile === 'session.ts' && ts.isObjectLiteralExpression(node)) {
      const allMethods = node.properties.every(
        (p) =>
          ts.isMethodDeclaration(p) ||
          (ts.isPropertyAssignment(p) && isFunctionExpr(p.initializer)) ||
          (ts.isShorthandPropertyAssignment(p) && localCallableNames.has(p.name.text)),
      )
      if (allMethods) return
    }
    checkStateValue(node, 'useMemo return value', false)
  }

  function inspectAssignedObject(expr, opts) {
    const node = ts.skipOuterExpressions(expr)
    if (!node || isNullishLiteral(node)) return
    const { checkMessage, checkDom, strict } = opts
    function recordField(names, dynamic, values) {
      for (const k of names) {
        if (
          k === 'location' ||
          k === 'open' ||
          k === 'customElements' ||
          k === 'toString' ||
          k === 'valueOf' ||
          ANNEX_B_OBJECT_METHODS.has(k) ||
          GLOBAL_OBJECT_NAMES.has(k) ||
          FORBIDDEN_BROWSER_DIALOGS.has(k) ||
          FORBIDDEN_TIMER_FUNCS.has(k) ||
          FORBIDDEN_DOM_WINDOW_PROPS.has(k) ||
          FORBIDDEN_GLOBAL_MEMBERS.has(k)
        ) {
          failUnsupported(node, 'Object.assign forbidden property', k)
        }
        if (checkDom && DOM_HTML_PROPS.has(k)) {
          failUnsupported(node, `Object.assign DOM ${k} mutation`)
        } else if (checkDom && DOM_TEXT_PROPS.has(k) && k !== 'message') {
          failUnsupported(node, `Object.assign DOM ${k} mutation`)
        } else if (checkDom && DOM_URL_PROPS.has(k)) {
          failUnsupported(node, `Object.assign DOM ${k} mutation`)
        } else if (checkDom && k.toLowerCase() === 'srcdoc') {
          failUnsupported(node, 'Object.assign DOM srcdoc mutation')
        } else if (checkMessage && k === 'message') {
          for (const v of values) checkProseArg(v, 'Object.assign Error.message', false)
        }
      }
      if (dynamic && strict) {
        failUnsupported(node, 'Object.assign dynamic computed property')
      }
    }
    if (ts.isObjectLiteralExpression(node)) {
      for (const prop of node.properties) {
        if (ts.isSpreadAssignment(prop)) {
          inspectAssignedObject(prop.expression, opts)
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
          if (strict) failUnsupported(prop, 'Object.assign property')
          continue
        }
        const { names, dynamic } = propertyNames(prop.name)
        if (names.includes('__proto__')) {
          for (const pv of values) {
            if (!pv || isNullishLiteral(pv)) continue
            if (strict && isBenignRuntimeLeaf(pv)) failUnsupported(pv, '__proto__ in Object.assign')
            inspectAssignedObject(pv, opts)
          }
          continue
        }
        recordField(names, dynamic, values)
      }
      return
    }
    const nestedAssign = isObjectAssignCall(node)
    if (nestedAssign) {
      checkedObjectHelperNodes.add(node)
      for (const arg of nestedAssign) if (arg) inspectAssignedObject(arg, opts)
      return
    }
    const fromEntriesArgs = objectStaticCall(node, 'fromEntries')
    if (fromEntriesArgs && fromEntriesArgs[0]) {
      checkedObjectHelperNodes.add(node)
      const entries = extractFromEntriesList(fromEntriesArgs[0], strict)
      if (entries) {
        for (const entry of entries) {
          const entryNode = entry ? unwrapExpression(entry) : undefined
          if (entryNode && ts.isArrayLiteralExpression(entryNode)) {
            const pairExp = expandArrayElements(entryNode.elements, [])
            if (pairExp.hasDynamic && strict) failUnsupported(entryNode, 'dynamic spread in Object.fromEntries pair')
            if (pairExp.elements[0] && pairExp.elements[1]) {
              const { names, dynamic } = keyExprNames(pairExp.elements[0])
              recordField(names, dynamic, [pairExp.elements[1]])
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
      checkedObjectHelperNodes.add(node)
      if (defineArgs[0]) inspectAssignedObject(defineArgs[0], opts)
      if (defineArgs[1] && defineArgs[2]) {
        const { names, dynamic } = keyExprNames(defineArgs[1])
        recordField(names, dynamic, descriptorValues(defineArgs[2], strict))
      }
      return
    }
    const definePropsArgs = objectStaticCall(node, 'defineProperties')
    if (definePropsArgs && definePropsArgs.length >= 1) {
      checkedObjectHelperNodes.add(node)
      if (definePropsArgs[0]) inspectAssignedObject(definePropsArgs[0], opts)
      if (definePropsArgs[1]) collectDescriptorMap(definePropsArgs[1], recordField, strict)
      return
    }
    const createArgs = objectStaticCall(node, 'create')
    if (createArgs) {
      checkedObjectHelperNodes.add(node)
      if (createArgs[0] && !isNullishLiteral(createArgs[0])) {
        const proto = ts.skipOuterExpressions(createArgs[0])
        if (strict && isBenignRuntimeLeaf(proto)) failUnsupported(proto, 'Object.create prototype in Object.assign')
        inspectAssignedObject(proto, opts)
      }
      if (createArgs[1]) collectDescriptorMap(createArgs[1], recordField, strict)
      return
    }
    if (ts.isConditionalExpression(node)) {
      inspectAssignedObject(node.whenTrue, opts)
      inspectAssignedObject(node.whenFalse, opts)
      return
    }
    if (ts.isBinaryExpression(node)) {
      const op = node.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken || op === ts.SyntaxKind.CommaToken) {
        inspectAssignedObject(node.right, opts)
        return
      }
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        inspectAssignedObject(node.left, opts)
        inspectAssignedObject(node.right, opts)
        return
      }
    }
    if (strict) failUnsupported(node, 'Object.assign source')
  }

  function isErrorConstruction(expr) {
    const node = unwrapExpression(expr)
    if (!(ts.isNewExpression(node) || ts.isCallExpression(node))) return false
    const { callee } = unwrapInvocation(node)
    const branches = expandCalleeBranches(callee)
    return branches.some((b) => {
      if (ts.isClassExpression(b) && isClassExtendingError(b)) return true
      const n = calleeName(b)
      return n !== undefined && errorClasses.has(n)
    })
  }

  function isInsideErrorSubclass(node) {
    let cur = node.parent
    while (cur) {
      if (ts.isClassDeclaration(cur) || ts.isClassExpression(cur)) {
        return (cur.name && errorClasses.has(cur.name.text)) || isClassExtendingError(cur)
      }
      cur = cur.parent
    }
    return false
  }

  function moduleReExportsReact(targetRelFile, seen = new Set()) {
    if (seen.has(targetRelFile)) return false
    seen.add(targetRelFile)
    const mod = parsedModules.get(targetRelFile)
    if (!mod) return false
    for (const reExp of mod.reExports) {
      if (REACT_MODULES.has(reExp.mod)) return true
      const next = resolveParsedModule(targetRelFile, reExp.mod)
      if (next && moduleReExportsReact(next.relFile, seen)) return true
    }
    return false
  }

  function bindingNameContains(nameNode, targetName) {
    if (!nameNode) return false
    if (ts.isIdentifier(nameNode)) return nameNode.text === targetName
    if (ts.isObjectBindingPattern(nameNode) || ts.isArrayBindingPattern(nameNode)) {
      for (const el of nameNode.elements) {
        if (ts.isBindingElement(el) && bindingNameContains(el.name, targetName)) return true
      }
    }
    return false
  }

  function blockHasHoistedVarBinding(root, targetName) {
    let found = false
    function walk(n) {
      if (found || !n) return
      if (n !== root && (ts.isFunctionLike(n) || ts.isClassLike(n))) return
      if (ts.isVariableDeclarationList(n) && (n.flags & ts.NodeFlags.BlockScoped) === 0) {
        for (const decl of n.declarations) {
          if (bindingNameContains(decl.name, targetName)) {
            found = true
            return
          }
        }
      }
      ts.forEachChild(n, walk)
    }
    walk(root)
    return found
  }

  function statementsBindValueName(statements, targetName) {
    if (!statements) return false
    for (const stmt of statements) {
      if (ts.isFunctionDeclaration(stmt) && stmt.name && stmt.name.text === targetName) return true
      if (ts.isClassDeclaration(stmt) && stmt.name && stmt.name.text === targetName) return true
      if (ts.isEnumDeclaration(stmt) && stmt.name && stmt.name.text === targetName) return true
      if (ts.isVariableStatement(stmt)) {
        for (const decl of stmt.declarationList.declarations) {
          if (bindingNameContains(decl.name, targetName)) return true
        }
      } else if (ts.isImportDeclaration(stmt) && stmt.importClause && !stmt.importClause.isTypeOnly) {
        if (stmt.importClause.name && stmt.importClause.name.text === targetName) return true
        const nb = stmt.importClause.namedBindings
        if (nb && ts.isNamespaceImport(nb) && nb.name.text === targetName) return true
        if (nb && ts.isNamedImports(nb)) {
          for (const el of nb.elements) {
            if (!el.isTypeOnly && el.name.text === targetName) return true
          }
        }
      }
    }
    return false
  }

  function isLexicallyBound(idNode, targetName) {
    let prev = idNode
    let cur = idNode.parent
    while (cur) {
      if (ts.isFunctionLike(cur)) {
        if (prev === cur.body) {
          for (const p of cur.parameters ?? []) {
            if (bindingNameContains(p.name, targetName)) return true
          }
          if (ts.isFunctionExpression(cur) && cur.name && cur.name.text === targetName) return true
          if (cur.body && blockHasHoistedVarBinding(cur.body, targetName)) return true
        } else if (cur.parameters) {
          const paramIdx = cur.parameters.indexOf(prev)
          if (paramIdx !== -1) {
            for (let i = 0; i < paramIdx; i++) {
              if (bindingNameContains(cur.parameters[i].name, targetName)) return true
            }
            if (ts.isFunctionExpression(cur) && cur.name && cur.name.text === targetName) return true
          }
        }
      } else if (ts.isClassExpression(cur)) {
        if (cur.name && cur.name.text === targetName && cur.members && cur.members.includes(prev)) {
          return true
        }
      } else if (ts.isCatchClause(cur)) {
        if (
          prev === cur.block &&
          cur.variableDeclaration &&
          bindingNameContains(cur.variableDeclaration.name, targetName)
        ) {
          return true
        }
      } else if (ts.isForStatement(cur)) {
        if (prev !== cur.initializer && cur.initializer && ts.isVariableDeclarationList(cur.initializer)) {
          for (const decl of cur.initializer.declarations) {
            if (bindingNameContains(decl.name, targetName)) return true
          }
        }
      } else if (ts.isForInStatement(cur) || ts.isForOfStatement(cur)) {
        if (prev === cur.statement && cur.initializer && ts.isVariableDeclarationList(cur.initializer)) {
          for (const decl of cur.initializer.declarations) {
            if (bindingNameContains(decl.name, targetName)) return true
          }
        }
      } else if (
        ts.isBlock(cur) ||
        ts.isCaseClause(cur) ||
        ts.isDefaultClause(cur) ||
        ts.isModuleBlock(cur) ||
        ts.isSourceFile(cur)
      ) {
        if (!ts.isCaseClause(cur) || prev !== cur.expression) {
          if (statementsBindValueName(cur.statements, targetName)) return true
          if (ts.isSourceFile(cur) && blockHasHoistedVarBinding(cur, targetName)) return true
        }
      }
      prev = cur
      cur = cur.parent
    }
    return false
  }

  function isNonValueIdentifierPosition(node) {
    const parent = node.parent
    if (
      (ts.isJsxAttribute(parent) && parent.name === node) ||
      (ts.isPropertyDeclaration(parent) && parent.name === node) ||
      (ts.isPropertySignature(parent) && parent.name === node) ||
      (ts.isMethodSignature(parent) && parent.name === node) ||
      (ts.isEnumMember(parent) && parent.name === node) ||
      (ts.isFunctionExpression(parent) && parent.name === node) ||
      (ts.isClassExpression(parent) && parent.name === node) ||
      (ts.isLabeledStatement(parent) && parent.label === node) ||
      (ts.isBreakOrContinueStatement(parent) && parent.label === node) ||
      (ts.isTypeParameterDeclaration(parent) && parent.name === node) ||
      (ts.isTypeAliasDeclaration(parent) && parent.name === node) ||
      (ts.isInterfaceDeclaration(parent) && parent.name === node)
    ) {
      return true
    }
    let prev = node
    let cur = parent
    while (cur) {
      if (ts.isExpressionWithTypeArguments(cur)) {
        const hc = cur.parent
        const isRuntimeClassExtends =
          prev === cur.expression &&
          hc &&
          ts.isHeritageClause(hc) &&
          hc.token === ts.SyntaxKind.ExtendsKeyword &&
          hc.parent &&
          ts.isClassLike(hc.parent)
        if (!isRuntimeClassExtends) {
          return true
        }
      } else if (ts.isTypeNode(cur) || ts.isInterfaceDeclaration(cur) || ts.isTypeAliasDeclaration(cur)) {
        return true
      }
      prev = cur
      cur = cur.parent
    }
    return false
  }

  function isAllowedConsoleShellSetterProp(node) {
    if (relFile !== 'ConsoleShell.tsx' || node.text !== 'setPosture') return false
    const p = node.parent
    return ts.isPropertyAssignment(p) && p.initializer === node && ts.isIdentifier(p.name) && p.name.text === 'onMoved'
  }

  function isAllowedDynamicElementAccess(node, obj) {
    const p = node.parent
    if (!p) return false
    if (ts.isTypeOfExpression(p) && p.expression === node) {
      return true
    }
    if (
      ts.isBinaryExpression(p) &&
      (p.operatorToken.kind === ts.SyntaxKind.EqualsEqualsEqualsToken ||
        p.operatorToken.kind === ts.SyntaxKind.ExclamationEqualsEqualsToken)
    ) {
      const other = p.left === node ? p.right : p.left
      if (isPrimitiveLiteralExpr(other)) return true
    }
    if (ts.isIdentifier(obj) && isLexicallyBound(obj, obj.text) && isImmutableStaticPrimitiveMap(obj.text)) {
      if (ts.isConditionalExpression(p) && p.whenTrue === node && relFile === 'lexicon.ts') {
        const cond = unwrapExpression(p.condition)
        const hasOwnArgs = objectStaticCall(cond, 'hasOwn')
        if (hasOwnArgs && hasOwnArgs.length >= 2) {
          const a0 = unwrapExpression(hasOwnArgs[0])
          const a1 = unwrapExpression(hasOwnArgs[1])
          const idx = unwrapExpression(node.argumentExpression)
          if (
            ts.isIdentifier(a0) &&
            a0.text === obj.text &&
            ts.isIdentifier(a1) &&
            ts.isIdentifier(idx) &&
            a1.text === idx.text &&
            !localCallableContainers.has(idx.text) &&
            !localCallableNames.has(idx.text)
          ) {
            return true
          }
        }
      }
      if (
        ts.isBinaryExpression(p) &&
        p.left === node &&
        (p.operatorToken.kind === ts.SyntaxKind.BarBarToken ||
          p.operatorToken.kind === ts.SyntaxKind.QuestionQuestionToken)
      ) {
        const gp = p.parent
        if (gp && ts.isJsxExpression(gp)) return true
        if (gp && ts.isCallExpression(gp)) {
          if (elementCall(gp) && gp.arguments.indexOf(p) >= 2) return true
          if (gp.arguments?.[0] === p) {
            const callee = unwrapExpression(gp.expression)
            const fallback = unwrapExpression(p.right)
            const isStringFallback =
              ts.isStringLiteralLike(fallback) ||
              ts.isNoSubstitutionTemplateLiteral(fallback) ||
              ts.isTemplateExpression(fallback)
            if (
              ts.isIdentifier(callee) &&
              SETTER_NAMES.has(callee.text) &&
              useStateSetters.has(callee.text) &&
              !nonUseStateSetterDecls.has(callee.text) &&
              !useReducerSetters.has(callee.text) &&
              isStringFallback
            ) {
              return true
            }
          }
        }
      }
    }
    return false
  }

  function isClassListRemoveAccess(memberNode) {
    if (memberName(memberNode) !== 'remove') return false
    const recv = unwrapExpression(memberNode.expression)
    return (
      (ts.isPropertyAccessExpression(recv) || ts.isElementAccessExpression(recv)) &&
      memberName(recv) === 'classList'
    )
  }

  function isJsxElementPropsObj(objLit) {
    if (!objLit || !ts.isObjectLiteralExpression(objLit)) return false
    const p = objLit.parent
    if (!p) return false
    if (ts.isCallExpression(p) && factoryKindOfExpr(p.expression) && p.arguments[1] === objLit) {
      return true
    }
    if (ts.isCallExpression(p) && isObjectAssignCall(p)) {
      const gp = p.parent
      if (gp && ts.isCallExpression(gp) && factoryKindOfExpr(gp.expression) && gp.arguments[1] === p) {
        return true
      }
    }
    return false
  }

  function isSafeBooleanOpenRead(exprNode, allowVarInit = true) {
    let cur = exprNode
    while (
      cur.parent &&
      (ts.isParenthesizedExpression(cur.parent) ||
        ts.isAsExpression(cur.parent) ||
        ts.isTypeAssertionExpression(cur.parent) ||
        ts.isNonNullExpression(cur.parent) ||
        ts.isSatisfiesExpression(cur.parent))
    ) {
      cur = cur.parent
    }
    const p = cur.parent
    if (!p) return false
    if (allowVarInit && ts.isVariableDeclaration(p) && p.initializer === cur && ts.isIdentifier(p.name)) return true
    if (ts.isConditionalExpression(p) && p.condition === cur) return true
    if (ts.isConditionalExpression(p) && (p.whenTrue === cur || p.whenFalse === cur)) {
      return isSafeBooleanOpenRead(p, false)
    }
    if (ts.isIfStatement(p) && p.expression === cur) return true
    if (ts.isWhileStatement(p) && p.expression === cur) return true
    if (ts.isDoStatement(p) && p.expression === cur) return true
    if (ts.isForStatement(p) && p.condition === cur) return true
    if (ts.isPrefixUnaryExpression(p) && p.operator === ts.SyntaxKind.ExclamationToken) return true
    if (ts.isTypeOfExpression(p) && p.expression === cur) return true
    if (ts.isTemplateSpan(p) && p.expression === cur) return true
    if (ts.isCallExpression(p) && factoryKindOfExpr(p.expression) && p.arguments.indexOf(cur) >= 2) return true
    if (ts.isPropertyAssignment(p) && p.initializer === cur && isJsxElementPropsObj(p.parent)) {
      const propKey =
        ts.isIdentifier(p.name) || ts.isStringLiteralLike(p.name) ? p.name.text : undefined
      const isCallbackProp =
        !propKey ||
        propKey === 'ref' ||
        /^on[A-Z]/.test(propKey) ||
        propKey.toLowerCase() === 'action' ||
        propKey.toLowerCase() === 'formaction'
      if (!isCallbackProp) return true
    }
    if (ts.isPropertyAccessExpression(p) && p.expression === cur && memberName(p) === 'length') return true
    if (ts.isBinaryExpression(p)) {
      const op = p.operatorToken.kind
      if (
        op === ts.SyntaxKind.EqualsEqualsEqualsToken ||
        op === ts.SyntaxKind.ExclamationEqualsEqualsToken ||
        op === ts.SyntaxKind.EqualsEqualsToken ||
        op === ts.SyntaxKind.ExclamationEqualsToken ||
        op === ts.SyntaxKind.PlusToken ||
        op === ts.SyntaxKind.MinusToken ||
        op === ts.SyntaxKind.LessThanToken ||
        op === ts.SyntaxKind.LessThanEqualsToken ||
        op === ts.SyntaxKind.GreaterThanToken ||
        op === ts.SyntaxKind.GreaterThanEqualsToken
      ) {
        return true
      }
      if (op === ts.SyntaxKind.AmpersandAmpersandToken && p.left === cur) return true
      if (
        op === ts.SyntaxKind.BarBarToken ||
        op === ts.SyntaxKind.AmpersandAmpersandToken ||
        op === ts.SyntaxKind.QuestionQuestionToken
      ) {
        return isSafeBooleanOpenRead(p, false)
      }
    }
    return false
  }

  function verifyNoEscapedFactories(node) {
    if (ts.isImportDeclaration(node)) return
    if (ts.isExportDeclaration(node)) {
      if (node.moduleSpecifier && ts.isStringLiteralLike(node.moduleSpecifier)) {
        const mod = node.moduleSpecifier.text
        if (REACT_MODULES.has(mod)) {
          failUnsupported(node, 'React module re-export', mod)
        }
        const target = resolveParsedModule(relFile, mod)
        if (target && moduleReExportsReact(target.relFile)) {
          failUnsupported(node, 'transitive React module re-export', mod)
        }
      } else if (node.exportClause && ts.isNamedExports(node.exportClause)) {
        for (const spec of node.exportClause.elements) {
          const local = (spec.propertyName ?? spec.name).text
          if (
            FACTORY_KINDS.has(local) ||
            factoryAliases.has(local) ||
            boundFactoryAliases.has(local) ||
            reactNamespaces.has(local) ||
            reactHookAliases.has(local) ||
            ALLOWED_REACT_HOOKS.has(local) ||
            local === 'createContext' ||
            allStateSetters.has(local) ||
            stateTupleVars.has(local)
          ) {
            failUnsupported(spec, 're-exported React factory, hook, or state setter', local)
          }
        }
      }
      return
    }
    if (ts.isIdentifier(node)) {
      const parent = node.parent
      const isNonRefName =
        (ts.isPropertyAccessExpression(parent) && parent.name === node) ||
        (ts.isPropertyAssignment(parent) && parent.name === node) ||
        (ts.isMethodDeclaration(parent) && parent.name === node) ||
        (ts.isGetAccessorDeclaration(parent) && parent.name === node) ||
        (ts.isSetAccessorDeclaration(parent) && parent.name === node) ||
        (ts.isBindingElement(parent) && (parent.propertyName === node || parent.name === node)) ||
        (ts.isVariableDeclaration(parent) && parent.name === node) ||
        (ts.isFunctionDeclaration(parent) && parent.name === node) ||
        (ts.isClassDeclaration(parent) && parent.name === node) ||
        (ts.isParameter(parent) && parent.name === node) ||
        ts.isTypeReferenceNode(parent)
      if (!isNonRefName) {
        if (
          !allowedFactoryNodes.has(node) &&
          (FACTORY_KINDS.has(node.text) || factoryAliases.has(node.text) || boundFactoryAliases.has(node.text))
        ) {
          failUnsupported(node, 'escaped React factory reference', node.text)
        }
        if (reactNamespaces.has(node.text)) {
          const isDirectMember =
            (ts.isPropertyAccessExpression(parent) || ts.isElementAccessExpression(parent)) &&
            parent.expression === node &&
            memberName(parent) !== undefined
          if (!isDirectMember && !allowedFactoryNodes.has(node)) {
            failUnsupported(node, 'escaped React namespace reference', node.text)
          }
        }
        if (
          (reactHookAliases.has(node.text) || ALLOWED_REACT_HOOKS.has(node.text) || node.text === 'createContext') &&
          !allowedHookNodes.has(node)
        ) {
          const isDirectCall = ts.isCallExpression(parent) && parent.expression === node
          if (!isDirectCall) {
            failUnsupported(node, 'escaped React hook reference', node.text)
          }
        }
        if (
          (allStateSetters.has(node.text) || SETTER_NAMES.has(node.text) || node.text === 'setRead') &&
          !allowedSetterNodes.has(node)
        ) {
          const isDirectCall = ts.isCallExpression(parent) && parent.expression === node
          if (!isDirectCall && !isAllowedConsoleShellSetterProp(node)) {
            failUnsupported(node, 'escaped state setter reference', node.text)
          }
        }
        if (contextBindings.has(node.text) && !allowedContextNodes.has(node)) {
          const isUseContextArg =
            ts.isCallExpression(parent) &&
            parent.arguments?.[0] === node &&
            canonicalReactHook(parent.expression) === 'useContext'
          if (!isUseContextArg) {
            failUnsupported(node, 'escaped React Context reference', node.text)
          }
        }
        if (stateTupleVars.has(node.text) && !allowedSetterNodes.has(node)) {
          const isZeroRead =
            ts.isElementAccessExpression(parent) &&
            parent.expression === node &&
            memberName(parent) === '0'
          if (!isZeroRead) {
            failUnsupported(node, 'escaped state tuple reference', node.text)
          }
        }
        if (GLOBAL_OBJECT_NAMES.has(node.text)) {
          const isMemberBase =
            (ts.isPropertyAccessExpression(parent) || ts.isElementAccessExpression(parent)) &&
            parent.expression === node
          const memberProp = isMemberBase ? memberName(parent) : undefined
          const allowedGlobalMember =
            memberProp !== undefined &&
            !FORBIDDEN_GLOBAL_MEMBERS.has(memberProp) &&
            (ERROR_NAMES.has(memberProp) || (node.text === 'window' && ALLOWED_WINDOW_PROPS.has(memberProp)))
          if (!allowedGlobalMember) {
            failUnsupported(
              isMemberBase ? parent : node,
              'non-allowlisted global object reference',
              memberProp ? `${node.text}.${memberProp}` : node.text,
            )
          }
        }
        if (
          (FORBIDDEN_BROWSER_DIALOGS.has(node.text) || node.text === 'open') &&
          !isNonValueIdentifierPosition(node) &&
          !isLexicallyBound(node, node.text)
        ) {
          failUnsupported(node, 'unshadowed browser dialog reference', node.text)
        }
        if (
          openPropAliases.has(node.text) &&
          !isNonValueIdentifierPosition(node) &&
          !isSafeBooleanOpenRead(node)
        ) {
          failUnsupported(node, 'escaped .open member alias reference', node.text)
        }
        if (
          FORBIDDEN_TIMER_FUNCS.has(node.text) &&
          !isNonValueIdentifierPosition(node) &&
          !isLexicallyBound(node, node.text)
        ) {
          const isDirectCall = ts.isCallExpression(parent) && parent.expression === node
          if (!isDirectCall) {
            failUnsupported(node, 'escaped timer function reference', node.text)
          }
        }
        if (
          node.text === 'location' &&
          !isNonValueIdentifierPosition(node) &&
          !isLexicallyBound(node, node.text)
        ) {
          failUnsupported(node, 'unshadowed location reference', node.text)
        }
        if (
          node.text === 'customElements' &&
          !isNonValueIdentifierPosition(node) &&
          !isLexicallyBound(node, node.text)
        ) {
          failUnsupported(node, 'unshadowed customElements reference', node.text)
        }
        if (node.text === 'Object') {
          const isDirectMember =
            (ts.isPropertyAccessExpression(parent) || ts.isElementAccessExpression(parent)) &&
            parent.expression === node &&
            memberName(parent) !== undefined
          if (!isDirectMember) {
            failUnsupported(node, 'aliased or dynamic Object reference', node.text)
          }
        }
        if (FORBIDDEN_DECODE_CALLS.has(node.text)) {
          failUnsupported(node, 'dynamic string decoding reference', node.text)
        }
        if (node.text === 'Reflect' && !allowedReflectNodes.has(node)) {
          failUnsupported(node, 'Reflect metaprogramming')
        }
        if (
          node.text === 'Proxy' ||
          node.text === 'eval' ||
          (node.text === 'Function' && !allowedProtoNodes.has(node)) ||
          node.text === 'AsyncFunction' ||
          node.text === 'GeneratorFunction' ||
          node.text === 'require'
        ) {
          failUnsupported(node, 'dynamic code or module evaluation', node.text)
        }
      }
    } else if (ts.isPropertyAccessExpression(node) || ts.isElementAccessExpression(node)) {
      const obj = unwrapExpression(node.expression)
      const prop = memberName(node)
      if (prop === 'constructor' || prop === '__proto__') {
        failUnsupported(node, `${prop} property access`)
      }
      if (prop === 'prototype' && !allowedProtoNodes.has(node)) {
        failUnsupported(node, 'prototype property access')
      }
      if (prop && FORBIDDEN_DOM_WINDOW_PROPS.has(prop)) {
        failUnsupported(node, 'DOM window/document escape property access', prop)
      }
      if (prop === 'customElements' || prop === 'toPrimitive') {
        failUnsupported(node, 'forbidden member access', prop)
      }
      if (prop && FORBIDDEN_BROWSER_DIALOGS.has(prop)) {
        failUnsupported(node, 'browser dialog member access', prop)
      }
      if (prop && FORBIDDEN_TIMER_FUNCS.has(prop)) {
        const isDirectCall = ts.isCallExpression(node.parent) && node.parent.expression === node
        if (!isDirectCall) {
          failUnsupported(node, 'escaped timer member reference', prop)
        }
      }
      if (prop && (FORBIDDEN_GLOBAL_MEMBERS.has(prop) || prop === 'Object')) {
        failUnsupported(node, 'forbidden global or Object member access', prop)
      }
      if (prop && FORBIDDEN_DECODE_CALLS.has(prop)) {
        failUnsupported(node, 'dynamic string decoding member access', prop)
      }
      if (prop && FORBIDDEN_OBJECT_META_DESTRUCTURE.has(prop)) {
        const isAuditedObjectProp = isGlobalNamed(obj, 'Object') && allowedObjectHelperMemberNodes.has(node)
        if (!isAuditedObjectProp) {
          failUnsupported(node, 'forbidden Object metaprogramming/introspection member access', prop)
        }
      }
      if (prop && DOM_FORBIDDEN_METHODS.has(prop)) {
        const isReactCreateEl = prop === 'createElement' && ts.isIdentifier(obj) && reactNamespaces.has(obj.text)
        const isClassListRemove =
          prop === 'remove' &&
          isClassListRemoveAccess(node) &&
          ts.isCallExpression(node.parent) &&
          node.parent.expression === node
        const isGlobalOrDocRecv =
          ts.isIdentifier(obj) && (GLOBAL_OBJECT_NAMES.has(obj.text) || obj.text === 'document')
        if (prop === 'open') {
          if (isGlobalOrDocRecv || !isSafeBooleanOpenRead(node, true)) {
            failUnsupported(node, 'escaped .open callable member access', prop)
          }
        } else if (
          !isReactCreateEl &&
          !isClassListRemove &&
          (isGlobalOrDocRecv || !isSafeBooleanOpenRead(node, false))
        ) {
          failUnsupported(node, 'DOM mutation/creation member access', prop)
        }
      }
      if (prop === 'setAttribute') {
        const isDirectCall = ts.isCallExpression(node.parent) && node.parent.expression === node
        if (!isDirectCall) {
          failUnsupported(node, 'escaped setAttribute member reference', prop)
        }
      }
      if (prop === 'location') {
        const p = node.parent
        let searchOuter = p
        while (
          searchOuter &&
          searchOuter.parent &&
          (ts.isParenthesizedExpression(searchOuter.parent) ||
            ts.isAsExpression(searchOuter.parent) ||
            ts.isTypeAssertionExpression(searchOuter.parent) ||
            ts.isNonNullExpression(searchOuter.parent) ||
            ts.isSatisfiesExpression(searchOuter.parent))
        ) {
          searchOuter = searchOuter.parent
        }
        const searchParent = searchOuter?.parent
        const isAssignedSearch = Boolean(
          searchParent &&
            ((ts.isBinaryExpression(searchParent) &&
              isAssignmentOp(searchParent.operatorToken.kind) &&
              searchParent.left === searchOuter) ||
              ((ts.isPrefixUnaryExpression(searchParent) || ts.isPostfixUnaryExpression(searchParent)) &&
                (searchParent.operator === ts.SyntaxKind.PlusPlusToken ||
                  searchParent.operator === ts.SyntaxKind.MinusMinusToken) &&
                searchParent.operand === searchOuter)),
        )
        const isWindowSearchRead =
          ts.isIdentifier(obj) &&
          obj.text === 'window' &&
          !isLexicallyBound(obj, 'window') &&
          (ts.isPropertyAccessExpression(p) || ts.isElementAccessExpression(p)) &&
          p.expression === node &&
          memberName(p) === 'search' &&
          !isAssignedSearch
        if (!isWindowSearchRead) {
          failUnsupported(
            node,
            ts.isIdentifier(obj) && obj.text === 'window'
              ? 'non-search window.location access'
              : 'location member access',
          )
        }
      }
      if (ts.isIdentifier(obj) && obj.text === 'Object') {
        if (!prop) {
          failUnsupported(node, 'dynamic Object member access')
        }
        if (GUARDED_OBJECT_METHODS.has(prop)) {
          const parent = node.parent
          const isDirectCall = ts.isCallExpression(parent) && parent.expression === node
          if (!isDirectCall) {
            failUnsupported(node, 'escaped Object helper reference', `Object.${prop}`)
          }
        } else if (!ALLOWED_OBJECT_METHODS.has(prop)) {
          failUnsupported(node, 'non-allowlisted Object static member', `Object.${prop}`)
        }
      }
      if (ts.isIdentifier(obj) && GLOBAL_OBJECT_NAMES.has(obj.text)) {
        if (!prop || FORBIDDEN_GLOBAL_MEMBERS.has(prop)) {
          failUnsupported(node, 'forbidden global member access', `${obj.text}.${prop || 'dynamic'}`)
        }
      }
      if (ts.isIdentifier(obj) && reactNamespaces.has(obj.text)) {
        if (!prop || !ALLOWED_REACT_IMPORTS.has(prop)) {
          failUnsupported(node, 'non-allowlisted React namespace member', prop || 'dynamic')
        }
        if (FACTORY_KINDS.has(prop) && !allowedFactoryNodes.has(node)) {
          failUnsupported(node, 'escaped React factory reference', `${obj.text}.${prop}`)
        }
        if ((ALLOWED_REACT_HOOKS.has(prop) || prop === 'createContext') && !allowedHookNodes.has(node)) {
          const parent = node.parent
          const isDirectCall = ts.isCallExpression(parent) && parent.expression === node
          if (!isDirectCall) {
            failUnsupported(node, 'escaped React hook reference', `${obj.text}.${prop}`)
          }
        }
      }
      if (ts.isElementAccessExpression(node) && prop === undefined) {
        if (!isAllowedDynamicElementAccess(node, obj)) {
          failUnsupported(node, 'dynamic computed property access')
        }
      }
    } else if (
      ts.isPropertyAssignment(node) ||
      ts.isShorthandPropertyAssignment(node) ||
      ts.isMethodDeclaration(node) ||
      ts.isGetAccessorDeclaration(node) ||
      ts.isSetAccessorDeclaration(node) ||
      ts.isPropertyDeclaration(node)
    ) {
      if (ts.isGetAccessorDeclaration(node)) {
        getAccessorDecls.push(node)
      }
      if (node.name) {
        const { names, dynamic } = propertyNames(node.name)
        const coercionName = names.find((n) => n === 'toString' || n === 'valueOf')
        if (coercionName) {
          failUnsupported(node, 'custom coercion property/method definition', coercionName)
        }
        const annexBName = names.find((n) => ANNEX_B_OBJECT_METHODS.has(n))
        if (annexBName) {
          failUnsupported(node, 'Annex B metaprogramming property/method definition', annexBName)
        }
        if (ts.isComputedPropertyName(node.name)) {
          const compExpr = unwrapExpression(node.name.expression)
          if (
            (ts.isPropertyAccessExpression(compExpr) || ts.isElementAccessExpression(compExpr)) &&
            memberName(compExpr) === 'toPrimitive'
          ) {
            failUnsupported(node, 'custom Symbol.toPrimitive property/method definition')
          }
        }
        if (dynamic) {
          const isMethodOrAccessor =
            ts.isMethodDeclaration(node) ||
            ts.isGetAccessorDeclaration(node) ||
            ts.isSetAccessorDeclaration(node)
          const hasCallableValue =
            (ts.isPropertyAssignment(node) || ts.isPropertyDeclaration(node)) &&
            Boolean(node.initializer) &&
            exprContainsCallable(node.initializer)
          if (isMethodOrAccessor || hasCallableValue) {
            verifyNoEscapedFactories(node.name)
            failUnsupported(node, 'dynamic computed property/method/accessor definition')
          }
        }
      }
    } else if (ts.isBinaryExpression(node) && isAssignmentOp(node.operatorToken.kind)) {
      const lhs = unwrapExpression(node.left)
      if (ts.isPropertyAccessExpression(lhs) || ts.isElementAccessExpression(lhs)) {
        const prop = memberName(lhs)
        if (prop && DOM_URL_PROPS.has(prop)) {
          verifyNoEscapedFactories(node.left)
          if (node.operatorToken.kind !== ts.SyntaxKind.EqualsToken) {
            failUnsupported(node, `compound or logical DOM ${prop} assignment`)
          }
          failUnsupported(node, `direct DOM ${prop} assignment`)
        }
      }
    } else if (
      ts.isBindingElement(node) &&
      node.propertyName &&
      ts.isComputedPropertyName(node.propertyName) &&
      staticString(node.propertyName.expression) === undefined
    ) {
      ts.forEachChild(node, verifyNoEscapedFactories)
      failUnsupported(node, 'dynamic computed property destructuring')
    } else if (node.kind === ts.SyntaxKind.ThisKeyword) {
      failUnsupported(node, 'this keyword expression')
    }
    ts.forEachChild(node, verifyNoEscapedFactories)
  }

  function isPermittedAssignmentParent(assignNode) {
    let cur = assignNode.parent
    while (cur && ts.isParenthesizedExpression(cur)) cur = cur.parent
    if (!cur) return false
    if (ts.isExpressionStatement(cur)) return true
    if (ts.isForStatement(cur) && (cur.initializer === assignNode || cur.incrementor === assignNode)) return true
    if (ts.isArrowFunction(cur) && ts.skipOuterExpressions(cur.body) === assignNode) return true
    return false
  }

  function lhsContainsCurrentProp(expr) {
    let cur = unwrapExpression(expr)
    while (ts.isPropertyAccessExpression(cur) || ts.isElementAccessExpression(cur)) {
      if (memberName(cur) === 'current') return true
      cur = unwrapExpression(cur.expression)
    }
    return ts.isIdentifier(cur) && refCurrentAliases.has(cur.text)
  }

  function collectParamNamesFromFn(fnNode) {
    const out = []
    function walkPat(pat) {
      if (!pat) return
      if (ts.isIdentifier(pat)) out.push(pat.text)
      else if (ts.isObjectBindingPattern(pat) || ts.isArrayBindingPattern(pat)) {
        for (const el of pat.elements) if (ts.isBindingElement(el)) walkPat(el.name)
      }
    }
    for (const p of fnNode.parameters ?? []) walkPat(p.name)
    return out
  }

  function isAllowedStateHookOwnerReturn(expr) {
    const r = ts.skipOuterExpressions(expr)
    if (!r || isNullishLiteral(r) || r.kind === ts.SyntaxKind.FalseKeyword) return true
    if (elementCall(r)) return true
    if (ts.isStringLiteralLike(r) || ts.isNoSubstitutionTemplateLiteral(r)) return true
    if (ts.isConditionalExpression(r)) {
      return isAllowedStateHookOwnerReturn(r.whenTrue) && isAllowedStateHookOwnerReturn(r.whenFalse)
    }
    if (ts.isBinaryExpression(r)) {
      const op = r.operatorToken.kind
      if (op === ts.SyntaxKind.AmpersandAmpersandToken) {
        return isAllowedStateHookOwnerReturn(r.right)
      }
      if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
        return isAllowedStateHookOwnerReturn(r.left) && isAllowedStateHookOwnerReturn(r.right)
      }
    }
    return false
  }

  function validateStateHookOwner(hookCallNode, hookName) {
    let cur = hookCallNode.parent
    while (cur && !ts.isFunctionLike(cur)) cur = cur.parent
    if (!cur) failUnsupported(hookCallNode, `${hookName} outside function`)
    let fnName
    if (cur.name && ts.isIdentifier(cur.name)) {
      fnName = cur.name.text
    } else if (cur.parent && ts.isVariableDeclaration(cur.parent) && ts.isIdentifier(cur.parent.name)) {
      fnName = cur.parent.name.text
    }
    if (fnName && ts.isFunctionDeclaration(cur) && cur.parent === source && isAllowedConsoleHook(fnName)) return
    if (fnName && !/^[A-Z]/.test(fnName)) {
      failUnsupported(hookCallNode, `${hookName} inside non-component helper`, fnName)
    }
    const rets = ts.isFunctionDeclaration(cur)
      ? returnExpressions(cur.body)
      : functionReturnExpressions(cur)
    for (const ret of rets) {
      if (!isAllowedStateHookOwnerReturn(ret)) {
        failUnsupported(ret, `stateful function returning non-JSX value (${fnName || 'anonymous'})`)
      }
    }
  }

  function visit(node, paramScope = new Set()) {
    if (handledNodes.has(node)) return
    if (ts.isWithStatement(node)) {
      failUnsupported(node, 'with statement')
    }
    if ((ts.isForOfStatement(node) || ts.isForInStatement(node)) && !ts.isVariableDeclarationList(node.initializer)) {
      failUnsupported(node, 'non-declaration for-of/for-in assignment target')
    }
    if (ts.isClassStaticBlockDeclaration(node)) {
      failUnsupported(node, 'class static initialization block')
    }
    if ((ts.isParameter(node) || ts.isBindingElement(node)) && node.initializer) {
      if (!isSimpleDefaultInitializer(node.initializer)) {
        failUnsupported(node.initializer, 'parameter or binding default initializer')
      }
    }
    if (ts.isClassDeclaration(node) || ts.isClassExpression(node)) {
      const isErrCls = (node.name && errorClasses.has(node.name.text)) || isClassExtendingError(node)
      if (isErrCls) {
        for (const member of node.members ?? []) {
          if (ts.isClassStaticBlockDeclaration(member)) {
            failUnsupported(member, 'Error subclass static block')
          }
          if (!member.name) continue
          const { names, dynamic } = propertyNames(member.name)
          if (dynamic) failUnsupported(member, 'dynamic Error subclass member name')
          if (!names.includes('message')) continue
          if (ts.isPropertyDeclaration(member) && member.initializer) {
            checkProseArg(member.initializer, 'Error subclass message field', false)
          } else if (ts.isGetAccessorDeclaration(member)) {
            for (const ret of getterExpressions(member)) {
              checkProseArg(ret, 'Error subclass message getter', false)
            }
          }
        }
      }
    }
    const call = elementCall(node)
    if (call) {
      handledNodes.add(node)
      recordBranches(collectElement(node, call))
      return
    }
    if (ts.isBinaryExpression(node) && isAssignmentOp(node.operatorToken.kind)) {
      if (!isPermittedAssignmentParent(node)) {
        failUnsupported(node, 'side-effecting assignment inside expression')
      }
      const lhs = unwrapExpression(node.left)
      if (
        !(ts.isIdentifier(lhs) || ts.isPropertyAccessExpression(lhs) || ts.isElementAccessExpression(lhs))
      ) {
        failUnsupported(node, 'destructuring or non-simple assignment target')
      }
      let handledDomAssign = false
      if (ts.isIdentifier(lhs) && paramScope.has(lhs.text)) {
        failUnsupported(node, 'parameter reassignment', lhs.text)
      }
      if (
        ts.isIdentifier(lhs) &&
        (REACT_RESERVED_NAMES.has(lhs.text) ||
          reactHookAliases.has(lhs.text) ||
          reactWrapperAliases.has(lhs.text) ||
          reactBaseClassAliases.has(lhs.text) ||
          reactNamespaces.has(lhs.text))
      ) {
        failUnsupported(node, 'reassignment of React hook or namespace', lhs.text)
      }
      if (ts.isPropertyAccessExpression(lhs) || ts.isElementAccessExpression(lhs)) {
        const prop = memberName(lhs)
        if (ts.isElementAccessExpression(lhs) && prop === undefined) {
          failUnsupported(node, 'dynamic computed property assignment')
        }
        if (prop === 'toString' || prop === 'valueOf' || (prop && ANNEX_B_OBJECT_METHODS.has(prop))) {
          failUnsupported(node, 'custom coercion property assignment', prop)
        }
        if (prop && DOM_HTML_PROPS.has(prop)) {
          handledDomAssign = true
          if (node.operatorToken.kind !== ts.SyntaxKind.EqualsToken) {
            failUnsupported(node, `compound or logical DOM ${prop} assignment`)
          }
          failUnsupported(node, `direct DOM ${prop} assignment`)
        } else if (prop && prop === 'message') {
          handledDomAssign = true
          if (node.operatorToken.kind !== ts.SyntaxKind.EqualsToken) {
            failUnsupported(node, 'compound or logical DOM message assignment')
          }
          checkProseArg(node.right, 'DOM message assignment', false)
        } else if (prop && DOM_TEXT_PROPS.has(prop)) {
          handledDomAssign = true
          if (node.operatorToken.kind !== ts.SyntaxKind.EqualsToken) {
            failUnsupported(node, `compound or logical DOM ${prop} assignment`)
          }
          failUnsupported(node, `direct DOM ${prop} assignment`)
        } else if (prop && prop.toLowerCase() === 'srcdoc') {
          handledDomAssign = true
          if (node.operatorToken.kind !== ts.SyntaxKind.EqualsToken) {
            failUnsupported(node, 'compound or logical DOM srcdoc assignment')
          }
          failUnsupported(node, 'direct DOM srcdoc assignment')
        } else if (prop === 'current') {
          if (!isBenignRefAssignExpr(node.right)) {
            checkStateValue(node.right, 'ref.current assignment', false)
          }
        } else if (lhsContainsCurrentProp(lhs.expression)) {
          failUnsupported(node, 'nested ref.current property mutation', prop || 'dynamic')
        }
      }
      if (isLogicalAssignmentOp(node.operatorToken.kind) && !handledDomAssign) {
        failUnsupported(node, 'logical assignment expression')
      }
    }
    if (ts.isTaggedTemplateExpression(node) && !isStringRaw(node.tag)) {
      failUnsupported(node, 'non-String.raw tagged template expression')
    }
    if (ts.isNewExpression(node) || ts.isCallExpression(node)) {
      if (ts.isCallExpression(node) && node.expression.kind === ts.SyntaxKind.ImportKeyword) {
        failUnsupported(node, 'dynamic import()')
      }
      if (ts.isCallExpression(node) && node.expression.kind === ts.SyntaxKind.SuperKeyword && isInsideErrorSubclass(node)) {
        const superArgs = expandArrayElements(node.arguments ?? [], [])
        if (superArgs.hasDynamic) failUnsupported(node, 'dynamic spread in Error super()')
        if (superArgs.elements.length && superArgs.elements[0]) {
          checkProseArg(superArgs.elements[0], 'Error super()', false)
        }
      }
      const rawExpr = unwrapExpression(node.expression)
      if (
        ts.isCallExpression(node) &&
        !allowedIndirectNodes.has(node) &&
        (ts.isPropertyAccessExpression(rawExpr) || ts.isElementAccessExpression(rawExpr)) &&
        memberName(rawExpr) === 'bind'
      ) {
        failUnsupported(node, 'standalone .bind() call')
      }
      const inv = unwrapInvocation(node)
      const { callee, args, hasDynamicArgs, wasIndirect } = inv
      const calleeBranches = expandCalleeBranches(callee)
      let matchedSpecial = false
      if (ts.isCallExpression(node)) {
        const assignArgs = isObjectAssignCall(node)
        if (assignArgs) {
          const alreadyAudited = checkedObjectHelperNodes.has(node)
          checkedObjectHelperNodes.add(node)
          if (!alreadyAudited && assignArgs.length >= 2) {
            matchedSpecial = true
            const isRefTarget = Boolean(assignArgs[0] && lhsContainsCurrentProp(assignArgs[0]))
            for (const src of assignArgs.slice(1)) {
              if (src) {
                inspectAssignedObject(src, {
                  checkDom: true,
                  checkMessage: true,
                  strict: true,
                })
                if (isRefTarget) {
                  checkStateValue(src, 'Object.assign(ref.current, ...)', false)
                }
              }
            }
          }
        }
        if (
          !checkedObjectHelperNodes.has(node) &&
          (objectStaticCall(node, 'defineProperty') ||
            objectStaticCall(node, 'defineProperties') ||
            objectStaticCall(node, 'setPrototypeOf'))
        ) {
          failUnsupported(node, 'standalone Object metaprogramming call')
        }
      }
      for (const branch of calleeBranches) {
        if (
          isGlobalNamed(branch, 'eval') ||
          isGlobalNamed(branch, 'Function') ||
          isGlobalNamed(branch, 'AsyncFunction') ||
          isGlobalNamed(branch, 'GeneratorFunction') ||
          isGlobalNamed(branch, 'Proxy')
        ) {
          failUnsupported(node, 'dynamic code evaluation', calleeName(branch))
        }
        const decodeName = calleeName(branch)
        if (ts.isCallExpression(node) && decodeName && FORBIDDEN_DECODE_CALLS.has(decodeName)) {
          failUnsupported(node, 'dynamic string decoding call', decodeName)
        }
        const timerName = isGlobalNamed(branch, 'setTimeout')
          ? 'setTimeout'
          : isGlobalNamed(branch, 'setInterval')
            ? 'setInterval'
            : (ts.isPropertyAccessExpression(branch) || ts.isElementAccessExpression(branch)) &&
                FORBIDDEN_TIMER_FUNCS.has(memberName(branch))
              ? memberName(branch)
              : undefined
        if (ts.isCallExpression(node) && timerName) {
          if (hasDynamicArgs) {
            failUnsupported(node, `dynamic argument spread or apply in ${timerName}()`)
          }
          if (args.length >= 1 && args[0]) {
            const first = unwrapExpression(args[0])
            if (
              !isFunctionExpr(first) &&
              !(ts.isIdentifier(first) && isSafeTimerCallbackName(first)) &&
              !isNullishLiteral(first)
            ) {
              failUnsupported(args[0], `non-function callback in ${timerName}()`)
            }
          }
        }
        if (
          ts.isCallExpression(node) &&
          (ts.isPropertyAccessExpression(branch) || ts.isElementAccessExpression(branch)) &&
          isGlobalNamed(branch.expression, 'Reflect')
        ) {
          failUnsupported(node, 'Reflect metaprogramming', memberName(branch) || 'dynamic')
        }
        if (ts.isElementAccessExpression(branch)) {
          const base = unwrapExpression(branch.expression)
          const idx = memberName(branch)
          if (ts.isIdentifier(base) && reactNamespaces.has(base.text) && idx === undefined) {
            failUnsupported(node, 'dynamic React namespace call', base.text)
          }
          const isStateTupleBase =
            (ts.isIdentifier(base) && stateTupleVars.has(base.text)) ||
            Boolean(isUseStateCall(base) || isUseReducerCall(base))
          if (ts.isCallExpression(node) && isStateTupleBase) {
            matchedSpecial = true
            markAllowedIndirect(inv, node)
            if (ts.isIdentifier(base)) allowedSetterNodes.add(base)
            if (isUseStateCall(base) || isUseReducerCall(base)) boundStateHookCalls.add(base)
            if (hasDynamicArgs) failUnsupported(node, 'dynamic argument spread in state tuple setter')
            if (idx === undefined) failUnsupported(branch, 'dynamic index on state tuple')
            if (idx === '1' && args.length && args[0]) {
              checkStateValue(args[0], 'indexed state setter', true)
            }
            continue
          }
          if (ts.isCallExpression(node) && idx === undefined) {
            failUnsupported(node, 'dynamic computed method call')
          }
        }
        if (
          ts.isCallExpression(node) &&
          (ts.isPropertyAccessExpression(branch) || ts.isElementAccessExpression(branch))
        ) {
          const m = memberName(branch)
          if (m && FORBIDDEN_ANY_RECEIVER_OBJECT_METHODS.has(m)) {
            const isAuditedObjectCall =
              isGlobalNamed(branch.expression, 'Object') && checkedObjectHelperNodes.has(node)
            if (!isAuditedObjectCall) {
              failUnsupported(node, `Object metaprogramming/introspection call .${m}() on non-audited receiver`)
            }
          }
          if (m && DOM_FORBIDDEN_METHODS.has(m)) {
            if (!(m === 'remove' && isClassListRemoveAccess(branch))) {
              failUnsupported(node, `DOM mutation/creation method ${m}()`)
            }
          }
          if (m && ITERATOR_THISARG_METHODS.has(m) && (hasDynamicArgs || args.length >= 2)) {
            failUnsupported(node, `collection iterator .${m}() with thisArg or spread arguments`)
          }
          if (m === 'from' && (hasDynamicArgs || args.length >= 3)) {
            failUnsupported(node, 'Array.from() with thisArg or spread arguments')
          }
          if (m === 'define' && isGlobalNamed(branch.expression, 'customElements')) {
            failUnsupported(node, 'customElements.define()')
          }
          if (m === 'setAttribute') {
            matchedSpecial = true
            if (hasDynamicArgs) failUnsupported(node, 'dynamic argument spread in setAttribute()')
            if (args.length >= 2 && args[0] && args[1]) {
              const { names, dynamic } = keyExprNames(args[0])
              if (dynamic || !names.length) {
                failUnsupported(node, 'dynamic attribute name in DOM setAttribute()')
              }
              const lowers = names.map((n) => n.toLowerCase())
              const eventAttr = lowers.find((k) => k.startsWith('on'))
              if (eventAttr) {
                failUnsupported(node, 'inline event handler in DOM setAttribute()', eventAttr)
              }
              const urlAttr = lowers.find((k) => HTML_URL_ATTRS.has(k))
              if (urlAttr) {
                failUnsupported(node, 'URL-bearing attribute in DOM setAttribute()', urlAttr)
              }
              const textAttr = lowers.find((k) => htmlTextAttributes.has(k))
              if (textAttr) {
                failUnsupported(node, 'text-bearing attribute in DOM setAttribute()', textAttr)
              }
            } else if (args.length >= 1) {
              failUnsupported(node, 'DOM setAttribute() call')
            }
            continue
          }
        }
        const name = calleeName(branch)
        const canonicalHook = ts.isCallExpression(node) ? canonicalReactHook(branch) : undefined
        const isInlineErrClass = ts.isClassExpression(branch) && isClassExtendingError(branch)
        const isError = isInlineErrClass || (name !== undefined && errorClasses.has(name))
        const isReadSetter = ts.isCallExpression(node) && name === 'setRead'
        const isSetter =
          ts.isCallExpression(node) &&
          name !== undefined &&
          !isReadSetter &&
          (SETTER_NAMES.has(name) || allStateSetters.has(name))
        if (ts.isNewExpression(node) && !isError) {
          if (!name || !ALLOWED_NEW_CONSTRUCTORS.has(name)) {
            failUnsupported(node, 'non-allowlisted constructor', name || 'anonymous')
          }
        }
        if (isError || isReadSetter) {
          matchedSpecial = true
          markAllowedIndirect(inv, node)
          if (isReadSetter && ts.isIdentifier(branch)) allowedSetterNodes.add(branch)
          if (hasDynamicArgs) failUnsupported(node, `dynamic argument spread or apply in ${name || 'Error'}`)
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
          } else if (isError && args.length && args[0]) {
            checkProseArg(args[0], name || 'Error', false)
          }
        } else if (isSetter) {
          matchedSpecial = true
          markAllowedIndirect(inv, node)
          if (ts.isIdentifier(branch)) allowedSetterNodes.add(branch)
          if (hasDynamicArgs) failUnsupported(node, `dynamic argument spread or apply in ${name}`)
          if (args.length && args[0]) {
            checkStateValue(args[0], name, true)
          }
        } else if (canonicalHook === 'useState') {
          matchedSpecial = true
          if (wasIndirect) failUnsupported(node, 'indirect useState invocation')
          if (!boundStateHookCalls.has(node)) {
            failUnsupported(node, 'unbound/escaped useState return value')
          }
          validateStateHookOwner(node, 'useState')
          if (hasDynamicArgs) failUnsupported(node, 'dynamic argument spread in useState')
          if (args.length && args[0]) {
            checkStateValue(args[0], 'useState initial value', true)
          }
        } else if (canonicalHook === 'useReducer') {
          matchedSpecial = true
          if (wasIndirect) failUnsupported(node, 'indirect useReducer invocation')
          if (!boundStateHookCalls.has(node)) {
            failUnsupported(node, 'unbound/escaped useReducer return value')
          }
          validateStateHookOwner(node, 'useReducer')
          if (hasDynamicArgs) failUnsupported(node, 'dynamic argument spread in useReducer')
          if (args.length >= 1 && args[0]) {
            const red = unwrapExpression(args[0])
            if (isFunctionExpr(red)) {
              checkFnFactoryLocals(red, 'useReducer reducer')
              const rets = functionReturnExpressions(red)
              if (!rets.length) failUnsupported(args[0], 'useReducer reducer without return')
              for (const ret of rets) {
                checkStateValue(ret, 'useReducer reducer return', false)
              }
            } else if (ts.isIdentifier(red) && componentDefs.has(red.text)) {
              const defs = componentDefs.get(red.text)
              let checkedAny = false
              for (const def of defs) {
                const uDef = unwrapExpression(def)
                if (!ts.isFunctionDeclaration(uDef) && !isFunctionExpr(uDef)) {
                  failUnsupported(args[0], 'non-function useReducer reducer definition')
                }
                checkFnFactoryLocals(uDef, 'useReducer reducer')
                const rets = ts.isFunctionDeclaration(uDef)
                  ? returnExpressions(uDef.body)
                  : functionReturnExpressions(uDef)
                if (!rets.length) failUnsupported(args[0], 'useReducer reducer without return')
                checkedAny = true
                for (const ret of rets) checkStateValue(ret, 'useReducer reducer return', false)
              }
              if (!checkedAny) failUnsupported(args[0], 'useReducer reducer')
            } else {
              failUnsupported(args[0], 'useReducer reducer')
            }
          }
          if (args.length >= 2 && args[1]) {
            checkStateValue(args[1], 'useReducer initial value', false)
          }
          if (args.length >= 3 && args[2]) {
            checkStateValue(args[2], 'useReducer init function', true)
          }
        } else if (canonicalHook === 'useCallback') {
          matchedSpecial = true
          if (wasIndirect) failUnsupported(node, 'indirect useCallback invocation')
          if (hasDynamicArgs) failUnsupported(node, 'dynamic argument spread in useCallback')
          if (!args.length || !args[0] || !isFunctionExpr(args[0])) {
            failUnsupported(node, 'non-inline useCallback handler')
          }
        } else if (canonicalHook === 'createContext') {
          matchedSpecial = true
          if (wasIndirect) failUnsupported(node, 'indirect createContext invocation')
          if (hasDynamicArgs) failUnsupported(node, 'dynamic argument spread in createContext')
          if (args.length && args[0]) {
            checkContextValue(args[0], 'createContext default value')
          }
        } else if (canonicalHook === 'useRef') {
          matchedSpecial = true
          if (wasIndirect) failUnsupported(node, 'indirect useRef invocation')
          if (hasDynamicArgs) failUnsupported(node, 'dynamic argument spread in useRef')
          if (args.length && args[0]) {
            const initArg = ts.skipOuterExpressions(args[0])
            const isEmptyCollection =
              ts.isNewExpression(initArg) &&
              ts.isIdentifier(unwrapExpression(initArg.expression)) &&
              (unwrapExpression(initArg.expression).text === 'Map' ||
                unwrapExpression(initArg.expression).text === 'Set') &&
              (!initArg.arguments || initArg.arguments.length === 0)
            if (!isEmptyCollection) {
              checkStateValue(initArg, 'useRef initial value', false)
            }
          }
        } else if (canonicalHook === 'useMemo') {
          matchedSpecial = true
          if (wasIndirect) failUnsupported(node, 'indirect useMemo invocation')
          if (hasDynamicArgs) failUnsupported(node, 'dynamic argument spread in useMemo')
          if (!args.length || !args[0] || !isFunctionExpr(args[0])) {
            failUnsupported(node, 'non-inline useMemo factory')
          }
          checkFnFactoryLocals(args[0], 'useMemo')
          const rets = functionReturnExpressions(args[0])
          if (!rets.length) failUnsupported(args[0], 'useMemo factory without return')
          for (const ret of rets) checkUseMemoReturn(ret)
        } else if (canonicalHook === 'useSyncExternalStore') {
          matchedSpecial = true
          if (wasIndirect) failUnsupported(node, 'indirect useSyncExternalStore invocation')
          if (hasDynamicArgs) failUnsupported(node, 'dynamic argument spread in useSyncExternalStore')
          for (const snapArg of [args[1], args[2]]) {
            if (!snapArg || isNullishLiteral(snapArg)) continue
            if (!isFunctionExpr(snapArg)) {
              failUnsupported(snapArg, 'non-inline useSyncExternalStore snapshot getter')
            }
            checkFnFactoryLocals(snapArg, 'useSyncExternalStore')
            const rets = functionReturnExpressions(snapArg)
            if (!rets.length) failUnsupported(snapArg, 'useSyncExternalStore getter without return')
            for (const ret of rets) checkStateValue(ret, 'useSyncExternalStore snapshot', false)
          }
        } else if (canonicalHook === 'useId') {
          matchedSpecial = true
          if (args.length > 0) failUnsupported(node, 'useId with arguments')
        } else if (
          ts.isCallExpression(node) &&
          !canonicalHook &&
          ts.isIdentifier(branch) &&
          /^use[A-Z]/.test(branch.text) &&
          !isAllowedConsoleHook(branch.text)
        ) {
          failUnsupported(node, 'non-allowlisted custom hook call', branch.text)
        }
      }
      if (
        !matchedSpecial &&
        ts.isCallExpression(node) &&
        wasIndirect &&
        !allowedIndirectNodes.has(node) &&
        !isGlobalNamed(callee, 'String') &&
        !objectStaticCall(node, 'assign') &&
        !objectStaticCall(node, 'fromEntries') &&
        !objectStaticCall(node, 'defineProperty') &&
        !objectStaticCall(node, 'defineProperties') &&
        !objectStaticCall(node, 'create')
      ) {
        failUnsupported(node, 'indirect .call/.apply/.bind or reflective invocation', calleeName(callee) || 'anonymous')
      }
    }
    const nextScope = ts.isFunctionLike(node)
      ? new Set([...paramScope, ...collectParamNamesFromFn(node)])
      : paramScope
    ts.forEachChild(node, (child) => visit(child, nextScope))
  }

  function inspectExportedComponents() {
    if (!modRecord) return
    const inspectedObjs = new Set()
    const inspectedExportNodes = new Set()
    const inspectedNamespaceMods = new Set()
    function inspectModuleNamespace(targetMod, labelPrefix, onlyPascalOrCallable) {
      if (!targetMod) return
      const nsKey = `${targetMod.relFile}:${onlyPascalOrCallable ? '1' : '0'}`
      if (inspectedNamespaceMods.has(nsKey)) return
      inspectedNamespaceMods.add(nsKey)
      for (const modExpName of collectModuleExportNames(targetMod)) {
        const isPascalModExp = /^[A-Z]/.test(modExpName)
        const resolved = resolveModuleExportExpr(targetMod.relFile, modExpName, new Set())
        if (!resolved) continue
        if (resolved.namespaceMod) {
          inspectModuleNamespace(
            resolved.namespaceMod,
            `${labelPrefix}.${modExpName}`,
            onlyPascalOrCallable && !isPascalModExp,
          )
        } else if (resolved.node && !resolved.node.unresolvedExport) {
          if (!isPascalModExp && !exprContainsCallable(resolved.node, new Set(), resolved.modCtx)) {
            continue
          }
          inspectExportedNode(
            resolved.node,
            false,
            `${labelPrefix}.${modExpName}`,
            onlyPascalOrCallable || !isPascalModExp,
            resolved.modCtx,
          )
        }
      }
      if (targetMod.defaultExport) {
        inspectExportedNode(targetMod.defaultExport, true, `${labelPrefix}.default`, false, targetMod)
      }
    }
    function inspectExportedObjectLiteral(objLit, onlyPascalOrCallable = false, modCtx = null) {
      if (inspectedObjs.has(objLit)) return
      inspectedObjs.add(objLit)
      const defsMap = modCtx ? modCtx.localDefs : componentDefs
      for (const prop of objLit.properties) {
        if (ts.isPropertyAssignment(prop)) {
          const { names } = propertyNames(prop.name)
          const hasPascalKey = names.some((n) => /^[A-Z]/.test(n))
          const val = unwrapExpression(prop.initializer)
          if (onlyPascalOrCallable && !hasPascalKey && !exprContainsCallable(val, new Set(), modCtx)) {
            if (!ts.isObjectLiteralExpression(val) && !ts.isArrayLiteralExpression(val)) continue
          }
          inspectExportedNode(val, false, undefined, onlyPascalOrCallable && !hasPascalKey, modCtx)
        } else if (ts.isShorthandPropertyAssignment(prop)) {
          const hasPascalKey = /^[A-Z]/.test(prop.name.text)
          const isImported =
            !modCtx &&
            (importedConsoleComponents.has(prop.name.text) || importedConsoleNamespaces.has(prop.name.text))
          const isModCtxImported =
            Boolean(modCtx) &&
            (modCtx.localImports?.has(prop.name.text) || modCtx.namespaceImports?.has(prop.name.text))
          if (
            modCtx ||
            localCallableNames.has(prop.name.text) ||
            localCallableContainers.has(prop.name.text) ||
            isImported ||
            hasPascalKey
          ) {
            let inspectedAny = false
            for (const def of defsMap.get(prop.name.text) ?? []) {
              inspectedAny = true
              inspectExportedNode(def, false, prop.name.text, onlyPascalOrCallable && !hasPascalKey, modCtx)
            }
            if (!inspectedAny && (isImported || isModCtxImported)) {
              inspectExportedNode(prop.name, false, prop.name.text, onlyPascalOrCallable && !hasPascalKey, modCtx)
            }
          }
        } else if (ts.isMethodDeclaration(prop)) {
          for (const ret of returnExpressions(prop.body)) {
            inspectComponentReturn(ret, modCtx)
          }
        } else if (ts.isGetAccessorDeclaration(prop)) {
          for (const ret of getterExpressions(prop)) {
            inspectExportedNode(ret, false, undefined, onlyPascalOrCallable, modCtx)
          }
        } else if (ts.isSpreadAssignment(prop)) {
          inspectExportedNode(prop.expression, false, undefined, onlyPascalOrCallable, modCtx)
        }
      }
    }
    function inspectExportedNode(expNode, isDefault, expName, onlyPascalOrCallable = false, modCtx = null) {
      if (!expNode) return
      if (expNode.unresolvedExport) {
        failUnsupported(expNode.unresolvedExport, 'unresolved exported component', expName || 'default')
      }
      const u = unwrapExpression(expNode)
      if (inspectedExportNodes.has(u)) return
      inspectedExportNodes.add(u)
      if (
        ts.isFunctionDeclaration(u) ||
        isFunctionExpr(u) ||
        ts.isMethodDeclaration(u) ||
        ts.isClassDeclaration(u) ||
        ts.isClassExpression(u)
      ) {
        const isCls = ts.isClassDeclaration(u) || ts.isClassExpression(u)
        const isErrCls = isCls && (((!modCtx && u.name && errorClasses.has(u.name.text)) || isClassExtendingError(u)))
        if (!isErrCls) {
          for (const ret of componentReturnExprsFromExpr(u, new Set(), modCtx)) {
            inspectComponentReturn(ret, modCtx)
          }
        }
        if (isCls) {
          for (const member of u.members ?? []) {
            const mods = ts.canHaveModifiers(member) ? ts.getModifiers(member) : undefined
            if (!mods?.some((m) => m.kind === ts.SyntaxKind.StaticKeyword)) continue
            if (ts.isMethodDeclaration(member)) {
              for (const ret of returnExpressions(member.body)) {
                inspectComponentReturn(ret, modCtx)
              }
            } else if (ts.isPropertyDeclaration(member) && member.initializer) {
              const { names } = member.name ? propertyNames(member.name) : { names: [] }
              const hasPascalKey = names.some((n) => /^[A-Z]/.test(n))
              inspectExportedNode(member.initializer, false, names[0] || expName, !hasPascalKey, modCtx)
            } else if (ts.isGetAccessorDeclaration(member)) {
              for (const ret of getterExpressions(member)) {
                inspectExportedNode(ret, false, expName, false, modCtx)
              }
            }
          }
        }
        return
      }
      if (ts.isCallExpression(u)) {
        const freezeArgs = objectStaticCall(u, 'freeze')
        if (freezeArgs && freezeArgs[0]) {
          inspectExportedNode(freezeArgs[0], isDefault, expName, onlyPascalOrCallable, modCtx)
          return
        }
        const assignArgs = isObjectAssignCall(u)
        if (assignArgs) {
          checkedObjectHelperNodes.add(u)
          for (const arg of assignArgs) {
            if (arg) inspectExportedNode(arg, false, expName, onlyPascalOrCallable, modCtx)
          }
          return
        }
        const fromEntriesArgs = objectStaticCall(u, 'fromEntries')
        if (fromEntriesArgs && fromEntriesArgs[0]) {
          checkedObjectHelperNodes.add(u)
          const entries = extractFromEntriesList(fromEntriesArgs[0], false)
          if (entries) {
            for (const entry of entries) {
              const entryNode = entry ? unwrapExpression(entry) : undefined
              if (entryNode && ts.isArrayLiteralExpression(entryNode)) {
                const pairExp = expandArrayElements(entryNode.elements, [])
                if (pairExp.elements[1]) {
                  const keyInfo = pairExp.elements[0] ? keyExprNames(pairExp.elements[0]) : { names: [] }
                  const hasPascalKey = keyInfo.names.some((n) => /^[A-Z]/.test(n))
                  inspectExportedNode(
                    pairExp.elements[1],
                    false,
                    keyInfo.names[0] || expName,
                    onlyPascalOrCallable && !hasPascalKey,
                    modCtx,
                  )
                }
              }
            }
          }
          return
        }
        const createArgs = objectStaticCall(u, 'create')
        if (createArgs) {
          checkedObjectHelperNodes.add(u)
          if (createArgs[0] && !isNullishLiteral(createArgs[0])) {
            inspectExportedNode(createArgs[0], false, expName, onlyPascalOrCallable, modCtx)
          }
          if (createArgs[1]) {
            collectDescriptorMap(
              createArgs[1],
              (names, _dyn, vals) => {
                const hasPascalKey = names.some((n) => /^[A-Z]/.test(n))
                for (const v of vals) {
                  inspectExportedNode(v, false, names[0] || expName, onlyPascalOrCallable && !hasPascalKey, modCtx)
                }
              },
              false,
            )
          }
          return
        }
      }
      if (ts.isObjectLiteralExpression(u)) {
        inspectExportedObjectLiteral(u, onlyPascalOrCallable, modCtx)
        return
      }
      if (ts.isArrayLiteralExpression(u)) {
        for (const el of u.elements) {
          if (ts.isSpreadElement(el)) {
            inspectExportedNode(el.expression, false, expName, onlyPascalOrCallable, modCtx)
          } else {
            inspectExportedNode(el, false, expName, onlyPascalOrCallable, modCtx)
          }
        }
        return
      }
      if (ts.isConditionalExpression(u)) {
        inspectExportedNode(u.whenTrue, false, expName, onlyPascalOrCallable, modCtx)
        inspectExportedNode(u.whenFalse, false, expName, onlyPascalOrCallable, modCtx)
        return
      }
      if (ts.isBinaryExpression(u)) {
        const op = u.operatorToken.kind
        if (op === ts.SyntaxKind.AmpersandAmpersandToken) {
          inspectExportedNode(u.right, false, expName, onlyPascalOrCallable, modCtx)
          return
        }
        if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
          inspectExportedNode(u.left, false, expName, onlyPascalOrCallable, modCtx)
          inspectExportedNode(u.right, false, expName, onlyPascalOrCallable, modCtx)
          return
        }
      }
      if (ts.isIdentifier(u)) {
        const defsMap = modCtx ? modCtx.localDefs : componentDefs
        if (defsMap.has(u.text)) {
          for (const def of defsMap.get(u.text)) {
            inspectExportedNode(def, false, u.text, onlyPascalOrCallable, modCtx)
          }
          return
        }
        if (!modCtx && importedConsoleComponents.has(u.text)) {
          const { targetRelFile, exportName } = importedConsoleComponents.get(u.text)
          const resolved = resolveModuleExportExpr(targetRelFile, exportName, new Set())
          if (resolved?.namespaceMod) {
            inspectModuleNamespace(resolved.namespaceMod, expName || u.text, onlyPascalOrCallable)
          } else if (resolved?.node && !resolved.node.unresolvedExport) {
            inspectExportedNode(resolved.node, false, expName || u.text, onlyPascalOrCallable, resolved.modCtx)
          }
          return
        }
        if (!modCtx && importedConsoleNamespaces.has(u.text)) {
          const targetRelFile = importedConsoleNamespaces.get(u.text)
          inspectModuleNamespace(parsedModules.get(targetRelFile), u.text, onlyPascalOrCallable)
          return
        }
        if (modCtx && modCtx.localImports?.has(u.text)) {
          const { mod, imported } = modCtx.localImports.get(u.text)
          const targetMod = resolveParsedModule(modCtx.relFile, mod)
          if (targetMod) {
            const resolved = resolveModuleExportExpr(targetMod.relFile, imported, new Set())
            if (resolved?.namespaceMod) {
              inspectModuleNamespace(resolved.namespaceMod, expName || u.text, onlyPascalOrCallable)
            } else if (resolved?.node && !resolved.node.unresolvedExport) {
              inspectExportedNode(resolved.node, false, expName || u.text, onlyPascalOrCallable, resolved.modCtx)
            }
          }
          return
        }
        if (modCtx && modCtx.namespaceImports?.has(u.text)) {
          const mod = modCtx.namespaceImports.get(u.text)
          inspectModuleNamespace(resolveParsedModule(modCtx.relFile, mod), u.text, onlyPascalOrCallable)
          return
        }
        if (onlyPascalOrCallable) return
      }
      if (ts.isPropertyAccessExpression(u) || ts.isElementAccessExpression(u)) {
        const { root, path, hasDynamicKey } = extractMemberChain(u)
        if (ts.isIdentifier(root) && !hasDynamicKey && path.length > 0) {
          let states = []
          if (!modCtx && importedConsoleNamespaces.has(root.text)) {
            const targetMod = parsedModules.get(importedConsoleNamespaces.get(root.text))
            if (targetMod) states.push({ namespaceMod: targetMod, modCtx: targetMod })
          } else if (!modCtx && importedConsoleComponents.has(root.text)) {
            const { targetRelFile, exportName } = importedConsoleComponents.get(root.text)
            const resolved = resolveModuleExportExpr(targetRelFile, exportName, new Set())
            if (resolved) states.push(resolved)
          } else if (modCtx && modCtx.namespaceImports?.has(root.text)) {
            const targetMod = resolveParsedModule(modCtx.relFile, modCtx.namespaceImports.get(root.text))
            if (targetMod) states.push({ namespaceMod: targetMod, modCtx: targetMod })
          } else if (modCtx && modCtx.localImports?.has(root.text)) {
            const { mod, imported } = modCtx.localImports.get(root.text)
            const targetMod = resolveParsedModule(modCtx.relFile, mod)
            if (targetMod) {
              const resolved = resolveModuleExportExpr(targetMod.relFile, imported, new Set())
              if (resolved) states.push(resolved)
            }
          } else {
            const defsMap = modCtx ? modCtx.localDefs : componentDefs
            for (const def of defsMap.get(root.text) ?? []) {
              states.push({ node: def, modCtx })
            }
            if (!modCtx && path.length >= 1) {
              for (const rhs of staticMemberDefs.get(`${root.text}.${path[0]}`) ?? []) {
                states.push({ node: rhs, modCtx: null, consumedFirst: true })
              }
            }
          }
          for (let stepIdx = 0; stepIdx < path.length; stepIdx++) {
            const step = path[stepIdx]
            const nextStates = []
            for (const st of states) {
              if (stepIdx === 0 && st.consumedFirst) {
                nextStates.push({ node: st.node, modCtx: st.modCtx })
                continue
              }
              if (st.namespaceMod) {
                const memRes = resolveModuleExportExpr(st.namespaceMod.relFile, step, new Set())
                if (memRes) nextStates.push(memRes)
              } else if (st.node && !st.node.unresolvedExport) {
                const mem = resolveStaticMemberOnDef(unwrapExpression(st.node), step)
                if (mem) nextStates.push({ node: mem, modCtx: st.modCtx })
              }
            }
            states = nextStates
          }
          let resolvedAny = false
          const label = `${root.text}.${path.join('.')}`
          for (const st of states) {
            if (st.namespaceMod) {
              resolvedAny = true
              inspectModuleNamespace(st.namespaceMod, label, onlyPascalOrCallable)
            } else if (st.node && !st.node.unresolvedExport) {
              resolvedAny = true
              inspectExportedNode(st.node, false, label, onlyPascalOrCallable, st.modCtx)
            }
          }
          if (resolvedAny) return
        }
        if (onlyPascalOrCallable) return
      }
      if (!isDefault) {
        // Non-component top-level data constants (numeric/boolean/string literals
        // and createContext declarations) are preserved cleanly, including OpenShape #1 constants.
        if (
          isNullishLiteral(u) ||
          ts.isNumericLiteral(u) ||
          u.kind === ts.SyntaxKind.TrueKeyword ||
          u.kind === ts.SyntaxKind.FalseKeyword ||
          ts.isStringLiteralLike(u) ||
          ts.isNoSubstitutionTemplateLiteral(u) ||
          staticString(u) !== undefined ||
          isCreateContextCall(u)
        ) {
          return
        }
        if (onlyPascalOrCallable && !exprContainsCallable(u, new Set(), modCtx)) return
        for (const ret of componentReturnExprsFromExpr(u, new Set(), modCtx, true)) {
          inspectComponentReturn(ret, modCtx)
        }
        return
      }
      if (!elementCall(u) && !isNullishLiteral(u) && !isBenignRuntimeLeaf(u)) {
        const b = stringBranches(u, undefined, true)
        if (b !== undefined) recordBranches(b)
        else {
          for (const ret of componentReturnExprsFromExpr(u, new Set(), modCtx, true)) {
            inspectComponentReturn(ret, modCtx)
          }
        }
      }
    }
    function collectModuleExportNames(targetMod, seenMods = new Set()) {
      const names = new Set()
      if (!targetMod || seenMods.has(targetMod.relFile)) return names
      seenMods.add(targetMod.relFile)
      for (const expName of targetMod.namedExports.keys()) names.add(expName)
      for (const reExp of targetMod.reExports) {
        if (reExp.star) {
          const nextMod = resolveParsedModule(targetMod.relFile, reExp.mod)
          if (nextMod) {
            for (const n of collectModuleExportNames(nextMod, seenMods)) names.add(n)
          }
        } else if (reExp.namespaceExport) {
          names.add(reExp.namespaceExport)
        } else if (reExp.exported && reExp.exported !== 'default') {
          names.add(reExp.exported)
        }
      }
      return names
    }
    if (modRecord.defaultExport) {
      inspectExportedNode(modRecord.defaultExport, true, 'default')
    }
    for (const [expName, expEntry] of modRecord.namedExports.entries()) {
      const isPascalExport = /^[A-Z]/.test(expName)
      const targets = new Set()
      let localRefName = expName
      if (expEntry && expEntry.localRef) {
        localRefName = expEntry.localRef
        for (const d of modRecord.localDefs.get(localRefName) ?? []) targets.add(d)
        for (const d of componentDefs.get(localRefName) ?? []) targets.add(d)
        if (!targets.size && importedConsoleNamespaces.has(localRefName)) {
          const targetMod = parsedModules.get(importedConsoleNamespaces.get(localRefName))
          if (targetMod) {
            inspectModuleNamespace(targetMod, expName, false)
            continue
          }
        }
        if (!targets.size && importedConsoleComponents.has(localRefName)) {
          const { targetRelFile, exportName } = importedConsoleComponents.get(localRefName)
          const resolved = resolveModuleExportExpr(targetRelFile, exportName, new Set())
          if (resolved?.namespaceMod) {
            inspectModuleNamespace(resolved.namespaceMod, expName, false)
            continue
          }
          if (resolved?.node && !resolved.node.unresolvedExport) {
            if (isPascalExport || exprContainsCallable(resolved.node, new Set(), resolved.modCtx)) {
              inspectExportedNode(resolved.node, false, expName, !isPascalExport, resolved.modCtx)
            }
            continue
          }
        }
        if (isPascalExport && !targets.size) {
          failUnsupported(source, 'unresolved exported component reference', expName)
        }
      } else if (expEntry && expEntry.unresolvedExport) {
        for (const d of componentDefs.get(expName) ?? []) targets.add(d)
        if (isPascalExport && !targets.size) {
          failUnsupported(expEntry.unresolvedExport, 'unresolved exported component', expName)
        }
      } else if (expEntry) {
        targets.add(expEntry)
        for (const d of componentDefs.get(expName) ?? []) targets.add(d)
      }
      if (isPascalExport) {
        for (const target of targets) {
          inspectExportedNode(target, false, expName, false)
        }
      } else {
        const inspectLowercaseExportTarget = (target, seenTargets = new Set()) => {
          const uT = unwrapExpression(target)
          if (!uT || seenTargets.has(uT)) return
          seenTargets.add(uT)
          if (
            ts.isObjectLiteralExpression(uT) ||
            ts.isArrayLiteralExpression(uT) ||
            ts.isClassDeclaration(uT) ||
            ts.isClassExpression(uT) ||
            ts.isPropertyAccessExpression(uT) ||
            ts.isElementAccessExpression(uT)
          ) {
            inspectExportedNode(uT, false, expName, true)
            return
          }
          if (ts.isCallExpression(uT)) {
            const freezeArgs = objectStaticCall(uT, 'freeze')
            if (freezeArgs && freezeArgs[0]) {
              inspectLowercaseExportTarget(freezeArgs[0], seenTargets)
              return
            }
            const assignArgs = isObjectAssignCall(uT)
            if (assignArgs) {
              checkedObjectHelperNodes.add(uT)
              for (const arg of assignArgs) {
                if (arg) inspectLowercaseExportTarget(arg, seenTargets)
              }
              return
            }
            if (objectStaticCall(uT, 'fromEntries') || objectStaticCall(uT, 'create')) {
              inspectExportedNode(uT, false, expName, true)
              return
            }
          }
          if (ts.isIdentifier(uT)) {
            for (const def of componentDefs.get(uT.text) ?? []) {
              inspectLowercaseExportTarget(def, seenTargets)
            }
            if (importedConsoleComponents.has(uT.text) || importedConsoleNamespaces.has(uT.text)) {
              inspectExportedNode(uT, false, expName, true)
            }
            return
          }
          if (ts.isConditionalExpression(uT)) {
            inspectLowercaseExportTarget(uT.whenTrue, seenTargets)
            inspectLowercaseExportTarget(uT.whenFalse, seenTargets)
            return
          }
          if (ts.isBinaryExpression(uT)) {
            const op = uT.operatorToken.kind
            if (op === ts.SyntaxKind.AmpersandAmpersandToken) {
              inspectLowercaseExportTarget(uT.right, seenTargets)
              return
            }
            if (op === ts.SyntaxKind.BarBarToken || op === ts.SyntaxKind.QuestionQuestionToken) {
              inspectLowercaseExportTarget(uT.left, seenTargets)
              inspectLowercaseExportTarget(uT.right, seenTargets)
            }
          }
        }
        for (const target of targets) {
          inspectLowercaseExportTarget(target)
        }
      }
      const memberPrefix = `${localRefName}.`
      for (const [k, rhsList] of staticMemberDefs.entries()) {
        if (!k.startsWith(memberPrefix)) continue
        const propPart = k.slice(memberPrefix.length)
        const isPascalProp = /^[A-Z]/.test(propPart)
        for (const rhs of rhsList) {
          if (!isPascalExport && !isPascalProp && !exprContainsCallable(rhs)) continue
          inspectExportedNode(rhs, false, k, !isPascalExport && !isPascalProp)
        }
      }
    }
    for (const reExp of modRecord.reExports) {
      if (reExp.star) {
        const targetMod = resolveParsedModule(relFile, reExp.mod)
        if (!targetMod) {
          if (reExp.mod.startsWith('.')) {
            failUnsupported(source, 'unresolved star re-export module', reExp.mod)
          }
          continue
        }
        for (const expName of collectModuleExportNames(targetMod)) {
          const isPascalStar = /^[A-Z]/.test(expName)
          const resolved = resolveModuleExportExpr(targetMod.relFile, expName, new Set())
          if (!resolved || resolved.node?.unresolvedExport) {
            if (isPascalStar) {
              failUnsupported(source, 'unresolved star re-exported component', expName)
            }
            continue
          }
          if (resolved.namespaceMod) {
            inspectModuleNamespace(resolved.namespaceMod, expName, !isPascalStar)
          } else if (isPascalStar || exprContainsCallable(resolved.node, new Set(), resolved.modCtx)) {
            inspectExportedNode(resolved.node, false, expName, !isPascalStar, resolved.modCtx)
          }
        }
        continue
      }
      if (reExp.namespaceExport) {
        const targetMod = resolveParsedModule(relFile, reExp.mod)
        if (!targetMod) {
          if (reExp.mod.startsWith('.')) {
            failUnsupported(source, 'unresolved namespace re-export module', reExp.mod)
          }
          continue
        }
        inspectModuleNamespace(targetMod, reExp.namespaceExport, false)
        continue
      }
      const isDefaultReExport = reExp.exported === 'default'
      const isPascalReExport = /^[A-Z]/.test(reExp.exported)
      const targetMod = resolveParsedModule(relFile, reExp.mod)
      if (!targetMod) {
        if ((isDefaultReExport || isPascalReExport) && reExp.mod.startsWith('.')) {
          failUnsupported(source, 'unresolved re-exported component module', reExp.mod)
        }
        continue
      }
      const resolved = resolveModuleExportExpr(targetMod.relFile, reExp.imported, new Set())
      if (!resolved || resolved.node?.unresolvedExport) {
        if (isDefaultReExport || isPascalReExport) {
          failUnsupported(source, 'unresolved re-exported component', reExp.exported)
        }
        continue
      }
      if (resolved.namespaceMod) {
        inspectModuleNamespace(resolved.namespaceMod, reExp.exported, false)
      } else if (isDefaultReExport || isPascalReExport || exprContainsCallable(resolved.node, new Set(), resolved.modCtx)) {
        inspectExportedNode(
          resolved.node,
          isDefaultReExport,
          reExp.exported,
          !isDefaultReExport && !isPascalReExport,
          resolved.modCtx,
        )
      }
    }
  }

  function verifyNoShadowedReactBindings() {
    for (const [name, declNode] of nonReactDecls.entries()) {
      if (
        REACT_RESERVED_NAMES.has(name) ||
        reactHookAliases.has(name) ||
        reactWrapperAliases.has(name) ||
        reactBaseClassAliases.has(name) ||
        importedReactBuiltins.has(name) ||
        reactNamespaces.has(name)
      ) {
        failUnsupported(declNode, 'shadowed or non-React hook/namespace binding', name)
      }
    }
  }

  collectFactoryAliases(source)
  verifyNoShadowedReactBindings()
  resolveErrorSubclasses()
  visit(source)
  inspectExportedComponents()
  for (const callNode of checkedObjectHelperNodes) {
    if (ts.isCallExpression(callNode)) {
      const inv = unwrapInvocation(callNode)
      if (
        (ts.isPropertyAccessExpression(inv.callee) || ts.isElementAccessExpression(inv.callee)) &&
        isGlobalNamed(inv.callee.expression, 'Object')
      ) {
        allowedObjectHelperMemberNodes.add(inv.callee)
      }
    }
  }
  verifyNoEscapedFactories(source)
  for (const g of getAccessorDecls) {
    checkFnFactoryLocals(g, 'getter accessor')
  }
  return Object.fromEntries(counts)
}

  if (!caches) {
    return Object.fromEntries(
      Object.entries(sources).map(([file, text]) => [file, scan(file, text)]),
    )
  }

  const configHash = crypto
    .createHash('sha256')
    .update(JSON.stringify([MAX_BRANCHES, protectedWords, attributes]))
    .digest('hex')

  function scanCacheKey(file) {
    const startRel = normalizeRelFile(file)
    const h = crypto.createHash('sha256')
    h.update(configHash)
    h.update('\0')
    h.update(file)
    h.update('\0')
    h.update(sourceHashByRel.get(startRel) ?? '')
    const visited = new Set([startRel])
    const queue = [startRel]
    while (queue.length) {
      const curRel = queue.shift()
      const mod = parsedModules.get(curRel)
      if (!mod) continue
      for (const spec of mod.importSpecifiers) {
        if (!(spec.startsWith('./') || spec.startsWith('../'))) continue
        const target = resolveParsedModule(curRel, spec)
        h.update('\0')
        h.update(curRel)
        h.update('>')
        h.update(spec)
        h.update('=')
        if (target) {
          h.update(target.relFile)
          h.update(':')
          h.update(sourceHashByRel.get(target.relFile) ?? '')
          if (!visited.has(target.relFile)) {
            visited.add(target.relFile)
            queue.push(target.relFile)
          }
        } else {
          h.update('<MISSING>')
        }
      }
    }
    return h.digest('hex')
  }

  const out = {}
  for (const [file, text] of Object.entries(sources)) {
    const key = scanCacheKey(file)
    const cached = caches.scanCache.get(key)
    if (cached !== undefined) {
      out[file] = { ...cached }
    } else {
      const res = scan(file, text)
      boundedSet(caches.scanCache, key, { ...res }, STREAM_SCAN_CACHE_MAX)
      out[file] = res
    }
  }
  return out
}

if (process.argv.includes('--stream')) {
  const readline = require('node:readline')
  const streamCaches = createStreamCaches()
  const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity })
  rl.on('line', (line) => {
    if (!line.trim()) return
    try {
      const payload = JSON.parse(line)
      const result = analyze(payload, streamCaches)
      process.stdout.write(JSON.stringify({ ok: true, result }) + '\n')
    } catch (err) {
      const error = err && err.stack ? String(err.stack) : String(err)
      process.stdout.write(JSON.stringify({ ok: false, error }) + '\n')
    }
  })
} else {
  const payload = JSON.parse(fs.readFileSync(0, 'utf8'))
  console.log(JSON.stringify(analyze(payload)))
}
