import { launch } from './cdp.mjs'
const b = await launch()
try {
  await b.go('file:///tmp/claude-501/posttest/a.html')
  await b.evalJs("document.getElementById('b').click()")
  await new Promise(r=>setTimeout(r,800))
  console.log('after POST:', await b.evalJs('document.title + " " + location.href'))
} finally { await b.close() }
