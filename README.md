# PolyBrutus Dimensional Vortex â€” Phase A Registry

**Version 0.1.0 Â· 5 December 2026 Â· Gabriel St-Pierre**

## Abstract

PolyBrutus Dimensional Vortex is a research framework for recording geometric objects and evaluating typed correspondences between representations that may have different intrinsic dimensions, ambient dimensions, combinatorial structures or metric geometries.

The intended pipeline is:

    REGISTER â†’ NORMALIZE â†’ EXTRACT â†’ PROPOSE â†’ EVALUATE â†’ CERTIFY â†’ COMPOSE â†’ AUDIT

A bridge must carry its correspondence type, coverage, metric residual, invariant changes, reversibility status, provenance and reproducible evidence. Multiple candidate paths are retained rather than collapsed into one opaque score.

## Release status â€” Phase A only

PHASE_A_IMPLEMENTED_AND_VERIFIED

Implemented and included:
- deterministic canonical node and object identifiers;
- source adapters for Infinity JSONL, Universal reports and raw mesh JSON;
- separate intrinsic, ambient and target dimensions;
- SHA-256 provenance and evidence references;
- append-only JSONL registry with idempotent imports;
- duplicate-ID conflict detection and atomic replacement after validation;
- JSON Schema Draft 2020-12 contract;
- 1,002 registered nodes in the included snapshot.

Not implemented in this release: bridge discovery, bridge scoring, path composition, Vortex graph execution and cycle audits. The framework does not claim that a transition engine is already complete.

## Verification

Python 3.12 was used for the release verification.

    python -m unittest -v test_vortex_registry
    python polybrutus_vortex_registry.py verify
    python polybrutus_vortex_registry.py list --limit 20

The Phase A unit suite passed 12/12 tests. The included snapshot contains 998 symbolic Infinity nodes covering D3â€“D1000, two cube nodes and two irregular-heptagonal-prism nodes. The original source result files and example meshes used by the adapters are included under results/ and examples/.

The module uses the Python standard library. The optional jsonschema package enables full Draft 2020-12 schema validation.

## Scientific boundaries

- A registry entry is a versioned representation, not proof of a bridge.
- Equal vertex/edge/face counts do not imply metric equivalence.
- Intrinsic dimension, ambient dimension and target dimension are distinct.
- A symbolic D1000 representation is not expanded into an explicit vertex list.
- A return of selected invariants is not proof of exact geometric identity.
- The Vortex is a mathematical relation network, not a physical vortex or a claim of physical dimensional travel.

## Repository layout

- polybrutus_vortex_registry.py â€” Phase A registry and adapters.
- test_vortex_registry.py â€” 12 unit tests.
- VORTEX_BRIDGE_CONTRACT_V0.1.json â€” node, bridge and cycle record schema.
- registry/nodes.jsonl â€” 1,002-node snapshot.
- results/ and examples/ â€” source artifacts referenced by the snapshot.
- docs/DIMENSIONAL_VORTEX_SPEC_V0.1.md â€” full French mathematical and architectural specification.
- docs/README_VORTEX_REGISTRY_V0.1.md â€” registry usage guide.

## Zenodo record

DOI: 10.5281/zenodo.24864948 — https://doi.org/10.5281/zenodo.24864948 (published 2026-12-05).

## License

Code: MIT (LICENSE). Scientific documentation and registry data: CC BY 4.0 (LICENSE-DOCS).
