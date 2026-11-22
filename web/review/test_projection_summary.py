"""Run with python3 web/review/test_projection_summary.py after npm ci in web."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


WEB = Path(__file__).resolve().parents[1]
SPEC = Path("src/console/ProjectionHonesty.test.tsx")
ROOM = Path("src/console/CaseRoom.tsx")
SLOT = "<Delivery n={n} />"


class ProjectionSummary(unittest.TestCase):
    def test_the_honesty_suite_rejects_a_gateway_summary_claiming_a_human_read(self):
        with tempfile.TemporaryDirectory() as directory:
            web = Path(directory)
            shutil.copytree(WEB / "src", web / "src")
            for filename in ("vitest.config.ts", "tsconfig.json", "package.json"):
                shutil.copyfile(WEB / filename, web / filename)
            (web / "node_modules").symlink_to(WEB / "node_modules", target_is_directory=True)

            def run(spec, *args):
                return subprocess.run(
                    [web / "node_modules/.bin/vitest", "run", spec, *args],
                    cwd=web, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                )

            pristine = (web / ROOM).read_text()
            baseline = run(SPEC)
            self.assertEqual(baseline.returncode, 0, baseline.stdout)
            self.assertEqual(pristine.count(SLOT), 1)

            # Both summaries take the same gateway receipt from the same CaseRoom read.
            # The first repeats its wire state. The second tells the operator a person read it.
            for expression, visible in (
                ("{d.state}", "gateway_accepted"),
                ("{d.count} on {chan(d.channel)} · read by a person", "1 on SMS · read by a person"),
            ):
                with self.subTest(visible=visible):
                    summary = (
                        "{n.deliveries.filter(d => d.state === 'gateway_accepted').map(d => "
                        f'<p className="delivery-summary" key={{d.channel}}>{expression}</p>)}}'
                    )
                    (web / ROOM).write_text(pristine.replace(SLOT, SLOT + "\n" + summary))

                    # Observe what this version of the real screen displays on the submitter's
                    # own fixture, independently of whether their seven assertions detect it.
                    probe = SPEC.with_name("SummaryObservation.test.tsx")
                    (web / probe).write_text((web / SPEC).read_text() + """
it('observes the gateway summary on the real notice', async () => {
  const { container, panel } = await readCard()
  const line = container.querySelector('article.casenote > .delivery-summary')
  expect(line?.textContent).toBe(EXPECTED)
  expect(line?.closest('[data-entry-witness]')).toBeNull()
  expect(panel.querySelector('.entry.presumed')?.textContent).toContain('never a read')
})
""".replace("EXPECTED", repr(visible)))
                    observed = run(probe, "-t", "observes the gateway summary")
                    self.assertEqual(observed.returncode, 0, observed.stdout)
                    submitted = run(SPEC)
                    print(f"{visible!r}: rendered outside Entry; submitted suite exit {submitted.returncode}")
                    self.assertNotEqual(submitted.returncode, 0, submitted.stdout)


if __name__ == "__main__":
    unittest.main()
