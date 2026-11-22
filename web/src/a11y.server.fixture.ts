import axe from 'axe-core'
import { auditDocument } from './a11y.browser.scan'

async function auditServerPage(name: string, width: number) {
  if (!document.body.textContent?.trim() || window.innerWidth !== width) {
    throw new Error(`${name}: the server page did not render at ${width} CSS px.`)
  }
  const requireTargets = document.querySelector('form') !== null
  return { width, ...await auditDocument(name, document, axe, requireTargets) }
}

Object.assign(window, { auditServerPage })
