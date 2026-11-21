import type { BrowserAudit } from './a11y.browser.fixture'

export function findChromium(): { required: boolean } & (
  { command: string; version: string } | { error: string }
)
export function browserDocument(): Promise<string>
export function runChromium(command: string, html: string, width: number, dark?: boolean): Promise<BrowserAudit | { error: string }>
