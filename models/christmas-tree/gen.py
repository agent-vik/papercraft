"""Generate bilingual A4 vector papercraft templates for christmas-tree.

Outputs:
- build/document_zh.html -> christmas-tree.pdf
- build/document_en.html -> christmas-tree-en.pdf

Run with `--pdf` to compile both PDFs via headless Chromium (Playwright).
"""

import math
import sys
from pathlib import Path

# A4 dimensions in mm: 210 x 297
# @page margin: 8mm -> usable box: 194mm x 281mm
W, H = 194.0, 281.0

# --- PAGE 1: CONE SECTOR + 2x STAR TOPPER ---
# L = 172.0 mm, theta = 100 deg (half-angle alpha = 50 deg)
# Base radius r = 172 * 100 / 360 = 47.78 mm (diameter 95.6 mm)
# Vertical height h = sqrt(172^2 - 47.78^2) = 165.23 mm
L = 172.0
theta_deg = 100.0
alpha = math.radians(theta_deg / 2.0)

ax, ay = 10.0, 147.0  # apex
ux = ax + L * math.cos(alpha)
uy = ay - L * math.sin(alpha)  # ~15.24 mm
lx = ax + L * math.cos(alpha)
ly = ay + L * math.sin(alpha)  # ~278.76 mm

# Glue tab along upper straight edge (outward normal: (-sin(alpha), -cos(alpha)))
tab_w = 11.0
chamfer_start = 22.0
chamfer_end = 20.0
nx, ny = -math.sin(alpha), -math.cos(alpha)
dx, dy = math.cos(alpha), -math.sin(alpha)

t1x, t1y = ax + chamfer_start * dx + tab_w * nx, ay + chamfer_start * dy + tab_w * ny
t2x, t2y = ux - chamfer_end * dx + tab_w * nx, uy - chamfer_end * dy + tab_w * ny
t0x, t0y = ax + 10.0 * dx, ay + 10.0 * dy
t3x, t3y = ux - 8.0 * dx, uy - 8.0 * dy

tab_mx = (t1x + t2x + (ax + chamfer_start * dx) + (ux - chamfer_end * dx)) / 4.0
tab_my = (t1y + t2y + (ay + chamfer_start * dy) + (uy - chamfer_end * dy)) / 4.0


def star_with_tab_path(cx: float, cy: float, r_outer: float = 28.0, r_inner: float = 12.2):
    pts = []
    for i in range(10):
        ang = math.radians(-90 + i * 36)
        r = r_outer if i % 2 == 0 else r_inner
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    tab_y = cy + r_outer + 4.5
    d = f"M {pts[0][0]:.2f},{pts[0][1]:.2f} "
    for p in pts[1:5]:
        d += f"L {p[0]:.2f},{p[1]:.2f} "
    d += f"L {cx + 4.5:.2f},{pts[5][1]:.2f} "
    d += f"L {cx + 6.5:.2f},{tab_y:.2f} "
    d += f"L {cx - 6.5:.2f},{tab_y:.2f} "
    d += f"L {cx - 4.5:.2f},{pts[5][1]:.2f} "
    for p in pts[6:]:
        d += f"L {p[0]:.2f},{p[1]:.2f} "
    d += "Z"
    fold_y = cy + r_outer * math.sin(math.radians(54))
    return d, (cx - 5.8, fold_y, cx + 5.8, fold_y)


star1_d, star1_fold = star_with_tab_path(34.0, 34.0, 27.5, 12.0)
star2_d, star2_fold = star_with_tab_path(34.0, 236.0, 27.5, 12.0)

# --- PAGE 2: ARCHIMEDES SPIRAL + ORNAMENTS ---
scx, scy = 97.0, 107.0
r_in = 14.0
pitch = 15.6
turns = 5.0
r_out = r_in + pitch * turns  # 92.0 mm (D = 184.0 mm)

b = pitch / (2.0 * math.pi)
steps = 600
spiral_pts = []
for i in range(steps + 1):
    phi = (turns * 2.0 * math.pi) * (i / steps)
    r = r_in + b * phi
    ang = phi - math.pi / 2.0
    spiral_pts.append((scx + r * math.cos(ang), scy + r * math.sin(ang)))

spiral_d = f"M {spiral_pts[0][0]:.2f},{spiral_pts[0][1]:.2f} " + " ".join(
    f"L {x:.2f},{y:.2f}" for x, y in spiral_pts[1:]
)

guide_dots = []
for i in range(18, steps - 5, 16):
    phi = (turns * 2.0 * math.pi) * (i / steps)
    if phi >= 2.0 * math.pi:
        r_mid = r_in + b * phi - pitch / 2.0
        ang = phi - math.pi / 2.0
        guide_dots.append((scx + r_mid * math.cos(ang), scy + r_mid * math.sin(ang)))

dots_svg = "\n".join(
    f'<circle cx="{gx:.2f}" cy="{gy:.2f}" r="2.2" fill="none" stroke="#9ca3af" stroke-width="0.4" stroke-dasharray="1.2,1.0"/>'
    for gx, gy in guide_dots
)

TEXTS = {
    "zh": {
        "html_lang": "zh-Hans",
        "p1_title": "简易圣诞树剪纸模板 · 第 1 页（共 2 页）",
        "p1_sub": "100% 原比例 A4 打印 · 实线剪裁 · 虚线折弯",
        "glue_tab": "涂胶粘贴区（向内折）",
        "cone_title": "① 树身圆锥体（涂绿或留白）",
        "cone_spec": "斜边 L=172 mm · 圆心角 100° · 高 165 mm · 底径 96 mm",
        "cone_hint": "卷成圆锥，下方直边对齐上方虚线粘牢",
        "star_a": "② 树顶星 A",
        "star_a_hint": "涂黄色/金色",
        "star_b": "③ 树顶星 B",
        "star_b_hint": "背靠背粘合，下翼夹树尖",
        "p1_box_x": 130,
        "p1_box_w": 62,
        "p1_box_title": "拼装提示",
        "p1_tip1": "1. 先涂色再剪下更方便",
        "p1_tip2": "2. 第2页螺旋从树尖套入",
        "p1_tip3": "3. 双面星夹住树尖粘牢",
        "p2_title": "④ 螺旋树枝 / 彩带 · 第 2 页（共 2 页）",
        "p2_spec": "外径 184 mm · 带宽 15.6 mm · 5 圈单线剪",
        "spiral_start": "← 从红点沿线向内剪",
        "spiral_stop": "剪到绿点停",
        "cross_slit": "剪十字口",
        "ornaments_title": "⑤ 附加可涂色小装饰（剪下粘在树身或螺旋带上）",
        "p2_box_x": 142,
        "p2_box_w": 50,
        "p2_box_title": "最佳拼装顺序",
        "p2_s1": "1. 涂色：趁平整先涂色",
        "p2_s2": "2. 剪裁：螺旋向内剪到绿点",
        "p2_s3": "3. 粘树：卷成圆锥粘牢",
        "p2_s4": "4. 套环：十字口套入树尖",
        "p2_s5": "5. 封顶：双面星夹住树尖",
        "footer": "提示：建议用 120g–160g 卡纸打印（普通 A4 纸也可）；打印缩放请选择“实际大小 / 100%”。",
    },
    "en": {
        "html_lang": "en",
        "p1_title": "Spiral Christmas Tree · Page 1 of 2",
        "p1_sub": "Print A4 at 100% Actual Size · Solid = Cut · Dashed = Fold",
        "glue_tab": "Glue Tab (Fold Inward)",
        "cone_title": "1. Cone Body (Color or Keep White)",
        "cone_spec": "Slant L=172 mm · Angle 100° · Height 165 mm · Base Ø96 mm",
        "cone_hint": "Roll into a cone and align the lower edge with the dashed line",
        "star_a": "2. Star A",
        "star_a_hint": "Color yellow / gold",
        "star_b": "3. Star B",
        "star_b_hint": "Glue back-to-back on tip",
        "p1_box_x": 124,
        "p1_box_w": 68,
        "p1_box_title": "Assembly Tips",
        "p1_tip1": "1. Color before cutting out",
        "p1_tip2": "2. Slip Page 2 spiral onto tip",
        "p1_tip3": "3. Clamp tip with both stars",
        "p2_title": "4. Spiral Ribbon · Page 2 of 2",
        "p2_spec": "Outer Ø184 mm · Width 15.6 mm · 5 Turns",
        "spiral_start": "← Cut inward from red dot",
        "spiral_stop": "Stop at green dot",
        "cross_slit": "Cut cross slit",
        "ornaments_title": "5. Bonus Colorable Ornaments (Cut & glue onto tree or spiral)",
        "p2_box_x": 138,
        "p2_box_w": 54,
        "p2_box_title": "Assembly Order",
        "p2_s1": "1. Color flat pieces first",
        "p2_s2": "2. Cut spiral to green dot",
        "p2_s3": "3. Roll & glue cone body",
        "p2_s4": "4. Slip cross slit on tip",
        "p2_s5": "5. Glue stars over tip",
        "footer": "Tip: 120–160 gsm cardstock works best (regular A4 paper also works). Print at 100% / Actual Size.",
    },
}


def render_html(lang: str) -> str:
    t = TEXTS[lang]
    p1_tx = t["p1_box_x"] + 3.8
    p2_tx = t["p2_box_x"] + 3.5
    return f"""<!DOCTYPE html>
<html lang="{t['html_lang']}">
<head>
  <meta charset="utf-8">
  <style>
    @page {{
      size: A4 portrait;
      margin: 8mm;
      background: #ffffff;
    }}
    *, *::before, *::after {{ box-sizing: border-box; }}
    html, body {{
      margin: 0;
      padding: 0;
      background: #ffffff;
      font-family: 'Noto Sans CJK SC', 'Noto Sans SC', 'PingFang SC', 'Microsoft YaHei', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
      color: #1f2937;
    }}
    .sheet {{
      width: 194mm;
      height: 281mm;
      position: relative;
      overflow: hidden;
      page-break-after: always;
      break-after: page;
    }}
    .sheet:last-child {{
      page-break-after: auto;
      break-after: auto;
    }}
    svg {{
      display: block;
      width: 194mm;
      height: 281mm;
    }}
  </style>
</head>
<body>
  <!-- PAGE 1: Cone Body + Double-Sided Star Topper -->
  <div class="sheet">
    <svg viewBox="0 0 194 281" xmlns="http://www.w3.org/2000/svg">
      <text x="192" y="5.5" text-anchor="end" font-size="5.0" font-weight="700" fill="#166534">{t['p1_title']}</text>
      <text x="192" y="11.0" text-anchor="end" font-size="3.8" fill="#4b5563">{t['p1_sub']}</text>

      <!-- Glue tab on upper straight edge -->
      <path d="M {t0x:.2f},{t0y:.2f} L {t1x:.2f},{t1y:.2f} L {t2x:.2f},{t2y:.2f} L {t3x:.2f},{t3y:.2f}"
            fill="#f0fdf4" stroke="#1f2937" stroke-width="0.6" stroke-linejoin="round"/>
      <text x="{tab_mx:.2f}" y="{tab_my + 1.2:.2f}" text-anchor="middle" font-size="3.8" fill="#15803d" font-weight="600"
            transform="rotate(-50 {tab_mx:.2f} {tab_my:.2f})">{t['glue_tab']}</text>

      <!-- Main Cone Sector -->
      <path d="M {ax:.2f},{ay:.2f} L {ux:.2f},{uy:.2f} A {L:.2f},{L:.2f} 0 0,1 {lx:.2f},{ly:.2f} Z"
            fill="#ffffff" stroke="#111827" stroke-width="0.75" stroke-linejoin="round"/>
      <line x1="{t0x:.2f}" y1="{t0y:.2f}" x2="{t3x:.2f}" y2="{t3y:.2f}"
            stroke="#15803d" stroke-width="0.55" stroke-dasharray="2.5,1.8"/>

      <text x="102" y="140" text-anchor="middle" font-size="5.4" font-weight="700" fill="#166534">{t['cone_title']}</text>
      <text x="102" y="148" text-anchor="middle" font-size="3.8" fill="#4b5563">{t['cone_spec']}</text>
      <text x="102" y="155" text-anchor="middle" font-size="3.7" fill="#6b7280">{t['cone_hint']}</text>

      <!-- Star Topper 1 -->
      <path d="{star1_d}" fill="#fefce8" stroke="#111827" stroke-width="0.7" stroke-linejoin="round"/>
      <line x1="{star1_fold[0]:.2f}" y1="{star1_fold[1]:.2f}" x2="{star1_fold[2]:.2f}" y2="{star1_fold[3]:.2f}"
            stroke="#b45309" stroke-width="0.45" stroke-dasharray="1.8,1.5"/>
      <text x="34" y="36" text-anchor="middle" font-size="3.8" font-weight="700" fill="#b45309">{t['star_a']}</text>
      <text x="34" y="73" text-anchor="middle" font-size="3.6" fill="#6b7280">{t['star_a_hint']}</text>

      <!-- Star Topper 2 -->
      <path d="{star2_d}" fill="#fefce8" stroke="#111827" stroke-width="0.7" stroke-linejoin="round"/>
      <line x1="{star2_fold[0]:.2f}" y1="{star2_fold[1]:.2f}" x2="{star2_fold[2]:.2f}" y2="{star2_fold[3]:.2f}"
            stroke="#b45309" stroke-width="0.45" stroke-dasharray="1.8,1.5"/>
      <text x="34" y="238" text-anchor="middle" font-size="3.8" font-weight="700" fill="#b45309">{t['star_b']}</text>
      <text x="34" y="275" text-anchor="middle" font-size="3.6" fill="#6b7280">{t['star_b_hint']}</text>

      <!-- Bottom-right tips box -->
      <rect x="{t['p1_box_x']}" y="242" width="{t['p1_box_w']}" height="36" rx="2.5" fill="#f8fafc" stroke="#cbd5e1" stroke-width="0.45"/>
      <text x="{p1_tx}" y="249.5" font-size="4.0" font-weight="700" fill="#1e293b">{t['p1_box_title']}</text>
      <text x="{p1_tx}" y="256.5" font-size="3.6" fill="#475569">{t['p1_tip1']}</text>
      <text x="{p1_tx}" y="263.5" font-size="3.6" fill="#475569">{t['p1_tip2']}</text>
      <text x="{p1_tx}" y="270.5" font-size="3.6" fill="#475569">{t['p1_tip3']}</text>
    </svg>
  </div>

  <!-- PAGE 2: Archimedes Spiral + Ornaments -->
  <div class="sheet">
    <svg viewBox="0 0 194 281" xmlns="http://www.w3.org/2000/svg">
      <text x="2" y="5.5" font-size="5.0" font-weight="700" fill="#166534">{t['p2_title']}</text>
      <text x="192" y="5.5" text-anchor="end" font-size="3.8" fill="#4b5563">{t['p2_spec']}</text>

      <text x="{scx + 3.5:.2f}" y="{scy - r_out - 2.5:.2f}" font-size="3.8" font-weight="700" fill="#dc2626">{t['spiral_start']}</text>

      <circle cx="{scx}" cy="{scy}" r="{r_out}" fill="#ffffff" stroke="#111827" stroke-width="0.75"/>
      {dots_svg}
      <path d="{spiral_d}" fill="none" stroke="#111827" stroke-width="0.65" stroke-linecap="round"/>

      <circle cx="{spiral_pts[-1][0]:.2f}" cy="{spiral_pts[-1][1]:.2f}" r="1.5" fill="#dc2626"/>
      <circle cx="{spiral_pts[0][0]:.2f}" cy="{spiral_pts[0][1]:.2f}" r="1.5" fill="#16a34a"/>
      <text x="{scx:.2f}" y="{scy + 11.2:.2f}" text-anchor="middle" font-size="3.3" font-weight="700" fill="#16a34a">{t['spiral_stop']}</text>

      <line x1="{scx - 5.5:.2f}" y1="{scy:.2f}" x2="{scx + 5.5:.2f}" y2="{scy:.2f}" stroke="#dc2626" stroke-width="0.55" stroke-dasharray="1.5,1.2"/>
      <line x1="{scx:.2f}" y1="{scy - 5.5:.2f}" x2="{scx:.2f}" y2="{scy + 5.5:.2f}" stroke="#dc2626" stroke-width="0.55" stroke-dasharray="1.5,1.2"/>
      <text x="{scx:.2f}" y="{scy - 7.5:.2f}" text-anchor="middle" font-size="3.3" fill="#dc2626">{t['cross_slit']}</text>

      <!-- Bonus Printable Ornaments & Assembly Guide -->
      <line x1="2" y1="204" x2="192" y2="204" stroke="#e2e8f0" stroke-width="0.45"/>
      <text x="2" y="211.5" font-size="4.3" font-weight="700" fill="#1e293b">{t['ornaments_title']}</text>

      <g transform="translate(19, 237)">
        <rect x="-3" y="-17" width="6" height="4" rx="0.8" fill="#fef3c7" stroke="#111827" stroke-width="0.55"/>
        <circle cx="0" cy="0" r="14" fill="#ffffff" stroke="#111827" stroke-width="0.65"/>
        <path d="M -13.2,-4 Q 0,-9 13.2,-4" fill="none" stroke="#6b7280" stroke-width="0.45"/>
        <path d="M -13.2,4 Q 0,9 13.2,4" fill="none" stroke="#6b7280" stroke-width="0.45"/>
      </g>
      <g transform="translate(51, 237)">
        <rect x="-3" y="-17" width="6" height="4" rx="0.8" fill="#fef3c7" stroke="#111827" stroke-width="0.55"/>
        <circle cx="0" cy="0" r="14" fill="#ffffff" stroke="#111827" stroke-width="0.65"/>
        <line x1="-14" y1="0" x2="14" y2="0" stroke="#6b7280" stroke-width="0.45"/>
        <circle cx="-5" cy="-5" r="2" fill="none" stroke="#6b7280" stroke-width="0.45"/>
        <circle cx="5" cy="-5" r="2" fill="none" stroke="#6b7280" stroke-width="0.45"/>
        <circle cx="0" cy="6" r="2.2" fill="none" stroke="#6b7280" stroke-width="0.45"/>
      </g>
      <g transform="translate(85, 238)">
        <circle cx="0" cy="-15" r="2.5" fill="none" stroke="#111827" stroke-width="0.55"/>
        <path d="M -11,10 C -11,-5 -8,-13 0,-13 C 8,-13 11,-5 11,10 L 14,14 L -14,14 Z"
              fill="#ffffff" stroke="#111827" stroke-width="0.65" stroke-linejoin="round"/>
        <circle cx="0" cy="15.5" r="3.2" fill="#ffffff" stroke="#111827" stroke-width="0.55"/>
      </g>
      <g transform="translate(119, 238)">
        <rect x="-13" y="-11" width="26" height="24" rx="1.5" fill="#ffffff" stroke="#111827" stroke-width="0.65"/>
        <line x1="-13" y1="-3" x2="13" y2="-3" stroke="#111827" stroke-width="0.65"/>
        <line x1="0" y1="-11" x2="0" y2="13" stroke="#111827" stroke-width="0.65"/>
        <path d="M 0,-11 C -6,-18 -10,-12 0,-11 C 10,-12 6,-18 0,-11" fill="none" stroke="#111827" stroke-width="0.6"/>
      </g>

      <!-- Assembly Steps Card -->
      <rect x="{t['p2_box_x']}" y="216" width="{t['p2_box_w']}" height="52" rx="2.5" fill="#f0fdf4" stroke="#86efac" stroke-width="0.45"/>
      <text x="{p2_tx}" y="223.5" font-size="4.0" font-weight="700" fill="#166534">{t['p2_box_title']}</text>
      <text x="{p2_tx}" y="231" font-size="3.6" fill="#1f2937">{t['p2_s1']}</text>
      <text x="{p2_tx}" y="238.5" font-size="3.6" fill="#1f2937">{t['p2_s2']}</text>
      <text x="{p2_tx}" y="246" font-size="3.6" fill="#1f2937">{t['p2_s3']}</text>
      <text x="{p2_tx}" y="253.5" font-size="3.6" fill="#1f2937">{t['p2_s4']}</text>
      <text x="{p2_tx}" y="261" font-size="3.6" fill="#1f2937">{t['p2_s5']}</text>

      <text x="2" y="278" font-size="3.6" fill="#6b7280">{t['footer']}</text>
    </svg>
  </div>
</body>
</html>
"""


def main() -> None:
    model_dir = Path(__file__).resolve().parent
    build_dir = model_dir / "build"
    build_dir.mkdir(parents=True, exist_ok=True)
    slug = model_dir.name

    outputs = []
    for lang in ("zh", "en"):
        html_path = build_dir / f"document_{lang}.html"
        html_path.write_text(render_html(lang), encoding="utf-8")
        pdf_name = f"{slug}.pdf" if lang == "zh" else f"{slug}-en.pdf"
        outputs.append((lang, html_path, model_dir / pdf_name))
        print(f"Wrote {html_path} ({html_path.stat().st_size} bytes)")

    if "--pdf" in sys.argv:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path="/usr/bin/chromium", headless=True)
            page = browser.new_page()
            for lang, html_path, pdf_path in outputs:
                page.set_content(html_path.read_text(encoding="utf-8"), wait_until="load")
                page.pdf(
                    path=str(pdf_path),
                    format="A4",
                    print_background=True,
                    prefer_css_page_size=True,
                )
                print(f"Compiled {pdf_path.name} ({pdf_path.stat().st_size} bytes)")
            browser.close()


if __name__ == "__main__":
    main()
