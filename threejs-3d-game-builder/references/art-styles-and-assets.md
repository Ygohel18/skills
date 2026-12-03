# 3D Art Styles, Procedural Builders, Instancing & GLTF Pipelines

## 1. Mandatory `InstancedMesh` Pattern for Repeated 3D Geometry

Never create hundreds of individual `new THREE.Mesh()` calls for voxels, trees, grass, bullets, or debris. Batch them into a single `THREE.InstancedMesh`:

```js
import * as THREE from 'three';

export function createInstancedBatch(geometry, material, maxCount) {
  const mesh = new THREE.InstancedMesh(geometry, material, maxCount);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  mesh.count = 0;
  mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  return mesh;
}

const _dummy = new THREE.Object3D();
export function setInstanceTransform(instancedMesh, index, pos, rotEuler, scale) {
  _dummy.position.copy(pos);
  if (rotEuler) _dummy.rotation.copy(rotEuler);
  else _dummy.rotation.set(0, 0, 0);
  if (scale) _dummy.scale.copy(scale);
  else _dummy.scale.set(1, 1, 1);
  _dummy.updateMatrix();
  instancedMesh.setMatrixAt(index, _dummy.matrix);
}
```

---

## 2. Art Style Implementation Patterns

### Style A: Voxel (Chunks, Greedy Meshing, Block Placement/Destruction)
- **Small/Medium Worlds:** Maintain a 3D `Uint8Array` chunk (`16 x 32 x 16`) and render visible surface blocks (skip blocks surrounded on all 6 faces) using `InstancedMesh` per block type with `NearestFilter` procedural `CanvasTexture`s.
- **Large Worlds (Greedy Meshing):** Merge adjacent coplanar faces of identical block IDs along each axis into larger quads in a single `BufferGeometry` per chunk to cut triangle counts by 80–95%.
- **Block Placement & Destruction:** Raycast from camera/crosshair against chunk meshes (`raycaster.intersectObjects`). Use `hit.face.normal`:
  - **Destroy:** Step `-0.5 * normal` from `hit.point`, `Math.floor()` to get target voxel `(x, y, z)`, set to `0`, rebuild chunk.
  - **Place:** Step `+0.5 * normal` from `hit.point`, `Math.floor()` to get adjacent empty voxel `(x, y, z)`, verify it doesn't overlap player AABB, set block ID, rebuild chunk.

### Style B: Low-Poly (Flat Shading & Vertex Colors)
- Use `flatShading: true` and `vertexColors: true` on `THREE.MeshStandardMaterial` (no external textures needed):
  ```js
  export function applyVertexColor(geometry, hexColor, jitter = 0.04) {
    const pos = geometry.attributes.position;
    const colors = new Float32Array(pos.count * 3);
    const base = new THREE.Color(hexColor);
    const c = new THREE.Color();
    for (let i = 0; i < pos.count; i++) {
      const offset = (Math.random() - 0.5) * jitter;
      c.copy(base).offsetHSL(0, 0, offset);
      colors[i * 3] = c.r;
      colors[i * 3 + 1] = c.g;
      colors[i * 3 + 2] = c.b;
    }
    geometry.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    return geometry;
  }
  ```
- Build recognizable 3D silhouettes (characters, vehicles, trees) by composing `THREE.Group` hierarchies of cones, cylinders, beveled boxes, and icosahedrons.

### Style C: Standard Stylized 3D (PBR + Procedural CanvasTextures)
- Generate crisp procedural albedo + roughness/bump `CanvasTexture`s at startup so the game works 100% offline with zero broken URLs:
  ```js
  export function makeGridTexture(baseHex = '#3a4f63', lineHex = '#4f6d8a', size = 256) {
    const canvas = document.createElement('canvas');
    canvas.width = canvas.height = size;
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = baseHex;
    ctx.fillRect(0, 0, size, size);
    ctx.strokeStyle = lineHex;
    ctx.lineWidth = 4;
    ctx.strokeRect(2, 2, size - 4, size - 4);
    const tex = new THREE.CanvasTexture(canvas);
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    return tex;
  }
  ```
- Pair with `MeshStandardMaterial({ map, roughness: 0.65, metalness: 0.1 })`.

### Style D: High-Poly / Detailed 3D (GLTF/GLB, DRACO, Skeletal Animation, IBL)
- Use `GLTFLoader` + `DRACOLoader` with `PMREMGenerator` + `RoomEnvironment` for realistic metallic/roughness reflections, and `AnimationMixer` for skeletal clips:
  ```js
  import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
  import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
  import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

  export function setupEnvironmentIBL(renderer, scene) {
    const pmrem = new THREE.PMREMGenerator(renderer);
    const envTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environment = envTex;
    pmrem.dispose();
  }

  export async function loadCharacterGLTF(url, dracoPath = 'https://www.gstatic.com/draco/versioned/decoders/1.5.7/') {
    const loader = new GLTFLoader();
    const draco = new DRACOLoader();
    draco.setDecoderPath(dracoPath);
    loader.setDRACOLoader(draco);

    const gltf = await loader.loadAsync(url);
    gltf.scene.traverse((child) => {
      if (child.isMesh) {
        child.castShadow = true;
        child.receiveShadow = true;
      }
    });
    const mixer = new THREE.AnimationMixer(gltf.scene);
    const actions = {};
    for (const clip of gltf.animations) {
      actions[clip.name] = mixer.clipAction(clip);
    }
    draco.dispose();
    return { model: gltf.scene, mixer, actions };
  }
  ```
- **Always** wrap `loadCharacterGLTF` in a `try/catch` that falls back to a procedural `THREE.Group` character rig if offline or if an external URL fails.
