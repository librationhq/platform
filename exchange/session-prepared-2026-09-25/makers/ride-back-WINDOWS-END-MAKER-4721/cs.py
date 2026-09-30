"""check_source() over the current directory's tree (run.sh proves it is
WT's root): prints PASS or REFUSED with the instrument's own sentence."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path.cwd()))
from tools import stranger  # noqa: E402

try:
    contract = stranger.check_source(pathlib.Path.cwd())
except stranger.capture.Refused as exc:
    print(f"check_source: REFUSED — {type(exc).__name__}: {exc}")
    sys.exit(1)
print(f"check_source: PASS — {len(contract['files'])} files, "
      f"required_ids {len(contract['required_ids'])}")
