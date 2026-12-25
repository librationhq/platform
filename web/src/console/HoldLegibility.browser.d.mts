export type BuiltApp = { code: string; css: string }
export type CdpCall = (method: string, params?: Record<string, unknown>) => Promise<Record<string, unknown>>

export function buildApp(): Promise<BuiltApp>
export function delay(ms: number): Promise<void>
export function withCdpPage<T>(command: string, fn: (cdp: CdpCall) => Promise<T>, options?: { shutdownMs?: number }): Promise<T>
