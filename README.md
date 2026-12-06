# PolyBrutus Dimensional Vortex

**Gabriel St-Pierre | V0.2.0-RC1 | Scientific software candidate**

The project now provides a parameterized dimensional family, not just a finite D3-D1000 registry.

## Start here: V0.2

For every positive integer dimension D, the hypercube family provides a symbolic geometric object. For a convex r-dimensional polytope P and D >= r:

```text
P_D = P x I^(D-r)
F_D(t) = F_P(t) (2+t)^(D-r)
```

The face polynomial includes the full polytope and excludes the empty face. Exact symbolic inclusion bridges preserve distances within the cube and regular polygon product families; the inverse is defined on the image only.

| Family | Domain of the included implementation |
| --- | --- |
| Cube | D >= 1, factored representation |
| Regular polygon product | D >= 2, factored representation |
| Infinity | D3-D1000 |
| Universal | D3-D1000, numerical convex mesh candidates |
| Omega | D >= 7, fixed unit-radius seed |

- [V0.2 scientific specification, proof and reproduction](README_V0.2.md)
- [Universal dimensional contract](VORTEX_UNIVERSAL_CONTRACT_V0.2.md)
- [Machine-readable family and bridge schema](VORTEX_FAMILY_CONTRACT_V0.2.json)
- [Recorded laboratory verification](RELEASE_VERIFICATION_V0.2.md)

## Reproduce from GitHub

Python 3.12 was used for the recorded Windows tests. Install the declared dependency in your own environment, then run:

```sh
python -m pip install -r requirements-v0.2.txt
python -B verify_vortex_github.py
```

For a read-only source identity check without installing dependencies:

```sh
python -B verify_vortex_github.py --integrity-only
```

The verifier checks the immutable RC1 source snapshot (excluding this updated landing page), then runs the historical and V0.2 regression suites and verifies exactly 1,002 unique historical nodes. It supports a GitHub source archive without a .git directory. It reports exact Git blob matches separately from permitted line-ending-only matches. The historical archive SHA-256 manifest is not a manifest of Git-normalized checkout bytes.

Generate a dimension or a symbolic bridge directly:

```sh
python -B polybrutus_vortex_universal.py --family cube --dimension 1
python -B polybrutus_vortex_universal.py --family polygon_product --sides 7 --height 2 --dimension 1000000000
python -B polybrutus_vortex_product_bridge.py cube 1 1000000000
```

## Historical Phase A and publication

The original 1,002 records, including 998 symbolic D3-D1000 objects, are unchanged. The original Phase A README, its checksum manifest, and the original release state remain available at [the immutable Phase A commit](https://github.com/Topbrutus/polybrutus-dimensional-vortex/tree/61656b278c2bb0958fc3c8a50bae1b6b3818ed52).

- Phase A DOI: [10.5281/zenodo.24864948](https://doi.org/10.5281/zenodo.24864948).
- Related Omega DOI: [10.5281/zenodo.24859485](https://doi.org/10.5281/zenodo.24859485).
- V0.2 source candidate: [immutable RC1 commit](https://github.com/Topbrutus/polybrutus-dimensional-vortex/tree/f135a48b6041ea5769a8f36593746e03783ee7f6).
- V0.2 Zenodo DOI: not assigned; no new Zenodo publication claimed.

The original SHA256SUMS.txt remains a historical archive manifest, including the old README. Do not interpret it as the checksum manifest for this updated landing page. SHA256SUMS_V0.2.txt remains the original RC1 candidate manifest.

## Scientific boundaries and license

The Cartesian product construction is classical. This implementation does not enumerate every polytope, certify arbitrary cross-family maps or cycles, or imply physical dimensional travel. Large dimension results are symbolic, not expanded vertex lists. Code: MIT; documentation and data: CC BY 4.0, as documented in the existing license files.
