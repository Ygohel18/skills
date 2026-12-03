---
name: ffmpeg-media-engineer
description: >
  Write reliable, hardware-aware, production-grade `ffmpeg` and `ffprobe` commands and shell/Python
  media automation scripts. Enforces inspection-first `ffprobe` workflows, `-c copy` stream copying
  when re-encoding is unnecessary, modern web delivery (H.264/AVC, H.265/HEVC, VP9, AV1, `yuv420p`,
  `+faststart`, CRF, AAC/Opus), `-filter_complex` pipelines (aspect-safe scaling, overlays, concat
  without black frames, grids, subtitle burn-in, `loudnorm`), palette-generated GIFs/sprite sheets,
  and hardware acceleration (`videotoolbox`, `nvenc`, `vaapi`) with software fallbacks. Trigger whenever
  asked to transcode, compress, trim, concat, normalize audio, extract thumbnails/GIFs/sprites, or
  automate video/audio processing with FFmpeg.
metadata:
  author: yash
  version: "1.0"
  scope: "ffmpeg, ffprobe, media-engineering, transcoding, filter_complex, loudnorm, hardware-acceleration, bash, python"
---

# FFmpeg Media Engineer

An operational protocol for authoring reliable, hardware-aware, production-grade `ffmpeg` and `ffprobe` commands and batch automation scripts without aspect-ratio distortion, A/V sync drift, black-frame joins, or unnecessary re-encoding.

---

## 1. Inspection-First Workflow (Never Guess Source Streams)

```mermaid
flowchart TD
    A["Input Media File(s)"] --> B["Phase 1: Probe with ffprobe\n(codec, pix_fmt, dimensions, fps, audio, rotation)"]
    B --> C{"Container Remux / Trim Only\nwith Compatible Codecs?"}
    C -- "Yes" --> D["Stream Copy (-c copy)\nZero quality loss, instant"]
    C -- "No" --> E["Select Target Pipeline\n(H.264/HEVC/VP9/AV1, Filtergraph, GIF/Sprite)"]
    E --> F{"Hardware Encoder Available?\n(videotoolbox / nvenc / vaapi)"}
    F -- "Yes" --> G["Encode via HW + SW Fallback"]
    F -- "No" --> H["Encode via Software (libx264 / libx265 / libvpx-vp9 / libsvtav1)"]
    G --> I["Verify Output with ffprobe\n(yuv420p, +faststart, duration, A/V sync)"]
    H --> I
    D --> I
```

**Core Rule:** Always run `ffprobe` before writing a transcode command so you know the exact input codecs, pixel format, SAR/DAR, VFR vs CFR status, audio sample rate/channels, and rotation metadata.

---

## 2. Non-Negotiable Production Guardrails

- **Stream Copy First (`-c copy`):** If only changing containers (e.g., `.mkv` -> `.mp4`), stripping audio (`-an`), or coarse-cutting on keyframes, never re-encode.
- **Web Playback Compatibility (MP4/H.264):** Always enforce `-pix_fmt yuv420p` (prevents 10-bit/4:4:4 black screens in Safari/Chrome/iOS) and `-movflags +faststart` (moves `moov` atom to the front for instant streaming).
- **Even Dimensions (`-2`):** H.264/HEVC `yuv420p` fails on odd pixel widths/heights. Always use `scale=-2:720` or `scale=1280:-2` (or `pad`/`crop` to even dimensions).
- **PTS Reset on Filter Trims/Concats:** When using `-filter_complex` (`trim`/`atrim` + `concat`), always reset timestamps with `setpts=PTS-STARTPTS` and `asetpts=PTS-STARTPTS` to eliminate frozen/black frames and audio drift.
- **Safe Batch Automation:** Always pass `-nostdin` to `ffmpeg` inside `while read` loops, quote all variables (`"$file"`), handle spaces/newlines with `-print0` + `IFS= read -r -d ''`, and write to a temporary file before atomically replacing outputs.

---

## 3. Core Capabilities & Reference Guides

| Domain | Key Patterns Covered | Reference |
|---|---|---|
| **Inspection & Transcoding** | `ffprobe` JSON queries, `-c copy` rules, H.264 (`libx264`), H.265 (`libx265` + `hvc1`), VP9 (`libvpx-vp9`), AV1 (`libsvtav1`), AAC & Opus. | [`references/inspection-and-transcoding.md`](references/inspection-and-transcoding.md) |
| **Complex Filtergraphs & Audio** | Aspect-ratio-preserving `scale`+`pad`, watermarks/overlays, `concat` demuxer vs filter, `xstack` grids, frame-accurate trim without black frames, subtitle burn-in, EBU R128 `loudnorm`. | [`references/filtergraphs-and-audio.md`](references/filtergraphs-and-audio.md) |
| **GIFs, Sprites & Thumbnails** | Two-pass/split `palettegen`+`paletteuse` GIFs, scrubbable `tile=NxM` sprite contact sheets, fast `-skip_frame nokey` keyframe extraction. | [`references/gifs-sprites-and-thumbnails.md`](references/gifs-sprites-and-thumbnails.md) |
| **HW Accel & Safe Batch Loops** | `videotoolbox` (macOS), `nvenc` (NVIDIA), `vaapi` (Linux) with automatic software fallbacks; safe Bash (`-print0`, `-nostdin`) & Python `subprocess` batch scripts. | [`references/hardware-accel-and-batch.md`](references/hardware-accel-and-batch.md) |

---

## 4. Mandatory Pre-Delivery Checklist

Before delivering any `ffmpeg` command or automation script:
- [ ] **Probed First:** Command/script inspects source streams with `ffprobe` (or explicitly states probe assumptions).
- [ ] **No Wasteful Re-encoding:** Uses `-c copy` when only remuxing or doing keyframe-aligned cuts.
- [ ] **Web-Safe Output:** Uses `-pix_fmt yuv420p`, even dimensions (`-2`), and `-movflags +faststart` for MP4 web delivery (plus `-tag:v hvc1` for HEVC).
- [ ] **Sync & Black-Frame Safe:** Filter-based trims/concats reset `PTS-STARTPTS` on both video and audio streams.
- [ ] **Hardware Fallback:** Any `videotoolbox`/`nvenc`/`vaapi` command/script includes or documents a clean software fallback (`libx264`/`libx265`).
- [ ] **Loop & Filename Safety:** Batch scripts use `-nostdin`, null-delimited file iteration (`-print0` / `Path.glob`), quoted paths, and atomic temp-file writes.
