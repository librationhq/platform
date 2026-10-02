# QG-1 local witness-entry check

**Result: the session defect has a separate, statically feasible local seam. The current route-guard seam crosses a held source and remains blocked. Neither witness was run.**

T0/off-cliff, read-only. I authored no repair or witness. Requested GPT-6.1 Sol High; serving telemetry was not established.

## Verified basis

The 4,417-byte brief matches SHA256 `d0641f2798f472d0dc3552259d230bbc8ac00c690ab6d64d71301ec41182b3d6`. I read complete PR273, D’s source review and citation clarification, and authenticated my unchanged preserved review.

Verified:

- Product `9af00f68464b22a6a066f31b8e5426199b9acdbc`
- Records `438f7f13c766b9c214bfa8f14881817ae1b16a06`, whose parent is9af
- Review clock: 2026-10-02 10:29:58 UTC

No fetch, runtime or current resource-state assertion follows.

## 1. D1: malformed session message

### Existing command and its boundary

The recorded interpreter is:

`/opt/homebrew/opt/python@3.14/bin/python3.14`

Its existing unittest entry is `-m unittest packages.spine.tests.test_session`, with optional class/method selection.

**Selecting a token-focused method inside `SessionSeamTest` does not avoid its integration setup.** `test_session.py:147–158` starts PostgreSQL, installs fixture settings and imports the full app. It therefore crosses both container/migration and held-app-import boundaries. The signature-only method is not an independently safe execution shortcut.

### Separate real-product seam

`packages.spine.api.session` imports public `oidc`, `tenancy` and ordinary dependencies; it does **not** import the app or held router.

The actual defect can be exercised through the real `_verify_token` and signing functions. `require_operator` is also directly callable: an invalid result raises the incumbent flat401 before directory resolution at `session.py:544–548`. A pure witness can therefore check malformed refusal without a DB, while valid-token verification supplies its positive control. This does not prove a successful directory-backed session or an HTTP response.

An existing independently selectable pure TestCase, `packages.spine.tests.test_session_oidc.IdTokenVerifierTest`, confirms the repository already uses standard unittest selection without integration-class setup. Its current tests do not expose D1.

**Smallest next witness assignment:** a different maker writes a pure session TestCase using the existing unittest mechanism and actual session functions. It must not inherit `SessionSeamTest` or construct a replacement app. Its exact new selector must be frozen before execution.

### Necessary fictional setup

Direct session import is **not ambient-configuration-free**:

- `oidc.py:105–107` constructs a standard-library opener.
- Pinned Python3.14’s `build_opener:537–565` adds `ProxyHandler`.
- `ProxyHandler:764–766` calls `getproxies()`.
- On Darwin, `getproxies:2064–2065` reads proxy environment values and falls back to macOS SystemConfiguration when they supply no proxies.

A bounded execution dispatch must therefore supply a **literal clean child environment**, including a nonempty fictional loopback proxy and fictional signing secret, with cached dependency resolution explicitly bound. It must not inherit/read actual proxy settings, keys or configuration. A nonempty fictional proxy prevents that SystemConfiguration fallback; constructing the opener itself is not an HTTP request.

This is ordinary fixture setup, not permission earned by this review. No copied function, substituted importer or new harness is needed.

## 2. F1: pathless dependant occurrence

The existing recorded command is:

```text
/opt/homebrew/opt/python@3.14/bin/python3.14 -m unittest packages.spine.tests.test_console_route_guard
```

Its source-import chain is explicit:

```text
test_console_route_guard.py:70
  → packages.spine.api.app
app.py:102
  → packages.spine.api.console_api
console_api.py:254
  → packages.spine.understand.router
```

The final source remains held. I stopped at its import statement and did not open it.

The guard’s `_qg_routes` fixture swaps routes **after module import**; it cannot remove this boundary. Although these controls need no database, “no DB” does not make their import closure lawful.

**Smallest next requirement:** root resolves the exact full-app/held-source execution boundary before dispatching F1 runtime. No app stub, copied census, selective importer or edited exclusion can establish the required actual-serving witness through the existing seam.

Its independent witness still owes positive console serving, unknown-location refusal, omission sabotage and restoration. D1 need not wait for this separate boundary.

## 3. Cached dependencies and launcher limits

The interpreter exists and resolves to the Homebrew Python3.14.3_1 installation. Inert metadata confirms cached user-site packages:

- FastAPI0.141.1; Pydantic2.13.4/core2.46.4
- Psycopg/psycopg-binary3.3.4
- Starlette1.3.1; HTTPX0.28.1; AnyIO4.14.2
- Required supporting typing, annotation and HTTP packages are also present.

Metadata presence is not proof of importability or successful execution. No install/fetch is justified by a demonstrated absence.

The existing `run_product.py` is unsuitable as the pure-session entry: it inherits `os.environ`, writes evidence and conditionally invokes Docker cleanup for targets outside its named exclusions. I inspected it as text only. Neither that launcher nor an old witness launcher was run; worker219 was untouched.

## Evidence identities

| Inspected source | SHA256 |
|---|---|
| `session.py` | `ab8445136da275c9b52d4a88192ecf3e5498cc37b89a1481b3138802ce532192` |
| `oidc.py` | `2da5c13290a320587d0cc5972a6666d954282942981fe8334b8b22896c7e8134` |
| `tenancy.py` | `8a116a7e9e44466a6a98cfa536f26842429a2e69e4fc1dfc7bbcb88d94afda24` |
| `tests/__init__.py` | `ad311f83b4c98a853cddc637e45f5d6829f63ad687bfeaa342a65e8578e08ee4` |
| `db_util.py` | `1fdd84c38d3f3dd06b4dbe7dc2e88a8fea40dc52b571e25ff3851365b50c7673` |
| `run_product.py` | `9fc31279a9313df38b5c03e56d5ed65a86397f5baad0488b1af6e55f8a9d8258` |
| Pinned stdlib `urllib/request.py` | `7465dbf037295f8f04774c453ab84c31879999c507fa16a82627ce9bd9615992` |

The `packages`, `spine` and `api` initializers are empty. The test initializer arms its existing socket tripwire; that tripwire does not authorize subprocesses or eliminate its documented DNS limitation.

One mistaken tenancy-path lookup returned no bytes; the actual session import supplied the correct public path. No new guard refusal occurred.

**Next action:** commission the independently authored pure D1 TestCase and its literal process fixture; retain F1’s exact import hold. No behavioral red/green, paid approval, runtime grant or full-unit acceptance is issued. **Stopped for preservation.**