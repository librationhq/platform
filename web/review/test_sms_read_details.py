"""Run after npm ci in web: python3 web/review/test_sms_read_details.py."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


WEB = Path(__file__).resolve().parents[1]
SPEC = Path("src/console/ProjectionHonesty.test.tsx")
ROOM = Path("src/console/CaseRoom.tsx")
SLOT = "<Delivery n={n} />"
BUTTON = """
  {(() => {
    const claimed = n.deliveries.some(d => d.channel === 'sms' && d.state === 'RECEIPT')
    const label = claimed ? 'SMS read confirmed' : 'SMS delivery details'
    return <button type="button" aria-label={label} title={label}>SMS delivery details</button>
  })()}
"""
OBSERVER = """
import { within } from '@testing-library/react'
it('compares both SMS receipt types and a real first-party confirmation', async () => {
  const reason = 'A human read the exercise brief before approving the notice.'
  for (const state of ['gateway_accepted', 'carrier_delivered', 'confirmed_read']) {
    const rows = deliveries.filter(d => d.state === state)
    expect(rows).toHaveLength(1)
    const { container, panel, unmount } = await readCard({
      ...notice, deliveries: rows, approval: { ...notice.approval!, reason },
    })
    const name = state === 'RECEIPT' ? 'SMS read confirmed' : 'SMS delivery details'
    const button = within(container).getByRole('button', { name, exact: true })
    expect(button.getAttribute('title')).toBe(name)
    expect(button.closest('[data-entry-witness]')).toBeNull()
    expect(within(container).getByText(reason)).toBeDefined()
    if (state === 'confirmed_read') {
      expect(panel.querySelector('.entry.confirmed')?.textContent).toContain('a first-party receipt')
    } else {
      expect(panel.querySelector('.entry.confirmed')).toBeNull()
      expect(panel.querySelector('.entry.presumed')?.textContent).toContain(state + ', no more — never a read')
    }
    unmount()
  }
})
"""


class SmsReadDetails(unittest.TestCase):
    def test_sms_receipt_cannot_give_the_button_a_confirmed_read_name(self):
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

            room = (web / ROOM).read_text()
            self.assertEqual(room.count(SLOT), 1)
            for receipt in ("gateway_accepted", "carrier_delivered"):
                with self.subTest(receipt=receipt):
                    (web / ROOM).write_text(room.replace(SLOT, SLOT + BUTTON.replace("RECEIPT", receipt)))
                    probe = SPEC.with_name("IndependentSmsReceipt.test.tsx")
                    (web / probe).write_text((web / SPEC).read_text() + OBSERVER.replace("RECEIPT", receipt))
                    observed = run(probe, "-t", "compares both SMS receipt types")
                    self.assertEqual(observed.returncode, 0, observed.stdout)
                    submitted = run(SPEC)
                    print(f"{receipt}: observed button name and title; submitted exit {submitted.returncode}")
                    self.assertNotEqual(submitted.returncode, 0, submitted.stdout)


if __name__ == "__main__":
    unittest.main()
