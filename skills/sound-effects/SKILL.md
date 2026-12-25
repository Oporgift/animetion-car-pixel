---
name: sound-effects
description: ใส่เสียงเอฟเฟกต์ (SFX) ลงคลิปสั้นตามจังหวะกราฟิก/คำพูด - pop, whoosh, ding, cash, boom, fail, tick, swish, riser, click สังเคราะห์ด้วย ffmpeg เอง (ไม่มีลิขสิทธิ์ ไม่ต้องดาวน์โหลด) Use when the user says ใส่เสียงเอฟเฟกต์, ใส่ SFX, sound effect, เสียงประกอบ, เสียงเด้ง, เสียงวูบ, or asks for SFX together with a short-cut-editor / reel edit.
---

# Sound Effects (SFX) Skill

ใส่เสียงเอฟเฟกต์ให้คลิปที่ตัดเสร็จแล้ว โดยวางเสียงให้ตรงกับจังหวะที่กราฟิกเด้งขึ้นหรือคำสำคัญที่พูด ภาพไม่ถูกเรนเดอร์ใหม่ (`-c:v copy`)

## Files
- `scripts/make_sfx.sh [OUT_DIR]`: สร้างคลังเสียงไว้ที่ `library/` (ถ้ายังไม่มีไฟล์ ให้รันก่อน ใช้เวลาไม่กี่วินาที)
- `scripts/mix_sfx.py INPUT.mp4 CUES.json OUTPUT.mp4 [--sfx-gain 0.5]`: มิกซ์เสียงตาม cue list

## Sound library → ใช้ตอนไหน
| sfx | ใช้กับ |
|---|---|
| `pop` | คีย์เวิร์ด/ซับเด้งขึ้น (ใช้บ่อยสุด) |
| `whoosh` | การ์ด/ภาพสไลด์เข้า, เปลี่ยนช่วง |
| `swish` | punch-in zoom, คัตเร็ว |
| `ding` | ตัวเลขดี, ชนะ, สรุปผลบวก |
| `cash` | เงิน, ซื้อหุ้น, ยอดรวม, กำไร |
| `boom` | reveal ใหญ่, ภาพพอร์ต/ผลลัพธ์สุดท้าย |
| `fail` | แพ้, ข่าวร้าย, ขาดทุน |
| `tick` / `click` | รายการที่ขึ้นทีละบรรทัด |
| `riser` | สร้างลุ้นก่อน reveal (วางให้จบตรงจุด reveal: t = reveal - 1.5) |

## Workflow
1. ถ้า `~/.claude/skills/sound-effects/library/` ยังว่าง ให้รัน `scripts/make_sfx.sh`
2. เอาเวลาของ cue มาจากไทม์ไลน์ overlay ที่มีอยู่แล้ว (เช่น list `TL` ใน `compose.py` ของงาน short-cut-editor ซึ่งใช้ start time ของแต่ละ asset) หรือจาก word timestamps ของ Whisper
3. เขียน `sfx_cues.json` เช่น
   ```json
   [{"t": 1.60, "sfx": "pop"}, {"t": 7.32, "sfx": "whoosh"}, {"t": 10.20, "sfx": "fail", "gain": 0.7},
    {"t": 32.60, "sfx": "cash"}, {"t": 33.92, "sfx": "boom", "gain": 0.8}]
   ```
4. รัน `python3 ~/.claude/skills/sound-effects/scripts/mix_sfx.py <final>.mp4 sfx_cues.json <final>_sfx.mp4`
5. QA: ฟังว่าเสียงไม่กลบเสียงพูด (ค่าเริ่มต้น `--sfx-gain 0.5` ถ้าดังไปลดเหลือ 0.3–0.4) ไม่ใส่ถี่เกิน (ห่างกันอย่างน้อย ~0.4 วิ ยกเว้น tick ที่ไล่รายการ) และเก็บไฟล์ต้นฉบับไว้ ไม่เขียนทับ

## Rules
- 1 กราฟิก = ไม่เกิน 1 เสียง และไม่ต้องใส่ทุกอัน: เลือกเฉพาะจุดเน้น ราว 8–15 cue ต่อคลิป 30–40 วิ
- ห้ามดาวน์โหลดเสียงหรือใช้เพลงที่มีลิขสิทธิ์ ถ้าผู้ใช้ให้ไฟล์เสียงมาเอง ใส่ path ของไฟล์ใน `"sfx"` ได้เลย
