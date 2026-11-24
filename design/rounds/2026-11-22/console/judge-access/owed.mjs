import fs from 'node:fs'; import { createRequire } from 'node:module'
const require = createRequire('[home]'); const { JSDOM, VirtualConsole } = require('jsdom')
for (const [file, inv] of [['../variant-1/appeal-room.html', 'AP-4/done-wrong'], ['../variant-2/frames-appeals.html', 'AP-4/done-wrong'], ['../variant-3/AP-4--done-wrong.html', 'AP-4/done-wrong']]) {
  const d = new JSDOM(fs.readFileSync(file, 'utf8'), { virtualConsole: new VirtualConsole() }).window.document
  const s = d.querySelector(`section[data-inv="${inv}"]`); const t = d.getElementById(s.getAttribute('data-focus-after'))
  console.log('==', file.split('/')[1], '\n focus target:', t.textContent.replace(/\s+/g, ' ').trim().slice(0, 400))
  const h22 = [...s.querySelectorAll('[data-words="H-22"]')].map((x) => x.textContent.trim().slice(0, 60))
  console.log(' H-22 present:', h22.length, '· inside the focus target:', !!t.querySelector('[data-words="H-22"]') || t.contains(s.querySelector('[data-words="H-22"]')))
  // what follows the focus target in tab order
  const all = [...s.querySelectorAll('a[href],button,input,select,textarea,summary')].filter((x) => !x.closest('[hidden]') && !x.disabled)
  const after = all.filter((x) => t.compareDocumentPosition(x) & 4).slice(0, 3).map((x) => x.tagName + ' «' + x.textContent.replace(/\s+/g, ' ').trim().slice(0, 70) + '»')
  console.log(' next Tab stops after it:', after.join(' → '))
}
