# Budget source replay: narrow identifier correction

T0, off-cliff, exchange-only maker preparation; disabled and unselected. The prior source and actual failed run remain unchanged. No target import, SQL, test, runtime, Git, provider or parked-package operation was performed for this correction.

The actual nine-method budget run at `../rehearsal-v1/run01/tests.txt` reports eight passes and one error. Its sealed-source/raw-cleanup method reaches `read_fictional_budget_stop` and raises PostgreSQL `AmbiguousColumn`: the bare `payload` in `proof.payload=payload-'_actor'` could name the function-local variable or `spine.events.payload`. That error prevents the sealed-source check; it does not establish successful raw cleanup or replay afterward.

This successor renames only that function-local variable to `expected_payload`, at its declaration and three references. The pending source comparison, exact sealed event/actor comparison, identity/population checks, arithmetic, locks, roles, exceptions, helper and tests are otherwise byte-identical. Replacing `expected_payload` back with `payload` reproduces the entire predecessor schema exactly. There is no behavior or policy redesign.

I inspected every declaration and embedded query in the whole extension for the analogous variable-versus-column collision, including `fictional_budget_shape`, the snapshot SQL, both budget functions, the population trigger and the three queue overrides. No additional concrete collision was found: record field reads are qualified and remaining scalar names do not overlap the referenced query columns. This is static inspection, not PostgreSQL compilation or proof of every dynamic branch.

The failed input SHA is `1cff592d382ee72683a96141398be2243dfdd5a7247e270505626e95dcf7ecf3`. The source helper remains `../budget.py` at `46e5bc23982c39ddda0995a9c5130c2877ff2786c66c44d01bebcda710aea547`. No test or helper changed. Independent source review and a preserved, exactly bound finite successor run remain required; the maker makes no qualification claim.
