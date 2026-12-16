---
name: ffmpeg-video-editor
description: "Core FFmpeg commands and parameters for editing, trimming, cropping, scaling, overlaying, compressing, and converting video assets."
---

# FFmpeg Video Editor

Use this skill when you need to perform programmatic video processing, editing, or conversion tasks using the FFmpeg CLI.

## Common Command Presets

### 1. Trim Video
Cut a video from a start timestamp (`-ss`) to a specific duration (`-t`) or end timestamp (`-to`).
- *Fast trim (input seeking)*: `ffmpeg -ss 00:01:00 -i input.mp4 -to 00:02:00 -c copy output.mp4`
- *Accurate trim (output seeking)*: `ffmpeg -i input.mp4 -ss 00:01:00 -t 30 -c:v libx264 -crf 23 -c:a aac output.mp4`

### 2. Compress Video (H.264/AAC)
Reduce video file size while preserving high quality.
- `ffmpeg -i input.mp4 -vcodec libx264 -crf 28 -preset medium -acodec aac -b:a 128k output.mp4`
- *Note*: CRF (Constant Rate Factor) values between `18-28` are recommended (lower is higher quality).

### 3. Scale & Crop Video
Resize a video or extract a bounding box.
- *Scale to 720p*: `ffmpeg -i input.mp4 -vf scale=-1:720 -c:v libx264 -crf 23 output.mp4`
- *Crop to square (1:1)*: `ffmpeg -i input.mp4 -vf "crop=out_w=in_h:out_h=in_h" -c:v libx264 -crf 23 output.mp4`

### 4. Extract Audio
Save the audio track from a video file.
- `ffmpeg -i input.mp4 -vn -acodec libmp3lame -aq 2 output.mp3`
