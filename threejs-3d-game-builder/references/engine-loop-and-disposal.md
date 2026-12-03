# Engine Loop, WebGLRenderer & Memory Disposal

## 1. WebGLRenderer Baseline Configuration

Always configure the renderer for crisp PBR/stylized color, soft shadows, and bounded GPU fill-rate on high-DPI displays:

```js
import * as THREE from 'three';

export function createRenderer(container) {
  const renderer = new THREE.WebGLRenderer({
    antialias: true,
    powerPreference: 'high-performance',
  });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(container.clientWidth, container.clientHeight);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  container.appendChild(renderer.domElement);
  return renderer;
}

export function attachResizeHandler(camera, renderer, container) {
  const onResize = () => {
    const w = container.clientWidth || window.innerWidth;
    const h = container.clientHeight || window.innerHeight;
    if (camera.isPerspectiveCamera) {
      camera.aspect = w / h;
    } else if (camera.isOrthographicCamera) {
      const frustum = camera.userData.frustumSize ?? 20;
      const aspect = w / h;
      camera.left = (-frustum * aspect) / 2;
      camera.right = (frustum * aspect) / 2;
      camera.top = frustum / 2;
      camera.bottom = -frustum / 2;
    }
    camera.updateProjectionMatrix();
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(w, h);
  };
  window.addEventListener('resize', onResize);
  return () => window.removeEventListener('resize', onResize);
}
```

---

## 2. Decoupled Fixed-Timestep Game Loop

Never tie physics or movement speed directly to `requestAnimationFrame` frame rate. Use a fixed-timestep accumulator with clamped delta time (`<= 0.05s`) so tab-switching or frame drops never tunnel entities through 3D walls or floors:

```js
export class GameLoop {
  constructor({ fixedStep = 1 / 60, onFixedUpdate, onRender }) {
    this.fixedStep = fixedStep;
    this.onFixedUpdate = onFixedUpdate;
    this.onRender = onRender;
    this.accumulator = 0;
    this.lastTime = 0;
    this.rafId = null;
    this.running = false;
    this.hitStopTimer = 0;
  }

  triggerHitStop(seconds = 0.05) {
    this.hitStopTimer = Math.max(this.hitStopTimer, seconds);
  }

  start() {
    if (this.running) return;
    this.running = true;
    this.lastTime = performance.now() / 1000;
    const tick = (nowMs) => {
      if (!this.running) return;
      const now = nowMs / 1000;
      const rawDt = Math.max(0, now - this.lastTime);
      this.lastTime = now;

      // Clamp dt to prevent spiral of death after background tab pause
      const dt = Math.min(rawDt, 0.05);

      if (this.hitStopTimer > 0) {
        this.hitStopTimer -= dt;
      } else {
        this.accumulator += dt;
        while (this.accumulator >= this.fixedStep) {
          this.onFixedUpdate(this.fixedStep);
          this.accumulator -= this.fixedStep;
        }
      }

      const alpha = this.accumulator / this.fixedStep;
      this.onRender(alpha, dt);
      this.rafId = requestAnimationFrame(tick);
    };
    this.rafId = requestAnimationFrame(tick);
  }

  stop() {
    this.running = false;
    if (this.rafId !== null) {
      cancelAnimationFrame(this.rafId);
      this.rafId = null;
    }
  }
}
```

---

## 3. Clean GPU Memory Disposal on Scene Reset

Three.js does **not** garbage-collect WebGL buffers or textures automatically when removing objects from a `THREE.Scene`. Always dispose geometries, materials, and textures on level transition or game restart:

```js
const TEXTURE_SLOTS = [
  'map', 'normalMap', 'roughnessMap', 'metalnessMap',
  'aoMap', 'emissiveMap', 'bumpMap', 'alphaMap', 'envMap',
];

export function disposeMaterial(material) {
  if (!material) return;
  for (const slot of TEXTURE_SLOTS) {
    if (material[slot] && typeof material[slot].dispose === 'function') {
      material[slot].dispose();
    }
  }
  material.dispose();
}

export function disposeObject3D(root) {
  if (!root) return;
  root.traverse((obj) => {
    if (obj.geometry) {
      obj.geometry.dispose();
    }
    if (obj.material) {
      if (Array.isArray(obj.material)) {
        obj.material.forEach(disposeMaterial);
      } else {
        disposeMaterial(obj.material);
      }
    }
    if (typeof obj.dispose === 'function' && obj.isInstancedMesh) {
      obj.dispose();
    }
  });
}

export function resetScene(scene) {
  while (scene.children.length > 0) {
    const child = scene.children[0];
    scene.remove(child);
    disposeObject3D(child);
  }
}
```
