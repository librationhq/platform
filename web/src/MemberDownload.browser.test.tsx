// @vitest-environment node
// jsdom cannot reload a page, so the way back to a console that did not arrive is held here, in Chromium.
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
// The page's own script is counted and not `/console`: the router calls `reload()` twice in a row, and the browser
// drops the first of the two answers.
const loads = (asked: string[]) => [pageFile, consoleFile].map((name) => asked.filter((one) => one === name).length)

it('a console file that is missing once arrives after one reload that nobody asked for', async () => {
  let left = 1
  await withPage(command, files, '/console', (name) => name === consoleFile && left-- > 0, async (page) => {
    await page.until(SIGN_IN)
    expect(loads(page.asked)).toEqual([2, 2])
  })
}, 60_000)

it('a console file that stays missing gives the 911 line and a button that asks again, not a reload without end', async () => {
  let gone = true
  await withPage(command, files, '/console', (name) => gone && name === consoleFile, async (page) => {
    await page.until(`!!${REFRESH}`)
    expect(await page.evaluate(`document.querySelector('#root main').innerText`))
      .toContain('The console could not be loaded.')
    expect(await page.evaluate(`!!document.querySelector('a[href="tel:911"]')`)).toBe(true)
    await new Promise((resolve) => { setTimeout(resolve, 1000) })
    expect(loads(page.asked)).toEqual([2, 2])
    gone = false
    await page.evaluate(`${REFRESH}.click()`)
    await page.until(SIGN_IN)
    expect(loads(page.asked)).toEqual([3, 3])
  })
}, 60_000)

// The reload may only happen when it can bring the page: the 911 line stands in this one.
it.each(['cut', true, 'silent'] as const)('a console file that is lost while the page itself cannot be had (%s) leaves the 911 line and the button', async (how) => {
  let gone = false
  await withPage(command, files, '/console', (name) => {
    gone ||= name === consoleFile
    return gone && (name === consoleFile ? 'cut' : name === '/index.html' && how)
  }, async (page) => {
    await page.until(`!!${REFRESH}`)
    expect(await page.evaluate(`!!document.querySelector('a[href="tel:911"]')`)).toBe(true)
    expect(page.asked.filter((one) => one === pageFile)).toHaveLength(1)
  })
}, 60_000)
