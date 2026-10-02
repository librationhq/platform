## Append-only citation clarification

The shortened `test_session.py` citations in my review refer to **`packages/spine/tests/test_session.py` at candidate commit `9af00f68464b22a6a066f31b8e5426199b9acdbc`**. They were correct for that candidate, but should have stated the revision explicitly.

| Witness | Candidate `9af…` lines | Main `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b` lines |
|---|---:|---:|
| `test_a_NON_ASCII_signature_refuses_and_does_NOT_raise` | 240–253 | 124–137 |
| `test_the_constant_time_compare_is_TOTAL_over_every_str` | 255–273 | 139–157 |
| `qg_refusal_matrix` | 31–124; seven conditions at 70–77 | Absent |
| `test_every_data_read_requires_a_live_local_witnessed_session` | 509–511 | Absent |

Exact file identities:

- **Candidate:** 28,319 bytes; Git blob `9f08680c9bd06d170280b6bb61368b00cc291517`; SHA256 `3b8084a8e812946b5bf924634ece51d873e7f9e4a9f32415237f80a1ae4ebdfb`.
- **Prescribed C `origin/main`:** 23,377 bytes; Git blob `7e526777cae43430fb1f781116f57f4de029f129`; SHA256 `71d2fa12000c449da9dc6a1587e076f6afebb8dae6ae288d3d6f07a3a4d2cd7c`.

Both inherited witness definitions are byte-identical across these revisions. Neither tests a non-ASCII message half reaching `_sign`; the candidate’s matrix also omits that input. The source finding and bounded verdict remain unchanged.

Inert reads only; no writes or execution. **STOP.**