/* hold.js — the hold-to-sign ceremony, as Escalations.tsx builds it, for every
   [data-ceremony="hold"] on a page: pointer-hold or Space-hold for 900ms
   (HOLD_MS); Enter is swallowed; release, leaving the button, cancel or blur
   stops it and nothing is sent. An aria-disabled hold does nothing.
   R-29: when its latch is on, one press starts the ring, the ring fills on its
   own over the same 900ms, and a second, separate press commits; Escape, Tab
   or a click elsewhere stops it. */
(function (G) {
  'use strict'
  const HOLD_MS = 900
  const timers = new Map()
  const full = new Set()
  function say(btn, words) {
    const root = btn.closest('[data-act-root]') || btn.parentElement
    let s = root.querySelector(':scope > [data-holdsay]')
    if (!s) { s = document.createElement('p'); s.className = 'escmeta'; s.setAttribute('role', 'status'); s.setAttribute('data-holdsay', ''); root.appendChild(s) }
    s.textContent = words
  }
  function stop(btn) {
    const k = btn.getAttribute('data-hold')
    if (timers.has(k)) { clearTimeout(timers.get(k)); timers.delete(k) }
    full.delete(k)
    btn.classList.remove('holding')
  }
  function start(btn, onCommit) {
    const k = btn.getAttribute('data-hold')
    if (btn.getAttribute('aria-disabled') === 'true' || timers.has(k)) return
    const latched = btn.hasAttribute('data-latched')
    btn.classList.add('holding')
    timers.set(k, setTimeout(() => {
      timers.delete(k)
      if (latched) { full.add(k); say(btn, 'The ring is full. Press the hold once more to commit; Escape, Tab or a click elsewhere stops it.'); return }
      btn.classList.remove('holding')
      onCommit(k, btn)
    }, HOLD_MS))
  }
  function wire(doc, onCommit) {
    doc.addEventListener('pointerdown', (e) => {
      const b = e.target.closest('[data-ceremony="hold"]')
      document.querySelectorAll('[data-ceremony="hold"].holding').forEach((h) => { if (h !== b && h.hasAttribute('data-latched')) stop(h) })
      if (!b || b.hasAttribute('data-latched')) return
      start(b, onCommit)
    })
    for (const t of ['pointerup', 'pointerleave', 'pointercancel']) {
      doc.addEventListener(t, (e) => { const b = e.target.closest && e.target.closest('[data-ceremony="hold"]'); if (b && !b.hasAttribute('data-latched')) stop(b) }, true)
    }
    doc.addEventListener('click', (e) => {
      const b = e.target.closest('[data-ceremony="hold"]')
      if (!b || !b.hasAttribute('data-latched')) return
      const k = b.getAttribute('data-hold')
      if (full.has(k)) { stop(b); onCommit(k, b) } else if (!timers.has(k)) start(b, onCommit)
    })
    doc.addEventListener('keydown', (e) => {
      const b = e.target.closest && e.target.closest('[data-ceremony="hold"]')
      if (e.key === 'Escape') { document.querySelectorAll('[data-ceremony="hold"].holding').forEach(stop); return }
      if (!b) return
      if (b.hasAttribute('data-latched')) return // its click handles Enter and Space alike
      if (e.key === 'Enter') { e.preventDefault(); return }
      if (e.key === ' ') { e.preventDefault(); if (!e.repeat) start(b, onCommit) }
    })
    doc.addEventListener('keyup', (e) => { const b = e.target.closest && e.target.closest('[data-ceremony="hold"]'); if (b && e.key === ' ' && !b.hasAttribute('data-latched')) stop(b) })
    doc.addEventListener('focusout', (e) => { const b = e.target.closest && e.target.closest('[data-ceremony="hold"]'); if (b) stop(b) })
  }
  G.HOLD = { wire, stop, say, HOLD_MS }
})(window)
