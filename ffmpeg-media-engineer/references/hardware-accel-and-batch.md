# Hardware Acceleration & Safe Batch Automation

## 1. Hardware Encoders with Software Fallbacks

Always detect available encoders (`ffmpeg -hide_banner -encoders`) before assuming hardware acceleration is present.

| Platform | Hardware Encoder | Quality / Rate Flag | Software Fallback |
|---|---|---|---|
| **macOS (Apple Silicon / Intel)** | `h264_videotoolbox` / `hevc_videotoolbox` | `-q:v 65` (0–100 scale, ~65 is crisp) or `-b:v 5M` | `libx264` / `libx265` (`-crf 21`) |
| **NVIDIA GPU (Linux / Windows)** | `h264_nvenc` / `hevc_nvenc` | `-rc vbr -cq 22 -preset p5` | `libx264` / `libx265` |
| **Linux Intel/AMD (VA-API)** | `h264_vaapi` / `hevc_vaapi` | `-vaapi_device /dev/dri/renderD128 -qp 22` | `libx264` / `libx265` |

### macOS VideoToolbox Example (HEVC with `hvc1` tag)
```bash
ffmpeg -y -i input.mov \
  -c:v hevc_videotoolbox -q:v 65 -tag:v hvc1 \
  -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart \
  output_hw.mp4
```

### NVIDIA NVENC Example
```bash
ffmpeg -y -i input.mov \
  -c:v h264_nvenc -preset p5 -rc vbr -cq 22 -b:v 0 \
  -pix_fmt yuv420p -c:a aac -b:a 160k -movflags +faststart \
  output_nvenc.mp4
```

### Linux VA-API Example
```bash
ffmpeg -y -vaapi_device /dev/dri/renderD128 -i input.mov \
  -vf "format=nv12,hwupload" \
  -c:v h264_vaapi -qp 22 \
  -c:a aac -b:a 160k -movflags +faststart \
  output_vaapi.mp4
```

---

## 2. Safe Bash Batch Processing Loop

**Critical Rules:**
1. Use `find ... -print0` + `while IFS= read -r -d '' file` so filenames with spaces, quotes, or newlines never break.
2. Always pass **`-nostdin`** to `ffmpeg` inside `while read` loops (otherwise `ffmpeg` consumes stdin and truncates filenames!).
3. Write to a `.tmp.mp4` file and `mv` on success so interrupted runs never leave corrupt partial files.
4. Probe encoder availability once at script startup and fall back cleanly to `libx264`.

```bash
#!/usr/bin/env bash
set -euo pipefail

SRC_DIR="${1:-.}"
OUT_DIR="${2:-./out}"
mkdir -p "$OUT_DIR"

if ffmpeg -hide_banner -encoders 2>/dev/null | grep -q "h264_videotoolbox"; then
  VENC=(-c:v h264_videotoolbox -q:v 68)
elif ffmpeg -hide_banner -encoders 2>/dev/null | grep -q "h264_nvenc"; then
  VENC=(-c:v h264_nvenc -preset p5 -rc vbr -cq 22 -b:v 0)
else
  VENC=(-c:v libx264 -preset medium -crf 21)
fi

while IFS= read -r -d '' file; do
  base="$(basename "${file%.*}")"
  out="$OUT_DIR/${base}.mp4"
  tmp="$OUT_DIR/.${base}.tmp.mp4"

  # Inspect first: skip already-web-ready H.264 yuv420p if desired, or transcode safely
  echo "Processing: $file -> $out"
  ffmpeg -nostdin -y -v error -stats -i "$file" \
    "${VENC[@]}" -pix_fmt yuv420p -vf "scale='min(1920,iw)':-2" \
    -c:a aac -b:a 160k -ac 2 -movflags +faststart \
    "$tmp"
  mv -f "$tmp" "$out"
done < <(find "$SRC_DIR" -maxdepth 1 -type f \( -iname "*.mov" -o -iname "*.mkv" -o -iname "*.mp4" \) -print0)
```

---

## 3. Safe Python `subprocess` Batch Pattern

```python
import json
import subprocess
from pathlib import Path


def probe_media(path: Path) -> dict:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    )
    return json.loads(res.stdout)


def transcode_web_mp4(src: Path, dst: Path) -> None:
    tmp = dst.with_name(f".{dst.stem}.tmp.mp4")
    cmd = [
        "ffmpeg", "-nostdin", "-y", "-v", "error", "-i", str(src),
        "-c:v", "libx264", "-preset", "medium", "-crf", "21",
        "-pix_fmt", "yuv420p", "-vf", "scale='min(1920,iw)':-2",
        "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
        str(tmp),
    ]
    subprocess.run(cmd, check=True)
    tmp.replace(dst)
```
