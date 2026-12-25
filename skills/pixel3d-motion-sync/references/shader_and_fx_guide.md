# Shader, Lighting & Storytelling FX Guide (v3)

Reference recipes used inside `templates/scene_template.html`. Keep every effect deterministic (driven by `t`, never `Math.random()`).

## 1. 3-Step Toon Gradient Map (Crisp Cel Shading)
Create a 3-pixel grayscale `DataTexture` with `THREE.NearestFilter` so lighting snaps into 3 hard bands (shadow / midtone / highlight) instead of smooth blurry gradients:
```js
function createToonGradient() {
  const data = new Uint8Array([70, 70, 70, 255, 165, 165, 165, 255, 255, 255, 255, 255]);
  const tex = new THREE.DataTexture(data, 3, 1, THREE.RGBAFormat);
  tex.minFilter = THREE.NearestFilter;
  tex.magFilter = THREE.NearestFilter;
  tex.generateMipmaps = false;
  tex.needsUpdate = true;
  return tex;
}
```

## 2. Inverted-Hull Pixel Silhouette Outline
For chunky game-like 1px black outlines (instead of CAD wireframe lines), add a slightly scaled child mesh with `THREE.BackSide`:
```js
const outlineMat = new THREE.MeshBasicMaterial({ color: 0x070A0F, side: THREE.BackSide });
const outlineMesh = new THREE.Mesh(geometry, outlineMat);
outlineMesh.scale.setScalar(1.045);
mesh.add(outlineMesh);
```

## 3. Bayer 4×4 Ordered Dither Dissolve (Shell Reveal)
Used when fading an outer casing/bodywork to reveal internal parts (like F1 bodywork dissolving at 0:44). Inject a uniform `uDissolve` (`0.0` = solid, `1.0` = hidden) into a custom `ShaderMaterial` or `onBeforeCompile` fragment shader:
```glsl
float bayer4x4(vec2 p) {
  int x = int(mod(p.x, 4.0));
  int y = int(mod(p.y, 4.0));
  float v = 0.0;
  if (y == 0) {
    if (x == 0) v = 0.0; else if (x == 1) v = 8.0; else if (x == 2) v = 2.0; else v = 10.0;
  } else if (y == 1) {
    if (x == 0) v = 12.0; else if (x == 1) v = 4.0; else if (x == 2) v = 14.0; else v = 6.0;
  } else if (y == 2) {
    if (x == 0) v = 3.0; else if (x == 1) v = 11.0; else if (x == 2) v = 1.0; else v = 9.0;
  } else {
    if (x == 0) v = 15.0; else if (x == 1) v = 7.0; else if (x == 2) v = 13.0; else v = 5.0;
  }
  return (v + 0.5) / 16.0;
}
// Inside fragment shader:
if (bayer4x4(gl_FragCoord.xy) < uDissolve) discard;
```

## 4. Visual Storytelling FX Checklist
- **Firing Pulse Glow:** Modulate `emissiveIntensity` of the combustion chamber / exhaust headers using `Math.pow(Math.max(0, Math.sin(t * firingHz * Math.PI)), 6)`.
- **3D Acoustic Wave Rings:** Spawn 3–5 `THREE.RingGeometry` meshes expanding outward from the core during Climax (`scale = 0.5 + phase * 3.8`, `opacity = 1.0 - phase`).
- **Deterministic Pixel Particles:** Use `THREE.InstancedMesh` of tiny cubes (`BoxGeometry(0.08, 0.08, 0.08)`) positioned purely by `(t + offset[i]) % cycle` along intake/exhaust vectors.
- **Typewriter Text:** `function typewriter(str, p) { return str.slice(0, Math.floor(str.length * Math.min(1, Math.max(0, p)))); }`
