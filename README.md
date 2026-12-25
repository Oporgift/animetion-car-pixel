# Animation Skills Pack (30 Complete AI Animation Skills)

ชุด **AI Agent Skills ฉบับสมบูรณ์ (30 Skills)** พร้อม Runtime กลาง (`pixel_engine/`, `sfx/`, `fonts/`, `kit/`) สำหรับสร้างวิดีโอแอนิเมชัน 2D / 3D / Pixel Art / Motion Graphics / Explainer Reels / Retro Game Cutscenes ด้วยโค้ด 100% — **ติดตั้งครั้งเดียว แล้วเพียงแค่พิมพ์บอก AI ว่าอยากได้แอนิเมชันแบบไหน**

รองรับ **Antigravity (`~/.gemini/config/skills`)**, **Claude Code (`~/.claude/skills`)**, และ **Agents (`~/.agents/skills`)**

---

## Quick Start (ติดตั้งใน 1 คำสั่ง)

### ข้อกำหนดเบื้องต้น (Prerequisites)
- **FFmpeg** (`brew install ffmpeg`)
- **Node.js 18+** (`brew install node`)
- **Python 3.10+**
- **Google Chrome** (สำหรับ `pixel3d-motion-sync`)

### ขั้นตอนติดตั้ง
```bash
git clone https://github.com/Oporgift/animetion-car-pixel.git animetion-car-pixel
cd animetion-car-pixel

# 1) ติดตั้งครบชุด: ลิงก์ Skill ทั้ง 30 ตัว + สร้าง Python .venv + ตั้งค่า kit/ (Three.js & Playwright)
chmod +x install.sh
./install.sh --full

# (ทางเลือก) หากต้องการใช้ Remotion 39 Styles เพิ่มเติม:
./install.sh --remotion
```

หรือหากต้องการลิงก์เฉพาะเครื่องมือที่ใช้:
```bash
./install.sh --antigravity   # ลิงก์เข้า ~/.gemini/config/skills เท่านั้น
./install.sh --claude        # ลิงก์เข้า ~/.claude/skills เท่านั้น
./install.sh --python        # ติดตั้งเฉพาะ Python .venv + requirements.txt
./install.sh --kit           # ติดตั้งเฉพาะ kit/ (Three.js + Playwright)
./install.sh --dry-run       # ทดสอบดูก่อนโดยยังไม่แก้ไขไฟล์จริง
```

---

## รายการ Skill ทั้งหมด (30 Skills)

### 1. 3D & 2D Pixel-Art Engineering / Thai Explainer Suite (5 Skills)
ชุดหลักสำหรับสร้างคลิปอธิบายกลไก วิทยาศาสตร์ และวิศวกรรมแนวตั้ง 9:16 พร้อมฟอนต์ไทยพิกเซลคมชัด 1-bit และเสียงเครื่องยนต์ซิงก์ตามการเคลื่อนไหว

| Skill | จุดเด่น | ตัวอย่างคำสั่งที่พิมพ์บอก AI |
|---|---|---|
| [`pixel3d-motion-sync`](skills/pixel3d-motion-sync/SKILL.md) | 3D Pixel-Art (Three.js + Chrome) ผิวโลหะขัดเงา เส้นขอบดำ Bayer Dither Cutaway + Thai HUD + เสียงซิงก์ภาพ | *"สร้างคลิป 3D pixel-art อธิบายกลไกนาฬิกากลไก ซิงก์เสียงพากย์นี้"* |
| [`pixel-engine`](skills/pixel-engine/SKILL.md) | 2D Pixel-Art Engineering (`270×480` → `1080×1920` nearest-neighbor) ด้วย Python + Kinematics + Pyxel | *"สร้างคลิป 2D pixel-art อธิบายเครื่องยนต์ 4 จังหวะแบบมี RPM gauge"* |
| [`thai-pixel-font`](skills/thai-pixel-font/SKILL.md) | เรนเดอร์ฟอนต์ไทย 1-bit คมกริบด้วย HarfBuzz + FreeType ไม่มีสระ/วรรณยุกต์ซ้อนทับหรือเบลอ | *"ใส่คำบรรยายและป้ายชี้ภาษาไทยพิกเซลคมๆ ลงบนคลิปนี้"* |
| [`sound-design`](skills/sound-design/SKILL.md) | สังเคราะห์เสียงเครื่องยนต์ตามการซูม, จังหวะดนตรี, Whoosh/Riser/Impact และมาสเตอร์ `-14 LUFS` | *"ใส่เสียงเครื่องยนต์ที่ดังขึ้นตอนซูมเข้า พร้อม whoosh และมาสเตอร์ -14 LUFS"* |
| [`8bit-engineering-explainer`](skills/8bit-engineering-explainer/SKILL.md) | แอนิเมชันอธิบายวิศวกรรมแนวตั้งสไตล์ 8-bit 3D Low-Poly + Bayer Dither + Remotion HUD | *"ทำคลิป 8-bit engineering explainer อธิบายการทำงานของจรวด Tomahawk"* |

---

### 2. Procedural 3D, 2D & Cinematic Style Reels (17 Skills)
สร้างคลิปแอนิเมชันหลากหลายสไตล์ทันทีจากโค้ด (Three.js / Shaders / Canvas / Playwright) ใช้ร่วมกับ `kit/`

| Skill | สไตล์ภาพ | ตัวอย่างคำสั่งที่พิมพ์บอก AI |
|---|---|---|
| [`anthropic`](skills/anthropic/SKILL.md) | ฟิล์มภาพยนตร์สไตล์ Anthropic "Locked Horizon" ตัดข้ามหลายโลกบนเส้นขอบฟ้าเดียวด้วย Shader | *"ทำแอนิเมชันสไตล์ Anthropic locked horizon จากทะเลทรายสู่ดาวอังคาร"* |
| [`breakdown`](skills/breakdown/SKILL.md) | 3D Exploded-View แยกชิ้นส่วนอุปกรณ์ทีละชั้นพร้อมเส้นชี้และป้ายชื่อ | *"ทำ 3D exploded-view แยกชิ้นส่วนสมาร์ทโฟนพร้อมป้ายชื่อ"* |
| [`dan-koe`](skills/dan-koe/SKILL.md) | กราฟิกเส้นขาว-ดำมินิมอลแบบ Dan Koe (จุดขาวแตกแขนงเป็นต้นไม้ + คลื่นแสง) | *"ทำแอนิเมชันขาวดำสไตล์ Dan Koe เรื่องการตัดสินใจที่ทบต้น"* |
| [`graph`](skills/graph/SKILL.md) | กราฟเส้นมินิมอลที่วาดตัวเองพร้อมตัวเลขนับขึ้นอย่างลื่นไหล | *"ทำกราฟเส้นแอนิเมชันนับจาก 0 ถึง 100K"* |
| [`kurzgesagt`](skills/kurzgesagt/SKILL.md) | เวกเตอร์แบนสไตล์ Kurzgesagt อวกาศ ดาวเคราะห์ แสงเงา และป้ายกำกับ | *"ทำแอนิเมชันสไตล์ Kurzgesagt เทียบขนาดดาวเคราะห์ในระบบสุริยะ"* |
| [`low-poly`](skills/low-poly/SKILL.md) | 3D ยุค PS1/N64 โพลีกอนต่ำ พิกเซลหยาบ Vertices สั่น ซับเหลืองขอบดำ | *"ทำคลิป low-poly สไตล์ PS1 ฉากหมาเฝ้ารอที่สถานีรถไฟกลางหิมะ"* |
| [`map-route`](skills/map-route/SKILL.md) | แผนที่เมือง 3D วาดเส้นทางจาก A ไป B พร้อมกล้องตาม, หมุดปัก และการ์ด ETA | *"ทำแผนที่ 3D วาดเส้นทางเดินทางจากกรุงเทพไปเชียงใหม่"* |
| [`minecraft`](skills/minecraft/SKILL.md) | แอนิเมชัน Voxel บล็อกต่อบล็อกสไตล์ Minecraft (Three.js) | *"ทำแอนิเมชันสไตล์ Minecraft สร้างกระท่อมทีละบล็อกบนเนินหญ้า"* |
| [`minimalistic-graphics`](skills/minimalistic-graphics/SKILL.md) | ลายเส้นขาว-ดำมินิมอล ขั้นบันไดยกตัว จุดขาวกระโดดขึ้น และวงโคจร | *"ทำกราฟิกขาวดำมินิมอลเรื่องการพัฒนาตัวเองวันละ 1%"* |
| [`ps2`](skills/ps2/SKILL.md) | ฉากเกมยุค PlayStation 2 (2001–2005) พร้อมเรดาร์ ดาวตำรวจ และ HUD | *"ทำฉากไล่ล่าสไตล์เกม PS2 พร้อมข้อความ MISSION PASSED"* |
| [`ps2-story`](skills/ps2-story/SKILL.md) | คลิปเล่าเรื่องหลายฉากสไตล์เกม PS2 (15–90 วิ) รองรับเสียงพากย์และ HUD ไทย/อังกฤษ | *"ทำคลิปเล่าเรื่องหลายฉากสไตล์ PS2 ยาว 45 วินาที พร้อมซับไทย"* |
| [`roblox`](skills/roblox/SKILL.md) | แอนิเมชัน 3D ตัวละครทรงบล็อกสไตล์ Roblox ในห้องสีสดใสพร้อมซับคำเดียว | *"ทำแอนิเมชันสไตล์ Roblox เรื่อง The Floor is Lava ในห้องเรียน"* |
| [`sims`](skills/sims/SKILL.md) | ฉากบ้านผ่าผนังมุมสูงสไตล์เกม The Sims ยุค 2004 พร้อมคริสตัลและแถบความต้องการ | *"ทำคลิปสไตล์ The Sims ฉากทำขนมปังปิ้งไหม้จนคริสตัลเปลี่ยนเป็นสีแดง"* |
| [`stick-figure`](skills/stick-figure/SKILL.md) | แอนิเมชันมนุษย์ก้างปลา (Stick Figure) 9:16 พร้อมซับ 1–2 คำ ซิงก์เสียงพากย์ | *"ทำคลิป stick-figure อธิบายว่าเกิดอะไรขึ้นถ้าโลกหยุดหมุน 1 วินาที"* |
| [`vox`](skills/vox/SKILL.md) | แอนิเมชันคอลลาจกระดาษตัดแปะ + แผนที่ + ไฮไลต์สไตล์ Vox Stop-Motion | *"ทำคลิปสไตล์ Vox paper-collage อธิบายว่าทำไมเครื่องบินไม่บินผ่านทิเบต"* |
| [`zach-d-films`](skills/zach-d-films/SKILL.md) | แอนิเมชัน 3D การ์ตูนแนว "What If" สไตล์ Zack D. Films มีสโลว์โมชันและคลื่นแรงกระแทก | *"ทำคลิป 3D สไตล์ Zack D. Films เรื่องเสื้อเกราะกันกระสุนหยุดลูกธนูได้ไหม"* |
| [`zach-3d-films`](skills/zach-3d-films/SKILL.md) | คำสั่งทางลัด (`/zach-3d-films`) ที่เชื่อมต่อไปยังชุดเอนจิน `zach-d-films` | *"/zach-3d-films ถ้าตกลงมาจากเครื่องบินโดยไม่มีร่มชูชีพ"* |

---

### 3. Remotion & Multi-Style Code Animation Suite (5 Skills)
สร้าง Motion Graphics, วิดีโอความรู้ 60fps และแอนิเมชันกว่า 39 สไตล์ด้วย React + Remotion

| Skill | จุดเด่น | ตัวอย่างคำสั่งที่พิมพ์บอก AI |
|---|---|---|
| [`animation-styles`](skills/animation-styles/SKILL.md) | รวม **39 สไตล์แอนิเมชัน** วาดด้วยโค้ด Remotion ล้วน (Whiteboard, Chalkboard, Origami, Ukiyo-e, Claymation, Neon, RPG ฯลฯ) | *"ทำแอนิเมชันสไตล์ Ukiyo-e / Chalkboard / Pixel RPG ด้วย animation-styles"* |
| [`remotion-motion-graphics`](skills/remotion-motion-graphics/SKILL.md) | สร้าง Motion Graphics มืออาชีพ, Intro/Outro, โลโก้แอนิเมชัน และปรับงาน Remotion ให้ไม่ดูธรรมดา | *"สร้างคลิป Intro โลโก้และ Motion Graphics ระดับโปรด้วย Remotion"* |
| [`remotion-best-practices`](skills/remotion-best-practices/SKILL.md) | คลังกฎและแนวทางที่ดีที่สุดของ Remotion (3D, Audio, Captions, Charts, Lottie, Transitions ฯลฯ) | *(เรียกใช้อัตโนมัติเมื่อสร้างหรือแก้โค้ด Remotion)* |
| [`explainer-reel`](skills/explainer-reel/SKILL.md) | คลิปความรู้แนวตั้ง 9:16 (60fps) มีตัวละครผู้บรรยาย + ไดอะแกรมขยับตามเสียงพากย์ | *"ทำ explainer reel 9:16 อธิบายว่าดอกเบี้ยทบต้นทำงานยังไง"* |
| [`explainer-video`](skills/explainer-video/SKILL.md) | ระบบสร้างวิดีโออธิบายครบวงจรใน Remotion (ตัวละคร ฉาก เสียงพากย์ ดนตรี SFX และซับไตเติ้ล) | *"สร้างวิดีโอ explainer video ครบชุดเรื่องการทำงานของระบบภูมิคุ้มกัน"* |

---

### 4. Sound Effects, Game Audio & Interactive Pixel Visuals (3 Skills)

| Skill | จุดเด่น | ตัวอย่างคำสั่งที่พิมพ์บอก AI |
|---|---|---|
| [`sound-effects`](skills/sound-effects/SKILL.md) | คลังเสียง SFX ปลอดลิขสิทธิ์ 10 เสียง (`pop`, `whoosh`, `ding`, `boom`, `riser`, `click` ฯลฯ) + สคริปต์สังเคราะห์ด้วย FFmpeg | *"ใส่เสียง pop และ whoosh ตามจังหวะข้อความในคลิปนี้"* |
| [`genny`](skills/genny/SKILL.md) | สังเคราะห์เสียงเกมและดนตรีประกอบ `.wav` ด้วย `genny` CLI จากคำสั่งอิสระ | *"สร้างเสียงเอฟเฟกต์แจ้งเตือนสไตล์เกม 5 แบบด้วย genny"* |
| [`hand-pixel-tree`](skills/hand-pixel-tree/SKILL.md) | สร้างเว็บแอปแอนิเมชัน Pixel/ASCII Art ควบคุมด้วยท่าทางมือผ่านกล้องเว็บแคม (MediaPipe Hands) | *"สร้างเว็บแอนิเมชัน pixel art ที่ขยับตามท่ามือผ่านกล้อง"* |

---

## โครงสร้างโปรเจกต์ (Repository Structure)

```text
.
├── README.md                  # คู่มือหลักและสารบัญ Skill ทั้ง 30 ตัว
├── install.sh                 # สคริปต์ติดตั้งและลิงก์ Skill อัตโนมัติ
├── requirements.txt           # ไลบรารี Python สำหรับ pixel_engine / Thai font / sfx
├── .gitignore                 # กฎกันไฟล์แคช, .venv, node_modules และวิดีโอชั่วคราว
├── kit/                       # เอนจินกลางสำหรับ Three.js, Playwright, Fonts, anim.py, words.py, ps2kit.js
├── pixel_engine/              # เอนจิน Python 2D/HUD/Thai Font/Audio/FFmpeg Pipe Exporter
├── sfx/                       # เอนจินสังเคราะห์เสียง 48kHz & มาสเตอร์ BS.1770 (-14 LUFS)
├── fonts/                     # ฟอนต์พิกเซลภาษาไทย Open-Source (SIL OFL)
├── examples/                  # ตัวอย่างสคริปต์ Python pixel_engine ที่รันได้ทันที
└── skills/                    # โฟลเดอร์รวม 30 Animation Skills ฉบับสมบูรณ์
```

---

## ตัวแปรสภาพแวดล้อมเสริม (Optional Environment Variables)

สามารถตั้งค่าเพิ่มเติมได้ตามต้องการโดยไม่ต้องแก้โค้ดใน Skill:

| Variable | คำอธิบาย | ค่าเริ่มต้น |
|---|---|---|
| `FINAL_EXPORT_DIR` | โฟลเดอร์ปลายทางสำหรับก๊อปไฟล์ MP4 ที่เรนเดอร์เสร็จแล้วอัตโนมัติ | `<repo-root>/output/final` |
| `CHANNEL_LOGO` | พาธไปยังไฟล์ภาพโลโก้ช่อง (`.png`/`.jpg`) สำหรับมุมขวาบนใน `pixel3d-motion-sync` | หาไฟล์ `*logo*` ใน `<repo-root>` (ถ้าไม่มีจะข้ามอัตโนมัติ) |
| `CLIP_DIR` | โฟลเดอร์เก็บไฟล์โค้ดของแต่ละคลิป | `<repo-root>/clips` |
| `CHROME_PATH` | พาธของ Google Chrome/Chromium (กรณีไม่ได้ติดตั้งในตำแหน่งมาตรฐาน) | ตรวจหาอัตโนมัติ (macOS / Linux / Windows) |
| `ELEVENLABS_API_KEY` | คีย์สำหรับเสียงพากย์/SFX จาก ElevenLabs (เฉพาะเมื่อเลือกใช้โหมด ElevenLabs) | *(ไม่บังคับ — มีโหมดฟรี/ออฟไลน์ให้ครบ)* |

---

## หมายเหตุ & ลิขสิทธิ์ (Notes & Licenses)
- ฟอนต์ใน `fonts/` (`ChakraPetch-Bold.ttf`, `ChakraPetch-SemiBold.ttf`, `SyDiUme72x12.ttf`) ใช้สัญญาอนุญาต **SIL Open Font License (OFL)**
- โมดูลเสียง `sfx/` และ `sound-design` มีพื้นฐานจาก `whaleyxbt/claude-motion` (`MIT License`)
- ใน `skills/animation-styles/` ได้รวมภาพตัวอย่างเคลื่อนไหว (`media/thumbs/`) ไว้ครบ 39 สไตล์ และตัดวิดีโอตัวอย่างขนาดใหญ่ (`media/videos/`) ออกเพื่อให้ขนาด Repo เบาและโคลนได้เร็ว (สามารถเรนเดอร์ใหม่ได้ทุกเมื่อด้วย `npm run render`)
- ก่อน Push ขึ้น GitHub สามารถตรวจสอบไฟล์และทดสอบรัน `./install.sh --dry-run` ได้ทันที
