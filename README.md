# MapAnimationShorts

> **Code-driven, collage-style animated map stories** — one engraved paper map, a keyframed flying camera, halftone cut-outs, yellow paint sweeps, marker ink, and ransom-note typography. Everything is drawn procedurally in Python (no image models, no stock footage, no photos).

---

## Reference Preview

> Full `.mp4` renders are excluded from the repository; below are reference frames from the generated animations.

### *How America Bought Alaska* (16:9 Short)
![Alaska Map Animation Preview](assets/alaska_preview.png)

### *The Treaty of Tordesillas* (9:16 Vertical Storyboard)
![Tordesillas Storyboard](assets/tordesillas_storyboard.jpg)

---

## Architecture

Every story runs through a deterministic 6-stage Python + FFmpeg pipeline that compiles a voiceover and beat script into a frame-accurate video:

```mermaid
flowchart LR
    subgraph Input["1. Story & Audio"]
        VO["Voiceover (vo.mp3)<br/>generate_vo.py / Edge TTS"]
        GEO["Natural Earth GeoJSON<br/>+ Google Fonts"]
    end

    subgraph Timing["2. Timing Engine"]
        TPY["timing.py<br/>ffmpeg silencedetect"]
        TJSON["timing.json<br/>Word-level frame cues"]
        VO --> TPY --> TJSON
    end

    subgraph Cartography["3. Engraved Atlas"]
        APY["atlas.py<br/>Coastlines, hatching, graticule"]
        CACHE["atlas_cache/<br/>4-level mipmaps + yellow mask"]
        GEO --> APY --> CACHE
    end

    subgraph Engine["4. Collage & Choreography"]
        LIB["lib.py & figures.py<br/>Halftones, ransom letters, props"]
        SCN["scene.py & mapscene.py<br/>Camera keyframes + cue() beats"]
        TJSON --> SCN
        CACHE --> SCN
        LIB --> SCN
    end

    subgraph Output["5. Render & QC"]
        QC["sheet.py<br/>QC Contact Sheets"]
        RND["render.py<br/>Parallel workers + SFX mix"]
        MP4["out/map-story.mp4"]
        SCN --> QC
        SCN --> RND --> MP4
    end
```

### Core Modules

| Module | Responsibility |
|---|---|
| `timing.py` | Detects speech spans via `ffmpeg silencedetect` and distributes word-level frame cues into `timing.json`. |
| `atlas.py` | Renders the base engraved paper map once from Natural Earth GeoJSON (coast-parallel sea lines, land hatching, cross-hatched featured region, period borders, compass rose) and caches 4 mip levels. |
| `lib.py` | Core visual primitives: paper grain, 45° halftone cut-outs with 7 px scissor edges, Permanent Marker ink strokes, ransom-note letter tiles, and kinetic typography. |
| `figures.py` | Procedurally drawn props and generic historical cut-out figures (monarchs, crowns, ships, clocks, documents, flags, gold pans, etc.). |
| `scene.py` | Timing loader, `cue(beat, word)` helper, title cards (`FIG. XX`), yellow paper tags, and newspaper clippings. |
| `mapscene.py` | Story-specific camera keyframes (lon/lat/zoom) and beat-by-beat element choreography. |
| `render.py` | Multi-worker frame rendering piped to FFmpeg, synthesized/pack SFX mixing (`sfx/`), and final audio-video muxing. |
| `sheet.py` | Generates multi-frame QC contact sheets to inspect framing, overlaps, and readability before full render. |

---

## Repository Structure

```text
MapAnimationShorts/
├── assets/                   # Reference preview & storyboard images
├── map-story-collage/        # Reusable skill & reference implementation ("How America Bought Alaska")
│   ├── SKILL.md              # Full production spec, visual rules, and story-arc template
│   └── scripts/              # Reference Python pipeline
├── tordesillas-short/        # 9:16 vertical short: Treaty of Tordesillas
├── tordesillas-long/         # Extended multi-chapter story: Treaty of Tordesillas
└── .gitignore                # Excludes .mp4 renders, caches, QC images, and credentials
```

---

## Visual Design System

- **Strict 4-Color Palette:** Board `#EFEBE3` · Ink `#1D1C20` · Beige Sheets `#F1EDE4` · Accent Yellow `#EDBD2E`
- **Motion on Twos:** Elements boil (`±1.5 px` / `±0.4°` every 8 frames) and land with a springy slap (`1.1 → 0.98 → 1.0`), never fading.
- **Map Craft:** 4 coast-parallel sea lines, 22 px land hatching, 13 px featured cross-hatching, 10° dotted graticule, and period-accurate borders & labels.

---

## Quick Start

### 1. Prerequisites
- Python 3.10+
- FFmpeg (on `PATH`)
- Python packages:
  ```bash
  pip install numpy opencv-python pillow edge-tts
  ```

### 2. Run a Story Pipeline
From any story directory (e.g. `tordesillas-short/` or a copy of `map-story-collage/scripts/`):

```bash
# 1. Generate or place vo.mp3, then compute word-level frame timing
python timing.py

# 2. Preview key frames on a QC contact sheet
python sheet.py 60,200,400,650 qc_preview.png

# 3. Render the full video with SFX to out/map-story.mp4
python render.py
```

> **Note:** Coastlines are sourced from [Natural Earth](https://www.naturalearthdata.com/) (public domain) and fonts from [Google Fonts](https://fonts.google.com/).
