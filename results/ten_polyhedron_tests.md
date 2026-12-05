# PolyBrutus Infinity — 10 tests

| Solide | V | E | F | p uniforme | q uniforme | Euler |
|---|---:|---:|---:|---:|---:|---|
| Tetrahedron | 4 | 6 | 4 | 3 | 3 | 2 |
| Cube | 8 | 12 | 6 | 4 | 3 | 2 |
| Rectangular box (non-cube) | 8 | 12 | 6 | 4 | 3 | 2 |
| Octahedron | 6 | 12 | 8 | 3 | 4 | 2 |
| Triangular prism | 6 | 9 | 5 | {3: 2, 4: 3} | 3 | 2 |
| Irregular-base heptagonal prism | 14 | 21 | 9 | {4: 7, 7: 2} | 3 | 2 |
| Square pyramid | 5 | 8 | 5 | {3: 4, 4: 1} | {3: 4, 4: 1} | 2 |
| Pentagonal bipyramid | 7 | 15 | 10 | 3 | {4: 5, 5: 2} | 2 |
| Pentagonal antiprism | 10 | 20 | 12 | {3: 10, 5: 2} | 4 | 2 |
| Truncated tetrahedron | 12 | 18 | 8 | {3: 4, 6: 4} | 3 | 2 |

## Incidence checks

- **Tetrahedron**: sum(face sizes)=12=2E; sum(faces per vertex)=12; Euler=2.
- **Cube**: sum(face sizes)=24=2E; sum(faces per vertex)=24; Euler=2.
- **Rectangular box (non-cube)**: sum(face sizes)=24=2E; sum(faces per vertex)=24; Euler=2.
- **Octahedron**: sum(face sizes)=24=2E; sum(faces per vertex)=24; Euler=2.
- **Triangular prism**: sum(face sizes)=18=2E; sum(faces per vertex)=18; Euler=2.
- **Irregular-base heptagonal prism**: sum(face sizes)=42=2E; sum(faces per vertex)=42; Euler=2.
- **Square pyramid**: sum(face sizes)=16=2E; sum(faces per vertex)=16; Euler=2.
- **Pentagonal bipyramid**: sum(face sizes)=30=2E; sum(faces per vertex)=30; Euler=2.
- **Pentagonal antiprism**: sum(face sizes)=40=2E; sum(faces per vertex)=40; Euler=2.
- **Truncated tetrahedron**: sum(face sizes)=36=2E; sum(faces per vertex)=36; Euler=2.

## Interpretation

V, E, F, and the distributions of face sizes and faces per vertex form a useful combinatorial signature. A single p or q is available only when the corresponding distribution is constant. These counts do not determine metric geometry or uniquely identify a polyhedron; cube and non-cubic rectangular box share the same face-incidence structure.

## Uniform p,q formula

For a closed convex polyhedron with exactly p vertices per face and q faces at every vertex:

- pF = 2E
- qV = 2E
- V - E + F = 2

Therefore, with Δ = 2p + 2q - pq:

- V = 4p/Δ
- E = 2pq/Δ
- F = 4q/Δ

This predicts the counts when p and q are uniform; it does not determine metric geometry.

## Metric counterexample

The cube and a 1×2×3 rectangular box have identical V=8, E=12, F=6, p=4, q=3 and identical combinatorial incidence. Their squared edge-length distributions differ: cube {1:12}; rectangular box {1:4, 4:4, 9:4}. Thus the four counts do not determine the actual shape or edge lengths.

## Unequal-side base example

Heptagon vertices (in boundary order): (0,0), (1,1), (2,4), (3,9), (4,16), (5,25), (6,36). Squared side lengths: 2, 10, 26, 50, 82, 122, 1332. All seven are different.
