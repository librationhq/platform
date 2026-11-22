"""Build the release Dockerfile and check what its final image installs and serves."""
from contextlib import ExitStack
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4

from dependencies import external_images, locked_wheels


class PackageMismatch(ValueError):
    pass


def check_inventory(expected, rows):
    installed = {}
    for name, version in rows:
        name = re.sub(r"[-_.]+", "-", name).lower()
        if name in installed:
            raise PackageMismatch(f"duplicate installed distribution {name}")
        installed[name] = version
    # The official Python base supplies pip through ensurepip.
    if "pip" not in expected:
        installed.pop("pip", None)
    if installed != expected:
        missing = sorted(expected.keys() - installed.keys())
        extra = sorted(installed.keys() - expected.keys())
        changed = sorted(name for name in installed.keys() & expected.keys() if installed[name] != expected[name])
        raise PackageMismatch(f"missing={missing}, extra={extra}, wrong version={changed}")


def check_receipt(expected, receipt):
    if receipt is None:
        raise ValueError("the final image has no runtime wheel installation receipt")
    names = set()
    for name, version, digest in receipt:
        name = re.sub(r"[-_.]+", "-", name).lower()
        if name in names or name not in expected or version != expected[name][0] or digest not in expected[name][1]:
            raise ValueError(f"unexpected or repeated wheel receipt for {name}")
        names.add(name)
    if expected.keys() != names:
        raise ValueError("the receipt is missing locked wheels")


def docker(*args, **kwargs):
    return subprocess.run(["docker", *args], check=True, text=True, **kwargs)


def output(*args):
    return docker(*args, stdout=subprocess.PIPE).stdout.strip()


INVENTORY = """from importlib.metadata import distributions
import json
from pathlib import Path
receipt = Path("/usr/local/share/spine-runtime-install.json")
rows = None
if receipt.is_file():
    rows = [(p["metadata"]["name"], p["metadata"]["version"], p["download_info"]["archive_info"]["hashes"]["sha256"])
            for p in json.loads(receipt.read_text())["install"]]
print(json.dumps([sorted((d.metadata['Name'], d.version) for d in distributions()), rows]))
"""

# This second container connects to the service through its network interface.
# It supplies no executable, argv, port override or application configuration to the service.
PROBE = """import json, time, urllib.error, urllib.request
url = 'http://api:8000/healthz'
client = urllib.request.build_opener(urllib.request.ProxyHandler({}))
deadline = time.monotonic() + 20
while time.monotonic() < deadline:
    try:
        with client.open(url, timeout=1) as response:
            good = (response.status == 200 and response.geturl() == url and
                    json.loads(response.read(1024)) == {'status': 'up'})
        print(json.dumps(good))
        break
    except (OSError, ValueError, urllib.error.URLError):
        time.sleep(.2)
else:
    print('false')
"""


def installed(image):
    return json.loads(output("run", "--rm", "--network", "none", "--entrypoint", "python3", image, "-c", INVENTORY))


def serves(image, observer, network):
    # docker create leaves the image's entry point, CMD, uid and internal port untouched.
    container = output("create", "--network", network, "--network-alias", "api",
                       "--env", "SPINE_TENANT_ID=00000000-0000-4000-8000-000000000735", image)
    try:
        docker("start", container, stdout=subprocess.DEVNULL)
        healthy = json.loads(output("run", "--rm", "--network", network, "--entrypoint", "python3",
                                    observer, "-c", PROBE))
        state = json.loads(output("inspect", "--format", "{{json .State}}", container))
        return healthy is True and state["Running"], state["Status"], state["ExitCode"]
    finally:
        docker("rm", "-f", container, stdout=subprocess.DEVNULL)


def verify(tree):
    tree = Path(tree).resolve()
    wheels = locked_wheels(tree / "packages/spine/requirements-runtime.txt")
    expected = {name: version for name, (version, _) in wheels.items()}
    prefix = f"spine-proof-{uuid4().hex}"
    with TemporaryDirectory(prefix="spine-image-") as empty, ExitStack() as cleanup:
        def build(label, fixture=None):
            tag = f"{prefix}:{label}"
            iid = Path(empty) / f"{label}.iid"
            args = ["build", "--quiet", "--iidfile", str(iid), "-t", tag]
            if fixture is None:
                # The release builds the repository context without selecting a target.
                docker(*args, ".", cwd=tree)
            else:
                docker(*args, "--network=none", "-f", "-", empty, input=fixture)
            cleanup.callback(docker, "image", "rm", tag, stdout=subprocess.DEVNULL)
            return tag, iid.read_text().strip()

        tag, subject = build("release")
        docker("network", "create", "--internal", prefix, stdout=subprocess.DEVNULL)
        cleanup.callback(docker, "network", "rm", prefix, stdout=subprocess.DEVNULL)
        # Only the opposite control needs the repository's pinned standalone Python base.
        # No Dockerfile text supplies a verdict about the release's actual packages or startup.
        sources = external_images((tree / "Dockerfile").read_text(encoding="utf-8"))
        bases = [ref for ref in sources if re.fullmatch(r"python:[^\s@]+@sha256:[0-9a-f]{64}", ref)]
        if len(set(bases)) != 1:
            raise ValueError("the fresh-stage control needs the repository's pinned Python base")
        copy_app = f"FROM {tag} AS installed\nFROM {bases[0]}\nWORKDIR /app\nCOPY --from=installed /app /app\n"
        service_cmd = 'CMD ["uvicorn", "packages.spine.api.app:app", "--host", "0.0.0.0", "--port", "8000"]\n'
        _, empty_stage = build("fresh-stage", copy_app + service_cmd)
        empty_rows, _ = installed(empty_stage)
        try:
            check_inventory(expected, empty_rows)
        except PackageMismatch as reason:
            observed = {name.lower() for name, _ in empty_rows}
            if observed.intersection({"uvicorn", "fastapi", "psycopg", "procrastinate"}):
                raise RuntimeError("fresh external stage unexpectedly contains an application dependency") from reason
            print(f"CONTROL fresh final stage rejected: {reason}", flush=True)
        else:
            raise RuntimeError("a fresh stage with the application copy passed the runtime lock")

        _, diagnostic = build("diagnostic", f'FROM {tag}\nCMD ["uvicorn","packages.spine.api.app:app","--version"]\n')
        # A build-stage-only default also picks the base Python command, despite a complete installed runtime.
        _, builder_only = build("builder-only", copy_app + "COPY --from=installed /usr/local /usr/local\n")
        for label, image in (("diagnostic", diagnostic), ("builder-only", builder_only)):
            rows, receipt = installed(image)
            check_inventory(expected, rows)
            check_receipt(wheels, receipt)
            outcome = serves(image, subject, prefix)
            if outcome != (False, "exited", 0):
                raise RuntimeError(f"{label}: expected a clean exit without /healthz, got {outcome}")
            print(f"CONTROL {label} had all locked packages and exited 0 without serving", flush=True)

        wrap = service_cmd.replace(', "packages.', ', ' + chr(92) + '\n    "packages.')
        _, inherited = build("inherited", f"FROM {tag} AS serving\n{wrap}FROM serving\n")
        for label, image in (("inherited continued default", inherited), ("release final image", subject)):
            rows, receipt = installed(image)
            check_inventory(expected, rows)
            check_receipt(wheels, receipt)
            healthy, status, code = serves(image, subject, prefix)
            if not healthy:
                raise RuntimeError(f"{label}: default command did not serve /healthz on port 8000 ({status}, {code})")
            print(f"PASS {label} {image}: {len(expected)} locked packages; GET /healthz on 8000 returned 200 "
                  f"and {{\"status\":\"up\"}}; actual distributions: {json.dumps(rows)}", flush=True)


if __name__ == "__main__":
    verify(sys.argv[1] if len(sys.argv) > 1 else ".")
