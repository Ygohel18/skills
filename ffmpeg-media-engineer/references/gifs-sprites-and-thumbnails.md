# Sprite Sheets, Palette-Generated GIFs & Thumbnails

## 1. High-Quality Palette-Generated GIF (`palettegen` + `paletteuse`)

Never convert video to GIF with default 256-color dithering (`ffmpeg -i in.mp4 out.gif`), which produces banded, bloated files. Use a single-command `split` palette pipeline:

```bash
ffmpeg -y -ss 00:00:05 -t 4 -i input.mp4 \
  -filter_complex "fps=15,scale=640:-1:flags=lanczos,split[s0][s1];[s0]palettegen=stats_mode=diff[p];[s1][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle" \
  -loop 0 output.gif
```

- `stats_mode=diff` prioritizes moving regions; use `stats_mode=full` when the whole frame changes (e.g., panning shots).
- Reduce `fps=12` or `scale=480:-1` if file size is too large.

---

## 2. Contact Sheets & Video Scrubbing Sprite Grids (`tile`)

Generate a `5x4` (20-frame) contact sheet sampling 1 frame every 5 seconds (`fps=1/5`):

```bash
ffmpeg -y -i input.mp4 \
  -vf "fps=1/5,scale=320:-1,tile=5x4:padding=4:margin=4:color=0x111111" \
  -frames:v 1 -q:v 2 sprite_sheet.jpg
```

For keyframe-only contact sheets (ultra-fast on long videos):
```bash
ffmpeg -y -skip_frame nokey -i input.mp4 \
  -vf "scale=320:-1,tile=5x4" \
  -vsync vfr -frames:v 1 -q:v 3 keyframes_grid.jpg
```

---

## 3. Fast Keyframe & Scene-Change Thumbnail Extraction

### Single Thumbnail at Timestamp (Fast Input Seek)
```bash
ffmpeg -y -ss 00:00:12 -i input.mp4 -frames:v 1 -q:v 2 thumb.jpg
```

### Auto-Select Most Representative Frame (`thumbnail` filter)
```bash
ffmpeg -y -i input.mp4 -vf "thumbnail=100,scale=1280:-1" -frames:v 1 -q:v 2 best_thumb.jpg
```

### Extract Scene-Change Frames
```bash
ffmpeg -y -i input.mp4 \
  -vf "select='gt(scene,0.35)',scale=960:-1" \
  -vsync vfr -q:v 2 "scene_%03d.jpg"
```
