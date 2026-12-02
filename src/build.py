# -*- coding: utf-8 -*-
"""Static site generator for GOLDENJOY SOLUTIONS (v2, minimal).

Usage:  python3 src/build.py
Output: public/  (Chinese at root, English under /en/). Deploy public/ to Cloudflare Pages.
"""
import html, json, re, shutil, urllib.parse
from pathlib import Path
from content import T, CONTACT, JURISDICTIONS

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
OUT = ROOT / "public"
SITE_URL = "https://goldenjoysolutions.com"
YEAR = 2026
PAGES = ["home", "services", "packages", "about", "contact"]
FILE = {"home": "index.html", "services": "services.html", "packages": "packages.html", "about": "about.html", "contact": "contact.html"}

e = html.escape

LOGO = '<img class="mark" src="{prefix}assets/images/logo-mark.png" alt="" width="38" height="38">'
I = {
    "arrow": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "ne": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 17 17 7M8 7h9v9" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "plus": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5v14M5 12h14" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>',
    "sun": '<svg class="i-sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>',
    "moon": '<svg class="i-moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5Z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>',
    "phone": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8.4 3.5H5.6A1.6 1.6 0 0 0 4 5.2C4.4 13.4 10.6 19.6 18.8 20a1.6 1.6 0 0 0 1.7-1.6v-2.8a1 1 0 0 0-.8-1l-3.4-.8a1 1 0 0 0-1 .3l-1.5 1.6a12.4 12.4 0 0 1-5.5-5.5l1.6-1.5a1 1 0 0 0 .3-1l-.8-3.4a1 1 0 0 0-1-.8Z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="m3.5 6 8.5 7 8.5-7" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21Z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/><circle cx="12" cy="9.5" r="2.5" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>',
    "wa": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M12 2a10 10 0 00-8.6 15.1L2 22l5-1.3A10 10 0 1012 2zm0 18.2a8.2 8.2 0 01-4.2-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1112 20.2zm4.5-6.1c-.25-.12-1.47-.72-1.7-.8s-.39-.13-.56.12-.64.8-.78.97-.29.19-.54.06a6.7 6.7 0 01-3.34-2.92c-.25-.43.25-.4.72-1.34a.45.45 0 00-.02-.43c-.06-.12-.56-1.35-.77-1.85s-.41-.42-.56-.43h-.48a.92.92 0 00-.67.31 2.8 2.8 0 00-.87 2.08 4.87 4.87 0 001.02 2.58 11.1 11.1 0 004.26 3.77c1.58.68 2.2.74 3 .62a2.55 2.55 0 001.67-1.18 2.07 2.07 0 00.15-1.18c-.06-.11-.23-.17-.48-.3z"/></svg>',
}

THEME_INIT = """(function(){var d=document.documentElement;d.classList.add('js');try{var t=localStorage.getItem('gj-theme');if(t==='light'||t==='dark')d.setAttribute('data-theme',t);}catch(e){}})();"""


def wa_link(text=""):
    q = "?text=" + urllib.parse.quote(text) if text else ""
    return f"https://wa.me/{CONTACT['whatsapp_num']}{q}"


def href(lang, page, prefix):
    return prefix + ("" if lang == "zh" else "en/") + FILE[page]


def img(name, alt, prefix, cls="", eager=False):
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    c = f' class="{cls}"' if cls else ""
    return f'<img{c} src="{prefix}assets/images/{name}" alt="{e(alt)}" width="1200" height="800" {load}>'


def lines(parts, tag="h1", cls="display"):
    inner = "".join(f'<span class="line"><span>{p}</span></span>' for p in parts)
    return f'<{tag} class="{cls} split">{inner}</{tag}>'


def label(n, text):
    return f'<p class="label reveal"><span class="label-n">({n})</span>{text}</p>'


def words(text, lang):
    """Wrap words (en) or characters (zh) for the scroll-highlight statement."""
    if lang == "zh":
        toks = list(text)
        return "".join(f"<span>{e(c)}</span>" for c in toks)
    return " ".join(f"<span>{e(w)}</span>" for w in text.split())


def tick_list(items):
    return "".join(f"<li>{i}</li>" for i in items)


# ------------------------------------------------------------------ layout
def layout(lang, page, body, prefix):
    t = T[lang]
    other = "en" if lang == "zh" else "zh"
    title, desc = t["meta"][page]
    slug = "" if page == "home" else FILE[page][:-5]
    canonical = f"{SITE_URL}/{'' if lang == 'zh' else 'en/'}{slug}"
    cur = ' aria-current="page"'
    nav = "".join(f'<li><a href="{href(lang, p, prefix)}"{cur if p == page else ""}><span data-text="{e(t["nav"][p])}">{t["nav"][p]}</span></a></li>' for p in PAGES[0:4])
    other_href = prefix + ("en/" if other == "en" else "") + FILE[page]
    ld = {"@context": "https://schema.org", "@type": "ProfessionalService", "name": CONTACT["company"], "url": SITE_URL,
          "telephone": CONTACT["phone"], "email": CONTACT["email"],
          "address": {"@type": "PostalAddress", "streetAddress": "#10-10, 200 Jalan Sultan, Textile Centre", "postalCode": "199018", "addressLocality": "Singapore", "addressCountry": "SG"},
          "areaServed": JURISDICTIONS["en"]}
    fonts = ("family=Noto+Sans+SC:wght@300;400;500;700&family=Inter:wght@400;500&family=Instrument+Serif:ital@0;1"
             if lang == "zh" else "family=Inter+Tight:wght@300;400;500;600&family=Inter:wght@400;500&family=Instrument+Serif:ital@0;1")
    flinks = "".join(f'<li><a href="{href(lang, p, prefix)}">{t["nav"][p]}</a></li>' for p in PAGES)
    return f"""<!doctype html>
<html lang="{t['lang_attr']}" class="lang-{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="zh" href="{SITE_URL}/{slug}">
<link rel="alternate" hreflang="en" href="{SITE_URL}/en/{slug}">
<link rel="alternate" hreflang="x-default" href="{SITE_URL}/{slug}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE_URL}/assets/images/solution-company-formation.jpg">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#f5f7fb" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#071a3a" media="(prefers-color-scheme: dark)">
<script>{THEME_INIT}</script>
<noscript><style>.reveal,.split .line>span,.img-reveal{{opacity:1!important;transform:none!important;clip-path:none!important}}</style></noscript>
<link rel="icon" href="{prefix}assets/favicon.png" type="image/png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{fonts}&display=swap">
<link rel="stylesheet" href="{prefix}assets/css/style.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body class="page-{page}">
<a class="skip" href="#main">{t['skip']}</a>
<div class="progress" aria-hidden="true"></div>
<header class="header" data-header>
  <div class="wrap header-in">
    <a class="logo" href="{href(lang, 'home', prefix)}" aria-label="GOLDENJOY SOLUTIONS">{LOGO.replace('{prefix}', prefix)}<span>GOLDENJOY<small>SOLUTIONS</small></span></a>
    <nav class="nav" id="nav" aria-label="Main">
      <ul>{nav}</ul>
      <a class="nav-contact" href="{href(lang, 'contact', prefix)}"{cur if page == 'contact' else ''}>{t['nav']['contact']} {I['arrow']}</a>
    </nav>
    <div class="tools">
      <a class="tool lang" href="{other_href}" hreflang="{other}" aria-label="{t['switch_aria']}">{t['switch_label']}</a>
      <button class="tool theme" type="button" data-theme-toggle aria-label="{t['theme']}" title="{t['theme']}">{I['sun']}{I['moon']}</button>
      <button class="tool burger" type="button" aria-expanded="false" aria-controls="nav" data-menu><span></span><span></span><span class="sr-only">{t['menu']}</span></button>
    </div>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="footer">
  <div class="wrap">
    <div class="foot-grid">
      <p class="foot-about">{t['footer_about']}</p>
      <div><p class="foot-h">{t['footer_nav']}</p><ul class="foot-list">{flinks}</ul></div>
      <div><p class="foot-h">{t['footer_contact']}</p>
        <ul class="foot-list">
          <li><a class="ic" href="{CONTACT['phone_href']}">{I['phone']}<span>{CONTACT['phone']}</span></a></li>
          <li><a class="ic" href="{wa_link()}" target="_blank" rel="noopener">{I['wa']}<span>{CONTACT['whatsapp']}</span></a></li>
          <li><a class="ic" href="mailto:{CONTACT['email']}">{I['mail']}<span>{CONTACT['email']}</span></a></li>
          <li class="ic muted">{I['pin']}<span>{t['address']}</span></li>
        </ul>
      </div>
    </div>
    <p class="wordmark" aria-hidden="true">GOLDENJOY</p>
    <div class="foot-bottom">
      <p>© {YEAR} {CONTACT['company']} {t['rights']}</p>
      <p>{t['footer_disclaimer']}</p>
    </div>
  </div>
</footer>
<a class="wa" href="{wa_link(t['contact_page']['msg_intro'])}" target="_blank" rel="noopener" aria-label="{t['wa_float']}">{I['wa']}</a>
<script src="{prefix}assets/js/main.js" defer></script>
</body>
</html>
"""


# ------------------------------------------------------------------ shared blocks
def page_hero(lang, page, lead, prefix, n="01"):
    t = T[lang]
    return f"""<section class="phero">
  <div class="wrap">
    {label(n, t['nav'][page])}
    {lines(t['page_titles'][page])}
    <p class="phero-lead reveal">{lead}</p>
  </div>
</section>"""


def marquee(lang):
    j = JURISDICTIONS[lang]
    row = "".join(f"<span>{e(x)}</span><i>✦</i>" for x in j)
    return f'<section class="marquee" aria-label="{e(", ".join(j))}"><div class="marquee-track" aria-hidden="true"><div>{row}</div><div>{row}</div></div></section>'


def statement(lang):
    return f'<section class="statement"><div class="wrap"><p class="statement-text" data-words>{words(T[lang]["statement"], lang)}</p></div></section>'


def cta(lang, prefix, n):
    t = T[lang]
    return f"""<section class="cta">
  <div class="wrap">
    {label(n, t['home']['cta_title'])}
    <a class="cta-big" href="{href(lang, 'contact', prefix)}">
      <span class="cta-text split"><span class="line"><span>{t['big_cta']}</span></span></span>
      <span class="cta-circle" data-magnetic>{I['arrow']}</span>
    </a>
    <div class="cta-row reveal">
      <p>{t['home']['cta_lead']}</p>
      <div class="cta-links">
        <a class="chip" href="{wa_link(t['contact_page']['msg_intro'])}" target="_blank" rel="noopener">{I['wa']}<span>WhatsApp</span></a>
        <a class="chip" href="{CONTACT['phone_href']}">{I['phone']}<span>{t['labels']['phone']}</span></a>
        <a class="chip" href="mailto:{CONTACT['email']}">{I['mail']}<span>{t['labels']['email']}</span></a>
      </div>
    </div>
  </div>
</section>"""


def boundaries(lang, n):
    t = T[lang]
    rows = "".join(f'<li class="reveal"><span>0{i+1}</span>{b}</li>' for i, b in enumerate(t["boundaries"]))
    return f"""<section class="sec">
  <div class="wrap grid-12">
    <div class="col-head">{label(n, t['boundaries_eyebrow'])}<h2 class="h2 reveal">{t['boundaries_title']}</h2><p class="muted reveal">{t['boundaries_lead']}</p></div>
    <ol class="rows col-body">{rows}</ol>
  </div>
</section>"""


def packages_cols(lang, prefix, full):
    t = T[lang]; pp = t["packages_page"]
    out = []
    for i, p in enumerate(t["packages"]):
        feat = p.get("featured")
        link = href(lang, "contact", prefix) + "?interest=" + urllib.parse.quote(p["name"]) if full else href(lang, "packages", prefix)
        ul = f'<ul class="ticks">{tick_list(p["items"])}</ul>' if full else ""
        tag = f'<span class="tag">{pp["popular"]}</span>' if feat else ""
        media = f'<div class="pkg-img img-reveal">{img(p["img"], p["name"], prefix)}</div>' if full else ""
        out.append(f"""<a class="pkg reveal{' feat' if feat else ''}" href="{link}">
  <div class="pkg-top"><span class="num">0{i+1}</span>{tag}</div>
  {media}
  <h3>{p['name']}</h3>
  <p class="muted">{p['for']}</p>
  {ul}
  <span class="pkg-foot"><span>{pp['choose'] if full else pp['price']}</span>{I['arrow']}</span>
</a>""")
    return f'<div class="pkgs">{"".join(out)}</div>'


# ------------------------------------------------------------------ pages
def page_home(lang, prefix):
    t = T[lang]; h = t["home"]
    meta = "".join(f"<li>{m}</li>" for m in t["hero_meta"])
    idx = "".join(f"""<li><a class="idx-row" href="{href(lang, 'services', prefix)}#{s['id']}" data-i="{i}">
  <span class="num">0{i+1}</span><span class="idx-main"><span class="idx-title">{s['title']}</span><span class="idx-desc">{s['short']}</span></span><span class="idx-arrow">{I['arrow']}</span>
</a></li>""" for i, s in enumerate(t["systems"]))
    media = "".join(f'<img src="{prefix}assets/images/{s["img"]}" alt="" width="1200" height="800" loading="lazy" decoding="async" data-i="{i}"{" class=on" if i == 0 else ""}>' for i, s in enumerate(t["systems"]))
    stats = "".join(f'<div class="stat reveal"><p class="stat-n"><span data-count="{a}">{a}</span>{b}</p><p class="muted">{c}</p></div>' for a, b, c in t["stats"])
    steps = "".join(f'<li class="step reveal" style="--i:{i}"><span class="step-dot"></span><span class="num">0{i+1}</span><h3>{a}</h3><p class="muted">{b}</p></li>' for i, (a, b) in enumerate(t["process"]))
    adv = "".join(f'<li class="reveal"><span>0{i+1}</span>{a}</li>' for i, a in enumerate(t["advantages"]))
    aud = "".join(f"<li>{a}</li>" for a in t["audience"])
    return f"""<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <p class="label hero-label"><span class="label-n">(00)</span>{h['eyebrow']}</p>
      {lines(t['title_lines'])}
      <p class="hero-lead reveal">{h['lead']}</p>
      <div class="hero-actions reveal">
        <a class="btn" href="{href(lang, 'contact', prefix)}" data-magnetic><span>{t['cta']}</span>{I['arrow']}</a>
        <a class="ulink" href="{href(lang, 'services', prefix)}">{h['cta2']} {I['arrow']}</a>
      </div>
    </div>
    <div class="globe-wrap reveal">
      <canvas class="globe" data-globe aria-label="{e(', '.join(JURISDICTIONS[lang]))}" role="img"></canvas>
      <p class="globe-hint">{t['drag']}</p>
    </div>
  </div>
  <div class="wrap hero-foot">
    <ul class="hero-meta">{meta}</ul>
    <span class="scroll-cue">{t['scroll']}<i></i></span>
  </div>
</section>

{marquee(lang)}
{statement(lang)}

<section class="sec">
  <div class="wrap">
    <div class="sec-head">{label('01', h['sys_eyebrow'])}<h2 class="h2 reveal">{h['sys_title']}</h2></div>
    <div class="idx-split"><ul class="idx" data-idx>{idx}</ul><div class="idx-media img-reveal" aria-hidden="true">{media}</div></div>
  </div>
</section>

<section class="sec sec-tint">
  <div class="wrap stats">{stats}</div>
</section>

<section class="sec">
  <div class="wrap">
    <div class="sec-head">{label('02', h['proc_eyebrow'])}<h2 class="h2 reveal">{h['proc_title']}</h2></div>
    <ol class="steps" data-steps><span class="steps-line"><i></i></span>{steps}</ol>
  </div>
</section>

<section class="band img-reveal">{img('solution-family-personal.jpg', '', prefix, 'parallax')}</section>

<section class="sec">
  <div class="wrap grid-12">
    <div class="col-head">{label('03', h['why_eyebrow'])}<h2 class="h2 reveal">{h['why_title']}</h2>
      <p class="small-h reveal">{h['fit_title']}</p><ul class="pills reveal">{aud}</ul></div>
    <ol class="rows col-body">{adv}</ol>
  </div>
</section>

<section class="sec sec-tint">
  <div class="wrap">
    <div class="sec-head split-head">
      <div>{label('04', h['pkg_eyebrow'])}<h2 class="h2 reveal">{h['pkg_title']}</h2></div>
      <a class="ulink reveal" href="{href(lang, 'packages', prefix)}">{t['view_all']} {I['arrow']}</a>
    </div>
    {packages_cols(lang, prefix, False)}
  </div>
</section>

{boundaries(lang, '05')}
{cta(lang, prefix, '06')}"""


def page_services(lang, prefix):
    t = T[lang]
    blocks = []
    for i, s in enumerate(t["systems"]):
        items = "".join(f"""<article class="svc-item reveal">
  <div class="svc-img img-reveal">{img(im, ti, prefix)}</div>
  <div class="svc-text"><h3>{ti}</h3><p class="muted">{de}</p></div>
</article>""" for im, ti, de in s["items"])
        blocks.append(f"""<section class="sec svc" id="{s['id']}">
  <div class="wrap grid-12">
    <div class="col-head sticky">
      <span class="big-num reveal">0{i+1}</span>
      <h2 class="h2 reveal">{s['title']}</h2>
      <p class="muted reveal">{s['intro']}</p>
    </div>
    <div class="col-body svc-items">{items}</div>
  </div>
</section>""")
    admin = "".join(f"""<article class="mini reveal">
  <div class="mini-img img-reveal">{img(im, ti, prefix)}</div>
  <h3>{ti}</h3><p class="muted">{de}</p>
</article>""" for im, ti, de in t["admin"])
    toc = "".join(f'<li><a href="#{s["id"]}"><span class="num">0{i+1}</span>{s["title"]}</a></li>' for i, s in enumerate(t["systems"]))
    return f"""{page_hero(lang, 'services', t['services_page']['lead'], prefix)}
<nav class="wrap toc reveal" aria-label="{t['nav']['services']}"><ul>{toc}</ul></nav>
{''.join(blocks)}
<section class="sec sec-tint" id="admin">
  <div class="wrap">
    <div class="sec-head">{label('05', t['admin_eyebrow'])}<h2 class="h2 reveal">{t['admin_title']}</h2><p class="muted reveal measure">{t['admin_lead']}</p></div>
    <div class="minis">{admin}</div>
  </div>
</section>
{marquee(lang)}
{cta(lang, prefix, '06')}"""


def page_packages(lang, prefix):
    t = T[lang]; pp = t["packages_page"]
    how = "".join(f'<div class="how reveal"><span class="num">0{i+1}</span><h3>{a}</h3><p class="muted">{b}</p></div>' for i, (a, b) in enumerate(pp["how"]))
    return f"""{page_hero(lang, 'packages', pp['lead'], prefix)}
<section class="sec pt0"><div class="wrap">{packages_cols(lang, prefix, True)}</div></section>
<section class="sec sec-tint">
  <div class="wrap grid-12">
    <div class="col-head">{label('02', pp['how_title'])}</div>
    <div class="col-body hows">{how}</div>
  </div>
</section>
{boundaries(lang, '03')}
{cta(lang, prefix, '04')}"""


def page_about(lang, prefix):
    t = T[lang]; ap = t["about_page"]; h = t["home"]
    pr = "".join(f'<div class="principle reveal"><span class="num">0{i+1}</span><h3>{a}</h3><p class="muted">{b}</p></div>' for i, (a, b) in enumerate(ap["principles"]))
    adv = "".join(f'<li class="reveal"><span>0{i+1}</span>{a}</li>' for i, a in enumerate(t["advantages"]))
    aud = "".join(f"<li>{a}</li>" for a in t["audience"])
    return f"""{page_hero(lang, 'about', ap['lead'], prefix)}
<section class="band img-reveal">{img('support-physical-office.jpg', '', prefix, 'parallax')}</section>
{statement(lang)}
<section class="sec">
  <div class="wrap">
    <div class="sec-head">{label('02', ap['principles_title'])}</div>
    <div class="principles">{pr}</div>
  </div>
</section>
<section class="sec sec-tint">
  <div class="wrap grid-12">
    <div class="col-head">{label('03', h['adv_title'])}<h2 class="h2 reveal">{h['why_title']}</h2>
      <p class="small-h reveal">{h['fit_title']}</p><ul class="pills reveal">{aud}</ul></div>
    <ol class="rows col-body">{adv}</ol>
  </div>
</section>
{boundaries(lang, '04')}
<section class="sec">
  <div class="wrap grid-12">
    <div class="col-head">{label('05', ap['office_title'])}</div>
    <div class="col-body office reveal">
      <h2 class="h2">{CONTACT['company']}</h2>
      <p class="muted">{t['address']}</p>
      <a class="ulink" href="{CONTACT['map']}" target="_blank" rel="noopener">Google Maps {I['ne']}</a>
    </div>
  </div>
</section>
{cta(lang, prefix, '06')}"""


def page_contact(lang, prefix):
    t = T[lang]; cp = t["contact_page"]; L = t["labels"]
    opts = "".join(f"<option>{o}</option>" for o in cp["interest_opts"] + [p["name"] for p in t["packages"]])
    rows = [
        (L["phone"], CONTACT["phone"], CONTACT["phone_href"], False, "phone"),
        (L["whatsapp"], CONTACT["whatsapp"], wa_link(cp["msg_intro"]), True, "wa"),
        (L["email"], CONTACT["email"], "mailto:" + CONTACT["email"], False, "mail"),
        (L["address"], t["address"], CONTACT["map"], True, "pin"),
    ]
    EXT = ' target="_blank" rel="noopener"'
    crow = "".join(f'<li class="reveal"><a href="{u}"{EXT if ext else ""}><span class="c-ic">{I[ic]}</span><span class="small-h">{k}</span><span class="c-val">{v}</span>{I["ne"]}</a></li>'
                   for k, v, u, ext, ic in rows)
    faq = "".join(f'<details class="faq-item reveal"><summary>{q}<span class="faq-ic">{I["plus"]}</span></summary><div class="faq-a"><p class="muted">{a}</p></div></details>' for q, a in cp["faq"])
    data = json.dumps({"wa": CONTACT["whatsapp_num"], "email": CONTACT["email"], "intro": cp["msg_intro"],
                       "labels": [cp["name"], cp["contact"], cp["interest"], cp["message"]], "required": cp["required"]}, ensure_ascii=False)
    return f"""{page_hero(lang, 'contact', cp['lead'], prefix)}
<section class="sec pt0">
  <div class="wrap grid-12">
    <div class="col-head"><ul class="contact-rows">{crow}</ul><p class="muted company">{CONTACT['company']}</p></div>
    <form class="col-body form reveal" data-enquiry='{e(data)}' novalidate>
      <p class="label"><span class="label-n">(→)</span>{cp['form_title']}</p>
      <div class="field"><input id="f-name" name="name" autocomplete="name" placeholder=" " required><label for="f-name">{cp['name']}</label></div>
      <div class="field"><input id="f-contact" name="contact" autocomplete="email" placeholder=" "><label for="f-contact">{cp['contact']}</label></div>
      <div class="field select"><select id="f-interest" name="interest">{opts}</select><label for="f-interest" class="fixed">{cp['interest']}</label></div>
      <div class="field"><textarea id="f-msg" name="message" rows="4" placeholder=" " required></textarea><label for="f-msg">{cp['message']}</label></div>
      <p class="form-error" role="alert" hidden></p>
      <div class="form-actions">
        <button class="btn" type="submit" value="wa"><span>{cp['send_wa']}</span>{I['arrow']}</button>
        <button class="ulink" type="submit" value="email">{cp['send_email']} {I['ne']}</button>
      </div>
      <p class="muted fine">{cp['form_note']}</p>
    </form>
  </div>
</section>
<section class="sec sec-tint">
  <div class="wrap grid-12">
    <div class="col-head">{label('02', 'FAQ')}<h2 class="h2 reveal">{cp['faq_title']}</h2></div>
    <div class="col-body faq">{faq}</div>
  </div>
</section>"""


BUILDERS = {"home": page_home, "services": page_services, "packages": page_packages, "about": page_about, "contact": page_contact}


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC / "assets", OUT / "assets")
    for lang in ("zh", "en"):
        prefix = "" if lang == "zh" else "../"
        d = OUT if lang == "zh" else OUT / "en"
        d.mkdir(parents=True, exist_ok=True)
        for p in PAGES:
            (d / FILE[p]).write_text(layout(lang, p, BUILDERS[p](lang, prefix), prefix), encoding="utf-8")
    sm = "".join(f"<url><loc>{SITE_URL}/{'' if l == 'zh' else 'en/'}{'' if p == 'home' else FILE[p][:-5]}</loc></url>" for l in ("zh", "en") for p in PAGES)
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>', encoding="utf-8")
    host = SITE_URL.split("//", 1)[1]
    (OUT / ".htaccess").write_text(f"# Force HTTPS and non-www\nRewriteEngine On\nRewriteCond %{{HTTPS}} off [OR]\nRewriteCond %{{HTTP_HOST}} ^www\\. [NC]\nRewriteRule ^ https://{host}%{{REQUEST_URI}} [L,R=301]\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")
    print("Built", len(PAGES) * 2, "pages into", OUT)


if __name__ == "__main__":
    main()
