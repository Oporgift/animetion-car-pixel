# Pixel-3D Motion & Audio-Sync Skill (v3 — Full Production Pack)

แพ็กเกจ Skill ฉบับสมบูรณ์สำหรับ **Claude Code** และ **Antigravity** เพื่อสร้างวิดีโออธิบายกลไกแนวตั้ง 9:16 สไตล์ **3D Low-Poly + Pixel Art** ระดับเดียวกับคลิปไวรัลอธิบายเครื่องยนต์ F1 V8

## อัปเกรดใหม่ใน v3 (ครบทั้ง 6 จุดสำคัญ)
1. **Toon Shading + Pixel Silhouette Outline + Bayer Dither:** แสงเงาแยกชั้นแบบ Cel-shaded คมกริบ, เส้นขอบดำรอบวัตถุ (Inverted-Hull) และเอฟเฟกต์จางหายแบบจุดตารางหมากรุก (4×4 Bayer Dither) เพื่อเปิดโชว์กลไกข้างใน
2. **Dual Camera (3D + 2D Orthographic Cutaway) & Particles:** สลับมุมกล้องผ่าข้าง 2D อธิบายการทำงานภายใน พร้อมระบบอนุภาคพิกเซล (ลม/เปลวไฟจุดระเบิด)
3. **Visual Storytelling FX:** แสงวาบจังหวะจุดระเบิด (Firing Pulse), วงคลื่นเสียง 3D (Acoustic Wave Rings) และเส้นสปีดฉากหลัง
4. **Pixel HUD ครบชุด + SVG Leader Lines:** แถบไฟ LED RPM Shift Lights, มาตรวัด G-Force แนวตั้ง, กราฟ Frequency Spectrum (`10 HZ – 2,500 HZ`), ข้อความพิมพ์ทีละตัว (Typewriter) และเส้นชี้หักศอก SVG พร้อมจุดยึดชิ้นส่วน
5. **Shared Telemetry Curve (`getTelemetry(t)`):** เส้นโค้งข้อมูลกลางตัวเดียวคุมทั้งรอบเครื่อง, เกียร์, แสงวาบ, กราฟเสียง และแรงสั่นกล้องให้ซิงก์กัน 100%
6. **แก้บั๊ก `capture_frames.mjs`:** อ่านค่า `width`, `height`, `duration`, `fps` จาก `window.getMeta()` อัตโนมัติ รองรับทั้ง `360×640` (Sharp) และ `270×480` (Retro) ไม่มีอาการครอปภาพ

## วิธีติดตั้ง
แตกไฟล์ zip นี้ไปวางที่โฟลเดอร์ Skills ของเครื่องคุณ:
- **Claude Code (Global):** `~/.claude/skills/pixel3d-motion-sync/`
- **Antigravity (Global):** `~/.gemini/config/skills/pixel3d-motion-sync/`
- **เฉพาะโปรเจกต์:** `.claude/skills/pixel3d-motion-sync/` หรือ `.agents/skills/pixel3d-motion-sync/`

## โครงสร้างไฟล์ (v3)
- `SKILL.md` — คู่มือหลักและกติกาทั้งหมดสำหรับ Agent
- `references/shader_and_fx_guide.md` — สูตร Shader & FX (Bayer Dither, Toon Banding, Outline, Particles, Acoustic Rings)
- `references/storyboard_template.json` — แม่แบบโครงสร้าง 6 จังหวะ
- `references/examples_timelines.json` — ตัวอย่างไทม์ไลน์จริง 3 เรื่อง (F1 V8, Wankel Rotary, Watch Escapement)
- `references/color_palettes.json` — ชุดสี 16-bit 3 โทน
- `references/agent_prompt_examples.md` — ตัวอย่างคำสั่ง Prompt 4 รูปแบบ
- `templates/scene_template.html` — แม่แบบ Three.js ฉบับเต็ม v3 (เปิดดูในเบราว์เซอร์ได้ทันที + พร้อมให้ Agent แก้ต่อ)
- `templates/terminal_templates.sh` — รวมคำสั่ง Terminal 10 รูปแบบ (เช็กเครื่องมือ, แคปเฟรม, Contact Sheet, Slow-Mo Pitch Drop, MP4, GIF)
- `scripts/capture_frames.mjs` — สคริปต์ Playwright แคปเฟรมอัตโนมัติตาม `window.getMeta()`
- `scripts/render_frames.sh` — สคริปต์ FFmpeg รวมเฟรมเป็น MP4 `1080×1920` แบบ Nearest Neighbor
