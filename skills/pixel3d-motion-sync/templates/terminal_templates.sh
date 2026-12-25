#!/usr/bin/env bash
# ==============================================================================
# Pixel-3D Motion Sync v3 — Terminal Command Templates (Reference Cookbook)
# เลือกคัดลอกไปรันทีละบล็อกตามงานที่ต้องการ (ไม่ควรรันทั้งไฟล์รวดเดียว)
# ==============================================================================

# ------------------------------------------------------------------------------
# 1) ตรวจสอบเครื่องมือที่จำเป็น (Environment Check)
# ------------------------------------------------------------------------------
node -v && npm -v
ffmpeg -version | head -n 1
npx playwright --version || (npm i -D playwright && npx playwright install chromium)

# ------------------------------------------------------------------------------
# 2) แคปเฟรม PNG อัตโนมัติ (อ่าน width/height/fps/duration จาก window.getMeta())
# ------------------------------------------------------------------------------
node scripts/capture_frames.mjs templates/scene_template.html frames

# หรือระบุ fps และ duration เอง (เช่น ทดสอบเร็ว 6 วินาที = 180 เฟรม)
node scripts/capture_frames.mjs templates/scene_template.html frames_test 30 6

# ------------------------------------------------------------------------------
# 3) สร้าง Contact Sheet (3x2) เพื่อตรวจคีย์เฟรมทั้ง 6 จังหวะในรูปเดียว
# ------------------------------------------------------------------------------
ffmpeg -y -i frames/frame_%04d.png \
  -vf "select='not(mod(n\,90))',scale=360:640:flags=neighbor,tile=3x2" \
  -frames:v 1 contact_sheet.png

# ------------------------------------------------------------------------------
# 4) รวมเฟรม PNG -> MP4 แนวตั้ง 1080x1920 @ 30fps (ไม่มีเสียง)
# ------------------------------------------------------------------------------
ffmpeg -y -framerate 30 -i frames/frame_%04d.png \
  -vf "scale=1080:1920:flags=neighbor" \
  -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p \
  output_silent.mp4

# ------------------------------------------------------------------------------
# 5) รวมเฟรม PNG + เพลง/SFX แบบ Beat-Sync (Fade out ตอนจบ 2 วินาที)
# ------------------------------------------------------------------------------
DURATION=60
FADE_START=58
ffmpeg -y -framerate 30 -i frames/frame_%04d.png -i assets/bgm.mp3 \
  -vf "scale=1080:1920:flags=neighbor" \
  -af "afade=t=out:st=${FADE_START}:d=2" \
  -c:v libx264 -crf 18 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -t "${DURATION}" \
  output_with_music.mp4

# ------------------------------------------------------------------------------
# 6) มิกซ์เพลง + เสียง SFX + เอฟเฟกต์ Pitch Drop (เสียงทุ้มลงแบบ Slow-Mo)
# ------------------------------------------------------------------------------
ffmpeg -y -i assets/engine_sfx.wav -t 6 \
  -af "asetrate=44100*0.5,aresample=44100" \
  assets/engine_slowmo.wav

ffmpeg -y -framerate 30 -i frames/frame_%04d.png \
  -i assets/bgm.mp3 \
  -i assets/engine_sfx.wav \
  -i assets/engine_slowmo.wav \
  -filter_complex "\
    [0:v]scale=1080:1920:flags=neighbor[v]; \
    [1:a]volume=0.35[bgm]; \
    [2:a]volume=0.90[hook]; \
    [3:a]adelay=5000|5000,volume=1.0[slow]; \
    [bgm][hook][slow]amix=inputs=3:duration=first:normalize=0[aout]" \
  -map "[v]" -map "[aout]" \
  -c:v libx264 -crf 18 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -shortest \
  output_master.mp4

# ------------------------------------------------------------------------------
# 7) ส่งออก GIF ตัวอย่างขนาดเล็ก (Pixel-perfect ด้วย palettegen/paletteuse)
# ------------------------------------------------------------------------------
ffmpeg -y -framerate 15 -i frames_test/frame_%04d.png \
  -vf "scale=270:480:flags=neighbor,split[s0][s1];[s0]palettegen=max_colors=32[p];[s1][p]paletteuse=dither=none" \
  preview.gif

# ------------------------------------------------------------------------------
# 8) แปลงวิดีโอจริงทั่วไป -> สไตล์ Pixel Art 9:16 (Post-Processing)
# ------------------------------------------------------------------------------
ffmpeg -y -i input_real.mp4 \
  -vf "scale=270:480:force_original_aspect_ratio=increase,crop=270:480,split[s0][s1];[s0]palettegen=max_colors=24[p];[s1][p]paletteuse=dither=bayer:bayer_scale=3,scale=1080:1920:flags=neighbor" \
  -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a copy \
  output_pixelated.mp4

# ------------------------------------------------------------------------------
# 9) Upscale โฟลเดอร์เฟรม -> 1080x1920 แยกเป็น PNG สำหรับนำเข้า CapCut
# ------------------------------------------------------------------------------
mkdir -p frames_1080
ffmpeg -y -i frames/frame_%04d.png \
  -vf "scale=1080:1920:flags=neighbor" \
  frames_1080/frame_%04d.png

# ------------------------------------------------------------------------------
# 10) ล้างไฟล์เฟรมชั่วคราวหลังเรนเดอร์เสร็จ
# ------------------------------------------------------------------------------
# rm -rf frames frames_test frames_1080
