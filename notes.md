# Victor Papercraft — 项目备忘录

`https://papercraft.victor42.work/`

## 1. 硬约束

1. **图纸与预览图均为 100% 纯代码产出**：不使用文生图。A4 PDF 由 `models/<slug>/gen.py` 计算 1:1 毫米级 SVG 并经无头 Chromium 打印生成；组装白模预览图由 `models/<slug>/render_preview.py` 按相同毫米参数 3D 投影渲染。详细工艺规范见 `spec/GUIDE.md`。
2. **零详情页原则**：门户站只有一个单页列表 `index.html`。每张卡片展示组装白模预览图（点击原地放大 Lightbox）+ 中英文标题/简介/页数/尺寸 + 唯一行动点（随当前语种自动切换下载 `<slug>.pdf` 中文版或 `<slug>-en.pdf` 英文版）。
3. **作品目录洁净**：`models/<slug>/` 只放 `gen.py`、`render_preview.py`、`<slug>.pdf`、`<slug>-en.pdf`、`preview.webp` 五件套，禁止提交手机参考原图、中间 HTML 或展开图 PNG。
4. **PDF 文件名使用 `<slug>.pdf`**（而非通用名 `template.pdf`），确保用户点击下载后本地文件名直接可辨认。

## 2. 日常维护（新增一个纸模）

1. 按 `spec/GUIDE.md` 在 `models/<slug>/` 编写 `gen.py` 与 `render_preview.py`，运行 `python3 models/<slug>/gen.py --pdf` 与 `render_preview.py`，目检中英两版 PDF 与 `preview.webp`。
2. 在根目录 `data.json` 的 `models` 数组顶部（最新在前）追加条目。
3. 运行构建并预览：
   ```bash
   python3 scripts/build_site.py
   python3 -m http.server 8765
   ```
4. 确认列表页预览、原地放大、PDF 下载与中英/深浅色切换正常后推送 `main`。

## 3. 构建、部署与统计

- **静态资源缓存**：`scripts/build_site.py` 对 `assets/` 下 `style.css`、`main.js`、`analytics.js` 计算内容 MD5 前 10 位作为 `?v=` 参数，资源改动自动刷新缓存。
- **部署链路**：`git push main` → GitHub Pages（仓库 `agent-vik/papercraft`，`main` 分支根目录，`.nojekyll` 走纯文件发布，`CNAME=papercraft.victor42.work`）→ Cloudflare DNS 橙云代理。
- **统计与验证**：
  - GA4（`G-14SGRFWENB`）通过 `assets/analytics.js` 以 `defer` 异步加载，仅在生产域名 `papercraft.victor42.work` 触发，记录 `page_view`、`language_change` 与 `pdf_download`。
  - `ByteDanceVerify.html`：域名专属校验文件，位于仓库根目录。

## 4. 目录结构

```text
papercraft/
  .nojekyll, ByteDanceVerify.html, CNAME, LICENSE, README.md, notes.md
  robots.txt, sitemap.xml, favicon.svg, requirements.txt
  data.json                   # 作品清单与排序（人工/Agent 维护）
  index.html                  # 单页双语列表门户（build_site.py 生成）
  spec/
    GUIDE.md                  # 公共制作规范（Skill 等价物）
    kit.py                    # 公共 A4 纸张壳与中英双语 PDF 编译底座
  models/<slug>/              # 参数化源码 + 成品 PDF + 3D 白模预览图
  assets/                     # style.css, main.js, analytics.js
  scripts/
    build_site.py             # 站点与 sitemap 生成脚本
```
