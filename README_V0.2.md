# PolyBrutus Dimensional Vortex - V0.2 release candidate

Author: Gabriel St-Pierre (Topbrutus). AI-assisted software implementation.
Status: local candidate, not a published Zenodo version.
Predecessor: Phase A v0.1.0, DOI 10.5281/zenodo.24864948.
Related work: PolyBrutus Omega, DOI 10.5281/zenodo.24859485.

## Abstract
This candidate replaces a finite *coverage claim* with a parameterized construction
while retaining every original Phase A record. For every positive integer D the
family of hypercubes supplies a symbolic object. Every convex polytope P of affine
dimension r >= 1 admits an orthogonal interval product in every integer D >= r.
The face polynomial is F_P(t)(2+t)^(D-r), including the full polytope and excluding
the empty face. The three historical generators are included and callable locally.
No claim is made to enumerate all possible polytopes, discover physical dimensions,
or introduce the classical Cartesian product theorem as a new mathematical result.

## Exact proof
Choose h>0, I=[0,h], k=D-r. The affine span of P x I^k has dimension r+k=D:
independent directions of P are supplemented by k independent coordinate axes.
Each nonempty face of a product of convex polytopes is a product of nonempty
faces, because a supporting linear functional separates across factors. Thus the
inclusive face generating polynomials multiply; the segment contributes 2+t.
For a base vertex label i and binary interval labels e, the squared distance
to (j,f) equals the base squared distance plus h^2 times Hamming(e,f).
For a<b in a fixed family, append b-a zero bits. Added squared differences are
zero, so this map is an isometry on its image and injective. Dropping added bits
is its left inverse; the other composition is identity only on the image.
The vertex image covers exactly 2^(-(b-a)) of the target vertices.
This proof applies to the cube and regular polygon product adapters. It does
not certify arbitrary cross-family bridges, general cycles, or Omega bridges.

## Reproduction
Python 3.12 tested. Generation uses the standard library; contract validation
and bridge certificates use jsonschema. Install the declared dependency if absent.
From the repository root:

    python -B polybrutus_vortex_universal.py --families
    python -B polybrutus_vortex_universal.py --family cube --dimension 1
    python -B polybrutus_vortex_universal.py --family polygon_product --sides 7 --height 2 --dimension 1000000000
    python -B polybrutus_vortex_universal.py --family infinity --height 2 --dimension 1000
    python -B polybrutus_vortex_universal.py --family universal --mesh examples/cube.json --dimension 6
    python -B polybrutus_vortex_universal.py --family omega --dimension 1000000000
    python -B polybrutus_vortex_product_bridge.py cube 1 1000000000
    python -B -m unittest -v test_vortex_registry test_vortex_universal_v02 test_vortex_portable_v02
    python -B polybrutus_vortex_registry.py verify

## Compatibility and evidence
Phase A files and SHA256SUMS.txt remain unchanged. VORTEX_FAMILY_CONTRACT_V0.2.json
defines a separate on-demand family and product bridge record type. These records
are not silently inserted into the old JSONL registry. Validation checks record
shape, cross-field dimension and identity consistency, and integrity hashes;
hashes are not mathematical proofs. Bridge verification regenerates the exact
certificate using the included construction. Identity is representation-specific.
Universal accepts only the legacy numerical convexity candidates with centered
Gram rank available (at most 30 vertices); it is not a general exact convexity
certifier. Infinity and Universal adapters are bounded to D1000. Omega retains
its fixed unit-radius seed and D>=7. Factored counts remain symbolic at large D;
coefficient evaluation is bounded separately.

## Provenance
Included byte-identical source copies:
- polybrutus_infinity.py: original Infinity V0.1.
- polybrutus_universal.py: original Universal V0.2.
- polybrutus_omega_generate.py: original Omega minimal generate.py, copied under
  a distinct name; omega_certificate.json is its existing certificate snapshot.
The dispatcher and bridge modules are additive. The local Phase C mesh bridge
engine is not included in this candidate. No original node identifiers changed.
Code MIT; documentation/data CC BY 4.0, as in the original repository.
See SHA256SUMS_V0.2.txt for candidate content hashes, and RELEASE_VERIFICATION_V0.2.md.

## Remaining before publication
Review mathematical claims and portability on a separate environment; confirm
release metadata and license provenance, then create a new version of the existing
Zenodo record (do not replace the original DOI or silently change the citation).
