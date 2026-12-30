# Godot 4.8 integration guide — VIVO vehicles

Prepared by VIVO for TECNO. Read together with `VEHICLE_SPECIFICATIONS.md` and `ASSET_MANIFEST.md`.

## 1. Coordinate system, scale and origin

- **Units:** metres (1 Blender unit = 1 m). GLB export uses the standard glTF **+Y up** conversion.
- **Forward axis:** both cars face **-Z in Godot** (front of the car is Blender +Y, which becomes glTF/Godot -Z).
  Right side of the car = **+X**. Up = **+Y**.
- **Origin:** ground level, centre of the car, midway between the axles `(0, 0, 0)`.
  Tire contact patch is at Y = 0. The car sits exactly on the ground plane; no vertical offset is needed.
- **Scale:** 1.0. Do not rescale. If you need a smaller collision shape, use a separate collider.

## 2. Files to import

| Scene | Godot-ready file | Triangles |
|---|---|---|
| Vortexa V1 (LOD0) | `vehicles/car_01_exotic/exports/Vortexa_V1_LOD0.glb` | 25,020 |
| Vortexa V1 (LOD1) | `vehicles/car_01_exotic/lod/Vortexa_V1_LOD1.glb` | 10,230 |
| Vortexa V1 (LOD2) | `vehicles/car_01_exotic/lod/Vortexa_V1_LOD2.glb` | 3,838 |
| Obsidian GT (LOD0) | `vehicles/car_02_track/exports/Obsidian_GT_LOD0.glb` | 27,860 |
| Obsidian GT (LOD1) | `vehicles/car_02_track/lod/Obsidian_GT_LOD1.glb` | 11,146 |
| Obsidian GT (LOD2) | `vehicles/car_02_track/lod/Obsidian_GT_LOD2.glb` | 3,878 |

Copy the files to e.g. `res://assets/vehicles/`. Godot imports each GLB as a `PackedScene`.
All textures are **embedded** in the GLB (no external texture paths, nothing to fix up).

## 3. Scene hierarchy (inside each GLB)

```
Car01_Vortexa_V1                (root empty, node type Node3D)
├── C1_Body                     body shell (paint texture, wheel arches + cockpit cut)
├── C1_Glass_Canopy             tinted canopy (alpha-blend glass)
├── C1_Splitter, C1_SpoilerBlade, C1_SideSkirt ...   aero / exterior parts
├── INT_C1_*                    interior (dashboard, steering wheel, seats, console, ...)
├── Wheel_FL / Wheel_FR / Wheel_RL / Wheel_RR   (empty at the wheel centre)
│   ├── *_Tire, *_RimBarrel, *_RimLip, *_Spoke*, *_Hub, *_BrakeDisc, *_Caliper
```

Car 02 uses the same pattern with the `C2_` prefix and root `Car02_Obsidian_GT`.

## 4. Suggested LOD usage

| LOD | Triangles | Suggested switch distance | Notes |
|---|---|---|---|
| LOD0 | 25k / 28k | 0 – 25 m | Full detail: interior, lights, calipers, mirrors, vents |
| LOD1 | 10k / 11k | 25 – 70 m | Interior, lights, mirrors removed; body, glass, wheels kept |
| LOD2 | ~3.8k | > 70 m | Body silhouette, glass, tires, rims only |

Example: add each LOD as a child `MeshInstance3D` / scene and set
`visibility_range_begin`, `visibility_range_end` on `GeometryInstance3D`, or use your chunk
streaming system to choose the scene at spawn. The origin, scale and orientation of every LOD match.

## 5. Materials in Godot

- The material names are stable and prefixed: `C1_*`, `C2_*`, `Shared_*` (see the asset notes in each
  vehicle's `documentation/` folder).
- **Paint** uses a 1024x1024 livery texture as Base Color. Clearcoat (KHR_materials_clearcoat) may be
  ignored by the Godot StandardMaterial3D; if you want extra gloss, raise `Metallic`/lower `Roughness`
  in a duplicated material.
- **Glass** (`Shared_Glass_Tinted`) is exported as **alpha blend** (alpha 0.56, dark blue tint).
  In Godot it imports as a transparent material. For Android keep the default alpha blend; do not add
  refraction/screen texture.
- **Emissive parts** (`Shared_Headlight_LED`, `Shared_Taillight_Red`, `Shared_Accent_Blue`,
  `C1_Display`, `C2_Display`) use emission. If the glow is too strong on mobile, lower
  `Emission Energy` in the imported material.
- Glass is the only transparent material (1 per car). All other materials are opaque.

## 6. Wheel positions (attachment / physics points)

Positions are in the car root's local space (Godot axes: X right, Y up, Z forward = -Z is front).
Because the car faces -Z, the **front axle is at negative Z**.

### Vortexa V1 (car 01)

| Wheel | Position (x, y, z) | Radius | Width | Steering |
|---|---|---|---|---|
| Wheel_FL | (-0.855, 0.335, -1.38) | 0.335 | 0.27 | front (steer) |
| Wheel_FR | ( 0.855, 0.335, -1.38) | 0.335 | 0.27 | front (steer) |
| Wheel_RL | (-0.865, 0.355,  1.38) | 0.355 | 0.32 | rear (drive) |
| Wheel_RR | ( 0.865, 0.355,  1.38) | 0.355 | 0.32 | rear (drive) |

Wheelbase 2.76 m. Track front 1.71 m, rear 1.73 m.

### Obsidian GT (car 02)

| Wheel | Position (x, y, z) | Radius | Width | Steering |
|---|---|---|---|---|
| Wheel_FL | (-0.87, 0.36, -1.34) | 0.36 | 0.30 | front (steer) |
| Wheel_FR | ( 0.87, 0.36, -1.34) | 0.36 | 0.30 | front (steer) |
| Wheel_RL | (-0.88, 0.36,  1.34) | 0.36 | 0.34 | rear (drive) |
| Wheel_RR | ( 0.88, 0.36,  1.34) | 0.36 | 0.34 | rear (drive) |

Wheelbase 2.68 m. Track front 1.74 m, rear 1.76 m.

**Spin:** rotate the wheel node around its **local X axis**.
**Steer:** rotate the `Wheel_FL` / `Wheel_FR` node around the **car's up axis (Y)**,
for example `-25°` to `+25°`. The rim, spokes, tire and caliper are children of the wheel empty.

The caliper is a child of the wheel node, so it will spin with the wheel. If you want a static
caliper, reparent `*_Caliper` to the car root; the caliper is located at radius 0.44 * R from the
wheel centre at angle ~1.05 rad (right wheels) / -0.35 rad (left wheels).

## 7. Suggested attachment points (local space, Godot axes)

| Point | Vortexa V1 | Obsidian GT |
|---|---|---|
| Headlights (front, low beam origin) | (±0.52, 0.56, -2.04) | (±0.50, 0.60, -2.13) and (±0.70, 0.74, -2.00) |
| Taillights (rear) | (±0.40, 0.68, 2.28) | (±0.46, 0.78, 2.20) and (±0.65, 0.77, 2.20) |
| Exhaust tips | (±0.31, 0.43, 2.44) | (±0.25, 0.37, 2.38) |
| Roof (camera / light anchor) | (0, 1.10, 0.15) | (0, 1.22, 0.20) |
| Bounding size (W, L, H) | 2.05 x 4.83 x 1.10 | 2.10 x 4.80 x 1.26 |

No collision shapes, physics, lights or engine scripts are included (not requested).
Use a simple `BoxShape3D` sized from the bounding size above, or build a convex hull from the body.

## 8. Android notes

- LOD0 + textures: about 6 MB uncompressed texture memory per car; LOD1/LOD2 about 5.3 MB.
- Triangle counts are already mobile-friendly; use LOD1 from 25 m and LOD2 from 70 m to cut draw cost.
- Only one transparent material per car (glass). Keep MSAA off for the glass to stay cheap.
- No normal maps, no depth maps, no PBR map sets — base color texture + PBR scalars only.
