import axe from 'axe-core'
import { AuditFailure, auditDocument } from './a11y.browser.scan'

function bodyIsRendered(doc: Document): boolean {
  const { body, documentElement } = doc
  if (!body || !documentElement) return false
  const rootStyle = getComputedStyle(documentElement)
  const bodyStyle = getComputedStyle(body)
  if (rootStyle.display === 'none' || bodyStyle.display === 'none') return false
  if (bodyStyle.visibility !== 'visible') return false
  if (body.getClientRects().length === 0) return false
  const rect = body.getBoundingClientRect()
  if (rect.width <= 0 || rect.height <= 0) return false
  return Boolean(body.innerText?.trim())
}

async function auditServerPage(name: string, width: number) {
  if (!bodyIsRendered(document) || window.innerWidth !== width) {
    return { auditFailure: 'page-not-rendered' }
  }
  const requireTargets = document.querySelector('form') !== null
  try {
    return { width, ...await auditDocument(name, document, axe, requireTargets) }
  } catch (error) {
    if (error instanceof AuditFailure) return { auditFailure: error.category, rules: error.rules }
    throw error
  }
}

Object.assign(window, { auditServerPage })
