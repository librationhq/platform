# Exact whole28 collection correction

Static root inspection found that the v1 child loads only the journey module, whose explicit load_tests returns its own22 methods. Importing the cleanup module does not add its6. The v1 instrument is preserved and was never invoked. V2 adds exactly two named test modules and combines their explicit suites, retaining the existing exact28 identity check. No test/product/runtime/SQL/clock/guard change. Independent instrument review remains required before enabling.
