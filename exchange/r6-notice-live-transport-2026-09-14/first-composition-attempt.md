# First composition attempt

The first root composition omitted the isolated snapshot's link to the existing
web/node_modules. Vitest ran the 46 dependency-free adapter cases but seven React
suites failed to import; TypeScript could not resolve React/test libraries and
exited 2. This is a root harness error, not a source verdict or a 364-test pass.
The original composed-tests.txt and composed-typescript.txt remain preserved.
A read-only dependency link now supplies existing installed packages; no package
was installed or actual product changed. The next run will use the separately
frozen parser successor, so v2 source bindings remain historical.
