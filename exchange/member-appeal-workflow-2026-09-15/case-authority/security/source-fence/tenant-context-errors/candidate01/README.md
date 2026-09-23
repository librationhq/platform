# Typed tenant-context failures — prospective source change

T0/off-cliff source preparation. In the correction phase draft, a lower tenant
guard can raise ValueError, its writer savepoint can roll back, and the later
cookie check can succeed. A broad domain handler then turns the integration
failure into a normal409 refusal. In particular, the existing session guard
wraps database query failures in ValueError. This is error classification, not
a demonstrated authorization bypass.

This successor adds TenantContextError(ValueError) and uses it for every explicit
guard raise in the selected tenancy module. Guard predicates, SQL, locking,
registry state, rollback, messages and exception causes are unchanged. Existing
except ValueError callers still catch these failures. Consumers that distinguish
infrastructure failures must explicitly exclude the new subtype before their
domain translation. Exception-class names in diagnostics do change; exact-type
consumers require review. This does not silently fix all current handlers.

AST comparison, after removing the class and restoring only raised constructor
names, is identical to the parent. No application imports or tests ran. Prior
runtime evidence for the parent does not automatically qualify this successor.
The current correction draft must bind this exact module and import its actual
exception class; no message matching, duplicated guard or second owner registry
is introduced. Other prepared suites retain their recorded parent unless an
explicit reviewed successor selects this file.
