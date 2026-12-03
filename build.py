#!/usr/bin/env python3
"""Generate the static portfolio pages from data/profile.json. Standard library only.

    python3 build.py            write index.html (Spanish) and en/index.html (English)
    python3 build.py --check    exit 1 if the committed pages are out of date
"""

from __future__ import annotations

import argparse
import json
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).parent
LANGS = ("es", "en")

UI = {
    "es": {
        "skip": "Saltar al contenido",
        "education": "Formación e idiomas",
        "training": "Cursos y certificados",
        "languages": "Idiomas",
        "nav": "Navegación principal",
        "about": "Sobre mí",
        "experience": "Experiencia",
        "projects": "Proyectos",
        "stack": "Tecnologías",
        "focus": "Enfoque actual",
        "focus_intro": "Estoy construyendo una segunda especialidad en ingeniería de IA mientras sigo trabajando como ingeniero backend. Este es el estado real:",
        "contact": "Contacto",
        "present": "actualidad",
        "work": "Trabajo en producto",
        "open": "Proyectos propios y código abierto",
        "other": "Otros proyectos",
        "open_link": "Ver en GitHub",
        "visit": "Ver sitio",
        "footer_private": "La mayor parte de mi trabajo profesional está en repositorios privados de la empresa, por eso aquí solo muestro lo público o una descripción de alto nivel.",
        "more": "Todo mi código público está en",
        "updated": "Actualizado",
        "other_lang": "English",
        "other_lang_label": "Read this page in English",
        "print": "Imprimir / PDF",
        "months": ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"],
    },
    "en": {
        "skip": "Skip to content",
        "education": "Education and languages",
        "training": "Courses and certificates",
        "languages": "Languages",
        "nav": "Main navigation",
        "about": "About",
        "experience": "Experience",
        "projects": "Projects",
        "stack": "Technology",
        "focus": "Current focus",
        "focus_intro": "I am building a second specialization in AI engineering while continuing to work as a backend engineer. This is where it really stands:",
        "contact": "Contact",
        "present": "present",
        "work": "Product work",
        "open": "Own projects and open source",
        "other": "Other projects",
        "open_link": "View on GitHub",
        "visit": "Visit site",
        "footer_private": "Most of my professional work lives in private company repositories, so this page shows only what is public, or a high-level description.",
        "more": "All my public code is on",
        "updated": "Updated",
        "other_lang": "Español",
        "other_lang_label": "Leer esta página en español",
        "print": "Print / PDF",
        "months": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    },
}
META = {
    "es": "Portafolio de Luis Paredes Cuenca, ingeniero de software en Loja, Ecuador: experiencia, proyectos y tecnologías. Backend con NestJS y NATS, apps Flutter y sistemas agénticos con IA.",
    "en": "Portfolio of Luis Paredes Cuenca, software engineer in Loja, Ecuador: experience, projects and technology. NestJS and NATS backends, Flutter apps and agentic AI systems.",
}


def t(value: object, lang: str) -> str:
    """Pick the language of a {es, en} value; plain strings pass through."""
    return str(value[lang] if isinstance(value, dict) else value)


def e(value: object, lang: str) -> str:
    return escape(t(value, lang), quote=True)


def month(value: str, lang: str) -> str:
    year, mm = value.split("-")
    return f"{UI[lang]['months'][int(mm) - 1]} {year}"


def page_path(lang: str) -> str:
    return "index.html" if lang == "es" else "en/index.html"


def render_experience(data: dict, lang: str) -> str:
    ui = UI[lang]
    out = []
    for job in data["experience"]:
        end = month(job["end"], lang) if job["end"] else ui["present"]
        end_html = f'<time datetime="{job["end"]}">{end}</time>' if job["end"] else end
        highlights = "".join(f"<li>{escape(h)}</li>" for h in job["highlights"][lang])
        tags = "".join(f"<li>{escape(s)}</li>" for s in job["stack"])
        company = escape(job["company"])
        if job.get("url"):
            company = f'<a href="{escape(job["url"])}" rel="noopener">{company}</a>'
        out.append(
            f"""<article class="job">
  <header>
    <h3>{e(job["role"], lang)} · {company}</h3>
    <p class="meta"><time datetime="{job["start"]}">{month(job["start"], lang)}</time> – {end_html}</p>
  </header>
  <p>{e(job["summary"], lang)}</p>
  <ul class="bullets">{highlights}</ul>
  <ul class="tags" aria-label="{ui["stack"]}">{tags}</ul>
</article>"""
        )
    return "\n".join(out)


def render_project(p: dict, lang: str) -> str:
    ui = UI[lang]
    tags = "".join(f"<li>{escape(s)}</li>" for s in p["stack"])
    period = f' <span class="period">{escape(p["period"])}</span>' if p["period"] else ""
    label = ui["visit"] if "github.com" not in p["url"] else ui["open_link"]
    return f"""<article class="card">
  <h4>{escape(p["name"])}{period}</h4>
  <p class="status">{e(p["status"], lang)}</p>
  <p>{e(p["description"], lang)}</p>
  <ul class="tags" aria-label="{ui["stack"]}">{tags}</ul>
  <p class="link"><a href="{escape(p["url"])}" rel="noopener">{label} <span aria-hidden="true">→</span></a></p>
</article>"""


def render_projects(data: dict, lang: str) -> str:
    ui = UI[lang]
    sections = []
    for group in ("work", "open", "other"):
        items = [p for p in data["projects"] if p["group"] == group]
        if items:
            cards = "\n".join(render_project(p, lang) for p in items)
            sections.append(f'<h3>{ui[group]}</h3>\n<div class="grid">\n{cards}\n</div>')
    return "\n".join(sections)


def render_stack(data: dict, lang: str) -> str:
    rows = []
    for group in data["stack"]:
        items = "".join(f"<li>{e(i, lang)}</li>" for i in group["items"])
        rows.append(f'<div><dt>{e(group["category"], lang)}</dt><dd><ul class="tags">{items}</ul></dd></div>')
    return f'<dl class="stack">{"".join(rows)}</dl>'


def render_education(data: dict, lang: str) -> str:
    ui = UI[lang]
    schools = "".join(
        f'<li><strong>{e(s["degree"], lang)}</strong> · <a href="{escape(s["url"])}" rel="noopener">{escape(s["school"])}</a>'
        f' <span class="meta">{month(s["start"], lang)} – {month(s["end"], lang)}</span></li>'
        for s in data["education"]
    )
    training = "".join(
        f'<li>{escape(c["title"])}{" · " + escape(c["issuer"]) if c.get("issuer") else ""} <span class="meta">{c["year"]}</span></li>'
        for c in data["training"]
    )
    langs = "".join(f'<li>{e(l["name"], lang)}: {e(l["level"], lang)}</li>' for l in data["languages"])
    return (
        f'<ul class="plain">{schools}</ul>'
        f'<h3>{ui["training"]}</h3><ul class="plain">{training}</ul>'
        f'<h3>{ui["languages"]}</h3><ul class="plain">{langs}</ul>'
    )


def render_focus(data: dict, lang: str) -> str:
    rows = "".join(
        f"<tr><th scope=\"row\">{e(f['topic'], lang)}</th><td>{e(f['status'], lang)}</td></tr>"
        for f in data["focus"]
    )
    return f'<table class="focus"><tbody>{rows}</tbody></table>'


def json_ld(data: dict, lang: str) -> str:
    person = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": data["name"],
        "jobTitle": t(data["experience"][0]["role"], lang),
        "worksFor": {"@type": "Organization", "name": data["experience"][0]["company"]},
        "address": {"@type": "PostalAddress", "addressLocality": "Loja", "addressCountry": "EC"},
        "alumniOf": {"@type": "CollegeOrUniversity", "name": data["education"][0]["school"]},
        "url": data["site"],
        "sameAs": list(data["links"].values()),
    }
    return json.dumps(person, ensure_ascii=False).replace("</", "<\\/")


def render(data: dict, lang: str) -> str:
    ui = UI[lang]
    other = "en" if lang == "es" else "es"
    prefix = "" if lang == "es" else "../"
    other_href = "en/" if lang == "es" else "../"
    canonical = data["site"] + ("" if lang == "es" else "en/")
    about = "".join(f"<p>{escape(p)}</p>" for p in data["about"][lang])
    title = f'{data["name"]} · {"Ingeniero de software" if lang == "es" else "Software engineer"}'
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(META[lang])}">
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="es" href="{data["site"]}">
<link rel="alternate" hreflang="en" href="{data["site"]}en/">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(META[lang])}">
<meta property="og:type" content="profile">
<meta property="og:url" content="{canonical}">
<meta name="color-scheme" content="light dark">
<link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{prefix}assets/style.css">
<script type="application/ld+json">{json_ld(data, lang)}</script>
</head>
<body>
<a class="skip" href="#main">{ui["skip"]}</a>
<header class="top">
  <nav aria-label="{ui["nav"]}">
    <a href="#experience">{ui["experience"]}</a>
    <a href="#projects">{ui["projects"]}</a>
    <a href="#stack">{ui["stack"]}</a>
    <a href="#education">{ui["education"]}</a>
    <a href="#focus">{ui["focus"]}</a>
    <a href="#contact">{ui["contact"]}</a>
    <a class="lang" href="{other_href}" hreflang="{other}" lang="{other}" aria-label="{ui["other_lang_label"]}">{ui["other_lang"]}</a>
  </nav>
</header>
<main id="main">
<section class="hero">
  <p class="where">{escape(data["location"])}</p>
  <h1>{escape(data["name"])}</h1>
  <p class="headline">{e(data["headline"], lang)}</p>
  <p class="actions">
    <a class="button" href="{escape(data["links"]["github"])}" rel="me noopener">GitHub</a>
    <a class="button" href="{escape(data["links"]["linkedin"])}" rel="me noopener">LinkedIn</a>
    <a class="button ghost" href="javascript:window.print()" role="button">{ui["print"]}</a>
  </p>
</section>
<section id="about"><h2>{ui["about"]}</h2>{about}</section>
<section id="experience"><h2>{ui["experience"]}</h2>
{render_experience(data, lang)}
</section>
<section id="projects"><h2>{ui["projects"]}</h2>
{render_projects(data, lang)}
<p class="more">{ui["more"]} <a href="{escape(data["links"]["github"])}" rel="me noopener">github.com/xavy26</a>.</p>
</section>
<section id="stack"><h2>{ui["stack"]}</h2>
{render_stack(data, lang)}
</section>
<section id="education"><h2>{ui["education"]}</h2>
{render_education(data, lang)}
</section>
<section id="focus"><h2>{ui["focus"]}</h2>
<p>{ui["focus_intro"]}</p>
{render_focus(data, lang)}
</section>
<section id="contact"><h2>{ui["contact"]}</h2>
<ul class="contact">
  <li>LinkedIn: <a href="{escape(data["links"]["linkedin"])}" rel="me noopener">luis-paredes-cuenca</a></li>
  <li>GitHub: <a href="{escape(data["links"]["github"])}" rel="me noopener">@xavy26</a></li>
</ul>
</section>
</main>
<footer>
  <p>{ui["footer_private"]}</p>
  <p>{ui["updated"]}: {month(data["updated"], lang)}</p>
</footer>
</body>
</html>
"""


def build() -> dict[str, str]:
    data = json.loads((ROOT / "data" / "profile.json").read_text())
    return {page_path(lang): render(data, lang) for lang in LANGS}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if the pages are stale")
    args = parser.parse_args()
    pages = build()
    stale = []
    for name, html in pages.items():
        path = ROOT / name
        if args.check:
            if not path.exists() or path.read_text() != html:
                stale.append(name)
        else:
            path.parent.mkdir(exist_ok=True)
            path.write_text(html)
            print(f"wrote {name}")
    if stale:
        print(f"out of date: {', '.join(stale)}; run `python3 build.py`", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
