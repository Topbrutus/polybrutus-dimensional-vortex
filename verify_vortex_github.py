"""Reproduce the published Vortex V0.2 RC1 GitHub source snapshot and tests."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parent
BASELINE = "f135a48b6041ea5769a8f36593746e03783ee7f6"
# Git object IDs from the immutable source commit, excluding the updated landing page.
# This is intentionally distinct from the original archive SHA-256 manifests.
EXPECTED = {
    "CITATION.cff": "ddb944ee8a30df82b29441146ea9aa1b9c089a30",
    "LICENSE": "13487b3d9f1daba2f5208f84c690724259e54172",
    "LICENSE-DOCS": "ca89b3c51f072963b3cde61800a1e46cffa112b5",
    "PROVENANCE.md": "07a0ec2709db8af30e1116efaa7ccc6e1f387ae2",
    "README_V0.2.md": "ea8b72859a3dd81fb053c20ce3327949eee88710",
    "RELEASE_VERIFICATION_V0.2.md": "e2b7786d1698477d805d6fe1fb6782bacd47a26e",
    "SHA256SUMS.txt": "f9a8a2a5c0fcedcdaecbd1a4040c2cdd0944f351",
    "SHA256SUMS_V0.2.txt": "f52141585a466b4dcaa53944506a36b77b18793d",
    "VORTEX_BRIDGE_CONTRACT_V0.1.json": "17e8d656459629101184c0cf5005d264739bcc85",
    "VORTEX_FAMILY_CONTRACT_V0.2.json": "9601a7269367e1c4a8f1215339426c9999a0df7b",
    "VORTEX_UNIVERSAL_CONTRACT_V0.2.md": "25682251afedf2bf5f50132885129fa8d6c0f143",
    "docs/DIMENSIONAL_VORTEX_SPEC_V0.1.md": "709fe57c2e3bad3971fdbd0ca324df9d3be89c0b",
    "docs/README_VORTEX_REGISTRY_V0.1.md": "0273cd60adec829a1793c1e9adff32871bb81618",
    "docs/RELEASE_VERIFICATION_V0.1.0.md": "0a35b9e1416ff26d955ac4f402f5b26c9f091843",
    "examples/cube.json": "e9d95fe42a41f1ce6f3bdc659a6c614ab1ba5406",
    "examples/irregular_heptagonal_prism.json": "b0831cb95a8c212c411b75a92130c98c705db77d",
    "examples/rectangular_box_1x2x3.json": "390c14ed20be380a6b90e387fc006ceaba40e68c",
    "omega_certificate.json": "ce860f9b3b1f30e05426010f9b68271eb30ee9bf",
    "polybrutus_infinity.py": "92f5e21b62dccce766398b706d88b7a8b411af2b",
    "polybrutus_omega_generate.py": "e41b3e1b89e63cda990604ca4ec87661ee20f49c",
    "polybrutus_universal.py": "4d873d8bbaf306525c0eefc77a6df2af37d17414",
    "polybrutus_vortex_product_bridge.py": "70c364838035774e8cf6f0817ae41005cb6ad48b",
    "polybrutus_vortex_registry.py": "82dce69267dbc9a4f62877fa221478c64d77062b",
    "polybrutus_vortex_universal.py": "fac2f7e00e5efd898e6f1992882767be678624d8",
    "registry/nodes.jsonl": "ef741b90851a23e42e3d6499756ca893507158e6",
    "requirements-v0.2.txt": "3ee1ea1a4270a73d0a83859fefca415177450121",
    "results/cube_D6_variable_heights.json": "987bf3aee496adca4ab3476c6b69491ff27a56af",
    "results/irregular_heptagonal_prism_D1000.json": "7514788ccfb5642fb0bec54af6505c4a45313e05",
    "results/run_1796471088475562200.jsonl": "7c52749c3c2e25b13f26f37897614c77582acb32",
    "results/ten_polyhedron_tests.json": "074600ab8917473a671f5d18a55c364d42a9c0ec",
    "results/ten_polyhedron_tests.md": "e2291f07d245a846448a7521743ec736d776d7c1",
    "results/universal_engine_tests.json": "dae34e25d40ede73eb1e62f00e902bd900084091",
    "results/universal_engine_tests.md": "7e4bb694bb19fc691dfb6cbfdc72a9b33a21be03",
    "test_vortex_portable_v02.py": "6d3d40c678119c158a0986de6b87d9af3e7a9c32",
    "test_vortex_registry.py": "dddc300f1bb316c9ec55074ba35a16dac07992bd",
    "test_vortex_universal_v02.py": "5b6a206b94d040ec62e7f7c027749f092431dbe0",
}

def git_blob_id(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode("ascii") + b"\0" + data).hexdigest()

def check_snapshot(root):
    exact, normalized, errors = [], [], []
    for name, expected in EXPECTED.items():
        path = root / name
        if not path.is_file() or path.is_symlink():
            errors.append({"file": name, "reason": "missing or symbolic link"})
            continue
        data = path.read_bytes()
        if git_blob_id(data) == expected:
            exact.append(name)
        else:
            lf = data.replace(b"\r\n", b"\n")
            crlf = lf.replace(b"\n", b"\r\n")
            if git_blob_id(lf) == expected or git_blob_id(crlf) == expected:
                normalized.append(name)
            else:
                errors.append({"file": name, "reason": "Git blob identity mismatch"})
    return {"baseline": BASELINE, "expected_files": len(EXPECTED),
            "exact": len(exact), "line_endings_only": normalized, "errors": errors}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--integrity-only", action="store_true",
                        help="Check immutable source identities without running the tests.")
    args = parser.parse_args()
    report = check_snapshot(ROOT)
    print(json.dumps(report, indent=2), flush=True)
    if report["errors"]:
        return 1
    if args.integrity_only:
        return 0
    try:
        import jsonschema
    except ImportError:
        print("Install dependencies: python -m pip install -r requirements-v0.2.txt", file=sys.stderr)
        return 2
    command = [sys.executable, "-B", "-m", "unittest", "-v",
               "test_vortex_registry", "test_vortex_universal_v02", "test_vortex_portable_v02"]
    result = subprocess.run(command, cwd=ROOT)
    if result.returncode:
        return result.returncode
    result = subprocess.run([sys.executable, "-B", "polybrutus_vortex_registry.py", "verify"],
                            cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    if result.returncode:
        print(result.stderr, file=sys.stderr)
        return result.returncode
    registry = json.loads(result.stdout)
    if not (registry["status"] == "PASS" and registry["records"] == 1002
            and registry["unique_node_ids"] == 1002
            and registry["schema_validation"] == "Draft 2020-12"
            and registry["intrinsic_dimensions"] == list(range(3,1001))):
        print("Historical registry verification failed", file=sys.stderr)
        return 1
    print("PASS: source snapshot, regression suite, 1002 unique historical nodes, D3-D1000")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
