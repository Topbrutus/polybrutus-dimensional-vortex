# Release verification â€” PolyBrutus Dimensional Vortex Phase A 0.1.0

Date: 2026-12-05  
Python: 3.12.10

## Tests

python -m unittest -v test_vortex_registry

Result: 12/12 PASS.

Coverage includes Infinity JSONL parsing, malformed-row rejection, mesh rank extraction, explicit dimensions for topology-only meshes, schema fail-closed behavior, idempotent imports, duplicate-ID rejection, atomic rollback on collisions, Universal report pairing, and metric mismatch rejection.

## Registry snapshot

- Total records: 1,002
- Unique node IDs: 1,002
- Symbolic Infinity nodes: 998 (D3 through D1000)
- Universal cube nodes: 2
- Irregular heptagonal prism nodes: 2
- Reimport result in the source checkpoint: 0 new records; all 1,002 recognized as unchanged.

## Related source-engine evidence

The source checkpoint also recorded:
- Infinity baseline: 60 small explicit comparisons and 20 D1000 symbolic checks passed.
- Ten-polyhedron combinatorial suite: 10 passed.
- Universal geometry engine suite: 10 passed.
- Existing engine files and reports were preserved during Phase A.

These related-engine results are contextual evidence; the 12 tests above are the test suite included in this repository.

## Not implemented

Bridge discovery, bridge scoring, path composition, graph traversal and cycle audits remain future phases. Registry membership alone does not certify geometric equivalence.
