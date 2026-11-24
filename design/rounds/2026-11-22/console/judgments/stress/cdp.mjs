// A small DevTools-protocol driver for the one-process headless shell (copied from tools/browser-drive-proof.mjs and extended).
import { spawn } from 'node:child_process'
import { readFileSync, existsSync, mkdirSync, rmSync } from 'node:fs'
import { setTimeout as sleep } from 'node:timers/promises'

export const SHELL = '[home]'
export const AXE = readFileSync('[home]', 'utf8')

export async function startEngine(tag) {
  const profile = `${process.env.TMPDIR}/judge-stress-${tag}-${process.pid}`
  mkdirSync(profile, { recursive: true })
  const child = spawn(SHELL, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--allow-file-access-from-files', 'about:blank'],
    { env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: ['ignore', 'ignore', 'pipe'] })
  let err = ''; child.stderr.on('data', d => { err += d })
  let port
  for (let i = 0; i < 150 && !port; i++) { await sleep(100); const f = `${profile}/DevToolsActivePort`; if (existsSync(f)) port = readFileSync(f, 'utf8').split('\n')[0] }
  if (!port) { child.kill(); throw new Error('NO DEBUG PORT ' + err.slice(0, 400)) }
  const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
  const ws = new WebSocket(targets.find(t => t.type === 'page').webSocketDebuggerUrl)
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej })
  let id = 0; const waiters = new Map(); const listeners = []
  ws.onmessage = m => {
    const d = JSON.parse(m.data)
    if (d.id && waiters.has(d.id)) { waiters.get(d.id)(d); waiters.delete(d.id) }
    else if (d.method) for (const l of listeners) l(d)
  }
  const send = (method, params = {}) => new Promise(res => { const i = ++id; waiters.set(i, res); ws.send(JSON.stringify({ id: i, method, params })) })
  const evalJs = async (expr) => {
    const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true })
    if (r.result?.exceptionDetails) return { __error: r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text }
    return r.result?.result?.value
  }
  const waitEvent = (names, ms) => new Promise(res => {
    const t = setTimeout(() => { const k = listeners.indexOf(f); if (k >= 0) listeners.splice(k, 1); res(null) }, ms)
    const f = d => { if (names.includes(d.method)) { clearTimeout(t); const k = listeners.indexOf(f); if (k >= 0) listeners.splice(k, 1); res(d) } }
    listeners.push(f)
  })
  await send('Page.enable')
  await send('Runtime.enable')
  const engine = {
    send, evalJs, waitEvent,
    async width(w, h = 800) { await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: false }) },
    async scheme(s) { await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: s }] }) },
    async go(url, settle = 250) {
      const ev = waitEvent(['Page.loadEventFired', 'Page.navigatedWithinDocument'], 8000)
      await send('Page.navigate', { url })
      await ev
      await sleep(settle)
    },
    async reload(settle = 250) { const ev = waitEvent(['Page.loadEventFired'], 8000); await send('Page.reload', { ignoreCache: true }); await ev; await sleep(settle) },
    async key(key, code, vk, type = 'both', extra = {}) {
      const base = { key, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: vk, ...extra }
      if (key === 'Enter') base.text = '\r'
      if (key === ' ') base.text = ' '
      if (type === 'both' || type === 'down') await send('Input.dispatchKeyEvent', { type: key.length === 1 || key === 'Enter' ? 'keyDown' : 'rawKeyDown', ...base })
      if (type === 'both' || type === 'up') await send('Input.dispatchKeyEvent', { type: 'keyUp', ...base, text: undefined })
    },
    async tab(shift = false) { await engine.key('Tab', 'Tab', 9, 'both', shift ? { modifiers: 8 } : {}) },
    async type(text) { await send('Input.insertText', { text }) },
    async mouse(type, x, y, buttons = 1) { await send('Input.dispatchMouseEvent', { type, x, y, button: 'left', buttons, clickCount: 1 }) },
    async axe(context = 'document') {
      const has = await evalJs('typeof axe')
      if (has !== 'object') await evalJs(AXE + '; 0')
      return evalJs(`axe.run(${context}, { runOnly: { type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa'] }, resultTypes: ['violations','incomplete'] }).then(r => ({
        violations: r.violations.map(v => ({ id: v.id, impact: v.impact, nodes: v.nodes.map(n => ({ target: n.target.join(' '), frame: (document.querySelector(n.target[0])?.closest('[data-inv]')?.getAttribute('data-inv')) || null, html: n.html.slice(0, 160), summary: (n.failureSummary||'').slice(0, 240) })) })),
        incomplete: r.incomplete.map(v => ({ id: v.id, n: v.nodes.length }))
      }))`)
    },
    async shot(path, { quality = 40, maxH = 14000, clip = null } = {}) {
      let c = clip
      if (!c) {
        const m = await send('Page.getLayoutMetrics')
        const cs = m.result.cssContentSize || m.result.contentSize
        c = { x: 0, y: 0, width: Math.ceil(cs.width), height: Math.min(Math.ceil(cs.height), maxH) }
      }
      c = { ...c, height: Math.min(c.height, maxH), scale: 1 }
      const r = await send('Page.captureScreenshot', { format: 'jpeg', quality, clip: c, captureBeyondViewport: true })
      if (r.result?.data) { (await import('node:fs')).writeFileSync(path, Buffer.from(r.result.data, 'base64')); return true }
      return false
    },
    async close() { try { ws.close() } catch {} child.kill('SIGKILL'); await sleep(300); try { rmSync(profile, { recursive: true, force: true }) } catch {} }
  }
  return engine
}

// Page-side helpers, injected once per document.
export const HELPERS = `
window.__j = {
  vis(e){ if(!e) return false; const r=e.getBoundingClientRect(); const cs=getComputedStyle(e); return r.width>0 && r.height>0 && cs.visibility!=='hidden' && cs.display!=='none' },
  name(e){ if(!e) return ''; let n = e.getAttribute('aria-label') || '';
    if(!n && e.getAttribute('aria-labelledby')) n = e.getAttribute('aria-labelledby').split(/\\s+/).map(i=>document.getElementById(i)?.textContent||'').join(' ');
    if(!n && e.labels && e.labels.length) n = [...e.labels].map(l=>l.textContent).join(' ');
    if(!n) n = e.textContent || e.value || '';
    return n.replace(/\\s+/g,' ').trim().slice(0,160) },
  desc(e){ const d=e.getAttribute('aria-describedby'); if(!d) return ''; return d.split(/\\s+/).map(i=>document.getElementById(i)?.textContent||'').join(' | ').replace(/\\s+/g,' ').trim().slice(0,400) },
  focusInfo(){ const e=document.activeElement; if(!e||e===document.body) return {tag:'BODY'};
    const r=e.getBoundingClientRect(); const cs=getComputedStyle(e); const p=e.parentElement?getComputedStyle(e.parentElement):null;
    const ring = (cs.outlineStyle!=='none' && parseFloat(cs.outlineWidth)>=2) || (cs.boxShadow && cs.boxShadow!=='none') || (p && p.outlineStyle!=='none' && parseFloat(p.outlineWidth)>=2);
    const inView = r.bottom>0 && r.top<innerHeight && r.right>0 && r.left<innerWidth;
    let covered=false, by='';
    if(inView){ const cx=Math.min(Math.max(r.left+r.width/2,0),innerWidth-1), cy=Math.min(Math.max(r.top+Math.min(r.height/2,10),0),innerHeight-1);
      const h=document.elementFromPoint(cx,cy);
      if(h && !(h===e||e.contains(h)||h.contains(e)||(h.tagName==='LABEL'&&(h.control===e)))){ covered=true; by=h.tagName+'.'+(h.className||'') } }
    return { tag:e.tagName, type:e.type||'', id:e.id||'', name:__j.name(e).slice(0,90), frame:e.closest('[data-inv]')?.getAttribute('data-inv')||null,
      ring, outline: cs.outlineStyle+' '+cs.outlineWidth+' off '+cs.outlineOffset, inView, covered, by, w:Math.round(r.width), h:Math.round(r.height),
      ariaDisabled: e.getAttribute('aria-disabled'), disabled: !!e.disabled, ceremony: e.getAttribute('data-ceremony') } },
  controls(root){ const sel='a[href],button,input,select,textarea,summary,[tabindex]';
    return [...root.querySelectorAll(sel)].filter(__j.vis).map(e=>{ const r=e.getBoundingClientRect(); return {
      tag:e.tagName, type:e.type||'', id:e.id||'', name:__j.name(e), desc:__j.desc(e), value:(e.value!==undefined && e.tagName!=='BUTTON')?String(e.value).slice(0,200):undefined,
      checked:e.checked||undefined, ariaDisabled:e.getAttribute('aria-disabled'), disabled:!!e.disabled, readOnly:!!e.readOnly, ceremony:e.getAttribute('data-ceremony'),
      tabindex:e.getAttribute('tabindex'), w:Math.round(r.width), h:Math.round(r.height), inlineText: getComputedStyle(e).display==='inline' } }) },
  _cv: null,
  rgba(str){ if(!__j._cv){ const c=document.createElement('canvas'); c.width=c.height=1; __j._cv=c.getContext('2d',{willReadFrequently:true}) }
    const x=__j._cv; x.clearRect(0,0,1,1); x.fillStyle='rgba(0,0,0,0)'; x.fillStyle=str; x.fillRect(0,0,1,1); const d=x.getImageData(0,0,1,1).data; return [d[0],d[1],d[2],d[3]/255] },
  over(top,bot){ const a=top[3]; return [top[0]*a+bot[0]*(1-a), top[1]*a+bot[1]*(1-a), top[2]*a+bot[2]*(1-a), 1] },
  lum(c){ const f=v=>{v/=255; return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)}; return 0.2126*f(c[0])+0.7152*f(c[1])+0.0722*f(c[2]) },
  ratio(a,b){ const A=__j.lum(a), B=__j.lum(b); return (Math.max(A,B)+0.05)/(Math.min(A,B)+0.05) },
  stops(img){ const out=[]; const re=/(rgba?\\([^)]*\\)|color\\([^)]*\\)|oklch\\([^)]*\\)|oklab\\([^)]*\\)|lab\\([^)]*\\)|lch\\([^)]*\\)|hsla?\\([^)]*\\)|#[0-9a-fA-F]{3,8})/g; let m; while((m=re.exec(img))) out.push(__j.rgba(m[1])); return out },
  grounds(e){ // every candidate ground under e: layers from e upward until an opaque colour
    let layers=[]; for(let a=e;a;a=a.parentElement){ const cs=getComputedStyle(a); const g=cs.backgroundImage&&cs.backgroundImage!=='none'?__j.stops(cs.backgroundImage):[]; const c=__j.rgba(cs.backgroundColor);
      layers.push({g,c}); if(c[3]>=0.999 || g.some(s=>s[3]>=0.999)) break }
    let bases=[[255,255,255,1]]; // page default under everything
    for(let i=layers.length-1;i>=0;i--){ const L=layers[i]; let nb=bases.map(b=>L.c[3]>0?__j.over(L.c,b):b); if(L.g.length){ const gg=[]; for(const b of nb) for(const s of L.g) gg.push(__j.over(s,b)); nb=gg } bases=nb }
    return bases },
  contrast(root){ const res={n:0, fails:[], min:99};
    const walker=document.createTreeWalker(root, NodeFilter.SHOW_TEXT); const seen=new Set();
    while(walker.nextNode()){ const t=walker.currentNode; if(!t.textContent.trim()) continue; const e=t.parentElement; if(!e||seen.has(e)||!__j.vis(e)) continue; seen.add(e);
      const cs=getComputedStyle(e); if(parseFloat(cs.opacity)===0) continue; let col=__j.rgba(cs.color);
      let op=1; for(let a=e;a;a=a.parentElement){ op*=parseFloat(getComputedStyle(a).opacity) }
      const size=parseFloat(cs.fontSize), bold=parseInt(cs.fontWeight)>=700; const large= size>=24 || (bold && size>=18.66);
      const need= large?3:4.5; let worst=99;
      for(const g of __j.grounds(e)){ const c=__j.over([col[0],col[1],col[2],col[3]*op], g); const r=__j.ratio(c,g); if(r<worst) worst=r }
      res.n++; if(worst<res.min) res.min=+worst.toFixed(2);
      if(worst<need) res.fails.push({text:t.textContent.trim().slice(0,50), cls:String(e.className).slice(0,40), ratio:+worst.toFixed(2), need, opacity:+op.toFixed(2), disabledish: !!e.closest('[aria-disabled="true"],[disabled]')}) }
    res.fails=res.fails.slice(0,12); return res },
  overflow(root){ const vw=document.documentElement.clientWidth; const out=[];
    for(const e of root.querySelectorAll('*')){ if(!__j.vis(e)) continue; const r=e.getBoundingClientRect(); if(r.right>vw+1){
      let clipped=false; for(let a=e.parentElement;a&&a!==document.body;a=a.parentElement){ const o=getComputedStyle(a).overflowX; if(o!=='visible'){ clipped=true; break } }
      out.push({tag:e.tagName, cls:String(e.className).slice(0,40), right:Math.round(r.right), clippedByScroller:clipped, text:(e.textContent||'').trim().slice(0,50)}) } }
    return { docScroll: document.documentElement.scrollWidth, vw, n: out.length, sample: out.slice(0,6) } }
};
0`
