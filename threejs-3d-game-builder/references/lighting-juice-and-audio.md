# Lighting, Atmosphere, 3D Juice & Web Audio SFX

## 1. Shadow-Casting Lighting & Atmosphere

Combine a `HemisphereLight` (for sky/ground ambient bounce) with a tightly fitted shadow-casting `DirectionalLight` (and optional rim light for three-point separation):

```js
import * as THREE from 'three';

export function setupLightingAndFog(scene, { skyColor = 0x87b8e6, groundColor = 0x3b332b, fogDensity = 0.014 } = {}) {
  scene.background = new THREE.Color(skyColor);
  scene.fog = new THREE.FogExp2(skyColor, fogDensity);

  const hemi = new THREE.HemisphereLight(skyColor, groundColor, 0.75);
  scene.add(hemi);

  const sun = new THREE.DirectionalLight(0xfff4e0, 2.2);
  sun.position.set(24, 38, 18);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.bias = -0.0005;
  sun.shadow.normalBias = 0.02;

  // Tightly fit frustum around active play area for sharp shadows
  const d = 32;
  sun.shadow.camera.left = -d;
  sun.shadow.camera.right = d;
  sun.shadow.camera.top = d;
  sun.shadow.camera.bottom = -d;
  sun.shadow.camera.near = 1;
  sun.shadow.camera.far = 110;
  scene.add(sun);

  return { hemi, sun };
}
```

- For moving open-world players, update `sun.position` and `sun.target.position` to follow the player snapped to texel increments to prevent shadow shimmer.

---

## 2. 3D Particle Systems & Camera Shake

### Instanced 3D Particle Pool (Zero GC Churn)
Pre-allocate a fixed pool of `THREE.InstancedMesh` cubes/icosahedrons (`maxParticles = 256`) and recycle slots on burst (`spawnBurst(origin, color, count)`), applying gravity, drag, and scale-down over `life` in `onFixedUpdate`.

### Spring-Damped Camera Shake
Apply trauma-based positional/rotational shake (`shakeIntensity = Math.min(1, shakeIntensity + amount)`) after `camera.lookAt(...)` and decay `shakeIntensity = Math.max(0, shakeIntensity - 3.5 * dt)` each render frame.

---

## 3. Zero-Asset Web Audio API Sound Synthesizer

Unlock `AudioContext` on the first user click/keydown and synthesize crisp retro/stylized SFX with zero external `.mp3`/`.wav` dependencies:

```js
export class SoundFX {
  constructor() {
    this.ctx = null;
    this.muted = false;
  }

  unlock() {
    if (!this.ctx) {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      this.ctx = new AudioCtx();
    }
    if (this.ctx.state === 'suspended') {
      this.ctx.resume();
    }
  }

  playTone({ freqStart = 440, freqEnd = 220, duration = 0.12, type = 'triangle', gain = 0.18 } = {}) {
    if (this.muted || !this.ctx) return;
    const now = this.ctx.currentTime;
    const osc = this.ctx.createOscillator();
    const amp = this.ctx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freqStart, now);
    osc.frequency.exponentialRampToValueAtTime(Math.max(20, freqEnd), now + duration);
    amp.gain.setValueAtTime(gain, now);
    amp.gain.exponentialRampToValueAtTime(0.001, now + duration);
    osc.connect(amp).connect(this.ctx.destination);
    osc.start(now);
    osc.stop(now + duration);
  }

  jump()   { this.playTone({ freqStart: 220, freqEnd: 520, duration: 0.14, type: 'sine' }); }
  shoot()  { this.playTone({ freqStart: 780, freqEnd: 140, duration: 0.09, type: 'sawtooth', gain: 0.12 }); }
  pickup() { this.playTone({ freqStart: 520, freqEnd: 980, duration: 0.12, type: 'triangle' }); }
  hit()    { this.playTone({ freqStart: 160, freqEnd: 45,  duration: 0.16, type: 'square', gain: 0.2 }); }
}
```
