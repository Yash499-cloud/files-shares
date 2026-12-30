# Vortexa V1 — asset notes (car 01)

Original fictional exotic supercar for COASTAL OPEN WORLD. 2-seater, low wedge body, red/yellow livery.

## Files

| Folder | File | Purpose |
|---|---|---|
| `source/` | `Vortexa_V1.blend` | Editable Blender 4.2.3 LTS source (collections `Car1_LOD0`, `Car1_LOD1`, `Car1_LOD2`, `Stage`) |
| `exports/` | `Vortexa_V1_LOD0.glb` | **Final Godot 4.8 ready model** (25,020 tris, 14 materials) |
| `lod/` | `Vortexa_V1_LOD1.glb`, `Vortexa_V1_LOD2.glb` | Medium (10,230 tris) and low (3,838 tris) LODs |
| `textures/` | `car_01_livery_red_yellow.png`, `car_01_cluster_display.png` | Source textures (also embedded in the GLBs) |
| `previews/` | `car_01_front34.png`, `_side`, `_rear`, `_top`, `_wheel`, `_interior` | Cycles LOD0 renders |

## Editing the .blend

- All parts are parented to the root empty `Car01_Vortexa_V1`; wheels to `Wheel_FL/FR/RL/RR`.
- LOD1 and LOD2 collections are hidden from render in the saved file. Enable the collection to edit.
- The body (`C1_Body`) is one mesh with boolean wheel arches + cockpit opening, subsurf level 1 applied.
- The interior is the `INT_C1_*` objects; hide `C1_Glass_Canopy` to view the cabin clearly.
- Material list and texture memory are in `integration/VEHICLE_SPECIFICATIONS.md`.

## Known limitations

- Glass is alpha-blend (0.56) with a dark tint; no refraction.
- Single base-color texture per car plus scalars (no normal/roughness maps).
- LOD1/LOD2 drop the interior and most small trim; LOD2 body is ~4% shorter after decimation.
- Not tested in Godot 4.8 (only Blender GLB re-import verified on the build VM).
