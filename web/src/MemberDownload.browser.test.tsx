// @vitest-environment node
// jsdom cannot reload a page, so what happens when the console does not arrive is held here, in Chromium: the
// button at once, never a reload that nobody asked for, and one press opens the console when it can be had.
import { beforeAll, expect, it } from 'vitest'
import { findChromium } from './a11y.chromium.mjs'
import { builtFiles, withPage } from './MemberDownload.browser.mjs'

let command: string
let files: Map<string, string>
let consoleFile: string
let pageFile: string
beforeAll(async () => {
  const browser = await findChromium()
  if ('error' in browser) throw new Error(`Chromium unavailable for the console's download: ${browser.error}`)
  command = browser.command
  files = await builtFiles()
  const script = (name: string) => [...files.keys()].find((file) => file.startsWith(`/assets/${name}-`) && file.endsWith('.js'))!
  consoleFile = script('ConsoleShell')
  pageFile = script('index')
  expect(consoleFile && pageFile).toBeTruthy()
}, 60_000)

const SIGN_IN = `!!document.querySelector('#root input') && document.title.includes('console')`
const AGAIN = `document.querySelector('#root main:has(a[href="/"]) button')`
const DID_NOT = 'The console didn’t load.', TRYING = 'Trying to load the console again…', STILL = 'The console still didn’t load.'
const WORDS = `document.querySelector('#root main [role="status"]')?.textContent`
// How often the page's own script and the console's were asked for: once for each time the page was loaded.
const loads = (asked: string[]) => [pageFile, consoleFile].map((name) => asked.filter((one) => one === name).length)
const pause = (seconds = 1) => new Promise((resolve) => { setTimeout(resolve, seconds * 1000) })

it('a console file that is missing once gives the button at once, and one press opens the console', async () => {
  let left = 1
  await withPage(command, files, '/console', (name) => name === consoleFile && left-- > 0, async (page) => {
    await page.until(`!!${AGAIN} || (${SIGN_IN})`)
    await pause()
    expect(loads(page.asked)).toEqual([1, 1])
    await page.evaluate(`${AGAIN}.click()`)
    await page.until(SIGN_IN)
    expect(loads(page.asked)).toEqual([2, 2])
  })
}, 60_000)

// Held here because there is no WebKit in this suite: a script that failed as a preload is never asked for again there,
// however often the operator presses. See vite.config.ts.
it('the console\'s script is asked for by its import alone, never by a preload link', async () => {
  await withPage(command, files, '/console', () => false, async (page) => {
    await page.until(SIGN_IN)
    expect(await page.evaluate(`document.querySelectorAll('link[rel~="modulepreload"], link[rel~="preload"]').length`)).toBe(0)
    expect(loads(page.asked)).toEqual([1, 1])
  })
}, 60_000)

it('a console whose style sheet alone stays away opens without it, and no button stands in its place', async () => {
  let asked = 0
  await withPage(command, files, '/console', (name) => /ConsoleShell-.*\.css$/.test(name) && ++asked > 0, async (page) => {
    await page.until(SIGN_IN)
    await pause()
    expect(await page.evaluate(SIGN_IN)).toBe(true)
    expect(asked).toBe(1)
    expect(loads(page.asked)).toEqual([1, 1])
  })
}, 60_000)

it('a console file that stays missing gives the 911 line and a button that asks once for each press', async () => {
  let gone = true
  await withPage(command, files, '/console', (name) => gone && name === consoleFile, async (page) => {
    await page.until(`!!${AGAIN}`)
    await page.until(`${WORDS} === '${DID_NOT}'`)
    expect(await page.evaluate(`!!document.querySelector('a[href="tel:911"]')`)).toBe(true)
    await pause()
    expect(loads(page.asked)).toEqual([1, 1])
    await page.evaluate(`window.pressed = true; ${AGAIN}.click()`)
    await page.until(`!window.pressed && !!${AGAIN}`) // the button of the next page
    await pause()
    expect(await page.evaluate(`!!document.querySelector('a[href="tel:911"]')`)).toBe(true)
    await page.until(`${WORDS} === '${DID_NOT}'`) // a new page, which does not know that somebody has tried before
    expect(loads(page.asked)).toEqual([2, 2])
    gone = false
    await page.evaluate(`${AGAIN}.click()`)
    await page.until(SIGN_IN)
    expect(loads(page.asked)).toEqual([3, 3])
  })
}, 60_000)

// The 911 line stands in this page, and a reload could bring none: not by itself, and not when the operator presses.
it.each([['cut', 1], [true, 1], ['silent', 11]] as const)('a console file that is lost while the page itself cannot be had (%s) leaves the 911 line and the button, pressed or not', async (how, seconds) => {
  let gone: boolean | null = false
  await withPage(command, files, '/console', (name) => {
    if (gone === null) return false
    gone ||= name === consoleFile
    return gone && (name === consoleFile ? 'cut' : name === '/index.html' && how)
  }, async (page) => {
    const asked = () => page.asked.filter((one) => one === '/console').length
    const stands = async () => {
      expect(await page.evaluate(`!!document.querySelector('a[href="tel:911"]') && !!${AGAIN}`)).toBe(true)
      expect(loads(page.asked)[0]).toBe(1)
    }
    await page.until(`!!${AGAIN}`)
    await pause()
    await stands()
    expect(asked()).toBe(1)
    for (let press = 0; press < 2; press++) {
      const before = asked()
      await page.evaluate(`${AGAIN}.click()`)
      await pause()
      expect(asked()).toBeGreaterThan(before) // each press asks; the browser may repeat a question that was cut off
      if (how === 'silent') { // still being asked: a second press starts no second question
        await page.evaluate(`${AGAIN}.click()`)
        await pause()
        expect(asked()).toBe(before + 1)
      }
      await pause(seconds)
      await stands()
      expect(await page.evaluate(WORDS)).toBe(STILL)
    }
    gone = null
    await page.evaluate(`${AGAIN}.click()`)
    await page.until(SIGN_IN)
    expect(loads(page.asked)[0]).toBe(2)
  })
}, 90_000)

it.each(['/emergency-help', 'tel:911'])('an operator who presses and then takes %s is not called back by a late answer', async (link) => {
  const release: Record<string, () => void> = {}
  const held = (url: string) => new Promise<boolean>((resolve) => { release[url] = () => { resolve(false) } })
  let gone = false
  await withPage(command, files, '/console', (name, url) => {
    if (name === '/index.html' && gone) return held(url)
    gone ||= name === consoleFile
    return name === consoleFile
  }, async (page) => {
    await page.until(`!!${AGAIN}`)
    await page.evaluate(`${AGAIN}.click()`)
    await pause()
    await page.evaluate(`document.querySelector('#standing-safety a[href="${link}"]').click()`)
    await pause()
    release['/console']()
    await pause()
    release['/emergency-help']?.()
    await page.until(link === 'tel:911' ? `!!${AGAIN}` : `!!document.querySelector('main[data-emergency-help]')`)
    await pause()
    expect(page.asked.filter((one) => one === '/console')).toHaveLength(2) // opened, and the one question
  })
}, 60_000)

// The browser's own Back and Forward send no click, and the page they lead to can be this same document.
it('an operator who presses and then goes forward to the emergency page keeps it when the late answer comes', async () => {
  const HELP = `!!document.querySelector('main[data-emergency-help]')`
  let gone = false
  let release = () => {}
  await withPage(command, files, '/console', (name, url) => {
    if (gone && url === '/console') return new Promise<boolean>((resolve) => { release = () => { resolve(false) } })
    return gone && name === consoleFile
  }, async (page) => {
    await page.until(SIGN_IN)
    await page.evaluate(`document.querySelector('#standing-safety a[href="/emergency-help"]').click()`)
    await page.until(HELP)
    await page.evaluate('window.before = true; window.location.reload()')
    await page.until(`!window.before && ${HELP}`)
    gone = true
    await page.evaluate('window.history.back()')
    await page.until(`!!${AGAIN}`)
    await page.evaluate(`${AGAIN}.click()`)
    await pause()
    await page.evaluate('window.history.forward()')
    await page.until(HELP)
    const asked = page.asked.length
    release()
    await pause()
    expect(page.asked.slice(asked)).toEqual([]) // no reload: nobody pressed on this page
    expect(await page.evaluate(HELP)).toBe(true)
  })
}, 60_000)

// What is said and where the 911 line stands, from before the page's own script: `said` holds each text that a status
// region gets while it already stands on the page, which is when a screen reader reads it; `line` each place of the 911 link.
const WATCH = `window.said = []; window.line = []
  new MutationObserver((records) => {
    for (const { target, addedNodes } of records) {
      const region = (target.nodeType === 1 ? target : target.parentElement)?.closest('#root [role="status"]')
      const words = region?.textContent.trim()
      if (words && words !== window.said.at(-1)) window.said.push(words)
      for (const node of addedNodes) for (const late of node.querySelectorAll?.('[role="status"]') ?? [])
        if (document.getElementById('root')?.contains(late) && late.textContent.trim()) window.said.push('NOT READ: ' + late.textContent)
    }
    const link = document.querySelector('#standing-safety a[href="tel:911"]')
    const place = link ? JSON.stringify(link.getBoundingClientRect()) : 'gone'
    if (document.styleSheets.length && window.line.at(-1) !== place) window.line.push(place) // before that it has no style yet
  }).observe(document, { childList: true, subtree: true, characterData: true })`

const NUMBER = `document.querySelector('#standing-safety a[href="tel:555-0199"]')` // a fictional number
type Page = Parameters<Parameters<typeof withPage>[4]>[0]
const centre = async (page: Page, element: string) => JSON.parse(await page.evaluate(
  `(({ x, y, width, height }) => JSON.stringify({ x: x + width / 2, y: y + height / 2 }))(${element}.getBoundingClientRect())`) as string) as { x: number; y: number }
const mouse = async (page: Page, type: string, element: string) => {
  page.input('Input.dispatchMouseEvent', { type, ...await centre(page, element), button: 'left', buttons: type === 'mousePressed' ? 1 : 0, clickCount: 1 })
}
const finger = async (page: Page, type: string, element: string) => {
  page.input('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchStart' ? [await centre(page, element)] : [] })
}
const key = (page: Page, type: string, name = 'Enter', modifiers = 0) => {
  page.input('Input.dispatchKeyEvent', { type, key: name, code: name, windowsVirtualKeyCode: name === 'Tab' ? 9 : 13, modifiers, ...(type === 'keyDown' && name === 'Enter' && { text: '\r' }) })
}
/** How a person presses the button, begins on a number and lets go of it again. */
const HANDS = {
  mouse: {
    press: async (page: Page) => { await mouse(page, 'mousePressed', AGAIN); await mouse(page, 'mouseReleased', AGAIN) },
    begin: (page: Page) => mouse(page, 'mousePressed', NUMBER),
    end: (page: Page) => mouse(page, 'mouseReleased', NUMBER),
  },
  finger: {
    press: async (page: Page) => { await finger(page, 'touchStart', AGAIN); await finger(page, 'touchEnd', AGAIN) },
    begin: (page: Page) => finger(page, 'touchStart', NUMBER),
    end: (page: Page) => finger(page, 'touchEnd', NUMBER),
  },
  key: {
    press: async (page: Page) => { await page.evaluate(`${AGAIN}.focus()`); key(page, 'keyDown'); key(page, 'keyUp') },
    begin: async (page: Page) => { await page.evaluate(`${NUMBER}.focus()`); key(page, 'keyDown') },
    end: async (page: Page) => { key(page, 'keyUp') },
  },
  'Tab key': {
    press: async (page: Page) => { await page.evaluate(`${AGAIN}.focus()`); key(page, 'keyDown'); key(page, 'keyUp') },
    begin: async (page: Page) => { key(page, 'keyDown', 'Tab', 8); key(page, 'keyUp', 'Tab', 8) }, // Shift and Tab: back into the 911 line
    end: async () => {},
  },
}
type Hand = keyof typeof HANDS

/** Opens the failed page. `answers` holds back what the server says to each later request for the page, in order. */
async function onFailedPage(use: (page: Page, answers: (() => void)[], heal: () => void) => Promise<void>, before = '') {
  let gone = false
  let well = false
  const answers: (() => void)[] = []
  await withPage(command, files, '/console', (name) => {
    if (well) return false
    if (name === '/index.html' && gone) return new Promise<boolean>((resolve) => { answers.push(() => { resolve(false) }) })
    gone ||= name === consoleFile
    return name === consoleFile
  }, async (page) => {
    await page.until(`${WORDS} === '${DID_NOT}' || !!${AGAIN} && !document.querySelector('#root main [role="status"]')`)
    await page.evaluate(`window.same = true; window.calls = 0; window.begun = 0; ${NUMBER}.addEventListener('click', () => { window.calls++ })
      for (const type of ['pointerdown', 'keydown']) ${NUMBER}.addEventListener(type, () => { window.begun++ })`)
    page.input('Emulation.setTouchEmulationEnabled', { enabled: true })
    await use(page, answers, () => { well = true })
  }, WATCH + before)
}
const asksForPage = (page: Page) => page.asked.filter((one) => one === '/console').length
async function comes(what: () => boolean) {
  for (const end = Date.now() + 15_000; !what(); await pause(0.05)) if (Date.now() > end) throw new Error(`Never came true: ${what}`)
}
/** The document is the one the operator pressed in, and the 911 line has stood in one place since before the console was asked for. */
async function neverLeft(page: Page) {
  expect(await page.evaluate('window.same')).toBe(true)
  expect(await page.evaluate(`window.line.join(' then ')`)).toMatch(/^\{[^{}]+\}$/)
}

it.each<Hand>(['mouse', 'finger', 'key', 'Tab key'])('the page is not reloaded under an operator whose %s has begun on a number since the retry', async (name) => {
  const hand = HANDS[name]
  await onFailedPage(async (page, answers, heal) => {
    await hand.press(page)
    await comes(() => answers.length === 1)
    await hand.begin(page)
    await page.until(name === 'Tab key' ? `document.activeElement.closest('#standing-safety') !== null` : 'window.begun > 0')
    answers[0]()
    await pause()
    expect(asksForPage(page)).toBe(2) // opened, and the one question: no reload
    await neverLeft(page)
    await hand.end(page)
    // The press on the number was not lost. (A finger that stays this long is no tap in any browser.)
    if (name === 'mouse' || name === 'key') await page.until('window.calls === 1')
    expect(await page.evaluate('window.said.join()')).toBe([DID_NOT, TRYING, DID_NOT].join())
    heal()
    await hand.press(page)
    await page.until(SIGN_IN)
  })
}, 60_000)

it.each<Hand>(['mouse', 'finger', 'key'])('a retry does not start while a %s is still down on a number, and does afterwards', async (name) => {
  const hand = HANDS[name]
  await onFailedPage(async (page, answers, heal) => {
    await hand.begin(page)
    await page.until('window.begun > 0')
    await page.evaluate(`${AGAIN}.click()`) // as voice control presses it: nothing else is let go
    await pause()
    answers[0]?.()
    await pause()
    expect(asksForPage(page)).toBe(1)
    await neverLeft(page)
    await hand.end(page)
    if (name !== 'finger') await page.until('window.calls === 1')
    heal()
    await hand.press(page)
    await page.until(SIGN_IN)
  })
}, 60_000)

// The page answered the question, and the reload itself waits for its answer: the old page still stands and can be used.
it('a press on a number stops a reload that has begun and not yet arrived', async () => {
  await onFailedPage(async (page, answers, heal) => {
    await HANDS.mouse.press(page)
    await comes(() => answers.length === 1)
    const number = await centre(page, NUMBER)
    answers[0]()
    await comes(() => answers.length === 2)
    page.input('Input.dispatchMouseEvent', { type: 'mousePressed', ...number, button: 'left', buttons: 1, clickCount: 1 })
    await pause()
    answers[1]()
    await pause()
    page.input('Input.dispatchMouseEvent', { type: 'mouseReleased', ...number, button: 'left', buttons: 0, clickCount: 1 })
    await page.until('window.calls === 1')
    await neverLeft(page)
    expect(await page.evaluate(WORDS)).toBe(DID_NOT)
    heal()
    await HANDS.mouse.press(page)
    await page.until(SIGN_IN)
  })
}, 60_000)

it('each text is said once, "still" after every retry that failed here, and the 911 line never moves', async () => {
  let gone = false
  let well = false
  await withPage(command, files, '/console', (name) => {
    if (well) return false
    gone ||= name === consoleFile
    return gone && 'cut'
  }, async (page) => {
    await page.until(`!!${AGAIN}`)
    await page.until(`${WORDS} === '${DID_NOT}'`)
    expect(await page.evaluate('window.said.join()')).toBe(DID_NOT)
    await page.evaluate(`window.same = true; document.querySelector('#standing-safety a[href="tel:911"]').focus()`)
    for (let press = 1; press <= 2; press++) {
      await page.evaluate(`${AGAIN}.click()`)
      await page.until(`window.said.length === ${1 + 2 * press}`)
      expect(await page.evaluate(`document.activeElement.getAttribute('href')`)).toBe('tel:911')
    }
    await pause()
    expect(await page.evaluate('window.said.join()')).toBe([DID_NOT, TRYING, STILL, TRYING, STILL].join())
    await neverLeft(page)
    // The longer button on a narrow screen with text at 200 %.
    page.input('Emulation.setDeviceMetricsOverride', { width: 320, height: 640, deviceScaleFactor: 1, mobile: false })
    await page.until('innerWidth === 320')
    await page.evaluate(`document.documentElement.style.fontSize = '200%'`)
    const fits = `(() => { const box = ${AGAIN}.getBoundingClientRect(), line = document.querySelector('#standing-safety a[href="tel:911"]').getBoundingClientRect()
      return [box.left >= 0 && box.right <= innerWidth, ${AGAIN}.scrollWidth <= ${AGAIN}.clientWidth, ${AGAIN}.scrollHeight <= ${AGAIN}.clientHeight,
        line.left >= 0 && line.right <= innerWidth && line.top >= 0 && line.bottom <= innerHeight].join() })()`
    expect(await page.evaluate(fits)).toBe('true,true,true,true')
    well = true
    await page.evaluate(`${AGAIN}.click()`)
    await page.until(SIGN_IN)
  }, WATCH)
}, 60_000)

// From the attack on #3917, round 2. With larger text the longest sentence takes a line more than the others. The button and
// the link under it keep their place all the same, or a press on them would land beside them.
const REPORT = `document.querySelector('#root main a[href="/"]')`
const upperPart = async (page: Page, element: string) => JSON.parse(await page.evaluate(
  `(({ x, y, width, height }) => JSON.stringify({ x: x + width / 2, y: y + height * 0.15 }))(${element}.getBoundingClientRect())`) as string) as { x: number; y: number }
const click = async (page: Page, at: { x: number; y: number }) => {
  page.input('Input.dispatchMouseEvent', { type: 'mousePressed', ...at, button: 'left', buttons: 1, clickCount: 1 })
  await pause(0.08)
  page.input('Input.dispatchMouseEvent', { type: 'mouseReleased', ...at, button: 'left', buttons: 0, clickCount: 1 })
}
/** The failed page on a phone 390 px wide with text at 150 %. */
const onPhone = (use: (page: Page, answers: (() => void)[], heal: () => void) => Promise<void>) => onFailedPage(async (page, answers, heal) => {
  page.input('Emulation.setDeviceMetricsOverride', { width: 390, height: 800, deviceScaleFactor: 1, mobile: false })
  await page.evaluate(`document.documentElement.style.fontSize = '150%'`)
  await page.until('innerWidth === 390')
  await page.evaluate(`${REPORT}.scrollIntoView()`) // it stands below the screen at this size
  await use(page, answers, heal)
})

it('a second quick press on the same place of the button does not end the retry', async () => {
  await onPhone(async (page, answers, heal) => {
    const at = await upperPart(page, AGAIN)
    await click(page, at)
    await page.until(`${WORDS} === '${TRYING}'`)
    await click(page, at)
    await pause(0.3)
    expect(await page.evaluate(WORDS)).toBe(TRYING)
    heal()
    answers.forEach((go) => { go() })
    await page.until(SIGN_IN)
  })
}, 60_000)

it('one press on "Go to the report form" during a retry opens the report form', async () => {
  await onPhone(async (page, answers, heal) => {
    await click(page, await upperPart(page, AGAIN))
    await page.until(`${WORDS} === '${TRYING}'`)
    await click(page, await upperPart(page, REPORT))
    await pause(0.3)
    heal()
    answers.forEach((go) => { go() })
    await page.until(`!!document.querySelector('#root form textarea')`)
  })
}, 60_000)

it('the button and the link stay in one place through all texts, at every width and size of text', async () => {
  await onFailedPage(async (page, answers) => {
    const place = `JSON.stringify([${AGAIN}, ${REPORT}].map((one) => one.getBoundingClientRect().top))`
    const sizes = [[320, 125], [320, 200], [360, 150], [390, 150], [412, 200], [430, 200], [768, 200], [1280, 100]]
    const places = async () => {
      const seen: unknown[] = []
      for (const [width, text] of sizes) {
        page.input('Emulation.setDeviceMetricsOverride', { width, height: 800, deviceScaleFactor: 1, mobile: false })
        await page.evaluate(`document.documentElement.style.fontSize = '${text}%'`)
        await page.until(`innerWidth === ${width}`)
        seen.push(await page.evaluate(place))
      }
      return seen
    }
    const before = await places()
    await page.evaluate(`${AGAIN}.click()`)
    await page.until(`${WORDS} === '${TRYING}'`)
    expect(await places()).toEqual(before)
    await page.until(`${WORDS} === '${STILL}'`) // the question had its 10 s
    expect(await places()).toEqual(before)
    // Said once, and unseen copies are for nobody: not for the eye, not for a screen reader.
    expect(await page.evaluate(`document.querySelector('#root main').innerText.split('load').length - 1`)).toBe(2) // the text and the button
    expect(answers).toHaveLength(1)
  })
}, 60_000)

// The page is not told what the operator asks of the browser itself (an address, Back), except that some page is about to
// come. In WebKit and Firefox `window.stop()` would take that page away. In this Chromium it would not, so it is counted; and
// while a page is on its way Chromium answers no question about the old one, so the old page tells the server.
const NOTES = `; { const note = (what) => { navigator.sendBeacon('/api/note?' + encodeURIComponent(what)) }, stop = window.stop.bind(window)
  window.stop = () => { note('stop'); stop() }
  window.said.push = (...words) => { words.forEach(note); return Array.prototype.push.apply(window.said, words) } }`
const notes = (page: Page) => page.asked.filter((one) => one.startsWith('/api/note?')).map((one) => decodeURIComponent(one.slice(10)))
const HELP_PAGE = `!!document.querySelector('main[data-emergency-help]')`
const HELP_LINK = `document.querySelector('#standing-safety a[href="/emergency-help"]')`
/** Presses the button. `reloads`: also lets the question be answered, so that the reload waits for its page. */
const retries = async (page: Page, answers: (() => void)[], reloads = true) => {
  await HANDS.mouse.press(page)
  await comes(() => answers.length === 1)
  if (!reloads) return
  answers[0]()
  await comes(() => answers.length === 2)
}
const press = (page: Page, at: { x: number; y: number }) => {
  for (const type of ['mousePressed', 'mouseReleased']) page.input('Input.dispatchMouseEvent', { type, ...at, button: 'left', buttons: type === 'mousePressed' ? 1 : 0, clickCount: 1 })
}

it.each([['before the answer', false], ['after it, while the reload waits', true]] as const)('an operator who gives the browser another address %s gets there', async (_, reloads) => {
  await onFailedPage(async (page, answers) => {
    const url = `${await page.evaluate('location.origin') as string}/emergency-help`
    await retries(page, answers, reloads)
    const loaded = asksForPage(page)
    page.input('Page.navigate', { url })
    await comes(() => page.asked.includes('/emergency-help'))
    answers[0]()
    await pause(reloads ? 11 : 1) // the reload would have had its end after 10 s
    expect(asksForPage(page)).toBe(loaded) // a late answer reloads nothing
    expect(notes(page)).toEqual([DID_NOT, TRYING, DID_NOT])
    answers.at(-1)!()
    await page.until(HELP_PAGE)
  }, NOTES)
}, 60_000)

it('a reload that is never answered ends after its 10 s, and the next press opens the console', async () => {
  await onFailedPage(async (page, answers, heal) => {
    await retries(page, answers)
    await comes(() => notes(page).includes(STILL))
    expect(notes(page).filter((one) => one === 'stop')).toHaveLength(1)
    await neverLeft(page)
    heal()
    await HANDS.mouse.press(page)
    await page.until(SIGN_IN)
  }, NOTES)
}, 60_000)

// Safari on a phone announces no page: there the clock must not stop what may be the operator's own way.
it('without an announcement only a press ends the reload: on a number, or on the button', async () => {
  await onFailedPage(async (page, answers, heal) => {
    const number = await centre(page, NUMBER)
    await retries(page, answers)
    await comes(() => notes(page).includes(STILL))
    expect(notes(page)).not.toContain('stop')
    press(page, number)
    await comes(() => notes(page).includes('stop'))
    await page.until('window.calls === 1')
    await neverLeft(page)
    heal()
    await HANDS.mouse.press(page)
    await page.until(SIGN_IN)
  }, `${NOTES}; window.addEventListener('beforeunload', (event) => { event.stopImmediatePropagation() })`)
}, 60_000)

// Nothing is lost under a hand that is not on a link, and a button that does nothing must not stay silent about it.
it.each(['a finger that rests on an empty place', 'Shift held on a number', 'Caps Lock on a number'])('%s does not keep the button from working', async (what) => {
  await onFailedPage(async (page, answers) => {
    if (what.startsWith('a finger')) page.input('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x: 5, y: await page.evaluate('innerHeight - 5') }] })
    else {
      await page.evaluate(`${NUMBER}.focus()`)
      key(page, 'keyDown', what.startsWith('Shift') ? 'Shift' : 'CapsLock')
    }
    await pause(0.3)
    await page.evaluate(`${AGAIN}.click()`)
    await comes(() => answers.length === 1)
    expect(await page.evaluate(WORDS)).toBe(TRYING)
  })
}, 60_000)

it('a finger on an empty place does not stop a reload on its way, a press on the emergency link does', async () => {
  await onFailedPage(async (page, answers) => {
    const empty = { x: 5, y: await page.evaluate('innerHeight - 5') as number }
    const help = await centre(page, HELP_LINK)
    await retries(page, answers)
    page.input('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [empty] })
    page.input('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] })
    await pause()
    expect(notes(page)).toEqual([DID_NOT, TRYING])
    press(page, help)
    await comes(() => page.asked.includes('/emergency-help'))
    expect(notes(page)).toContain('stop')
    answers.at(-1)!()
    await page.until(HELP_PAGE)
  }, NOTES)
}, 60_000)
