# PolyBrutus Dimensional Vortex — Universal dimensional contract V0.2 (candidate)

Author: Gabriel St-Pierre (Topbrutus). AI-assisted implementation. This is an additive release candidate, not a Zenodo release.

## Mathematical domain
For every integer D >= 1, the cube family Q_D = I^D supplies an exact symbolic D-dimensional object. For any convex r-dimensional polytope P with r >= 1 and D >= r, the orthogonal product P_D = P × I^(D-r) has affine dimension D, provided every added interval has positive length. Define the inclusive face polynomial F_P(t) = sum f_j(P)t^j (nonempty faces, including P). Then F_{P_D}(t) = F_P(t)(2+t)^(D-r). Distances are squared base distances plus sum h_i^2 (epsilon_i-delta_i)^2. The construction follows from the Cartesian product face lattice and independent orthogonal axes. These are classical constructions, not a claim of universal novelty.

D1 is a segment; D2 supports polygons and squares. Polygon products start at D2, mesh products at D3. No 3D seed is silently contracted into D1/D2.

## Generator registry
- cube: D >= 1, exact factored face polynomial (2+t)^D.
- polygon_product: D >= 2, n >= 3, exact factored face polynomial (n+n*t+t^2)(2+t)^(D-2), regular convex n-gon of unit circumradius and positive equal-length intervals.
- infinity: original Infinity V0.1 source, D3..D1000, both existing modes, no widening of the executable guard.
- universal: original Universal V0.2 face-product function, 3D base mesh passing the legacy numerical candidate checks, D3..D1000 (adapter safety bound; symbolic theorem unbounded).
- omega: included unmodified Omega minimal generator (polybrutus_omega_generate.py), D >= 7, original labelled spherical configuration, not an ordinary prism; DOI 10.5281/zenodo.24859485. Formula G_D = C7 direct_sum S5 direct_sum I_(D-7).

The registry distinguishes mathematical domain, implementation limits, and observed tests. It returns compact descriptors on demand rather than one row per D. Cube/polygon formulas do not expand huge integer powers or allocate D coordinates. Coefficients may be evaluated only within a bounded budget. Omega uses exact integer arithmetic with no dense matrix.

## Identity and evidence
Family, canonical parameters and D determine object_id; run target, timestamp, file path and archive size are excluded. Source SHA-256 identifies the implementation used; a descriptor hash is integrity evidence, not a proof of mathematical equivalence. Separate affine and ambient dimensions. Source references are distinct from per-object certificates. Existing Phase A nodes and IDs are preserved; migration requires an explicit alias map, not an overwrite.

## Vortex boundary
Existing local Phase C bridge engine handles explicit mesh bijections, not arbitrary symbolic cross-family correspondences. For the product family, inclusion x -> (x,0) in an extension by [0,h] preserves distances; projection reverses inclusion on its image, not on the whole target. No claim of general invertible maps between different affine dimensions. General bridge discovery and cycle audits remain outside this change.

## Verification and rollback
Test D1, D2, D3, D7, D1000, D1001 and D1e9 where admissible; verify small exact face counts, invalid inputs, stable IDs, and compare legacy outputs against direct calls. No original source, registry or interface changes. Remove only the new candidate files to roll back. Publication requires a reviewed release with source packaging, provenance, and separate verification; preserve DOI 10.5281/zenodo.24864948.
