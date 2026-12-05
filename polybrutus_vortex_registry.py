"""PolyBrutus Ω Vortex — Phase A canonical node registry and source adapters.

Standard-library implementation. The optional jsonschema package enables full
Draft 2020-12 validation against VORTEX_BRIDGE_CONTRACT_V0.1.json.
This module registers nodes only; it does not discover or certify bridges.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import tempfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parent
SCHEMA_VERSION = "0.1.0"
DEFAULT_SCHEMA = ROOT / "VORTEX_BRIDGE_CONTRACT_V0.1.json"
DEFAULT_REGISTRY = ROOT / "registry" / "nodes.jsonl"


def canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def slug(value: str) -> str:
    value = re.sub(r"[^a-zA-Z0-9]+", "_", value.strip().lower()).strip("_")
    return value or "unnamed"


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Invalid JSON in {path}: {exc}") from exc


def source_provenance(
    source: Path,
    engine: str,
    engine_version: str,
    method: str,
    evidence_paths: Iterable[Path] = (),
) -> tuple[dict[str, Any], list[str]]:
    source = source.resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    stat = source.stat()
    created_at = datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat(timespec="seconds")
    digest = sha256_file(source)
    evidence = []
    for item in evidence_paths:
        item = item.resolve()
        if not item.is_file():
            raise FileNotFoundError(item)
        evidence.append(f"{item}#sha256={sha256_file(item)}")
    provenance = {
        "source": str(source),
        "engine": engine,
        "engine_version": engine_version,
        "created_at": created_at,
        "source_sha256": digest,
        "method": method,
    }
    return provenance, evidence


def _make_node(
    *,
    family_id: str,
    object_identity: dict[str, Any],
    intrinsic_dimension: int,
    ambient_dimension: int,
    target_dimension: int | None,
    generator: dict[str, Any],
    representation_mode: str,
    temporal_state: str,
    provenance: dict[str, Any],
    topology_ref: str | None = None,
    geometry_ref: str | None = None,
    evidence_refs: list[str] | None = None,
    extensions: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if not family_id or not family_id.strip():
        raise ValueError("family_id must be a non-empty string")
    if intrinsic_dimension < 1 or ambient_dimension < 1:
        raise ValueError("Dimensions must be positive integers")
    if intrinsic_dimension > ambient_dimension:
        raise ValueError(
            f"intrinsic_dimension ({intrinsic_dimension}) cannot exceed "
            f"ambient_dimension ({ambient_dimension})"
        )
    object_id = "obj-" + sha256_bytes(canonical_json(object_identity).encode("utf-8"))[:32]
    node = {
        "record_type": "node",
        "schema_version": SCHEMA_VERSION,
        "family_id": family_id,
        "object_id": object_id,
        "intrinsic_dimension": int(intrinsic_dimension),
        "ambient_dimension": int(ambient_dimension),
        "target_dimension": int(target_dimension) if target_dimension is not None else None,
        "generator": generator,
        "representation_mode": representation_mode,
        "topology_ref": topology_ref,
        "geometry_ref": geometry_ref,
        "temporal_state": temporal_state,
        "provenance": provenance,
        "evidence_refs": evidence_refs or [],
        "extensions": extensions or {},
    }
    node["node_id"] = "node-" + sha256_bytes(canonical_json(node).encode("utf-8"))[:32]
    validate_node_basic(node)
    return node


def validate_node_basic(node: dict[str, Any]) -> None:
    required = {
        "record_type", "schema_version", "node_id", "family_id", "object_id",
        "intrinsic_dimension", "ambient_dimension", "target_dimension",
        "generator", "representation_mode", "temporal_state", "provenance",
        "evidence_refs", "extensions",
    }
    missing = sorted(required - set(node))
    if missing:
        raise ValueError(f"Node is missing required fields: {missing}")
    if node["record_type"] != "node" or node["schema_version"] != SCHEMA_VERSION:
        raise ValueError("Unsupported record type or schema version")
    if not isinstance(node["intrinsic_dimension"], int) or not isinstance(node["ambient_dimension"], int):
        raise ValueError("Dimensions must be integers")
    if node["intrinsic_dimension"] < 1 or node["ambient_dimension"] < 1:
        raise ValueError("Dimensions must be positive")
    if node["intrinsic_dimension"] > node["ambient_dimension"]:
        raise ValueError("Intrinsic dimension cannot exceed ambient dimension")
    if node["target_dimension"] is not None and (
        not isinstance(node["target_dimension"], int) or node["target_dimension"] < 1
    ):
        raise ValueError("target_dimension must be null or a positive integer")
    if node["representation_mode"] not in {"EXPLICIT", "SYMBOLIC", "MIXED"}:
        raise ValueError("Invalid representation_mode")
    if node["temporal_state"] not in {"OBSERVED", "HISTORICAL", "HYPOTHETICAL", "PREDICTED"}:
        raise ValueError("Invalid temporal_state")
    prov = node["provenance"]
    for key in ("source", "engine", "engine_version", "created_at", "source_sha256"):
        if not isinstance(prov.get(key), str) or not prov[key]:
            raise ValueError(f"provenance.{key} is required")
    if not re.fullmatch(r"[a-fA-F0-9]{64}", prov["source_sha256"]):
        raise ValueError("provenance.source_sha256 must be a 64-character SHA-256 digest")


def build_schema_validator(schema_path: Path | None):
    if schema_path is None:
        return None
    if not schema_path.is_file():
        raise FileNotFoundError(f"Schema file not found: {schema_path}")
    try:
        from jsonschema import Draft202012Validator, FormatChecker
    except ImportError:
        return None
    schema = load_json(schema_path)
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())


def validate_node(node: dict[str, Any], validator=None) -> None:
    validate_node_basic(node)
    if validator is not None:
        errors = sorted(validator.iter_errors(node), key=lambda err: list(err.path))
        if errors:
            detail = "; ".join(
                f"{'/'.join(map(str, err.path)) or '<root>'}: {err.message}"
                for err in errors[:5]
            )
            raise ValueError(f"Schema validation failed for {node['node_id']}: {detail}")


def _affine_rank(points: list[list[float]], tolerance: float = 1e-10) -> int:
    if not points:
        return 0
    width = len(points[0])
    if width < 1 or any(len(point) != width for point in points):
        raise ValueError("Coordinate rows must have one consistent positive dimension")
    origin = points[0]
    matrix = [[float(x) - float(o) for x, o in zip(point, origin)] for point in points[1:]]
    if not matrix:
        return 0
    row = 0
    for col in range(width):
        pivot = max(range(row, len(matrix)), key=lambda i: abs(matrix[i][col]), default=row)
        if row >= len(matrix) or abs(matrix[pivot][col]) <= tolerance:
            continue
        matrix[row], matrix[pivot] = matrix[pivot], matrix[row]
        value = matrix[row][col]
        matrix[row] = [x / value for x in matrix[row]]
        for i in range(len(matrix)):
            if i == row:
                continue
            factor = matrix[i][col]
            if abs(factor) > tolerance:
                matrix[i] = [x - factor * y for x, y in zip(matrix[i], matrix[row])]
        row += 1
        if row == len(matrix):
            break
    return row


def summarize_mesh(mesh: dict[str, Any]) -> dict[str, Any]:
    faces = mesh.get("faces")
    if not isinstance(faces, list) or not faces:
        raise ValueError("Mesh input must contain a non-empty faces array")
    vertices = mesh.get("vertices")
    points = None
    if vertices is not None:
        if not isinstance(vertices, list) or not vertices:
            raise ValueError("vertices must be a non-empty coordinate array")
        vertex_count = len(vertices)
        width = len(vertices[0])
        if width < 1 or any(not isinstance(row, list) or len(row) != width for row in vertices):
            raise ValueError("All coordinate rows must have the same positive dimension")
        points = [[float(value) for value in row] for row in vertices]
        affine_rank = _affine_rank(points)
        ambient_dimension = width
    else:
        vertex_count = mesh.get("vertex_count")
        if not isinstance(vertex_count, int) or vertex_count < 1:
            raise ValueError("Mesh needs vertices or a positive vertex_count")
        affine_rank = None
        ambient_dimension = 3

    edges: set[tuple[int, int]] = set()
    vertex_faces = [0] * vertex_count
    neighbors = [set() for _ in range(vertex_count)]
    face_sizes = []
    for face_index, face in enumerate(faces):
        if not isinstance(face, list) or len(face) < 3 or len(set(face)) != len(face):
            raise ValueError(f"Invalid ordered face at index {face_index}")
        if any(not isinstance(v, int) or v < 0 or v >= vertex_count for v in face):
            raise ValueError(f"Out-of-range vertex in face {face_index}")
        face_sizes.append(len(face))
        for vertex in face:
            vertex_faces[vertex] += 1
        for index, a in enumerate(face):
            b = face[(index + 1) % len(face)]
            edge = tuple(sorted((a, b)))
            edges.add(edge)
            neighbors[a].add(b)
            neighbors[b].add(a)

    edge_length_distribution = None
    if points is not None:
        edge_length_distribution = dict(sorted(Counter(
            round(sum((points[a][axis] - points[b][axis]) ** 2
                      for axis in range(ambient_dimension)), 9)
            for a, b in edges
        ).items()))

    return {
        "name": str(mesh.get("name", "unnamed_mesh")),
        "V": vertex_count,
        "E": len(edges),
        "F": len(faces),
        "face_size_distribution": dict(sorted(Counter(face_sizes).items())),
        "faces_per_vertex_distribution": dict(sorted(Counter(vertex_faces).items())),
        "vertex_degree_distribution": dict(sorted(Counter(len(row) for row in neighbors).items())),
        "edge_squared_length_distribution": edge_length_distribution,
        "affine_rank": affine_rank,
        "ambient_dimension": ambient_dimension,
        "has_coordinates": vertices is not None,
    }


def adapt_mesh_input(
    source: Path,
    family_id: str | None = None,
    intrinsic_dimension: int | None = None,
) -> list[dict[str, Any]]:
    source = source.resolve()
    mesh = load_json(source)
    summary = summarize_mesh(mesh)
    intrinsic = summary["affine_rank"] if summary["affine_rank"] is not None else intrinsic_dimension
    if intrinsic is None:
        raise ValueError(
            "Intrinsic dimension cannot be inferred without coordinates; "
            "supply --intrinsic-dimension explicitly."
        )
    family = (
        family_id
        or mesh.get("family_id")
        or f"unclassified:{slug(summary['name'])}"
    )
    provenance, evidence = source_provenance(
        source, "polybrutus_universal", "0.2", "mesh JSON input adapter"
    )
    identity = {
        "input_sha256": provenance["source_sha256"],
        "family_id": family,
        "intrinsic_dimension": intrinsic,
        "ambient_dimension": summary["ambient_dimension"],
        "mesh_signature": summary,
    }
    node = _make_node(
        family_id=family,
        object_identity=identity,
        intrinsic_dimension=int(intrinsic),
        ambient_dimension=int(summary["ambient_dimension"]),
        target_dimension=None,
        generator={
            "name": "polybrutus_universal",
            "version": "0.2",
            "mode": "mesh_input",
            "parameters": {"input_name": summary["name"]},
        },
        representation_mode="EXPLICIT" if summary["has_coordinates"] else "MIXED",
        temporal_state="OBSERVED",
        provenance=provenance,
        topology_ref=str(source),
        geometry_ref=str(source) if summary["has_coordinates"] else None,
        evidence_refs=evidence,
        extensions={
            "combinatorial_signature": {
                key: summary[key] for key in (
                    "V", "E", "F", "face_size_distribution",
                    "faces_per_vertex_distribution", "vertex_degree_distribution"
                )
            },
            "affine_rank": summary["affine_rank"],
            "dimension_basis": (
                "AFFINE_RANK_FROM_INPUT_COORDINATES"
                if summary["affine_rank"] is not None
                else "EXPLICIT_OPERATOR_DECLARATION"
            ),
            "source_adapter": "universal_mesh_json_v0.2",
        },
    )
    return [node]


def adapt_universal_report(
    report_path: Path,
    mesh_path: Path | None = None,
    family_id: str | None = None,
    intrinsic_dimension: int | None = None,
) -> list[dict[str, Any]]:
    report_path = report_path.resolve()
    report = load_json(report_path)
    mesh = load_json(mesh_path.resolve()) if mesh_path is not None else None
    summary = summarize_mesh(mesh) if mesh is not None else None
    if summary is not None:
        for key in ("V", "E", "F"):
            if key in report and int(report[key]) != int(summary[key]):
                raise ValueError(f"Mesh input/report mismatch for {key}: {summary[key]} != {report[key]}")
        if report.get("name") and mesh.get("name") and report["name"] != mesh["name"]:
            raise ValueError(f"Mesh input/report mismatch for name: {mesh['name']} != {report['name']}")
        report_signature = report.get("combinatorial_signature") or {}
        for key in ("face_size_distribution", "faces_per_vertex_distribution", "vertex_degree_distribution"):
            actual = report_signature.get(key, report.get(key))
            if actual is not None:
                normalized = {int(k): int(v) for k, v in actual.items()}
                if normalized != summary[key]:
                    raise ValueError(f"Mesh input/report mismatch for {key}")
    geometry = report.get("geometry") or {}
    report_rank = geometry.get("centered_gram_rank")
    if summary is not None and report_rank is not None and summary["affine_rank"] is not None:
        if int(report_rank) != int(summary["affine_rank"]):
            raise ValueError("Mesh input/report mismatch for centered_gram_rank")
    report_coordinate_dimension = geometry.get("coordinates_dimension")
    if summary is not None and report_coordinate_dimension is not None:
        if int(report_coordinate_dimension) != int(summary["ambient_dimension"]):
            raise ValueError("Mesh input/report mismatch for coordinates_dimension")
    report_lengths = geometry.get("edge_squared_length_distribution")
    if summary is not None and report_lengths is not None and summary["edge_squared_length_distribution"] is not None:
        normalized_lengths = {round(float(k), 9): int(v) for k, v in report_lengths.items()}
        if normalized_lengths != summary["edge_squared_length_distribution"]:
            raise ValueError("Mesh input/report mismatch for edge_squared_length_distribution")
    if summary is not None and summary["affine_rank"] is not None:
        intrinsic = summary["affine_rank"]
        dimension_basis = "AFFINE_RANK_FROM_MESH_INPUT_COORDINATES"
    elif isinstance(report_rank, int) and report_rank > 0:
        intrinsic = report_rank
        dimension_basis = "CENTERED_GRAM_RANK_FROM_UNIVERSAL_REPORT"
    elif intrinsic_dimension is not None:
        intrinsic = intrinsic_dimension
        dimension_basis = "EXPLICIT_OPERATOR_DECLARATION"
    else:
        raise ValueError(
            "Cannot determine intrinsic dimension from this report. "
            "Supply --mesh with coordinates or --intrinsic-dimension."
        )
    ambient = (
        summary["ambient_dimension"] if summary is not None
        else int(geometry.get("coordinates_dimension", 3))
    )
    if intrinsic > ambient:
        raise ValueError("Resolved intrinsic dimension exceeds ambient dimension")
    name = str(report.get("name", "unnamed_polyhedron"))
    family = (
        family_id
        or (mesh.get("family_id") if mesh else None)
        or f"unclassified:{slug(name)}"
    )
    evidence_paths = [mesh_path] if mesh_path is not None else []
    provenance, evidence = source_provenance(
        report_path, "polybrutus_universal", "0.2",
        "universal report adapter", evidence_paths
    )
    signature = report.get("combinatorial_signature") or {
        key: report.get(key) for key in ("V", "E", "F", "p", "q")
    }
    mesh_digest = sha256_file(mesh_path.resolve()) if mesh_path is not None else None
    base_identity = {
        "input_mesh_sha256": mesh_digest,
        "report_signature": signature if mesh_digest is None else None,
        "family_id": family,
        "intrinsic_dimension": intrinsic,
        "ambient_dimension": ambient,
    }
    base = _make_node(
        family_id=family,
        object_identity=base_identity,
        intrinsic_dimension=int(intrinsic),
        ambient_dimension=int(ambient),
        target_dimension=None,
        generator={
            "name": "polybrutus_universal",
            "version": "0.2",
            "mode": "mesh_analysis",
            "parameters": {"input_name": name, "input_mesh_sha256": mesh_digest},
        },
        representation_mode="MIXED",
        temporal_state="OBSERVED",
        provenance=provenance,
        topology_ref=str(mesh_path.resolve()) if mesh_path else str(report_path),
        geometry_ref=str(mesh_path.resolve()) if mesh_path and summary["has_coordinates"] else None,
        evidence_refs=evidence,
        extensions={
            "combinatorial_signature": signature,
            "geometry_summary": geometry,
            "dimension_basis": dimension_basis,
            "source_adapter": "universal_report_v0.2",
            "report_name": name,
        },
    )
    nodes = [base]

    extension = report.get("orthogonal_product_extension")
    if extension is not None:
        target = int(extension["dimension"])
        axes = int(extension["extension_axes"])
        if target < 3 or axes < 0:
            raise ValueError("Invalid orthogonal product extension dimensions")
        extended_intrinsic = int(intrinsic) + axes
        if extended_intrinsic > target:
            raise ValueError("Extended intrinsic dimension exceeds declared target dimension")
        heights = extension.get("heights", [])
        extension_family = f"{family}:cartesian_interval_product"
        materialized = extension.get("materialized_vertices") is not None
        ext_identity = {
            "base_object_id": base["object_id"],
            "extension_dimension": target,
            "extension_axes": axes,
            "heights": heights,
            "f_vector": extension.get("f_vector"),
        }
        ext_node = _make_node(
            family_id=extension_family,
            object_identity=ext_identity,
            intrinsic_dimension=extended_intrinsic,
            ambient_dimension=target,
            target_dimension=target,
            generator={
                "name": "polybrutus_universal",
                "version": "0.2",
                "mode": "cartesian_product_intervals",
                "parameters": {
                    "base_object_id": base["object_id"],
                    "extension_axes": axes,
                    "heights": heights,
                },
            },
            representation_mode="MIXED" if materialized else "SYMBOLIC",
            temporal_state="OBSERVED",
            provenance=provenance,
            topology_ref=None,
            geometry_ref=str(report_path) if materialized else None,
            evidence_refs=evidence,
            extensions={
                "base_object_id": base["object_id"],
                "base_family_id": family,
                "f_vector": extension.get("f_vector"),
                "vertices": extension.get("vertices"),
                "edges": extension.get("edges"),
                "facets": extension.get("facets"),
                "boundary_euler_characteristic": extension.get("boundary_euler_characteristic"),
                "euler_check": extension.get("euler_check"),
                "materialization_note": extension.get("materialization_note"),
                "source_adapter": "universal_report_v0.2",
            },
        )
        nodes.append(ext_node)
    return nodes


def adapt_infinity_jsonl(source: Path) -> list[dict[str, Any]]:
    source = source.resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    parsed = []
    for line_number, line in enumerate(source.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            parsed.append((line_number, json.loads(line)))
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid JSONL at line {line_number}: {exc}") from exc
    if len(parsed) < 2:
        raise ValueError("Infinity JSONL must contain a seed header and at least one dimension row")
    header = parsed[0][1]
    seed = header.get("seed")
    if not isinstance(seed, dict):
        raise ValueError("Infinity JSONL first record must contain a seed descriptor")
    rows = [record for _, record in parsed[1:]]
    dimensions = [int(row["dimension"]) for row in rows]
    if len(set(dimensions)) != len(dimensions) or any(d < 3 for d in dimensions):
        raise ValueError("Infinity dimension rows must be unique integers >= 3")
    series_target = max(dimensions)
    provenance, evidence = source_provenance(
        source, "polybrutus_infinity", "0.1", "JSONL seed + symbolic dimension rows adapter"
    )
    nodes = []
    for row in rows:
        mode = str(row["mode"])
        base_kind = str(row["base"])
        sides = int(row["sides"])
        dimension = int(row["dimension"])
        rank = int(row.get("affine_rank", dimension))
        family = f"polybrutus-infinity:{base_kind}:n{sides}:{mode}"
        parameters = {
            "base": base_kind,
            "sides": sides,
            "height": seed.get("height"),
            "seed_descriptor": seed,
            "series_target_dimension": series_target,
        }
        identity = {
            "family_id": family,
            "dimension": dimension,
            "generator_parameters": parameters,
            "affine_rank": rank,
            "vertices": row.get("vertices"),
            "sum_squared_distances": row.get("sum_squared_distances"),
        }
        node = _make_node(
            family_id=family,
            object_identity=identity,
            intrinsic_dimension=rank,
            ambient_dimension=dimension,
            target_dimension=dimension,
            generator={
                "name": "polybrutus_infinity",
                "version": "0.1",
                "mode": mode,
                "parameters": parameters,
            },
            representation_mode="SYMBOLIC",
            temporal_state="OBSERVED",
            provenance=provenance,
            topology_ref=None,
            geometry_ref=None,
            evidence_refs=evidence,
            extensions={
                "source_schema": header.get("schema", "polybrutus-infinity-v0.1"),
                "series_target_dimension": series_target,
                "metrics": {
                    key: row.get(key) for key in (
                        "vertices", "pairs", "sum_squared_distances", "distance_rule"
                    )
                },
                "source_adapter": "infinity_jsonl_v0.1",
            },
        )
        nodes.append(node)
    return nodes


def load_registry(path: Path, validator=None) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    records = []
    seen = set()
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Invalid registry JSONL at line {line_number}: {exc}") from exc
        validate_node(record, validator)
        node_id = record["node_id"]
        if node_id in seen:
            raise ValueError(f"Duplicate node_id in registry: {node_id}")
        seen.add(node_id)
        records.append(record)
    return records


def register_nodes(
    registry_path: Path,
    nodes: list[dict[str, Any]],
    schema_path: Path | None = DEFAULT_SCHEMA,
) -> dict[str, int]:
    registry_path = registry_path.resolve()
    registry_path.parent.mkdir(parents=True, exist_ok=True)
    validator = build_schema_validator(schema_path)
    existing = load_registry(registry_path, validator)
    by_id = {record["node_id"]: record for record in existing}
    added = 0
    unchanged = 0
    for node in nodes:
        validate_node(node, validator)
        prior = by_id.get(node["node_id"])
        if prior is not None:
            if canonical_json(prior) != canonical_json(node):
                raise ValueError(
                    f"Node ID collision with different content: {node['node_id']}. "
                    "Existing registry was not changed."
                )
            unchanged += 1
            continue
        by_id[node["node_id"]] = node
        existing.append(node)
        added += 1

    if added:
        temp_name = None
        try:
            with tempfile.NamedTemporaryFile(
                "w", encoding="utf-8", newline="\n",
                dir=registry_path.parent, prefix=registry_path.name + ".",
                suffix=".tmp", delete=False
            ) as stream:
                temp_name = stream.name
                for record in existing:
                    stream.write(canonical_json(record) + "\n")
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temp_name, registry_path)
        except Exception:
            if temp_name and os.path.exists(temp_name):
                os.unlink(temp_name)
            raise
    elif not registry_path.exists():
        registry_path.write_text("", encoding="utf-8")

    return {"added": added, "unchanged": unchanged, "total": len(existing)}


def command_init(args) -> None:
    path = Path(args.registry)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        validator = build_schema_validator(Path(args.schema))
        records = load_registry(path, validator)
        print(json.dumps({"status": "EXISTS_VALIDATED", "total": len(records), "registry": str(path.resolve())}, indent=2))
        return
    path.write_text("", encoding="utf-8")
    print(json.dumps({"status": "CREATED", "total": 0, "registry": str(path.resolve())}, indent=2))


def command_import(args) -> None:
    registry = Path(args.registry)
    schema = Path(args.schema)
    if args.action == "import-infinity":
        nodes = adapt_infinity_jsonl(Path(args.source))
    elif args.action == "import-universal":
        nodes = adapt_universal_report(
            Path(args.report),
            Path(args.mesh) if args.mesh else None,
            args.family_id,
            args.intrinsic_dimension,
        )
    else:
        nodes = adapt_mesh_input(
            Path(args.source), args.family_id, args.intrinsic_dimension
        )
    result = register_nodes(registry, nodes, schema)
    result.update({
        "source_nodes": len(nodes),
        "registry": str(registry.resolve()),
        "node_id_first": nodes[0]["node_id"] if nodes else None,
        "node_id_last": nodes[-1]["node_id"] if nodes else None,
    })
    print(json.dumps(result, indent=2, ensure_ascii=False))


def command_verify(args) -> None:
    validator = build_schema_validator(Path(args.schema))
    records = load_registry(Path(args.registry), validator)
    dimensions = sorted({record["intrinsic_dimension"] for record in records})
    families = sorted({record["family_id"] for record in records})
    print(json.dumps({
        "status": "PASS",
        "records": len(records),
        "unique_node_ids": len({record["node_id"] for record in records}),
        "families": len(families),
        "intrinsic_dimensions": dimensions,
        "schema_validation": "Draft 2020-12" if validator is not None else "basic validation only",
        "registry": str(Path(args.registry).resolve()),
    }, indent=2, ensure_ascii=False))


def command_list(args) -> None:
    validator = build_schema_validator(Path(args.schema))
    records = load_registry(Path(args.registry), validator)
    limit = max(0, args.limit)
    rows = [{
        "node_id": record["node_id"],
        "family_id": record["family_id"],
        "object_id": record["object_id"],
        "intrinsic_dimension": record["intrinsic_dimension"],
        "ambient_dimension": record["ambient_dimension"],
        "target_dimension": record["target_dimension"],
        "generator": record["generator"]["name"],
        "mode": record["generator"]["mode"],
        "representation_mode": record["representation_mode"],
    } for record in records[:limit]]
    print(json.dumps({"total": len(records), "shown": len(rows), "nodes": rows}, indent=2, ensure_ascii=False))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="PolyBrutus Ω Vortex Phase A — canonical node registry")
    sub = parser.add_subparsers(dest="action", required=True)

    def add_common(command):
        command.add_argument("--registry", default=str(DEFAULT_REGISTRY))
        command.add_argument("--schema", default=str(DEFAULT_SCHEMA))

    init = sub.add_parser("init", help="Create or validate an empty/existing node registry")
    add_common(init)
    init.set_defaults(func=command_init)

    infinity = sub.add_parser("import-infinity", help="Import all dimension rows from a PolyBrutus Infinity JSONL run")
    add_common(infinity)
    infinity.add_argument("--source", required=True)
    infinity.set_defaults(func=command_import)

    universal = sub.add_parser("import-universal", help="Import a Universal V0.2 report and optional original mesh")
    add_common(universal)
    universal.add_argument("--report", required=True)
    universal.add_argument("--mesh")
    universal.add_argument("--family-id")
    universal.add_argument("--intrinsic-dimension", type=int)
    universal.set_defaults(func=command_import)

    mesh = sub.add_parser("import-mesh", help="Import a raw Universal V0.2 mesh JSON")
    add_common(mesh)
    mesh.add_argument("--source", required=True)
    mesh.add_argument("--family-id")
    mesh.add_argument("--intrinsic-dimension", type=int)
    mesh.set_defaults(func=command_import)

    verify = sub.add_parser("verify", help="Validate every registry record and uniqueness")
    add_common(verify)
    verify.set_defaults(func=command_verify)

    listing = sub.add_parser("list", help="List a bounded number of registry nodes")
    add_common(listing)
    listing.add_argument("--limit", type=int, default=20)
    listing.set_defaults(func=command_list)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        args.func(args)
        return 0
    except Exception as exc:
        parser.exit(2, f"ERROR: {exc}\n")


if __name__ == "__main__":
    raise SystemExit(main())
