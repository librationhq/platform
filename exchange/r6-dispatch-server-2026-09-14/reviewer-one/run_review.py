"""Reuse inspected finite overlay/DB containment, changing only our worker/suite.

The parent packet runner itself remains unchanged. No maker/peer result is read.
"""
from pathlib import Path
import sys

sys.dont_write_bytecode = True
packet = Path(__file__).resolve().parent.parent
code = (packet / 'run.py').read_text()
old = "choices=(4271, 4272)"
assert code.count(old) == 1
code = code.replace(old, "choices=(4277,)")
old = "label = 'r6-dispatch-review'"
assert code.count(old) == 1
code = code.replace(old, "label = 'r6-dispatch-review-one-4277'")
old = 'suite = unittest.defaultTestLoader.loadTestsFromTestCase(module.DispatchReview)'
assert code.count(old) == 1
code = code.replace(old, "independent = load('r6_dispatch_independent_one', HERE / 'reviewer-one/probe.py')\n"
    "suite = unittest.defaultTestLoader.loadTestsFromTestCase(independent.IndependentDispatch)")
assert sys.argv[1:] == ['--worker', '4277']
exec(compile(code, str(packet / 'run.py'), 'exec'), {'__file__': str(packet / 'run.py'), '__name__': '__main__'})
