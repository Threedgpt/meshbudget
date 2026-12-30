"""Pure-stdlib binary GLB (glTF 2.0) and binary STL header inspector."""

from __future__ import annotations

from dataclasses import dataclass, asdict
import json
from pathlib import Path
import struct
from typing import Dict, Any

GLB_MAGIC = 0x46546C67  # b"glTF" little-endian
GLB_JSON_CHUNK = 0x4E4F534A  # b"JSON" little-endian


class MeshFormatError(ValueError):
    """Raised when a file is truncated, malformed, or not a supported GLB/STL."""


@dataclass(frozen=True)
class MeshReport:
    format: str
    bytes: int
    triangles: int
    primitives: int
    materials: int
    images: int
    webgl_size_pass: bool
    webgl_tri_pass: bool

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def estimate_pbr_vram_mb(
    texture_edge_px: int = 1024,
    map_count: int = 3,
    ktx2_compressed: bool = False,
) -> float:
    """Estimate GPU VRAM in MB for square PBR maps (including mipmaps)."""
    if texture_edge_px <= 0 or map_count <= 0:
        raise ValueError("texture_edge_px and map_count must be positive integers.")
    raw_mb = (texture_edge_px * texture_edge_px * 4 * 1.333 * map_count) / (1024 * 1024)
    return round(raw_mb * (0.25 if ktx2_compressed else 1.0), 2)


def inspect_bytes(
    data: bytes,
    max_webgl_bytes: int = 2 * 1024 * 1024,
    max_webgl_tris: int = 25000,
) -> MeshReport:
    """Inspect raw bytes of a binary .glb (glTF 2.0) or binary .stl file."""
    size = len(data)
    if size < 20:
        raise MeshFormatError(f"Buffer too small ({size} bytes) to be a valid GLB or binary STL.")

    magic, version, total_len = struct.unpack_from("<III", data, 0)
    if magic == GLB_MAGIC:
        if total_len > size:
            raise MeshFormatError(f"Truncated GLB: header declares {total_len} bytes, got {size}.")
        chunk_len, chunk_type = struct.unpack_from("<II", data, 12)
        if chunk_type != GLB_JSON_CHUNK or 20 + chunk_len > size:
            raise MeshFormatError("Invalid or truncated GLB JSON chunk.")
        try:
            gltf = json.loads(data[20 : 20 + chunk_len].decode("utf-8"))
        except Exception as exc:
            raise MeshFormatError(f"Malformed GLB JSON payload: {exc}") from exc

        accessors = gltf.get("accessors", [])
        tris = 0
        prims = 0
        for mesh in gltf.get("meshes", []):
            for prim in mesh.get("primitives", []):
                prims += 1
                idx = prim.get("indices")
                pos = prim.get("attributes", {}).get("POSITION")
                if idx is not None and idx < len(accessors):
                    tris += accessors[idx].get("count", 0) // 3
                elif pos is not None and pos < len(accessors):
                    tris += accessors[pos].get("count", 0) // 3

        return MeshReport(
            format=f"glb-{version}.0",
            bytes=size,
            triangles=tris,
            primitives=prims,
            materials=len(gltf.get("materials", [])),
            images=len(gltf.get("images", [])),
            webgl_size_pass=size <= max_webgl_bytes,
            webgl_tri_pass=tris <= max_webgl_tris,
        )

    # Binary STL check: 80-byte header + uint32 triangle count + 50 bytes per triangle
    if size >= 84:
        (tri_count,) = struct.unpack_from("<I", data, 80)
        if 84 + tri_count * 50 == size:
            return MeshReport(
                format="binary-stl",
                bytes=size,
                triangles=tri_count,
                primitives=1,
                materials=0,
                images=0,
                webgl_size_pass=size <= max_webgl_bytes,
                webgl_tri_pass=tri_count <= max_webgl_tris,
            )

    raise MeshFormatError("Unsupported or truncated mesh format (expected .glb or binary .stl).")


def inspect_file(
    path: str | Path,
    max_webgl_bytes: int = 2 * 1024 * 1024,
    max_webgl_tris: int = 25000,
) -> MeshReport:
    """Read and inspect a local .glb or binary .stl file."""
    p = Path(path)
    if not p.is_file():
        raise FileNotFoundError(f"Mesh file not found: {p}")
    return inspect_bytes(p.read_bytes(), max_webgl_bytes=max_webgl_bytes, max_webgl_tris=max_webgl_tris)
