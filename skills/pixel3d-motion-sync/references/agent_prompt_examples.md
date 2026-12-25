# ตัวอย่าง Prompt สำหรับสั่ง Agent (Claude Code / Antigravity)

คัดลอกไปปรับชื่อกลไก, ความยาว, BPM และโทนสีได้ทันที

---

## 1. แบบมาตรฐานครบชุด v3 (Toon + Bayer Dither + Cutaway + Exploded + Spectrum)
> ใช้ skill `pixel3d-motion-sync` สร้างคลิปอธิบาย **[เครื่องยนต์โรตารี Wankel]** ความยาว **45 วินาที** จังหวะ **128 BPM** โทน `industrial_blueprint` โหมด `sharp` (`360x640`)
> - ทำตามโครงสร้าง 6 จังหวะจาก `references/examples_timelines.json` และสูตร FX ใน `references/shader_and_fx_guide.md`
> - ใช้ `templates/scene_template.html` เป็นฐาน (คง Toon shading, Bayer dither shell, 2D Cutaway, SVG Leader Lines และ Spectrum HUD)
> - แคปเฟรมด้วย `scripts/capture_frames.mjs` (อ่านขนาดจาก `window.getMeta()` อัตโนมัติ)
> - ทำ `contact_sheet.png` ตรวจภาพก่อน แล้วเรนเดอร์เป็น `output_wankel.mp4` (`1080x1920`, `30fps`, `flags=neighbor`)

## 2. แบบมีไฟล์เสียง/เพลงอยู่แล้ว (Beat-Sync + Slow-Mo Pitch Drop)
> ใช้ skill `pixel3d-motion-sync` สร้างคลิป **[กลไกเข็มนาฬิกา Escapement]** ความยาว **30 วินาที** จังหวะ **100 BPM** โทน `vintage_brass`
> - ใช้ไฟล์เสียง `assets/tick_music.wav` เป็นแทร็กหลัก
> - ช่วงวินาที 3–7 ให้ทำป้าย `SLOW-MO X1/10`, ใช้ Bayer Dither เปิดฝาครอบนาฬิกา และใช้สูตร FFmpeg slow-mo audio จาก `templates/terminal_templates.sh`

## 3. แบบทดสอบเร็ว 6 วินาที (Preview / Debug ก่อนเรนเดอร์เต็ม)
> ใช้ skill `pixel3d-motion-sync` สร้างต้นแบบฉาก **Cutaway + Exploded View** ของ **[Pin Tumbler Lock]** เฉพาะช่วง 0–6 วินาที
> - เรนเดอร์แค่ 180 เฟรม (`node scripts/capture_frames.mjs scene.html frames_test 30 6`)
> - ส่งออก `preview.gif` และ `contact_sheet.png` เพื่อเช็กมุมกล้อง แสงเงา และเส้นชี้ก่อนทำคลิปเต็ม

## 4. แบบ Export แยกเฟรมไปตัดต่อเพิ่มใน CapCut
> ใช้ skill `pixel3d-motion-sync` เรนเดอร์ฉาก **[Turbofan Jet Engine]** ออกมาเป็นโฟลเดอร์ `frames_1080/` ที่ขยายขนาดเป็น `1080x1920` ด้วย `Nearest Neighbor` แล้ว และส่งออก `silent_base.mp4` แบบไม่ใส่เสียงเพื่อนำไปใส่เสียงพากย์ ElevenLabs ใน CapCut ต่อ
