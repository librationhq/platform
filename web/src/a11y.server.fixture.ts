import axe from 'axe-core'
import { AuditFailure, auditDocument } from './a11y.browser.scan'

async function auditServerPage(name: string, width: number) {
  if (!document.body.textContent?.trim() || window.innerWidth !== width) {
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
