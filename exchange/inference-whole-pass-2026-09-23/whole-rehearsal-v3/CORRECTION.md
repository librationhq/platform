# Whole instrument scope correction

Independent static review found that v2 inherited an AF_UNIX socket-constructor allowance inconsistent with the whole fixture's AF_INET-only contract, and stale metadata describing a removed twelve-entry admission diagnostic. V3 removes those two inherited remnants. The existing numeric loopback endpoint rules and explicit native-libpq qualification limit remain. V1/v2 were never invoked and remain preserved. All selected tests/product/SQL/runtime/budgets and exact28 collection are unchanged. Independent review still precedes enabling.
