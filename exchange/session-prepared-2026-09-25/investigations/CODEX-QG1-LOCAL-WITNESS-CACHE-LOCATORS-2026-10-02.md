- **Cached user-site directory:** `/Users/deepankerseth/Library/Python/3.14/lib/python/site-packages`
- **Interpreter real path:** `/opt/homebrew/Cellar/python@3.14/3.14.3_1/Frameworks/Python.framework/Versions/3.14/bin/python3.14`

The inspected package directories and distribution metadata are directly under that cached directory. **Whether any required package additionally depends on `.pth` processing is unknown**; metadata alone did not establish that.

`-S` with literal `PYTHONPATH` naming W and this directory would avoid site startup, but successful imports remain untested. No new reads or runtime occurred.