"""Generate bilingual A4 vector papercraft templates for christmas-tree.

Geometry (physically matched so Turns 1-4 hug the cone and Turn 5 forms a neat base skirt):
- Cone: slant L=160.0 mm, sector angle theta=130 deg (diagonal A4 packing)
  -> Base radius R=57.78 mm (diameter 115.6 mm), vertical height H=149.2 mm (H/D=1.29)
- Spiral: inner disc r_in=8.0 mm (D=16 mm), pitch=12.5 mm, turns=5.0
  -> Turn 4 inner edge = 58.0 mm (matches R=57.78 mm), outer radius r_out=70.5 mm (D=141 mm)
- Star topper: 2x double-sided stars (r_outer=23.0 mm, r_inner=10.2 mm) with clamping tabs

Uses shared A4 shell and dual-language PDF pipeline from spec/kit.py.
Run with `--pdf` to compile both christmas-tree.pdf and christmas-tree-en.pdf.
"""

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from spec.kit import build_bilingual_templates

# --- PAGE 1: DIAGONAL CONE SECTOR ---
L = 160.0
theta_deg = 130.0
alpha = math.radians(theta_deg / 2.0)  # 65 deg
phi = math.radians(-30.0)  # symmetry axis pointing up-right

ang1 = phi - alpha  # -95 deg (upper-left straight edge)
ang2 = phi + alpha  # +35 deg (lower-right straight edge)

# Glue tab along ang1 (outward normal points counter-clockwise: ang1 - pi/2)
tab_w = 11.0
chamfer_start = 20.0
chamfer_end = 18.0
nx, ny = math.cos(ang1 - math.pi / 2.0), math.sin(ang1 - math.pi / 2.0)
dx1, dy1 = math.cos(ang1), math.sin(ang1)

# Compute exact bounding box relative to apex (0, 0) to center cleanly on 194x281 mm
_sample = [(0.0, 0.0)] + [
    (L * math.cos(ang1 + (ang2 - ang1) * k / 120), L * math.sin(ang1 + (ang2 - ang1) * k / 120))
    for k in range(121)
]
_tab_rel = [
    (10.0 * dx1, 10.0 * dy1),
    (chamfer_start * dx1 + tab_w * nx, chamfer_start * dy1 + tab_w * ny),
    ((L - chamfer_end) * dx1 + tab_w * nx, (L - chamfer_end) * dy1 + tab_w * ny),
    ((L - 8.0) * dx1, (L - 8.0) * dy1),
]
_all = _sample + _tab_rel
_min_x, _max_x = min(p[0] for p in _all), max(p[0] for p in _all)
_min_y, _max_y = min(p[1] for p in _all), max(p[1] for p in _all)

ax = (194.0 - (_max_x - _min_x)) / 2.0 - _min_x
ay = 20.0 - _min_y

ux, uy = ax + L * math.cos(ang1), ay + L * math.sin(ang1)
lx, ly = ax + L * math.cos(ang2), ay + L * math.sin(ang2)

t0x, t0y = ax + _tab_rel[0][0], ay + _tab_rel[0][1]
t1x, t1y = ax + _tab_rel[1][0], ay + _tab_rel[1][1]
t2x, t2y = ax + _tab_rel[2][0], ay + _tab_rel[2][1]
t3x, t3y = ax + _tab_rel[3][0], ay + _tab_rel[3][1]

tab_mx = (t1x + t2x + (ax + chamfer_start * dx1) + (ax + (L - chamfer_end) * dx1)) / 4.0
tab_my = (t1y + t2y + (ay + chamfer_start * dy1) + (ay + (L - chamfer_end) * dy1)) / 4.0
tab_rot = math.degrees(ang1)

# Center of cone sector text (along symmetry axis at 0.56 * L)
cone_tx = ax + 0.56 * L * math.cos(phi)
cone_ty = ay + 0.56 * L * math.sin(phi)

# --- PAGE 2: MATCHED ARCHIMEDES SPIRAL + 2x STAR TOPPER + ORNAMENTS ---
scx, scy = 97.0, 85.0
r_in = 8.0
pitch = 12.5
turns = 5.0
r_out = r_in + pitch * turns  # 70.5 mm (D = 141.0 mm)

b = pitch / (2.0 * math.pi)
steps = 600
spiral_pts = []
for i in range(steps + 1):
    phi_s = (turns * 2.0 * math.pi) * (i / steps)
    r = r_in + b * phi_s
    ang = phi_s - math.pi / 2.0
    spiral_pts.append((scx + r * math.cos(ang), scy + r * math.sin(ang)))

spiral_d = f"M {spiral_pts[0][0]:.2f},{spiral_pts[0][1]:.2f} " + " ".join(
    f"L {x:.2f},{y:.2f}" for x, y in spiral_pts[1:]
)

guide_dots = []
for i in range(20, steps - 5, 17):
    phi_s = (turns * 2.0 * math.pi) * (i / steps)
    if phi_s >= 2.0 * math.pi:
        r_mid = r_in + b * phi_s - pitch / 2.0
        ang = phi_s - math.pi / 2.0
        guide_dots.append((scx + r_mid * math.cos(ang), scy + r_mid * math.sin(ang)))

dots_svg = "\n".join(
    f'<circle cx="{gx:.2f}" cy="{gy:.2f}" r="1.9" fill="none" stroke="#9ca3af" stroke-width="0.4" stroke-dasharray="1.1,0.9"/>'
    for gx, gy in guide_dots
)


def star_with_tab_path(cx: float, cy: float, r_outer: float = 23.0, r_inner: float = 10.2):
    pts = []
    for i in range(10):
        ang = math.radians(-90 + i * 36)
        r = r_outer if i % 2 == 0 else r_inner
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    tab_y = cy + r_outer + 4.0
    d = f"M {pts[0][0]:.2f},{pts[0][1]:.2f} "
    for p in pts[1:5]:
        d += f"L {p[0]:.2f},{p[1]:.2f} "
    d += f"L {cx + 4.0:.2f},{pts[5][1]:.2f} "
    d += f"L {cx + 5.8:.2f},{tab_y:.2f} "
    d += f"L {cx - 5.8:.2f},{tab_y:.2f} "
    d += f"L {cx - 4.0:.2f},{pts[5][1]:.2f} "
    for p in pts[6:]:
        d += f"L {p[0]:.2f},{p[1]:.2f} "
    d += "Z"
    fold_y = cy + r_outer * math.sin(math.radians(54))
    return d, (cx - 5.0, fold_y, cx + 5.0, fold_y)


star1_d, star1_fold = star_with_tab_path(32.0, 205.0, 23.0, 10.2)
star2_d, star2_fold = star_with_tab_path(90.0, 205.0, 23.0, 10.2)

TEXTS = {
    "zh": {
        "p1_title": "螺旋圣诞树剪纸模板 · 第 1 页（共 2 页）",
        "p1_sub": "100% 原比例 A4 打印 · 实线剪裁 · 虚线折弯",
        "glue_tab": "涂胶粘贴区（向内折）",
        "cone_title": "① 树身圆锥体（涂绿或留白）",
        "cone_spec": "斜边 L=160 mm · 圆心角 130° · 高 149 mm · 底径 116 mm",
        "cone_hint": "卷成圆锥，下方直边对齐左侧虚线粘牢",
        "p1_box_title": "拼装提示",
        "p1_tip1": "1. 趁纸张平整先涂色再剪裁",
        "p1_tip2": "2. 卷成圆锥后，涂胶区向内折粘牢",
        "p1_tip3": "3. 第 2 页螺旋从树尖十字口套入",
        "p1_tip4": "4. 两片树顶星背靠背夹住树尖粘牢",
        "p2_title": "② 螺旋彩带 · 第 2 页（共 2 页）",
        "p2_spec": "外径 141 mm · 带宽 12.5 mm · 5 圈单线剪",
        "spiral_start": "← 从红点沿线向内剪，到中心绿点停",
        "spiral_legend": "中心红虚线剪 7mm 十字口（供套入树尖）",
        "stars_orn_title": "③ 双面树顶星（背靠背夹树尖）与可涂色小挂件",
        "star_a": "树顶星 A",
        "star_b": "树顶星 B",
        "p2_box_x": 134,
        "p2_box_w": 58,
        "p2_box_title": "最佳拼装顺序",
        "p2_s1": "1. 涂色：趁平整先涂色",
        "p2_s2": "2. 剪裁：螺旋剪到绿点停",
        "p2_s3": "3. 粘树：卷圆锥对齐虚线粘牢",
        "p2_s4": "4. 套环：中心十字口套入树尖",
        "p2_s5": "5. 封顶：双面星夹住树尖粘牢",
        "footer": "提示：建议用 120g–160g 卡纸打印（普通 A4 纸也可）；打印缩放请选择“实际大小 / 100%”。",
    },
    "en": {
        "p1_title": "Spiral Christmas Tree · Page 1 of 2",
        "p1_sub": "Print A4 at 100% Actual Size · Solid = Cut · Dashed = Fold",
        "glue_tab": "Glue Tab (Fold Inward)",
        "cone_title": "1. Cone Body (Color or Keep White)",
        "cone_spec": "Slant L=160 mm · Angle 130° · Height 149 mm · Base Ø116 mm",
        "cone_hint": "Roll into a cone and align the lower edge with the dashed line",
        "p1_box_title": "Assembly Tips",
        "p1_tip1": "1. Color flat pieces before cutting",
        "p1_tip2": "2. Fold glue tab inward & seal cone",
        "p1_tip3": "3. Slip Page 2 spiral onto cone tip",
        "p1_tip4": "4. Glue both stars back-to-back on tip",
        "p2_title": "2. Spiral Ribbon · Page 2 of 2",
        "p2_spec": "Outer Ø141 mm · Width 12.5 mm · 5 Turns",
        "spiral_start": "← Cut inward from red dot, stop at green dot",
        "spiral_legend": "Cut 7mm red dashed cross slit at center to fit tip",
        "stars_orn_title": "3. Double-Sided Star Topper & Colorable Ornaments",
        "star_a": "Star A",
        "star_b": "Star B",
        "p2_box_x": 132,
        "p2_box_w": 60,
        "p2_box_title": "Assembly Order",
        "p2_s1": "1. Color flat pieces first",
        "p2_s2": "2. Cut spiral to green dot",
        "p2_s3": "3. Roll & glue cone body",
        "p2_s4": "4. Slip center slit on tip",
        "p2_s5": "5. Clamp tip with both stars",
        "footer": "Tip: 120–160 gsm cardstock works best (regular A4 paper also works). Print at 100% / Actual Size.",
    },
}


def render_sheets(lang: str) -> list[str]:
    t = TEXTS[lang]
    p2_tx = t["p2_box_x"] + 3.5

    page1 = f"""    <svg viewBox="0 0 194 281" xmlns="http://www.w3.org/2000/svg">
      <text x="192" y="5.5" text-anchor="end" font-size="5.0" font-weight="700" fill="#166534">{t['p1_title']}</text>
      <text x="192" y="11.2" text-anchor="end" font-size="3.8" fill="#4b5563">{t['p1_sub']}</text>

      <!-- Glue tab on upper-left straight edge -->
      <path d="M {t0x:.2f},{t0y:.2f} L {t1x:.2f},{t1y:.2f} L {t2x:.2f},{t2y:.2f} L {t3x:.2f},{t3y:.2f}"
            fill="#f0fdf4" stroke="#1f2937" stroke-width="0.6" stroke-linejoin="round"/>
      <text x="{tab_mx:.2f}" y="{tab_my + 1.2:.2f}" text-anchor="middle" font-size="3.8" fill="#15803d" font-weight="600"
            transform="rotate({tab_rot:.1f} {tab_mx:.2f} {tab_my:.2f})">{t['glue_tab']}</text>

      <!-- Main Cone Sector -->
      <path d="M {ax:.2f},{ay:.2f} L {ux:.2f},{uy:.2f} A {L:.2f},{L:.2f} 0 0,1 {lx:.2f},{ly:.2f} Z"
            fill="#ffffff" stroke="#111827" stroke-width="0.75" stroke-linejoin="round"/>
      <line x1="{t0x:.2f}" y1="{t0y:.2f}" x2="{t3x:.2f}" y2="{t3y:.2f}"
            stroke="#15803d" stroke-width="0.55" stroke-dasharray="2.5,1.8"/>

      <text x="{cone_tx:.2f}" y="{cone_ty - 6:.2f}" text-anchor="middle" font-size="5.2" font-weight="700" fill="#166534">{t['cone_title']}</text>
      <text x="{cone_tx:.2f}" y="{cone_ty + 2:.2f}" text-anchor="middle" font-size="3.7" fill="#4b5563">{t['cone_spec']}</text>
      <text x="{cone_tx:.2f}" y="{cone_ty + 9:.2f}" text-anchor="middle" font-size="3.6" fill="#6b7280">{t['cone_hint']}</text>

      <!-- Bottom-left tips box in open corner below cone apex -->
      <rect x="4" y="232" width="72" height="43" rx="2.5" fill="#f8fafc" stroke="#cbd5e1" stroke-width="0.45"/>
      <text x="8" y="240" font-size="4.0" font-weight="700" fill="#1e293b">{t['p1_box_title']}</text>
      <text x="8" y="247.5" font-size="3.6" fill="#475569">{t['p1_tip1']}</text>
      <text x="8" y="254.5" font-size="3.6" fill="#475569">{t['p1_tip2']}</text>
      <text x="8" y="261.5" font-size="3.6" fill="#475569">{t['p1_tip3']}</text>
      <text x="8" y="268.5" font-size="3.6" fill="#475569">{t['p1_tip4']}</text>
    </svg>"""

    page2 = f"""    <svg viewBox="0 0 194 281" xmlns="http://www.w3.org/2000/svg">
      <text x="2" y="5.5" font-size="5.0" font-weight="700" fill="#166534">{t['p2_title']}</text>
      <text x="192" y="5.5" text-anchor="end" font-size="3.8" fill="#4b5563">{t['p2_spec']}</text>

      <!-- Clean external spiral cutting instructions (zero text printed on top of finished spiral cap) -->
      <text x="{scx + 3.5:.2f}" y="{scy - r_out - 3.0:.2f}" font-size="3.7" font-weight="700" fill="#dc2626">{t['spiral_start']}</text>

      <circle cx="{scx}" cy="{scy}" r="{r_out}" fill="#ffffff" stroke="#111827" stroke-width="0.75"/>
      {dots_svg}
      <path d="{spiral_d}" fill="none" stroke="#111827" stroke-width="0.65" stroke-linecap="round"/>

      <!-- Red start dot at outer top & green stop dot at inner disc -->
      <circle cx="{spiral_pts[-1][0]:.2f}" cy="{spiral_pts[-1][1]:.2f}" r="1.5" fill="#dc2626"/>
      <circle cx="{spiral_pts[0][0]:.2f}" cy="{spiral_pts[0][1]:.2f}" r="1.5" fill="#16a34a"/>

      <!-- 7mm center cross-slit (no text inside the 16mm inner cap) -->
      <line x1="{scx - 3.5:.2f}" y1="{scy:.2f}" x2="{scx + 3.5:.2f}" y2="{scy:.2f}" stroke="#dc2626" stroke-width="0.55" stroke-dasharray="1.3,1.0"/>
      <line x1="{scx:.2f}" y1="{scy - 3.5:.2f}" x2="{scx:.2f}" y2="{scy + 3.5:.2f}" stroke="#dc2626" stroke-width="0.55" stroke-dasharray="1.3,1.0"/>

      <text x="97" y="{scy + r_out + 5.5:.2f}" text-anchor="middle" font-size="3.6" fill="#4b5563">{t['spiral_legend']}</text>

      <!-- Divider -->
      <line x1="2" y1="165.5" x2="192" y2="165.5" stroke="#e2e8f0" stroke-width="0.45"/>
      <text x="2" y="172.0" font-size="4.2" font-weight="700" fill="#1e293b">{t['stars_orn_title']}</text>

      <!-- Star Toppers A & B -->
      <path d="{star1_d}" fill="#fefce8" stroke="#111827" stroke-width="0.7" stroke-linejoin="round"/>
      <line x1="{star1_fold[0]:.2f}" y1="{star1_fold[1]:.2f}" x2="{star1_fold[2]:.2f}" y2="{star1_fold[3]:.2f}"
            stroke="#b45309" stroke-width="0.45" stroke-dasharray="1.8,1.5"/>
      <text x="32" y="207" text-anchor="middle" font-size="3.7" font-weight="700" fill="#b45309">{t['star_a']}</text>

      <path d="{star2_d}" fill="#fefce8" stroke="#111827" stroke-width="0.7" stroke-linejoin="round"/>
      <line x1="{star2_fold[0]:.2f}" y1="{star2_fold[1]:.2f}" x2="{star2_fold[2]:.2f}" y2="{star2_fold[3]:.2f}"
            stroke="#b45309" stroke-width="0.45" stroke-dasharray="1.8,1.5"/>
      <text x="90" y="207" text-anchor="middle" font-size="3.7" font-weight="700" fill="#b45309">{t['star_b']}</text>

      <!-- Assembly Order Card (right of stars) -->
      <rect x="{t['p2_box_x']}" y="180" width="{t['p2_box_w']}" height="51" rx="2.5" fill="#f0fdf4" stroke="#86efac" stroke-width="0.45"/>
      <text x="{p2_tx}" y="187.5" font-size="4.0" font-weight="700" fill="#166534">{t['p2_box_title']}</text>
      <text x="{p2_tx}" y="195" font-size="3.6" fill="#1f2937">{t['p2_s1']}</text>
      <text x="{p2_tx}" y="202.5" font-size="3.6" fill="#1f2937">{t['p2_s2']}</text>
      <text x="{p2_tx}" y="210" font-size="3.6" fill="#1f2937">{t['p2_s3']}</text>
      <text x="{p2_tx}" y="217.5" font-size="3.6" fill="#1f2937">{t['p2_s4']}</text>
      <text x="{p2_tx}" y="225" font-size="3.6" fill="#1f2937">{t['p2_s5']}</text>

      <!-- 4 Bonus Colorable Ornaments (bottom row) -->
      <g transform="translate(24, 254)">
        <rect x="-3" y="-15.5" width="6" height="4" rx="0.8" fill="#fef3c7" stroke="#111827" stroke-width="0.55"/>
        <circle cx="0" cy="0" r="12.5" fill="#ffffff" stroke="#111827" stroke-width="0.65"/>
        <path d="M -11.7,-3.8 Q 0,-8.2 11.7,-3.8" fill="none" stroke="#6b7280" stroke-width="0.45"/>
        <path d="M -11.7,3.8 Q 0,8.2 11.7,3.8" fill="none" stroke="#6b7280" stroke-width="0.45"/>
      </g>
      <g transform="translate(68, 254)">
        <rect x="-3" y="-15.5" width="6" height="4" rx="0.8" fill="#fef3c7" stroke="#111827" stroke-width="0.55"/>
        <circle cx="0" cy="0" r="12.5" fill="#ffffff" stroke="#111827" stroke-width="0.65"/>
        <line x1="-12.5" y1="0" x2="12.5" y2="0" stroke="#6b7280" stroke-width="0.45"/>
        <circle cx="-4.3" cy="-4.3" r="1.8" fill="none" stroke="#6b7280" stroke-width="0.45"/>
        <circle cx="4.3" cy="-4.3" r="1.8" fill="none" stroke="#6b7280" stroke-width="0.45"/>
        <circle cx="0" cy="5.3" r="2.0" fill="none" stroke="#6b7280" stroke-width="0.45"/>
      </g>
      <g transform="translate(115, 255)">
        <circle cx="0" cy="-13.5" r="2.2" fill="none" stroke="#111827" stroke-width="0.55"/>
        <path d="M -9.5,8.5 C -9.5,-4.2 -7.2,-11.5 0,-11.5 C 7.2,-11.5 9.5,-4.2 9.5,8.5 L 12.5,12.5 L -12.5,12.5 Z"
              fill="#ffffff" stroke="#111827" stroke-width="0.65" stroke-linejoin="round"/>
        <circle cx="0" cy="14.0" r="2.8" fill="#ffffff" stroke="#111827" stroke-width="0.55"/>
      </g>
      <g transform="translate(162, 255)">
        <rect x="-11.5" y="-9.5" width="23" height="21" rx="1.5" fill="#ffffff" stroke="#111827" stroke-width="0.65"/>
        <line x1="-11.5" y1="-2.5" x2="11.5" y2="-2.5" stroke="#111827" stroke-width="0.65"/>
        <line x1="0" y1="-9.5" x2="0" y2="11.5" stroke="#111827" stroke-width="0.65"/>
        <path d="M 0,-9.5 C -5.2,-15.8 -9.0,-10.5 0,-9.5 C 9.0,-10.5 5.2,-15.8 0,-9.5" fill="none" stroke="#111827" stroke-width="0.6"/>
      </g>

      <text x="2" y="278.5" font-size="3.6" fill="#6b7280">{t['footer']}</text>
    </svg>"""

    return [page1, page2]


if __name__ == "__main__":
    build_bilingual_templates(
        Path(__file__).resolve().parent,
        render_sheets,
        compile_pdf="--pdf" in sys.argv,
    )
