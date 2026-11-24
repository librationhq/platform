// Sweep every frame of one variant at 1280, 640 and 320 CSS px in the one-process headless shell:
// axe-core (wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa; contrast included), overflow, target sizes,
// the keyboard path (every Tab stop: ring, in view, covered), what survives at each width, a screenshot,
// and at 1280 the frame's visible text and controls for reading.
import { readFileSync, readdirSync, writeFileSync, appendFileSync, mkdirSync } from 'node:fs'
import { startEngine, HELPERS } from './cdp.mjs'
import { setTimeout as sleep } from 'node:timers/promises'

const ROOT = '[scratch]/design/console'
const OUT = `${ROOT}/judgments/stress`
const v = process.argv[2]
const only = process.argv[3] ? new RegExp(process.argv[3]) : null
const VDIR = `${ROOT}/variant-${v}`
const brief = readFileSync(`${ROOT}/BRIEF.md`, 'utf8')
const json = brief.split('<!-- FRAMES:BEGIN -->')[1].split('<!-- FRAMES:END -->')[0].replace(/```json|```/g, '')
const items = JSON.parse(json).items
const frames = Object.entries(items).flatMap(([k, o]) => o.states.map(s => `${k}/${s}`)).filter(f => !only || only.test(f))
const widths = [1280, 640, 320, 'L1280']
const px = w => typeof w === 'string' ? 1280 : w
const light = w => typeof w === 'string'
mkdirSync(`${OUT}/shots/v${v}`, { recursive: true })
const dataFile = `${OUT}/data/v${v}${only ? '-partial' : ''}.jsonl`
writeFileSync(dataFile, '')

// Map each frame to a URL (and whether the page holds many frames at once).
const htmls = readdirSync(VDIR).filter(f => f.endsWith('.html') && f !== 'states.html')
const where = {}
for (const f of htmls) { const t = readFileSync(`${VDIR}/${f}`, 'utf8'); for (const m of t.matchAll(/data-inv="([^"]+)"/g)) (where[m[1]] ||= []).push(f) }
function urlFor(frame) {
  const files = where[frame] || []
  const file = v === '3' ? (files.find(f => f !== 'index.html') || files[0]) : files[0]
  if (!file) return null
  if (v === '1') return { url: `file://${VDIR}/${file}#${frame.replace('/', '--')}`, file, many: false }
  if (v === '2') return { url: `file://${VDIR}/${file}`, file, many: true }
  return { url: `file://${VDIR}/${file}`, file, many: false }
}

const perFrameJs = (frame, width) => `(() => {
  const s = document.querySelector('[data-inv="${frame}"]'); if (!s) return { missing: true };
  const r = s.getBoundingClientRect();
  const txt = s.innerText || '';
  const res = { rect: { y: Math.round(r.top + scrollY), h: Math.round(r.height), w: Math.round(r.width) },
    overflow: __j.overflow(s),
    seen: { dean: /Dean Rivera/.test(txt), draftMark: /DRAFT, not locked/.test(txt), sandbox: /SANDBOX/.test(document.body.innerText), safety: /911/.test(document.body.innerText) },
    contrast: __j.contrast(s),
    small: __j.controls(s).filter(c => (c.w < 24 || c.h < 24) && !c.inlineText).map(c => ({ tag: c.tag, name: c.name.slice(0,50), w: c.w, h: c.h })) };
  if ('${width}' === '1280') { res.text = txt.slice(0, 30000); res.controls = __j.controls(s); res.focusAfter = s.getAttribute('data-focus-after') || s.closest('[data-focus-after]')?.getAttribute('data-focus-after') || null; }
  return res })()`

async function tabWalk(e, cap) {
  await e.evalJs(`(() => { const t=document.createElement('a'); t.href='#__js'; t.id='__judge_start'; t.textContent='.'; t.style.cssText='position:absolute;top:0;left:0;width:1px;height:1px;overflow:hidden'; document.body.prepend(t); t.focus(); return 1 })()`)
  const stops = []
  for (let i = 0; i < cap; i++) {
    await e.tab()
    const f = await e.evalJs('__j.focusInfo()')
    if (!f || f.tag === 'BODY' || f.id === '__judge_start') break
    stops.push(f)
  }
  await e.evalJs(`document.getElementById('__judge_start')?.remove(); 1`)
  return stops
}

const e = await startEngine(`v${v}`)
const t0 = Date.now()
try {
  if (v === '2') {
    // Many frames per page: one axe run and one Tab walk per page per width, attributed to frames.
    const pages = [...new Set(frames.map(f => urlFor(f)?.file).filter(Boolean))]
    for (const page of pages) {
      const pf = frames.filter(f => urlFor(f)?.file === page)
      for (const w of widths) {
        await e.width(px(w)); await e.scheme(light(w) ? 'light' : 'dark')
        await e.go('about:blank', 50)
        await e.go(`file://${VDIR}/${page}`, 600)
        await e.evalJs(HELPERS)
        const arrival = await e.evalJs('__j.focusInfo()')
        const axe = await e.axe('document')
        const stops = light(w) ? [] : await tabWalk(e, 3000)
        await e.evalJs('scrollTo(0,0); 0')
        for (const f of pf) {
          const r = await e.evalJs(perFrameJs(f, w))
          const viol = (axe.violations || []).map(x => ({ id: x.id, nodes: x.nodes.filter(n => n.frame === f) })).filter(x => x.nodes.length)
          const fstops = stops.filter(s => s.frame === f)
          const name = f.replace('/', '--')
          let shot = false
          if (!light(w) && r && !r.missing && r.rect.h > 0) shot = await e.shot(`${OUT}/shots/v${v}/${name}--${w}.jpg`, { clip: { x: 0, y: Math.max(0, r.rect.y - 8), width: w, height: r.rect.h + 16 } })
          appendFileSync(dataFile, JSON.stringify({ v, frame: f, width: w, url: `${page}#${f}`, arrival, axeViolations: viol, axeIncomplete: axe.incomplete, stops: fstops, ...r, shot }) + '\n')
        }
        appendFileSync(dataFile, JSON.stringify({ v, page, width: w, pageLevel: true, totalStops: stops.length, docScroll: await e.evalJs('document.documentElement.scrollWidth'), vw: w, outsideFrames: (axe.violations || []).map(x => ({ id: x.id, nodes: x.nodes.filter(n => !n.frame) })).filter(x => x.nodes.length), stopsOutsideFrames: stops.filter(s => !s.frame).length }) + '\n')
        console.log(`v2 ${page} ${w} done ${(Date.now() - t0) / 1000}s`)
      }
    }
  } else {
    for (const f of frames) {
      const u = urlFor(f)
      if (!u) { appendFileSync(dataFile, JSON.stringify({ v, frame: f, missingFile: true }) + '\n'); continue }
      for (const w of widths) {
        await e.width(px(w)); await e.scheme(light(w) ? 'light' : 'dark')
        await e.go('about:blank', 30)
        await e.go(u.url, 350)
        await e.evalJs(HELPERS)
        const arrival = await e.evalJs('__j.focusInfo()')
        const axe = await e.axe('document')
        const r = await e.evalJs(perFrameJs(f, w))
        const stops = light(w) ? [] : await tabWalk(e, 250)
        await e.evalJs('scrollTo(0,0); 0')
        const name = f.replace('/', '--')
        const shot = light(w) ? false : await e.shot(`${OUT}/shots/v${v}/${name}--${w}.jpg`)
        const viol = (axe.violations || []).map(x => ({ id: x.id, nodes: x.nodes.map(n => ({ ...n, inFrame: n.frame === f })) }))
        appendFileSync(dataFile, JSON.stringify({ v, frame: f, width: w, url: u.url.replace(`file://${VDIR}/`, ''), arrival, axeViolations: viol, axeIncomplete: axe.incomplete, stops, ...r, shot }) + '\n')
      }
      if (frames.indexOf(f) % 20 === 0) console.log(`v${v} ${f} ${(Date.now() - t0) / 1000}s`)
    }
  }
} catch (err) { console.log('ERROR', err.stack) } finally { await e.close() }
console.log(`v${v} finished ${(Date.now() - t0) / 1000}s`)
