# Pipeline persistence import preparation — 2026-09-19

Reviewer: `/root/import_authority_audit`. T0/off-cliff, finite source inspection.
This report is the only write. No target import, installation, network, database,
test, provider or Git action occurred. The qualified runtime is unchanged.

**The seven persistence tests do not need prompts, a provider, FastAPI, an HTTP
client, or a full pipeline import.** Their actual local closure can retain real
Pydantic validation through the selected runs module and public contracts module.
Exact third-party resolution and execution readiness remain outstanding.

## Newly read sources

| Source | Bytes | SHA256 |
| --- | ---: | --- |
| `packages/spine/understand/contracts.py` | 21827 | `679463cae233fafe3013a8b66f7c5dfb33b545f61d67289d49e3011f8d175839` |
| `packages/spine/understand/runs.py` | 23816 | `db6ee5b2522cb9da7f0a6859192837b70a67a7be0f6320faed100fbc1d22db0d` |
| Selected case-access runs, path below | 23998 | `0832f30970b3b63b835f75863cbdaddc4e3e2b4e65452674a4bc986ad9c3c40a` |
| `packages/spine/pyproject.toml` | 622 | `54725f913ab12c9a29e0d4f8e5edf517eab737dbd30f641ba4a25c79133620c1` |

Selected runs is
`exchange/member-appeal-workflow-2026-09-15/case-authority/security/case-access/candidate01/files/packages/spine/understand/runs.py`.
I read public contracts/runs completely and compared the selected runs using an
exact text diff. Its only changes are the `appeal_security_fence` import and the
source-entry call/comment at the start of `record_step`; the rest is identical.

Contracts imports only future annotations, stdlib `typing.Literal`, and Pydantic
`BaseModel`, `ConfigDict`, `Field`, `field_validator`. Import constructs twelve
model classes, field metadata, constants and the claim-type map. Two field
validators use `@field_validator` and `@classmethod`; class construction invokes
Pydantic's machinery. `_STRICT` means extra fields forbidden and models frozen;
it is not a declaration that all field coercion is disabled. There is no local
prompt/provider import, file access, connection or top-level dispatch in this
source. This source observation does not qualify Pydantic's own initialization.

Runs imports stdlib hash/JSON/typing, Pydantic `ValidationError`, and actual
contracts. Initialization builds constants and a `NamedTuple`; database effects
are inside called functions. `parse_response` uses actual `model_validate`, catches
actual `ValidationError`, and returns actual `Abstained`. `record_step` calls it,
withholds named prose fields, serializes through `model_dump`, and writes the run
and staging event together. The tests' invalid raw U1 string therefore exercises
model validation, not JSON decoding. No parser substitute is needed or justified.

## Minimal selected local closure

The existing `machine-owner/pipeline-tests/PREPARATION.json` remains the selection
basis. All paths in this paragraph are under
`exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/`.

- Load typed `tenant-context-errors/candidate01/tenancy.py` as
  `packages.spine.tenancy`, then `candidate01/security_fence.py` as
  `appeal_security_fence`. Their re-derived hashes match `bbd3d8f5…` and `b5da4162…`
  in that preparation. Both were read in full. Tenancy creates a frozen dataclass,
  weak registry and lock at import; fence creates exception types and a map. Their
  external dependency is real psycopg; other imports are stdlib.
- Load public contracts, then the selected runs as
  `packages.spine.understand.runs`. Preserve the same actual class/function
  identities across these modules and the adapter.
- Extract only the eight named functions and `_MAY_START` from the bound pipeline
  (`d689c83f…`) into `pipeline_persistence_owner`, retaining future annotations
  and the two `contextlib.contextmanager` decorators. Static AST/symbol inspection
  confirms these nodes contain no imports. Their non-builtin dependencies are
  `contextlib`, `json`, real `psycopg`/`pq`, selected tenancy's three named objects,
  the actual source-entry function, and selected `record_step`, plus each other.
  No prompt/provider function or additional product module is needed.
- Load the exact seven-method test module (`2a2490db…`). Its import statements
  contain only stdlib, psycopg and the selected modules above. I inspected its
  import/initialization region and AST, not every test body in this assignment;
  existing full test reviews remain necessary evidence.

`packages/__init__.py`, `packages/spine/__init__.py`, and
`packages/spine/understand/__init__.py` are each zero bytes, SHA256
`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.
A future finite loader can bind those real empty package initializers and the
selected module origins; it need not discover or import neighboring modules.

## Smallest sound successor runtime

The project pins psycopg[binary] 3.3.4, FastAPI 0.141.1, Uvicorn 0.52.0 and
Procrastinate 3.9.0, with optional HTTPX 0.28.1. **It does not directly pin
Pydantic or its transitive/native closure.** The contracts use Pydantic v2 APIs;
neither a compatible exact version nor all its dependency requirements can be
established from this project declaration alone.

Next, inspect the declared FastAPI wheel's actual dependency metadata, choose a
compatible exact Pydantic version, and resolve/pin its complete ordinary runtime
closure from actual wheel metadata. A fresh successor environment needs the
already selected psycopg closure plus that Pydantic closure; the seven tests do
not require installing the server, scheduler, or HTTP packages themselves. Do not
guess native-core/transitive versions or mutate the existing bound environment.

Before database execution, independently review archive/install bindings, package
initialization and dynamic discovery behavior, source/native origins, and a
bounded import/validation preflight. Preserve real validation and decorators.
Then review the exact test launcher, historical schema basis and owned lifecycle.
These source findings permit that preparation; they establish no runtime pass,
full pipeline qualification, model quality, protected storage, or real-use safety.
