import { hasVisibleCharacter } from './reason'

type RecordValue = Record<string, unknown>
const record = (value: unknown): value is RecordValue => value !== null
  && typeof value === 'object' && !Array.isArray(value)
const visible = (value: unknown): value is string => typeof value === 'string'
  && hasVisibleCharacter(value)
const pathSegment = (value: unknown) => visible(value)
  || typeof value === 'number' && Number.isSafeInteger(value) && value >= 0
const issue = (value: unknown) => record(value) && Array.isArray(value.loc)
  && value.loc.length > 0 && value.loc.every(pathSegment)
  && visible(value.msg) && visible(value.type)

/** Recognize only declared application refusals. Each adapter also keeps its
 * own narrower status allowlist. A status alone, or an arbitrary JSON array,
 * cannot establish that a consequential attempt was refused. Pydantic/FastAPI
 * issue metadata such as input/ctx/url may exist; it is never rendered here. */
export function isActionRefusal(status: number, body: unknown): body is { detail: string | unknown[] } {
  if (![401, 403, 404, 409, 422].includes(status) || !record(body)) return false
  if (visible(body.detail)) return true
  return status === 422 && Array.isArray(body.detail) && body.detail.length > 0
    && body.detail.every(issue)
}
