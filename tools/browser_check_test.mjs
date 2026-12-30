import test from 'node:test'
import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { inPage } from './browser_check.mjs'

const HERE = dirname(fileURLToPath(import.meta.url))
const TOOL = join(HERE, 'browser_check.mjs')

const DEFAULT_STYLE = {
  display: 'block',
  fontSize: '16px',
  lineHeight: '24px',
  color: 'rgb(26, 26, 26)',
  cursor: 'auto',
  clip: 'auto',
  clipPath: 'none',
  overflowX: 'visible',
  overflowY: 'visible',
  outlineStyle: 'solid',
  outlineWidth: '2px',
  outlineColor: 'rgb(6, 69, 173)',
  boxShadow: 'none',
}

function makeRect(left, top, width, height) {
  return { left, top, width, height, right: left + width, bottom: top + height }
}

function createDomEnv({ elementFromPoint, activeElement = null, uaInputRect = makeRect(0, 0, 13, 13) } = {}) {
  const doc = {
    activeElement,
    documentElement: null,
    body: null,
    querySelector: () => null,
    querySelectorAll(sel) {
      if (sel.startsWith('#')) {
        const id = sel.slice(1)
        return allElements(doc.body).filter(e => e.id === id)
      }
      return []
    },
    elementFromPoint: elementFromPoint || (() => null),
    createElement(tag) {
      if (tag === 'input') {
        return {
          localName: 'input',
          type: 'checkbox',
          getBoundingClientRect: () => uaInputRect,
        }
      }
      return {
        localName: tag,
        style: {},
        attachShadow: () => ({ append() {} }),
        remove() {},
      }
    },
    createRange() {
      let targetNode = null
      return {
        selectNodeContents(node) { targetNode = node },
        getClientRects() { return targetNode?._rects || [] },
      }
    },
  }

  function makeEl(tag, opts = {}) {
    const attrs = { ...(opts.attrs || {}) }
    if (opts.id) attrs.id = opts.id
    if (opts.href) attrs.href = opts.href
    if (opts.type) attrs.type = opts.type
    if (opts.role) attrs.role = opts.role
    if (opts.onclick !== undefined) attrs.onclick = opts.onclick

    const rect = opts.rect || makeRect(0, 0, 0, 0)
    const el = {
      nodeType: 1,
      localName: tag,
      id: opts.id || '',
      type: opts.type || '',
      name: opts.name || '',
      form: opts.form || null,
      disabled: !!opts.disabled,
      control: opts.control || null,
      labels: opts.labels || undefined,
      shadowRoot: opts.shadowRoot || null,
      ownerDocument: doc,
      parentElement: null,
      childNodes: [],
      children: [],
      style: {},
      _rect: rect,
      _rects: opts.rects || [rect],
      _style: { ...DEFAULT_STYLE, ...(opts.style || {}) },
      _visible: opts.visible !== false,
      _rootNode: opts.rootNode || null,
      get outerHTML() {
        const idPart = this.id ? ` id="${this.id}"` : ''
        return `<${this.localName}${idPart}></${this.localName}>`
      },
      getBoundingClientRect() { return this._rect },
      getClientRects() { return this._rects },
      checkVisibility() { return this._visible },
      scrollIntoView() {},
      getRootNode() { return this._rootNode || doc },
      hasAttribute(k) { return Object.prototype.hasOwnProperty.call(attrs, k) },
      getAttribute(k) { return Object.prototype.hasOwnProperty.call(attrs, k) ? attrs[k] : null },
      contains(other) {
        for (let cur = other; cur; cur = cur.parentElement) if (cur === this) return true
        return false
      },
      matches(sel) {
        if (sel === ':disabled') return this.disabled
        if (sel.includes('a[href]')) {
          if (this.localName === 'a' && this.hasAttribute('href')) return true
          if (this.localName === 'button') return true
          if (this.localName === 'input' && this.type !== 'hidden') return true
          if (['select', 'textarea', 'summary'].includes(this.localName)) return true
          return false
        }
        return false
      },
      closest(sel) {
        if (sel === '[inert]') {
          for (let cur = this; cur; cur = cur.parentElement) if (cur.hasAttribute('inert')) return cur
          return null
        }
        if (sel.includes('[role=tablist]')) {
          const roles = new Set(['tablist', 'menu', 'menubar', 'listbox', 'radiogroup', 'grid', 'tree', 'treegrid', 'toolbar'])
          for (let cur = this; cur; cur = cur.parentElement) if (roles.has(cur.getAttribute('role'))) return cur
          return null
        }
        if (sel.includes('a[href]')) {
          for (let cur = this; cur; cur = cur.parentElement) if (cur.matches(sel)) return cur
          return null
        }
        return null
      },
      append(...nodes) {
        for (const n of nodes) {
          n.parentElement = this
          this.childNodes.push(n)
          if (n.nodeType === 1) this.children.push(n)
        }
      },
      querySelectorAll(sel) {
        if (sel === '*') return allElements(this)
        return []
      },
    }
    return el
  }

  function makeText(data, rects) {
    return {
      nodeType: 3,
      data,
      parentElement: null,
      _rects: Array.isArray(rects) ? rects : [rects],
    }
  }

  function allElements(root) {
    const out = []
    if (!root) return out
    const walk = node => {
      for (const child of node.children) {
        out.push(child)
        walk(child)
      }
    }
    walk(root)
    return out
  }

  doc.documentElement = makeEl('html', { rect: makeRect(0, 0, 1280, 800) })
  doc.documentElement.clientWidth = 1280
  doc.documentElement.clientHeight = 800
  doc.body = makeEl('body', { rect: makeRect(0, 0, 1280, 800) })
  doc.documentElement.append(doc.body)

  return { doc, makeEl, makeText }
}

function withBrowserGlobals(doc, fn) {
  const prev = {
    window: globalThis.window,
    document: globalThis.document,
    getComputedStyle: globalThis.getComputedStyle,
    CSS: globalThis.CSS,
    scrollX: globalThis.scrollX,
    scrollY: globalThis.scrollY,
  }
  const win = { scrollTo() {} }
  globalThis.window = win
  globalThis.document = doc
  globalThis.getComputedStyle = el => el._style || DEFAULT_STYLE
  globalThis.CSS = { escape: s => s }
  globalThis.scrollX = 0
  globalThis.scrollY = 0
  try {
    return fn(win)
  } finally {
    for (const [k, v] of Object.entries(prev)) {
      if (v === undefined) delete globalThis[k]
      else globalThis[k] = v
    }
  }
}

function runBrowserCheckCli(command, html) {
  const dir = mkdtempSync(join(tmpdir(), 'lbc-test-'))
  try {
    const pagePath = join(dir, 'page.html')
    const reportPath = join(dir, 'report.json')
    writeFileSync(pagePath, html)
    const proc = spawnSync(
      process.execPath,
      [TOOL, command, pagePath, '--root', dir, '--widths', '1280', '--report', reportPath],
      { encoding: 'utf8', timeout: 30000 },
    )
    let report = null
    try { report = JSON.parse(readFileSync(reportPath, 'utf8')) } catch { /* exited before report */ }
    return { status: proc.status, stdout: proc.stdout, stderr: proc.stderr, report }
  } finally {
    rmSync(dir, { recursive: true, force: true })
  }
}

const HAS_BROWSER_ENGINE = (() => {
  const probe = runBrowserCheckCli(
    'targets',
    '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Probe</title></head><body><main><h1>Probe</h1></main></body></html>',
  )
  return probe.status !== 3 // the tool's own code for "no engine"; any other failure must fail the tests below
})()

// ---------------------------------------------------------------- Defect 1: inlineExcused(t) negative-index wrap

test('inlineExcused returns false when target is nested inside outer targetSet element (no items[-1+1] wrap)', () => {
  let nestedEl = null
  const { doc, makeEl, makeText } = createDomEnv({
    elementFromPoint: (x, y) => {
      if (nestedEl && x >= nestedEl._rect.left && x <= nestedEl._rect.right) return nestedEl
      return sepBtn
    },
  })

  // <p style="font-size:32px">Note <span onclick="void 0"><button>B</button><a id="nested" href="#x">x</a></span></p>
  const p = makeEl('p', {
    rect: makeRect(10, 10, 400, 36),
    style: { display: 'block', fontSize: '32px', lineHeight: '36px' },
  })
  const noteText = makeText('Note ', makeRect(10, 12, 60, 32))
  const outer = makeEl('span', {
    id: 'outer',
    onclick: 'void 0',
    rect: makeRect(70, 12, 40, 32),
    style: { display: 'inline', fontSize: '32px', lineHeight: '36px' },
  })
  const sepBtn = makeEl('button', {
    id: 'sep',
    rect: makeRect(70, 14, 24, 24),
    style: { display: 'inline-block', fontSize: '12px', lineHeight: '14px' },
  })
  nestedEl = makeEl('a', {
    id: 'nested',
    href: '#x',
    rect: makeRect(94, 18, 10, 12),
    style: { display: 'inline', fontSize: '12px', lineHeight: '12px' },
  })

  outer.append(sepBtn, nestedEl)
  p.append(noteText, outer)
  doc.body.append(p)

  const res = withBrowserGlobals(doc, () => inPage('targets'))
  assert.ok(
    res.failures.some(f => f.selector === '#nested'),
    `expected #nested to fail target-size (not excused via items[0]), got failures=${JSON.stringify(res.failures)}`,
  )
})

test('inlineExcused boundary indices (i === 0 and i === items.length - 1) excuse only when adjacent to visible text', () => {
  // Case A: i === 0 with trailing visible text -> excused; i === items.length - 1 with no preceding text -> NOT excused
  const hits = []
  const { doc, makeEl, makeText } = createDomEnv({
    elementFromPoint: (x, y) => hits.find(el => x >= el._rect.left && x <= el._rect.right && y >= el._rect.top && y <= el._rect.bottom) || null,
  })

  // Block 1: <p><a id="first-with-text" href="#a">a</a> trailing text</p> (next to a button so spacing does not excuse)
  const p1 = makeEl('p', { rect: makeRect(10, 10, 400, 24), style: { display: 'block', fontSize: '16px', lineHeight: '24px' } })
  const firstWithText = makeEl('a', { id: 'first-with-text', href: '#a', rect: makeRect(10, 14, 10, 14), style: { display: 'inline', fontSize: '14px', lineHeight: '16px' } })
  const trailingText = makeText(' trailing text', makeRect(20, 14, 100, 16))
  const nearBtn1 = makeEl('button', { id: 'near1', rect: makeRect(10, 32, 28, 28), style: { display: 'inline-block' } })
  p1.append(firstWithText, trailingText)

  // Block 2: <p><button id="sep2">S</button><a id="last-no-text" href="#b">b</a></p>
  const p2 = makeEl('p', { rect: makeRect(10, 80, 400, 28), style: { display: 'block', fontSize: '16px', lineHeight: '24px' } })
  const sep2 = makeEl('button', { id: 'sep2', rect: makeRect(10, 80, 28, 28), style: { display: 'inline-block' } })
  const lastNoText = makeEl('a', { id: 'last-no-text', href: '#b', rect: makeRect(38, 86, 10, 14), style: { display: 'inline', fontSize: '14px', lineHeight: '16px' } })
  p2.append(sep2, lastNoText)

  // Block 3: <p>leading text <a id="last-with-text" href="#c">c</a></p> (with nearby button)
  const p3 = makeEl('p', { rect: makeRect(10, 140, 400, 24), style: { display: 'block', fontSize: '16px', lineHeight: '24px' } })
  const leadingText = makeText('leading text ', makeRect(10, 144, 80, 16))
  const lastWithText = makeEl('a', { id: 'last-with-text', href: '#c', rect: makeRect(92, 144, 10, 14), style: { display: 'inline', fontSize: '14px', lineHeight: '16px' } })
  const nearBtn3 = makeEl('button', { id: 'near3', rect: makeRect(92, 162, 28, 28), style: { display: 'inline-block' } })
  p3.append(leadingText, lastWithText)

  hits.push(firstWithText, nearBtn1, sep2, lastNoText, lastWithText, nearBtn3)
  doc.body.append(p1, nearBtn1, p2, p3, nearBtn3)

  const res = withBrowserGlobals(doc, () => inPage('targets'))
  const selectors = res.failures.map(f => f.selector)
  assert.ok(!selectors.includes('#first-with-text'), 'i === 0 with trailing text should remain inline-excused')
  assert.ok(selectors.includes('#last-no-text'), 'i === items.length - 1 without adjacent text must fail')
  assert.ok(!selectors.includes('#last-with-text'), 'i === items.length - 1 with preceding text should remain inline-excused')
})

// ---------------------------------------------------------------- Defect 2: el.labels & ShadowRoot elementFromPoint

test('judgeUnreached flags tabindex=-1 input overlaid by its own label (or label child) as pointerOnly, not covered', () => {
  const { doc, makeEl } = createDomEnv({
    elementFromPoint: (x, y) => {
      if (y < 60) return labelChild1
      if (y < 120) return labelDirect2
      return foreignOverlay
    },
  })

  // Case 1: overlay is a <span> inside <label for="chk-child">
  const labelChild1 = makeEl('span', { id: 'lbl-span', rect: makeRect(10, 10, 28, 28) })
  const label1 = makeEl('label', { id: 'lbl-1', rect: makeRect(10, 10, 28, 28) })
  label1.append(labelChild1)
  const input1 = makeEl('input', {
    id: 'chk-child',
    type: 'checkbox',
    rect: makeRect(10, 10, 28, 28),
    labels: [label1],
  })
  label1.control = input1

  // Case 2: overlay is directly <label for="chk-direct">
  const labelDirect2 = makeEl('label', { id: 'lbl-2', rect: makeRect(10, 70, 28, 28) })
  const input2 = makeEl('input', {
    id: 'chk-direct',
    type: 'checkbox',
    rect: makeRect(10, 70, 28, 28),
    labels: [labelDirect2],
  })
  labelDirect2.control = input2

  // Case 3 (negative control): overlay is an unrelated modal backdrop <div>
  const foreignOverlay = makeEl('div', { id: 'backdrop', rect: makeRect(10, 130, 28, 28) })
  const input3 = makeEl('input', {
    id: 'chk-covered',
    type: 'checkbox',
    rect: makeRect(10, 130, 28, 28),
    labels: [labelDirect2], // not the backdrop
  })

  doc.body.append(input1, label1, input2, labelDirect2, input3, foreignOverlay)

  const res = withBrowserGlobals(doc, () => inPage('unreached'))
  const pointerSelectors = res.pointerOnly.map(x => x.selector)
  const coveredSelectors = res.covered.map(x => x.selector)

  assert.ok(pointerSelectors.includes('#chk-child'), `expected #chk-child in pointerOnly, got pointerOnly=${JSON.stringify(pointerSelectors)} covered=${JSON.stringify(coveredSelectors)}`)
  assert.ok(pointerSelectors.includes('#chk-direct'), `expected #chk-direct in pointerOnly, got pointerOnly=${JSON.stringify(pointerSelectors)} covered=${JSON.stringify(coveredSelectors)}`)
  assert.ok(coveredSelectors.includes('#chk-covered'), `expected #chk-covered in covered, got covered=${JSON.stringify(coveredSelectors)}`)
  assert.ok(!pointerSelectors.includes('#chk-covered'), '#chk-covered under unrelated overlay must NOT be pointerOnly')
})

test('targets()->reachable recognizes el.labels (including label descendants) so undersized input fails target-size instead of covered', () => {
  const { doc, makeEl } = createDomEnv({
    elementFromPoint: (x, y) => {
      if (x < 26 && y < 40) return labelSpan
      if (x >= 26 && y < 40) return neighborBtn
      if (x < 26 && y >= 60) return foreignBackdrop
      return neighborBtn2
    },
  })

  // Undersized 14x14 input overlaid by <label><span></span></label> right next to a 28x28 button (centre x=17, button at x=26 -> 9px < 12px radius)
  const labelSpan = makeEl('span', { id: 'small-lbl-span', rect: makeRect(10, 10, 14, 14) })
  const label = makeEl('label', { id: 'small-lbl', rect: makeRect(10, 10, 14, 14) })
  label.append(labelSpan)
  const smallInput = makeEl('input', {
    id: 'chk-small',
    type: 'checkbox',
    rect: makeRect(10, 10, 14, 14),
    labels: [label],
  })
  label.control = smallInput
  const neighborBtn = makeEl('button', { id: 'save-btn', rect: makeRect(26, 10, 28, 28) })

  // Negative control: undersized 14x14 input covered by unrelated overlay -> covered, NOT target-size failure
  const foreignBackdrop = makeEl('div', { id: 'modal-ov', rect: makeRect(10, 70, 14, 14) })
  const coveredSmall = makeEl('input', {
    id: 'chk-truly-covered',
    type: 'checkbox',
    rect: makeRect(10, 70, 14, 14),
    labels: [],
  })
  const neighborBtn2 = makeEl('button', { id: 'save-btn-2', rect: makeRect(26, 70, 28, 28) })

  doc.body.append(smallInput, label, neighborBtn, coveredSmall, foreignBackdrop, neighborBtn2)

  const res = withBrowserGlobals(doc, () => inPage('targets'))
  const failureSelectors = res.failures.map(f => f.selector)

  assert.ok(failureSelectors.includes('#chk-small'), `expected #chk-small to fail target-size, got failures=${JSON.stringify(failureSelectors)} covered=${JSON.stringify(res.covered)}`)
  assert.ok(!res.covered.includes('#chk-small'), '#chk-small overlaid by its own label must NOT be marked covered')
  assert.ok(res.covered.includes('#chk-truly-covered'), 'control under unrelated backdrop must remain covered')
  assert.ok(!failureSelectors.includes('#chk-truly-covered'), 'truly covered control must not be reported as target-size failure')
})

test('shadow-root elementFromPoint and label-descendant ownership work across judgeUnreached, targets, and stop', () => {
  const shadowHost = { nodeType: 1, localName: 'custom-toggle', id: 'host', parentElement: null, children: [], childNodes: [], contains: () => false }
  let shadowHit = null
  const shadowRoot = {
    elementFromPoint: () => shadowHit,
  }

  const { doc, makeEl } = createDomEnv({
    // Outer document.elementFromPoint retargets to the shadow host, NOT the inner input or its label
    elementFromPoint: (x, y) => {
      if (x >= 26) return neighborBtn
      return shadowHost
    },
  })

  const innerSpan = makeEl('span', { id: 'sh-lbl-span', rect: makeRect(10, 10, 14, 14), rootNode: shadowRoot })
  const innerLabel = makeEl('label', { id: 'sh-lbl', rect: makeRect(10, 10, 14, 14), rootNode: shadowRoot })
  innerLabel.append(innerSpan)
  const shadowInput = makeEl('input', {
    id: 'sh-input',
    type: 'checkbox',
    rect: makeRect(10, 10, 14, 14),
    labels: [innerLabel],
    rootNode: shadowRoot,
  })
  innerLabel.control = shadowInput
  const neighborBtn = makeEl('button', { id: 'sh-neighbor', rect: makeRect(26, 10, 28, 28) })

  shadowHit = innerSpan
  doc.activeElement = shadowInput
  doc.body.append(shadowInput, innerLabel, neighborBtn)

  const unreachedRes = withBrowserGlobals(doc, () => inPage('unreached'))
  assert.ok(
    unreachedRes.pointerOnly.some(x => x.selector === '#sh-input'),
    `shadow-root unreached should classify #sh-input as pointerOnly, got ${JSON.stringify(unreachedRes)}`,
  )
  assert.ok(!unreachedRes.covered.some(x => x.selector === '#sh-input'))

  const targetsRes = withBrowserGlobals(doc, () => inPage('targets'))
  assert.ok(
    targetsRes.failures.some(f => f.selector === '#sh-input'),
    `shadow-root targets should flag #sh-input as target-size, got ${JSON.stringify(targetsRes)}`,
  )
  assert.ok(!targetsRes.covered.includes('#sh-input'))

  const stopRes = withBrowserGlobals(doc, () => inPage('stop'))
  assert.equal(stopRes.obscuredBy, null, `stop() should recognize descendant of el.labels via shadowRoot.elementFromPoint, got obscuredBy=${stopRes.obscuredBy}`)
  assert.equal(stopRes.partly, null, `stop() should not mark label-descendant hit as partly obscured, got partly=${JSON.stringify(stopRes.partly)}`)
})

// ---------------------------------------------------------------- End-to-end real HeadlessChrome CLI tests

test('CLI targets flags nested inline <24x24 target despite leading visible text in block', { skip: !HAS_BROWSER_ENGINE && 'no browser engine installed' }, () => {
  const html = `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Nested inline</title>
  <style>body{font:16px/1.5 sans-serif;margin:0;padding:16px;background:#fff;color:#1a1a1a}
  p{font-size:32px;line-height:1.2}
  button{width:24px;height:24px;padding:0;font-size:12px;vertical-align:baseline}
  #nested{font-size:12px;line-height:1}</style></head>
  <body><main><h1>Nested inline</h1>
  <p>Note <span onclick="void 0"><button type="button">B</button><a id="nested" href="#x">x</a></span></p>
  </main></body></html>`

  const res = runBrowserCheckCli('targets', html)
  assert.equal(res.status, 1, `expected exit 1 (target-size failure), got ${res.status}\nstdout:\n${res.stdout}\nstderr:\n${res.stderr}`)
  const failures = res.report.results.flatMap(r => r.failures)
  assert.ok(
    failures.some(f => f.rule === 'target-size' && f.selector === '#nested'),
    `expected target-size failure on #nested, got ${JSON.stringify(failures)}`,
  )
})

test('CLI keys flags tabindex=-1 input overlaid by its own <label for> as pointer-only (not covered)', { skip: !HAS_BROWSER_ENGINE && 'no browser engine installed' }, () => {
  const html = `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Label overlay keys</title>
  <style>body{font:16px/1.5 sans-serif;margin:0;padding:16px;background:#fff;color:#1a1a1a}
  .wrap{position:relative;display:inline-block;width:28px;height:28px}
  .wrap input{position:absolute;inset:0;width:28px;height:28px;margin:0;padding:0}
  .wrap label{position:absolute;inset:0;display:block;background:#0645ad}
  .wrap label span{display:block;width:100%;height:100%}</style></head>
  <body><main><h1>Label overlay keys</h1>
  <p><a href="#top" style="display:inline-block;padding:8px 12px">Back to top</a></p>
  <div class="wrap"><input id="chk" type="checkbox" tabindex="-1"><label for="chk"><span></span></label></div>
  </main></body></html>`

  const res = runBrowserCheckCli('keys', html)
  assert.equal(res.status, 1, `expected exit 1 (pointer-only failure), got ${res.status}\nstdout:\n${res.stdout}\nstderr:\n${res.stderr}`)
  const failures = res.report.results.flatMap(r => r.failures)
  assert.ok(
    failures.some(f => f.rule === 'pointer-only' && f.selector === '#chk'),
    `expected pointer-only failure on #chk, got ${JSON.stringify(failures)}`,
  )
})

test('CLI targets flags 14x14 input overlaid by its own <label for> as target-size (not covered)', { skip: !HAS_BROWSER_ENGINE && 'no browser engine installed' }, () => {
  const html = `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Label overlay targets</title>
  <style>body{font:16px/1.5 sans-serif;margin:0;padding:16px;background:#fff;color:#1a1a1a}
  .wrap{position:relative;display:inline-block;width:14px;height:14px;vertical-align:middle}
  .wrap input{position:absolute;inset:0;width:14px;height:14px;margin:0;padding:0;appearance:none;border:1px solid #333}
  .wrap label{position:absolute;inset:0;display:block;background:#0645ad}
  .wrap label span{display:block;width:100%;height:100%}
  button{width:28px;height:28px;padding:0;margin-left:4px}</style></head>
  <body><main><h1>Label overlay targets</h1>
  <p><span class="wrap"><input id="chk-small" type="checkbox"><label for="chk-small"><span></span></label></span><button type="button">Ok</button></p>
  </main></body></html>`

  const res = runBrowserCheckCli('targets', html)
  assert.equal(res.status, 1, `expected exit 1 (target-size failure), got ${res.status}\nstdout:\n${res.stdout}\nstderr:\n${res.stderr}`)
  const failures = res.report.results.flatMap(r => r.failures)
  assert.ok(
    failures.some(f => f.rule === 'target-size' && f.selector === '#chk-small'),
    `expected target-size failure on #chk-small, got ${JSON.stringify(failures)}`,
  )
})

// ---------------------------------------------------------------- DOM-clobbering & RadioNodeList on el.labels

test('hitOwns handles DOM-clobbered el.labels (single input, string, plain object, and RadioNodeList of inputs)', () => {
  const { doc, makeEl } = createDomEnv({
    elementFromPoint: (x, y) => {
      if (y < 40) return overlay1
      if (y < 80) return overlay2
      if (y < 120) return overlay3
      return radioOverlayA
    },
  })

  // (a) <form onclick><input name="labels"></form> -> form.labels is a single non-iterable Element
  const hiddenInput = makeEl('input', { id: 'hidden-lbl', type: 'hidden', rect: makeRect(0, 0, 0, 0), visible: false })
  const overlay1 = makeEl('div', { id: 'ov-1', rect: makeRect(10, 10, 28, 28) })
  const formSingle = makeEl('form', {
    id: 'form-single',
    onclick: 'void 0',
    rect: makeRect(10, 10, 28, 28),
    labels: hiddenInput,
  })
  formSingle.append(hiddenInput)

  // (b1) el.labels = "hello" (iterable string of primitives, not Elements)
  const overlay2 = makeEl('div', { id: 'ov-2', rect: makeRect(10, 50, 28, 28) })
  const customStr = makeEl('div', {
    id: 'custom-str',
    onclick: 'void 0',
    rect: makeRect(10, 50, 28, 28),
    labels: 'hello',
  })

  // (b2) el.labels = { a: 1 } (non-iterable plain object)
  const overlay3 = makeEl('div', { id: 'ov-3', rect: makeRect(10, 90, 28, 28) })
  const customObj = makeEl('div', {
    id: 'custom-obj',
    onclick: 'void 0',
    rect: makeRect(10, 90, 28, 28),
    labels: { a: 1 },
  })

  // (c) <form onclick> with RadioNodeList of two external <input form="..." name="labels"> where one overlays the form
  const radioOverlayA = makeEl('input', { id: 'rad-a', type: 'checkbox', rect: makeRect(10, 130, 28, 28) })
  const radioOverlayB = makeEl('input', { id: 'rad-b', type: 'checkbox', rect: makeRect(50, 130, 28, 28) })
  const formRadio = makeEl('form', {
    id: 'form-radio',
    onclick: 'void 0',
    rect: makeRect(10, 130, 28, 28),
    labels: [radioOverlayA, radioOverlayB],
  })

  doc.body.append(formSingle, overlay1, customStr, overlay2, customObj, overlay3, formRadio, radioOverlayA, radioOverlayB)

  const res = withBrowserGlobals(doc, () => inPage('unreached'))
  const coveredSelectors = res.covered.map(x => x.selector)
  const pointerSelectors = res.pointerOnly.map(x => x.selector)

  for (const sel of ['#form-single', '#custom-str', '#custom-obj', '#form-radio']) {
    assert.ok(coveredSelectors.includes(sel), `expected ${sel} to be classified as covered, got covered=${JSON.stringify(coveredSelectors)} pointerOnly=${JSON.stringify(pointerSelectors)}`)
    assert.ok(!pointerSelectors.includes(sel), `expected ${sel} NOT to be classified as pointerOnly, got pointerOnly=${JSON.stringify(pointerSelectors)}`)
  }
})

test('CLI keys handles DOM-clobbered form.labels (single input and RadioNodeList) without throwing or false-matching', { skip: !HAS_BROWSER_ENGINE && 'no browser engine installed' }, () => {
  const htmlSingle = `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Clobbered single labels</title>
  <style>body{font:16px/1.5 sans-serif;margin:0;padding:16px;background:#fff;color:#1a1a1a}
  .wrap{position:relative;display:inline-block;width:40px;height:40px}
  #f{position:absolute;inset:0;width:40px;height:40px}
  .ov{position:absolute;inset:0;background:#fff}</style></head>
  <body><main><h1>Clobbered single labels</h1>
  <p><a href="#top" style="display:inline-block;padding:8px 12px">Top</a></p>
  <div class="wrap"><form id="f" onclick="void 0"><input name="labels" type="hidden" value="a"></form><div class="ov"></div></div>
  </main></body></html>`

  const resSingle = runBrowserCheckCli('keys', htmlSingle)
  assert.equal(resSingle.status, 0, `expected exit 0 (covered clobbered form, no TypeError), got ${resSingle.status}\nstdout:\n${resSingle.stdout}\nstderr:\n${resSingle.stderr}`)
  assert.ok(
    resSingle.report.results.every(r => r.ran && r.failures.length === 0),
    `expected clean run with 0 failures, got ${JSON.stringify(resSingle.report.results)}`,
  )

  const htmlRadio = `<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Clobbered RadioNodeList labels</title>
  <style>body{font:16px/1.5 sans-serif;margin:0;padding:16px;background:#fff;color:#1a1a1a}
  .wrap{position:relative;display:inline-block;width:40px;height:40px}
  #f{position:absolute;inset:0;width:40px;height:40px}
  #r1{position:absolute;inset:0;width:40px;height:40px;margin:0;padding:0;appearance:none;background:#0645ad;border:2px solid #000}
  #r1:focus,#r2:focus{outline:3px solid #0645ad;outline-offset:2px}</style></head>
  <body><main><h1>Clobbered RadioNodeList labels</h1>
  <p><a href="#top" style="display:inline-block;padding:8px 12px">Top</a></p>
  <div class="wrap"><form id="f" onclick="void 0"></form><input id="r1" form="f" name="labels" type="checkbox" aria-label="First"></div>
  <p><input id="r2" form="f" name="labels" type="checkbox" aria-label="Second" style="width:28px;height:28px"></p>
  </main></body></html>`

  const resRadio = runBrowserCheckCli('keys', htmlRadio)
  assert.equal(resRadio.status, 0, `expected exit 0 (form covered by RadioNodeList input must not be pointer-only), got ${resRadio.status}\nstdout:\n${resRadio.stdout}\nstderr:\n${resRadio.stderr}`)
  const radioFailures = resRadio.report.results.flatMap(r => r.failures)
  assert.equal(radioFailures.length, 0, `expected 0 failures, got ${JSON.stringify(radioFailures)}`)
})

// ---------------------------------------------------------------- Import side-effects: process handlers

test('importing { inPage } does not attach global process or stdio listeners', () => {
  const script = `
    import { pathToFileURL } from 'node:url'
    const events = ['uncaughtException', 'unhandledRejection', 'SIGINT', 'SIGTERM', 'SIGHUP', 'exit']
    const snap = () => ({
      process: Object.fromEntries(events.map(e => [e, process.listenerCount(e)])),
      stdoutError: process.stdout.listenerCount('error'),
      stderrError: process.stderr.listenerCount('error'),
    })
    const before = snap()
    const mod = await import(pathToFileURL(process.env.LBC_TOOL).href)
    if (typeof mod.inPage !== 'function') throw new Error('inPage not exported')
    const after = snap()
    console.log(JSON.stringify({ before, after }))
  `
  const proc = spawnSync(process.execPath, ['--input-type=module', '-e', script], {
    encoding: 'utf8',
    timeout: 10000,
    env: { ...process.env, LBC_TOOL: TOOL },
  })
  assert.equal(proc.status, 0, `child import check failed: status=${proc.status}\nstderr=${proc.stderr}`)
  const { before, after } = JSON.parse(proc.stdout)
  assert.deepEqual(after, before, `importing browser_check.mjs added process/stdio listeners:\nbefore=${JSON.stringify(before)}\nafter=${JSON.stringify(after)}`)
})
