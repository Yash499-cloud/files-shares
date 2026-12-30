# Obsidian GT — asset notes (car 02)

Original fictional track coupe for COASTAL OPEN WORLD. 2+2, black/blue finish, large rear wing,
round blue-ringed headlights.

## Files

| Folder | File | Purpose |
|---|---|---|
| `source/` | `Obsidian_GT.blend` | Editable Blender 4.2.3 LTS source (collections `Car2_LOD0`, `Car2_LOD1`, `Car2_LOD2`, `Stage`) |
| `exports/` | `Obsidian_GT_LOD0.glb` | **Final Godot 4.8 ready model** (27,860 tris, 15 materials) |
| `lod/` | `Obsidian_GT_LOD1.glb`, `Obsidian_GT_LOD2.glb` | Medium (11,146 tris) and low (3,878 tris) LODs |
| `textures/` | `car_02_livery_black_blue.png`, `car_02_cluster_display.png` | Source textures (also embedded in the GLBs) |
| `previews/` | `car_02_front34.png`, `_side`, `_rear`, `_top`, `_wheel`, `_interior` | Cycles LOD0 renders |

## Editing the .blend

- All parts are parented to the root empty `Car02_Obsidian_GT`; wheels to `Wheel_FL/FR/RL/RR`.
- LOD1 and LOD2 collections are hidden from render in the saved file. Enable the collection to edit.
- The body (`C2_Body`) is one mesh with boolean wheel arches + cockpit opening, subsurf level 1 applied.
- The interior is the `INT_C2_*` objects; hide `C2_Glass_Canopy` to view the cabin clearly.
- Round headlight rings and rear lamps are emissive (`Shared_Accent_Blue`, `Shared_Taillight_Red`).
- Material list and texture memory are in `integration/VEHICLE_SPECIFICATIONS.md`.

## Known limitations

- Headlight lenses are emissive cylinders sitting on the nose (rally-style pods), not inset lamps.
- Glass is alpha-blend (0.56) with a dark tint; no refraction.
- Single base-color texture per car plus scalars (no normal/roughness maps).
- LOD1/LOD2 drop the interior and small trim; LOD2 body is ~7% shorter after decimation.
- Not tested in Godot 4.8 (only Blender GLB re-import verified on the build VM).
