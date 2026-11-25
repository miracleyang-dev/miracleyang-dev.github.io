#!/usr/bin/env python3
"""Generate the bilingual static site from database/*.json using only Python's stdlib."""

from __future__ import annotations

import html
import json
import math
import posixpath
import re
import shutil
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "https://miracleyang.com"
SHARE_IMAGE = f"{ORIGIN}/assets/share-cover.png"
CV = "/database/documents/Yonghao_Yang_CV_202610.pdf"

UI = {
    "en": {
        "skip": "Skip to content", "about": "About", "research": "Research", "projects": "Projects", "notes": "Notes",
        "academicHomepage": "Academic homepage", "current": "Currently", "next": "Next step", "interests": "Research interests",
        "email": "Email", "github": "GitHub", "downloadCv": "Download CV", "aboutTitle": "About", "aboutKicker": "Profile & direction",
        "researchKicker": "Research trajectory", "researchIntro": "Work across empirical machine learning, reproducible evaluation, and the probabilistic foundations of generative models.",
        "whatIDid": "What I did", "preprint": "Preprint", "publicationKicker": "Sole-author work", "readDoi": "View on Zenodo",
        "projectsTitle": "Selected projects", "projectsKicker": "Code & shared resources",
        "projectsIntro": "Selected public repositories for mathematical learning, algorithms, machine-learning practice, and peer support.",
        "educationAwards": "Education & Awards", "educationKicker": "Academic background", "education": "Education", "selectedHonors": "Selected honors",
        "notesKicker": "Writing", "notesIntro": "Occasional essays on optimization, growth, and learning. Research notes will appear here when they are ready.",
        "notesFootnote": "Each note has a standalone reading page with Markdown and mathematical-typesetting support.",
        "lastUpdated": "Last updated", "footerTagline": "Statistics · Generative Models · Efficient Inference", "rss": "RSS",
        "switchDark": "Switch to dark theme", "switchLight": "Switch to light theme", "switchLanguage": "切换至中文",
        "openNavigation": "Open navigation", "closeNavigation": "Close navigation", "home": "Home", "read": "min read",
        "newer": "Newer note", "older": "Older note", "facts": "Selected academic facts", "status": "Current academic status",
        "shareAlt": "Yonghao Yang — Statistics, Generative Models, Efficient Inference", "siteDescription": "Research, publications, projects, and notes on generative models and statistical machine learning."
    },
    "zh": {
        "skip": "跳至正文", "about": "关于", "research": "研究", "projects": "项目", "notes": "随笔",
        "academicHomepage": "学术个人主页", "current": "目前", "next": "下一阶段", "interests": "研究兴趣",
        "email": "邮箱", "github": "GitHub", "downloadCv": "下载简历", "aboutTitle": "关于我", "aboutKicker": "背景与方向",
        "researchTitle": "研究经历", "researchKicker": "研究路径", "researchIntro": "围绕经验机器学习、可复现评估，以及生成模型的概率基础开展学习与研究。",
        "whatIDid": "具体工作", "preprint": "预印本", "publicationKicker": "独立作者成果", "readDoi": "在 Zenodo 查看",
        "projectsTitle": "精选项目", "projectsKicker": "代码与共享资源", "projectsIntro": "精选的公开仓库，涵盖数学学习、算法、机器学习实践与同伴学习支持。",
        "educationAwards": "教育与奖项", "educationKicker": "学术背景", "education": "教育经历", "selectedHonors": "精选荣誉",
        "notesKicker": "写作", "notesIntro": "关于优化、成长与学习的简短文章；研究笔记准备好后也会发布在这里。",
        "notesFootnote": "每篇随笔均有独立阅读页，并支持 Markdown 与数学公式排版。",
        "lastUpdated": "最近更新", "footerTagline": "统计 · 生成模型 · 高效推理", "rss": "RSS",
        "switchDark": "切换至深色主题", "switchLight": "切换至浅色主题", "switchLanguage": "Switch to English",
        "openNavigation": "打开导航", "closeNavigation": "关闭导航", "home": "主页", "read": "分钟阅读",
        "newer": "较新一篇", "older": "较早一篇", "facts": "精选学术信息", "status": "当前学术状态",
        "shareAlt": "杨永豪——统计学、生成模型与高效推理", "siteDescription": "杨永豪的学术个人主页，研究生成模型、统计机器学习、项目与随笔。"
    },
}
UI["en"]["researchTitle"] = UI["en"]["research"]
UI["en"]["notesTitle"] = UI["en"]["notes"]
UI["zh"]["notesTitle"] = UI["zh"]["notes"]


def load_data() -> dict:
    return {name: json.loads((ROOT / "database" / f"{name}.json").read_text(encoding="utf-8")) for name in ("site", "research", "projects", "notes")}


def tr(value, lang: str) -> str:
    if value is None:
        return ""
    if isinstance(value, dict) and not isinstance(value, list):
        return str(value.get(lang) or value.get("en") or value.get("zh") or "")
    return str(value)


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def home_url(lang: str, fragment: str = "") -> str:
    return ("/zh/" if lang == "zh" else "/") + fragment


def note_url(lang: str, slug: str) -> str:
    return f"/{'zh/' if lang == 'zh' else ''}notes/{quote(slug)}/"


def absolute(path: str) -> str:
    return ORIGIN + path


def relative_link(target_path: str, current_path: str) -> str:
    """Keep navigation inside the current site even when previewed below a subpath."""
    current_directory = posixpath.dirname(current_path)
    relative = posixpath.relpath(target_path, start=current_directory or "/")
    if target_path.endswith("/") and not relative.endswith("/"):
        relative += "/"
    return relative


def format_date(iso: str, lang: str) -> str:
    date = datetime.strptime(iso, "%Y-%m-%d")
    if lang == "zh":
        return f"{date.year} 年 {date.month} 月 {date.day} 日"
    return f"{date.day} {date.strftime('%B')} {date.year}"


def theme_script() -> str:
    return """<script>
(function () {
  document.documentElement.classList.add('js');
  try {
    var saved = localStorage.getItem('yy-theme');
    if (saved === 'dark' || saved === 'light') document.documentElement.dataset.theme = saved;
  } catch (e) {}
})();
</script>"""


def page_head(*, lang: str, title: str, description: str, canonical_path: str, alternate_path: str,
              og_type: str, structured_data: dict, note: dict | None = None, feed: str = "/feed.xml") -> str:
    ui = UI[lang]
    canonical = absolute(canonical_path)
    alternate = absolute(alternate_path)
    locale = "zh_CN" if lang == "zh" else "en_US"
    alternate_locale = "en_US" if lang == "zh" else "zh_CN"
    tags = [
        "<!DOCTYPE html>",
        f'<html lang="{"zh-CN" if lang == "zh" else "en"}" data-theme="light">',
        "<head>",
        '  <meta charset="UTF-8">',
        '  <meta name="viewport" content="width=device-width, initial-scale=1.0">',
        f"  <title>{esc(title)}</title>",
        f'  <meta name="description" content="{esc(description)}">',
        '  <meta name="author" content="Yonghao Yang">',
        '  <meta name="robots" content="index,follow,max-image-preview:large">',
        f'  <link rel="canonical" href="{esc(canonical)}">',
        f'  <link rel="alternate" hreflang="{lang}" href="{esc(canonical)}">',
        f'  <link rel="alternate" hreflang="{"en" if lang == "zh" else "zh"}" href="{esc(alternate)}">',
        f'  <link rel="alternate" hreflang="x-default" href="{esc(absolute(alternate_path if lang == "zh" else canonical_path))}">',
        '  <meta name="theme-color" content="#FFFCF5">',
        '  <meta name="color-scheme" content="light dark">',
        f'  <meta property="og:title" content="{esc(title)}">',
        f'  <meta property="og:description" content="{esc(description)}">',
        f'  <meta property="og:type" content="{og_type}">',
        f'  <meta property="og:url" content="{esc(canonical)}">',
        '  <meta property="og:site_name" content="Yonghao Yang">',
        f'  <meta property="og:locale" content="{locale}">',
        f'  <meta property="og:locale:alternate" content="{alternate_locale}">',
        f'  <meta property="og:image" content="{SHARE_IMAGE}">',
        f'  <meta property="og:image:secure_url" content="{SHARE_IMAGE}">',
        '  <meta property="og:image:type" content="image/png">',
        '  <meta property="og:image:width" content="1200">',
        '  <meta property="og:image:height" content="630">',
        f'  <meta property="og:image:alt" content="{esc(ui["shareAlt"])}">',
        '  <meta name="twitter:card" content="summary_large_image">',
        f'  <meta name="twitter:title" content="{esc(title)}">',
        f'  <meta name="twitter:description" content="{esc(description)}">',
        f'  <meta name="twitter:image" content="{SHARE_IMAGE}">',
        f'  <meta name="twitter:image:alt" content="{esc(ui["shareAlt"])}">',
    ]
    if note:
        tags.extend([
            f'  <meta property="article:published_time" content="{note["date"]}">',
            '  <meta property="article:author" content="Yonghao Yang">',
            *[f'  <meta property="article:tag" content="{esc(tr(tag, lang))}">' for tag in note.get("tags", [])],
        ])
    tags.extend([
        '  <link rel="icon" type="image/svg+xml" href="/favicon.svg">',
        f'  <link rel="alternate" type="application/rss+xml" title="Yonghao Yang — Notes" href="{feed}">',
        '  <link rel="stylesheet" href="/style/academic.css?v=20261125">',
        "  " + theme_script(),
        '  <noscript><style>@media(max-width:900px){.site-nav{display:flex}.menu-toggle{display:none}}</style></noscript>',
        '  <script type="application/ld+json">' + json.dumps(structured_data, ensure_ascii=False).replace("</", "<\\/") + "</script>",
        "</head>",
    ])
    return "\n".join(tags)


def header(lang: str, current_path: str, *, note_mode: bool = False, switch_href: str | None = None) -> str:
    ui = UI[lang]
    home = relative_link(home_url(lang), current_path)
    switch_href = relative_link(switch_href or home_url("en" if lang == "zh" else "zh"), current_path)
    cv_href = relative_link(CV, current_path)
    nav = (f'<nav class="site-nav note-top-nav" aria-label="Breadcrumb navigation"><a href="{home}#notes">← {esc(ui["notes"])}</a></nav>'
           if note_mode else
           f'''<nav class="site-nav" id="siteNav" aria-label="Primary navigation">
        <a href="#about">{esc(ui["about"])}</a><a href="#research">{esc(ui["research"])}</a><a href="#projects">{esc(ui["projects"])}</a><a href="#notes">{esc(ui["notes"])}</a>
      </nav>''')
    menu = "" if note_mode else f'''<button class="menu-toggle" id="menuToggle" type="button" aria-expanded="false" aria-controls="siteNav" aria-label="{esc(ui["openNavigation"])}">
        <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M3 7h18M3 17h18" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>
      </button>'''
    return f'''<a class="skip-link" href="#{"articleMain" if note_mode else "main"}">{esc(ui["skip"])}</a>
  <header class="site-header{" note-page-header" if note_mode else ""}" id="top">
    <div class="header-inner">
      <a class="wordmark" href="{home}" aria-label="Yonghao Yang, home">Yonghao Yang</a>
      {menu}
      {nav}
      <div class="header-actions">
        <button class="text-button" id="themeToggle" type="button" data-dark="{'深色' if lang == 'zh' else 'Dark'}" data-light="{'浅色' if lang == 'zh' else 'Light'}" data-switch-dark="{esc(ui["switchDark"])}" data-switch-light="{esc(ui["switchLight"])}" aria-label="{esc(ui["switchDark"])}">{'深色' if lang == 'zh' else 'Dark'}</button>
        <a class="text-button" id="langToggle" href="{switch_href}" aria-label="{esc(ui["switchLanguage"])}">{'EN' if lang == 'zh' else '中文'}</a>
        <a class="cv-link" href="{cv_href}" target="_blank" rel="noopener">CV <span aria-hidden="true">↗</span></a>
      </div>
    </div>
  </header>'''


def section_heading(kicker: str, title: str, title_id: str) -> str:
    return f'<div class="section-heading"><p class="section-kicker">{esc(kicker)}</p><h2 id="{title_id}">{esc(title)}</h2></div>'


def render_home(data: dict, lang: str) -> str:
    ui = UI[lang]
    site, person = data["site"], data["site"]["person"]
    research, publication = data["research"]["research"], data["research"]["publication"]
    path = home_url(lang)
    alternate = home_url("en" if lang == "zh" else "zh")
    title = "杨永豪 — 统计学与生成模型" if lang == "zh" else "Yonghao Yang — Statistics & Generative Models"
    structured = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Person", "@id": f"{ORIGIN}/#person", "name": "Yonghao Yang", "alternateName": "杨永豪",
                "url": f"{ORIGIN}/", "email": "mailto:" + person["email"],
                "affiliation": {"@type": "CollegeOrUniversity", "name": "Wuhan University"},
                "sameAs": [person["github"]],
                "knowsAbout": ["Generative models", "Diffusion language models", "Statistical machine learning", "Efficient inference"],
            },
            {
                "@type": "ScholarlyArticle", "headline": tr(publication["title"], lang),
                "author": {"@id": f"{ORIGIN}/#person"}, "datePublished": "2026-07-01",
                "publisher": {"@type": "Organization", "name": "Zenodo"}, "sameAs": publication["doi"],
                "additionalType": "Preprint", "inLanguage": "zh-CN" if lang == "zh" else "en",
            },
            {"@type": "WebSite", "name": "Yonghao Yang", "url": absolute(path), "inLanguage": "zh-CN" if lang == "zh" else "en"},
        ],
    }
    interests = "".join(f"<span>{esc(tr(item, lang))}</span>" for item in site["interests"])
    facts = "".join(
        f'<div class="fact"><span class="fact-value">{esc(fact["value"])}</span><span class="fact-label">{esc(tr(fact["label"], lang))}</span></div>'
        for fact in site["facts"]
    )
    intro = "".join(f"<p>{esc(tr(paragraph, lang))}</p>" for paragraph in person["intro"])
    research_items = []
    for index, item in enumerate(research):
        details = "".join(f"<li>{esc(tr(detail, lang))}</li>" for detail in item["details"])
        link = (f'<a class="research-link" href="{esc(item["link"])}" target="_blank" rel="noopener noreferrer">{esc(tr(item["linkLabel"], lang))} ↗</a>'
                if item.get("link") else "")
        research_items.append(f'''<article class="research-item">
          <div class="research-date">{esc(tr(item["date"], lang))}</div>
          <div><div class="research-title-row"><h3>{esc(tr(item["title"], lang))}</h3><p class="status">{esc(tr(item["status"], lang))}</p></div>
          <p class="research-summary">{esc(tr(item["summary"], lang))}</p><p class="research-keywords">{esc(tr(item["keywords"], lang))}</p>
          <details class="research-details"{" open" if index == 0 else ""}><summary>{esc(ui["whatIDid"])}</summary><ul>{details}</ul></details>{link}</div>
        </article>''')
    projects = "".join(f'''<a class="project-row" href="{esc(project["url"])}" target="_blank" rel="noopener noreferrer">
        <span class="project-date">{esc(tr(project["date"], lang))}</span>
        <span class="project-title">{esc(tr(project["title"], lang))}<span class="project-category">{esc(tr(project["category"], lang))}</span></span>
        <span class="project-description">{esc(tr(project["description"], lang))}</span><span class="project-arrow" aria-hidden="true">↗</span></a>'''
        for project in data["projects"]["projects"])
    education = "".join(f'''<article class="education-item"><span class="education-period">{esc(tr(item["period"], lang))}</span><h4>{esc(tr(item["school"], lang))}</h4>
        <p class="education-degree">{esc(tr(item["degree"], lang))}</p><p class="education-detail">{esc(tr(item["detail"], lang))}</p></article>'''
        for item in site["education"])
    awards = "".join(f'''<article class="award-item"><span class="award-date">{esc(award["date"])}</span><div><h4 class="award-title">{esc(tr(award["title"], lang))}</h4>
        <p class="award-issuer">{esc(tr(award["issuer"], lang))}</p></div></article>''' for award in site["awards"])
    note_rows = "".join(f'''<a class="note-row" href="{relative_link(note_url(lang, note["slug"]), path)}"><span class="note-date">{esc(format_date(note["date"], lang))}</span>
        <span class="note-main"><span class="note-title">{esc(tr(note["title"], lang))}</span><span class="note-summary">{esc(tr(note["summary"], lang))}</span></span>
        <span class="note-arrow" aria-hidden="true">↗</span></a>''' for note in data["notes"]["notes"])
    feed = "/feed.zh.xml" if lang == "zh" else "/feed.xml"
    cv_href = relative_link(CV, path)
    feed_href = relative_link(feed, path)
    head = page_head(lang=lang, title=title, description=ui["siteDescription"], canonical_path=path,
                     alternate_path=alternate, og_type="website", structured_data=structured, feed=feed)
    return f'''{head}
<body data-page="home" data-lang="{lang}">
  {header(lang, path)}
  <main id="main" tabindex="-1">
    <div class="container">
      <section class="hero" aria-labelledby="profileName">
        <div class="hero-copy"><p class="hero-kicker">{esc(ui["academicHomepage"])}</p><h1 id="profileName">{esc(tr(person["name"], lang))}</h1>
          <p class="hero-headline">{esc(tr(person["headline"], lang))}</p><div class="interest-list" aria-label="{esc(ui["interests"])}">{interests}</div>
          <div class="hero-contact"><a href="mailto:{esc(person["email"])}">{esc(ui["email"])}</a><a href="{esc(person["github"])}" target="_blank" rel="noopener noreferrer">GitHub</a><a href="{cv_href}" target="_blank" rel="noopener">{esc(ui["downloadCv"])}</a></div>
        </div>
        <aside class="hero-aside" aria-label="{esc(ui["status"])}"><div><p class="aside-label">{esc(ui["current"])}</p><p class="aside-copy">{esc(tr(person["current"], lang))}</p></div>
          <div><p class="aside-label">{esc(ui["next"])}</p><p class="aside-copy">{esc(tr(person["next"], lang))}</p></div></aside>
      </section><div class="fact-grid" aria-label="{esc(ui["facts"])}">{facts}</div>
    </div>
    <div class="container"><section class="content-section" id="about" aria-labelledby="aboutTitle"><div class="section-layout">
      {section_heading(ui["aboutKicker"], ui["aboutTitle"], "aboutTitle")}<div class="section-content"><div class="about-copy">{intro}</div>
      <div class="about-links"><a href="mailto:{esc(person["email"])}">{esc(person["email"])}</a><a href="{esc(person["github"])}" target="_blank" rel="noopener noreferrer">github.com/miracleyang-dev</a></div>
    </div></div></section></div>
    <div class="container"><section class="content-section" id="research" aria-labelledby="researchTitle"><div class="section-layout">
      {section_heading(ui["researchKicker"], ui["researchTitle"], "researchTitle")}<div class="section-content"><p class="section-intro">{esc(ui["researchIntro"])}</p><div class="research-list">{"".join(research_items)}</div></div>
    </div></section></div>
    <section class="publication-band" id="publication" aria-labelledby="publicationTitle"><div class="publication-inner"><div class="publication-label"><p class="publication-type">{esc(ui["publicationKicker"])}</p><h2>{esc(ui["preprint"])}</h2></div>
      <div class="publication-content"><p class="publication-type">{esc(tr(publication["type"], lang))}</p><h3 id="publicationTitle">{esc(tr(publication["title"], lang))}</h3>
      <p class="publication-meta">{esc(publication["author"])} · {esc(publication["date"])} · {esc(publication["venue"])}</p><p class="publication-citation">{esc(publication["citation"])}</p>
      <a class="publication-link" href="{esc(publication["doi"])}" target="_blank" rel="noopener noreferrer">{esc(ui["readDoi"])} <span aria-hidden="true">↗</span></a></div>
    </div></section>
    <div class="container"><section class="content-section" id="projects" aria-labelledby="projectsTitle"><div class="section-layout">
      {section_heading(ui["projectsKicker"], ui["projectsTitle"], "projectsTitle")}<div class="section-content"><p class="section-intro">{esc(ui["projectsIntro"])}</p><div class="project-list">{projects}</div></div>
    </div></section></div>
    <div class="container"><section class="content-section" id="education" aria-labelledby="educationTitle"><div class="section-layout">
      {section_heading(ui["educationKicker"], ui["educationAwards"], "educationTitle")}<div class="section-content"><div class="education-grid"><div class="education-column"><h3>{esc(ui["education"])}</h3>{education}</div>
      <div class="awards-column"><h3>{esc(ui["selectedHonors"])}</h3><div class="award-list">{awards}</div></div></div></div>
    </div></section></div>
    <div class="container"><section class="content-section" id="notes" aria-labelledby="notesTitle"><div class="section-layout">
      {section_heading(ui["notesKicker"], ui["notesTitle"], "notesTitle")}<div class="section-content"><p class="section-intro">{esc(ui["notesIntro"])}</p><div class="note-list">{note_rows}</div><p class="notes-footnote">{esc(ui["notesFootnote"])}</p></div>
    </div></section></div>
  </main>
  <footer class="site-footer"><div class="footer-inner"><div><a class="footer-name" href="#top">{esc(tr(person["name"], lang))}</a><p>{esc(ui["footerTagline"])}</p></div>
    <div class="footer-links"><a href="mailto:{esc(person["email"])}">{esc(ui["email"])}</a><a href="{esc(person["github"])}" target="_blank" rel="noopener noreferrer">GitHub</a><a href="{cv_href}" target="_blank" rel="noopener">CV</a><a href="{feed_href}">RSS</a></div>
    <p class="last-updated">{esc(ui["lastUpdated"])} · {esc(format_date(site["site"]["lastUpdate"], lang))}</p></div></footer>
  <script src="/style/academic.js?v=20261125" defer></script>
</body>
</html>
'''


def inline_markdown(text: str) -> str:
    rendered = esc(text)
    rendered = re.sub(r"`([^`]+)`", r"<code>\1</code>", rendered)
    rendered = re.sub(r"\[([^\]]+)\]\((https?://[^\s)]+)\)", r'<a href="\2" target="_blank" rel="noopener noreferrer">\1</a>', rendered)
    rendered = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", rendered)
    rendered = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", rendered)
    return rendered


def render_markdown(markdown: str) -> str:
    """Render the site's Markdown subset without executing raw HTML."""
    blocks = re.split(r"\n{2,}", markdown.strip())
    output = []
    for block in blocks:
        stripped = block.strip()
        if not stripped:
            continue
        if stripped.startswith("```") and stripped.endswith("```"):
            lines = stripped.splitlines()
            code = "\n".join(lines[1:-1])
            output.append(f"<pre><code>{esc(code)}</code></pre>")
            continue
        heading = re.match(r"^(#{1,3})\s+(.+)$", stripped)
        if heading:
            level = len(heading.group(1)) + 1
            output.append(f"<h{level}>{inline_markdown(heading.group(2))}</h{level}>")
            continue
        lines = stripped.splitlines()
        if all(re.match(r"^[-*]\s+", line) for line in lines):
            items = "".join(f"<li>{inline_markdown(re.sub(r'^[-*]\s+', '', line))}</li>" for line in lines)
            output.append(f"<ul>{items}</ul>")
            continue
        ordered_lines = [re.match(r"^(\d+)\.\s+([\s\S]+)$", line) for line in lines]
        if all(ordered_lines):
            items = "".join(f"<li>{inline_markdown(match.group(2))}</li>" for match in ordered_lines)
            output.append(f'<ol start="{int(ordered_lines[0].group(1))}">{items}</ol>')
            continue
        if all(line.startswith(">") for line in lines):
            quote_text = "\n".join(line.lstrip("> ") for line in lines)
            output.append(f"<blockquote>{inline_markdown(quote_text)}</blockquote>")
            continue
        output.append(f"<p>{inline_markdown(stripped)}</p>")
    return "\n".join(output)


def has_math(markdown: str) -> bool:
    return bool(re.search(r"\\\[|\\\(|\\begin\{|\\frac|\\sum|\$\$[\s\S]+\$\$|(^|[^\$])\$[^\$\n]+\$", markdown))


def reading_time(content: str, lang: str) -> str:
    if lang == "zh":
        minutes = max(1, math.ceil(len(re.findall(r"[\u3400-\u9fff]", content)) / 350))
        return f"{minutes} {UI[lang]['read']}"
    minutes = max(1, math.ceil(len(re.findall(r"[\w’'-]+", content)) / 220))
    return f"{minutes} {UI[lang]['read']}"


def mathjax_snippet() -> str:
    return '''<script>
window.MathJax = {
  tex: {inlineMath: [['\\(', '\\)'], ['$', '$']], displayMath: [['\\[', '\\]'], ['$$', '$$']], processEscapes: true},
  options: {skipHtmlTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code']}
};
</script>
<script src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-mml-chtml.js" async></script>'''


def render_note(data: dict, note: dict, index: int, lang: str) -> str:
    ui = UI[lang]
    slug = note["slug"]
    title_text = tr(note["title"], lang)
    title = f"{title_text} — Yonghao Yang"
    path = note_url(lang, slug)
    alternate = note_url("en" if lang == "zh" else "zh", slug)
    canonical = absolute(path)
    content = tr(note["content"], lang)
    structured = {
        "@context": "https://schema.org", "@type": "BlogPosting", "headline": title_text,
        "description": tr(note["summary"], lang), "datePublished": note["date"],
        "author": {"@type": "Person", "name": "Yonghao Yang", "url": f"{ORIGIN}/"},
        "image": SHARE_IMAGE, "inLanguage": "zh-CN" if lang == "zh" else "en",
        "mainEntityOfPage": canonical, "url": canonical,
    }
    head = page_head(lang=lang, title=title, description=tr(note["summary"], lang), canonical_path=path,
                     alternate_path=alternate, og_type="article", structured_data=structured, note=note,
                     feed="/feed.zh.xml" if lang == "zh" else "/feed.xml")
    notes = data["notes"]["notes"]
    newer = notes[index - 1] if index > 0 else None
    older = notes[index + 1] if index < len(notes) - 1 else None
    newer_html = (f'<a href="{relative_link(note_url(lang, newer["slug"]), path)}"><span>{esc(ui["newer"])}</span>{esc(tr(newer["title"], lang))}</a>' if newer else "<span></span>")
    older_html = (f'<a class="next-note" href="{relative_link(note_url(lang, older["slug"]), path)}"><span>{esc(ui["older"])}</span>{esc(tr(older["title"], lang))}</a>' if older else "")
    tags = " · ".join(tr(tag, lang) for tag in note.get("tags", []))
    meta = f'{format_date(note["date"], lang)} · {tags} · {reading_time(content, lang)}'
    mathjax = mathjax_snippet() if has_math(content) else ""
    home = relative_link(home_url(lang), path)
    return f'''{head}
<body data-page="note" data-lang="{lang}">
  {header(lang, path, note_mode=True, switch_href=alternate)}
  <div class="breadcrumb"><a href="{home}">{esc(ui["home"])}</a> / <a href="{home}#notes">{esc(ui["notes"])}</a></div>
  <main class="article-shell" id="articleMain" tabindex="-1"><article>
    <header class="article-header"><p class="section-kicker">{esc(ui["notes"])}</p><h1>{esc(title_text)}</h1>
      <div class="article-meta">{esc(meta)}</div><p class="article-summary">{esc(tr(note["summary"], lang))}</p></header>
    <div class="article-body" id="articleBody">{render_markdown(content)}</div>
    <nav class="article-nav" aria-label="Adjacent notes">{newer_html}{older_html}</nav>
  </article></main>
  {mathjax}
  <script src="/style/academic.js?v=20261125" defer></script>
</body>
</html>
'''


def write_page(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"generated {path.relative_to(ROOT)}")


def build_legacy_note_redirect(notes: list[dict]) -> None:
    slugs = json.dumps([note["slug"] for note in notes])
    content = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Note — Yonghao Yang</title><meta name="robots" content="noindex,follow"><link rel="stylesheet" href="/style/academic.css?v=20261125"></head>
<body><main class="article-shell" id="articleMain"><p class="hero-kicker">Notes</p><h1>Finding this note…</h1>
<p id="legacyLinks">If you are not redirected, <a href="./#notes">browse all notes</a>.</p></main>
<script>
(function () {{
  var params = new URLSearchParams(location.search);
  var slug = params.get('slug') || '';
  var lang = params.get('lang') === 'zh' ? 'zh' : 'en';
  if ({slugs}.indexOf(slug) !== -1) location.replace((lang === 'zh' ? 'zh/notes/' : 'notes/') + encodeURIComponent(slug) + '/');
}})();
</script></body></html>'''
    write_page(ROOT / "note.html", content)


def build_sitemap(data: dict) -> None:
    last_update = data["site"]["site"]["lastUpdate"]
    pages = [("/", "/zh/", last_update)]
    pages.extend((note_url("en", note["slug"]), note_url("zh", note["slug"]), note["date"]) for note in data["notes"]["notes"])
    urls = []
    for en_path, zh_path, lastmod in pages:
        urls.append(f'''  <url><loc>{absolute(en_path)}</loc><lastmod>{lastmod}</lastmod>
    <xhtml:link rel="alternate" hreflang="en" href="{absolute(en_path)}"/><xhtml:link rel="alternate" hreflang="zh" href="{absolute(zh_path)}"/><xhtml:link rel="alternate" hreflang="x-default" href="{absolute(en_path)}"/></url>''')
        urls.append(f'''  <url><loc>{absolute(zh_path)}</loc><lastmod>{lastmod}</lastmod>
    <xhtml:link rel="alternate" hreflang="en" href="{absolute(en_path)}"/><xhtml:link rel="alternate" hreflang="zh" href="{absolute(zh_path)}"/><xhtml:link rel="alternate" hreflang="x-default" href="{absolute(en_path)}"/></url>''')
    content = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(urls) + "\n</urlset>\n"
    write_page(ROOT / "sitemap.xml", content)


def build_feed(data: dict, lang: str) -> None:
    title = "杨永豪 — 随笔" if lang == "zh" else "Yonghao Yang — Notes"
    home = absolute(home_url(lang))
    filename = "feed.zh.xml" if lang == "zh" else "feed.xml"
    updated = datetime.strptime(data["site"]["site"]["lastUpdate"], "%Y-%m-%d").replace(tzinfo=timezone.utc)
    items = []
    for note in data["notes"]["notes"]:
        link = absolute(note_url(lang, note["slug"]))
        published = format_datetime(datetime.strptime(note["date"], "%Y-%m-%d").replace(tzinfo=timezone.utc))
        items.append(f'''    <item><title>{esc(tr(note["title"], lang))}</title><link>{link}</link><guid isPermaLink="true">{link}</guid><pubDate>{published}</pubDate><description>{esc(tr(note["summary"], lang))}</description></item>''')
    content = f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>{title}</title><link>{home}</link><atom:link href="{ORIGIN}/{filename}" rel="self" type="application/rss+xml"/>
<description>{esc(UI[lang]["siteDescription"])}</description><language>{"zh-CN" if lang == "zh" else "en"}</language><lastBuildDate>{format_datetime(updated)}</lastBuildDate>
{chr(10).join(items)}
</channel></rss>
'''
    write_page(ROOT / filename, content)


def main() -> None:
    data = load_data()
    for directory in (ROOT / "notes", ROOT / "zh" / "notes"):
        if directory.exists():
            shutil.rmtree(directory)
    for lang in ("en", "zh"):
        write_page(ROOT / ("index.html" if lang == "en" else "zh" / Path("index.html")), render_home(data, lang))
        for index, note in enumerate(data["notes"]["notes"]):
            write_page(ROOT / note_url(lang, note["slug"]).lstrip("/") / "index.html", render_note(data, note, index, lang))
    build_legacy_note_redirect(data["notes"]["notes"])
    build_sitemap(data)
    build_feed(data, "en")
    build_feed(data, "zh")
    (ROOT / "robots.txt").write_text("# Public academic content for search engines and AI agents.\nUser-agent: *\nAllow: /\n\nSitemap: https://miracleyang.com/sitemap.xml\n", encoding="utf-8")
    print("generated robots.txt")


if __name__ == "__main__":
    main()
