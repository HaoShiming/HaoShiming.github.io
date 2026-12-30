#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Static site generator for haoshiming.github.io.

Run:  python3 scripts/build_site.py
Inputs: content/papers.json, scripts/partials/*.html, scripts/figures.py
Outputs: index.html, about.html, research.html, publications.html, service.html,
         contact.html, papers/*.html, sitemap.xml
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import figures  # noqa: E402

SITE = "https://haoshiming.github.io"
EMAIL = "haoshiming@ynu.edu.cn"
VERSION = "20261230c"
ORDER = [f"P{i:02d}" for i in range(1, 16)]
PAPERS = json.loads((ROOT / "content" / "papers.json").read_text(encoding="utf-8"))
BY_SLUG = {p["slug"]: p for p in PAPERS.values()}
BY_NO = {p["no"]: p for p in PAPERS.values()}

NAV = [
    ("about", "about.html", "关于", "About", "01"),
    ("research", "research.html", "研究", "Research", "02"),
    ("publications", "publications.html", "论文", "Publications", "03"),
    ("service", "service.html", "服务", "Service", "04"),
    ("contact", "contact.html", "联系", "Contact", "05"),
]

OFFICE_ZH = "云南省昆明市呈贡区大学城东外环南路，云南大学呈贡校区法学院 2115 室"
OFFICE_EN = "Room 2115, School of Law, Yunnan University (Chenggong Campus), East Outer Ring South Road, University Town, Chenggong District, Kunming, Yunnan 650500, China"
OFFICE_SHORT_ZH = "云南大学呈贡校区法学院 2115 室"
OFFICE_SHORT_EN = "Room 2115, School of Law, Yunnan University (Chenggong Campus)"

PROFILES = [
    ("Google Scholar", "https://scholar.google.com/citations?user=v9blJT8AAAAJ&amp;hl=zh-CN"),
    ("ORCID", "https://orcid.org/0009-0008-3974-4740"),
    ("GitHub", "https://github.com/HaoShiming"),
]


def e(text) -> str:
    return escape(str(text), quote=False)


def ea(text) -> str:
    return escape(str(text), quote=True)


def section_marker(no, zh, en, extra=""):
    return (f'<div class="section-marker reveal {extra}"><span class="marker-no">{no}</span>'
            f'<span class="marker-line" aria-hidden="true"></span>'
            f'<span class="marker-label"><span data-lang="zh">{zh}</span><span data-lang="en">{en}</span></span></div>')


def split_venue(text):
    text = text.strip()
    if text.startswith("《"):
        i = text.index("》") + 1
        return text[:i], text[i:].strip()
    m = re.search(r"\s+(?=\d)", text)
    if m:
        return text[:m.start()].strip(), text[m.start():].strip()
    return text, ""


def venue_full(p, lang):
    name, detail = split_venue(p["venue_zh"] if lang == "zh" else p["venue_en"])
    if p["kind"] == "zh" and lang == "zh":
        return f'<span class="venue-cn">{e(name)}</span><span class="venue-detail">{e(detail)}</span>'
    return f'<em>{e(name)}</em><span class="venue-detail">{e(detail)}</span>'


# ---------------------------------------------------------------------------
# Shared shell
# ---------------------------------------------------------------------------
def base_jsonld(canonical_url, title_zh, desc_zh, extra=None):
    graph = [
        {
            "@type": "WebSite",
            "@id": SITE + "/#website",
            "url": SITE + "/",
            "name": "郝士铭 Kevin Hao — Law, measured.",
            "inLanguage": ["zh-CN", "en"],
            "publisher": {"@id": SITE + "/#person"},
        },
        {
            "@type": "Person",
            "@id": SITE + "/#person",
            "name": "郝士铭",
            "alternateName": ["Shiming Hao", "Kevin Hao", "Hao Shiming"],
            "url": SITE + "/",
            "image": SITE + "/assets/img/kevin-hao.jpg",
            "jobTitle": "助理教授 / Assistant Professor",
            "email": "mailto:" + EMAIL,
            "affiliation": {
                "@type": "CollegeOrUniversity",
                "name": "云南大学法学院 / School of Law, Yunnan University",
            },
            "alumniOf": [
                {"@type": "CollegeOrUniversity", "name": "湖南大学法学院 / Hunan University School of Law"}
            ],
            "knowsAbout": ["定量法学", "因果推断", "计算社会科学", "犯罪学", "法律经济学", "非参数估计", "损害赔偿量定"],
            "sameAs": [
                "https://scholar.google.com/citations?user=v9blJT8AAAAJ&hl=zh-CN",
                "https://orcid.org/0009-0008-3974-4740",
                "https://github.com/HaoShiming",
            ],
            "address": {
                "@type": "PostalAddress",
                "streetAddress": OFFICE_ZH,
                "postalCode": "650500",
                "addressLocality": "昆明市",
                "addressRegion": "云南省",
                "addressCountry": "CN",
            },
        },
        {
            "@type": "WebPage",
            "@id": canonical_url + "#webpage",
            "url": canonical_url,
            "name": title_zh,
            "description": desc_zh,
            "isPartOf": {"@id": SITE + "/#website"},
            "about": {"@id": SITE + "/#person"},
            "inLanguage": "zh-CN",
        },
    ]
    if extra:
        graph.extend(extra)
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))


def head_and_header(page, title_zh, title_en, desc_zh, desc_en, active="", prefix="",
                    solid=True, body_class="page-inner", canonical="", jsonld_extra=None):
    css = f"{prefix}assets/css/style.css?v={VERSION}"
    js = f"{prefix}assets/js/main.js?v={VERSION}"
    home_index = f"{prefix}index.html" if prefix or page != "home" else "index.html"
    canonical_url = canonical or (SITE + "/" + ("" if page == "home" else ""))
    ld_json = base_jsonld(canonical_url, title_zh, desc_zh, jsonld_extra).replace("</", "<\\/")
    # canonical passed explicitly by callers
    head = f'''<!DOCTYPE html>
<html lang="zh-CN" data-lang="zh">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title_zh)}</title>
  <meta name="description" content="{ea(desc_zh)}">
  <meta name="author" content="郝士铭 Kevin Hao">
  <meta name="robots" content="index,follow,max-image-preview:large">
  <meta name="theme-color" content="#F3EEE4">
  <link rel="canonical" href="{canonical_url}">
  <link rel="sitemap" type="application/xml" href="{SITE}/sitemap.xml">
  <meta property="og:type" content="{'profile' if page == 'home' else 'website'}">
  <meta property="og:site_name" content="郝士铭 Kevin Hao">
  <meta property="og:locale" content="zh_CN">
  <meta property="og:locale:alternate" content="en_US">
  <meta property="og:url" content="{canonical_url}">
  <meta property="og:title" content="{ea(title_zh)}">
  <meta property="og:description" content="{ea(desc_zh)}">
  <meta property="og:image" content="{SITE}/assets/img/kevin-hao.jpg">
  <meta property="og:image:width" content="864">
  <meta property="og:image:height" content="1152">
  <meta property="og:image:alt" content="郝士铭（Kevin Hao）">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{ea(title_zh)}">
  <meta name="twitter:description" content="{ea(desc_zh)}">
  <meta name="twitter:image" content="{SITE}/assets/img/kevin-hao.jpg">
  <link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="{prefix}assets/apple-touch-icon.png">
  <link rel="preload" href="{prefix}assets/fonts/fraunces-latin-full-normal.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="{prefix}assets/fonts/fraunces-latin-full-italic.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="{prefix}assets/fonts/manrope-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="{css}">
  <link rel="stylesheet" href="{prefix}assets/css/pages.css?v={VERSION}">
  <script>
    (function () {{
      var lang = null;
      try {{
        lang = localStorage.getItem('kh-lang');
        if (!lang) {{
          var m = location.search.match(/[?&]lang=(zh|en)/);
          if (m) lang = m[1];
        }}
      }} catch (e) {{}}
      if (lang === 'en' || lang === 'zh') {{
        document.documentElement.dataset.lang = lang;
        document.documentElement.lang = lang === 'zh' ? 'zh-CN' : 'en';
      }}
      document.documentElement.classList.add('js');
    }})();
  </script>
  <script type="application/ld+json">{ld_json}</script>
</head>
<body class="{body_class}" data-page="{page}" data-title-zh="{ea(title_zh)}" data-title-en="{ea(title_en)}" data-desc-zh="{ea(desc_zh)}" data-desc-en="{ea(desc_en)}">
  <a class="skip-link" href="#main">
    <span data-lang="zh">跳到主要内容</span><span data-lang="en">Skip to content</span>
  </a>
  <div class="scroll-progress" aria-hidden="true"><span id="scrollBar"></span></div>
'''
    if page != "home":
        head += '''
  <aside class="page-rail" aria-hidden="true">
    <span class="rail-dot"></span>
    <span class="rail-text">Hao Shiming · Quantitative Jurisprudence</span>
    <span class="rail-line"></span>
    <span class="rail-year">2026</span>
  </aside>
'''
    solid_cls = " site-header--solid" if solid else ""
    links = []
    mob = []
    for key, href, zh, en, no in NAV:
        cls_attr = ' class="is-active" aria-current="page"' if key == active else ''
        links.append(
            f'<a href="{prefix}{href}"{cls_attr}>'
            f'<span class="nav-no">{no}</span><span data-lang="zh">{zh}</span><span data-lang="en">{en}</span></a>'
        )
        mob.append(
            f'<a href="{prefix}{href}"{cls_attr}>'
            f'<span class="m-no">{no}</span><span class="m-label"><span data-lang="zh">{zh}</span><span data-lang="en">{en}</span></span>'
            f'<span class="m-arrow">↗</span></a>'
        )
    head += f'''
  <header class="site-header{solid_cls}" id="siteHeader">
    <div class="header-inner">
      <a class="brand" href="{home_index}" aria-label="郝士铭 Kevin Hao — 首页 / Home">
        <span class="seal seal--brand" aria-hidden="true">郝</span>
        <span class="brand-text">
          <span class="brand-cn">郝士铭</span>
          <span class="brand-en">KEVIN HAO</span>
        </span>
      </a>
      <nav class="primary-nav" aria-label="主导航 / Primary navigation">
        {''.join(links)}
      </nav>
      <div class="header-actions">
        <div class="lang-switch" role="group" aria-label="语言 / Language">
          <button type="button" data-set-lang="zh" aria-pressed="true" lang="zh-CN">中</button>
          <button type="button" data-set-lang="en" aria-pressed="false" lang="en">EN</button>
        </div>
        <button class="menu-toggle" id="menuToggle" type="button" aria-expanded="false" aria-controls="mobileMenu" aria-label="打开菜单 / Open menu">
          <span></span><span></span>
        </button>
      </div>
    </div>
  </header>

  <div class="mobile-menu" id="mobileMenu" aria-hidden="true">
    <nav class="mobile-nav" aria-label="移动端导航 / Mobile navigation">
      {''.join(mob)}
    </nav>
    <div class="mobile-menu-foot">
      <a href="mailto:{EMAIL}">{EMAIL}</a>
      <span>云南大学法学院 · 昆明 / Yunnan University · Kunming</span>
    </div>
  </div>
'''
    return head


def footer(prefix=""):
    return f'''
  <footer class="site-footer">
    <div class="container">
      <div class="footer-main">
        <div class="footer-brand">
          <a class="brand brand--footer" href="{prefix}index.html">
            <span class="seal seal--brand" aria-hidden="true">郝</span>
            <span class="brand-text"><span class="brand-cn">郝士铭</span><span class="brand-en">KEVIN HAO</span></span>
          </a>
          <p class="footer-claim"><span data-lang="zh">以数理，问法理。</span><span data-lang="en">Law, measured.</span></p>
          <p class="footer-intro"><span data-lang="zh">云南大学法学院助理教授，云南省“兴滇英才”高层次青年人才。</span><span data-lang="en">Assistant Professor, School of Law, Yunnan University · Yunnan “Xingdian Talent” Young High-level Talent.</span></p>
        </div>
        <div class="footer-col">
          <h2 class="footer-head"><span data-lang="zh">目录</span><span data-lang="en">Explore</span></h2>
          {''.join(f'<a href="{prefix}{href}"><span data-lang="zh">{zh}</span><span data-lang="en">{en}</span></a>' for _, href, zh, en, _ in NAV)}
        </div>
        <div class="footer-col">
          <h2 class="footer-head"><span data-lang="zh">学术主页</span><span data-lang="en">Profiles</span></h2>
          {''.join(f'<a href="{url}" target="_blank" rel="noopener noreferrer">{name} <span aria-hidden="true">↗</span></a>' for name, url in PROFILES)}
          <a href="mailto:{EMAIL}">Email <span aria-hidden="true">↗</span></a>
        </div>
        <div class="footer-col footer-office">
          <h2 class="footer-head"><span data-lang="zh">办公室</span><span data-lang="en">Office</span></h2>
          <p><span data-lang="zh">{OFFICE_SHORT_ZH}<br>邮编 650500</span><span data-lang="en">{OFFICE_SHORT_EN}<br>Postcode 650500</span></p>
          <p class="footer-office-note"><span data-lang="zh">昆明 · 中国</span><span data-lang="en">Kunming · China</span></p>
        </div>
      </div>
      <div class="footer-bottom">
        <span>© 2026 郝士铭 Kevin Hao</span>
        <span>Set in Fraunces, Manrope, IBM Plex Mono &amp; Songti</span>
      </div>
    </div>
  </footer>
'''


def toast():
    return '''
  <div class="toast" id="toast" role="status" aria-live="polite">
    <span data-lang="zh">邮箱已复制到剪贴板</span><span data-lang="en">Email copied to clipboard</span>
  </div>
'''


def shell_end(prefix="", with_toast=False):
    return ((toast() if with_toast else '') +
            f'\n  <script src="{prefix}assets/js/main.js?v={VERSION}"></script>\n</body>\n</html>\n')


# ---------------------------------------------------------------------------
# HOME
# ---------------------------------------------------------------------------
INDEX_CARDS = [
    dict(key="about", no="01", kicker="About", href="about.html",
         title_zh='关于<br><em>郝士铭</em>', title_en='About<br><em>Kevin Hao</em>',
         desc_zh="从湖南大学到云南大学，一条跨越法学、数学与社会科学的学术轨迹。",
         desc_en="From Hunan University to Yunnan University—a trajectory across law, mathematics, and social science.",
         tag_zh="简介与轨迹", tag_en="Profile"),
    dict(key="research", no="02", kicker="Research", href="research.html",
         title_zh='研究<br><em>版图</em>', title_en='Research<br><em>atlas</em>',
         desc_zh="因果推断、计算法学与法律经济学、犯罪学、司法实证：四个彼此咬合的方向。",
         desc_en="Causal inference, computational law and economics, criminology, and empirical adjudication: four interlocking fields.",
         tag_zh="四个方向", tag_en="Four fields"),
    dict(key="publications", no="03", kicker="Publications", href="publications.html",
         title_zh='论文与<br><em>导读</em>', title_en='Papers &amp;<br><em>companions</em>',
         desc_zh="15 篇论文，每篇一份中英文导读、原创图表与 PDF 原文。",
         desc_en="Fifteen papers, each with a bilingual companion essay, original figures, tables, and the PDF.",
         tag_zh="15 篇 · 3 英文 · 12 中文", tag_en="15 papers · 3 EN · 12 ZH"),
    dict(key="service", no="04", kicker="Service", href="service.html",
         title_zh='编辑台与<br><em>审稿场</em>', title_en='Editorial<br><em>desk</em>',
         desc_zh="PLOS ONE 学术编辑，以及多本期刊的匿名审稿。",
         desc_en="Academic Editor at PLOS ONE and anonymous reviewer for several journals.",
         tag_zh="学术共同体", tag_en="Scholarly commons"),
    dict(key="contact", no="05", kicker="Contact", href="contact.html",
         title_zh='联系与<br><em>到访</em>', title_en='Contact &amp;<br><em>visit</em>',
         desc_zh="邮箱、学术主页，以及云南大学呈贡校区法学院 2115 室的办公室地址。",
         desc_en="Email, academic profiles, and the office at Room 2115, School of Law, Yunnan University.",
         tag_zh="昆明 · 呈贡", tag_en="Kunming · Chenggong"),
]


def index_card(c):
    return f'''
        <a class="index-card index-card--{c['key']}" href="{c['href']}">
          <div class="index-top">
            <span class="index-no">{c['no']}</span>
            <span class="index-kicker">{c['kicker']}</span>
            <span class="index-arrow" aria-hidden="true">↗</span>
          </div>
          <h3 class="index-title"><span data-lang="zh">{c['title_zh']}</span><span data-lang="en">{c['title_en']}</span></h3>
          <p class="index-desc" data-lang="zh">{c['desc_zh']}</p>
          <p class="index-desc" data-lang="en">{c['desc_en']}</p>
          <div class="index-foot"><span class="index-tag"><span data-lang="zh">{c['tag_zh']}</span><span data-lang="en">{c['tag_en']}</span></span><span class="index-enter"><span data-lang="zh">进入</span><span data-lang="en">Enter</span> <span aria-hidden="true">→</span></span></div>
        </a>'''


def work_card(p):
    badge = p["indexes"][0] if p["indexes"] else ("论文" if p["kind"] == "zh" else "Paper")
    pdf = (f'<a class="pub-link pub-link--pdf" href="{p["pdf"]}" target="_blank" rel="noopener"><span>PDF</span><span aria-hidden="true">↗</span></a>'
           if p.get("pdf") else
           '<span class="pub-link pub-link--pending"><span data-lang="zh">PDF 待补</span><span data-lang="en">PDF pending</span></span>')
    return f'''
          <article class="work-card reveal">
            <div class="work-top"><span class="work-no">{p['no']} / {p['year']}</span><span class="work-badge">{e(badge)}</span></div>
            <h3 class="work-title"><a href="papers/{p['slug']}.html">{e(p['title_en'])}</a></h3>
            <p class="work-gloss" data-lang="zh">{e(p['one_line_zh'])}</p>
            <p class="work-gloss" data-lang="en">{e(p['one_line_en'])}</p>
            <p class="work-venue">{venue_full(p, 'en')}</p>
            <div class="work-links">
              <a class="pub-link pub-link--essay" href="papers/{p['slug']}.html"><span data-lang="zh">论文导读</span><span data-lang="en">Companion essay</span> <span aria-hidden="true">↗</span></a>
              {pdf}
            </div>
          </article>'''


def build_home():
    hero = (ROOT / "scripts" / "partials" / "hero.html").read_text(encoding="utf-8")
    ticker = (ROOT / "scripts" / "partials" / "ticker.html").read_text(encoding="utf-8")
    hero = hero.replace('href="#research"', 'href="research.html"')
    hero = hero.replace('href="#publications"', 'href="publications.html"')
    hero = hero.replace('href="#about"', 'href="#explore"')
    tzh = "郝士铭 Kevin Hao｜定量法学 · 云南大学法学院"
    ten = "Kevin Hao (郝士铭) | Quantitative Jurisprudence · Yunnan University"
    dzh = "郝士铭（Kevin Hao），云南大学法学院助理教授，云南省“兴滇英才”高层次青年人才。研究聚焦法学、犯罪学与社会学中的定量方法、因果推断与数学建模。"
    den = "Shiming (Kevin) Hao is an Assistant Professor at Yunnan University School of Law and a Yunnan “Xingdian Talent” Young High-level Talent, working on quantitative law, causal inference, criminology, and mathematical modeling."
    html = head_and_header("home", tzh, ten, dzh, den, active="", prefix="", solid=False,
                           body_class="page-home", canonical=f"{SITE}/")
    html += f'''
  <main id="main">
{hero}

{ticker}

    <!-- ============================== EXPLORE ============================== -->
    <section class="section home-index" id="explore" aria-labelledby="exploreTitle">
      <div class="container">
        <div class="home-index-head reveal">
          {section_marker("00", "栏目导览", "Explore")}
          <div class="home-index-heading">
            <h2 class="home-index-title" id="exploreTitle">
              <span data-lang="zh">五条路径，<br>读懂这项研究。</span>
              <span data-lang="en">Five doors into<br><em>the work.</em></span>
            </h2>
            <p class="home-index-lead" data-lang="zh">这不是一页需要不断下滑的长页。请从目录中选择一个入口：每条路径都有自己的页面、自己的节奏。</p>
            <p class="home-index-lead" data-lang="en">This is not one endless scroll. Choose a door: each path has its own page and its own rhythm.</p>
          </div>
        </div>
        <div class="index-grid">
          {''.join(index_card(c) for c in INDEX_CARDS)}
        </div>
      </div>
    </section>

    <!-- ============================== SELECTED ============================== -->
    <section class="section home-selected" aria-labelledby="worksTitle">
      <div class="container">
        <div class="home-selected-head reveal">
          <div>
            {section_marker("+", "近作三篇", "Selected works")}
            <h2 class="home-selected-title" id="worksTitle">
              <span data-lang="zh">先读这三篇。</span>
              <span data-lang="en">Begin with <em>three.</em></span>
            </h2>
          </div>
          <a class="text-link" href="publications.html"><span data-lang="zh">全部 15 篇论文</span><span data-lang="en">All 15 papers</span> <span aria-hidden="true">→</span></a>
        </div>
        <div class="works-grid">
          {''.join(work_card(PAPERS[pid]) for pid in ("P01", "P02", "P03"))}
        </div>
      </div>
    </section>

    <!-- ============================== CTA ============================== -->
    <section class="home-cta">
      <div class="container home-cta-inner reveal">
        <div>
          <p class="home-cta-kicker">Contact · 联系</p>
          <h2 class="home-cta-title">
            <span data-lang="zh">把问题，<br>算清楚。</span>
            <span data-lang="en">Let’s make it<br><em>countable.</em></span>
          </h2>
        </div>
        <div class="home-cta-side">
          <p data-lang="zh">欢迎就定量法学、因果推断、计算社会科学与跨学科合作来信。</p>
          <p data-lang="en">Correspondence is welcome on quantitative law, causal inference, computational social science, and interdisciplinary collaboration.</p>
          <a class="btn btn--ink" href="contact.html"><span data-lang="zh">联系与到访</span><span data-lang="en">Contact &amp; visit</span> <span class="btn-arrow" aria-hidden="true">↗</span></a>
        </div>
      </div>
    </section>
  </main>
'''
    html += footer("")
    html += shell_end("")
    (ROOT / "index.html").write_text(html, encoding="utf-8")


# ---------------------------------------------------------------------------
# ABOUT
# ---------------------------------------------------------------------------
def build_about():
    tzh = "关于｜郝士铭 Kevin Hao"
    ten = "About | Kevin Hao (郝士铭)"
    dzh = "郝士铭，云南大学法学院助理教授，云南省“兴滇英才”高层次青年人才。本硕博毕业于湖南大学法学院，2024 年加入云南大学法学院。"
    den = "Shiming (Kevin) Hao is an Assistant Professor at Yunnan University School of Law and a Yunnan “Xingdian Talent” Young High-level Talent. He studied law at Hunan University and joined Yunnan University in 2024."
    html = head_and_header("about", tzh, ten, dzh, den, active="about",
                           body_class="page-inner page-about", canonical=f"{SITE}/about.html")
    html += f'''
  <main id="main">
    <section class="page-hero" aria-labelledby="pageTitle">
      <div class="container">
        {section_marker("01", "关于", "About")}
        <div class="page-hero-grid">
          <div class="page-hero-main reveal">
            <h1 class="page-title" id="pageTitle">
              <span data-lang="zh">从裁判文书，<br>到因果曲线。</span>
              <span data-lang="en">From judicial records<br>to <em>causal curves.</em></span>
            </h1>
          </div>
          <div class="page-hero-side reveal">
            <p class="page-lead" data-lang="zh">把法律问题当作可检验的科学问题，用模型、数据与证据回答它。</p>
            <p class="page-lead" data-lang="en">Treating legal questions as testable scientific questions—and answering them with models, data, and evidence.</p>
            <p class="page-hero-meta">YUNNAN UNIVERSITY · SCHOOL OF LAW · KUNMING</p>
          </div>
        </div>
      </div>
    </section>

    <section class="section about about-page">
      <div class="container about-grid">
        <aside class="about-left about-aside">
          <figure class="about-portrait reveal">
            <div class="about-portrait-frame">
              <picture>
                <source srcset="assets/img/kevin-hao.webp" type="image/webp">
                <img src="assets/img/kevin-hao.jpg" width="864" height="1152" alt="郝士铭（Kevin Hao）" loading="lazy">
              </picture>
            </div>
            <figcaption class="about-portrait-caption">HAO SHIMING · KEVIN — KUNMING, YUNNAN</figcaption>
          </figure>

          <div class="credo reveal">
            <span class="credo-label"><span data-lang="zh">研究主张</span><span data-lang="en">Research credo</span></span>
            <p data-lang="zh">主张跨学科交叉研究范式，把法律问题变成可检验的科学问题。</p>
            <p data-lang="en">An interdisciplinary paradigm: turning legal questions into testable scientific questions.</p>
          </div>

          <dl class="about-facts reveal">
            <div><dt><span data-lang="zh">职位</span><span data-lang="en">Position</span></dt><dd><span data-lang="zh">助理教授</span><span data-lang="en">Assistant Professor</span></dd></div>
            <div><dt><span data-lang="zh">学院</span><span data-lang="en">School</span></dt><dd><span data-lang="zh">云南大学法学院</span><span data-lang="en">School of Law, Yunnan University</span></dd></div>
            <div><dt><span data-lang="zh">人才计划</span><span data-lang="en">Talent scheme</span></dt><dd><span data-lang="zh">云南省“兴滇英才”高层次青年人才</span><span data-lang="en">Yunnan “Xingdian Talent” Young High-level Talent</span></dd></div>
            <div><dt><span data-lang="zh">办公室</span><span data-lang="en">Office</span></dt><dd><span data-lang="zh">呈贡校区法学院 2115 室（邮编 650500）</span><span data-lang="en">Room 2115, School of Law, Chenggong Campus · 650500</span></dd></div>
            <div><dt>Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div>
          </dl>
        </aside>

        <div class="about-right">
          <div class="about-copy">
            <p class="about-lead reveal" data-lang="zh">郝士铭，云南大学法学院助理教授，云南省“兴滇英才”高层次青年人才。本硕博毕业于湖南大学法学院：2014 年获法学学士学位，随后硕博连读，2023 年获法学博士学位；2024 年加入云南大学法学院。</p>
            <p class="about-lead reveal" data-lang="en">Shiming (Kevin) Hao is an Assistant Professor at the School of Law, Yunnan University, and a Yunnan “Xingdian Talent” Young High-level Talent. He studied at Hunan University School of Law, earning his LL.B. in 2014 and, through a successive master’s–doctoral program, his Ph.D. in Law in 2023. He joined Yunnan University School of Law in 2024.</p>

            <p class="reveal" data-lang="zh">从本科阶段起，他便持续尝试将定量、计算与数理分析方法引入社会科学研究，主张跨学科交叉研究范式。相关成果发表于数学、法学、社会学、经济学与管理学等领域的 CLSCI、CSSCI、CSCD 中文核心期刊，以及 <em>PLOS ONE</em>、<em>Criminal Justice and Behavior</em>、<em>Discrete Dynamics in Nature and Society</em> 等国际期刊。</p>
            <p class="reveal" data-lang="en">Since his undergraduate years, he has been bringing quantitative, computational, and mathematical methods into social-science research, and he advocates an interdisciplinary paradigm. His work has appeared in leading Chinese core journals in mathematics, law, sociology, economics, and management—indexed by CLSCI, CSSCI, and CSCD—as well as in international journals including <em>PLOS ONE</em>, <em>Criminal Justice and Behavior</em>, and <em>Discrete Dynamics in Nature and Society</em>.</p>

            <p class="reveal" data-lang="zh">他目前的研究聚焦定量研究方法在法学、犯罪学、计量经济学与社会学中的运用，尤其是社会科学中因果推断的理论与方法；尤其擅长以数学建模的方式回应社会问题。</p>
            <p class="reveal" data-lang="en">His current research focuses on quantitative methods in law, criminology, econometrics, and sociology—above all the theory and methods of causal inference in the social sciences. He has a particular strength in mathematical modeling as a way of addressing social problems.</p>
          </div>

          <div class="timeline reveal">
            <div class="timeline-head">
              <span class="mono-label"><span data-lang="zh">学术轨迹</span><span data-lang="en">Trajectory</span></span>
              <span class="mono-label mono-label--muted">2014 — 2024</span>
            </div>
            <ol class="timeline-items">
              <li class="tl-item"><span class="tl-year">2014</span><h3 class="tl-title"><span data-lang="zh">法学学士</span><span data-lang="en">LL.B. in Law</span></h3><p class="tl-meta"><span data-lang="zh">湖南大学法学院</span><span data-lang="en">Hunan University School of Law</span></p></li>
              <li class="tl-item"><span class="tl-year">2023</span><h3 class="tl-title"><span data-lang="zh">法学博士</span><span data-lang="en">Ph.D. in Law</span></h3><p class="tl-meta"><span data-lang="zh">湖南大学法学院 · 硕博连读</span><span data-lang="en">Hunan University School of Law · Successive master’s–doctoral program</span></p></li>
              <li class="tl-item"><span class="tl-year">2024</span><h3 class="tl-title"><span data-lang="zh">助理教授</span><span data-lang="en">Assistant Professor</span></h3><p class="tl-meta"><span data-lang="zh">云南大学法学院 · 至今</span><span data-lang="en">Yunnan University School of Law · Present</span></p></li>
            </ol>
          </div>

          <div class="about-next reveal">
            <p><span data-lang="zh">下一步，看看这些方法如何落到四个研究方向。</span><span data-lang="en">Next, see how these methods take shape across four research fields.</span></p>
            <a class="text-link" href="research.html"><span data-lang="zh">进入研究版图</span><span data-lang="en">Explore the research atlas</span> <span aria-hidden="true">→</span></a>
          </div>
        </div>
      </div>
    </section>
  </main>
'''
    html += footer("")
    html += shell_end("")
    (ROOT / "about.html").write_text(html, encoding="utf-8")


# ---------------------------------------------------------------------------
# RESEARCH
# ---------------------------------------------------------------------------
def build_research():
    tzh = "研究｜郝士铭 Kevin Hao — 研究版图"
    ten = "Research | Kevin Hao (郝士铭) — Research Atlas"
    dzh = "研究版图：因果推断与定量方法、计算法学与法律经济学、犯罪学与实证刑事司法、损害赔偿与司法实证。"
    den = "Research atlas: causal inference and quantitative methods, computational law and law & economics, criminology and empirical justice, damages and empirical adjudication."
    fields = (ROOT / "scripts" / "partials" / "fields.html").read_text(encoding="utf-8")
    html = head_and_header("research", tzh, ten, dzh, den, active="research",
                           body_class="page-inner page-research", canonical=f"{SITE}/research.html")
    html += f'''
  <main id="main">
    <section class="atlas atlas-page" id="research" aria-labelledby="pageTitle">
      <div class="container">
        <div class="page-hero page-hero--dark page-hero--flush">
          <div class="atlas-head">
            <div class="atlas-head-left reveal">
              {section_marker("02", "研究版图", "Research Atlas")}
              <h1 class="atlas-title" id="pageTitle">
                <span data-lang="zh">问题，<br>被重新丈量。</span>
                <span data-lang="en">Questions,<br><em>re-measured.</em></span>
              </h1>
            </div>
            <div class="atlas-head-right reveal">
              <p class="atlas-lead" data-lang="zh">四个彼此咬合的方向，一条共同的方法主线：把法律与社会问题，写成可估计、可检验、可比较的模型。</p>
              <p class="atlas-lead" data-lang="en">Four interlocking fields, one methodological thread: turning questions of law and society into models that can be estimated, tested, and compared.</p>
              <div class="atlas-tags" aria-label="Indexes"><span>CLSCI</span><span>CSSCI</span><span>CSCD</span><span>JCR</span></div>
            </div>
          </div>
        </div>

        <div class="loop reveal">
          <div class="loop-head">
            <span class="loop-label">The Research Loop</span>
            <span class="loop-title" data-lang="zh">从问题到制度，再回到问题。</span>
            <span class="loop-title" data-lang="en">From question to institution—and back.</span>
          </div>
          <ol class="loop-steps">
            <li><span class="loop-no">01</span><h3><span data-lang="zh">问题</span><span data-lang="en">Question</span></h3><p data-lang="zh">从制度与现实的真问题出发。</p><p data-lang="en">Start from a real question in institutions and social life.</p></li>
            <li><span class="loop-no">02</span><h3><span data-lang="zh">形式化</span><span data-lang="en">Formalize</span></h3><p data-lang="zh">把机制写成可检验的数学表达。</p><p data-lang="en">Write the mechanism as testable mathematics.</p></li>
            <li><span class="loop-no">03</span><h3><span data-lang="zh">识别</span><span data-lang="en">Identify</span></h3><p data-lang="zh">为因果效应寻找可信的反事实。</p><p data-lang="en">Find a credible counterfactual for the causal effect.</p></li>
            <li><span class="loop-no">04</span><h3><span data-lang="zh">检验</span><span data-lang="en">Test</span></h3><p data-lang="zh">让数据与模型相互校正。</p><p data-lang="en">Let data and models correct each other.</p></li>
            <li><span class="loop-no">05</span><h3><span data-lang="zh">制度</span><span data-lang="en">Institution</span></h3><p data-lang="zh">把结论带回法律与政策。</p><p data-lang="en">Carry the findings back to law and policy.</p></li>
          </ol>
        </div>

        <div class="atlas-grid">
{fields}
        </div>

        <div class="atlas-foot reveal">
          <p><span data-lang="zh">每个方向都至少有一篇可以继续阅读的论文导读与 PDF 原文。</span><span data-lang="en">Each field opens into companion essays and the original PDFs.</span></p>
          <a class="btn btn--light" href="publications.html"><span data-lang="zh">查看全部论文</span><span data-lang="en">Browse all papers</span> <span class="btn-arrow" aria-hidden="true">→</span></a>
        </div>
      </div>
    </section>
  </main>
'''
    html += footer("")
    html += shell_end("")
    (ROOT / "research.html").write_text(html, encoding="utf-8")


# ---------------------------------------------------------------------------
# PUBLICATIONS
# ---------------------------------------------------------------------------
def pub_row(p):
    badges = "".join(f'<span class="badge badge--index">{e(b)}</span>' for b in p["indexes"])
    kind_label = "EN" if p["kind"] == "en" else "中文"
    if p["kind"] == "zh":
        title = (f'<span data-lang="zh">{e(p["title_zh"])}</span><span data-lang="en">{e(p["title_en"])}</span>')
        alt = (f'<p class="pub-alt"><span data-lang="zh">{e(p["title_en"])}</span><span data-lang="en">{e(p["title_zh"])}</span></p>')
    else:
        title = e(p["title_en"])
        alt = ""
    pdf = (f'<a class="pub-link pub-link--pdf" href="{p["pdf"]}" target="_blank" rel="noopener"><span>PDF</span><span aria-hidden="true">↗</span></a>'
           if p.get("pdf") else
           '<span class="pub-link pub-link--pending"><span data-lang="zh">PDF 待补</span><span data-lang="en">PDF pending</span></span>')
    doi = (f'<a class="doi-link" href="{p["doi"]}" target="_blank" rel="noopener noreferrer"><span>DOI</span><span aria-hidden="true">↗</span></a>'
           if p.get("doi") else "")
    topic = f'<span class="topic"><span aria-hidden="true">#</span> <span data-lang="zh">{e(p["topic_zh"])}</span><span data-lang="en">{e(p["topic_en"])}</span></span>'
    return f'''
          <article class="pub pub--{p['kind']} reveal" data-kind="{p['kind']}" data-year="{p['year']}">
            <div class="pub-year"><span class="pub-num">{p['no']}</span><span class="year">{p['year']}</span></div>
            <div class="pub-main">
              <div class="pub-meta">
                <span class="pub-kind">{kind_label}</span>
                {badges}
                {topic}
              </div>
              <h3 class="pub-title"><a href="papers/{p['slug']}.html">{title}</a></h3>
              {alt}
              <p class="pub-authors"><span data-lang="zh">{p['authors_zh']}</span><span data-lang="en">{p.get('authors_en') or p['authors_zh']}</span></p>
              <div class="pub-foot">
                <p class="pub-venue">
                  <span data-lang="zh">{venue_full(p, 'zh')}</span>
                  <span data-lang="en">{venue_full(p, 'en')}</span>
                </p>
                <div class="pub-links">
                  <a class="pub-link pub-link--essay" href="papers/{p['slug']}.html"><span data-lang="zh">论文导读</span><span data-lang="en">Companion</span> <span aria-hidden="true">↗</span></a>
                  {pdf}
                  {doi}
                </div>
              </div>
            </div>
          </article>'''


def build_publications():
    tzh = "论文｜郝士铭 Kevin Hao — 15 篇论文与中英文导读"
    ten = "Publications | Kevin Hao (郝士铭) — 15 Papers with Bilingual Companions"
    dzh = "郝士铭的 15 篇公开论文（3 篇英文、12 篇中文），每篇提供中英文导读、图表与 PDF 原文。"
    den = "Fifteen published papers by Shiming (Kevin) Hao—three in English and twelve in Chinese—each with a bilingual companion essay, figures, tables and PDF."
    html = head_and_header("publications", tzh, ten, dzh, den, active="publications",
                           body_class="page-inner page-publications", canonical=f"{SITE}/publications.html")
    rows = "".join(pub_row(PAPERS[pid]) for pid in ORDER)
    html += f'''
  <main id="main">
    <section class="page-hero page-hero--pubs" aria-labelledby="pageTitle">
      <div class="container">
        {section_marker("03", "论文", "Publications")}
        <div class="page-hero-grid">
          <div class="page-hero-main reveal">
            <h1 class="page-title" id="pageTitle">
              <span data-lang="zh">证据，<br>逐条列出。</span>
              <span data-lang="en">The record,<br><em>itemized.</em></span>
            </h1>
          </div>
          <div class="page-hero-side reveal">
            <p class="page-lead" data-lang="zh">15 篇公开论文——3 篇英文，12 篇中文——横跨法学、数学、社会学、经济学与管理学。</p>
            <p class="page-lead" data-lang="en">Fifteen published papers—three in English, twelve in Chinese—across law, mathematics, sociology, economics, and management.</p>
            <p class="pub-legend">
              <span data-lang="zh"><sup class="mk">*</sup> 通讯作者　<sup class="mk">†</sup> 本科生合著者　<sup class="mk">‡</sup> 研究生合著者</span>
              <span data-lang="en"><sup class="mk">*</sup> corresponding author　<sup class="mk">†</sup> undergraduate student co-author　<sup class="mk">‡</sup> postgraduate student co-author</span>
            </p>
          </div>
        </div>
      </div>
    </section>

    <section class="section pubs-page">
      <div class="container">
        <div class="pub-toolbar reveal">
          <div class="pub-filters" role="group" aria-label="筛选论文 / Filter publications">
            <button class="filter-btn is-active" type="button" data-filter="all" aria-pressed="true">
              <span data-lang="zh">全部</span><span data-lang="en">All</span><span class="filter-count">15</span>
            </button>
            <button class="filter-btn" type="button" data-filter="en" aria-pressed="false">
              <span>English</span><span class="filter-count">3</span>
            </button>
            <button class="filter-btn" type="button" data-filter="zh" aria-pressed="false">
              <span data-lang="zh">中文</span><span data-lang="en">Chinese</span><span class="filter-count">12</span>
            </button>
          </div>
          <p class="pub-status" aria-live="polite">
            <span data-lang="zh">显示</span><span data-lang="en">Showing</span>
            <span id="pubCount">15</span> / 15
          </p>
        </div>

        <p class="pub-hint reveal"><span data-lang="zh">点击题名或“论文导读”进入中英文专栏（含图表）；点击 PDF 直接打开原文。</span><span data-lang="en">Click a title or “Companion” for the bilingual essay with figures and tables; click PDF to open the original paper.</span></p>

        <div class="pub-list" id="pubList">
{rows}
        </div>
      </div>
    </section>
  </main>
'''
    html += footer("")
    html += shell_end("")
    (ROOT / "publications.html").write_text(html, encoding="utf-8")


# ---------------------------------------------------------------------------
# SERVICE
# ---------------------------------------------------------------------------
def build_service():
    tzh = "学术服务｜郝士铭 Kevin Hao — PLOS ONE 学术编辑与同行评审"
    ten = "Service | Kevin Hao (郝士铭) — Academic Editor at PLOS ONE & Peer Review"
    dzh = "郝士铭担任 PLOS ONE 学术编辑（Academic Editor），并为 PLOS ONE、International Journal of Offender Therapy and Comparative Criminology、《系统科学与数学》等期刊匿名审稿。"
    den = "Shiming (Kevin) Hao serves as an Academic Editor at PLOS ONE and as an anonymous reviewer for PLOS ONE, the International Journal of Offender Therapy and Comparative Criminology, the Journal of Systems Science and Mathematical Sciences, and other journals."
    html = head_and_header("service", tzh, ten, dzh, den, active="service",
                           body_class="page-inner page-service", canonical=f"{SITE}/service.html")
    html += f'''
  <main id="main">
    <section class="page-hero" aria-labelledby="pageTitle">
      <div class="container">
        {section_marker("04", "学术服务", "Service")}
        <div class="page-hero-grid">
          <div class="page-hero-main reveal">
            <h1 class="page-title" id="pageTitle">
              <span data-lang="zh">编辑台与<br>审稿场。</span>
              <span data-lang="en">At the<br><em>editorial desk.</em></span>
            </h1>
          </div>
          <div class="page-hero-side reveal">
            <p class="page-lead" data-lang="zh">除了自己的研究，他也参与学术共同体的知识生产：担任 <em>PLOS ONE</em> 学术编辑，并为多本期刊担任匿名审稿人。</p>
            <p class="page-lead" data-lang="en">Beyond his own research, he contributes to the scholarly commons—serving as an Academic Editor at <em>PLOS ONE</em> and as an anonymous reviewer for several journals.</p>
            <p class="page-hero-meta">PLOS ONE · ACADEMIC EDITOR · PEER REVIEW</p>
          </div>
        </div>
      </div>
    </section>

    <section class="section service service-page">
      <div class="container">
        <div class="service-grid">
          <article class="editor-card reveal">
            <div class="editor-top">
              <span class="editor-label">Academic Editor</span>
              <span class="editor-label">Open Science</span>
            </div>
            <div class="editor-logo">PLOS <em>ONE</em></div>
            <p class="editor-role" data-lang="zh">学术编辑</p>
            <p class="editor-role" data-lang="en">Academic Editor</p>
            <p class="editor-desc" data-lang="zh">参与开放获取出版与同行评议，服务于一项以开放科学为底色的知识事业。</p>
            <p class="editor-desc" data-lang="en">Contributing to open-access publishing and peer review, in service of a knowledge commons built on open science.</p>
            <div class="rotating-seal" aria-hidden="true">
              <svg class="seal-ring" viewBox="0 0 160 160">
                <defs><path id="sealCircle" d="M80,80 m-60,0 a60,60 0 1,1 120,0 a60,60 0 1,1 -120,0"/></defs>
                <text font-family="IBM Plex Mono, monospace" font-size="7.6" letter-spacing="2" fill="currentColor">
                  <textPath href="#sealCircle" startOffset="0">PEER REVIEW · OPEN SCIENCE · ACADEMIC EDITOR · PLOS ONE · </textPath>
                </text>
              </svg>
              <span class="seal seal--ring" aria-hidden="true">郝</span>
            </div>
          </article>

          <div class="review-panel reveal">
            <div class="review-head">
              <span class="mono-label"><span data-lang="zh">匿名审稿</span><span data-lang="en">Peer review</span></span>
              <span class="review-count">R.01 — R.03</span>
            </div>
            <ol class="review-list">
              <li>
                <span class="review-no">R.01</span>
                <div class="review-body">
                  <p class="review-journal">PLOS ONE</p>
                  <p class="review-meta"><span data-lang="zh">多学科 · 开放获取</span><span data-lang="en">Multidisciplinary · Open access</span></p>
                </div>
                <span class="review-arrow" aria-hidden="true">↗</span>
              </li>
              <li>
                <span class="review-no">R.02</span>
                <div class="review-body">
                  <p class="review-journal">International Journal of Offender Therapy and Comparative Criminology</p>
                  <p class="review-meta"><span data-lang="zh">犯罪学与刑事司法</span><span data-lang="en">Criminology &amp; criminal justice</span></p>
                </div>
                <span class="review-arrow" aria-hidden="true">↗</span>
              </li>
              <li>
                <span class="review-no">R.03</span>
                <div class="review-body">
                  <p class="review-journal"><span class="journal-cn">《系统科学与数学》</span><span class="journal-en">Journal of Systems Science and Mathematical Sciences</span></p>
                  <p class="review-meta"><span data-lang="zh">系统科学 · 数学</span><span data-lang="en">Systems science · Mathematics</span></p>
                </div>
                <span class="review-arrow" aria-hidden="true">↗</span>
              </li>
            </ol>
            <p class="review-more" data-lang="zh">以及其他多本期刊的匿名审稿人。</p>
            <p class="review-more" data-lang="en">…and several other journals.</p>
          </div>
        </div>

        <div class="service-note reveal">
          <p data-lang="zh">学术服务与研究工作相互滋养：在编辑台上，他关心的是证据是否站得住、论证是否可复核；在审稿中，他看重的是识别策略、数据质量与结论的边界。</p>
          <p data-lang="en">Research and service inform each other: at the editorial desk the question is whether the evidence holds up and the argument can be checked; in review, the focus is identification, data quality, and the limits of a claim.</p>
          <a class="text-link text-link--light" href="contact.html"><span data-lang="zh">联系与合作</span><span data-lang="en">Get in touch</span> <span aria-hidden="true">→</span></a>
        </div>
      </div>
    </section>
  </main>
'''
    html += footer("")
    html += shell_end("")
    (ROOT / "service.html").write_text(html, encoding="utf-8")


# ---------------------------------------------------------------------------
# CONTACT
# ---------------------------------------------------------------------------
def build_contact():
    tzh = "联系与到访｜郝士铭 Kevin Hao — 云南大学法学院"
    ten = "Contact & Visit | Kevin Hao (郝士铭) — School of Law, Yunnan University"
    dzh = "联系郝士铭：邮箱 haoshiming@ynu.edu.cn；办公室：云南省昆明市呈贡区大学城东外环南路云南大学呈贡校区法学院 2115 室，邮编 650500。"
    den = "Contact Shiming (Kevin) Hao: haoshiming@ynu.edu.cn; office: Room 2115, School of Law, Yunnan University (Chenggong Campus), East Outer Ring South Road, University Town, Chenggong District, Kunming, Yunnan 650500, China."
    html = head_and_header("contact", tzh, ten, dzh, den, active="contact",
                           body_class="page-inner page-contact", canonical=f"{SITE}/contact.html")
    html += f'''
  <main id="main">
    <section class="page-hero page-hero--contact" aria-labelledby="pageTitle">
      <div class="container">
        {section_marker("05", "联系", "Contact")}
        <div class="page-hero-grid">
          <div class="page-hero-main reveal">
            <h1 class="page-title" id="pageTitle">
              <span data-lang="zh">把问题，<br>算清楚。</span>
              <span data-lang="en">Let’s make it<br><em>countable.</em></span>
            </h1>
          </div>
          <div class="page-hero-side reveal">
            <p class="page-lead" data-lang="zh">欢迎就定量法学、因果推断、计算社会科学与跨学科合作来信；也欢迎到昆明呈贡校区法学院见面。</p>
            <p class="page-lead" data-lang="en">Correspondence is welcome on quantitative law, causal inference, computational social science, and interdisciplinary collaboration—and so is a visit to Chenggong.</p>
            <p class="page-hero-meta">KUNMING · CHENGGONG · GMT+8</p>
          </div>
        </div>
      </div>
    </section>

    <section class="section contact-sheet">
      <div class="container">
        <div class="contact-layout">
          <div class="contact-primary reveal">
            <p class="contact-label">Email / 电子邮箱</p>
            <div class="email-row">
              <a class="email-link" href="mailto:{EMAIL}">{EMAIL}</a>
              <button class="copy-btn" type="button" data-copy-email="{EMAIL}" aria-label="复制邮箱地址 / Copy email address">
                <span class="copy-idle"><span data-lang="zh">复制</span><span data-lang="en">Copy</span></span>
                <span class="copy-ok"><span data-lang="zh">已复制 ✓</span><span data-lang="en">Copied ✓</span></span>
              </button>
            </div>

            <p class="contact-label contact-label--spaced">Profiles / 学术主页</p>
            <div class="social-grid" aria-label="学术主页与联系方式 / Profiles">
              <a class="social-link" href="https://scholar.google.com/citations?user=v9blJT8AAAAJ&amp;hl=zh-CN" target="_blank" rel="noopener noreferrer"><span class="social-no">01</span><span class="social-name">Google Scholar</span><span class="social-arrow" aria-hidden="true">↗</span></a>
              <a class="social-link" href="https://orcid.org/0009-0008-3974-4740" target="_blank" rel="noopener noreferrer"><span class="social-no">02</span><span class="social-name">ORCID</span><span class="social-arrow" aria-hidden="true">↗</span></a>
              <a class="social-link" href="https://github.com/HaoShiming" target="_blank" rel="noopener noreferrer"><span class="social-no">03</span><span class="social-name">GitHub</span><span class="social-arrow" aria-hidden="true">↗</span></a>
              <a class="social-link" href="https://www.ynu.edu.cn/" target="_blank" rel="noopener noreferrer"><span class="social-no">04</span><span class="social-name">Yunnan University</span><span class="social-arrow" aria-hidden="true">↗</span></a>
            </div>

            <div class="contact-note reveal">
              <span class="contact-note-mark" aria-hidden="true">✦</span>
              <p data-lang="zh">来信请注明姓名、单位与事由；若附件较大，可先发送摘要或链接。</p>
              <p data-lang="en">Please include your name, affiliation, and the purpose of your message; for large attachments, a summary or link is welcome first.</p>
            </div>
          </div>

          <aside class="office-card reveal" aria-labelledby="officeTitle">
            <div class="office-top"><span>Office / 办公室</span><span>YNU · LAW</span></div>
            <div class="office-no" aria-hidden="true">2115</div>
            <h2 class="office-title" id="officeTitle"><span data-lang="zh">云南大学呈贡校区<br>法学院 2115 室</span><span data-lang="en">Room 2115, School of Law<br>Yunnan University</span></h2>
            <p class="office-addr" data-lang="zh">{OFFICE_ZH}<br>邮编：650500</p>
            <p class="office-addr" data-lang="en">{OFFICE_EN}</p>
            <dl class="office-meta">
              <div><dt><span data-lang="zh">校区</span><span data-lang="en">Campus</span></dt><dd><span data-lang="zh">呈贡校区</span><span data-lang="en">Chenggong Campus</span></dd></div>
              <div><dt><span data-lang="zh">坐标</span><span data-lang="en">Coordinates</span></dt><dd>25.04°N, 102.71°E</dd></div>
              <div><dt><span data-lang="zh">时区</span><span data-lang="en">Time zone</span></dt><dd>GMT+8 · 昆明</dd></div>
            </dl>
            <div class="office-stamp" aria-hidden="true"><span class="seal">郝</span><span>LAW, MEASURED.</span></div>
          </aside>
        </div>
      </div>
    </section>
  </main>
'''
    html += footer("")
    html += shell_end("", with_toast=True)
    (ROOT / "contact.html").write_text(html, encoding="utf-8")


# ---------------------------------------------------------------------------
# PAPER COMPANIONS
# ---------------------------------------------------------------------------
SECTION_DEFS = [
    ("problem", "问题", "The Question", "01"),
    ("methods", "研究方法", "Research Design", "02"),
    ("model", "模型和计算", "Model &amp; Computation", "03"),
    ("results", "结论", "Findings", "04"),
    ("significance", "意义和创新", "Significance &amp; Innovation", "05"),
]
FIGURE_SLOT = {
    "P01": "results", "P02": "results", "P03": "results", "P04": "results", "P05": "results",
    "P06": "model", "P07": "model", "P08": "problem", "P09": "results", "P10": "results",
    "P11": "methods", "P12": "results", "P13": "results", "P14": "model", "P15": "model",
}
TABLE_SLOT = {
    "P01": "results", "P02": "model", "P03": "results", "P04": "methods", "P05": "model",
    "P06": "results", "P07": "results", "P08": "methods", "P09": "methods", "P10": "results",
    "P11": "results", "P12": "model", "P13": "model", "P14": "results", "P15": "results",
}
ORDER_IN_SLOT = {
    "P01": ("table", "figure"), "P03": ("figure", "table"), "P10": ("figure", "table"),
}

FIG_CAPTIONS = {
    "P01": (
        "长程依赖下的估计偏误：所提 θ_ATT,1 与 θ_ATT,2 随样本长度迅速下降，TWFE 与交错 DID 仍保持较大偏误。",
        "Average bias under long-range dependence: the proposed θ_ATT,1 and θ_ATT,2 fall rapidly with T, while TWFE and staggered DID remain biased.",
        "根据论文表 2（第 25 页）重绘；H = 0.70，N = 5，1,000 次模拟。",
        "Redrawn from Table 2 (p. 25); H = 0.70, N = 5, 1,000 simulations."),
    "P02": (
        "结构 FFT 算子与显式稠密矩阵的计算可扩展性（双对数坐标，点下方为内存占用）：N = 2304 时相差约 18 倍，N ≥ 9216 时显式矩阵已不可行。",
        "Computational scalability of the structured FFT operator versus the explicit dense matrix (log–log; memory below points): about 18× faster at N = 2304, infeasible for the dense matrix at N ≥ 9216.",
        "根据论文表 4（第 24 页）重绘。",
        "Redrawn from Table 4 (p. 24)."),
    "P03": (
        "经社会联结的间接效应：四类非传统家庭结构的点估计与 95% 置信区间均位于零的右侧。",
        "Indirect effects via Social Bonds: point estimates and 95% confidence intervals for all four nontraditional family structures lie to the right of zero.",
        "根据论文表 3（第 11 页）重绘；潜变量指数尺度，普通自助法。",
        "Redrawn from Table 3 (p. 11); latent-index scale, ordinary bootstrap."),
    "P04": (
        "现行等额法与奥格登差额法的模拟赔偿曲线（归一化示意）：奥格登法在所有 α 上更高，二者差额在 α = 0.73 处最大。",
        "Simulated compensation curves for the current equal-amount method and Ogden’s difference method (normalised schematic): Ogden is higher at every α, and the gap peaks at α = 0.73.",
        "概念化重绘自论文图 1（第 73 页）；纵轴为归一化示意，不代表原始金额。",
        "Conceptual redrawing from Figure 1 (p. 73); the vertical axis is a normalised schematic, not the original monetary values."),
    "P05": (
        "遗漏变量下三类核估计的熵偏误：局部线性与 Gasser–Müller 几乎重合，且远低于 Nadaraya–Watson。",
        "Entropy bias of three kernel estimators under omitted variables: local linear and Gasser–Müller nearly coincide and lie far below Nadaraya–Watson.",
        "根据论文表 2 与图 1（第 248 页）重绘；1,000 次重复。",
        "Redrawn from Table 2 and Figure 1 (p. 248); 1,000 replications."),
    "P06": (
        "婚姻门槛摩擦的 2×2 矩阵：人身关系制度与财产关系制度的组配决定婚姻稳定；红色为失衡组合。",
        "A 2×2 matrix of marriage-threshold frictions: combinations of personal and property regimes determine stability; red cells are imbalanced.",
        "根据论文表 1、表 2（第 91 页）及其理论逻辑重绘。",
        "Redrawn from Tables 1–2 (p. 91) and the theoretical argument."),
    "P07": (
        "机制图：司法解释三如何经门槛摩擦失衡，作用于司法运行、彩礼与青少年犯罪。",
        "Mechanism diagram: how Judicial Interpretation III works through imbalanced threshold frictions to affect courts, bride price, and juvenile delinquency.",
        "根据论文摘要、表 1（第 70 页）与表 2（第 73 页）绘制；数值为 LATT 估计。",
        "Drawn from the abstract, Table 1 (p. 70) and Table 2 (p. 73); values are LATT estimates."),
    "P08": (
        "鉴定意见进入医疗损害责任认定的制度链条；红色标注为公开摘要所指向的问题。",
        "The institutional chain through which appraisal opinions enter medical-damage liability; red flags mark problems identified in the published abstract.",
        "编辑示意，非论文实证估计；全文 PDF 待补充。",
        "Editorial schematic, not an empirical estimate; full-text PDF pending."),
    "P09": (
        "提高需求敏感度 α₁ 后最优专利期限的位移：9 组参数均落在 45° 线之上。",
        "Shift in the optimal patent term after raising demand sensitivity α₁: all nine parameter pairs lie above the 45° line.",
        "根据论文表 1、表 2（第 26–27 页）重绘；拟合线为 Y₁ = 1.314 X₁ + 0.121。",
        "Redrawn from Tables 1–2 (pp. 26–27); fit line Y₁ = 1.314 X₁ + 0.121."),
    "P10": (
        "城镇收入差距分位数回归弹性：各分位系数均为正；0.25 分位为 59.684，表 3 的 0.90 分位为 59.865。",
        "Urban income-gap elasticities across quantiles: all coefficients are positive; 59.684 at the 0.25 quantile and 59.865 at the 0.90 quantile in Table 3.",
        "根据论文表 3（第 17 页）与图 2（第 18 页）重绘；部分分位回归被 E-G 检验判为伪回归。",
        "Redrawn from Table 3 (p. 17) and Figure 2 (p. 18); Engle–Granger tests flag several quantile regressions as spurious."),
    "P11": (
        "第四届数理—计量法学论坛的四个专题与代表报告。",
        "The four themes and representative reports of the Fourth Forum on Jurimetrics and Quantitative Law.",
        "根据论文第 191–198 页整理。",
        "Compiled from pp. 191–198 of the article."),
    "P12": (
        "失业、物价、收入差距与财产类犯罪的路径模型：X7 与 X12 有直接路径，X7 与 X9 经 X6 产生间接路径。",
        "Path model of unemployment, prices, income gap, and property crime: X7 and X12 have direct paths; X7 and X9 also run through X6.",
        "根据论文图 3（第 148 页）与式（1-1）重绘；路径分析不等于严格因果识别。",
        "Redrawn from Figure 3 (p. 148) and equation (1-1); path analysis is not strict causal identification."),
    "P13": (
        "ADF 检验与 2011 年预测：对数序列在 5% 水平平稳；2011 年点预测为 387,914 人，95% 预测区间为 [334,369, 451,351]。",
        "ADF tests and the 2011 forecast: the log series is stationary at 5%; the point forecast is 387,914 arrests with a 95% interval of [334,369, 451,351].",
        "根据论文图 3、图 4（第 105 页）与表 1–3 重绘。",
        "Redrawn from Figures 3–4 (p. 105) and Tables 1–3."),
    "P14": (
        "处罚概率、行为收益与剩余违法量的概念图：法规Ⅱ的收益曲线更陡、等成本下剩余违法量更低。",
        "Conceptual diagram of punishment probability, payoff, and remaining offences: Statute II has a steeper payoff curve and lower remaining offences at equal cost.",
        "根据论文第 1–3 页的论证逻辑绘制；无数值刻度。",
        "Drawn from the argument on pp. 1–3; no numerical scale."),
    "P15": (
        "湖南近现代文化结构的集合式示意：自然禀赋、经济基础、湖湘文化与外来输入共同构成名人涌现的条件。",
        "Set-style schematic of modern Hunan’s cultural structure: natural endowment, economic base, Huxiang learning, and external inputs jointly frame the emergence of notable figures.",
        "根据论文第 248–250 页重绘；定性概念模型，非因果估计。",
        "Redrawn from pp. 248–250; a qualitative conceptual model, not a causal estimate."),
}

CITATIONS = {
    "P01": {
        "zh": "Hao, Shiming. (2026). Estimating endogenous treatments effects under long-range dependency without untreated controls. PLOS ONE, 21(6), e0347847. https://doi.org/10.1371/journal.pone.0347847",
        "en": "Hao, Shiming. (2026). Estimating endogenous treatments effects under long-range dependency without untreated controls. PLOS ONE, 21(6), e0347847. https://doi.org/10.1371/journal.pone.0347847"},
    "P02": {
        "zh": "Peng, Jiahui, Hao, Shiming, Lu, Yijun, & Yang, Yuxiao. (2026). Geometric Polarisation: How AI Erodes Social Mobility Through a Network Phase Transition. Discrete Dynamics in Nature and Society, 2026, Article ID 6734211, 29 pp. https://doi.org/10.1155/ddns/6734211",
        "en": "Peng, Jiahui, Hao, Shiming, Lu, Yijun, & Yang, Yuxiao. (2026). Geometric Polarisation: How AI Erodes Social Mobility Through a Network Phase Transition. Discrete Dynamics in Nature and Society, 2026, Article ID 6734211, 29 pp. https://doi.org/10.1155/ddns/6734211"},
    "P03": {
        "zh": "Wang, Z., Hao, S., & Zhang, Y. (2026). Family Structure and Bullying Perpetration Among Adolescents: Direct and Indirect Pathways. Criminal Justice and Behavior, 53(11), 1568–1587. https://doi.org/10.1177/00938548261478300",
        "en": "Wang, Z., Hao, S., & Zhang, Y. (2026). Family Structure and Bullying Perpetration Among Adolescents: Direct and Indirect Pathways. Criminal Justice and Behavior, 53(11), 1568–1587. https://doi.org/10.1177/00938548261478300"},
    "P04": {
        "zh": "郝士铭. (2024). 论我国人身损害残疾赔偿金量定标准的重构——基于裁判文书实证分析的比较与反思. 湖湘法学评论, 4(1), 64–80. https://doi.org/10.20034/j.cnki.hxfxpl.2024.01.006",
        "en": "Hao, Shiming. (2024). On the Reconstruction of the Quantification Standards for Disability Compensation in Personal Injury Cases in China: A Comparison and Reflection Based on an Empirical Analysis of Judicial Documents. Huxiang Law Review, 4(1), 64–80. https://doi.org/10.20034/j.cnki.hxfxpl.2024.01.006"},
    "P05": {
        "zh": "郝士铭, 罗汉. (2023). 遗漏变量下多元非参数核估计渐近偏误的一致估计框架. 工程数学学报, 40(2), 231–250.",
        "en": "郝士铭, & 罗汉. (2023). A Unified Consistent Estimation Framework for the Asymptotic Biases of the Non-parametric Kernel Regressions with Omitted Variables. Chinese Journal of Engineering Mathematics, 40(2), 231–250."},
    "P06": {
        "zh": "郝士铭. (2022). 身份与财产的双重门槛：婚姻制度对出入婚的影响机制探析. 社会发展研究, 9(4), 84–107+243–244.",
        "en": "郝士铭. (2022). Marital Relationship and Marital Property Threshold: the Influential Mechanism of Marriage Institution on Marriage and Divorce in China. Journal of Social Development, 9(4), 84–107+243–244."},
    "P07": {
        "zh": "郝士铭, 张乐宁, 刘冠宇. (2021). 婚姻法变迁、婚姻门槛摩擦失衡与青少年犯罪. 制度经济学研究, 2021(1), 61–84.",
        "en": "郝士铭, 张乐宁, & 刘冠宇. (2021). Marriage Law, Imbalance of Marriage Threshold Friction and Juvenile Delinquency. Research of Institutional Economics, 2021(1), 61–84."},
    "P08": {
        "zh": "屈茂辉, 王中, 郝士铭. (2019). 医疗损害侵权责任认定中鉴定意见适用研究. 政法论丛, 2019(4), 147–160.",
        "en": "屈茂辉, 王中, & 郝士铭. (2019). An Empirical Study on the Application of Appraisal Opinions in the Determination of Medical Damage Tort Liability. Journal of Political Science and Law, 2019(4), 147–160."},
    "P09": {
        "zh": "郝士铭. (2017). 基于一般均衡模型的最优专利保护期限分析与模拟. 科学学与科学技术管理, 38(2), 20–30. https://doi.org/10.20201/j.cnki.ssstm.2017.02.003",
        "en": "郝士铭. (2017). General Equilibrium Analysis and Simulations of the Optimal Duration of Patents. Science of Science and Management of S.&.T., 38(2), 20–30. https://doi.org/10.20201/j.cnki.ssstm.2017.02.003"},
    "P10": {
        "zh": "郝士铭. (2017). 惩罚型法律调控作用的数理表达与检验. 统计与决策, 2017(13), 14–19. https://doi.org/10.13546/j.cnki.tjyjc.2017.13.003",
        "en": "郝士铭. (2017). Mathematical Express and Empirical Test for Penalty-Type Legal Regulatory Effects. Statistics & Decision, 2017(13), 14–19. https://doi.org/10.13546/j.cnki.tjyjc.2017.13.003"},
    "P11": {
        "zh": "郝士铭. (2017). 法学实证研究经验与展望——第四届数理—计量法学论坛综述. 岳麓法学评论, 12(2), 191–198.",
        "en": "郝士铭. (2017). Experience and Prospects of Empirical Legal Research: A Review of the Fourth Forum on Mathematical and Quantitative Law. Yuelu Law Review, 12(2), 191–198."},
    "P12": {
        "zh": "屈茂辉, 郝士铭. (2014). 宏观经济因素与财产类犯罪的相关性——基于1986～2010年的数据. 湖南大学学报（社会科学版）, 28(2), 143–149.",
        "en": "屈茂辉, & 郝士铭. (2014). Macroeconomic Factors and Property Crime in China——An Empirical Research Based on 1986-2010 Data. Journal of Hunan University (Social Sciences), 28(2), 143–149."},
    "P13": {
        "zh": "屈茂辉, 郝士铭. (2013). 基于ARMA模型的我国财产类犯罪人数预测研究. 中国刑事法杂志, 2013(4), 100–106.",
        "en": "屈茂辉, & 郝士铭. (2013). Predicting the Number of Property Crimes in China Based on ARMA Model. Chinese Criminal Science, 2013(4), 100–106."},
    "P14": {
        "zh": "郝士铭. (2012). 论“醉驾入刑”的数理依据. 法制博览（中旬刊）, 2012(10), 10–12+7.",
        "en": "郝士铭. (2012). On the Mathematical Rationale for Criminalizing Drunk Driving. Chinese Legal Expo (Mid-month Issue), 2012(10), 10–12+7."},
    "P15": {
        "zh": "郝士铭. (2011). 湖南近现代名人产生的文化结构剖析. 经济研究导刊, 2011(34), 248–250.",
        "en": "郝士铭. (2011). An Analysis of the Cultural Structure Underlying the Emergence of Modern and Contemporary Notable Figures in Hunan. Chinese Economic Research Guide, 2011(34), 248–250."},
}


def render_table(p, lang):
    t = p["table"]
    cols = t["cols_zh"] if lang == "zh" else t["cols_en"]
    rows = t["rows_zh"] if lang == "zh" else t["rows_en"]
    title = t["title_zh"] if lang == "zh" else t["title_en"]
    note = t.get("note_zh" if lang == "zh" else "note_en", "")
    th = "".join(f"<th>{e(c)}</th>" for c in cols)
    trs = []
    for row in rows:
        cells = "".join(f"<td>{e(c)}</td>" for c in row)
        trs.append(f"<tr>{cells}</tr>")
    label = "表 1" if lang == "zh" else "Table 1"
    return f'''
              <div class="essay-table-block">
                <div class="essay-float-label"><span>{label}</span><span>Evidence</span></div>
                <h4 class="essay-table-title">{e(title)}</h4>
                <p class="table-swipe-hint">{'左右滑动查看完整表格 →' if lang == 'zh' else 'Swipe to see the full table →'}</p>
                <div class="table-scroll" tabindex="0" role="region" aria-label="{ea(title)}">
                  <table class="essay-table">
                    <thead><tr>{th}</tr></thead>
                    <tbody>{''.join(trs)}</tbody>
                  </table>
                </div>
                <p class="essay-table-note">{e(note)}</p>
              </div>'''


def render_figure(p, lang):
    cap_zh, cap_en, src_zh, src_en = FIG_CAPTIONS[p["id"]]
    caption = cap_zh if lang == "zh" else cap_en
    source = src_zh if lang == "zh" else src_en
    label = "图 1" if lang == "zh" else "Figure 1"
    svg = figures.render_figure(p["id"], lang)
    return f'''
              <figure class="essay-figure">
                <div class="essay-float-label"><span>{label}</span><span>Figure</span></div>
                <div class="essay-figure-art">{svg}</div>
                <figcaption><span class="fig-caption-text">{e(caption)}</span><span class="fig-source">{e(source)}</span></figcaption>
              </figure>'''


def essay_block(p, lang):
    sections = p["sections"]
    rows = []
    for key, zh_title, en_title, no in SECTION_DEFS:
        title = zh_title if lang == "zh" else en_title
        para = sections[key][lang]
        if key == "model" and p["id"] in ("P05", "P06", "P09", "P13") and lang == "zh":
            # leave markup untouched; useful hook for future inline notation
            pass
        blocks = ""
        slot_fig = FIGURE_SLOT[p["id"]] == key
        slot_tab = TABLE_SLOT[p["id"]] == key
        order = ORDER_IN_SLOT.get(p["id"], ("figure", "table"))
        for what in order:
            if what == "figure" and slot_fig:
                blocks += render_figure(p, lang)
            if what == "table" and slot_tab:
                blocks += render_table(p, lang)
        rows.append(f'''
            <section class="essay-section" data-sec="{key}">
              <div class="essay-section-head">
                <span class="essay-section-no">{no}</span>
                <h2 class="essay-section-title">{title}</h2>
              </div>
              <p>{e(para)}</p>{blocks}
            </section>''')
    cite = CITATIONS[p["id"]][lang]
    cite_label = "引用本文" if lang == "zh" else "Cite this paper"
    pdf_line = ""
    if p.get("pdf"):
        href = "../" + p["pdf"]
        pdf_line = f'''<a class="btn btn--primary" href="{href}" target="_blank" rel="noopener"><span>{'打开 PDF 原文' if lang == 'zh' else 'Open PDF'}</span><span class="btn-arrow" aria-hidden="true">↗</span></a>'''
    else:
        pdf_line = f'''<span class="pub-link pub-link--pending"><span>{'PDF 原文待补充' if lang == 'zh' else 'PDF pending'}</span></span>'''
    return f'''
          <div class="essay-lang" data-lang="{lang}">
            {''.join(rows)}
            <aside class="essay-cite">
              <div class="essay-cite-head"><span class="essay-float-label essay-float-label--inline"><span>{cite_label}</span></span></div>
              <p class="essay-cite-text">{e(cite)}</p>
              <div class="essay-cite-actions">{pdf_line}</div>
            </aside>
          </div>'''


def build_essay(p):
    pid = p["id"]
    zh = True
    tzh = f"{p['no']} · {p['title_zh']}｜论文导读"
    ten = f"{p['no']} · {p['title_en']} | Paper Companion"
    dzh = f"{p['no']} 论文导读：{p['one_line_zh']}"
    den = f"{p['no']} paper companion: {p['one_line_en']}"
    canonical = f"{SITE}/papers/{p['slug']}.html"
    doi_val = p["doi"].split("doi.org/")[-1] if p.get("doi") else ""
    article_ld = {
        "@type": "ScholarlyArticle",
        "@id": canonical + "#article",
        "headline": p["title_en"] if p["kind"] == "en" else p["title_zh"],
        "name": p["title_en"] if p["kind"] == "en" else p["title_zh"],
        "author": [{"@type": "Person", "name": n} for n in p["author_list"]],
        "datePublished": str(p["year"]),
        "isPartOf": {"@type": "Periodical", "name": p["venue_short"]},
        "url": canonical,
        "description": p["one_line_en"] if p["kind"] == "en" else p["one_line_zh"],
        "inLanguage": "en" if p["kind"] == "en" else "zh-CN",
        "mainEntityOfPage": canonical,
    }
    if doi_val:
        article_ld["identifier"] = {"@type": "PropertyValue", "propertyID": "DOI", "value": doi_val}
        article_ld["sameAs"] = p["doi"]
    if p.get("pdf"):
        article_ld["image"] = SITE + "/assets/img/kevin-hao.jpg"
    crumb_ld = {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "首页 / Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "论文 / Publications", "item": SITE + "/publications.html"},
            {"@type": "ListItem", "position": 3, "name": f"{p['no']} · {p['title_en']}", "item": canonical},
        ],
    }
    html = head_and_header("paper", tzh, ten, dzh, den, active="publications", prefix="../",
                           body_class="page-inner page-paper", canonical=canonical,
                           jsonld_extra=[article_ld, crumb_ld])
    title_html = (f'<span data-lang="zh">{e(p["title_zh"])}</span><span data-lang="en">{e(p["title_en"])}</span>')
    if p.get("pdf"):
        primary = f'<a class="btn btn--primary" href="../{p["pdf"]}" target="_blank" rel="noopener"><span data-lang="zh">打开 PDF 原文</span><span data-lang="en">Open PDF</span><span class="btn-arrow" aria-hidden="true">↗</span></a>'
        fact_pdf = f'{p["pages"]} pages' if p.get("pages") else "PDF"
        toc_pdf = f'<a class="toc-pdf" href="../{p["pdf"]}" target="_blank" rel="noopener"><span>PDF</span><span aria-hidden="true">↗</span></a>'
    else:
        primary = '<span class="btn btn--pending"><span data-lang="zh">PDF 原文待补充</span><span data-lang="en">PDF pending</span></span>'
        fact_pdf = "待补充 / pending"
        toc_pdf = ""
    doi_html = (f'<a class="btn btn--ghost" href="{p["doi"]}" target="_blank" rel="noopener noreferrer">DOI <span class="btn-arrow" aria-hidden="true">↗</span></a>'
                if p.get("doi") else "")
    indexes = " · ".join(p["indexes"]) if p["indexes"] else "—"
    index_spans = f'<span data-lang="zh">{e(indexes)}</span><span data-lang="en">{e(indexes)}</span>'
    kind_spans = f'<span data-lang="zh">{"英文论文" if p["kind"] == "en" else "中文论文"}</span><span data-lang="en">{"English article" if p["kind"] == "en" else "Chinese article"}</span>'
    journal_short = p["venue_short"]
    evidence_short = ""
    if p.get("evidence_note"):
        evidence_short = ('<p class="essay-pending-note"><span data-lang="zh">本文 PDF 与全文数据尚未上传；以下导读依据公开摘要、期刊目录与院方报道整理，具体系数与稳健性检验待原文补充。</span>'
                          '<span data-lang="en">The full PDF has not been uploaded; this companion is based on the published abstract, journal contents, and university report. Coefficients and robustness checks await the full text.</span></p>')
    html += f'''
  <main id="main">
    <article class="essay-page">
      <header class="essay-hero">
        <div class="container">
          <nav class="breadcrumbs" aria-label="Breadcrumb">
            <a href="../publications.html"><span data-lang="zh">论文</span><span data-lang="en">Publications</span></a>
            <span aria-hidden="true">/</span>
            <span aria-current="page">{p['no']}</span>
          </nav>
          <div class="essay-hero-grid">
            <div class="essay-hero-main">
              <div class="essay-kicker reveal">
                <span class="essay-no">{p['no']}</span>
                <span class="essay-kicker-rule" aria-hidden="true"></span>
                <span>PAPER COMPANION · 论文导读</span>
                <span class="essay-kicker-tag">{kind_spans}</span>
              </div>
              <h1 class="essay-title{' essay-title--foreign' if p['kind'] == 'en' else ''} reveal">{title_html}</h1>
              <p class="essay-authors reveal"><span data-lang="zh">{p['authors_zh']}</span><span data-lang="en">{p.get('authors_en') or p['authors_zh']}</span></p>
              <p class="essay-venue reveal"><span data-lang="zh">{e(p['venue_zh'])}</span><span data-lang="en">{e(p['venue_en'])}</span></p>
              <div class="essay-actions reveal">
                {primary}
                {doi_html}
                <a class="btn btn--ghost" href="../publications.html"><span data-lang="zh">← 全部论文</span><span data-lang="en">← All papers</span></a>
              </div>
              {evidence_short}
            </div>
            <aside class="essay-factcard reveal" aria-label="论文信息 / Paper facts">
              <div class="factcard-top"><span>Paper Facts</span><span class="factcard-no">{p['no']}</span></div>
              <dl class="fact-list">
                <div><dt>Year</dt><dd>{p['year']}</dd></div>
                <div><dt>Journal</dt><dd>{e(journal_short)}</dd></div>
                <div><dt>Index</dt><dd>{index_spans}</dd></div>
                <div><dt>Language</dt><dd><span data-lang="zh">{'英文' if p['kind'] == 'en' else '中文'}</span><span data-lang="en">{'English' if p['kind'] == 'en' else 'Chinese'}</span></dd></div>
                <div><dt>Topic</dt><dd><span data-lang="zh">{e(p['topic_zh'])}</span><span data-lang="en">{e(p['topic_en'])}</span></dd></div>
                <div><dt>PDF</dt><dd>{fact_pdf}</dd></div>
              </dl>
              <div class="factcard-foot"><span class="seal" aria-hidden="true">郝</span><span>Law, measured.</span></div>
            </aside>
          </div>
        </div>
      </header>

      <div class="container essay-layout">
        <aside class="essay-toc" aria-label="目录 / Contents">
          <p class="toc-head">Contents <span>目录</span></p>
          <nav class="toc-nav">
            {''.join(f'<button type="button" class="toc-link{" is-active" if i == 0 else ""}" data-target="{key}"><span class="toc-no">{no}</span><span data-lang="zh">{zh_title}</span><span data-lang="en">{en_title.replace("&amp;", "&")}</span></button>' for i, (key, zh_title, en_title, no) in enumerate(SECTION_DEFS))}
          </nav>
          <div class="toc-foot">
            {toc_pdf}
            <a class="toc-back" href="../publications.html"><span aria-hidden="true">←</span> <span data-lang="zh">论文清单</span><span data-lang="en">All papers</span></a>
          </div>
        </aside>

        <div class="essay-main">
          <div class="essay-summary reveal">
            <span class="essay-summary-label"><span data-lang="zh">一句话概括</span><span data-lang="en">In one sentence</span></span>
            <p data-lang="zh">{e(p['one_line_zh'])}</p>
            <p data-lang="en">{e(p['one_line_en'])}</p>
          </div>

          {essay_block(p, 'zh')}
          {essay_block(p, 'en')}

          <nav class="essay-next" aria-label="相邻论文 / More papers">
            {next_prev_html(p)}
          </nav>
        </div>
      </div>
    </article>
  </main>
'''
    html += footer("../")
    html += shell_end("../")
    out = ROOT / "papers" / f"{p['slug']}.html"
    out.write_text(html, encoding="utf-8")


def next_prev_html(p):
    idx = ORDER.index(p["id"])
    parts = []
    if idx > 0:
        prev = PAPERS[ORDER[idx - 1]]
        parts.append(f'''<a class="next-card next-card--prev" href="{prev['slug']}.html"><span class="next-label"><span data-lang="zh">← 上一篇</span><span data-lang="en">← Previous</span></span><span class="next-no">{prev['no']}</span><span class="next-title" data-lang="zh">{e(prev['title_zh'])}</span><span class="next-title" data-lang="en">{e(prev['title_en'])}</span></a>''')
    if idx < len(ORDER) - 1:
        nxt = PAPERS[ORDER[idx + 1]]
        parts.append(f'''<a class="next-card next-card--next" href="{nxt['slug']}.html"><span class="next-label"><span data-lang="zh">下一篇 →</span><span data-lang="en">Next →</span></span><span class="next-no">{nxt['no']}</span><span class="next-title" data-lang="zh">{e(nxt['title_zh'])}</span><span class="next-title" data-lang="en">{e(nxt['title_en'])}</span></a>''')
    return "".join(parts)


def build_sitemap():
    urls = [(f"{SITE}/", "1.0", "weekly")]
    for _, href, *_ in NAV:
        urls.append((f"{SITE}/{href}", "0.8", "monthly"))
    for pid in ORDER:
        urls.append((f"{SITE}/papers/{PAPERS[pid]['slug']}.html", "0.7", "monthly"))
    body = "\n".join(
        f'  <url>\n    <loc>{loc}</loc>\n    <lastmod>2026-12-30</lastmod>\n    <changefreq>{freq}</changefreq>\n    <priority>{prio}</priority>\n  </url>'
        for loc, prio, freq in urls)
    xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{body}
</urlset>
'''
    (ROOT / "sitemap.xml").write_text(xml, encoding="utf-8")


def main():
    papers_dir = ROOT / "papers"
    if papers_dir.exists():
        shutil.rmtree(papers_dir)
    papers_dir.mkdir()
    build_home()
    build_about()
    build_research()
    build_publications()
    build_service()
    build_contact()
    for pid in ORDER:
        build_essay(PAPERS[pid])
    build_sitemap()
    print("Built:", ", ".join(["index.html", "about.html", "research.html", "publications.html", "service.html", "contact.html"] + [f"papers/{PAPERS[p]['slug']}.html" for p in ORDER]))


if __name__ == "__main__":
    main()
