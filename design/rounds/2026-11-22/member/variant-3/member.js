// The little script these pages carry. Every page is whole without it (A-15): it only
// moves focus where the product moves it, copies her link (R-17), says an empty field
// in words instead of a browser bubble, and lets a reader hide the register's notes.
// It keeps nothing: no storage, no cookie, nothing sent anywhere (TR-12).
(function () {
  'use strict'
  var doc = document

  // 1. A result that arrives as a new page: focus rests on it, as the product's
  //    single-page report form moves focus to its result (web/src/ReportPage.tsx:175-179).
  //    (?kbd, the prototype's own check, starts from the top of the page instead.)
  var target = doc.querySelector('[data-focus-on-load]')
  if (target && !location.hash && !/[?&]kbd\b/.test(location.search)) {
    if (!target.hasAttribute('tabindex')) target.setAttribute('tabindex', '-1')
    target.focus({ preventScroll: false })
  }

  // 2. Her link, copied for her (R-17: a control that collects nothing).
  var copy = doc.querySelector('[data-copy]')
  var link = doc.querySelector('[data-receipt-link]')
  var said = doc.querySelector('[data-copy-said]')
  if (copy && link && navigator.clipboard) {
    copy.hidden = false
    copy.addEventListener('click', function () {
      navigator.clipboard.writeText(link.href).then(function () {
        said.textContent = said.getAttribute('data-ok')
      }, function () {
        said.textContent = said.getAttribute('data-no')
      })
    })
  }

  // 3. An empty field is said in words, tied to the field, and nothing is sent.
  Array.prototype.forEach.call(doc.querySelectorAll('form[data-needs-words]'), function (form) {
    form.setAttribute('novalidate', '')
    var field = form.querySelector('textarea')
    var err = form.querySelector('[data-empty-error]')
    form.addEventListener('submit', function (ev) {
      if (field && err && !field.value.trim()) {
        ev.preventDefault()
        err.hidden = false
        field.setAttribute('aria-invalid', 'true')
        var by = (field.getAttribute('aria-describedby') || '').split(/\s+/).filter(Boolean)
        if (by.indexOf(err.id) < 0) by.unshift(err.id)
        field.setAttribute('aria-describedby', by.join(' '))
        field.focus()
      }
    })
    if (field && err) {
      field.addEventListener('input', function () {
        if (field.value.trim() && !err.hidden) { err.hidden = true; field.removeAttribute('aria-invalid') }
      })
    }
  })

  // 4. The prototype only: show the member page without the register's notes (?clean).
  if (/[?&]clean\b/.test(location.search)) doc.body.classList.add('clean')
})()
