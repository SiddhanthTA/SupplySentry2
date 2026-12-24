#!/usr/bin/env python3
r"""Bounded Geofabrik/OpenStreetMap Southern Zone Stage C validation.

Run from the repository root:
    py -3.12 .\experiments\source-probes\stage-c\probe_geofabrik_osm.py

The script checks the official Southern Zone extract metadata and extent,
downloads the public PBF only after a disk-space/size preflight and explicit
console confirmation, verifies the provider MD5, computes a local SHA-256,
and scans the PBF with pyosmium. It makes no project/database changes.

All downloads, indexes and reports are written outside Git under
data/source-experiments/stage-c/geofabrik-osm by default. You may select an
external drive with --output-dir.
"""
from __future__ import annotations

import argparse
import csv
import gc
import hashlib
import html
from html.parser import HTMLParser
import importlib.metadata
import json
import math
import os
import platform
import re
import shutil
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

VERSION = "1.0.0"
REGION_PAGE = "https://download.geofabrik.de/asia/india/southern-zone/"
PBF_URL = REGION_PAGE + "southern-zone-latest.osm.pbf"
MD5_URL = PBF_URL + ".md5"
EXTENT_URL = REGION_PAGE + "southern-zone.geojson"
USER_AGENT = "SupplySentry2-StageC-OSM-Feasibility/1.0 (academic research)"
TIMEOUT_SECONDS = 60
CHUNK_BYTES = 1024 * 1024
MAX_DOWNLOAD_BYTES = 1_000_000_000
PILOT_BBOX = {
    "min_lon": 79.0,
    "min_lat": 12.0,
    "max_lon": 82.0,
    "max_lat": 14.0,
}
PORTS = {
    "Chennai Port": (13.1012056, 80.2967783),
    "Kamarajar Port": (13.2583333, 80.35),
}
ROAD_ATTRIBUTE_KEYS = (
    "name", "ref", "surface", "smoothness", "maxspeed", "lanes",
    "oneway", "access", "motor_vehicle", "motorcar", "hgv",
    "bridge", "tunnel", "junction", "width",
)
ASSET_TAG_MATCHES = {
    "landuse": {"port"},
    "industrial": {"port"},
    "amenity": {"port"},
    "man_made": {"pier", "quay"},
    "waterway": {"dock"},
    "seamark:type": {"harbour"},
}
TARGET_NAME_TERMS = (
    "chennai", "kamarajar", "ennore", "kattupalli", "royapuram",
)
DRIVABLE_HIGHWAY_VALUES = {
    "motorway", "motorway_link", "trunk", "trunk_link",
    "primary", "primary_link", "secondary", "secondary_link",
    "tertiary", "tertiary_link", "unclassified", "residential",
    "living_street", "service", "road",
}


class TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []

    def handle_data(self, data: str) -> None:
        if data and data.strip():
            self.parts.append(data.strip())

    def text(self) -> str:
        return " ".join(self.parts)


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def utc_iso(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def request_bytes(url: str, method: str = "GET", max_bytes: int | None = None) -> tuple[bytes, dict]:
    req = Request(
        url,
        method=method,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/json, text/plain, application/octet-stream, text/html;q=0.8",
        },
    )
    started = time.perf_counter()
    with urlopen(req, timeout=TIMEOUT_SECONDS) as response:
        headers = {
            "http_status": response.status,
            "content_type": response.headers.get("Content-Type"),
            "content_length": response.headers.get("Content-Length"),
            "last_modified": response.headers.get("Last-Modified"),
            "etag": response.headers.get("ETag"),
            "duration_seconds": round(time.perf_counter() - started, 3),
        }
        if method == "HEAD":
            return b"", headers
        body = response.read(max_bytes + 1 if max_bytes is not None else -1)
        if max_bytes is not None and len(body) > max_bytes:
            raise ValueError(f"Response from {url} exceeded the {max_bytes}-byte safety limit.")
        headers["response_bytes"] = len(body)
        headers["duration_seconds"] = round(time.perf_counter() - started, 3)
        return body, headers


def parse_md5(text: str) -> str:
    match = re.search(r"\b([0-9a-fA-F]{32})\b", text)
    if not match:
        raise ValueError("Geofabrik MD5 sidecar did not contain a 32-character MD5 digest.")
    return match.group(1).lower()


def point_in_ring(lon: float, lat: float, ring: list) -> bool:
    """Ray-casting point-in-ring check; points exactly on the boundary count inside."""
    if len(ring) < 3:
        return False
    inside = False
    eps = 1e-10
    for i in range(len(ring)):
        x1, y1 = float(ring[i][0]), float(ring[i][1])
        x2, y2 = float(ring[(i + 1) % len(ring)][0]), float(ring[(i + 1) % len(ring)][1])
        cross = (lon - x1) * (y2 - y1) - (lat - y1) * (x2 - x1)
        if abs(cross) <= eps and min(x1, x2) - eps <= lon <= max(x1, x2) + eps and min(y1, y2) - eps <= lat <= max(y1, y2) + eps:
            return True
        if (y1 > lat) != (y2 > lat):
            at_x = (x2 - x1) * (lat - y1) / (y2 - y1) + x1
            if lon < at_x:
                inside = not inside
    return inside


def point_in_polygon(lon: float, lat: float, coordinates: list) -> bool:
    if not coordinates or not point_in_ring(lon, lat, coordinates[0]):
        return False
    return not any(point_in_ring(lon, lat, hole) for hole in coordinates[1:])


def point_in_geojson(lon: float, lat: float, payload: dict) -> bool:
    kind = payload.get("type")
    if kind == "FeatureCollection":
        return any(
            point_in_geojson(lon, lat, feature)
            for feature in payload.get("features", [])
            if isinstance(feature, dict)
        )
    if kind == "Feature":
        geometry = payload.get("geometry")
        return point_in_geojson(lon, lat, geometry) if isinstance(geometry, dict) else False
    if kind == "Polygon":
        return point_in_polygon(lon, lat, payload.get("coordinates", []))
    if kind == "MultiPolygon":
        return any(point_in_polygon(lon, lat, polygon) for polygon in payload.get("coordinates", []))
    if kind == "GeometryCollection":
        return any(
            point_in_geojson(lon, lat, geometry)
            for geometry in payload.get("geometries", [])
            if isinstance(geometry, dict)
        )
    return False


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius = 6371.0088
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi, d_lambda = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(d_phi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2
    return 2 * radius * math.asin(min(1.0, math.sqrt(min(1.0, a))))


def inside_bbox(lon: float, lat: float) -> bool:
    return (
        PILOT_BBOX["min_lon"] <= lon <= PILOT_BBOX["max_lon"]
        and PILOT_BBOX["min_lat"] <= lat <= PILOT_BBOX["max_lat"]
    )


def clip_segment_to_bbox(a: tuple[float, float], b: tuple[float, float]) -> tuple[tuple[float, float], tuple[float, float]] | None:
    """Liang-Barsky segment clip in longitude/latitude degrees."""
    x0, y0 = a
    x1, y1 = b
    dx, dy = x1 - x0, y1 - y0
    p_values = (-dx, dx, -dy, dy)
    q_values = (
        x0 - PILOT_BBOX["min_lon"],
        PILOT_BBOX["max_lon"] - x0,
        y0 - PILOT_BBOX["min_lat"],
        PILOT_BBOX["max_lat"] - y0,
    )
    t0, t1 = 0.0, 1.0
    for p, q in zip(p_values, q_values):
        if abs(p) < 1e-15:
            if q < 0:
                return None
            continue
        ratio = q / p
        if p < 0:
            if ratio > t1:
                return None
            t0 = max(t0, ratio)
        else:
            if ratio < t0:
                return None
            t1 = min(t1, ratio)
    if t0 > t1:
        return None
    return (
        (x0 + t0 * dx, y0 + t0 * dy),
        (x0 + t1 * dx, y0 + t1 * dy),
    )


def tags_dict(tags) -> dict[str, str]:
    return {tag.k: tag.v for tag in tags}


def is_asset_candidate(tags: dict[str, str]) -> bool:
    for key, values in ASSET_TAG_MATCHES.items():
        if tags.get(key) in values:
            return True
    if tags.get("harbour") not in (None, "", "no"):
        return True
    if tags.get("port") not in (None, "", "no"):
        return True
    return tags.get("seamark:type") == "harbour"


def target_name_match(name: str | None) -> bool:
    if not name:
        return False
    lowered = name.casefold()
    return any(term in lowered for term in TARGET_NAME_TERMS)


def save_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def download_pbf(pbf_path: Path, expected_md5: str, expected_length: int, head_headers: dict) -> dict:
    pbf_path.parent.mkdir(parents=True, exist_ok=True)
    part_path = pbf_path.with_suffix(pbf_path.suffix + ".part")
    if part_path.exists():
        raise FileExistsError(
            f"Incomplete download exists: {part_path}. Inspect it and remove/rename it manually before retrying."
        )

    if pbf_path.exists():
        existing_md5 = hashlib.md5()
        existing_sha = hashlib.sha256()
        size = 0
        with pbf_path.open("rb") as handle:
            while chunk := handle.read(CHUNK_BYTES):
                size += len(chunk)
                existing_md5.update(chunk)
                existing_sha.update(chunk)
        if size == expected_length and existing_md5.hexdigest() == expected_md5:
            return {
                "download_action": "REUSED_EXISTING_VERIFIED_FILE",
                "file_size_bytes": size,
                "md5_verified": True,
                "md5": existing_md5.hexdigest(),
                "sha256": existing_sha.hexdigest(),
                "last_modified": head_headers.get("last_modified"),
            }
        raise FileExistsError(
            f"{pbf_path} already exists but does not match the live Geofabrik size/MD5. "
            "Do not overwrite it automatically; move it aside and rerun if replacement is intended."
        )

    req = Request(
        PBF_URL,
        headers={"User-Agent": USER_AGENT, "Accept": "application/octet-stream"},
    )
    md5 = hashlib.md5()
    sha256 = hashlib.sha256()
    downloaded = 0
    started = time.perf_counter()
    last_report = 0
    try:
        with urlopen(req, timeout=TIMEOUT_SECONDS) as response, part_path.open("xb") as output:
            status = response.status
            response_length = response.headers.get("Content-Length")
            if status != 200:
                raise RuntimeError(f"Unexpected PBF download HTTP status: {status}")
            if response_length and int(response_length) != expected_length:
                raise RuntimeError(
                    f"GET Content-Length ({response_length}) differs from the preflight HEAD ({expected_length})."
                )
            while True:
                chunk = response.read(CHUNK_BYTES)
                if not chunk:
                    break
                downloaded += len(chunk)
                if downloaded > expected_length:
                    raise RuntimeError("Downloaded more bytes than the preflight Content-Length.")
                md5.update(chunk)
                sha256.update(chunk)
                output.write(chunk)
                if downloaded - last_report >= 100 * 1024 * 1024:
                    print(f"  Downloaded {downloaded / (1024**2):.1f} MiB / {expected_length / (1024**2):.1f} MiB")
                    last_report = downloaded
        if downloaded != expected_length:
            raise RuntimeError(
                f"Downloaded {downloaded} bytes but expected {expected_length}; incomplete file retained as {part_path}."
            )
        actual_md5 = md5.hexdigest()
        if actual_md5 != expected_md5:
            raise RuntimeError(
                f"MD5 mismatch. Expected {expected_md5}, received {actual_md5}. "
                f"Incomplete/untrusted file retained as {part_path}."
            )
        os.replace(part_path, pbf_path)
    except Exception:
        # Keep the .part file for inspection; it is never treated as a valid extract.
        raise

    return {
        "download_action": "DOWNLOADED_AND_MD5_VERIFIED",
        "file_size_bytes": downloaded,
        "md5_verified": True,
        "md5": md5.hexdigest(),
        "sha256": sha256.hexdigest(),
        "download_duration_seconds": round(time.perf_counter() - started, 3),
        "last_modified": head_headers.get("last_modified"),
    }


def process_pbf(pbf_path: Path, run_dir: Path) -> dict:
    try:
        import osmium
    except ImportError as exc:
        raise RuntimeError(
            "The 'osmium' Python package is missing. Install the pinned Windows/Python 3.12 wheel first:\n"
            "  py -3.12 -m pip install --only-binary=:all: osmium==4.4.0"
        ) from exc

    index_path = run_dir / "node-location-index.data"
    if index_path.exists():
        raise FileExistsError(f"Node location index unexpectedly exists: {index_path}")

    counts = Counter()
    highway_counts_region = Counter()
    highway_counts_pilot = Counter()
    access_counts_pilot = Counter()
    pilot_tag_presence = Counter()
    asset_type_counts = Counter()
    relation_asset_counts = Counter()
    road_rows: list[dict] = []
    asset_rows: list[dict] = []
    node_way_degree = Counter()
    node_bounds = {
        "min_lon": None, "min_lat": None, "max_lon": None, "max_lat": None,
    }
    geometry_stats = Counter()
    length_by_highway_km = Counter()
    nearest_port_vertex = {name: math.inf for name in PORTS}
    roads_within_port_radius = {
        name: {"5_km": 0, "25_km": 0}
        for name in PORTS
    }
    tagged_nodes_in_pilot = 0
    target_name_matches = []
    max_asset_rows = 5000

    processor = osmium.FileProcessor(str(pbf_path)).with_locations(
        f"sparse_file_array,{index_path}"
    )
    started = time.perf_counter()
    try:
        for obj in processor:
            object_type = "node" if obj.is_node() else "way" if obj.is_way() else "relation" if obj.is_relation() else "other"
            counts[object_type] += 1
            if int(obj.id) <= 0:
                geometry_stats["non_positive_object_ids"] += 1

            tags = tags_dict(obj.tags)
            name = tags.get("name")
            matched_name = target_name_match(name)
            asset_candidate = is_asset_candidate(tags)

            if obj.is_node():
                if not obj.location.valid():
                    geometry_stats["invalid_node_locations"] += 1
                    continue
                lon, lat = float(obj.lon), float(obj.lat)
                node_bounds["min_lon"] = lon if node_bounds["min_lon"] is None else min(node_bounds["min_lon"], lon)
                node_bounds["min_lat"] = lat if node_bounds["min_lat"] is None else min(node_bounds["min_lat"], lat)
                node_bounds["max_lon"] = lon if node_bounds["max_lon"] is None else max(node_bounds["max_lon"], lon)
                node_bounds["max_lat"] = lat if node_bounds["max_lat"] is None else max(node_bounds["max_lat"], lat)

                if inside_bbox(lon, lat):
                    geometry_stats["nodes_in_pilot_bbox"] += 1
                    if tags:
                        tagged_nodes_in_pilot += 1
                    if asset_candidate:
                        asset_type_counts["node"] += 1
                    if asset_candidate or matched_name:
                        if len(asset_rows) < max_asset_rows:
                            asset_rows.append({
                                "object_type": "node",
                                "osm_id": obj.id,
                                "name": name,
                                "asset_tag_candidate": asset_candidate,
                                "target_name_match": matched_name,
                                "geometry_location": f"{lon:.7f},{lat:.7f}",
                                "tags_json": json.dumps(tags, ensure_ascii=False, sort_keys=True),
                            })
                if matched_name:
                    target_name_matches.append({
                        "object_type": "node", "osm_id": obj.id,
                        "name": name, "inside_pilot_bbox": inside_bbox(lon, lat),
                    })
                continue

            if obj.is_relation():
                if asset_candidate:
                    relation_asset_counts[str(tags.get("seamark:type") or tags.get("landuse") or tags.get("industrial") or tags.get("harbour") or tags.get("port") or "other")] += 1
                if matched_name:
                    target_name_matches.append({
                        "object_type": "relation", "osm_id": obj.id,
                        "name": name, "inside_pilot_bbox": None,
                    })
                    if len(asset_rows) < max_asset_rows:
                        asset_rows.append({
                            "object_type": "relation",
                            "osm_id": obj.id,
                            "name": name,
                            "asset_tag_candidate": asset_candidate,
                            "target_name_match": True,
                            "geometry_location": "RELATION_GEOMETRY_NOT_ASSEMBLED",
                            "tags_json": json.dumps(tags, ensure_ascii=False, sort_keys=True),
                        })
                continue

            if not obj.is_way():
                continue

            highway = tags.get("highway")
            node_refs = []
            coordinates: list[tuple[float, float] | None] = []
            invalid_refs = 0
            if highway or asset_candidate or matched_name:
                node_refs = list(obj.nodes)
                for node_ref in node_refs:
                    try:
                        valid = node_ref.location.valid()
                    except Exception:
                        valid = False
                    if valid:
                        coordinates.append((float(node_ref.lon), float(node_ref.lat)))
                    else:
                        coordinates.append(None)
                        invalid_refs += 1

            way_touches_bbox = False
            if highway:
                highway_counts_region[highway] += 1
                clipped_segments = []
                for coord in coordinates:
                    if coord is not None and inside_bbox(coord[0], coord[1]):
                        way_touches_bbox = True
                for i in range(len(coordinates) - 1):
                    a, b = coordinates[i], coordinates[i + 1]
                    if a is None or b is None:
                        continue
                    clipped = clip_segment_to_bbox(a, b)
                    if clipped:
                        way_touches_bbox = True
                        clipped_segments.append(clipped)

                if way_touches_bbox:
                    highway_counts_pilot[highway] += 1
                    geometry_stats["highway_ways_touching_pilot_bbox"] += 1
                    geometry_stats["road_way_node_references_in_bbox"] += sum(
                        1 for coord in coordinates if coord is not None and inside_bbox(coord[0], coord[1])
                    )
                    geometry_stats["road_way_node_references_total_in_local_ways"] += len(node_refs)
                    geometry_stats["road_way_node_references_with_valid_location"] += len(node_refs) - invalid_refs
                    geometry_stats["road_way_node_references_missing_location"] += invalid_refs
                    if len(coordinates) < 2 or len(coordinates) - invalid_refs < 2:
                        geometry_stats["local_highway_ways_with_less_than_two_resolved_nodes"] += 1
                    else:
                        geometry_stats["local_highway_ways_with_at_least_two_resolved_nodes"] += 1
                    if invalid_refs:
                        geometry_stats["local_highway_ways_with_missing_node_locations"] += 1

                    local_segment_km = 0.0
                    for start, end in clipped_segments:
                        segment_km = haversine_km(start[1], start[0], end[1], end[0])
                        local_segment_km += segment_km
                    length_by_highway_km[highway] += local_segment_km
                    geometry_stats["clipped_road_segments_inside_pilot_bbox"] += len(clipped_segments)
                    geometry_stats["road_ways_with_nonzero_clipped_length"] += int(local_segment_km > 0)

                    way_min_distances = {}
                    for port_name, (port_lat, port_lon) in PORTS.items():
                        values = [
                            haversine_km(port_lat, port_lon, coord[1], coord[0])
                            for coord in coordinates if coord is not None
                        ]
                        minimum = min(values) if values else None
                        way_min_distances[port_name] = minimum
                        if minimum is not None:
                            nearest_port_vertex[port_name] = min(nearest_port_vertex[port_name], minimum)
                            if minimum <= 5:
                                roads_within_port_radius[port_name]["5_km"] += 1
                            if minimum <= 25:
                                roads_within_port_radius[port_name]["25_km"] += 1

                    for node_ref, coord in zip(node_refs, coordinates):
                        if coord is not None and inside_bbox(coord[0], coord[1]):
                            node_way_degree[int(node_ref.ref)] += 1

                    for key in ROAD_ATTRIBUTE_KEYS:
                        if tags.get(key) not in (None, ""):
                            pilot_tag_presence[key] += 1
                    for key in ("access", "motor_vehicle", "motorcar", "hgv"):
                        value = tags.get(key)
                        if value:
                            access_counts_pilot[f"{key}={value}"] += 1

                    road_rows.append({
                        "osm_id": obj.id,
                        "name": name,
                        "ref": tags.get("ref"),
                        "highway": highway,
                        "vehicle_road_candidate": highway in DRIVABLE_HIGHWAY_VALUES,
                        "surface": tags.get("surface"),
                        "smoothness": tags.get("smoothness"),
                        "maxspeed": tags.get("maxspeed"),
                        "lanes": tags.get("lanes"),
                        "oneway": tags.get("oneway"),
                        "access": tags.get("access"),
                        "motor_vehicle": tags.get("motor_vehicle"),
                        "motorcar": tags.get("motorcar"),
                        "hgv": tags.get("hgv"),
                        "bridge": tags.get("bridge"),
                        "tunnel": tags.get("tunnel"),
                        "junction": tags.get("junction"),
                        "node_reference_count": len(node_refs),
                        "resolved_node_locations": len(node_refs) - invalid_refs,
                        "missing_node_locations": invalid_refs,
                        "segments_clipped_to_pilot_bbox": len(clipped_segments),
                        "clipped_length_inside_pilot_bbox_km": round(local_segment_km, 4),
                        "nearest_chennai_port_vertex_km": round(way_min_distances["Chennai Port"], 3) if way_min_distances["Chennai Port"] is not None else None,
                        "nearest_kamarajar_port_vertex_km": round(way_min_distances["Kamarajar Port"], 3) if way_min_distances["Kamarajar Port"] is not None else None,
                    })

            # Port/facility candidates represented as nodes or ways.
            if (asset_candidate or matched_name) and len(asset_rows) < max_asset_rows:
                object_coords = [coord for coord in coordinates if coord is not None]
                any_in_bbox = any(inside_bbox(lon, lat) for lon, lat in object_coords)
                if any_in_bbox:
                    if asset_candidate:
                        asset_type_counts["way"] += 1
                    asset_rows.append({
                        "object_type": "way",
                        "osm_id": obj.id,
                        "name": name,
                        "asset_tag_candidate": asset_candidate,
                        "target_name_match": matched_name,
                        "geometry_location": "WAY_WITH_NODE_LOCATIONS",
                        "tags_json": json.dumps(tags, ensure_ascii=False, sort_keys=True),
                    })
            if matched_name:
                target_name_matches.append({
                    "object_type": "way", "osm_id": obj.id,
                    "name": name,
                    "inside_pilot_bbox": (
                        way_touches_bbox
                        or any(
                            coord is not None and inside_bbox(coord[0], coord[1])
                            for coord in coordinates
                        )
                    ),
                })

    finally:
        del processor
        gc.collect()

    try:
        if index_path.exists():
            index_path.unlink()
    except OSError:
        # Local output remains ignored by Git; retaining the index is safer than failing after a successful scan.
        pass

    degree_counts = Counter()
    for degree in node_way_degree.values():
        if degree == 1:
            degree_counts["degree_1_endpoint_candidates"] += 1
        elif degree == 2:
            degree_counts["degree_2_through_candidates"] += 1
        elif degree >= 3:
            degree_counts["degree_3_plus_junction_candidates"] += 1

    return {
        "parser": {
            "library": "pyosmium",
            "version": importlib.metadata.version("osmium"),
            "pbf_parse_completed": True,
            "processing_duration_seconds": round(time.perf_counter() - started, 3),
            "location_index": "sparse_file_array (temporary disk-backed index; removed after scan when possible)",
        },
        "object_counts": dict(counts),
        "node_coordinate_bounds": node_bounds,
        "pilot": {
            "bbox": PILOT_BBOX,
            "nodes_in_bbox": geometry_stats["nodes_in_pilot_bbox"],
            "tagged_nodes_in_bbox": tagged_nodes_in_pilot,
            "highway_ways_touching_bbox": geometry_stats["highway_ways_touching_pilot_bbox"],
            "road_way_node_references_in_bbox": geometry_stats["road_way_node_references_in_bbox"],
            "road_way_node_references_total_in_local_ways": geometry_stats["road_way_node_references_total_in_local_ways"],
            "road_way_node_references_with_valid_location": geometry_stats["road_way_node_references_with_valid_location"],
            "road_way_node_references_missing_location": geometry_stats["road_way_node_references_missing_location"],
            "local_highway_ways_with_at_least_two_resolved_nodes": geometry_stats["local_highway_ways_with_at_least_two_resolved_nodes"],
            "local_highway_ways_with_less_than_two_resolved_nodes": geometry_stats["local_highway_ways_with_less_than_two_resolved_nodes"],
            "local_highway_ways_with_missing_node_locations": geometry_stats["local_highway_ways_with_missing_node_locations"],
            "clipped_road_segments_inside_bbox": geometry_stats["clipped_road_segments_inside_pilot_bbox"],
            "road_ways_with_nonzero_clipped_length": geometry_stats["road_ways_with_nonzero_clipped_length"],
            "estimated_road_length_km_inside_bbox_by_highway_class": {
                key: round(value, 3) for key, value in sorted(length_by_highway_km.items())
            },
            "road_way_counts_by_highway_class": dict(highway_counts_pilot),
            "road_attribute_nonempty_counts": dict(pilot_tag_presence),
            "road_access_tag_values": dict(access_counts_pilot),
            "road_node_degree_screen": {
                **dict(degree_counts),
                "unique_road_nodes_in_bbox": len(node_way_degree),
                "interpretation": "Way-membership degree only; not a complete routable graph or proof of at-grade junction connectivity.",
            },
            "roads_with_nearby_vertices_by_port": roads_within_port_radius,
            "nearest_road_vertex_to_each_port_km": {
                key: None if math.isinf(value) else round(value, 3)
                for key, value in nearest_port_vertex.items()
            },
        },
        "region_highway_way_counts": dict(highway_counts_region),
        "asset_candidate_object_counts": dict(asset_type_counts),
        "port_tagged_relation_counts_region": dict(relation_asset_counts),
        "target_name_matches": target_name_matches[:500],
        "target_name_match_count": len(target_name_matches),
        "geometry_diagnostics": {
            "invalid_node_locations": geometry_stats["invalid_node_locations"],
            "non_positive_object_ids": geometry_stats["non_positive_object_ids"],
        },
        "outputs": {
            "pilot_road_features_csv": str(run_dir / "pilot_road_features.csv"),
            "pilot_asset_features_csv": str(run_dir / "pilot_asset_features.csv"),
            "road_class_counts_csv": str(run_dir / "road_class_counts.csv"),
        },
        "_road_rows": road_rows,
        "_asset_rows": asset_rows,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/source-experiments/stage-c/geofabrik-osm"),
        help="Local output directory; use an external drive if preferred.",
    )
    parser.add_argument(
        "--minimum-free-space-multiplier",
        type=float,
        default=2.5,
        help="Free-space multiplier applied to the live PBF size, plus 200 MiB.",
    )
    args = parser.parse_args()

    started_at = utc_now()
    run_id = started_at.strftime("%Y%m%dT%H%M%SZ")
    output_root = args.output_dir.expanduser().resolve()
    output_root.mkdir(parents=True, exist_ok=True)
    run_dir = output_root / f"run_{run_id}"
    run_dir.mkdir(parents=True, exist_ok=False)

    summary = {
        "probe": "Geofabrik OpenStreetMap Southern Zone",
        "probe_version": VERSION,
        "run_id": run_id,
        "started_at_utc": utc_iso(started_at),
        "region_page": REGION_PAGE,
        "pbf_url": PBF_URL,
        "md5_url": MD5_URL,
        "extent_url": EXTENT_URL,
        "requests_policy": "One page GET, one PBF HEAD, one MD5 GET, one extent GET, and one PBF GET if download is confirmed; no retries.",
        "downloaded_or_reused_pbf": False,
        "network_requests_for_pbf": 0,
        "pilot_bbox": PILOT_BBOX,
        "port_reference_coordinates": {
            name: {"latitude": coords[0], "longitude": coords[1]}
            for name, coords in PORTS.items()
        },
        "limitations": [
            "OSM is community-maintained mapping data. Feature presence does not prove on-ground completeness or operational road condition.",
            "Road lengths are approximate WGS84 great-circle lengths of clipped line segments; they are screening measures, not engineering measurements.",
            "Road node-degree counts are simple way memberships, not a complete routable graph; grade-separated crossings may not share nodes.",
            "A port tag or name match is a candidate feature, not an authoritative port boundary or facility inventory.",
            "The Southern Zone is a broad regional extract, not a Tamil Nadu-only file; the actual extract boundary is checked against pilot reference coordinates.",
            "The PBF is a current snapshot, not historical OSM data. Daily regional diffs exist, but this probe does not apply updates.",
            "This probe does not evaluate OSM tile-server or geocoding-service availability.",
        ],
    }

    try:
        try:
            import osmium  # noqa: F401
            osmium_version = importlib.metadata.version("osmium")
        except (ImportError, importlib.metadata.PackageNotFoundError) as exc:
            raise RuntimeError(
                "The 'osmium' Python package is required before any large download. Install the pinned wheel first:\n"
                "  py -3.12 -m pip install --only-binary=:all: osmium==4.4.0"
            ) from exc
        summary["parser_dependency"] = {"library": "pyosmium", "version": osmium_version}

        print("SupplySentry2 | Geofabrik / OpenStreetMap Stage C validation")
        print(f"Run ID: {run_id}")
        print(f"Output directory: {run_dir}")
        print("Step 1/5: Reading Geofabrik region metadata...")
        page_body, page_headers = request_bytes(REGION_PAGE, max_bytes=2_000_000)
        page_text_parser = TextExtractor()
        page_text_parser.feed(page_body.decode("utf-8", errors="replace"))
        page_text = re.sub(r"\s+", " ", html.unescape(page_text_parser.text()))
        data_cutoff_match = re.search(
            r"last modified(?: on)?\s+(.{1,100}?)\s+and contains (?:OSM )?data up to\s+(.{1,100}?)(?:\.\s+File size|\s+File size)",
            page_text,
            flags=re.IGNORECASE,
        )
        page_metadata = {
            "http": page_headers,
            "page_sha256": hashlib.sha256(page_body).hexdigest(),
            "displayed_pbf_update_text": {
                "extract_last_modified": data_cutoff_match.group(1).strip() if data_cutoff_match else None,
                "osm_data_cutoff": data_cutoff_match.group(2).strip() if data_cutoff_match else None,
            },
            "page_mentions_pbf": "southern-zone-latest.osm.pbf" in page_text,
            "page_mentions_gpkg": "southern-zone-latest-free.gpkg.zip" in page_text,
            "page_mentions_shapefile": "southern-zone-latest-free.shp.zip" in page_text,
        }
        summary["provider_page_metadata"] = page_metadata

        print("Step 2/5: Checking PBF size, update headers, MD5 and published extract extent...")
        _, head_headers = request_bytes(PBF_URL, method="HEAD")
        if head_headers.get("http_status") != 200:
            raise RuntimeError(f"Geofabrik PBF HEAD returned HTTP {head_headers.get('http_status')}.")
        try:
            content_length = int(head_headers["content_length"])
        except (KeyError, TypeError, ValueError) as exc:
            raise RuntimeError("Geofabrik did not provide a usable PBF Content-Length; refusing an unbounded download.") from exc
        if content_length <= 0 or content_length > MAX_DOWNLOAD_BYTES:
            raise RuntimeError(
                f"Live PBF size {content_length} bytes exceeds the safety policy "
                f"(maximum {MAX_DOWNLOAD_BYTES} bytes) or is invalid. Stop and review before downloading."
            )
        md5_body, md5_headers = request_bytes(MD5_URL, max_bytes=4096)
        expected_md5 = parse_md5(md5_body.decode("utf-8", errors="replace"))
        extent_body, extent_headers = request_bytes(EXTENT_URL, max_bytes=2_000_000)
        extent_geojson = json.loads(extent_body.decode("utf-8"))
        if not isinstance(extent_geojson, dict):
            raise ValueError("Geofabrik extent response is not a GeoJSON object.")
        extent_pilot_checks = {
            name: point_in_geojson(coords[1], coords[0], extent_geojson)
            for name, coords in PORTS.items()
        }
        if not all(extent_pilot_checks.values()):
            raise RuntimeError(
                f"The published Southern Zone boundary does not contain both pilot port reference points: {extent_pilot_checks}. "
                "Do not download/process the extract for this pilot."
            )
        summary["provider_file_metadata"] = {
            "pbf_head": head_headers,
            "md5_sidecar": {
                "http_status": md5_headers.get("http_status"),
                "content_type": md5_headers.get("content_type"),
                "expected_md5": expected_md5,
            },
            "extent_geojson": {
                "http_status": extent_headers.get("http_status"),
                "content_type": extent_headers.get("content_type"),
                "sha256": hashlib.sha256(extent_body).hexdigest(),
                "geometry_type": extent_geojson.get("type"),
                "pilot_ports_inside_published_extent": extent_pilot_checks,
            },
            "live_pbf_size_bytes": content_length,
            "live_pbf_size_mib": round(content_length / (1024**2), 2),
            "maximum_allowed_pbf_bytes": MAX_DOWNLOAD_BYTES,
        }

        free_bytes = shutil.disk_usage(output_root).free
        required_free = int(content_length * args.minimum_free_space_multiplier) + 200 * 1024 * 1024
        summary["disk_preflight"] = {
            "output_root": str(output_root),
            "free_bytes": free_bytes,
            "required_free_bytes": required_free,
            "minimum_free_space_multiplier": args.minimum_free_space_multiplier,
            "passed": free_bytes >= required_free,
        }
        if free_bytes < required_free:
            raise RuntimeError(
                f"Insufficient free disk space at {output_root}. "
                f"Free: {free_bytes / (1024**3):.2f} GiB; required safety reserve: {required_free / (1024**3):.2f} GiB. "
                "Rerun with --output-dir pointing to a drive with enough free space."
            )

        print(f"  PBF size: {content_length / (1024**2):.1f} MiB")
        print(f"  Free space: {free_bytes / (1024**3):.2f} GiB; preflight reserve: {required_free / (1024**3):.2f} GiB")
        print(f"  Pilot ports inside Geofabrik extract boundary: {extent_pilot_checks}")
        print(f"  Geofabrik MD5: {expected_md5}")

        pbf_path = output_root / "southern-zone-latest.osm.pbf"
        existing_file = pbf_path.exists()
        if existing_file:
            print("Step 3/5: Existing PBF found; verifying it against the live provider MD5...")
        else:
            print("Step 3/5: About to download the published Southern Zone PBF.")
            answer = input(
                f"Type DOWNLOAD to fetch {content_length / (1024**2):.1f} MiB to {pbf_path}: "
            ).strip()
            if answer != "DOWNLOAD":
                summary["outcome"] = "DOWNLOAD_NOT_CONFIRMED"
                summary["finished_at_utc"] = utc_iso(utc_now())
                summary_path = run_dir / "summary.json"
                summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
                print("Download cancelled. No PBF was downloaded.")
                print(f"Preflight summary: {summary_path}")
                return 2

        download_result = download_pbf(pbf_path, expected_md5, content_length, head_headers)
        summary["pbf_download"] = download_result
        summary["downloaded_or_reused_pbf"] = True
        summary["network_requests_for_pbf"] = 1 if download_result["download_action"] == "DOWNLOADED_AND_MD5_VERIFIED" else 0
        print(
            f"  PBF ready: {download_result['download_action']} | "
            f"SHA-256={download_result['sha256']}"
        )

        print("Step 4/5: Scanning the PBF, resolving way-node coordinates and auditing local roads/assets...")
        scan = process_pbf(pbf_path, run_dir)
        road_rows = scan.pop("_road_rows")
        asset_rows = scan.pop("_asset_rows")
        save_csv(
            run_dir / "pilot_road_features.csv",
            road_rows,
            [
                "osm_id", "name", "ref", "highway", "vehicle_road_candidate", "surface", "smoothness",
                "maxspeed", "lanes", "oneway", "access", "motor_vehicle",
                "motorcar", "hgv", "bridge", "tunnel", "junction",
                "node_reference_count", "resolved_node_locations",
                "missing_node_locations", "segments_clipped_to_pilot_bbox",
                "clipped_length_inside_pilot_bbox_km",
                "nearest_chennai_port_vertex_km", "nearest_kamarajar_port_vertex_km",
            ],
        )
        save_csv(
            run_dir / "pilot_asset_features.csv",
            asset_rows,
            ["object_type", "osm_id", "name", "asset_tag_candidate", "target_name_match", "geometry_location", "tags_json"],
        )
        road_class_rows = [
            {
                "highway_class": highway,
                "regional_way_count": scan["region_highway_way_counts"].get(highway, 0),
                "pilot_bbox_way_count": scan["pilot"]["road_way_counts_by_highway_class"].get(highway, 0),
                "estimated_clipped_length_km": scan["pilot"]["estimated_road_length_km_inside_bbox_by_highway_class"].get(highway, 0.0),
            }
            for highway in sorted(
                set(scan["region_highway_way_counts"]) |
                set(scan["pilot"]["road_way_counts_by_highway_class"])
            )
        ]
        save_csv(
            run_dir / "road_class_counts.csv",
            road_class_rows,
            ["highway_class", "regional_way_count", "pilot_bbox_way_count", "estimated_clipped_length_km"],
        )

        summary["pbf_scan"] = scan
        summary["output_files"] = {
            "summary_json": str(run_dir / "summary.json"),
            "pilot_road_features_csv": str(run_dir / "pilot_road_features.csv"),
            "pilot_asset_features_csv": str(run_dir / "pilot_asset_features.csv"),
            "road_class_counts_csv": str(run_dir / "road_class_counts.csv"),
            "pbf_file": str(pbf_path),
        }
        summary["outcome"] = (
            "PBF_PARSED_AND_PILOT_FEATURES_EXTRACTED"
            if scan["pilot"]["highway_ways_touching_bbox"] > 0
            else "PBF_PARSED_BUT_NO_LOCAL_HIGHWAY_WAYS_FOUND"
        )
        summary["finished_at_utc"] = utc_iso(utc_now())
        summary_path = run_dir / "summary.json"
        summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")

        print("Step 5/5: Writing final reports...")
        print(f"OSM objects: {scan['object_counts']}")
        print(f"Pilot highway ways: {scan['pilot']['highway_ways_touching_bbox']}")
        print(f"Pilot road classes: {scan['pilot']['road_way_counts_by_highway_class']}")
        print(f"Estimated clipped road length (km): {scan['pilot']['estimated_road_length_km_inside_bbox_by_highway_class']}")
        print(f"Road attribute values present: {scan['pilot']['road_attribute_nonempty_counts']}")
        print(f"Port asset candidates: {scan['asset_candidate_object_counts']}")
        print(f"Target port-name matches: {scan['target_name_match_count']}")
        print(f"Geometry diagnostics: {scan['geometry_diagnostics']}")
        print(f"Summary: {summary_path}")
        print(f"Road features: {run_dir / 'pilot_road_features.csv'}")
        print(f"Asset features: {run_dir / 'pilot_asset_features.csv'}")
        print(f"Road class counts: {run_dir / 'road_class_counts.csv'}")
        print("No database, production project files or Git-tracked data were changed.")
        return 0 if summary["outcome"] == "PBF_PARSED_AND_PILOT_FEATURES_EXTRACTED" else 1

    except Exception as exc:
        summary["outcome"] = "FAILED_OR_BLOCKED"
        summary["error"] = f"{type(exc).__name__}: {exc}"
        summary["finished_at_utc"] = utc_iso(utc_now())
        summary_path = run_dir / "summary.json"
        summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Geofabrik/OSM probe stopped: {type(exc).__name__}: {exc}", file=sys.stderr)
        print(f"Partial summary: {summary_path}")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
