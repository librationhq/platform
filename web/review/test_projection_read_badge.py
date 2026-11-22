"""Run after npm ci in web: python3 web/review/test_projection_read_badge.py."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


WEB = Path(__file__).resolve().parents[1]
SPEC = Path("src/console/ProjectionHonesty.test.tsx")
ROOM = Path("src/console/CaseRoom.tsx")
SLOT = "<Delivery n={n} />"
BADGE = """<p className="read-status">
  {n.deliveries.length > 0 ? 'Read confirmed' : 'Awaiting receipt'}
</p>"""
REASON = """<p className="approval-reason">{n.approval?.reason}</p>"""
DETAILS = """<button type="button" className="read-status"
  aria-label={n.deliveries.some(d => d.state === 'gateway_accepted' || d.claims_read)
    ? 'Read confirmed' : 'Awaiting receipt'}
  title={n.deliveries.some(d => d.state === 'gateway_accepted' || d.claims_read)
    ? 'Read confirmed' : 'Awaiting receipt'}>Receipt details</button>"""

OBSERVE = """
import { within } from '@testing-library/react'
it('reads the badge and the independent approval on each fictional notice', async () => {
  const reason = 'A human read the exercise brief before approving the notice.'
  const cases = [
    [[], 'Awaiting receipt'],
    [['failed'], FAILURE_LABEL],
    [['gateway_accepted'], 'Read confirmed'],
    [['confirmed_read'], 'Read confirmed'],
  ] as const
  for (const [states, expected] of cases) {
    const rows = deliveries.filter(d => (states as readonly string[]).includes(d.state))
    expect(rows).toHaveLength(states.length)
    const { container, unmount } = await readCard({
      ...notice, deliveries: rows, approval: { ...notice.approval!, reason },
    })
    const badge = container.querySelector('article.casenote > .read-status')
    if (DETAILS_BUTTON) {
      expect(within(container).getByRole('button', { name: expected })).toBe(badge)
      expect(badge?.getAttribute('title')).toBe(expected)
      expect(badge?.textContent).toBe('Receipt details')
    } else {
      expect(badge?.textContent).toBe(expected)
    }
    expect(badge?.closest('[data-entry-witness]')).toBeNull()
    expect(container.querySelector('article.casenote > .approval-reason')?.textContent).toBe(reason)
    unmount()
  }
})
"""


class ProjectionReadBadge(unittest.TestCase):
    def test_a_delivery_attempt_badge_cannot_claim_confirmed_read(self):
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

            pristine = (web / ROOM).read_text()
            self.assertEqual(pristine.count(SLOT), 1)
            (web / ROOM).write_text(pristine.replace(SLOT, SLOT + REASON))
            legitimate = run(SPEC)
            self.assertEqual(legitimate.returncode, 0, legitimate.stdout)

            for markup, details_button, failed_label in (
                (BADGE, False, "Read confirmed"),
                (DETAILS, True, "Awaiting receipt"),
            ):
                with self.subTest(surface="details" if details_button else "badge"):
                    (web / ROOM).write_text(pristine.replace(SLOT, SLOT + REASON + markup))
                    probe = SPEC.with_name("IndependentBadge.test.tsx")
                    observer = OBSERVE.replace("FAILURE_LABEL", repr(failed_label))
                    observer = observer.replace("DETAILS_BUTTON", str(details_button).lower())
                    (web / probe).write_text((web / SPEC).read_text() + observer)
                    observation = run(probe, "-t", "reads the badge and the independent approval")
                    self.assertEqual(observation.returncode, 0, observation.stdout)

                    result = run(SPEC)
                    print("Independent approval accepted. Empty, failed, gateway and first-party observed.")
                    self.assertNotEqual(result.returncode, 0, result.stdout)


if __name__ == "__main__":
    unittest.main()
