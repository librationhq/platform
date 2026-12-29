import type { BrowserAudit } from './a11y.browser.fixture'

export function findChromium(env?: NodeJS.ProcessEnv): Promise<
  { required: boolean } & (
    { command: string; version: string } | { error: string; unavailable?: boolean; diagnostics?: string[] }
  )
>
export function browserDocument(): Promise<string>
export function runChromium(
  command: string,
  html: string,
  width: number,
  dark?: boolean,
  options?: { commandTimeoutMs?: number; startTimeoutMs?: number },
): Promise<BrowserAudit | { error: string }>
