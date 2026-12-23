# Presentation — New Assiut City Water Distribution Network Digital Twin (v27)

Single-file, animation-rich Arabic-first (RTL) HTML presentation with optional English (LTR) toggle, GSAP timelines, custom inline SVG engineering diagrams, speaker notes, slide overview, and print-ready PDF export.

## How to Open

- **Direct (Offline-friendly):** Double-click `presentation/index.html` to open it in any modern browser (Chrome, Edge, Firefox, Safari).
  - *Note:* Google Fonts (`Cairo`, `Space Grotesk`) and `GSAP` load via CDN when online; offline fallback fonts and instant non-GSAP fallbacks are built in so every slide still works cleanly without internet.
- **Local Server (Recommended for presentations):**
  ```powershell
  # From the repository root:
  python -m http.server 8000
  ```
  Then open `http://localhost:8000/presentation/` in Chrome or Edge and press `F` for fullscreen.
- **Direct Slide Link:** Append `#1` through `#20` to the URL (e.g. `index.html#15`) to jump straight to a slide; refreshing preserves your current slide.

## Keyboard Shortcuts

| Key | Action |
| :--- | :--- |
| `Left Arrow` (in AR/RTL) / `Space` / `Down Arrow` / `PageDown` | Next fragment or next slide |
| `Right Arrow` (in AR/RTL) / `Up Arrow` / `PageUp` | Previous fragment or previous slide |
| `Home` / `End` | Jump to first slide (`01`) / last slide (`20`) |
| `F` | Toggle fullscreen mode |
| `O` | Toggle 20-slide overview grid |
| `N` | Toggle speaker notes drawer |
| `G` | Open "Go to slide number" dialog |
| `L` | Toggle language (`AR` RTL / `EN` LTR) |
| `ESC` | Close any open overlay (overview, notes, go-to dialog) |

*(In English/LTR mode, `Right Arrow` advances and `Left Arrow` goes back automatically. Touch swipe and on-screen HUD buttons are also supported.)*

## Interactive Slides

- **Slide 15 (13 December Break):** Click `5 h (09:00 → 14:00)` vs `12 h Sensitivity` in the top-left header to toggle the live deficit readout (`1,054.5 m³` vs `2,764.8 m³`).
- **Slide 16 (Web Digital Twin):** Click `3D Terrain View` vs `2D GIS View` to switch the embedded preview perspective.

## How to Export to PDF

1. Open `presentation/index.html` in **Google Chrome** or **Microsoft Edge**.
2. Press `Ctrl + P` (`Cmd + P` on macOS).
3. Configure print settings:
   - **Destination:** Save as PDF
   - **Layout:** Landscape
   - **Margins:** None
   - **Options:** Check **Background graphics** (essential to preserve the Nile Indigo theme and charts)
4. Click **Save** — the built-in `@media print` stylesheet automatically expands all fragments, renders animated bars at their final values, hides presenter HUD controls, and outputs **one 16:9 slide per page** (20 pages total).
