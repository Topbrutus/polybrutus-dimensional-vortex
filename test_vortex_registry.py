"""Tests for PolyBrutus Ω Vortex Phase A registry and adapters."""
import json
import tempfile
import unittest
from pathlib import Path

from polybrutus_vortex_registry import (
    DEFAULT_SCHEMA,
    adapt_infinity_jsonl,
    adapt_mesh_input,
    adapt_universal_report,
    build_schema_validator,
    load_registry,
    register_nodes,
    validate_node,
)


CUBE_VERTICES = [
    [0, 0, 0], [1, 0, 0], [0, 1, 0], [1, 1, 0],
    [0, 0, 1], [1, 0, 1], [0, 1, 1], [1, 1, 1],
]
CUBE_FACES = [
    [0, 1, 3, 2], [4, 5, 7, 6], [0, 1, 5, 4],
    [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5],
]


class VortexRegistryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def write_json(self, name, value):
        path = self.root / name
        path.write_text(json.dumps(value, indent=2), encoding="utf-8")
        return path

    def test_mesh_input_adapter_extracts_cube_signature_and_rank(self):
        source = self.write_json("cube.json", {
            "name": "cube",
            "family_id": "polyhedron:cube",
            "vertices": CUBE_VERTICES,
            "faces": CUBE_FACES,
        })
        node = adapt_mesh_input(source)[0]
        self.assertEqual(node["family_id"], "polyhedron:cube")
        self.assertEqual(node["intrinsic_dimension"], 3)
        self.assertEqual(node["ambient_dimension"], 3)
        self.assertEqual(node["representation_mode"], "EXPLICIT")
        signature = node["extensions"]["combinatorial_signature"]
        self.assertEqual((signature["V"], signature["E"], signature["F"]), (8, 12, 6))
        validator = build_schema_validator(DEFAULT_SCHEMA)
        validate_node(node, validator)

    def test_mesh_without_coordinates_requires_explicit_intrinsic_dimension(self):
        source = self.write_json("topology_only.json", {
            "name": "topology_only",
            "vertex_count": 4,
            "faces": [[0, 1, 2], [0, 1, 3], [0, 2, 3], [1, 2, 3]],
        })
        with self.assertRaisesRegex(ValueError, "Intrinsic dimension cannot be inferred"):
            adapt_mesh_input(source)
        node = adapt_mesh_input(source, intrinsic_dimension=3)[0]
        self.assertEqual(node["extensions"]["dimension_basis"], "EXPLICIT_OPERATOR_DECLARATION")
        self.assertEqual(node["representation_mode"], "MIXED")

    def test_universal_report_adapter_creates_base_and_product_nodes(self):
        mesh = self.write_json("cube.json", {
            "name": "cube",
            "vertices": CUBE_VERTICES,
            "faces": CUBE_FACES,
        })
        report = self.write_json("cube_D4.json", {
            "name": "cube",
            "V": 8, "E": 12, "F": 6, "p": 4, "q": 3,
            "combinatorial_signature": {
                "V": 8, "E": 12, "F": 6,
                "face_size_distribution": {"4": 6},
                "faces_per_vertex_distribution": {"3": 8},
            },
            "geometry": {
                "coordinates_dimension": 3,
                "centered_gram_rank": 3,
                "edge_squared_length_distribution": {"1.0": 12},
            },
            "orthogonal_product_extension": {
                "dimension": 4,
                "extension_axes": 1,
                "heights": [2.0],
                "f_vector": [16, 32, 24, 8],
                "vertices": 16,
                "edges": 32,
                "facets": 8,
                "boundary_euler_characteristic": 0,
                "euler_check": True,
                "materialized_vertices": None,
                "materialization_note": "symbolic test fixture",
            },
        })
        nodes = adapt_universal_report(report, mesh, family_id="polyhedron:cube")
        self.assertEqual(len(nodes), 2)
        base, extended = nodes
        self.assertEqual(base["intrinsic_dimension"], 3)
        self.assertIsNone(base["target_dimension"])
        self.assertEqual(extended["intrinsic_dimension"], 4)
        self.assertEqual(extended["ambient_dimension"], 4)
        self.assertEqual(extended["target_dimension"], 4)
        self.assertEqual(extended["generator"]["mode"], "cartesian_product_intervals")
        self.assertEqual(extended["representation_mode"], "SYMBOLIC")
        self.assertEqual(extended["extensions"]["f_vector"], [16, 32, 24, 8])
        validator = build_schema_validator(DEFAULT_SCHEMA)
        for node in nodes:
            validate_node(node, validator)

    def test_universal_report_rejects_wrong_mesh_pairing(self):
        mesh = self.write_json("cube.json", {
            "name": "cube",
            "vertices": CUBE_VERTICES,
            "faces": CUBE_FACES,
        })
        report = self.write_json("wrong_report.json", {"name": "wrong", "V": 9, "E": 12, "F": 6})
        with self.assertRaisesRegex(ValueError, "Mesh input/report mismatch"):
            adapt_universal_report(report, mesh, intrinsic_dimension=3)

    def test_universal_report_does_not_guess_missing_intrinsic_dimension(self):
        report = self.write_json("topology_report.json", {"name": "topology", "V": 4, "E": 6, "F": 4})
        with self.assertRaisesRegex(ValueError, "Cannot determine intrinsic dimension"):
            adapt_universal_report(report)

    def test_universal_report_rejects_metric_mismatch(self):
        mesh = self.write_json("cube_metric.json", {
            "name": "cube",
            "vertices": CUBE_VERTICES,
            "faces": CUBE_FACES,
        })
        report = self.write_json("wrong_metric_report.json", {
            "name": "cube", "V": 8, "E": 12, "F": 6,
            "geometry": {
                "coordinates_dimension": 3,
                "centered_gram_rank": 3,
                "edge_squared_length_distribution": {"2.0": 12},
            },
        })
        with self.assertRaisesRegex(ValueError, "edge_squared_length_distribution"):
            adapt_universal_report(report, mesh, family_id="polyhedron:cube")

    def test_infinity_jsonl_adapter_builds_one_node_per_dimension(self):
        source = self.root / "run.jsonl"
        rows = [
            {"mode": "hyperprism", "base": "regular", "sides": 7, "dimension": 3,
             "affine_rank": 3, "vertices": 14, "pairs": 91,
             "sum_squared_distances": "392", "distance_rule": "test"},
            {"mode": "hyperprism", "base": "regular", "sides": 7, "dimension": 4,
             "affine_rank": 4, "vertices": 28, "pairs": 378,
             "sum_squared_distances": "2352", "distance_rule": "test"},
        ]
        header = {
            "schema": "polybrutus-infinity-v0.1",
            "seed": {
                "n": 7, "kind": "regular", "h": "2",
                "regular_radius": 1, "seed": "base x {-h/2,+h/2}",
            },
        }
        source.write_text(
            "\n".join(json.dumps(row) for row in [header] + rows) + "\n",
            encoding="utf-8",
        )
        nodes_a = adapt_infinity_jsonl(source)
        nodes_b = adapt_infinity_jsonl(source)
        self.assertEqual(len(nodes_a), 2)
        self.assertEqual([n["node_id"] for n in nodes_a], [n["node_id"] for n in nodes_b])
        self.assertEqual([n["intrinsic_dimension"] for n in nodes_a], [3, 4])
        self.assertEqual(nodes_a[0]["family_id"], nodes_a[1]["family_id"])
        self.assertEqual(nodes_a[0]["extensions"]["series_target_dimension"], 4)
        self.assertEqual(nodes_a[1]["representation_mode"], "SYMBOLIC")
        validator = build_schema_validator(DEFAULT_SCHEMA)
        for node in nodes_a:
            validate_node(node, validator)

    def test_infinity_jsonl_rejects_bad_row(self):
        source = self.root / "bad.jsonl"
        source.write_text(
            json.dumps({"seed": {"n": 7, "kind": "regular"}}) + "\n" +
            json.dumps({"mode": "hyperprism", "base": "regular", "sides": 7,
                        "dimension": 2, "affine_rank": 2}) + "\n",
            encoding="utf-8",
        )
        with self.assertRaisesRegex(ValueError, "unique integers >= 3"):
            adapt_infinity_jsonl(source)

    def test_registry_is_append_only_and_idempotent(self):
        source = self.write_json("cube.json", {
            "name": "cube",
            "vertices": CUBE_VERTICES,
            "faces": CUBE_FACES,
        })
        node = adapt_mesh_input(source)[0]
        registry = self.root / "registry" / "nodes.jsonl"
        first = register_nodes(registry, [node], schema_path=DEFAULT_SCHEMA)
        second = register_nodes(registry, [node], schema_path=DEFAULT_SCHEMA)
        self.assertEqual(first, {"added": 1, "unchanged": 0, "total": 1})
        self.assertEqual(second, {"added": 0, "unchanged": 1, "total": 1})
        self.assertEqual(len(load_registry(registry, build_schema_validator(DEFAULT_SCHEMA))), 1)
        self.assertEqual(len(registry.read_text(encoding="utf-8").splitlines()), 1)

    def test_registry_rejects_duplicate_node_ids(self):
        source = self.write_json("cube.json", {
            "name": "cube",
            "vertices": CUBE_VERTICES,
            "faces": CUBE_FACES,
        })
        node = adapt_mesh_input(source)[0]
        registry = self.root / "duplicate.jsonl"
        line = json.dumps(node)
        registry.write_text(line + "\n" + line + "\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Duplicate node_id"):
            load_registry(registry, build_schema_validator(DEFAULT_SCHEMA))

    def test_registry_collision_aborts_without_mutating_existing_file(self):
        source = self.write_json("cube_collision.json", {
            "name": "cube",
            "vertices": CUBE_VERTICES,
            "faces": CUBE_FACES,
        })
        node = adapt_mesh_input(source)[0]
        registry = self.root / "safe_registry.jsonl"
        register_nodes(registry, [node], schema_path=None)
        original = registry.read_bytes()
        conflicting = json.loads(json.dumps(node))
        conflicting["extensions"]["operator_note"] = "different content under same node ID"
        with self.assertRaisesRegex(ValueError, "Node ID collision"):
            register_nodes(registry, [conflicting], schema_path=None)
        self.assertEqual(registry.read_bytes(), original)

    def test_missing_schema_path_fails_closed(self):
        missing = self.root / "missing_schema.json"
        with self.assertRaisesRegex(FileNotFoundError, "Schema file not found"):
            build_schema_validator(missing)


if __name__ == "__main__":
    unittest.main(verbosity=2)
