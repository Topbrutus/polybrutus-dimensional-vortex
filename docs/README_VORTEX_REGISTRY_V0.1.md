# PolyBrutus Ω Vortex — Phase A Registry V0.1

**Status:** implemented prototype; canonical node registration only. Bridge discovery, scoring, path composition and cycle certification are not implemented in Phase A.

## Files

- \`polybrutus_vortex_registry.py\` — standard-library registry and adapters.
- \`test_vortex_registry.py\` — unit tests.
- \`VORTEX_BRIDGE_CONTRACT_V0.1.json\` — Draft 2020-12 record schema.
- \`registry/nodes.jsonl\` — append-only node registry created on first import.

## Canonical node fields

Each registered node identifies one object representation and one provenance version:

- \`family_id\` — explicit family supplied by the source or operator; otherwise marked \`unclassified:<name>\`.
- \`object_id\` — deterministic content identity for the represented object.
- \`node_id\` — deterministic identity for that object representation and source provenance.
- \`intrinsic_dimension\` — affine rank when coordinates are available; otherwise must be explicitly supplied for topology-only input.
- \`ambient_dimension\` — coordinate-space dimension.
- \`target_dimension\` — dimension requested for the generated representation, or null when not applicable.
- \`generator\` — engine, version, mode and parameters.
- \`representation_mode\` — EXPLICIT, MIXED or SYMBOLIC.
- \`temporal_state\` — OBSERVED, HISTORICAL, HYPOTHETICAL or PREDICTED.
- \`provenance\` — source path, engine version, source timestamp and SHA-256.

The registry does not infer a shape family from vertex counts. Unclassified objects remain explicitly unclassified until a family is provided.

## Import existing results

From PowerShell in this directory:

### Import the complete symbolic Infinity D3–D1000 run

\`\`\`powershell
python polybrutus_vortex_registry.py import-infinity --source "results\run_1796471088475562200.jsonl"
\`\`\`

This creates one symbolic node per dimension row. The seed parameters and exact source hash are preserved.

### Import the Universal cube report and its original mesh

\`\`\`powershell
python polybrutus_vortex_registry.py import-universal --report "results\cube_D6_variable_heights.json" --mesh "examples\cube.json" --family-id "polyhedron:cube"
\`\`\`

This creates a base-mesh node and a separate Cartesian interval-product node.

### Import the irregular heptagonal prism report

\`\`\`powershell
python polybrutus_vortex_registry.py import-universal --report "results\irregular_heptagonal_prism_D1000.json" --mesh "examples\irregular_heptagonal_prism.json" --family-id "polyhedron:irregular_heptagonal_prism"
\`\`\`

### Validate and inspect

\`\`\`powershell
python polybrutus_vortex_registry.py verify
python polybrutus_vortex_registry.py list --limit 20
python -m unittest -v test_vortex_registry
\`\`\`

### Topology-only input

If the mesh has no coordinates, affine rank cannot be measured from it. Supply the declared intrinsic dimension explicitly:

\`\`\`powershell
python polybrutus_vortex_registry.py import-mesh --source "examples\topology_only.json" --family-id "polyhedron:example" --intrinsic-dimension 3
\`\`\`

## Registry safety

- Imports are idempotent: importing the same unchanged source twice does not duplicate nodes.
- Existing registry records are parsed and validated before a write.
- A duplicate node ID with different content aborts without changing the registry.
- New registry content is written to a temporary file and atomically replaces the registry only after successful validation.
- Existing engine source files and prior result reports are not modified by this module.
- Source file hashes and timestamps are recorded. Registry records are not scientific proof of a bridge.

## Initial verified population — 2026-12-05

The registry currently contains 1002 nodes:
- 998 symbolic Infinity nodes covering D3 through D1000.
- 2 Universal nodes for the cube base and its D6 interval-product extension.
- 2 Universal nodes for the irregular heptagonal prism base and its D1000 interval-product extension.

The 1002 node IDs are unique. Reimporting the same three source files added zero records and identified all 1002 as unchanged. The registry is stored at `registry/nodes.jsonl`.

## Phase A limits

- No bridge search or automatic family inference.
- No claim that equal V/E/F values imply geometric equivalence.
- No physical interpretation of the vortex.
- Schema validation checks record structure, not mathematical truth.
- Full geometry comparison and cycle audits belong to later phases.
