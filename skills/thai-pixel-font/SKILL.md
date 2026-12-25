---
name: thai-pixel-font
description: >-
  Render razor-sharp 1-bit Thai pixel typography for 9:16 pixel-art videos in
  Python (egn01/pixel_engine) using HarfBuzz OpenType shaping (uharfbuzz) +
  FreeType monochrome bitmaps (FT_LOAD_TARGET_MONO) with zero anti-aliasing blur
  and zero overlapping Thai vowels or tone marks.
---

# Thai Pixel Font Skill (`egn01/fonts` + `pixel_engine.font`)

Use this skill whenever adding Thai headlines, HUD gauges, 4-stroke tabs, or technical callout labels into `pixel_engine` (`270×480` → `1080×1920` nearest-neighbor).

## Installed Open-Source Thai Pixel Fonts (`egn01/fonts/`)
| Preset (`font_name`) | File | Native Size | Best Used For |
|---|---|---|---|
| `"sydi"` *(default for Thai)* | `SyDiUme72x12.ttf` (SIL OFL) | `12px` | Authentic 12px pixel-art subtitles, callout boxes, small HUD labels |
| `"chakra"` | `ChakraPetch-Bold.ttf` (SIL OFL) | `13px` | Bold angular mecha/engineering title cards, active tabs, `scale=2` impact words (`ตู้ม!`) |
| `"chakra_sm"` | `ChakraPetch-SemiBold.ttf` (SIL OFL) | `11px` | Compact secondary engineering text |

> **Adding Custom Thai Pixel Fonts**: Drop any `.ttf`/`.otf` (e.g. Pixellet, TA 8-Bit, ZoodHarit4Bit from f0nt.com) into `<repo-root>/fonts/` and pass its filename directly as `font_name="YourFont.ttf"` + `px_size=12` (or `14`/`16`).

## Usage Rules (Mandatory)
1. **Automatic Shaping**: `draw_text()` and all `hud.py` widgets automatically route any string containing Thai (`\u0E00–\u0E7F`) through `uharfbuzz` + `freetype.FT_LOAD_TARGET_MONO`, ensuring tone marks (`่ ้ ๊ ๋`) and vowels (`ิ ี ึ ื ั ุ ู`) stack properly without overlapping or blurring.
2. **Font Pairing Formula**:
   - **Title Card**: `font_name="chakra"`, `sub_font_name="sydi"`
   - **Callouts & Small Labels**: `font_name="sydi"`
   - **Impact Burst Words (`ตู้ม!`, `เร่งเครื่อง!`)**: `font_name="chakra"`, `scale=2`, `outline=PALETTE["ink"]`
   - **Pure Numbers / Telemetry (`2,400 RPM`, `X2`, `1 3 5 7 9`)**: omit `font_name` to keep the crisp built-in 5×7 retro arcade font.
3. **Avoid Missing Glyphs in `sydi`**: Do NOT use `•` (U+2022) in `SyDiUme72x12.ttf`; use `/`, `-`, `|`, or `:` instead.
4. **Thai Typewriter Reveal**: Pass `reveal=0.0..1.0` — the engine automatically groups Thai combining marks with their base consonant (`split_clusters`) so vowels and tone marks never appear detached.
5. **Visual QA**: Always render and visually inspect a preview frame (`canvas.save_upscaled(..., scale=4)`) to confirm HUD boxes do not collide and Thai tone marks sit comfortably inside borders.
