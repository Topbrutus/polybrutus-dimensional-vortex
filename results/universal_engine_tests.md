# PolyBrutus Universal Engine V0.2 — test report

Status: PASS

| Solid | V | E | F | p | q | Euler | Edge-manifold | Geometry candidate |
|---|---:|---:|---:|---:|---:|---:|---|---|
| Tetrahedron | 4 | 6 | 4 | 3 | 3 | 2 | True | not tested |
| Cube | 8 | 12 | 6 | 4 | 3 | 2 | True | True |
| Rectangular box | 8 | 12 | 6 | 4 | 3 | 2 | True | True |
| Octahedron | 6 | 12 | 8 | 3 | 4 | 2 | True | not tested |
| Triangular prism | 6 | 9 | 5 | {3: 2, 4: 3} | 3 | 2 | True | not tested |
| Irregular heptagonal prism | 14 | 21 | 9 | {4: 7, 7: 2} | 3 | 2 | True | True |
| Square pyramid | 5 | 8 | 5 | {3: 4, 4: 1} | {3: 4, 4: 1} | 2 | True | not tested |
| Pentagonal bipyramid | 7 | 15 | 10 | 3 | {4: 5, 5: 2} | 2 | True | not tested |
| Pentagonal antiprism | 10 | 20 | 12 | {3: 10, 5: 2} | 4 | 2 | True | not tested |
| Truncated tetrahedron | 12 | 18 | 8 | {3: 4, 6: 4} | 3 | 2 | True | not tested |

## Product extension f-vectors

- D=4: [16, 32, 24, 8]
- D=5: [32, 80, 80, 40, 10]
- D=6: [64, 192, 240, 160, 60, 12]

## Important counterexample

The cube and 1x2x3 rectangular box have identical combinatorial signatures (V=8,E=12,F=6,p=4,q=3), but different squared edge-length distributions. Therefore counts alone do not identify metric shape.
A pinched surface made from two tetrahedra sharing one vertex has every edge incident to two faces but fails the single-cycle vertex-link test; it is rejected as a closed 2-manifold candidate.
Per-axis extrusion heights [1,2,3] are tested independently; the squared distance for the last-axis-only pair is 9 and for the combined base-plus-all-axes pair is 17.

## Scope

The engine handles closed 3D polyhedral meshes with ordered face boundaries. It checks edge incidence and single-cycle vertex links. Convexity output is a diagnostic candidate, not a formal proof. Higher-dimensional extension is the Cartesian product with intervals; no non-orthogonal extension or spectral solver is included yet.
