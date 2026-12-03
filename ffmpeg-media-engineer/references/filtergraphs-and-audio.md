# Complex Filtergraphs (`-filter_complex`) & Audio Normalization

## 1. Aspect-Ratio-Preserving Scaling & Letterbox/Pillarbox Padding

Fit any source into exact `1920x1080` without stretching or odd-dimension errors:

```bash
ffmpeg -y -i input.mp4 \
  -vf "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2:black,setsar=1" \
  -c:v libx264 -pix_fmt yuv420p -c:a copy \
  output_1080p.mp4
```

---

## 2. Overlays & Watermarks (With Opacity)

Place a PNG watermark at bottom-right (`20px` margin) at `70%` opacity:

```bash
ffmpeg -y -i video.mp4 -i logo.png \
  -filter_complex "[1:v]format=rgba,colorchannelmixer=aa=0.7,scale=180:-1[wm];[0:v][wm]overlay=W-w-20:H-h-20" \
  -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a copy \
  watermarked.mp4
```

---

## 3. Trimming & Concatenation Without Black Frames or Desync

### Frame-Accurate Trim (Zero Black Frames)
Put `-ss` before `-i` for fast coarse seek, then re-encode cleanly with reset timestamps:
```bash
ffmpeg -y -ss 00:01:15.500 -to 00:01:45.000 -i input.mp4 \
  -c:v libx264 -crf 20 -pix_fmt yuv420p \
  -c:a aac -b:a 160k -avoid_negative_ts make_zero \
  clip.mp4
```

### Concatenate Identical Streams (`concat` Demuxer, Zero Re-encoding)
```bash
# files.txt:
# file '/abs/path/part1.mp4'
# file '/abs/path/part2.mp4'
ffmpeg -y -f concat -safe 0 -i files.txt -c copy -movflags +faststart merged.mp4
```

### Concatenate Mixed Resolutions/Codecs (`concat` Filter + PTS Reset)
Normalize resolution, SAR, pixel format, and sample rate before `[concat]`:
```bash
ffmpeg -y -i clip1.mp4 -i clip2.mov \
  -filter_complex "
    [0:v]scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30,format=yuv420p,setpts=PTS-STARTPTS[v0];
    [0:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,asetpts=PTS-STARTPTS[a0];
    [1:v]scale=1280:720:force_original_aspect_ratio=decrease,pad=1280:720:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30,format=yuv420p,setpts=PTS-STARTPTS[v1];
    [1:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,asetpts=PTS-STARTPTS[a1];
    [v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]
  " \
  -map "[v]" -map "[a]" -c:v libx264 -crf 21 -c:a aac -b:a 160k -movflags +faststart \
  concat_safe.mp4
```

---

## 4. Grid Layouts (`xstack`)

Arrange 4 inputs into a `2x2` `1280x720` grid:
```bash
ffmpeg -y -i a.mp4 -i b.mp4 -i c.mp4 -i d.mp4 \
  -filter_complex "
    [0:v]scale=640:360,setsar=1[v0];
    [1:v]scale=640:360,setsar=1[v1];
    [2:v]scale=640:360,setsar=1[v2];
    [3:v]scale=640:360,setsar=1[v3];
    [v0][v1][v2][v3]xstack=inputs=4:layout=0_0|w0_0|0_h0|w0_h0[v]
  " \
  -map "[v]" -c:v libx264 -pix_fmt yuv420p -shortest grid.mp4
```

---

## 5. Subtitle Burn-In

Escape colons/backslashes in Windows or complex paths, or keep `.srt`/`.ass` in the current working directory:
```bash
ffmpeg -y -i input.mp4 \
  -vf "subtitles=captions.srt:force_style='FontSize=22,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2'" \
  -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a copy \
  burned.mp4
```

---

## 6. Audio Loudness Normalization (EBU R128 `loudnorm`)

### Single-Pass (Fast Streaming Target: `-14 LUFS`, `-1.0 dBTP`)
```bash
ffmpeg -y -i input.mp4 \
  -c:v copy \
  -af "loudnorm=I=-14:TP=-1.0:LRA=11" \
  -c:a aac -b:a 192k \
  normalized.mp4
```

### Two-Pass (Broadcast-Accurate Linear Normalization)
1. Pass 1 (`print_format=json`):
   ```bash
   ffmpeg -i input.mp4 -af "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json" -f null -
   ```
2. Pass 2 (plug measured `input_i`, `input_tp`, `input_lra`, `input_thresh`, `target_offset`):
   ```bash
   ffmpeg -y -i input.mp4 -c:v copy \
     -af "loudnorm=I=-16:TP=-1.5:LRA=11:measured_I=-23.4:measured_TP=-3.1:measured_LRA=6.2:measured_thresh=-33.8:offset=0.3:linear=true" \
     -c:a aac -b:a 192k normalized_2pass.mp4
   ```
