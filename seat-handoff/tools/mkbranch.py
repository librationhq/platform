# Create a branch holding one added file on top of a base commit, through the GitHub API (no clone). GH_TOKEN in env.
# usage: mkbranch.py <base sha> <branch> <repo path> <local file> <message file>
import base64, hashlib, json, subprocess, sys
base, branch, path, local, msgfile = sys.argv[1:6]
REPO = "repos/librationhq/platform"
def api(method, url, body=None):
    cmd = ["gh", "api", "-X", method, url] + (["--input", "-"] if body is not None else [])
    r = subprocess.run(cmd, input=json.dumps(body) if body is not None else None, capture_output=True, text=True)
    if r.returncode: sys.exit(f"FAILED {method} {url.split('?')[0]}")
    return json.loads(r.stdout)
data = open(local, "rb").read()
blob = api("POST", f"{REPO}/git/blobs", {"content": base64.b64encode(data).decode(), "encoding": "base64"})
assert blob["sha"] == hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
base_tree = api("GET", f"{REPO}/git/commits/{base}")["tree"]["sha"]
tree = api("POST", f"{REPO}/git/trees", {"base_tree": base_tree, "tree": [{"path": path, "mode": "100644", "type": "blob", "sha": blob["sha"]}]})
commit = api("POST", f"{REPO}/git/commits", {"message": open(msgfile).read(), "tree": tree["sha"], "parents": [base]})
ref = api("POST", f"{REPO}/git/refs", {"ref": f"refs/heads/{branch}", "sha": commit["sha"]})
print(json.dumps({"blob": blob["sha"], "tree": tree["sha"], "commit": commit["sha"], "ref": ref["ref"]}))
