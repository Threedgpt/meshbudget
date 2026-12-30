"""meshbudget: Lightweight GLB (glTF 2.0) and binary STL inspector & budget checker."""

from .inspector import (
    MeshReport,
    MeshFormatError,
    inspect_bytes,
    inspect_file,
    estimate_pbr_vram_mb,
)

__version__ = "0.1.0"
__all__ = [
    "MeshReport",
    "MeshFormatError",
    "inspect_bytes",
    "inspect_file",
    "estimate_pbr_vram_mb",
]
