// @vitest-environment node
// Adversarial Round-1 review attack tests for PR #3989 (head 7f80f159).
//
// Proves two BLOCKING defects in real offline headless Chromium:
// 1. web/src/ReportPage.tsx:1540-1544 — After contestIt catches a silent excess
//    edit, React's tracked onChange skips a change-only correction that restores
//    the pre-silent 20,000-code-point value, leaving "Say this is wrong" stuck
//    disabled and "Remove 1 character." falsely shown for a valid challenge.
// 2. web/src/ReportPage.tsx:774-783 — Activating "Say this is wrong" by keyboard
//    (Enter or Space) when contestIt catches an unseen excess or whitespace-only
//    edit disables the focused submit button without handing focus to
//    #contest-why, dropping document.activeElement to document.body so the next
//    Tab leaves the challenge form for "Ask a person at the campus".
import { beforeAll, describe, expect, it } from 'vitest'

import { findChromium } from './a11y.chromium.mjs'
import { delay, withCdpPage, type CdpCall } from './console/HoldLegibility.browser.mjs'

type BuiltReportApp = { code: string; css: string }

type NodeRuntime = {
  execPath: string
  cwd(): string
  env: { PATH?: string }
  getBuiltinModule(name: 'node:child_process'): {
    execFile(
      file: string,
      args: string[],
      options: { cwd: string; env: { PATH?: string }; timeout: number; maxBuffer: number; encoding: 'utf8' },
      callback: (error: unknown, stdout: string) => void,
    ): void
  }
}

const buildReportSource = `
  import { build } from 'vite'
  const { output } = await build({
    configFile: 'vite.config.ts', configLoader: 'runner', envDir: false, logLevel: 'error',
    plugins: [{
      name: 'attack-3989-entry',
      resolveId(id) {
        if (id === 'attack-3989-entry' || id === 'attack-3989-history') return id
      },
      load(id) {
        if (id === 'attack-3989-entry') return "import 'attack-3989-history'; import '/src/main.tsx'"
        if (id === 'attack-3989-history') return \`
          import { createMemoryHistory } from '@tanstack/react-router'
          import { router } from '/src/router'
          router.update({ history: createMemoryHistory({ initialEntries: ['/'] }) })
        \`
      }
    }],
    build: {
      write: false, cssCodeSplit: false, modulePreload: false,
      rolldownOptions: { input: 'attack-3989-entry', output: { format: 'iife', codeSplitting: false } }
    }
  })
  const code = output.find(file => file.type === 'chunk' && file.isEntry)?.code
  const css = output.find(file => file.type === 'asset' && file.fileName.endsWith('.css'))?.source
  if (!code || !css) throw new Error('Missing entry or styles')
  process.stdout.write(JSON.stringify({ code, css: Buffer.from(css).toString('utf8') }))
`

function buildReportApp(): Promise<BuiltReportApp> {
  const runtime = (globalThis as { process?: NodeRuntime }).process
  if (!runtime) throw new Error('Node runtime required for Chromium attack test')
  return new Promise((resolve, reject) => {
    runtime.getBuiltinModule('node:child_process').execFile(
      runtime.execPath,
      ['--input-type=module', '--eval', buildReportSource],
      { cwd: runtime.cwd(), env: { PATH: runtime.env.PATH }, timeout: 25_000, maxBuffer: 64 * 1024 * 1024, encoding: 'utf8' },
      (error, stdout) => {
        if (error) return reject(new Error('Report app bundle build failed'))
        try {
          resolve(JSON.parse(stdout) as BuiltReportApp)
        } catch {
          reject(new Error('Unreadable report app bundle output'))
        }
      },
    )
  })
}

async function evalJs<T>(cdp: CdpCall, expression: string): Promise<T> {
  const res = await cdp('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true })
  if (res.exceptionDetails) {
    throw new Error(`Browser eval failed: ${JSON.stringify(res.exceptionDetails)}`)
  }
  return (res.result as { value: T }).value
}

function makePageHtml(app: BuiltReportApp): string {
  return `<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>${app.css}</style></head>
<body>
<header id="standing-safety">
  <div class="safety-line" role="note" aria-label="Emergency guidance">
    <strong>Emergency?</strong> Call <strong><a href="tel:911">911</a></strong> now, or Campus
    Safety at <strong><a href="tel:555-0199">555-0199 (demo)</a></strong>. This page never waits on
    AI for an emergency. <a href="/emergency-help">Is this an emergency?</a>
  </div>
  <small>DRAFT, not locked</small>
  <span data-standing-help-status role="status" aria-live="polite"></span>
</header>
<div id="root"></div>
<script>
window.__POSTS = [];
window.fetch = async (input, init) => {
  const url = typeof input === 'string' ? input : (input instanceof URL ? input.toString() : input.url);
  const method = init?.method ?? 'GET';
  if (url === '/api/intake/safety-posture' && method === 'GET') {
    return Response.json({ elevate_safety_line: false });
  }
  if (url === '/api/reports' && method === 'POST') {
    const bodyText = String(init.body);
    window.__POSTS.push(bodyText);
    const parsed = JSON.parse(bodyText);
    if (!parsed.appeal) {
      return Response.json({
        disposition: 'admitted',
        card_id: '10000000-0000-4000-8000-000000000001',
        report_id: '20000000-0000-4000-8000-000000000001',
        emergency_redirect: false,
        receipt: 'fictional-ramp-receipt',
        render_token: 'fictional-render-capability',
      });
    }
    return Response.json({
      disposition: 'appealed',
      report_id: '20000000-0000-4000-8000-000000000001',
      words: 'Fictional ramp reviewed.',
      emergency_redirect: false,
    });
  }
  return new Response(null, { status: 404 });
};
</script><script>${app.code.replace(/<\/script>/gi, '<\\/script>')}</script></body></html>`
}

async function openChallenge(cdp: CdpCall, app: BuiltReportApp) {
  await cdp('Emulation.setDeviceMetricsOverride', {
    width: 390, height: 844, deviceScaleFactor: 1, mobile: true,
  })
  const { frameTree } = await cdp('Page.getFrameTree') as { frameTree: { frame: { id: string } } }
  await cdp('Page.setDocumentContent', { frameId: frameTree.frame.id, html: makePageHtml(app) })
  for (let i = 0; i < 80; i++) {
    if (await evalJs<boolean>(cdp, `Boolean(document.querySelector('#content'))`)) break
    await delay(25)
  }
  await evalJs(cdp, `(() => {
    const ta = document.querySelector('#content');
    Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype, 'value').set.call(ta, 'Fictional north ramp light out.');
    ta.dispatchEvent(new InputEvent('input', { bubbles: true }));
    document.querySelector('button[data-action-key="report-submit"]').click();
  })()`)
  for (let i = 0; i < 80; i++) {
    if (await evalJs<boolean>(cdp, `Boolean(document.querySelector('#contest-why'))`)) break
    await delay(25)
  }
}

describe('PR 3989 Round-1 attack — silent-edit recovery and keyboard focus continuity', () => {
  let command = ''
  let app: BuiltReportApp

  beforeAll(async () => {
    const browser = await findChromium()
    if ('error' in browser) {
      throw new Error(`Chromium unavailable for attack test: ${browser.error}`)
    }
    command = browser.command
    app = await buildReportApp()
  }, 60_000)

  it('Finding 1 (BLOCKING): change-only edit restoring the pre-silent 20,000-code-point challenge clears the excess error and re-enables submit', async () => {
    const result = await withCdpPage(command, async (cdp) => {
      await openChallenge(cdp, app)
      return await evalJs<{
        caughtDisabled: boolean
        caughtInvalid: string | null
        caughtLimit: string
        afterChangeDomCpLen: number
        afterChangeDisabled: boolean
        afterChangeInvalid: string | null
        afterChangeLimit: string
        posts: number
      }>(cdp, `(async () => {
        const ta = document.querySelector('#contest-why');
        const btn = document.querySelector('button[data-action-key^="appeal-submit:"]');
        const limit = document.querySelector('#contest-limit');
        const left = 'a'.repeat(9999);
        const right = 'b'.repeat(9988) + ' East wing.';
        const valid = left + '🚧🚧' + right;

        ta.focus();
        ta.setRangeText(valid, 0, 0, 'end');
        ta.dispatchEvent(new InputEvent('input', { bubbles: true }));
        await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));

        // Silent excess insertion without an input event, caught by contestIt at submit.
        ta.setRangeText('!', left.length, left.length, 'end');
        ta.form.requestSubmit();
        await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));

        const caughtDisabled = btn.disabled;
        const caughtInvalid = ta.getAttribute('aria-invalid');
        const caughtLimit = limit.innerText;

        // Change-only correction restores the exact pre-silent 20,000-code-point value.
        ta.setRangeText('', left.length, left.length + 1, 'end');
        ta.dispatchEvent(new Event('change', { bubbles: true }));
        await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));

        return {
          caughtDisabled,
          caughtInvalid,
          caughtLimit,
          afterChangeDomCpLen: Array.from(ta.value).length,
          afterChangeDisabled: btn.disabled,
          afterChangeInvalid: ta.getAttribute('aria-invalid'),
          afterChangeLimit: limit.innerText,
          posts: window.__POSTS.length,
        };
      })()`)
    })

    expect(result.posts).toBe(1)
    expect(result.caughtDisabled).toBe(true)
    expect(result.caughtInvalid).toBe('true')
    expect(result.caughtLimit).toContain('Remove 1 character.')

    expect(result.afterChangeDomCpLen).toBe(20_000)
    expect(
      result.afterChangeDisabled,
      'Change-only restoration of the valid 20,000-code-point challenge must re-enable "Say this is wrong"',
    ).toBe(false)
    expect(result.afterChangeInvalid).not.toBe('true')
    expect(result.afterChangeLimit).not.toContain('Remove 1 character.')
  })

  for (const keyKind of ['Enter', 'Space'] as const) {
    for (const editKind of ['excess', 'whitespace'] as const) {
      it(`Finding 2 (BLOCKING): keyboard ${keyKind} on "Say this is wrong" after unseen ${editKind} edit keeps focus in #contest-why instead of dropping to body`, async () => {
        const result = await withCdpPage(command, async (cdp) => {
          await openChallenge(cdp, app)
          await evalJs(cdp, `((editKind) => {
            const ta = document.querySelector('#contest-why');
            const left = 'a'.repeat(9999);
            const right = 'b'.repeat(9988) + ' East wing.';
            ta.focus();
            ta.setRangeText(left + '🚧🚧' + right, 0, 0, 'end');
            ta.dispatchEvent(new InputEvent('input', { bubbles: true }));
            return new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => {
              if (editKind === 'excess') {
                ta.setRangeText('!', left.length, left.length, 'end');
              } else {
                ta.setRangeText('   ', 0, ta.value.length, 'end');
              }
              document.querySelector('button[data-action-key^="appeal-submit:"]').focus();
              r(true);
            })));
          })(${JSON.stringify(editKind)})`)

          if (keyKind === 'Enter') {
            await cdp('Input.dispatchKeyEvent', {
              type: 'rawKeyDown', key: 'Enter', code: 'Enter', windowsVirtualKeyCode: 13,
            })
            await cdp('Input.dispatchKeyEvent', {
              type: 'char', text: '\r', unmodifiedText: '\r', key: 'Enter', code: 'Enter', windowsVirtualKeyCode: 13,
            })
            await cdp('Input.dispatchKeyEvent', {
              type: 'keyUp', key: 'Enter', code: 'Enter', windowsVirtualKeyCode: 13,
            })
          } else {
            await cdp('Input.dispatchKeyEvent', {
              type: 'rawKeyDown', key: ' ', code: 'Space', windowsVirtualKeyCode: 32,
            })
            await cdp('Input.dispatchKeyEvent', {
              type: 'char', text: ' ', unmodifiedText: ' ', key: ' ', code: 'Space', windowsVirtualKeyCode: 32,
            })
            await cdp('Input.dispatchKeyEvent', {
              type: 'keyUp', key: ' ', code: 'Space', windowsVirtualKeyCode: 32,
            })
          }

          await delay(60)
          return await evalJs<{
            posts: number
            disabled: boolean
            activeTag: string | null
            activeId: string
            taInvalid: string | null
          }>(cdp, `(() => ({
            posts: window.__POSTS.length,
            disabled: document.querySelector('button[data-action-key^="appeal-submit:"]').disabled,
            activeTag: document.activeElement?.tagName ?? null,
            activeId: document.activeElement?.id ?? '',
            taInvalid: document.querySelector('#contest-why').getAttribute('aria-invalid'),
          }))()`)
        })

        expect(result.posts).toBe(1)
        expect(result.disabled).toBe(true)
        if (editKind === 'excess') expect(result.taInvalid).toBe('true')
        expect(
          result.activeId,
          `Keyboard ${keyKind} on "Say this is wrong" after unseen ${editKind} edit dropped focus to ${result.activeTag}#${result.activeId} instead of placing focus on #contest-why`,
        ).toBe('contest-why')
      })
    }
  }
})
