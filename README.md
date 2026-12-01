<!-- readme-polish:start -->
<p align="center">
  <img src="assets/readme-polish-banner.svg" alt="Animated nexus-grid project banner" width="100%">
</p>
<p align="center">
  <a href="https://github.com/Vignesh1231234/nexus-grid"><img alt="GitHub repo" src="https://img.shields.io/badge/GitHub-Vignesh1231234%2Fnexus--grid-181717?style=for-the-badge&logo=github"></a>
  <a href="https://github.com/Vignesh1231234/nexus-grid"><img alt="Default branch" src="https://img.shields.io/badge/branch-main-2ea44f?style=for-the-badge&logo=git&logoColor=white"></a>
  <a href="https://github.com/Vignesh1231234/nexus-grid"><img alt="Top language" src="https://img.shields.io/github/languages/top/Vignesh1231234/nexus-grid?style=for-the-badge"></a>
  <a href="https://github.com/Vignesh1231234/nexus-grid/stargazers"><img alt="Stars" src="https://img.shields.io/github/stars/Vignesh1231234/nexus-grid?style=for-the-badge&logo=github"></a>
  <a href="https://github.com/Vignesh1231234/nexus-grid/forks"><img alt="Forks" src="https://img.shields.io/github/forks/Vignesh1231234/nexus-grid?style=for-the-badge&logo=github"></a>
  <a href="https://github.com/Vignesh1231234/nexus-grid/issues"><img alt="Issues" src="https://img.shields.io/github/issues/Vignesh1231234/nexus-grid?style=for-the-badge&logo=github"></a>
  <a href="https://github.com/Vignesh1231234/nexus-grid/commits"><img alt="Last commit" src="https://img.shields.io/github/last-commit/Vignesh1231234/nexus-grid?style=for-the-badge&logo=github"></a>
  <a href="https://github.com/Vignesh1231234/nexus-grid/blob/main/LICENSE"><img alt="License" src="https://img.shields.io/github/license/Vignesh1231234/nexus-grid?style=for-the-badge"></a>
</p>

## 🎬 Project showcase

_No project photos/videos found in this repo yet. Add real screenshots or a short recording here when available._

<!-- readme-polish:end -->

<div align="center">

<img src="docs/banner.svg" alt="NEXUS//GRID animated banner" width="100%">

<br>

### A real-time analytics dashboard rendered as a neon cyberpunk city

**Buildings are metrics. Traffic is live data flow. Scroll to fly between districts.**

<br>

[![Three.js](https://img.shields.io/badge/Three.js-r160-00e5ff?style=for-the-badge&logo=three.js&logoColor=white)](https://threejs.org/)
[![WebGL](https://img.shields.io/badge/Renderer-WebGL%202-ff2e88?style=for-the-badge)](https://get.webgl.org/webgl2/)
[![Instanced](https://img.shields.io/badge/5%2C329-instanced%20buildings-a45cff?style=for-the-badge)](https://threejs.org/docs/#api/en/objects/InstancedMesh)
[![License: MIT](https://img.shields.io/badge/License-MIT-a6ff3d?style=for-the-badge)](LICENSE)

[Features](#-features) · [Screenshots](#-screenshots) · [How it works](#-how-it-works) · [Quick start](#-quick-start) · [Controls](#-controls) · [Configuration](#-configuration)

</div>

---

## ✨ Features

| Feature | Implementation |
| --- | --- |
| **5,329 animated buildings** | A single `InstancedMesh` draw call with a custom GLSL facade shader. Heights breathe, randomly spike and decay to represent changing metric values. |
| **Procedural neon facades** | Lit window grids, edge glow, rooftop emission, per-district tinting and distance fog — all generated in the fragment shader, with no texture assets. |
| **Cinematic scroll flight** | A `CatmullRomCurve3` flight path with damped interpolation, mouse parallax, road-corridor alignment and building collision avoidance. |
| **Bloom post-processing** | `EffectComposer` → `RenderPass` → `UnrealBloomPass` → `OutputPass`, with adaptive buffer resolution to hold frame rate on weaker GPUs. |
| **Live data traffic** | 1,200 additive-blended particles streaming along the glowing road grid — the city's "data flow". |
| **Interactive telemetry** | Raycast picking opens a glassmorphic panel with a live sparkline, status, load, latency and coordinates. Hovering reveals a node tooltip. |
| **16 distinct districts** | Each district has its own colour identity, metric type and skyline character. Quick-jump chips and an auto-tour mode are included in the HUD. |
| **Responsive HUD** | Live node count, FPS meter, uplink clock, flight-progress rail, scanlines and vignette, with a mobile-friendly layout. |

---

## 📸 Screenshots

<div align="center">

![Animated demo of the NEXUS//GRID city dashboard](docs/demo.gif)

<br>

| Overview | In-flight district view |
| :---: | :---: |
| <img src="docs/screenshots/01-overview.jpg" alt="City overview with district colour regions" width="430"> | <img src="docs/screenshots/02-city-flight.jpg" alt="Camera flying between districts" width="430"> |

| Street level | Live telemetry panel |
| :---: | :---: |
| <img src="docs/screenshots/03-street-level.jpg" alt="Street-level camera view between neon towers" width="430"> | <img src="docs/screenshots/04-telemetry-panel.jpg" alt="Glassmorphic telemetry panel with sparkline" width="430"> |

</div>

---

## 🧠 How it works

### 1. City generation
An `84 × 84` grid is generated in JavaScript. Cells on every 8th row and column are left empty to form roads; the remaining **5,329** cells become buildings. Each building stores a base height, footprint, district, metric type and animation phase. Downtown buildings are biased to be taller, giving the city a natural skyline.

### 2. One draw call for 5,329 buildings
All building bodies share one `BoxGeometry` and one `InstancedMesh`. Per-instance transform data is written **directly into the instance matrix array** every frame (rather than recomposing `Object3D` matrices), which keeps the CPU cost minimal:

```js
const o = k * 16;
arr[o]     = width;   // scale X
arr[o + 5] = height;  // scale Y  ← animated metric value
arr[o + 10] = depth;  // scale Z
arr[o + 12] = x;      // position X
arr[o + 14] = z;      // position Z
arr[o + 15] = 1;
```

A custom shader reads a per-instance tint attribute and draws the window grid from UV coordinates, so no textures are downloaded.

### 3. Camera flight
Scroll position is mapped to `0…1` and eased into a spline parameter. The camera follows the curve while its look-at target samples a point slightly ahead, then blends toward a selected building when one is clicked. Mouse movement adds a small parallax offset. A lookup map of grid cells lets the camera lift above any building directly beneath it.

### 4. Post-processing and adaptive quality
Bloom is rendered at 40% resolution (34% in low-quality mode) so it stays cheap. If the measured frame rate stays below 46 FPS, render and bloom buffers scale down automatically; when it recovers above 56 FPS, full quality is restored.

### 5. Picking
`Raycaster.intersectObject(instancedMesh)` returns an `instanceId`, which maps directly to the building record used to populate the info panel and highlight outline.

---

## 🚀 Quick start

ES modules and import maps require an HTTP origin — opening the file directly with `file://` will not work.

```powershell
cd cyberpunk-city
python -m http.server 8899
```

Then open **<http://localhost:8899/index.html>** in a modern browser (Chrome, Edge or Firefox with WebGL 2).

> An internet connection is required on first load for the Three.js CDN modules and Google Fonts. If the engine cannot be fetched, the page displays a clear connection error instead of a blank screen.

**No build step, no dependencies to install, no assets to download** — the entire application is the single `index.html` file.

---

## 🎮 Controls

| Input | Action |
| --- | --- |
| **Scroll / swipe** | Fly the camera along the cinematic path through the city |
| **Mouse move** | Subtle parallax that shifts the camera framing |
| **Click a building** | Open the glassmorphic live telemetry panel and focus the camera |
| **Hover a building** | Show a node name and district tooltip |
| **District chip** | Smoothly jump to that part of the flight path |
| **AUTO TOUR** | Advance the camera automatically through all districts |
| **Panel close (×)** | Clear the selection and return to the flight path |

---

## ⚙️ Configuration

Every tunable value lives near the top of the module script in `index.html`:

| Setting | Location | Default | Description |
| --- | --- | --- | --- |
| Grid size | `CFG.grid` | `84` | Number of cells per axis |
| Cell spacing | `CFG.spacing` | `7` | World units between cell centres |
| Road interval | `CFG.roadEvery` | `8` | Every Nth row/column becomes a road |
| Districts | `CFG.districts` | `4` | 4 × 4 coloured districts |
| Bloom strength | `UnrealBloomPass(...)` | `0.55` | Glow intensity |
| Bloom radius | `UnrealBloomPass(...)` | `0.4` | Glow spread |
| Bloom threshold | `UnrealBloomPass(...)` | `0.42` | Brightness cutoff |
| Bloom buffer scale | `bloomScale` | `0.4` | Render resolution of the bloom passes |
| Traffic particles | `PC` | `1,200` | Number of data-flow particles |
| Camera damping | `dt * 3.2` in `updateCamera` | `3.2` | Higher is more responsive, lower is more cinematic |
| Low-quality threshold | `adaptQuality` | `46 FPS` | Frame rate that triggers adaptive scaling |

---

## 📁 Project structure

```text
cyberpunk-city/
├── index.html                 # Entire app: HTML, CSS, GLSL shaders and JavaScript
├── README.md                  # This documentation
├── LICENSE                    # MIT license
└── docs/
    ├── banner.svg             # Animated README banner
    ├── demo.gif               # Animated capture of the running app
    ├── make_gif.py            # Script that regenerates demo.gif from screenshots
    └── screenshots/
        ├── 01-overview.jpg
        ├── 02-city-flight.jpg
        ├── 03-street-level.jpg
        └── 04-telemetry-panel.jpg
```

---

## 📊 Performance notes

The design targets 60 FPS with 5,000+ buildings. The main costs are the bloom chain and the amount of facade shading visible on screen, so:

- bloom renders at reduced resolution;
- instance transforms are written directly into typed arrays;
- frustum culling is disabled only for the instanced meshes that span the whole city;
- adaptive scaling reduces render resolution when the frame rate drops.

Measured on the development machine (NVIDIA GeForce GT 710): roughly **30 FPS at street level** and **40 FPS from the air**. Modern dedicated GPUs should comfortably exceed 60 FPS.

---

## 📄 License

Released under the [MIT License](LICENSE). Three.js is licensed under the MIT License; see the [Three.js repository](https://github.com/mrdoob/three.js) for details.

<div align="center">
  <sub>Built with Three.js, GLSL and a lot of neon.</sub>
</div>

<!-- readme-detail:start -->
## 🧩 Detailed project map

<table>
  <tr>
    <td width="42%" align="center">
      <img src="assets/readme-polish-banner.svg" alt="Animated nexus-grid project banner" width="100%">
    </td>
    <td width="58%" valign="middle">
      <h3>nexus-grid</h3>
      <p><b>GitHub repo:</b> <a href="https://github.com/Vignesh1231234/nexus-grid">Vignesh1231234/nexus-grid</a><br><b>Default branch:</b> <code>main</code></p>
      <p>This section is generated from <b>real repository contents</b>; no fake screenshots, videos, tests, licenses, or commands are added.</p>
    </td>
  </tr>
</table>

### 🔎 What to inspect first

**README files found**
- `README.md`

**Source / docs / asset directories found**
- `docs`
- `assets`

**Build / project manifests found**
- _None found in this repo._

**License files found**
- `LICENSE`

### 🎬 Photos, videos, and animation

**Generated animation**
- `assets/readme-polish-banner.svg` — GitHub-safe animated SVG banner, with `prefers-reduced-motion` support.

**Real project photos / videos already in the repo** (6 found)
- `docs/banner.svg`
- `docs/demo.gif`
- `docs/screenshots/01-overview.jpg`
- `docs/screenshots/02-city-flight.jpg`
- `docs/screenshots/03-street-level.jpg`
- `docs/screenshots/04-telemetry-panel.jpg`

**Rule:** real attached photos/videos are referenced only when present; repos without source media keep a “add real screenshot/recording” note instead of fabricated media.

### 🚀 Review flow

1. Start with this repo's original **README.md** and `docs/`.
2. Inspect the actual source/manifests listed above.
3. Use the repo's own documented install / build / test commands; nothing here invents commands.
4. Check `git diff`, run tests, and review media paths before publishing.

### ✅ Review checklist

- [ ] README stays accurate after adding badges/media/animation
- [ ] No fake screenshots, recordings, CI status, license, or install commands
- [ ] Real photos/videos are committed in-repo and linked with working relative paths
- [ ] Animated SVG is valid XML and respects `prefers-reduced-motion`
- [ ] `git diff --check` is clean
<!-- readme-detail:end -->
