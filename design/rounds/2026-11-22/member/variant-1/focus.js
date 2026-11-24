// The one script of the prototype. Where the product moves focus without a
// new page (the report page's results, the emergency answer's heading), it
// moves focus once, on load, to the element marked data-focus. Every page is
// whole and usable without it.
(function () {
  var el = document.querySelector('[data-focus]')
  if (!el) return
  if (!el.hasAttribute('tabindex')) el.setAttribute('tabindex', '-1')
  el.focus()
})()
