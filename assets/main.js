/*
 * File: main.js
 * Project: papercraft
 * Description: Theme toggle, zh/en language toggle, lightbox preview, footer & download tracking
 */

(function () {
    'use strict';

    let currentLanguage = 'zh';
    let siteData = {};

    const UI_TEXT = {
        zh: {
            themeToggle: '切换深色模式',
            langToggle: '切换语言',
            parentLink: '← 小玩意',
            closeLightbox: '关闭大图',
            pageTitle: 'Victor42 · 纸模工坊'
        },
        en: {
            themeToggle: 'Toggle dark mode',
            langToggle: 'Switch language',
            parentLink: '← Gadgets',
            closeLightbox: 'Close preview',
            pageTitle: 'Victor42 · Papercraft'
        }
    };

    function readSiteData() {
        const el = document.getElementById('site-data');
        if (!el) return {};
        try {
            return JSON.parse(el.textContent || '{}');
        } catch (e) {
            return {};
        }
    }

    function updateThemeButton() {
        const btn = document.getElementById('theme-toggle');
        if (!btn) return;
        const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
        const icon = btn.querySelector('.theme-icon');
        if (icon) icon.textContent = isDark ? '☀️' : '🌙';
        btn.setAttribute('aria-label', UI_TEXT[currentLanguage].themeToggle);
    }

    function initTheme() {
        updateThemeButton();
        const btn = document.getElementById('theme-toggle');
        if (!btn) return;
        btn.addEventListener('click', function () {
            const isDark = document.documentElement.getAttribute('data-theme') === 'dark';
            const next = isDark ? 'light' : 'dark';
            if (next === 'dark') {
                document.documentElement.setAttribute('data-theme', 'dark');
            } else {
                document.documentElement.removeAttribute('data-theme');
            }
            try {
                localStorage.setItem('theme', next);
            } catch (e) {}
            updateThemeButton();
        });
    }

    function applyLanguage(lang, syncUrl) {
        currentLanguage = lang === 'en' ? 'en' : 'zh';
        try {
            localStorage.setItem('language', currentLanguage);
        } catch (e) {}

        if (syncUrl) {
            try {
                const url = new URL(window.location.href);
                url.searchParams.set('lang', currentLanguage);
                window.history.replaceState({}, '', url);
            } catch (e) {}
        }

        document.documentElement.lang = currentLanguage === 'zh' ? 'zh-CN' : 'en';
        document.title = UI_TEXT[currentLanguage].pageTitle;

        document.querySelectorAll('[data-lang]').forEach(function (el) {
            el.hidden = el.getAttribute('data-lang') !== currentLanguage;
        });

        const langBtn = document.getElementById('lang-toggle');
        if (langBtn) {
            const txt = langBtn.querySelector('.lang-text');
            if (txt) txt.textContent = currentLanguage === 'zh' ? 'EN' : '中文';
            langBtn.setAttribute('aria-label', UI_TEXT[currentLanguage].langToggle);
        }

        const parentLink = document.getElementById('parent-link');
        if (parentLink) {
            parentLink.textContent = UI_TEXT[currentLanguage].parentLink;
        }

        const closeBtn = document.getElementById('lightbox-close');
        if (closeBtn) {
            closeBtn.setAttribute('aria-label', UI_TEXT[currentLanguage].closeLightbox);
        }

        updateThemeButton();
        renderFooter();
    }

    function initLanguage() {
        const urlParams = new URLSearchParams(window.location.search);
        const urlLang = urlParams.get('lang');
        let savedLang = null;
        try {
            savedLang = localStorage.getItem('language');
        } catch (e) {}

        const initial = (urlLang === 'zh' || urlLang === 'en')
            ? urlLang
            : (savedLang === 'zh' || savedLang === 'en' ? savedLang : 'zh');

        applyLanguage(initial, false);

        const langBtn = document.getElementById('lang-toggle');
        if (langBtn) {
            langBtn.addEventListener('click', function () {
                applyLanguage(currentLanguage === 'zh' ? 'en' : 'zh', true);
            });
        }
    }

    function renderFooter() {
        const footer = document.getElementById('footer-text');
        if (!footer) return;
        footer.textContent = '';

        const prefix = document.createTextNode(
            currentLanguage === 'zh' ? '由 ' : 'Created by '
        );
        const authorLink = document.createElement('a');
        authorLink.href = siteData.parentSite || 'https://victor42.work/';
        authorLink.target = '_blank';
        authorLink.rel = 'noopener noreferrer';
        authorLink.textContent = 'Victor42';

        const mid = document.createTextNode(' & ');

        const vikLink = document.createElement('a');
        vikLink.href = 'https://github.com/agent-vik/about-me';
        vikLink.target = '_blank';
        vikLink.rel = 'noopener noreferrer';
        vikLink.textContent = 'Agent Vik';

        const sep = document.createTextNode(' · ');

        const codeLink = document.createElement('a');
        codeLink.href = siteData.github || 'https://github.com/agent-vik/papercraft';
        codeLink.target = '_blank';
        codeLink.rel = 'noopener noreferrer';
        codeLink.textContent = 'Code';

        footer.appendChild(prefix);
        footer.appendChild(authorLink);
        footer.appendChild(mid);
        footer.appendChild(vikLink);
        footer.appendChild(sep);
        footer.appendChild(codeLink);
    }

    function initLightbox() {
        const lightbox = document.getElementById('lightbox');
        const lbImg = document.getElementById('lightbox-img');
        const lbCaption = document.getElementById('lightbox-caption');
        const lbClose = document.getElementById('lightbox-close');
        if (!lightbox || !lbImg || !lbCaption || !lbClose) return;

        let lastTrigger = null;

        function openLightbox(trigger) {
            lastTrigger = trigger;
            const src = trigger.getAttribute('data-preview-src') || '';
            const title = currentLanguage === 'en'
                ? (trigger.getAttribute('data-title-en') || trigger.getAttribute('data-title-zh') || '')
                : (trigger.getAttribute('data-title-zh') || '');
            const size = currentLanguage === 'en'
                ? (trigger.getAttribute('data-size-en') || '')
                : (trigger.getAttribute('data-size-zh') || '');

            lbImg.src = src;
            lbImg.alt = title;
            lbCaption.textContent = size ? `${title} — ${size}` : title;
            lightbox.classList.add('is-open');
            lightbox.setAttribute('aria-hidden', 'false');
            document.body.style.overflow = 'hidden';
            lbClose.focus();
        }

        function closeLightbox() {
            if (!lightbox.classList.contains('is-open')) return;
            lightbox.classList.remove('is-open');
            lightbox.setAttribute('aria-hidden', 'true');
            document.body.style.overflow = '';
            if (lastTrigger && typeof lastTrigger.focus === 'function') {
                lastTrigger.focus();
            }
        }

        document.querySelectorAll('.model-preview-btn').forEach(function (btn) {
            btn.addEventListener('click', function () {
                openLightbox(btn);
            });
        });

        lbClose.addEventListener('click', closeLightbox);
        lightbox.addEventListener('click', function (e) {
            if (e.target === lightbox) closeLightbox();
        });
        document.addEventListener('keydown', function (e) {
            if (e.key === 'Escape') closeLightbox();
        });
    }

    function initDownloadTracking() {
        document.querySelectorAll('.download-btn[data-slug]').forEach(function (link) {
            link.addEventListener('click', function () {
                const slug = link.getAttribute('data-slug');
                if (slug && window.PapercraftAnalytics && typeof window.PapercraftAnalytics.trackDownload === 'function') {
                    window.PapercraftAnalytics.trackDownload(slug);
                }
            });
        });
    }

    document.addEventListener('DOMContentLoaded', function () {
        siteData = readSiteData();
        initTheme();
        initLanguage();
        initLightbox();
        initDownloadTracking();
    });
})();
