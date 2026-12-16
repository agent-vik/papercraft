#!/usr/bin/env python3
"""Static site generator for Victor Papercraft (index.html + sitemap.xml)."""

from __future__ import annotations

from datetime import date
import hashlib
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data.json"
MODELS_DIR = ROOT / "models"

SITE = {
    "origin": "https://papercraft.victor42.work",
    "parentSite": "https://victor42.work/",
    "github": "https://github.com/agent-vik/papercraft",
}

SITE_NAME = "Victor42 · Papercraft"
TITLE = {
    "zh": "Victor42 · 纸模工坊",
    "en": "Victor42 · Papercraft",
}
DESCRIPTION = {
    "zh": "1:1 毫米级纯代码 A4 纸模图纸：打印、剪裁、折叠、粘贴，再亲手涂上颜色。",
    "en": "Parametric 1:1 millimeter A4 papercraft templates—print, cut, fold, glue, and color by hand.",
}


def asset_version() -> str:
    h = hashlib.md5()
    for name in ("style.css", "main.js", "analytics.js"):
        p = ROOT / "assets" / name
        if p.exists():
            h.update(p.read_bytes())
    return h.hexdigest()[:10]


def load_models() -> list[dict]:
    if not DATA_PATH.exists():
        raise SystemExit(f"Missing {DATA_PATH}")
    payload = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    models = payload.get("models") or []
    if not models:
        raise SystemExit("data.json: models array is empty")

    for m in models:
        slug = m.get("slug")
        if not slug:
            raise SystemExit(f"Model entry missing slug: {m!r}")
        pdf_zh_path = MODELS_DIR / slug / f"{slug}.pdf"
        pdf_en_path = MODELS_DIR / slug / f"{slug}-en.pdf"
        preview_path = MODELS_DIR / slug / "preview.webp"
        if not pdf_zh_path.exists():
            raise SystemExit(f"Missing ZH PDF for {slug}: {pdf_zh_path}")
        if not pdf_en_path.exists():
            raise SystemExit(f"Missing EN PDF for {slug}: {pdf_en_path}")
        if not preview_path.exists():
            raise SystemExit(f"Missing preview for {slug}: {preview_path}")
        m["_pdf_zh_rel"] = f"./models/{slug}/{slug}.pdf"
        m["_pdf_en_rel"] = f"./models/{slug}/{slug}-en.pdf"
        m["_preview_rel"] = f"./models/{slug}/preview.webp"
        m["_pdf_zh_kb"] = max(1, round(pdf_zh_path.stat().st_size / 1024))
        m["_pdf_en_kb"] = max(1, round(pdf_en_path.stat().st_size / 1024))
    return models


def theme_boot_script() -> str:
    return """<script>
    (function() {
        try {
            const urlParams = new URLSearchParams(window.location.search);
            const urlTheme = urlParams.get('theme');
            if (urlTheme === 'dark' || urlTheme === 'light') {
                localStorage.setItem('theme', urlTheme);
            }
            const savedTheme = localStorage.getItem('theme');
            const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
            const theme = savedTheme || (prefersDark ? 'dark' : 'light');
            if (theme === 'dark') {
                document.documentElement.setAttribute('data-theme', 'dark');
            }
        } catch (e) {}
    })();
    </script>"""


def render_card(m: dict) -> str:
    slug = html.escape(m["slug"])
    title_zh = html.escape(m["title"]["zh"])
    title_en = html.escape(m["title"].get("en") or m["title"]["zh"])
    summary_zh = html.escape(m["summary"]["zh"])
    summary_en = html.escape(m["summary"].get("en") or m["summary"]["zh"])
    size_zh = html.escape(m["size"]["zh"])
    size_en = html.escape(m["size"].get("en") or m["size"]["zh"])
    pages = int(m["pages"])
    pages_zh = f"{pages} 页 A4"
    pages_en = f"{pages} A4 {'page' if pages == 1 else 'pages'}"
    pdf_zh_rel = html.escape(m["_pdf_zh_rel"])
    pdf_en_rel = html.escape(m["_pdf_en_rel"])
    preview_rel = html.escape(m["_preview_rel"])
    pdf_zh_kb = m["_pdf_zh_kb"]
    pdf_en_kb = m["_pdf_en_kb"]

    return f"""            <article class="model-card">
                <button
                    class="model-preview-btn"
                    type="button"
                    data-preview-src="{preview_rel}"
                    data-title-zh="{title_zh}"
                    data-title-en="{title_en}"
                    data-size-zh="{size_zh}"
                    data-size-en="{size_en}"
                    aria-label="查看大图：{title_zh}"
                >
                    <img src="{preview_rel}" alt="{title_zh}" width="1200" height="900" decoding="async">
                    <span class="preview-zoom-hint" aria-hidden="true">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                            <circle cx="11" cy="11" r="7"></circle>
                            <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
                            <line x1="11" y1="8" x2="11" y2="14"></line>
                            <line x1="8" y1="11" x2="14" y2="11"></line>
                        </svg>
                    </span>
                </button>
                <div class="model-body">
                    <h2 class="model-title" data-lang="zh">{title_zh}</h2>
                    <h2 class="model-title" data-lang="en" hidden>{title_en}</h2>
                    <p class="model-summary" data-lang="zh">{summary_zh}</p>
                    <p class="model-summary" data-lang="en" hidden>{summary_en}</p>
                    <div class="model-meta">
                        <span class="meta-chip" data-lang="zh">{pages_zh}</span>
                        <span class="meta-chip" data-lang="en" hidden>{pages_en}</span>
                        <span class="meta-chip" data-lang="zh">{size_zh}</span>
                        <span class="meta-chip" data-lang="en" hidden>{size_en}</span>
                        <span class="meta-chip" data-lang="zh">PDF · {pdf_zh_kb} KB</span>
                        <span class="meta-chip" data-lang="en" hidden>PDF · {pdf_en_kb} KB</span>
                    </div>
                    <a class="download-btn" data-lang="zh" href="{pdf_zh_rel}" download="{slug}.pdf" data-slug="{slug}-zh">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                            <polyline points="7 10 12 15 17 10"></polyline>
                            <line x1="12" y1="15" x2="12" y2="3"></line>
                        </svg>
                        <span>下载 A4 PDF</span>
                    </a>
                    <a class="download-btn" data-lang="en" hidden href="{pdf_en_rel}" download="{slug}-en.pdf" data-slug="{slug}-en">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                            <polyline points="7 10 12 15 17 10"></polyline>
                            <line x1="12" y1="15" x2="12" y2="3"></line>
                        </svg>
                        <span>Download A4 PDF</span>
                    </a>
                </div>
            </article>"""


def render_index(models: list[dict], ver: str) -> str:
    origin = SITE["origin"].rstrip("/") + "/"
    first_preview = f"{SITE['origin'].rstrip('/')}/models/{models[0]['slug']}/preview.webp"
    cards = "\n".join(render_card(m) for m in models)

    json_ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": TITLE["zh"],
        "alternateName": TITLE["en"],
        "url": origin,
        "description": DESCRIPTION["zh"],
        "inLanguage": ["zh-CN", "en"],
        "author": {"@type": "Person", "name": "Victor42", "url": SITE["parentSite"]},
    }

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html.escape(TITLE['zh'])}</title>

    <meta name="description" content="{html.escape(DESCRIPTION['zh'])}">
    <meta name="author" content="Victor42">
    <meta name="robots" content="index, follow">
    <link rel="canonical" href="{html.escape(origin)}">

    <link rel="alternate" hreflang="zh-CN" href="{html.escape(origin)}">
    <link rel="alternate" hreflang="en" href="{html.escape(origin)}">
    <link rel="alternate" hreflang="x-default" href="{html.escape(origin)}">

    <meta property="og:type" content="website">
    <meta property="og:title" content="{html.escape(TITLE['zh'])}">
    <meta property="og:description" content="{html.escape(DESCRIPTION['zh'])}">
    <meta property="og:url" content="{html.escape(origin)}">
    <meta property="og:site_name" content="{SITE_NAME}">
    <meta property="og:locale" content="zh_CN">
    <meta property="og:locale:alternate" content="en_US">
    <meta property="og:image" content="{html.escape(first_preview)}">

    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{html.escape(TITLE['zh'])}">
    <meta name="twitter:description" content="{html.escape(DESCRIPTION['zh'])}">
    <meta name="twitter:image" content="{html.escape(first_preview)}">

    <meta name="theme-color" content="#2A9D8F">
    <link rel="icon" type="image/svg+xml" href="./favicon.svg">
    <link rel="sitemap" type="application/xml" title="Sitemap" href="/sitemap.xml">

    <script defer src="./assets/analytics.js?v={ver}"></script>
    <script type="application/ld+json">
{json.dumps(json_ld, ensure_ascii=False, indent=2)}
    </script>
    <link rel="stylesheet" href="./assets/style.css?v={ver}">
    {theme_boot_script()}
    <script type="application/json" id="site-data">{json.dumps(SITE, ensure_ascii=False)}</script>
</head>
<body>
    <button class="theme-toggle" id="theme-toggle" aria-label="切换深色模式" type="button">
        <span class="theme-icon" aria-hidden="true">🌙</span>
    </button>
    <button class="lang-toggle" id="lang-toggle" aria-label="切换语言" type="button">
        <span class="lang-icon" aria-hidden="true">🌐</span>
        <span class="lang-text">EN</span>
    </button>

    <div class="container">
        <header class="site-header">
            <a class="parent-link" id="parent-link" href="{html.escape(SITE['parentSite'])}">← 小玩意</a>
            <h1 class="site-title" data-lang="zh">{html.escape(TITLE['zh'])}</h1>
            <h1 class="site-title" data-lang="en" hidden>{html.escape(TITLE['en'])}</h1>
            <p class="site-subtitle" data-lang="zh">{html.escape(DESCRIPTION['zh'])}</p>
            <p class="site-subtitle" data-lang="en" hidden>{html.escape(DESCRIPTION['en'])}</p>
        </header>

        <main class="model-grid" aria-label="Papercraft models">
{cards}
        </main>

        <footer class="footer">
            <p id="footer-text"></p>
        </footer>
    </div>

    <div class="lightbox" id="lightbox" role="dialog" aria-modal="true" aria-hidden="true">
        <button class="lightbox-close" id="lightbox-close" type="button" aria-label="关闭大图">&times;</button>
        <div class="lightbox-stage">
            <img class="lightbox-img" id="lightbox-img" src="" alt="">
            <p class="lightbox-caption" id="lightbox-caption"></p>
        </div>
    </div>

    <script src="./assets/main.js?v={ver}"></script>
</body>
</html>
"""


def render_sitemap(models: list[dict]) -> str:
    origin = SITE["origin"].rstrip("/") + "/"
    latest = max((str(m.get("updated") or date.today().isoformat()) for m in models), default=date.today().isoformat())
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        "  <url>\n"
        f"    <loc>{html.escape(origin)}</loc>\n"
        f"    <lastmod>{html.escape(latest)}</lastmod>\n"
        "    <changefreq>weekly</changefreq>\n"
        "    <priority>1.0</priority>\n"
        "  </url>\n"
        "</urlset>\n"
    )


def main() -> None:
    models = load_models()
    ver = asset_version()
    (ROOT / "index.html").write_text(render_index(models, ver), encoding="utf-8")
    (ROOT / "sitemap.xml").write_text(render_sitemap(models), encoding="utf-8")
    print(f"Built index.html ({len(models)} models, asset v={ver}) and sitemap.xml")


if __name__ == "__main__":
    main()
