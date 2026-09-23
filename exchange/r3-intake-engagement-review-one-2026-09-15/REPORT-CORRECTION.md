# Precision correction to the frozen report

The sentence “No provider, model, browser, network service, actual SMS carrier or real-data journey was exercised” in `REPORT.md` is overbroad about network service. The recorded run exercised its **disposable local PostgreSQL service over the assigned loopback port**. No external network service, provider, model, browser, actual SMS carrier or real-data journey was exercised. The command, database evidence and limitations elsewhere in the report remain accurate.

This append-only correction does not change either finding, the REFUSED verdict, the 9-method result or the original report/evidence hashes.
