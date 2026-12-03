# 3D Cameras, Desktop/Mobile Controls & Spatial Physics

## 1. Camera Modes (True 3D Only)

### A. Third-Person Orbit / Follow Camera (with Wall-Clip Raycast)
```js
import * as THREE from 'three';

const _raycaster = new THREE.Raycaster();
const _desiredPos = new THREE.Vector3();
const _dir = new THREE.Vector3();

export function updateThirdPersonCamera(camera, targetPos, yaw, pitch, distance, colliders, dt) {
  const pivot = targetPos.clone().add(new THREE.Vector3(0, 1.4, 0));
  const offset = new THREE.Vector3(
    Math.sin(yaw) * Math.cos(pitch),
    Math.sin(pitch),
    Math.cos(yaw) * Math.cos(pitch),
  ).multiplyScalar(distance);

  _desiredPos.copy(pivot).add(offset);

  // Spring-arm raycast to prevent camera clipping behind 3D walls
  if (colliders.length > 0) {
    _dir.subVectors(_desiredPos, pivot).normalize();
    _raycaster.set(pivot, _dir);
    _raycaster.far = distance;
    const hits = _raycaster.intersectObjects(colliders, true);
    if (hits.length > 0) {
      _desiredPos.copy(pivot).addScaledVector(_dir, Math.max(0.6, hits[0].distance - 0.25));
    }
  }

  camera.position.lerp(_desiredPos, 1 - Math.exp(-14 * dt));
  camera.lookAt(pivot);
}
```

### B. First-Person Pointer-Lock Camera
- Use `PointerLockControls` from `three/addons/controls/PointerLockControls.js` (or manual `yaw`/`pitch` clamped to `[-Math.PI/2 + 0.05, Math.PI/2 - 0.05]` with `camera.rotation.order = 'YXZ'`).
- Lock pointer on canvas click (`canvas.requestPointerLock()`), and support touch-drag look on mobile where Pointer Lock is unavailable.

### C. Top-Down 3D Angled Tactical / Isometric Camera
- **Perspective Tactical:** `PerspectiveCamera(45, aspect, 0.1, 300)` at offset `(0, 18, 14)` looking at player/squad centroid.
- **True Isometric 3D:** `OrthographicCamera` at `(20, 20, 20)` looking at `(0, 0, 0)` with `near = -50, far = 200` and real 3D meshes + directional shadows.

---

## 2. Unified Desktop + Mobile Touch Input

Always normalize keyboard/mouse and touch input into a single `{ moveX, moveZ, lookX, lookY, jump, primaryAction }` frame state:

- **Desktop:** `keydown`/`keyup` (`KeyW`/`A`/`S`/`D`, Arrows, `Space`, `ShiftLeft`), `mousemove` (`movementX`/`movementY`), `mousedown`.
- **Mobile Touch:** Render a lightweight DOM virtual joystick on the bottom-left (`touchstart`/`touchmove`/`touchend` with `touch-action: none`) for `moveX`/`moveZ`, right-half swipe for `lookX`/`lookY`, and dedicated Jump/Action touch buttons on the bottom-right.

---

## 3. 3D Spatial Physics & Collision Resolution

### Lightweight Built-In 3D Physics (Zero External Dependencies)
For platformers, shooters, voxel worlds, and arenas, resolve **Y (gravity + ground/slopes)** and **XZ (AABB/sphere walls)** separately so players slide cleanly along walls instead of sticking:

```js
export function resolvePlayerBoxCollisions(playerPos, radius, height, velocity, staticBoxes, dt) {
  // 1. Apply gravity
  velocity.y -= 24 * dt;

  // 2. Move X then resolve AABB overlap
  playerPos.x += velocity.x * dt;
  const pBox = makePlayerBox(playerPos, radius, height);
  for (const box of staticBoxes) {
    if (pBox.intersectsBox(box)) {
      if (velocity.x > 0) playerPos.x = box.min.x - radius - 0.001;
      else if (velocity.x < 0) playerPos.x = box.max.x + radius + 0.001;
      velocity.x = 0;
      pBox.copy(makePlayerBox(playerPos, radius, height));
    }
  }

  // 3. Move Z then resolve AABB overlap
  playerPos.z += velocity.z * dt;
  pBox.copy(makePlayerBox(playerPos, radius, height));
  for (const box of staticBoxes) {
    if (pBox.intersectsBox(box)) {
      if (velocity.z > 0) playerPos.z = box.min.z - radius - 0.001;
      else if (velocity.z < 0) playerPos.z = box.max.z + radius + 0.001;
      velocity.z = 0;
      pBox.copy(makePlayerBox(playerPos, radius, height));
    }
  }

  // 4. Move Y then resolve floor/ceiling
  let grounded = false;
  playerPos.y += velocity.y * dt;
  pBox.copy(makePlayerBox(playerPos, radius, height));
  for (const box of staticBoxes) {
    if (pBox.intersectsBox(box)) {
      if (velocity.y <= 0) {
        playerPos.y = box.max.y;
        velocity.y = 0;
        grounded = true;
      } else {
        playerPos.y = box.min.y - height - 0.001;
        velocity.y = 0;
      }
      pBox.copy(makePlayerBox(playerPos, radius, height));
    }
  }
  return grounded;
}

function makePlayerBox(pos, r, h) {
  return new THREE.Box3(
    new THREE.Vector3(pos.x - r, pos.y, pos.z - r),
    new THREE.Vector3(pos.x + r, pos.y + h, pos.z + r),
  );
}
```

- **Slopes & Terrain:** Cast a downward `THREE.Raycaster` from `(pos.x, pos.y + 0.6, pos.z)` to sample terrain height `groundY`; snap when `pos.y <= groundY` and slope normal `hit.face.normal.y >= 0.65`.
- **Full Rigid-Body Dynamics:** For stacking crates, ragdolls, or realistic vehicles, use **`@dimforge/rapier3d-compat`** (WASM, deterministic, fast) or **`cannon-es`** (pure JS), stepping `world.step()` inside `onFixedUpdate(1 / 60)` and syncing `mesh.position.copy(body.translation())` + `mesh.quaternion.copy(body.rotation())`.
