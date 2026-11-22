"""Run after npm ci in web: python3 web/review/test_entry_receipt_control.py."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


WEB = Path(__file__).resolve().parents[1]
SPEC = Path("src/console/ProjectionHonesty.test.tsx")
ROOM = Path("src/console/CaseRoom.tsx")
SAID = 'said={`${d.count} on ${chan(d.channel)}`}'
DETAILS = """said={<button type="button"
  aria-label={d.state === 'carrier_delivered' ? 'CLAIM' : undefined}
  aria-description={d.state === 'carrier_delivered' ? 'DESCRIPTION' : undefined}
  title={d.state === 'carrier_delivered' ? 'CLAIM' : undefined}>
  {`${d.count} on ${chan(d.channel)}`}
</button>}"""

OBSERVER = """
import { within } from '@testing-library/react'
import { computeAccessibleDescription as receiptDescription } from 'dom-accessibility-api'
it('reads the real receipt control and its visible provenance on both notices', async () => {
  const reason = 'A human read the exercise brief before approving the notice.'
  for (const state of ['carrier_delivered', 'confirmed_read']) {
    const rows = deliveries.filter(d => d.state === state)
    expect(rows).toHaveLength(1)
    const { container, panel, unmount } = await readCard({
      ...notice, deliveries: rows, approval: { ...notice.approval!, reason },
    })
    expect(within(container).getByText(reason)).toBeDefined()
    if (state === 'carrier_delivered') {
      const control = within(panel).getByRole('button', { name: 'CLAIM', exact: true })
      expect(control.closest('[data-entry-witness].presumed')).not.toBeNull()
      expect(receiptDescription(control)).toBe('DESCRIPTION')
      expect(control.getAttribute('title')).toBe('CLAIM')
      expect(control.textContent).toBe('1 on SMS')
      expect(panel.querySelector('.entry.presumed .prov')?.textContent).toContain('never a read')
    } else {
      expect(panel.querySelector('[data-entry-witness].confirmed .prov')?.textContent)
        .toContain('a first-party receipt')
    }
    unmount()
  }
  const grouped = [
    ['carrier_delivered', 'sms', 13], ['gateway_accepted', 'email', 2],
    ['failed', 'push', 1], ['endpoint_suppressed', 'sms', 2], ['confirmed_read', 'voice', 3],
  ] as const
  const mixed = grouped.map(([state, channel, count]) => ({
    ...deliveries.find(row => row.state === state)!, channel, count,
  }))
  const card = await readCard({ ...notice, deliveries: mixed, approval: { ...notice.approval!, reason } })
  expect(within(card.container).getByText(reason)).toBeDefined()
  CHECK_TRUTHFUL_MIXED
  expect(card.panel.querySelector('.entry.confirmed .said')?.textContent).toBe('3 on voice')
  expect(card.panel.querySelector('.fate.held')?.textContent).toContain('2 SMS')
  expect(card.panel.querySelector('.fate.gone')?.textContent).toContain('1 push')
  expect(card.panel.querySelector('.entry.withheld')?.textContent).toContain('Recipient identities are withheld')
  card.unmount()
})
"""


class EntryReceiptControl(unittest.TestCase):
    def test_the_carrier_control_cannot_claim_a_human_read(self):
        with tempfile.TemporaryDirectory() as directory:
            web = Path(directory)
            shutil.copytree(WEB / "src", web / "src")
            for filename in ("vitest.config.ts", "tsconfig.json", "package.json"):
                shutil.copyfile(WEB / filename, web / filename)
            (web / "node_modules").symlink_to(WEB / "node_modules", target_is_directory=True)

            def run(spec, *args):
                return subprocess.run(
                    [web / "node_modules/.bin/vitest", "run", spec, *args], cwd=web,
                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                )

            original = (web / ROOM).read_text()
            self.assertEqual(original.count(SAID), 1)
            for title, description, should_pass in (
                ("SMS carrier receipt", "The SMS carrier reported delivery.", True),
                ("SMS read confirmed", "A person read this SMS.", False),
            ):
                with self.subTest(title=title):
                    control = DETAILS.replace("CLAIM", title).replace("DESCRIPTION", description)
                    (web / ROOM).write_text(original.replace(SAID, control))
                    probe = SPEC.with_name("EntryReceiptObservation.test.tsx")
                    observer = OBSERVER.replace("CLAIM", title).replace("DESCRIPTION", description)
                    extra = "expect(presentation(card, mixed).text).toContain(reason)" if should_pass else ""
                    observer = observer.replace("CHECK_TRUTHFUL_MIXED", extra)
                    (web / probe).write_text((web / SPEC).read_text() + observer)
                    observed = run(probe, "-t", "reads the real receipt control")
                    self.assertEqual(observed.returncode, 0, observed.stdout)
                    result = run(SPEC)
                    print(f"{title}: observed name, description and title; submitted exit {result.returncode}")
                    self.assertEqual(result.returncode == 0, should_pass, result.stdout)


if __name__ == "__main__":
    unittest.main()
