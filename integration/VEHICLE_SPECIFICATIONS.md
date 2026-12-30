# Vehicle specifications — VIVO / COASTAL OPEN WORLD

All numbers below are measured from the exported LOD0 GLB files (re-imported into Blender 4.2.3 LTS).
Units: metres. Origin: ground, centre, between axles.

## Car 01 — Vortexa V1 (exotic supercar)

- Identity: original fictional exotic supercar, 2-seater, mid-engine layout, low wedge body.
- Look: gloss red paint, twin yellow racing stripes over the top and yellow side blades,
  dark carbon roof canopy, black aero, silver multi-spoke wheels, yellow calipers.
- External dimensions (W x L x H): **2.05 x 4.83 x 1.10 m**
- Wheelbase: **2.76 m** (front axle +1.38, rear axle -1.38 in Blender Y)
- Wheels: front R 0.335 / W 0.27, rear R 0.355 / W 0.32, 7-spoke rims
- Body style: smooth lofted shell, squarer lower half (flat floor, near-vertical sills),
  curved top surfaces, boolean-cut wheel arches and cockpit opening.
- Exterior parts: front splitter with end fins, side skirts, front LED headlights (emissive slits),
  red emissive taillights + bar, rear carbon panel, rear diffuser with 5 fins, 2 chrome exhausts,
  carbon rear wing with end plates and posts, side mirrors, glass canopy (alpha 0.56).
- Interior: floor, dashboard + pad, emissive instrument display (512x256 texture), steering wheel
  (torus + hub + 3 spokes), 2 bucket seats with yellow insert stripes and headrests, centre console,
  armrest, shifter, door panels + armrests.

### Geometry / LOD

| LOD | Triangles | Mesh objects | Materials | Notes |
|---|---|---|---|---|
| LOD0 | 25,020 | 110 | 14 | full detail + interior + display texture |
| LOD1 | 10,230 | 65 | 10 | interior, mirrors, display, small trim removed; decimate 0.50 |
| LOD2 | 3,838 | 42 | 4 | body, glass, tires, rims only; decimate 0.22 |

### Materials (LOD0, 14)

`C1_Paint_RedYellow` (texture, clearcoat), `C1_Rim_Silver`, `C1_Caliper_Yellow`,
`C1_SeatAccent_Yellow`, `C1_Display` (emissive texture), `Shared_Glass_Tinted` (alpha blend),
`Shared_Carbon_Dark`, `Shared_Tire_Rubber`, `Shared_Brake_Disc`, `Shared_Headlight_LED` (emissive),
`Shared_Taillight_Red` (emissive), `Shared_Metal_Chrome`, `Shared_Interior_Dark`, `Shared_Seat_Leather`

### Textures

| File | Resolution | Format | Used by | GPU memory (RGBA + mipmaps) |
|---|---|---|---|---|
| `car_01_livery_red_yellow.png` | 1024x1024 | PNG RGB | `C1_Paint_RedYellow` | ~5.3 MB |
| `car_01_cluster_display.png` | 512x256 | PNG RGB | `C1_Display` | ~0.7 MB |

Texture memory: LOD0 ~6.0 MB, LOD1/LOD2 ~5.3 MB (display texture is dropped in LOD1/LOD2).

### GLB sizes

LOD0 1.56 MB · LOD1 1.18 MB · LOD2 1.02 MB

## Car 02 — Obsidian GT (track coupe)

- Identity: original fictional track-focused coupe, 2+2, front-engine style long bonnet, tall rear wing.
- Look: gloss black paint with subtle carbon twill pattern, electric blue twin stripes and side lines,
  round headlights with blue accent, blue calipers, gunmetal 10-spoke rims.
- External dimensions (W x L x H): **2.10 x 4.80 x 1.26 m**
- Wheelbase: **2.68 m** (front axle +1.34, rear axle -1.34 in Blender Y)
- Wheels: R 0.36 all, front W 0.30, rear W 0.34, 10-spoke rims
- Body style: wider, boxier cross-section than car 01 (squareness 3.6), taller greenhouse,
  wider rear haunches, higher beltline.
- Exterior parts: front splitter + fins, big front grille panel, side intakes, hood vents,
  side skirts, **4 round headlights with blue rings** (emissive), **4 round red taillights**,
  rear black panel, rear diffuser with 5 fins, 2 chrome exhausts, **large rear wing with end plates
  and twin posts**, carbon mirrors, tinted glass canopy.
- Interior: floor, dashboard + pad, emissive display (512x256), steering wheel, 2 bucket seats with
  blue insert stripes, rear bench + backrest (2+2), centre console, armrest, shifter, door panels.

### Geometry / LOD

| LOD | Triangles | Mesh objects | Materials | Notes |
|---|---|---|---|---|
| LOD0 | 27,860 | 142 | 15 | full detail + interior + display texture |
| LOD1 | 11,146 | 85 | 11 | interior, mirrors, display, small trim removed; decimate 0.50 |
| LOD2 | 3,878 | 54 | 4 | body, glass, tires, rims only; decimate 0.22 |

### Materials (LOD0, 15)

`C2_Paint_BlackBlue` (texture, clearcoat), `C2_Rim_Gunmetal`, `C2_Caliper_Blue`,
`C2_SeatAccent_Blue`, `C2_Display` (emissive texture), `Shared_Accent_Blue` (emissive rings),
`Shared_Glass_Tinted` (alpha blend), `Shared_Carbon_Dark`, `Shared_Tire_Rubber`, `Shared_Brake_Disc`,
`Shared_Headlight_LED`, `Shared_Taillight_Red`, `Shared_Metal_Chrome`, `Shared_Interior_Dark`,
`Shared_Seat_Leather`

### Textures

| File | Resolution | Format | Used by | GPU memory (RGBA + mipmaps) |
|---|---|---|---|---|
| `car_02_livery_black_blue.png` | 1024x1024 | PNG RGB | `C2_Paint_BlackBlue` | ~5.3 MB |
| `car_02_cluster_display.png` | 512x256 | PNG RGB | `C2_Display` | ~0.7 MB |

Texture memory: LOD0 ~6.0 MB, LOD1/LOD2 ~5.3 MB.

### GLB sizes

LOD0 0.79 MB · LOD1 0.35 MB · LOD2 0.16 MB

## Shared wheel construction (both cars)

Each wheel is an empty (`Wheel_FL`, `Wheel_FR`, `Wheel_RL`, `Wheel_RR`) at the wheel centre with
child meshes:

- Tire: lathed profile (real sidewall bulge + tread band, hole for the rim), 30 segments
- Rim barrel (open tube), rim lip (lathed ring), spokes (beveled boxes), hub
- Brake disc (cylinder, radius 0.52 R), caliper (beveled box, 0.44 R from centre)

## Environment used for production

- Google Colab session `vivo-build`, GPU **NVIDIA Tesla T4 (15 GB, verified via nvidia-smi)**, 2 vCPU, 12 GB RAM
- Blender **4.2.3 LTS** (headless, Cycles GPU/CUDA)
- Rendering: 1280x720 (side 1440x720, top 720x1280, combined 1600x900), 48–56 samples, OIDN denoise, AgX
