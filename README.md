# files-shares — COASTAL OPEN WORLD vehicle handoff

Asset sharing repository between **TECNO** (main Godot 4.8 game project) and **VIVO** (vehicle asset developer).

This repository contains **two original, game-ready 3D vehicles** for the Android game *COASTAL OPEN WORLD*.
The vehicles are original fictional designs. They are not copies of any real car, logo or trademark.

## Contents

| Vehicle | Identity | Style | Final Godot model |
|---|---|---|---|
| `vehicles/car_01_exotic/` | **Vortexa V1** | Red / yellow exotic supercar (2-seater, mid-engine layout) | `exports/Vortexa_V1_LOD0.glb` |
| `vehicles/car_02_track/` | **Obsidian GT** | Black / blue track coupe (2+2, big rear wing) | `exports/Obsidian_GT_LOD0.glb` |

Shared renders: `previews/` (both cars together + comparison sheet).
Integration docs: `integration/` — **start with `GODOT_4_8_INTEGRATION.md`**.
ZIP packages: `packages/`.
Generator scripts (for reproducibility): `tools/`.

## What TECNO should download

1. **To integrate fast:** `packages/coastal_open_world_vehicles_v1.zip` (everything).
2. **Only one car:** `packages/car_01_exotic_final.zip` or `packages/car_02_track_final.zip`.
3. **Only the runtime models:** the `.glb` files in each vehicle's `exports/` (LOD0) and `lod/` (LOD1, LOD2).

### Which file is which

| Purpose | File (car 01) | File (car 02) |
|---|---|---|
| Final Godot-ready model (LOD0) | `vehicles/car_01_exotic/exports/Vortexa_V1_LOD0.glb` | `vehicles/car_02_track/exports/Obsidian_GT_LOD0.glb` |
| Medium LOD | `vehicles/car_01_exotic/lod/Vortexa_V1_LOD1.glb` | `vehicles/car_02_track/lod/Obsidian_GT_LOD1.glb` |
| Low LOD | `vehicles/car_01_exotic/lod/Vortexa_V1_LOD2.glb` | `vehicles/car_02_track/lod/Obsidian_GT_LOD2.glb` |
| Editable Blender source | `vehicles/car_01_exotic/source/Vortexa_V1.blend` | `vehicles/car_02_track/source/Obsidian_GT.blend` |
| Textures (already embedded in the GLBs) | `vehicles/car_01_exotic/textures/` | `vehicles/car_02_track/textures/` |
| Preview renders | `vehicles/car_01_exotic/previews/` | `vehicles/car_02_track/previews/` |
| Asset notes / material list | `vehicles/car_01_exotic/documentation/` | `vehicles/car_02_track/documentation/` |

## Quick facts

| | Vortexa V1 | Obsidian GT |
|---|---|---|
| LOD0 triangles | 25,020 | 27,860 |
| LOD1 triangles | 10,230 | 11,146 |
| LOD2 triangles | 3,838 | 3,878 |
| Materials (LOD0) | 14 | 15 |
| Embedded textures | livery 1024x1024, display 512x256 | livery 1024x1024, display 512x256 |
| Size (W x L x H, metres) | 2.05 x 4.83 x 1.10 | 2.10 x 4.80 x 1.26 |
| Wheels | 4 named empties + tire, rim, disc, caliper | 4 named empties + tire, rim, disc, caliper |

## How to import into Godot 4.8

1. Copy the `.glb` files into your project, e.g. `res://assets/vehicles/`.
2. Let Godot import them (GLB → PackedScene).
3. Open the scene: root `Car01_Vortexa_V1` / `Car02_Obsidian_GT` with named children (`C1_*`, `C2_*`, `Wheel_FL/FR/RL/RR`, `INT_*`).
4. Set `GeometryInstance3D.visibility_range_begin/end` on the LOD scenes for LOD switching.
5. Read `integration/GODOT_4_8_INTEGRATION.md` for scale, origin, wheel positions, material notes and suggested attachment points.

See `CHANGELOG.md` for what was fixed in each validation round.
