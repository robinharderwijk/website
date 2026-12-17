#!/usr/bin/env python3
"""Bouwt de statische site van Robin Harderwijk Clarence naar docs/.

Gebruik: python3 build.py
Vereist: pip install markdown
"""
import datetime as dt
import html
import re
import shutil
import tomllib
from pathlib import Path
from urllib.parse import urlparse

import markdown

ROOT = Path(__file__).parent
OUT = ROOT / "docs"
CONF = tomllib.loads((ROOT / "site.toml").read_text(encoding="utf-8"))
BASE_URL = CONF["base_url"].rstrip("/")
BASE_PATH = (urlparse(BASE_URL).path.rstrip("/") + "/") or "/"

# Paginasleutel -> pad per taal
PATHS = {
    "home":         {"nl": "",             "en": "en/"},
    "about":        {"nl": "over/",        "en": "en/about/"},
    "questions":    {"nl": "vragen/",      "en": "en/questions/"},
    "writing":      {"nl": "artikelen/",   "en": "en/writing/"},
    "publications": {"nl": "publicaties/", "en": "en/publications/"},
    "links":        {"nl": "links/",       "en": "en/links/"},
    "contact":      {"nl": "contact/",     "en": "en/contact/"},
    "privacy":      {"nl": "privacy/",     "en": "en/privacy/"},
    "thanks":       {"nl": "bedankt/",     "en": "en/thanks/"},
}

T = {
    "nl": {
        "nav": [("about", "Over mij"), ("questions", "Vragen"), ("writing", "Artikelen"),
                ("publications", "Publicaties"), ("links", "Links"), ("contact", "Contact")],
        "other": "en", "other_label": "English", "other_short": "EN",
        "skip": "Naar de inhoud",
        "footer": "Op deze site schrijf ik op persoonlijke titel. Wat hier staat, is geen standpunt van het ministerie van Volksgezondheid, Welzijn en Sport.",
        "privacy": "Privacy", "rss": "RSS",
        "recent": "Recente artikelen", "all_writing": "Alle artikelen",
        "writing_title": "Artikelen",
        "writing_intro": "Essays en analyses over gezondheidsdata, de European Health Data Space en de instituties die gegevens in de zorg bruikbaar moeten maken.",
        "writing_empty": "Hier verschijnen mijn essays en analyses.",
        "pub_empty": "",
        "kinds": {"artikel": "Artikel", "lezing": "Lezing", "panel": "Panel", "gastcollege": "Gastcollege"},
        "name": "Naam", "email": "E-mailadres", "message": "Bericht", "send": "Versturen",
        "form_note": "Uw gegevens worden alleen gebruikt om uw bericht te beantwoorden. Zie de [privacyverklaring](/privacy/).",
        "form_off": "Het contactformulier is nog niet actief. U kunt mij in de tussentijd bereiken via LinkedIn.",
        "subject": "Nieuw bericht via robinharderwijk.nl",
        "links_bio": "Over gezondheidsdata, instituties en de vraag hoe je ze laat werken.",
        "links": [("linkedin", "LinkedIn"), ("writing", "Artikelen"), ("publications", "Publicaties en optredens"),
                  ("about", "Over mij"), ("questions", "Vragen"), ("contact", "Contact"), ("rss", "RSS-feed")],
        "months": ["januari", "februari", "maart", "april", "mei", "juni", "juli",
                   "augustus", "september", "oktober", "november", "december"],
        "portrait_alt": "Portret van Robin Harderwijk Clarence",
        "back": "Alle artikelen",
        "not_found": "Deze pagina bestaat niet (meer).",
        "home_link": "Naar de startpagina",
        "rss_title": "Robin Harderwijk Clarence – artikelen",
        "aside": "Verder",
        "theme_dark": "Donkere weergave", "theme_light": "Lichte weergave",
        "sources": "Bronnen",
        "refs": "Noten en bronnen", "notes": "Noten", "note": "Noot", "back_to_text": "Terug naar de tekst bij noot",
        "q_placeholder": "Plaatshouder: deze vraag wordt samen met Robin geschreven. Hij laat zien hoe een vraag, toelichting en bronnen eruit komen te zien.",
        "q_closing": "Mist u een vraag, of beantwoordt u een van deze vragen anders dan ik? Laat het mij weten via het [contactformulier](/contact/). Uw reactie helpt bij het opstellen van de volgende lijst.",
    },
    "en": {
        "nav": [("about", "About"), ("questions", "Questions"), ("writing", "Writing"),
                ("publications", "Publications"), ("links", "Links"), ("contact", "Contact")],
        "other": "nl", "other_label": "Nederlands", "other_short": "NL",
        "skip": "Skip to content",
        "footer": "I write on this site in a personal capacity. Nothing here is the position of the Dutch Ministry of Health, Welfare and Sport.",
        "privacy": "Privacy", "rss": "RSS",
        "recent": "Recent writing", "all_writing": "All writing",
        "writing_title": "Writing",
        "writing_intro": "Essays and analyses on health data, the European Health Data Space and the institutions that have to make that data usable.",
        "writing_empty": "My essays and analyses will appear here.",
        "pub_empty": "",
        "kinds": {"artikel": "Article", "lezing": "Lecture", "panel": "Panel", "gastcollege": "Guest lecture"},
        "name": "Name", "email": "Email address", "message": "Message", "send": "Send",
        "form_note": "I use your details only to answer your message. See the [privacy statement](/en/privacy/).",
        "form_off": "The contact form is not active yet. Until it is, you can reach me on LinkedIn.",
        "subject": "New message via robinharderwijk.nl",
        "links_bio": "On health data, institutions, and how to make them work.",
        "links": [("linkedin", "LinkedIn"), ("writing", "Writing"), ("publications", "Publications and talks"),
                  ("about", "About"), ("questions", "Questions"), ("contact", "Contact"), ("rss", "RSS feed")],
        "months": ["January", "February", "March", "April", "May", "June", "July",
                   "August", "September", "October", "November", "December"],
        "portrait_alt": "Portrait of Robin Harderwijk Clarence",
        "back": "All writing",
        "not_found": "This page does not exist (any more).",
        "home_link": "Go to the home page",
        "rss_title": "Robin Harderwijk Clarence – writing",
        "aside": "Elsewhere",
        "theme_dark": "Dark mode", "theme_light": "Light mode",
        "sources": "Sources",
        "refs": "Notes and sources", "notes": "Notes", "note": "Note", "back_to_text": "Back to the text at note",
        "q_placeholder": "Placeholder: this question will be written together with Robin. It shows how a question, its explanation and its sources will look.",
        "q_closing": "Is a question missing, or do you answer one of these differently? Please tell me through the [contact form](/en/contact/). Your reply will help shape the next list.",
    },
}


def url(path):
    return BASE_PATH + path


def abs_url(path):
    return BASE_URL + "/" + path


def fix_links(s):
    """Interne links schrijf ik als /pad/; hier krijgen ze het juiste basispad."""
    if BASE_PATH == "/":
        return s
    return re.sub(r'(href|src)="/(?!/)', lambda m: f'{m.group(1)}="{BASE_PATH}', s)


def read_md(path):
    text = path.read_text(encoding="utf-8")
    meta, body = {}, text
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        body = m.group(2)
    return meta, body


def md(s):
    return fix_links(markdown.markdown(s, extensions=["smarty", "attr_list"],
                                       extension_configs={"smarty": {"smart_angled_quotes": False}}))


def fmt_date(d, lang):
    return f"{d.day} {T[lang]['months'][d.month - 1]} {d.year}"


def esc(s):
    return html.escape(s, quote=True)


# ---------- artikelen ----------

def load_articles(lang):
    arts = []
    for p in sorted((ROOT / "content" / "articles" / lang).glob("*.md")):
        meta, body = read_md(p)
        m = re.match(r"(\d{4}-\d{2}-\d{2})-(.+)\.md$", p.name)
        if not m or meta.get("draft") == "true":
            continue
        d = dt.date.fromisoformat(m.group(1))
        slug = m.group(2)
        base = PATHS["writing"][lang]
        arts.append({
            "date": d, "slug": slug, "path": f"{base}{slug}/",
            "title": meta.get("title", slug), "description": meta.get("description", ""),
            "pair": meta.get("translation", ""), "body": body,
        })
    arts.sort(key=lambda a: a["date"], reverse=True)
    return arts


ARTICLES = {lang: load_articles(lang) for lang in T}
# Artikelen en Publicaties verschijnen pas zodra er een eerste essay staat.
HAS_WRITING = any(ARTICLES[l] for l in T)
PUBLICATIONS = tomllib.loads((ROOT / "content" / "publications.toml").read_text(encoding="utf-8")).get("item", [])
# Publicaties en optredens verschijnen pas zodra er een eerste echte vermelding is.
HIDDEN = (set() if HAS_WRITING else {"writing"}) | (set() if PUBLICATIONS else {"publications"})

# Vragen: zolang er alleen plaatshouders staan, bestaat de pagina wel, maar is ze
# niet gelinkt in het menu of de sitemap en staat ze op noindex.
QUESTIONS = tomllib.loads((ROOT / "content" / "questions.toml").read_text(encoding="utf-8")).get("item", [])
HAS_QUESTIONS = any(not q.get("placeholder") for q in QUESTIONS)
UNLISTED = set() if HAS_QUESTIONS else {"questions"}


LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")


def ref_label(label, href, lang):
    """Korte naam voor een EUR-Lex-anker: Artikel 3, Overweging 7."""
    names = {"nl": ("Overweging", "Artikel"), "en": ("Recital", "Article")}[lang]
    m = re.search(r"#(rct|art)_(\d+)$", href)
    if m:
        return f"{names[0] if m.group(1) == 'rct' else names[1]} {m.group(2)}"
    return label


def split_article(body, lang):
    """Zet verwijzingen in de lopende tekst om in genummerde voetnoten.

    Een verwijzing tussen haakjes met een externe link, zoals "(artikel 5)",
    wordt een voetnootcijfer; de tekst tussen de haakjes komt in de voetnoot.
    Een losse externe link in een zin wordt gewone tekst met een voetnootcijfer.
    De bronnenlijst na "---" en "**Bronnen**" gaat apart mee.
    Geeft (tekst, [voetnoot_markdown], bronnen_markdown) terug."""
    body = re.sub(r"\A\s*# .*\n", "", body)
    parts = re.split(r"\n---\n+(?=\*\*(?:Bronnen|Sources)\*\*)", body, maxsplit=1)
    main = parts[0]
    src = re.sub(r"\A\*\*(Bronnen|Sources)\*\*\s*", "", parts[1]) if len(parts) > 1 else ""
    notes = []

    # 0. werknotities weg; markdown-voetnoten ([^1] met "[^1]: tekst") omzetten
    main = re.split(r"\n##\s+(?:Werknotities|Working notes)[^\n]*\n", main, maxsplit=1)[0]
    mm = re.split(r"\n(?:---\n+)?##\s+(?:Noten|Notes)\s*\n|\n---\n+(?=\[\^1\]:)", main, maxsplit=1)
    md_defs = {}
    if len(mm) == 2:
        main = mm[0].rstrip()
        for line in mm[1].splitlines():
            d = re.match(r"\[\^(\d+)\]:\s*(.*)", line)
            if d:
                md_defs[d.group(1)] = re.sub(
                    r"(?<![<(\[])(https?://[^\s<>]+?)(?=[.,;)]*(?:\s|$))", r"<\1>", d.group(2))

    def marker(note):
        notes.append(note)
        return f"FNREF{len(notes)}FNEND"

    if md_defs:
        main = re.sub(r"\[\^(\d+)\]", lambda m: marker(md_defs[m.group(1)]), main)

    # 1. verwijzingen tussen haakjes (haakjes binnen links tellen mee)
    out, i = [], 0
    while i < len(main):
        if main[i] == "(" and (i == 0 or main[i - 1] != "]"):
            depth, j = 0, i
            while j < len(main):
                depth += {"(": 1, ")": -1}.get(main[j], 0)
                if depth == 0:
                    break
                j += 1
            inner = main[i + 1:j]
            if j < len(main) and LINK_RE.search(inner):
                while out and out[-1] == " ":
                    out.pop()
                k = 1 if inner.startswith("[") else 0
                out.append(marker(inner[:k] + inner[k].upper() + inner[k + 1:]))
                i = j + 1
                continue
        out.append(main[i])
        i += 1
    main = "".join(out)

    # 2. losse links in een zin
    def repl(m):
        label, href = m.group(1), m.group(2)
        note = ref_label(label, href, lang)
        return label + marker(f"[{note}]({href})")

    main = LINK_RE.sub(repl, main)

    # 3. nummeren in volgorde van voorkomen
    order = [int(n) for n in re.findall(r"FNREF(\d+)FNEND", main)]
    renum = {old: new for new, old in enumerate(order, 1)}
    main = re.sub(r"FNREF(\d+)FNEND", lambda m: f"FNREF{renum[int(m.group(1))]}FNEND", main)
    notes = [notes[old - 1] for old in order]
    return main.rstrip() + "\n", notes, src.strip()


def inline_md(s):
    return re.sub(r"\A<p>(.*)</p>\Z", r"\1", md(s).strip(), flags=re.S)


def with_footnote_refs(html_text, lang):
    label = T[lang]["note"]
    return re.sub(r"FNREF(\d+)FNEND", lambda m: (
        f'<sup class="fn-ref"><a href="#fn-{m.group(1)}" id="fnref-{m.group(1)}" '
        f'aria-label="{label} {m.group(1)}">{m.group(1)}</a></sup>'), html_text)


def refs_box(notes, src, lang):
    if not notes and not src:
        return ""
    t = T[lang]
    out = [f'<details class="refs"><summary>{t["refs"]}</summary><div class="refs-body">']
    if notes:
        items = "".join(
            f'<li id="fn-{n}">{inline_md(note)} '
            f'<a class="fn-back" href="#fnref-{n}" aria-label="{t["back_to_text"]} {n}">↩</a></li>'
            for n, note in enumerate(notes, 1))
        out.append(f'<p class="refs-title">{t["notes"]}</p><ol class="footnotes">{items}</ol>')
    if src:
        out.append(f'<p class="refs-title">{t["sources"]}</p>')
        out.append(md(re.sub(r'(?<![<(])(https?://\S+)', r'<\1>', src)))
    out.append("</div></details>")
    return "".join(out)


def article_counterpart(art, lang):
    other = T[lang]["other"]
    for a in ARTICLES[other]:
        if art["pair"] and art["pair"] == a["slug"] or a["pair"] == art["slug"]:
            return a["path"]
    return PATHS["writing"][other]


# ---------- sjabloon ----------

def lang_switch(lang, other_path):
    # Altijd in dezelfde volgorde: NL · EN. De huidige taal is tekst, de andere een link.
    names = {"nl": ("NL", "Nederlands"), "en": ("EN", "English")}
    parts = []
    for code in ("nl", "en"):
        short, full = names[code]
        if code == lang:
            parts.append(f'<span class="lang-current" lang="{code}"><abbr title="{full}">{short}</abbr></span>')
        else:
            parts.append(f'<a href="{url(other_path)}" hreflang="{code}" lang="{code}" aria-label="{full}">{short}</a>')
    label = "Taal" if lang == "nl" else "Language"
    return f'<span class="lang-switch" role="group" aria-label="{label}">{parts[0]}<span class="sep" aria-hidden="true">·</span>{parts[1]}</span>'


def page(lang, key, path, title, description, content, other_path, body_class="", noindex=False):
    t = T[lang]
    nav = "".join(
        f'<li><a href="{url(PATHS[k][lang])}"{" aria-current=\"page\"" if k == key else ""}>{esc(label)}</a></li>'
        for k, label in t["nav"] if k not in HIDDEN | UNLISTED)
    full_title = CONF["name"] if key == "home" else f"{title} – {CONF['name']}"
    og_img = abs_url("img/portret.jpg") if CONF.get("portrait") else ""
    alt_lang = t["other"]
    head_extra = ""
    feed_url = url(PATHS["writing"][lang] + "feed.xml")
    rss_head = ("" if "rss" in HIDDEN else
                f'<link rel="alternate" type="application/rss+xml" title="{esc(t["rss_title"])}" href="{feed_url}">\n')
    rss_foot = "" if "rss" in HIDDEN else f' · <a href="{feed_url}">{t["rss"]}</a>'
    if noindex:
        head_extra += '<meta name="robots" content="noindex">\n'
    if og_img:
        head_extra += f'<meta property="og:image" content="{og_img}">\n'
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{abs_url(path)}">
<link rel="alternate" hreflang="{lang}" href="{abs_url(path)}">
<link rel="alternate" hreflang="{alt_lang}" href="{abs_url(other_path)}">
{rss_head}<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{abs_url(path)}">
<meta property="og:type" content="website">
<meta property="og:locale" content="{'nl_NL' if lang == 'nl' else 'en_GB'}">
{head_extra}<link rel="preload" href="{url('fonts/libre-caslon-text-latin-400-normal.woff2')}" as="font" type="font/woff2" crossorigin>
<script>try{{var m=localStorage.getItem("thema");if(m==="licht"||m==="donker")document.documentElement.dataset.theme=m;}}catch(e){{}}</script>
<link rel="stylesheet" href="{url('css/site.css')}">
<link rel="icon" href="{url('favicon.svg')}" type="image/svg+xml">
</head>
<body class="{body_class}">
<a class="skip" href="#inhoud">{t['skip']}</a>
<header class="masthead">
  <div class="wrap masthead-inner">
    <a class="wordmark" href="{url(PATHS['home'][lang])}">Robin Harderwijk Clarence</a>
    <nav aria-label="{'Hoofdmenu' if lang == 'nl' else 'Main menu'}">
      <ul>{nav}<li class="tools"><button type="button" class="theme-toggle" data-dark="{t['theme_dark']}" data-light="{t['theme_light']}" aria-label="{t['theme_dark']}" title="{t['theme_dark']}"><svg class="i-sun" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.3M12 19.2v2.3M2.5 12h2.3M19.2 12h2.3M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6"/></svg><svg class="i-moon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M20.2 14.6A8.4 8.4 0 0 1 9.4 3.8a8.4 8.4 0 1 0 10.8 10.8z"/></svg></button>{lang_switch(lang, other_path)}</li></ul>
    </nav>
  </div>
</header>
<main id="inhoud">
{content}
</main>
<footer class="colophon">
  <div class="wrap">
    <p>{esc(t['footer'])}</p>
    <p class="small">© {dt.date.today().year} Robin Harderwijk Clarence · <a href="{url(PATHS['privacy'][lang])}">{t['privacy']}</a>{rss_foot}</p>
  </div>
</footer>
<script src="{url('js/thema.js')}" defer></script>
</body>
</html>
"""


def portrait_img(lang, cls="portrait"):
    if not CONF.get("portrait"):
        return f'<div class="{cls} monogram" aria-hidden="true">RHC</div>'
    return (f'<img class="{cls}" src="{url("img/portret.jpg")}" '
            f'srcset="{url("img/portret-360.jpg")} 360w, {url("img/portret.jpg")} 720w" '
            f'sizes="(max-width: 40rem) 9rem, 15rem" width="720" height="899" alt="{T[lang]["portrait_alt"]}">')


def home_aside(lang):
    t = T[lang]
    rows = []
    for k, label in t["links"]:
        if k in ("rss", "writing") or k in HIDDEN | UNLISTED:
            continue
        if k == "linkedin":
            if not CONF.get("linkedin"):
                continue
            href = CONF["linkedin"]
        else:
            href = url(PATHS[k][lang])
        rows.append(f'<li><a href="{esc(href)}">{esc(label)}</a></li>')
    return f'<p class="aside-title">{t["aside"]}</p><ul>{"".join(rows)}</ul>'


def article_list(arts, lang, limit=None):
    if not arts:
        return ""
    items = []
    for a in arts[:limit]:
        items.append(f"""<li>
  <a href="{url(a['path'])}"><span class="entry-title">{esc(a['title'])}</span></a>
  <time datetime="{a['date'].isoformat()}">{fmt_date(a['date'], lang)}</time>
  {f'<p>{esc(a["description"])}</p>' if a['description'] else ''}
</li>""")
    return f'<ul class="entries">{"".join(items)}</ul>'


def write(path, s):
    f = OUT / path / "index.html" if not path.endswith(".xml") and not path.endswith(".html") else OUT / path
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(s, encoding="utf-8")


# ---------- pagina's ----------

def build_page(lang, fname):
    meta, body = read_md(ROOT / "content" / lang / fname)
    key = meta["key"]
    if key in HIDDEN:
        return
    t = T[lang]
    path = PATHS[key][lang]
    other_path = PATHS[key][t["other"]]
    title, desc = meta["title"], meta.get("description", "")
    noindex = meta.get("noindex") == "true" or key in UNLISTED

    if key == "home":
        recent = article_list(ARTICLES[lang], lang, 2)
        recent_html = (f'<section class="recent" aria-labelledby="recent-h"><h2 id="recent-h">{t["recent"]}</h2>{recent}'
                       f'<p class="more"><a href="{url(PATHS["writing"][lang])}">{t["all_writing"]} →</a></p></section>'
                       if recent else "")
        content = f"""<div class="wrap">
<section class="hero">
  <div class="hero-text">
    <h1>Robin Harderwijk Clarence</h1>
    <p class="lede">{esc(meta['lede'])}</p>
  </div>
  {portrait_img(lang)}
</section>
<div class="home-grid">
  <div class="prose">{recent_html}{md(body)}</div>
  <aside class="sidebar">{home_aside(lang)}</aside>
</div>
</div>"""
        return write(path, page(lang, key, path, title, desc, content, other_path, "home"))

    if key == "links":
        items = []
        for k, label in t["links"]:
            if k in HIDDEN | UNLISTED:
                continue
            if k == "linkedin":
                if not CONF.get("linkedin"):
                    continue
                href = CONF["linkedin"]
            elif k == "rss":
                href = url(PATHS["writing"][lang] + "feed.xml")
            else:
                href = url(PATHS[k][lang])
            items.append(f'<li><a href="{esc(href)}">{esc(label)}</a></li>')
        content = f"""<div class="wrap narrow linkpage">
  {portrait_img(lang, "portrait round")}
  <h1>Robin Harderwijk Clarence</h1>
  <p class="lede">{esc(t['links_bio'])}</p>
  <ul class="linklist">{"".join(items)}</ul>
</div>"""
        return write(path, page(lang, key, path, title, desc, content, other_path, "links"))

    extra = ""
    if key == "publications":
        pubs = tomllib.loads((ROOT / "content" / "publications.toml").read_text(encoding="utf-8")).get("item", [])
        pubs.sort(key=lambda p: p["date"], reverse=True)
        if pubs:
            rows = []
            for p in pubs:
                d = p["date"]
                kind = t["kinds"].get(p.get("kind", ""), "")
                title_html = (f'<a href="{esc(p["url"])}">{esc(p["title"])}</a>' if p.get("url") else esc(p["title"]))
                rows.append(f"""<li>
  <span class="entry-title">{title_html}</span>
  <span class="meta">{esc(kind)}{' · ' if kind else ''}{esc(p.get('venue', ''))} · <time datetime="{d.isoformat()}">{fmt_date(d, lang)}</time></span>
</li>""")
            extra = f'<ul class="entries">{"".join(rows)}</ul>'

    if key == "contact":
        if CONF.get("web3forms_key"):
            extra = f"""<form class="contact" action="https://api.web3forms.com/submit" method="POST">
  <input type="hidden" name="access_key" value="{esc(CONF['web3forms_key'])}">
  <input type="hidden" name="subject" value="{esc(t['subject'])}">
  <input type="hidden" name="from_name" value="robinharderwijk.nl">
  <input type="hidden" name="redirect" value="{abs_url(PATHS['thanks'][lang])}">
  <input type="checkbox" name="botcheck" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
  <label>{t['name']}<input type="text" name="name" required autocomplete="name"></label>
  <label>{t['email']}<input type="email" name="email" required autocomplete="email"></label>
  <label>{t['message']}<textarea name="message" rows="7" required></textarea></label>
  <div class="h-captcha" data-captcha="true"></div>
  <button type="submit">{t['send']}</button>
  <div class="small">{md(t['form_note'])}</div>
</form>
<script src="https://web3forms.com/client/script.js" async defer></script>"""
        else:
            li = f' <a href="{esc(CONF["linkedin"])}">LinkedIn →</a>' if CONF.get("linkedin") else ""
            extra = f'<p class="notice">{esc(t["form_off"])}{li}</p>'

    if key == "questions":
        blocks = []
        for i, q in enumerate(QUESTIONS, 1):
            flag = f'<p class="notice">{esc(t["q_placeholder"])}</p>' if q.get("placeholder") else ""
            srcs = "".join(
                f'<li><a href="{esc(s["url"])}">{esc(s.get("title_" + lang, s["title"]))}</a></li>' for s in q.get("sources", []))
            srcs_html = f'<p class="sources-title">{t["sources"]}</p><ul class="sources">{srcs}</ul>' if srcs else ""
            blocks.append(f'''<section class="question" id="q{i}">
  {flag}
  <h2>{esc(q["question_" + lang])}</h2>
  {md(q["note_" + lang])}
  {srcs_html}
</section>''')
        extra = "".join(blocks) + f'<p class="q-closing">{md(t["q_closing"]).removeprefix("<p>").removesuffix("</p>")}</p>'

    content = f"""<div class="wrap narrow">
<article class="prose">
  <h1>{esc(title)}</h1>
  {md(body)}
  {extra}
</article>
</div>"""
    write(path, page(lang, key, path, title, desc, content, other_path, key, noindex))


def build_writing(lang):
    t = T[lang]
    path = PATHS["writing"][lang]
    arts = ARTICLES[lang]
    listing = article_list(arts, lang) or f'<p class="empty">{t["writing_empty"]}</p>'
    content = f"""<div class="wrap narrow">
<article class="prose">
  <h1>{t['writing_title']}</h1>
  <p class="lede">{esc(t['writing_intro'])}</p>
  {listing}
</article>
</div>"""
    if HAS_WRITING:
        write(path, page(lang, "writing", path, t["writing_title"], t["writing_intro"], content,
                         PATHS["writing"][t["other"]], "writing"))

    for a in arts:
        content = f"""<div class="wrap narrow">
<article class="prose essay">
  <header>
    <p class="kicker"><a href="{url(path)}">{t['writing_title']}</a></p>
    <h1>{esc(a['title'])}</h1>
    <p class="byline">Robin Harderwijk Clarence · <time datetime="{a['date'].isoformat()}">{fmt_date(a['date'], lang)}</time></p>
  </header>
  {with_footnote_refs(md(split_article(a['body'], lang)[0]), lang)}
  {refs_box(*split_article(a['body'], lang)[1:], lang)}
  <p class="more"><a href="{url(path)}">← {t['back']}</a></p>
</article>
</div>"""
        write(a["path"], page(lang, "writing", a["path"], a["title"], a["description"], content,
                              article_counterpart(a, lang), "essay"))

    # RSS
    items = "".join(f"""<item>
<title>{esc(a['title'])}</title>
<link>{abs_url(a['path'])}</link>
<guid>{abs_url(a['path'])}</guid>
<pubDate>{dt.datetime.combine(a['date'], dt.time(8)).strftime('%a, %d %b %Y %H:%M:%S +0100')}</pubDate>
<description>{esc(a['description'])}</description>
</item>""" for a in arts[:20])
    feed = f"""<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0"><channel>
<title>{esc(t['rss_title'])}</title>
<link>{abs_url(path if HAS_WRITING else PATHS['home'][lang])}</link>
<description>{esc(t['writing_intro'])}</description>
<language>{lang}</language>
{items}
</channel></rss>
"""
    write(path + "feed.xml", feed)


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT)
    for lang in T:
        for f in sorted((ROOT / "content" / lang).glob("*.md")):
            build_page(lang, f.name)
        build_writing(lang)  # de feed bestaat altijd, ook als hij nog leeg is

    # 404
    t = T["nl"]
    content = f"""<div class="wrap narrow"><article class="prose">
<h1>404</h1><p>{t['not_found']}</p><p><a href="{url('')}">{t['home_link']}</a></p>
<p lang="en">{T['en']['not_found']} <a href="{url('en/')}">{T['en']['home_link']}</a></p>
</article></div>"""
    (OUT / "404.html").write_text(page("nl", "", "404.html", "404", t["not_found"], content, "en/", noindex=True),
                                  encoding="utf-8")

    # sitemap en robots
    urls = [PATHS[k][l] for k in PATHS if k != "thanks" and k not in HIDDEN | UNLISTED for l in T]
    urls += [a["path"] for l in T for a in ARTICLES[l]]
    sm = "".join(f"<url><loc>{abs_url(u)}</loc></url>" for u in urls)
    (OUT / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>\n',
        encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {abs_url('sitemap.xml')}\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    if CONF.get("domain"):
        (OUT / "CNAME").write_text(CONF["domain"] + "\n", encoding="utf-8")
    print("Klaar:", sum(1 for _ in OUT.rglob("*.html")), "pagina's")


if __name__ == "__main__":
    build()
