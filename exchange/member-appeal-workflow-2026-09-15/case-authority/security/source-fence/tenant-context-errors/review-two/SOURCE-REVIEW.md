# Typed tenant-context errors: bounded source approval

T0/off-cliff independent review. Read the complete successor, exact patch, README and binding manifest against the named captured predecessor. I authored none of this implementation. No application import, test, SQL or service ran.

**Disposition: approve the narrow source change; runtime qualification remains owed.** There is no unresolved concrete source finding in this delta.

The successor adds one `TenantContextError(ValueError)` and changes exactly twelve explicit guard raises. An independent AST normalization removing that class and restoring only those twelve constructor names equals the predecessor AST. The complete generated unified diff equals the supplied patch. All four manifest-bound inputs/artifacts match their hashes.

Messages and explicit causes survive, including the legacy session guard's backend-error wrapper. Registry ownership, UUID normalization, transaction entry/exit, rollback, SQL, lock order and predicates are unchanged. Existing `except ValueError` consumers still match; exact-type assertions and exception-class diagnostics can differ. The README states this limitation and does not claim all existing handlers are repaired.

The confession consumer must select this exact tenancy module once under the common package identity and explicitly exclude its actual exception class before domain translation. That avoids a second registry or a lookalike exception class. The known `people.assert_active_card` backend wrapper is a separate path: its direct PostgreSQL cause may be preserved by the proposed narrow phase exclusion. Ordinary missing/terminal-card branches have no backend cause and remain domain refusals. This source review does not approve an unseen consumer or promise universal error classification.

The predecessor's runtime evidence does not qualify this successor. Other prepared suites retain their recorded parent unless a separately reviewed selection changes it. No landing, production, whole-platform, deadline or new permission claim is made.

SHA-256 bindings:

- Predecessor: `bca1aee2214b29b47b7657806dee6b43cf78b9e8e0a93732885fab32642dd784`
- `candidate01/tenancy.py`: `bbd3d8f5368626b7d20ee5de02abc9ff69fb04a671029183a6fe6183e251a6cc`
- `candidate01/tenancy.patch`: `302248a31080048df237a90ce5479c7224cd424e3820d1f4cadd6c5aa9e4d690`
- `candidate01/README.md`: `aacf5a44645b085d2757ac8499c6a5b2797cac9fa1304011da0b7673779382be`
- `candidate01/SOURCE-BINDINGS.json`: `60dec52842d512652fbb8d7c0b29b301e3172cb178c5e9d2201164cf24572770`
