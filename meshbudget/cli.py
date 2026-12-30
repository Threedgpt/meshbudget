"""CLI entry point for meshbudget."""

from __future__ import annotations

import argparse
import json
import sys

from .inspector import inspect_file, MeshFormatError


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="meshbudget",
        description="Inspect binary GLB (glTF 2.0) and binary STL headers and verify WebGL/game budgets.",
    )
    parser.add_argument("path", help="Path to a .glb or binary .stl file")
    parser.add_argument("--max-mb", type=float, default=2.0, help="Max WebGL payload in MB (default: 2.0)")
    parser.add_argument("--max-tris", type=int, default=25000, help="Max triangle budget (default: 25000)")
    parser.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    args = parser.parse_args(argv)

    try:
        report = inspect_file(
            args.path,
            max_webgl_bytes=int(args.max_mb * 1024 * 1024),
            max_webgl_tris=args.max_tris,
        )
    except (FileNotFoundError, MeshFormatError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print(
            f"Format: {report.format} | Size: {report.bytes / 1024:.1f} KB | "
            f"Triangles: {report.triangles:,} | Primitives: {report.primitives} | "
            f"Materials: {report.materials} | Images: {report.images} | "
            f"WebGL Size Pass: {report.webgl_size_pass} | WebGL Tri Pass: {report.webgl_tri_pass}"
        )
    return 0 if (report.webgl_size_pass and report.webgl_tri_pass) else 1


if __name__ == "__main__":
    raise SystemExit(main())
