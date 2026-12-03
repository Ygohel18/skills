---
name: threejs-3d-game-builder
description: >
  Architect and build browser-based true 3D web games using Three.js. Enforces strict 3D-only
  rendering (perspective or isometric 3D cameras, 3D spatial physics, depth lighting; 2D restricted
  strictly to HUD/UI overlays), fixed-timestep game loops, procedural + GLTF/DRACO asset pipelines,
  InstancedMesh optimization, and 4 distinct 3D art styles: Voxel (chunked instancing, greedy meshing),
  Low-Poly (flat shading, vertex colors), Standard Stylized 3D (PBR MeshStandardMaterial, procedural
  textures), and High-Poly / Detailed 3D (GLTF/GLB, skeletal AnimationMixer, IBL). Trigger whenever
  asked to build a 3D browser game, Three.js game, WebGL game, voxel game, low-poly 3D game,
  first-person/third-person/isometric 3D web game, or 3D physics gameplay in the browser.
metadata:
  author: yash
  version: "1.0"
  scope: "threejs, 3d-games, webgl, voxel, low-poly, pbr, gltf, instanced-mesh, 3d-physics, web-audio"
---

# Three.js 3D Game Builder

An architectural and engineering protocol for building playable, responsive, memory-safe **true 3D** browser games in **Three.js**.

---

## 1. Strictly 3D Only (Non-Negotiable Rule)

> [!CAUTION]
> **No 2D Games or Faux-3D Hacks:**
> Every game world, character, prop, projectile, and environment **must** exist in true 3D space (`THREE.Scene`) with real 3D geometry, 3D spatial collisions, depth lighting, and a 3D camera (`PerspectiveCamera` or angled/isometric `OrthographicCamera`).
> - 🚫 **Never** generate 2D `<canvas>` 2D-context games.
> - 🚫 **Never** use 2D sprite sheets or flat billboard quads for characters, enemies, or props.
> - 🚫 **Never** build 2.5D raycasting/mode-7 illusions.
> - ✅ **2D is restricted exclusively to the HTML/CSS HUD overlay** (health bars, crosshairs, score, touch joysticks, pause/start menus).

---

## 2. Architecture Overview

```mermaid
flowchart TD
    A["rAF Render Loop\n(dt clamped <= 0.05s)"] --> B["Fixed-Timestep Accumulator\n(FIXED_DT = 1/60s)"]
    B --> C["3D Input Manager\n(WASD/PointerLock + Touch Joystick)"]
    C --> D["3D Spatial Physics\n(AABB / Sphere / Raycast / Rapier / Cannon)"]
    D --> E["3D Art & Asset Layer\n(Procedural Builders / InstancedMesh / GLTF)"]
    E --> F["Lighting, Juice & Audio\n(Hemi+Dir Shadows, 3D Particles, Web Audio SFX)"]
    F --> G["WebGLRenderer + DOM HUD\n(ACESFilmic, PCFSoftShadowMap, Disposal on Reset)"]
```

---

## 3. Supported 3D Art Styles

Select the style that fits the game's aesthetic and performance budget, and follow its exact pipeline in [`references/art-styles-and-assets.md`](references/art-styles-and-assets.md):

| Style | Geometry & Shading | Material & Texture Pipeline | Best For |
|---|---|---|---|
| **Voxel** | Chunked 3D grids, `InstancedMesh` per block type, or **greedy meshing** for large worlds; raycast face-normal placement/destruction. | Crisp nearest-neighbor (`THREE.NearestFilter`) procedural `CanvasTexture` or vertex-colored `MeshLambertMaterial` / `MeshStandardMaterial`. | Sandbox builders, destructible arenas, dungeon crawlers. |
| **Low-Poly** | Faceted primitives (`BoxGeometry`, `ConeGeometry`, `IcosahedronGeometry`, extruded/lathe silhouettes) with `flatShading: true`. | Vertex colors (`geometry.setAttribute('color', ...)`) + `MeshStandardMaterial({ vertexColors: true, flatShading: true, roughness: 0.8 })`. | Stylized action, racing, platformers, survival. |
| **Standard Stylized 3D** | Smooth-shaded multi-part hierarchical `THREE.Group` rigs with beveled/rounded silhouettes. | PBR `MeshStandardMaterial` with procedural `CanvasTexture` / `DataTexture` albedo, roughness, and bump/normal maps. | Adventure, third-person combat, sports, puzzle worlds. |
| **High-Poly / Detailed 3D** | External `GLTF` / `GLB` meshes loaded via `GLTFLoader` + `DRACOLoader` with `AnimationMixer` skeletal clips. | Full PBR maps (albedo, normal, roughness/metalness, AO) + `PMREMGenerator` environment lighting (IBL). | Showcase shooters, vehicle sims, realistic arenas. |

---

## 4. Core Technical Requirements

### 4.1 Engine, Loop & Memory Disposal
- **Decoupled Fixed Timestep:** Accumulate frame `dt` (clamped: `Math.min(rawDt, 0.05)` to prevent spiral-of-death on tab switch) and step physics/logic in fixed `1 / 60`s increments.
- **`WebGLRenderer` Configuration:**
  - `antialias: true`, `powerPreference: 'high-performance'`
  - `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))`
  - `renderer.outputColorSpace = THREE.SRGBColorSpace`
  - `renderer.toneMapping = THREE.ACESFilmicToneMapping`
  - `renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap`
- **Clean Disposal on Reset:** Traverse the scene and explicitly call `.dispose()` on every `BufferGeometry`, `Material`, and `Texture` (plus `renderer.dispose()` on teardown) so restarts never leak GPU memory.
> **Implementation:** [`references/engine-loop-and-disposal.md`](references/engine-loop-and-disposal.md)

### 4.2 Procedural & External 3D Assets
- **Zero-Broken-URL Rule:** Always ship **built-in procedural 3D mesh builders** (`THREE.Group` assemblies + procedural `CanvasTexture`s) so the game runs immediately offline without external CDN failures.
- **External GLTF Pipeline:** When external `.glb`/`.gltf` URLs are provided, load asynchronously with `GLTFLoader` + `DRACOLoader`, enable `castShadow`/`receiveShadow` on child meshes, and wrap in a procedural fallback on error.
- **Mandatory Instancing:** Use `THREE.InstancedMesh` for any repeated 3D geometry (voxels, trees/grass, projectiles, debris, coins).
> **Implementation:** [`references/art-styles-and-assets.md`](references/art-styles-and-assets.md)

### 4.3 Camera, Controls & 3D Physics
- **Cameras:** Support Third-Person Orbit/Follow (with `Raycaster` spring-arm wall-clipping prevention), First-Person (`PointerLockControls`), or Top-Down 3D Angled Tactical (`PerspectiveCamera` or isometric `OrthographicCamera`).
- **Dual Input (Desktop + Mobile):** Keyboard (`WASD`/Arrows/Space/Shift) + Mouse (PointerLock or Orbit) **plus** responsive touch controls (virtual dual-stick / action buttons on touch devices).
- **3D Spatial Physics:** Implement 3D `Box3` AABB, bounding-sphere, and `Raycaster` ground/slope/wall resolution (with gravity and jump buffering), or integrate `cannon-es` / `@dimforge/rapier3d-compat` when full rigid-body dynamics are needed.
> **Implementation:** [`references/cameras-controls-and-physics.md`](references/cameras-controls-and-physics.md)

### 4.4 Lighting, Juice & Web Audio SFX
- **Lighting:** `HemisphereLight` (sky/ground ambient fill) + shadow-casting `DirectionalLight` with a tightly fitted orthographic shadow frustum (`shadow.camera.left/right/top/bottom`, `shadow.bias = -0.0005`), or three-point studio rigs.
- **Atmosphere:** `THREE.Fog` / `THREE.FogExp2` matched to a procedural gradient sky dome or skybox.
- **Game Feel ("Juice"):** 3D `InstancedMesh` burst particles, spring-damped camera shake, brief hit-stop (`timeScale` / freeze frames), and **Web Audio API** synthesized sound effects (zero external audio files needed).
> **Implementation:** [`references/lighting-juice-and-audio.md`](references/lighting-juice-and-audio.md)

---

## 5. Mandatory Pre-Delivery Checklist

Before delivering any Three.js 3D game, verify every item:
- [ ] **True 3D Only:** World, player, enemies, and props are genuine 3D meshes in `THREE.Scene`; 2D is used only for the DOM/CSS HUD.
- [ ] **Fixed Timestep & Clamped `dt`:** Simulation runs on a fixed `1/60`s accumulator with `dt <= 0.05`s clamping.
- [ ] **Renderer & Resize:** `ACESFilmicToneMapping`, `PCFSoftShadowMap`, `devicePixelRatio` clamped to `<= 2`, and `window.resize` updates camera aspect/projection + renderer size.
- [ ] **Runs Immediately:** Procedural 3D meshes and procedural textures work with zero broken external asset URLs (and `InstancedMesh` is used for repeated objects).
- [ ] **Memory Disposal:** Scene reset/restart disposes all geometries, materials, and textures cleanly.
- [ ] **3D Camera & Controls:** Chosen 3D camera works smoothly with both desktop (WASD/Mouse) and mobile touch controls.
- [ ] **3D Spatial Collisions:** Gravity, jumping/slopes or 3D bounds/AABB/raycast/physics collisions prevent clipping through floors and walls.
- [ ] **Lighting, Juice & Audio:** Shadow-casting lighting, fog/sky, 3D particles, camera shake / hit-stop, and Web Audio API SFX are wired and unlocked on first user gesture.
