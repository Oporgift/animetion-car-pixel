"""Builds pen_click.html = FX KIT from the skill template + pen_click_scene.js"""
from pathlib import Path
D = Path(__file__).resolve().parent
SKILL_DIR = next(
    (p for p in [
        D.parent / "skills/pixel3d-motion-sync",
        D.parent / "pixel3d-motion-sync",
        D.parent.parent,
    ] if (p / "templates/textured_fx_template.html").is_file()),
    D.parent / "skills/pixel3d-motion-sync",
)
s = (SKILL_DIR / "templates/textured_fx_template.html").read_text()
kit = s[s.index("// ==================== FX KIT"):s.index("// ================== END FX KIT")]
head = s[:s.index("import * as THREE")] + """import * as THREE from 'three';
const W=360,H=640,FPS=30,PI=Math.PI;
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const rnd=(i,k=0)=>{const s=Math.sin(i*127.1+k*311.7)*43758.5453;return s-Math.floor(s)};
"""
(D / "pen_click.html").write_text(head + kit + (D / "pen_click_scene.js").read_text() + "</script></body></html>")
