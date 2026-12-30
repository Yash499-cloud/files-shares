# CHANGELOG

## v1.0.0 — 2026-12-30 — VIVO

First complete delivery of the two COASTAL OPEN WORLD vehicle assets.

### Environment

- Google Colab session `vivo-build` created on a verified **Tesla T4** GPU (CUDA, 15 GB).
- **Blender 4.2.3 LTS** installed on the Colab VM; Cycles rendered on the T4 through CUDA.
- Assets transferred to GitHub through this repository (no local VM is needed by TECNO).

### Added

- Car 01 "Vortexa V1": original red/yellow exotic supercar, 3 LODs, full exterior, interior,
  livery + cluster textures, `.blend` source, 6 preview renders.
- Car 02 "Obsidian GT": original black/blue track coupe, 3 LODs, full exterior, 2+2 interior,
  livery + cluster textures, `.blend` source, 6 preview renders.
- Shared renders: both cars together, top view, annotated comparison sheet.
- Integration documents, specifications, manifest, ZIP packages.

### Validation rounds (visual QA fixes)

- R1: Found and fixed wheel parts double-offset by the wheel empty (wheels were floating).
  Found Cycles had silently fallen back to CPU after factory reset (GPU not enabled again);
  fixed so all final renders ran on the Tesla T4.
- R2: Camera framing fixed (side/rear/combined were cropped). Removed floating roof slab.
  Re-shaped car 01 nose (lower wedge), headlights, splitter, mirrors, taillights.
  Reworked lower body cross-section (squarer lower half = flat floor, vertical sills).
- R3: Cut a real cockpit opening in both bodies (boolean, with dark tub material) so the interior
  is visible through the canopy; lowered seats/headrests inside the canopy; moved door panels and
  mirrors onto the body; fixed car 02 blue headlight accent rings (were rotated around world origin);
  resized car 02 grille, hood vents, seats, rear wing.
- Open item: car 01 headlights are a simple slim emissive bar, not a multi-element LED unit.
  Reference photographs were not present in the working chat; both cars follow the written design
  brief (mentioned in the handoff report).

### Verified

- All 6 GLBs re-imported into Blender 4.2.3 (see `glb_validation.txt`): triangle counts match,
  materials and embedded textures present, dimensions match, 4 wheel empties present per model.
- ZIP archives tested with `zipfile.ZipFile.testzip()` (no errors).
- Not verified: import inside Godot 4.8 itself (no Godot runtime on the build VM).
  Only glTF export compatibility + Blender re-import were tested.
