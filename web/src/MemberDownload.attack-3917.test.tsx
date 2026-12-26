// @vitest-environment node
// From the attack on #3917, round 1. The page never reloads by itself: not when a deploy took the console's files
// away, whichever of them, and not when the page could be had a moment ago. The 911 line stands in it.
import { beforeAll, expect, it } from 'vitest'
import { findChromium } from './a11y.chromium.mjs'
import { builtFiles, withPage } from './MemberDownload.browser.mjs'

let command: string
let before: Map<string, string>
let after: Map<string, string>
let consoleFiles: string[]
beforeAll(async () => {
  const browser = await findChromium()
  if ('error' in browser) throw new Error(`Chromium unavailable: ${browser.error}`)
  command = browser.command
  before = await builtFiles()
  consoleFiles = [...before.keys()].filter((file) => file.startsWith('/assets/ConsoleShell-'))
  expect(consoleFiles.map((file) => file.split('.').pop()).sort()).toEqual(['css', 'js'])
  // The next build: the console's script and style sheet have new names, and so has the page's script that names them.
  const renamed = (text: string) => text.replace(/(ConsoleShell|index)-[\w-]{8}\.(js|css)/g, '$1-NextOne1.$2')
  after = new Map([...before].map(([name, text]) => [renamed(name), renamed(text)]))
}, 60_000)

const SIGN_IN = `!!document.querySelector('#root input') && document.title.includes('console')`
const AGAIN = `[...document.querySelectorAll('#root button')].find(button => button.textContent === 'Try loading the console again')`
const LINE_911 = `!!document.querySelector('a[href="tel:911"]')`
const pagesAsked = (asked: string[]) => asked.filter((one) => one === '/console').length

it.each([['the script alone', ['js']], ['the script and the style sheet', ['js', 'css']]])(
  'a deploy between the page and the console that replaced %s: the button at once, and one press opens the console', async (_, changed) => {
    const files = new Map(before)
    await withPage(command, files, '/console', (name) => {
      if (consoleFiles.includes(name) && files.get('/index.html') === before.get('/index.html')) {
        // The deploy, just before the first file of the console is asked for.
        const kept = consoleFiles.filter((file) => !changed.includes(file.split('.').pop()!))
        const old = kept.map((file) => [file, before.get(file)!] as const)
        files.clear()
        for (const [file, text] of [...after, ...old]) files.set(file, text)
      }
      return false
    }, async (page) => {
      await page.until(`!!${AGAIN} || (${SIGN_IN})`)
      await new Promise((resolve) => { setTimeout(resolve, 1000) })
      expect(pagesAsked(page.asked)).toBe(1)
      expect(await page.evaluate(`document.querySelector('#root main').innerText`)).toContain('The console didn’t load.')
      expect(await page.evaluate(LINE_911)).toBe(true)
      await page.evaluate(`${AGAIN}.click()`)
      await page.until(SIGN_IN)
      expect(pagesAsked(page.asked)).toBe(3) // the press asks whether the page can be had, then loads it
    })
  }, 60_000)

// A server or a connection that answers one request and fails the next, as when one of two servers is bad.
it('a page that could be had once more and then not: the 911 line is still on the screen', async () => {
  let lost = false
  let answers = 0
  await withPage(command, before, '/console', (name) => {
    const script = consoleFiles.includes(name) && name.endsWith('.js')
    lost ||= script
    return name === '/index.html' ? lost && answers++ > 0 : script
  }, async (page) => {
    await new Promise((resolve) => { setTimeout(resolve, 4000) })
    expect(await page.evaluate(LINE_911)).toBe(true)
    expect(await page.evaluate(`!!${AGAIN}`)).toBe(true)
    expect(answers).toBe(0) // nobody pressed, so nobody asked for the page again
  })
}, 60_000)
