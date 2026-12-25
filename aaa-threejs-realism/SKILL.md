---
name: aaa-threejs-realism
description: >
  Unified 12-module AAA rendering, shader, and PBR realism specification for Three.js/WebGL and
  paired Blender 4.5 asset pipelines. Trigger whenever creating, auditing, upgrading, or debugging
  procedural noise (Perlin, Simplex, fBm, Worley, Voronoi, domain warping), tangent/object/triplanar
  normal mapping, RNM/UDN normal blending, roughness maps and microfacet BRDFs, ambient occlusion
  (baked AO, SSAO, HBAO, GTAO), soft directional shadows (PCF/PCSS, bias, frustums), subsurface
  scattering (SSS/transmission), planar reflections (Reflector, mirrored cameras, oblique clip),
  water caustics, Schlick Fresnel rim lighting, volumetric fog and Henyey-Greenstein light shafts,
  HDR emissive bloom, or ACES filmic tone mapping and linear color management — even if the user
  only asks to make a 3D model, material, shader, or scene look "more realistic" or "less plastic."
metadata:
  author: yash
  version: "1.0"
  scope: "threejs, webgl, pbr, shaders, blender, rendering, lighting, post-processing"
---

# AAA Three.js Realism (12-Module Pipeline Skill)

Use this skill to turn uniform, plastic-looking 3D assets and flat WebGL renders into physically
grounded, AAA-grade real-time visuals while keeping strict geometry budgets and clean color
management. It unifies all 12 technical rendering specifications under `references/` so you only
load the deep guide(s) you actually need for the task at hand.

## Core Principles (Why They Matter)

1. **Geometry first, shading second.** Procedural noise, normal maps, and ambient occlusion never
   replace real silhouettes, panel thickness, mechanical joints, or recessed openings. Shading
   enhances micro-detail and contact response; missing large geometry reads as fake immediately
   under grazing light.
2. **One linear-light workflow end to end.** All lighting, blending, bloom, and fog math must run
   in linear space. Color textures (`albedo`, `emissive`) decode from sRGB; numerical data maps
   (`normal`, `roughness`, `metallic`, `ao`, `orm`, `thickness`) stay strictly non-color
   (`THREE.NoColorSpace` / Blender `Non-Color`). Double gamma or double tone mapping crushes
   contrast and washes out painted metal.
3. **Independent PBR channels.** Never feed the exact same noise field into albedo, roughness, and
   normal maps. Real materials separate coating pigment variation, microfacet finish wear, and
   surface relief across different scales and seeds.
4. **Never stack overlapping passes blindly.** Double-darkening baked glTF AO with full-strength
   GTAO/SSAO creates black seams; adding raw RGB normal maps breaks vector normalization; running
   renderer tone mapping plus a tone-mapping post-pass clips highlights twice.
5. **Physical honesty over blanket effects.** Enable subsurface scattering only on genuinely
   translucent materials (never opaque painted metal or concrete), water caustics only on wet or
   hydroponic scenes, and volumetric fog only where a participating medium exists.

## Module Routing Table (Progressive Disclosure)

Load only the reference file(s) matching the work you are doing:

| # | Module | Read when working on… | Reference |
| - | ------ | --------------------- | --------- |
| 01 | Procedural Noise | Multi-scale Perlin/Simplex/fBm/Worley/Voronoi/domain-warp surface variation, coordinate spaces, material noise profiles | [01-procedural-noise.md](./references/01-procedural-noise.md) |
| 02 | Normal Mapping | Tangent/object/triplanar normals, derivative tangent fallback, handedness/mirrored UVs, RNM/UDN normal blending | [02-normal-mapping.md](./references/02-normal-mapping.md) |
| 03 | Roughness Map | Microfacet reflection breakup, multi-layer finish profiles, non-color enforcement, painted vs bare metal vs rubber/glass | [03-roughness-map.md](./references/03-roughness-map.md) |
| 04 | Ambient Occlusion | Baked cavity AO, SSAO/HBAO/GTAO selection, indirect-only anchoring, double-darkening guard, bilateral denoising | [04-ambient-occlusion.md](./references/04-ambient-occlusion.md) |
| 05 | Soft Directional Shadows | Tight orthographic shadow bounds, PCF/PCFSoft/Poisson/PCSS-style filtering, bias/normalBias tuning, thin geometry stability | [05-soft-directional-shadows.md](./references/05-soft-directional-shadows.md) |
| 06 | Subsurface Scattering | Translucent materials only (wax, frosted plastic/diffusers, thin organic, marble, ice, resin), thickness workflows | [06-subsurface-scattering.md](./references/06-subsurface-scattering.md) |
| 07 | Planar Reflection | Mirrored camera math, `Reflector` render targets, oblique clip planes, multiple surface priority, recursion guards | [07-planar-reflection.md](./references/07-planar-reflection.md) |
| 08 | Water Caustics | Animated Voronoi/wave/domain-warp refracted-light approximations, underwater projection, depth attenuation | [08-water-caustics.md](./references/08-water-caustics.md) |
| 09 | Fresnel Rim Light | Schlick Fresnel (`F = F0 + (1 - F0)(1 - cosθ)^5`), material-specific `F0`, separate optional art-directed rim | [09-fresnel-rim-light.md](./references/09-fresnel-rim-light.md) |
| 10 | Volumetric Fog | View-ray/height/depth density fields, Henyey-Greenstein scattering, occluded light shafts, environment profiles | [10-volumetric-fog.md](./references/10-volumetric-fog.md) |
| 11 | Emissive Bloom | Linear HDR bright-source extraction, multi-scale bloom weighting, emissive profiles, zero white-washout | [11-emissive-bloom.md](./references/11-emissive-bloom.md) |
| 12 | ACES Filmic Tone Mapping | Full color-pipeline audit, linear textures, single tone-mapping pass, calibrated exposure, white/shadow preservation | [12-aces-filmic-tone-mapping.md](./references/12-aces-filmic-tone-mapping.md) |

## Lunar / Aerospace Applicability Matrix

Not every effect belongs on every scene. Apply each module according to the physical environment:

| Module | Dry Lunar Exterior (vacuum) | Pressurized Bay / Interior | Hydroponic / Wet Interior |
| ------ | --------------------------- | -------------------------- | ------------------------- |
| 01 Procedural Noise | **Always ON** (ceramic, brushed metal, regolith, rubber) | **Always ON** | **Always ON** |
| 02 Normal Mapping | **Always ON** (RNM blend, mip-aware anisotropy) | **Always ON** | **Always ON** |
| 03 Roughness Map | **Always ON** (strict non-color, layered wear) | **Always ON** | **Always ON** (wet smooth patches) |
| 04 Ambient Occlusion | **Single AO** (baked cavity OR GTAO guard) | **Single AO** | **Single AO** |
| 05 Soft Directional Shadows | **ON** (crisp tight sun angle + contact bias) | **ON** (softer bay lights) | **ON** |
| 06 Subsurface Scattering | **Selective** (LED diffusers/frosted glass only) | **Selective** (diffusers/plastics) | **Selective** (leaves, ice, diffusers) |
| 07 Planar Reflection | **Off** (unless visor/flat mirror deck) | **Opt-in** (polished floor/glass) | **Opt-in** (water surface) |
| 08 Water Caustics | **Off** | **Off** | **Opt-in** (procedural approx) |
| 09 Fresnel Rim Light | **Physical Schlick ON** (no neon rim) | **Physical Schlick ON** | **Physical Schlick ON** |
| 10 Volumetric Fog | **Off** (hard vacuum; dust-storm override only) | **Opt-in** (subtle mist/dust) | **Opt-in** (humid haze) |
| 11 Emissive Bloom | **ON** (tight threshold > 1.0, LEDs only) | **ON** | **ON** |
| 12 ACES Filmic Tone Mapping | **Always ON** (single pass, exposure ~1.0) | **Always ON** | **Always ON** |

## Shared Blender ↔ Three.js Contract

When generating or upgrading assets in Blender 4.5 for Three.js consumption:

- **Color Spaces**:
  - `albedo` / `baseColor` / `emissive`: Blender `sRGB` → Three.js `THREE.SRGBColorSpace`
  - `normal`: Blender `Non-Color` (OpenGL +Y up, unit length) → Three.js `THREE.NoColorSpace`
  - `orm` (`R=AO, G=Roughness, B=Metallic`): Blender `Non-Color` → Three.js `THREE.NoColorSpace`
  - HDR environments (`.hdr`): Blender `Linear Rec.709` → Three.js `PMREMGenerator` linear env map
- **Material & Albedo Bounds**: Avoid pure `0.0` black or `1.0` white; keep painted hulls around
  `#D8D5CE` / `#9E9B93`, crevice grime `#2B2927`, warm interior fill `#FF9E44` (clamped `[0.04, 0.92]`).
- **Roughness Bands**: Painted metal `0.35–0.75`, bare/worn metal `0.15–0.35`, glass `0.05–0.12`,
  rubber/dirt `0.65–0.90`.
- **AO Coordination**: When Blender bakes short-radius crevice AO (`0.2–0.4m`) into `orm.R`, tag the
  exported node/material metadata (`mb_ao_baked: true`) so Three.js scales down screen-space
  GTAO/SSAO instead of double-darkening seams.
- **Stage 1–5 Geometry Compatibility**: Keep hero buildings `< 25,000` tris LOD0, single-segment
  chamfers + `WeightedNormal(keep_sharp=True)`, `2°` coplanar dissolve, `> 45°` sharp/UV seams
  (`margin=0.015–0.02` at 2K), real mesh instancing, and Draco compression.

## Standard Execution Workflow

1. **Audit first**: Inspect existing renderer version, `toneMapping`, `outputColorSpace`, texture
   color spaces, UV/tangent attributes, shared materials, existing AO/bloom/reflection passes, and
   scene lighting before changing code.
2. **Load only needed modules**: Open the relevant `references/NN-*.md` files from the table above.
3. **Implement cleanly and modularly**: Reuse shaders, render targets, and material profiles; expose
   runtime uniforms/config rather than recompiling shaders every frame; guard optional modules behind
   explicit flags and provide `dispose()` cleanup for every allocated GPU resource.
4. **Verify mathematically & visually**:
   - Check zero double tone mapping and zero double gamma conversion.
   - Check zero raw RGB normal addition (use RNM/UDN blending) and normalized output normals.
   - Check channel independence (albedo, roughness, and normal do not reuse one identical noise map).
   - Inspect bright painted metal (panel seams/scratches preserved), dark frames (structure visible),
     grazing Fresnel reflections, thin-geometry shadows (ladders/railings), and emissive halos.
   - Run automated tests / glTF PBR verification (`verify-3d --require-pbr`) and report exact metrics.

## Paired Project File Map (Reference Layout)

When integrating this pipeline into a Three.js + Blender asset project, organize runtime and build scripts using this layout:

- Runtime Three.js module: `exports/threejs_realism_pipeline.ts`
- Seamless PBR texture generator: `scripts/pbr_texture_gen.py`
- Blender material palette & instanced hard-surface helpers: `scripts/lunar_materials.py`
- Cycles localized AO/dust/edge-wear baker: `scripts/bake_localized_wear.py`
- Post-processor, AgX/Bloom renderer & Stage 5 validator: `scripts/blender_postprocess.py`
- HDR environment generator: `scripts/generate_hdri.py`
- Pure-Python GLB/PBR gate & manifest builder: `lunar_assets/glb_verifier.py`
