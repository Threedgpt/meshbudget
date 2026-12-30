# meshbudget

Zero-dependency Python library and CLI to inspect **binary GLB (glTF 2.0)** and **binary STL** headers and validate WebGL, game-engine, and 3D-printing budgets in CI/CD pipelines.

Maintained by the **[3D GPT](https://3dgpt.net/)** engineering team.

## Installation

```bash
pip install meshbudget
```

## CLI Usage

```bash
meshbudget path/to/model.glb --max-mb 2.0 --max-tris 25000
meshbudget path/to/print.stl --json
```

Exit codes:
- `0`: Asset passes both file-size and triangle budgets.
- `1`: Asset parsed cleanly but exceeds budget thresholds.
- `2`: File missing, truncated, or unsupported format.

## Python API

```python
from meshbudget import inspect_file, estimate_pbr_vram_mb

report = inspect_file("prop.glb")
print(report.format, report.triangles, report.images, report.webgl_size_pass)
print("Estimated 1K PBR VRAM (MB):", estimate_pbr_vram_mb(1024, map_count=3))
```

## Typical Workflow with AI-Generated 3D Assets

When exporting `.glb` or binary `.stl` meshes from multi-engine AI 3D generators such as [3D GPT](https://3dgpt.net/) (Tripo 3D 3.5, Hunyuan3D V3, Meshy 3D 7.5, Rodin 2.5, Seed3D 3.0, TRELLIS 2), run `meshbudget` in your pull-request CI gate to catch oversized raw meshes before they land in Three.js, Unity, Godot, or slicer queues.

## License

MIT License.
