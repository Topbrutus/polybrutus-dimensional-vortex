# V0.2 local verification - 2026-12-06

Baseline Git HEAD: 61656b278c2bb0958fc3c8a50bae1b6b3818ed52
Python 3.12.10; jsonschema 4.26.0.
- 23/23 unit tests PASS in 0.959 s (12 historical, 4 integration, 7 portable).
- Phase A verification: PASS; 1002 records, 1002 unique IDs; Draft 2020-12.
- 998 historical records: exact agreement for vertex counts, pair counts, and
  sum of squared distances, D3 through D1000.
- Symbolic cube and polygon at D1 billion; Omega D1 billion; Universal D1000.
- Exact product bridges: small cube pairwise distances and left inverse; symbolic
  polygon D2 to D1 billion; cube D1 to D1 billion.
- Tampered bridge and hash/identity checks rejected.
- Project reads restricted to repository after loading jsonschema, with working
  directory docs/: PASS. Initial harness incorrectly blocked installed jsonschema
  metaschema resources; fixed by preloading the dependency, not by altering product code.
- Existing tracked files unchanged (git diff --exit-code).
- This is not independent peer review or a cross-platform fresh installation.
