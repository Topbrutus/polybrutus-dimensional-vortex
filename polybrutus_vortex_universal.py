"""Additive PolyBrutus Vortex V0.2 family dispatcher; no registry writes."""
from __future__ import annotations
import argparse, hashlib, importlib.util, json, math, sys
from pathlib import Path
from fractions import Fraction
from math import comb

ROOT = Path(__file__).resolve().parent
OMEGA = ROOT / "polybrutus_omega_generate.py"
CONTRACT = ROOT / "VORTEX_UNIVERSAL_CONTRACT_V0.2.md"

def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)

def digest(obj):
    return hashlib.sha256(canonical(obj).encode()).hexdigest()

def source(path):
    return {"file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def dimension(d, minimum, maximum=None):
    if type(d) is not int or d < minimum or (maximum is not None and d > maximum):
        raise ValueError(f"Require integer D >= {minimum}" + (f" and D <= {maximum}" if maximum is not None else ""))

def positive_height(h):
    q = Fraction(str(h))
    if q <= 0:
        raise ValueError("Height must be positive")
    return q

def families():
    return {
        "cube": {"mathematical_min": 1, "mathematical_max": None, "executable_max": None, "method": "factored product"},
        "polygon_product": {"mathematical_min": 2, "mathematical_max": None, "executable_max": None, "method": "factored product"},
        "infinity": {"mathematical_min": 3, "mathematical_max": None, "executable_max": 1000, "method": "original Infinity V0.1"},
        "universal": {"mathematical_min": 3, "mathematical_max": None, "executable_max": 1000, "method": "original Universal V0.2; numerical convex-mesh candidate"},
        "omega": {"mathematical_min": 7, "mathematical_max": None, "executable_max": None, "method": "original Omega minimal generator"},
    }

def product_face_count(base, k, j):
    """One inclusive face coefficient; bounded exact evaluation, never expands vertices."""
    if type(k) is not int or not 0 <= k <= 10000 or type(j) is not int or not 0 <= j <= len(base)-1+k:
        raise ValueError("Coefficient outside evaluation budget/domain")
    return sum(a * comb(k, j-i) * (1 << (k-j+i))
               for i, a in enumerate(base) if 0 <= j-i <= k)

def product_descriptor(base, k):
    return {"inclusive_base_face_counts": list(base), "interval_count": k,
            "face_polynomial": "F_base(t)*(2+t)^k",
            "coefficient": "sum_i f_i*binom(k,j-i)*2^(k-j+i)",
            "vertex_count_expression": f"{base[0]}*2^{k}",
            "distance_rule": "base_squared_distance + sum h_i^2*(epsilon_i-delta_i)^2"}

def generate(family, d, *, sides=7, height="1", mode="hyperprism", kind="regular", mesh_path=None):
    if family not in families():
        raise ValueError("Unknown family")
    domain = families()[family]
    dimension(d, domain["mathematical_min"], domain["executable_max"])
    q = positive_height(height)
    refs = [source(Path(__file__)), source(CONTRACT)]
    if family == "cube":
        params = {"interval_length": str(q)}
        data = product_descriptor([2,1], d-1)
        data["base"] = "segment"
    elif family == "polygon_product":
        if type(sides) is not int or sides < 3:
            raise ValueError("Polygon needs at least 3 sides")
        params = {"sides": sides, "circumradius": "1", "interval_length": str(q)}
        data = product_descriptor([sides,sides,1], d-2)
        data["base_distance_rule"] = "2-2*cos(2*pi*(i-j)/n)"
    elif family == "infinity":
        if type(sides) is not int or sides < 3 or kind not in ("regular", "irregular") or mode not in ("hyperprism", "orthogonal"):
            raise ValueError("Invalid Infinity parameters")
        path = ROOT / "polybrutus_infinity.py"
        engine = load(path, "_vortex_infinity_source")
        refs.append(source(path))
        seed = engine.seed(sides, kind, str(q))
        params = {"mode": mode, "seed": engine.descriptor(seed)}
        data = engine.metrics(seed, d, mode)
    elif family == "universal":
        if mesh_path is None:
            raise ValueError("An explicit convex 3D mesh is required")
        path = ROOT / "polybrutus_universal.py"
        engine = load(path, "_vortex_universal_source")
        refs.append(source(path))
        mesh = json.loads(Path(mesh_path).read_text(encoding="utf-8-sig"))
        vertices = mesh["vertices"]
        faces = mesh["faces"]
        if any(len(p)!=3 or any(not math.isfinite(float(x)) for x in p) for p in vertices):
            raise ValueError("Require finite 3D vertices")
        base = engine.analyze_mesh(mesh.get("name", "mesh"), len(vertices), faces, vertices)
        if (base["geometry"]["centered_gram_rank"] != 3 or
            not base["geometry"]["convexity_candidate"] or
            base["euler_characteristic"] != 2):
            raise ValueError("Mesh outside validated convex 3D adapter domain")
        h = float(q)
        if not math.isfinite(h) or h <= 0:
            raise ValueError("Height outside legacy float domain")
        params = {"vertices": vertices, "faces": faces, "interval_length": str(q)}
        data = engine.product_f_vector(base, [h]*(d-3))
        if not data["euler_check"]:
            raise ArithmeticError("Legacy Euler check failed")
        refs.append(source(Path(mesh_path)))
    else:
        if q != 1:
            raise ValueError("Omega radius fixed at 1; height must remain 1")
        path = OMEGA
        engine = load(path, "_vortex_omega_source")
        refs.append(source(path))
        params = {"seed": "canonical_7_plus_4_simplex", "radius": "1"}
        data = engine.generate(d)
        if data["affine_rank"] != d or data["vertices"] != d+5:
            raise ArithmeticError("Omega source contract mismatch")
    identity = {"family": family, "dimension": d, "parameters": params}
    result = {"schema": "polybrutus-vortex-family-v0.2", "object_id": "obj-"+digest(identity),
              "family": family, "intrinsic_dimension": d, "ambient_dimension": d,
              "target_dimension": d, "parameters": params, "domain": domain,
              "representation": "SYMBOLIC", "source_refs": refs,
              "metrics": data, "status": "GENERATED_NOT_BRIDGE_CERTIFIED"}
    result["descriptor_sha256"] = digest(result)
    return result

def selftest():
    assert [product_face_count([2,1], 0, j) for j in range(2)] == [2,1]
    assert [product_face_count([2,1], 1, j) for j in range(3)] == [4,4,1]
    assert [product_face_count([2,1], 2, j) for j in range(4)] == [8,12,6,1]
    assert [product_face_count([7,7,1], 1, j) for j in range(4)] == [14,21,9,1]
    for d in (1,2,3,7,1000,1001,10**9):
        r = generate("cube", d)
        assert r["intrinsic_dimension"] == d and r["metrics"]["interval_count"] == d-1
        assert r["object_id"] == generate("cube", d, height="1.0")["object_id"]
    for d in (2,3,1001,10**9):
        assert generate("polygon_product",d)["metrics"]["interval_count"] == d-2
    assert generate("cube",3)["object_id"] != generate("cube",3,height="2")["object_id"]
    for d in (3,4,1000):
        for mode in ("hyperprism","orthogonal"):
            r = generate("infinity", d, height="2", mode=mode)
            assert r["metrics"]["affine_rank"] == d
            v = 14*(1 << (d-3)) if mode == "hyperprism" else 14+d-3
            assert r["metrics"]["vertices"] == v
    cube = ROOT / "examples" / "cube.json"
    r = generate("universal", 6, mesh_path=cube)
    assert r["metrics"]["f_vector"] == [64,192,240,160,60,12]
    assert generate("universal", 3, mesh_path=cube)["metrics"]["f_vector"] == [8,12,6]
    cert = json.loads((ROOT / "omega_certificate.json").read_text(encoding="utf-8-sig"))
    for m in cert["metrics"]:
        r = generate("omega", m["dimension"])["metrics"]
        assert r["vertices"] == m["vertices"] and r["pairs"] == m["pairs"]
        assert Fraction(r["sum_squared_distances"]) == Fraction(m["sum_squared_distances"])
    assert generate("omega", 10**9)["metrics"]["affine_rank"] == 10**9
    for family, d in (("cube",0),("polygon_product",1),("infinity",2),("infinity",1001),("omega",6),("universal",1001),("cube",True)):
        try:
            generate(family,d)
        except ValueError:
            pass
        else:
            raise AssertionError((family,d))
    for h in ("0","-1"):
        try:
            generate("cube",1,height=h)
        except ValueError:
            pass
        else:
            raise AssertionError(h)
    print("PASS: face coefficients; D1/D2; D1001/D1B compact descriptors; canonical IDs; Infinity both modes; Universal cube; Omega certificate; invalid inputs")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--families", action="store_true")
    p.add_argument("--self-test", action="store_true")
    p.add_argument("--family", choices=families())
    p.add_argument("--dimension", type=int)
    p.add_argument("--sides", type=int, default=7)
    p.add_argument("--height", default="1")
    p.add_argument("--kind", choices=("regular","irregular"), default="regular")
    p.add_argument("--mode", choices=("hyperprism","orthogonal"), default="hyperprism")
    p.add_argument("--mesh")
    a = p.parse_args()
    if a.self_test:
        selftest()
    elif a.families:
        print(json.dumps(families(),indent=2))
    else:
        print(json.dumps(generate(a.family,a.dimension,sides=a.sides,height=a.height,kind=a.kind,mode=a.mode,mesh_path=a.mesh),indent=2))
