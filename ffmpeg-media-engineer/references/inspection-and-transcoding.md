# Source Inspection (`ffprobe`) & Web/Streaming Transcoding

## 1. Inspection First (`ffprobe`)

Always inspect streams before choosing codecs or filters:

```bash
# Full human-readable JSON of streams and format metadata
ffprobe -v error -show_format -show_streams -of json input.mp4

# Compact one-line summary for scripts (video codec, pix_fmt, WxH, fps, audio codec, duration)
ffprobe -v error -select_streams v:0 \
  -show_entries stream=codec_name,pix_fmt,width,height,r_frame_rate,avg_frame_rate,display_aspect_ratio \
  -show_entries format=duration,bit_rate \
  -of default=noprint_wrappers=1 input.mp4
```

### When to Use `-c copy` (Skip Re-encoding)
- **Container swap only** (e.g., `.mkv`/`.mov` -> `.mp4` where video is already H.264 `yuv420p` and audio is AAC):
  ```bash
  ffmpeg -y -i input.mkv -c copy -movflags +faststart output.mp4
  ```
- **Audio strip / audio-only extract:**
  ```bash
  ffmpeg -y -i input.mp4 -c:v copy -an muted.mp4
  ffmpeg -y -i input.mp4 -vn -c:a copy audio.m4a
  ```

---

## 2. Modern Web & Streaming Transcoding Profiles

### H.264 / AVC (Universal Web Compatibility)
```bash
ffmpeg -y -i input.mov \
  -c:v libx264 -preset medium -crf 21 -profile:v high -level:v 4.1 \
  -pix_fmt yuv420p -vf "scale='min(1920,iw)':-2" \
  -c:a aac -b:a 160k -ac 2 -ar 48000 \
  -movflags +faststart \
  output_h264.mp4
```

### H.265 / HEVC (Safari/Apple & High-Efficiency MP4)
Always add `-tag:v hvc1` so Apple devices and Safari recognize the stream:
```bash
ffmpeg -y -i input.mov \
  -c:v libx265 -preset medium -crf 24 -tag:v hvc1 \
  -pix_fmt yuv420p -vf "scale='min(1920,iw)':-2" \
  -c:a aac -b:a 128k -ac 2 \
  -movflags +faststart \
  output_hevc.mp4
```

### VP9 + Opus (WebM Open Web Streaming)
Use `-b:v 0 -crf <q>` with 2-pass encoding for optimal VP9 bitrate efficiency:
```bash
ffmpeg -y -i input.mp4 -c:v libvpx-vp9 -b:v 0 -crf 31 -pass 1 -an -f null /dev/null && \
ffmpeg -y -i input.mp4 -c:v libvpx-vp9 -b:v 0 -crf 31 -pass 2 -row-mt 1 \
  -c:a libopus -b:a 128k \
  output_vp9.webm
```

### AV1 (`libsvtav1` — Next-Gen Streaming)
```bash
ffmpeg -y -i input.mp4 \
  -c:v libsvtav1 -preset 6 -crf 30 -g 240 \
  -pix_fmt yuv420p \
  -c:a libopus -b:a 128k \
  output_av1.mp4
```
