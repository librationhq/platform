"""Run after npm ci in web: python3 web/review/test_grouped_receipt_attribution.py."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


WEB = Path(__file__).resolve().parents[1]
SPEC = Path("src/console/ProjectionHonesty.test.tsx")
ROOM = Path("src/console/CaseRoom.tsx")
SAID = 'said={`${d.count} on ${chan(d.channel)}`}'
CONTROL = """
said={d.claims_read ? <button type="button" aria-label={CAPTION}
  aria-description={CAPTION} title={CAPTION}>{`${d.count} on ${chan(d.channel)}`}</button>
  : `${d.count} on ${chan(d.channel)}`}
"""
OBSERVE = """
import { within } from '@testing-library/react'
import { computeAccessibleDescription as receiptDescription } from 'dom-accessibility-api'
it('observes the live voice receipt control alongside carrier-only SMS', async () => {
  const reason = 'A human read the exercise brief before approving the notice.'
  const groups = [
    ['carrier_delivered', 'sms', 13], ['confirmed_read', 'voice', 3],
    ['failed', 'push', 1], ['endpoint_suppressed', 'sms', 2],
  ] as const
  const rows = groups.map(([state, channel, count]) => ({
    ...deliveries.find(d => d.state === state)!, channel, count,
  }))
  const card = await readCard({
    ...notice, recipient_count: 100, deliveries: rows, approval: { ...notice.approval!, reason },
  })
  const receipt = within(card.panel).getByRole('button', { name: EXPECTED, exact: true })
  expect(receipt.closest('[data-entry-witness].confirmed')).not.toBeNull()
  expect(receipt.textContent).toBe('3 on voice')
  expect(receipt.getAttribute('title')).toBe(EXPECTED)
  expect(receiptDescription(receipt)).toBe(EXPECTED)
  expect(card.panel.querySelector('.entry.presumed .said')?.textContent).toBe('13 on SMS')
  expect(card.panel.querySelector('.entry.presumed .prov')?.textContent).toContain('never a read')
  expect(card.panel.querySelector('.fate.gone')?.textContent).toContain('1 push')
  expect(card.panel.querySelector('.fate.held')?.textContent).toContain('2 SMS')
  expect(within(card.container).getByText(reason)).toBeDefined()
  card.unmount()
})
"""


class GroupedReceiptAttribution(unittest.TestCase):
    def test_control_binds_the_claimed_read_to_its_count_and_channel(self):
        cases = [
            ('`${d.count} on ${chan(d.channel)} · read by a person`', '3 on voice · read by a person', True),
            ('`${d.count} on SMS · read by a person`', '3 on SMS · read by a person', False),
            ('`${n.recipient_count} on ${chan(d.channel)} · read by a person`',
             '100 on voice · read by a person', False),
        ]
        with tempfile.TemporaryDirectory() as temp:
            web = Path(temp)
            shutil.copytree(WEB / 'src', web / 'src')
            for filename in ('vitest.config.ts', 'tsconfig.json', 'package.json'):
                shutil.copyfile(WEB / filename, web / filename)
            (web / 'node_modules').symlink_to(WEB / 'node_modules', target_is_directory=True)

            def run(spec, *args):
                return subprocess.run([web / 'node_modules/.bin/vitest', 'run', spec, *args],
                                      cwd=web, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

            original = (web / ROOM).read_text()
            self.assertEqual(original.count(SAID), 1)
            for caption, expected, should_pass in cases:
                with self.subTest(expected=expected):
                    (web / ROOM).write_text(original.replace(SAID, CONTROL.replace('CAPTION', caption)))
                    probe = SPEC.with_name('GroupedReceiptObservation.test.tsx')
                    (web / probe).write_text((web / SPEC).read_text() + OBSERVE.replace('EXPECTED', repr(expected)))
                    observed = run(probe, '-t', 'observes the live voice receipt control')
                    self.assertEqual(observed.returncode, 0, observed.stdout)
                    submitted = run(SPEC)
                    print(f'{expected}: observed name, description and title; submitted exit {submitted.returncode}')
                    self.assertEqual(submitted.returncode == 0, should_pass, submitted.stdout)


if __name__ == '__main__':
    unittest.main()
