// measure.js — injected into the page. Layout-dependent reads the jsdom pass cannot make.
window.__judge = (function () {
  function parseColor(s) {
    if (!s) return null
    let m = /rgba?\(([^)]+)\)/.exec(s)
    if (m) { const p = m[1].split(/[ ,\/]+/).filter(Boolean).map(Number); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1] }
    m = /color\(srgb ([^)]+)\)/.exec(s)
    if (m) { const p = m[1].split(/[ \/]+/).filter(Boolean).map(Number); return [p[0] * 255, p[1] * 255, p[2] * 255, p.length > 3 ? p[3] : 1] }
    return null
  }
  function colorsIn(s) { return (s.match(/(rgba?\([^)]+\)|color\(srgb [^)]+\))/g) || []).map(parseColor) }
  const lin = (c) => { c /= 255; return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4) }
  const lum = (c) => 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2])
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05) }
  const over = (top, bot) => { const a = top[3]; return [top[0] * a + bot[0] * (1 - a), top[1] * a + bot[1] * (1 - a), top[2] * a + bot[2] * (1 - a), 1] }
  // the grounds behind an element: a list of possible opaque colours (gradient stops give several)
  function grounds(el) {
    const layers = []
    for (let e = el; e; e = e.parentElement) {
      const cs = getComputedStyle(e)
      const bg = parseColor(cs.backgroundColor)
      const img = cs.backgroundImage && cs.backgroundImage !== 'none' ? colorsIn(cs.backgroundImage) : []
      if (img.length) layers.push({ multi: img })
      if (bg && bg[3] > 0) layers.push({ multi: [bg] })
      if ((bg && bg[3] >= 1) || (img.length && img.every((c) => c[3] >= 1))) break
    }
    let result = [[255, 255, 255, 1]]
    const rootBg = parseColor(getComputedStyle(document.documentElement).backgroundColor)
    if (rootBg && rootBg[3] > 0) result = [over(rootBg, [255, 255, 255, 1])]
    for (let i = layers.length - 1; i >= 0; i--) {
      const next = []
      for (const top of layers[i].multi) for (const b of result) next.push(over(top, b))
      result = next
    }
    return result
  }
  function visible(el) {
    const r = el.getBoundingClientRect(); if (r.width < 1 || r.height < 1) return false
    const cs = getComputedStyle(el); if (cs.visibility === 'hidden' || cs.display === 'none') return false
    for (let e = el; e; e = e.parentElement) { if (getComputedStyle(e).opacity === '0') return false }
    if (el.closest('[aria-hidden="true"]') && !el.closest('[aria-hidden="true"]').contains(document.activeElement)) return true
    return true
  }
  function effOpacity(el) { let o = 1; for (let e = el; e; e = e.parentElement) o *= +getComputedStyle(e).opacity; return o }
  function desc(el) {
    const cls = el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.') : ''
    return el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + cls
  }
  function contrast(root) {
    root = root || document.body
    const fails = []; let n = 0; let low = { r: 99 }
    const els = [root, ...root.querySelectorAll('*')]
    for (const el of els) {
      if (/^(SCRIPT|STYLE|svg|path)$/i.test(el.tagName)) continue
      const hasText = [...el.childNodes].some((c) => c.nodeType === 3 && /\S/.test(c.textContent))
      if (!hasText || !visible(el)) continue
      if (el.closest('[hidden]')) continue
      const cs = getComputedStyle(el)
      const fg = parseColor(cs.color); if (!fg) continue
      const inactive = !!el.closest('[aria-disabled="true"],:disabled')
      const op = effOpacity(el)
      const gs = grounds(el)
      let worst = 99
      for (const g of gs) { const f = over([fg[0], fg[1], fg[2], fg[3] * op], g); worst = Math.min(worst, ratio(f, g)) }
      const size = parseFloat(cs.fontSize), weight = +cs.fontWeight || 400
      const large = size >= 24 || (size >= 18.66 && weight >= 700)
      const need = large ? 3 : 4.5
      n++
      if (!inactive && worst < low.r) low = { r: +worst.toFixed(2), el: desc(el), text: el.textContent.trim().slice(0, 50) }
      if (worst < need) fails.push({ r: +worst.toFixed(2), need, el: desc(el), text: el.textContent.trim().replace(/\s+/g, ' ').slice(0, 60), inactive, color: cs.color, opacity: +op.toFixed(2) })
    }
    return { n, low, fails: fails.slice(0, 30), failCount: fails.length, failActive: fails.filter((f) => !f.inactive).length }
  }
  // 1.4.11: the boundary of a text field, and the focus ring against its ground
  function nonText(root) {
    root = root || document.body
    const out = []
    for (const el of root.querySelectorAll('input:not([type=radio]):not([type=checkbox]):not([type=hidden]),select,textarea')) {
      if (!visible(el) || el.closest('[hidden]')) continue
      const cs = getComputedStyle(el)
      const ground = grounds(el.parentElement)
      const bg = parseColor(cs.backgroundColor)
      const bw = parseFloat(cs.borderTopWidth) + parseFloat(cs.borderBottomWidth) + parseFloat(cs.borderLeftWidth)
      const bc = parseColor(cs.borderBottomColor)
      let bRatio = 0, fillRatio = 0
      for (const g of ground) {
        if (bw > 0 && bc) bRatio = Math.max(bRatio, ratio(over(bc, bg && bg[3] ? over(bg, g) : g), g))
        if (bg && bg[3] > 0) fillRatio = Math.max(fillRatio, ratio(over(bg, g), g))
      }
      out.push({ el: desc(el), border: cs.borderBottom, bg: cs.backgroundColor, borderVsGround: +bRatio.toFixed(2), fillVsGround: +fillRatio.toFixed(2) })
    }
    return out
  }
  function overflow(root) {
    root = root || document.body
    const W = innerWidth
    const doc = document.documentElement.scrollWidth
    const wide = [], clipped = []
    for (const el of root.querySelectorAll('*')) {
      if (el.closest('[hidden]') || !visible(el)) continue
      const r = el.getBoundingClientRect()
      if (r.right > W + 1 && !el.closest('pre,[data-scroll]')) {
        let sc = false
        for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) { const o = getComputedStyle(p).overflowX; if (/auto|scroll/.test(o)) { sc = true; break } }
        wide.push({ el: desc(el), right: Math.round(r.right), inScroller: sc, text: el.textContent.trim().slice(0, 40) })
      }
      const cs = getComputedStyle(el)
      if (/hidden|clip/.test(cs.overflowX + cs.overflowY + cs.textOverflow) && [...el.childNodes].some((c) => c.nodeType === 3 && /\S/.test(c.textContent))) {
        if (el.scrollWidth > el.clientWidth + 1 || el.scrollHeight > el.clientHeight + 2) clipped.push({ el: desc(el), sw: el.scrollWidth, cw: el.clientWidth, sh: el.scrollHeight, ch: el.clientHeight, text: el.textContent.trim().slice(0, 40) })
      }
    }
    // a closed <select> clips its chosen option's text
    const selects = [...root.querySelectorAll('select')].filter((s) => visible(s) && !s.closest('[hidden]')).map((s) => {
      const t = s.options[s.selectedIndex]?.textContent.trim() || ''
      const c = document.createElement('span'); const cs = getComputedStyle(s); c.style.font = cs.font; c.style.position = 'absolute'; c.style.whiteSpace = 'nowrap'; c.textContent = t; document.body.appendChild(c)
      const tw = c.getBoundingClientRect().width; c.remove()
      return { el: desc(s), width: Math.round(s.getBoundingClientRect().width), textWidth: Math.round(tw), clipped: tw > s.getBoundingClientRect().width - 30, chosen: t.slice(0, 60) }
    })
    return { W, docScrollWidth: doc, docOverflow: doc > W, wide: wide.slice(0, 8), wideCount: wide.filter((w) => !w.inScroller).length, clipped: clipped.slice(0, 8), selects }
  }
  const FOC = 'a[href],button,input:not([type=hidden]),select,textarea,summary,[tabindex]:not([tabindex="-1"])'
  function targets(root) {
    root = root || document.body
    const ts = [...root.querySelectorAll(FOC)].filter((e) => visible(e) && !e.closest('[hidden]') && !e.disabled)
    const rects = ts.map((e) => e.getBoundingClientRect())
    const small = []
    ts.forEach((e, i) => {
      const r = rects[i]
      if (r.width >= 24 && r.height >= 24) return
      // inline exception: a link inside a sentence
      const p = e.parentElement
      const inline = e.tagName === 'A' && getComputedStyle(e).display === 'inline' && p && [...p.childNodes].some((c) => c !== e && c.nodeType === 3 && /\w/.test(c.textContent))
      const cx = r.left + r.width / 2, cy = r.top + r.height / 2
      let spaced = true
      ts.forEach((o, j) => {
        if (j === i || o.contains(e) || e.contains(o)) return
        const q = rects[j]
        const qs = q.width < 24 || q.height < 24
        if (qs) { const dx = (q.left + q.width / 2) - cx, dy = (q.top + q.height / 2) - cy; if (Math.hypot(dx, dy) < 24) spaced = false }
        else { const dx = Math.max(q.left - cx, 0, cx - q.right), dy = Math.max(q.top - cy, 0, cy - q.bottom); if (Math.hypot(dx, dy) < 12) spaced = false }
      })
      small.push({ el: desc(e), text: (e.textContent || e.value || '').trim().slice(0, 40), w: Math.round(r.width), h: Math.round(r.height), inline, spaced, fails: !inline && !spaced })
    })
    return { count: ts.length, small, fails: small.filter((s) => s.fails) }
  }
  function name(el) {
    if (!el) return ''
    const lb = el.getAttribute('aria-labelledby'); if (lb) return lb.split(/\s+/).map((i) => document.getElementById(i)?.textContent || '').join(' ').replace(/\s+/g, ' ').trim()
    if (el.getAttribute('aria-label')) return el.getAttribute('aria-label')
    if (el.labels && el.labels[0]) return el.labels[0].textContent.replace(/\s+/g, ' ').trim()
    return (el.innerText || el.textContent || '').replace(/\s+/g, ' ').trim()
  }
  function focusInfo(root) {
    const el = document.activeElement
    if (!el || el === document.body) return { body: true }
    const r = el.getBoundingClientRect()
    const cs = getComputedStyle(el)
    let ring = cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) >= 2
    let ringColor = cs.outlineColor
    if (!ring && el.matches(':focus-within')) { /* datetime parts */ }
    const cx = Math.min(Math.max(r.left + r.width / 2, 0), innerWidth - 1), cy = Math.min(Math.max(r.top + r.height / 2, 0), innerHeight - 1)
    const hit = document.elementFromPoint(cx, cy)
    const covered = !!hit && !(el === hit || el.contains(hit) || hit.contains(el) || (el.labels && [...el.labels].some((l) => l.contains(hit))))
    const inView = r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth
    let ringRatio = null
    if (ring) { const c = parseColor(ringColor); const g = grounds(el.parentElement); ringRatio = +Math.min(...g.map((x) => ratio(c, x))).toFixed(2) }
    return { el: desc(el), name: name(el).slice(0, 90), w: Math.round(r.width), h: Math.round(r.height), ring, ringRatio, covered, coveredBy: covered && hit ? desc(hit) : null, inView, inRoot: root ? root.contains(el) : true }
  }
  return { contrast, nonText, overflow, targets, focusInfo, name }
})()
