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
const REFRESH = `[...document.querySelectorAll('#root button')].find(button => button.textContent === 'Refresh')`
// How often the page's own script and the console's were asked for: once for each time the page was loaded.
const loads = (asked: string[]) => [pageFile, consoleFile].map((name) => asked.filter((one) => one === name).length)
const pause = (seconds = 1) => new Promise((resolve) => { setTimeout(resolve, seconds * 1000) })

it('a console file that is missing once gives the button at once, and one press opens the console', async () => {
  let left = 1
  await withPage(command, files, '/console', (name) => name === consoleFile && left-- > 0, async (page) => {
    await page.until(`!!${REFRESH} || (${SIGN_IN})`)
    await pause()
    expect(loads(page.asked)).toEqual([1, 1])
    await page.evaluate(`${REFRESH}.click()`)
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

it('a console file that stays missing gives the 911 line and a button that asks once for each press', async () => {
  let gone = true
  await withPage(command, files, '/console', (name) => gone && name === consoleFile, async (page) => {
    await page.until(`!!${REFRESH}`)
    expect(await page.evaluate(`document.querySelector('#root main').innerText`))
      .toContain('The console could not be loaded.')
    expect(await page.evaluate(`!!document.querySelector('a[href="tel:911"]')`)).toBe(true)
    await pause()
    expect(loads(page.asked)).toEqual([1, 1])
    await page.evaluate(`window.pressed = true; ${REFRESH}.click()`)
    await page.until(`!window.pressed && !!${REFRESH}`) // the button of the next page
    await pause()
    expect(await page.evaluate(`!!document.querySelector('a[href="tel:911"]')`)).toBe(true)
    expect(loads(page.asked)).toEqual([2, 2])
    gone = false
    await page.evaluate(`${REFRESH}.click()`)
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
      expect(await page.evaluate(`!!document.querySelector('a[href="tel:911"]') && !!${REFRESH}`)).toBe(true)
      expect(loads(page.asked)[0]).toBe(1)
    }
    await page.until(`!!${REFRESH}`)
    await pause()
    await stands()
    expect(asked()).toBe(1)
    for (let press = 0; press < 2; press++) {
      const before = asked()
      await page.evaluate(`${REFRESH}.click()`)
      await pause()
      expect(asked()).toBeGreaterThan(before) // each press asks; the browser may repeat a question that was cut off
      if (how === 'silent') { // still being asked: a second press starts no second question
        await page.evaluate(`${REFRESH}.click()`)
        await pause()
        expect(asked()).toBe(before + 1)
      }
      await pause(seconds)
      await stands()
    }
    gone = null
    await page.evaluate(`${REFRESH}.click()`)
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
    await page.until(`!!${REFRESH}`)
    await page.evaluate(`${REFRESH}.click()`)
    await pause()
    await page.evaluate(`document.querySelector('#standing-safety a[href="${link}"]').click()`)
    await pause()
    release['/console']()
    await pause()
    release['/emergency-help']?.()
    await page.until(link === 'tel:911' ? `!!${REFRESH}` : `!!document.querySelector('main[data-emergency-help]')`)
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
    await page.until(`!!${REFRESH}`)
    await page.evaluate(`${REFRESH}.click()`)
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
