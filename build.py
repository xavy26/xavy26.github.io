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
        "nav": "Navegación principal",
        "h1": "Construyo backends en NestJS y NATS, y las apps Flutter que los usan.",
        "lead": "Soy Luis Paredes Cuenca, ingeniero de software en Loja, Ecuador. Desde agosto de 2023 trabajo en DIGO SAS, en Piatti, una plataforma para restaurantes.",
        "see_projects": "Ver proyectos",
        "diagram": "Diagrama simplificado de la arquitectura de Piatti: las apps llaman a un gateway, el gateway habla por NATS con los servicios de autenticación, tenants, órdenes, facturación, reportes e inventario.",
        "about": "Sobre mí",
        "experience": "Experiencia",
        "projects": "Proyectos",
        "more_projects": "Más proyectos",
        "stack": "Tecnologías",
        "education": "Formación e idiomas",
        "training": "Cursos y certificados",
        "languages": "Idiomas",
        "focus": "Enfoque actual",
        "focus_intro": "Estoy construyendo una segunda especialidad en ingeniería de IA mientras sigo trabajando como ingeniero backend. Este es el estado real:",
        "contact": "Contacto",
        "contact_text": "Para propuestas o preguntas, escríbeme por LinkedIn.",
        "present": "actualidad",
        "open_link": "Ver en GitHub",
        "visit": "Ver sitio",
        "footer_private": "La mayor parte de mi trabajo profesional está en repositorios privados de la empresa, por eso aquí solo muestro lo público o una descripción de alto nivel.",
        "more": "Todo mi código público está en",
        "updated": "Actualizado",
        "other_lang": "English",
        "other_lang_label": "Read this page in English",
        "months": ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"],
    },
    "en": {
        "skip": "Skip to content",
        "nav": "Main navigation",
        "h1": "I build NestJS and NATS backends, and the Flutter apps that use them.",
        "lead": "I'm Luis Paredes Cuenca, a software engineer in Loja, Ecuador. Since August 2023 I work at DIGO SAS on Piatti, a restaurant management platform.",
        "see_projects": "See projects",
        "diagram": "Simplified diagram of the Piatti architecture: the apps call a gateway, and the gateway talks over NATS to the auth, tenant, orders, billing, reports and inventory services.",
        "about": "About",
        "experience": "Experience",
        "projects": "Projects",
        "more_projects": "More projects",
        "stack": "Technology",
        "education": "Education and languages",
        "training": "Courses and certificates",
        "languages": "Languages",
        "focus": "Current focus",
        "focus_intro": "I am building a second specialization in AI engineering while continuing to work as a backend engineer. This is where it really stands:",
        "contact": "Contact",
        "contact_text": "For proposals or questions, message me on LinkedIn.",
        "present": "present",
        "open_link": "View on GitHub",
        "visit": "Visit site",
        "footer_private": "Most of my professional work lives in private company repositories, so this page shows only what is public, or a high-level description.",
        "more": "All my public code is on",
        "updated": "Updated",
        "other_lang": "Español",
        "other_lang_label": "Leer esta página en español",
        "months": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    },
}
META = {
    "es": "Portafolio de Luis Paredes Cuenca, ingeniero de software en Loja, Ecuador: experiencia, proyectos y tecnologías. Backend con NestJS y NATS, apps Flutter y sistemas agénticos con IA.",
    "en": "Portfolio of Luis Paredes Cuenca, software engineer in Loja, Ecuador: experience, projects and technology. NestJS and NATS backends, Flutter apps and agentic AI systems.",
}

# Simplified Piatti architecture, as described in the public case study.
SERVICES = ["auth", "tenant", "orders", "billing", "reports", "inventory"]
FIRST_Y, STEP_Y, BOX_H = 50, 62, 44


def t(value: object, lang: str) -> str:
    """Pick the language of a {es, en} value; plain strings pass through."""
    return str(value[lang] if isinstance(value, dict) else value)


def e(value: object, lang: str) -> str:
    return escape(t(value, lang), quote=True)


def month(value: str, lang: str) -> str:
    if "-" not in value:  # year only
        return value
    year, mm = value.split("-")
    return f"{UI[lang]['months'][int(mm) - 1]} {year}"


def page_path(lang: str) -> str:
    return "index.html" if lang == "es" else "en/index.html"


def inline_list(items: list[str], css: str = "inline", label: str = "") -> str:
    aria = f' aria-label="{escape(label)}"' if label else ""
    return f'<ul class="{css}"{aria}>' + "".join(f"<li>{escape(i)}</li>" for i in items) + "</ul>"


def flow_diagram(lang: str) -> str:
    """The hero visual: apps -> gateway -> NATS -> services, with a short packet animation."""
    centers = [FIRST_Y + i * STEP_Y + BOX_H // 2 for i in range(len(SERVICES))]
    boxes, links = [], []
    for name, cy in zip(SERVICES, centers):
        boxes.append(
            f'<rect class="node" x="372" y="{cy - BOX_H // 2}" width="128" height="{BOX_H}" rx="8"/>'
            f'<text class="mono" x="436" y="{cy + 4}" text-anchor="middle">{name}</text>'
        )
        links.append(f'<path class="wire" d="M302 {cy} H372"/>')
    orders, billing, tenant = centers[2], centers[3], centers[1]
    packets = [
        (f"M106 220 H296 V{orders} H372", "0s"),
        (f"M106 220 H296 V{billing} H372", "0.5s"),
        (f"M372 {tenant} H296 V220 H106", "1.0s"),
    ]
    dots = "".join(
        f'<circle class="packet" r="4.5" cx="0" cy="0" opacity="0">'
        f'<animateMotion dur="1.6s" begin="{begin}" repeatCount="2" fill="freeze" path="{path}"/>'
        f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.1;0.9;1" dur="1.6s" begin="{begin}" repeatCount="2" fill="freeze"/>'
        f"</circle>"
        for path, begin in packets
    )
    return f"""<svg class="flow" viewBox="0 0 520 440" role="img" aria-label="{escape(UI[lang]["diagram"])}" xmlns="http://www.w3.org/2000/svg">
  <path class="wire" d="M106 220 H152"/>
  <path class="wire" d="M236 220 H290"/>
  {"".join(links)}
  <rect class="node" x="10" y="170" width="96" height="100" rx="8"/>
  <text class="mono" x="58" y="214" text-anchor="middle">flutter</text>
  <text class="mono" x="58" y="234" text-anchor="middle">web</text>
  <rect class="node strong" x="152" y="190" width="84" height="60" rx="8"/>
  <text class="mono" x="194" y="225" text-anchor="middle">gateway</text>
  <rect class="bus" x="290" y="40" width="12" height="360" rx="6"/>
  <text class="mono bus-label" x="296" y="26" text-anchor="middle">NATS</text>
  {"".join(boxes)}
  {dots}
</svg>"""


def render_experience(data: dict, lang: str) -> str:
    ui = UI[lang]
    out = []
    for job in data["experience"]:
        end = month(job["end"], lang) if job["end"] else ui["present"]
        company = escape(job["company"])
        if job.get("url"):
            company = f'<a href="{escape(job["url"])}" rel="noopener">{company}</a>'
        current = " current" if not job["end"] else ""
        highlights = "".join(f"<li>{escape(h)}</li>" for h in job["highlights"][lang])
        out.append(
            f"""<article class="job{current}">
  <p class="when"><time datetime="{job["start"]}">{month(job["start"], lang)}</time> – {f'<time datetime="{job["end"]}">{end}</time>' if job["end"] else end}</p>
  <div class="job-body">
    <h3>{e(job["role"], lang)}, {company}</h3>
    <p>{e(job["summary"], lang)}</p>
    <ul class="bullets">{highlights}</ul>
    {inline_list(job["stack"], "inline", ui["stack"])}
  </div>
</article>"""
        )
    return "\n".join(out)


def project_link(p: dict, lang: str) -> str:
    ui = UI[lang]
    label = ui["open_link"] if "github.com" in p["url"] else ui["visit"]
    return f'<a class="more-link" href="{escape(p["url"])}" rel="noopener">{label}</a>'


def render_feature(p: dict, lang: str) -> str:
    period = f'<span class="period">{escape(p["period"])}</span>' if p["period"] else ""
    return f"""<article class="feature">
  <h3>{escape(p["name"])} {period}</h3>
  <p class="status">{e(p["status"], lang)}</p>
  <p>{e(p["description"], lang)}</p>
  {inline_list(p["stack"], "inline", UI[lang]["stack"])}
  <p class="foot">{project_link(p, lang)}</p>
</article>"""


def render_row(p: dict, lang: str) -> str:
    period = f'<span class="period">{escape(p["period"])}</span>' if p["period"] else ""
    return f"""<article class="row">
  <h4><span class="name">{escape(p["name"])}</span> {period}</h4>
  <div>
    <p class="status">{e(p["status"], lang)}</p>
    <p>{e(p["description"], lang)}</p>
    {inline_list(p["stack"], "inline", UI[lang]["stack"])}
  </div>
  <p class="foot">{project_link(p, lang)}</p>
</article>"""


def render_projects(data: dict, lang: str) -> str:
    featured = [p for p in data["projects"] if p.get("featured")]
    rest = [p for p in data["projects"] if not p.get("featured")]
    top = "\n".join(render_feature(p, lang) for p in featured)
    rows = "\n".join(render_row(p, lang) for p in rest)
    return (
        f'<div class="features">\n{top}\n</div>\n'
        f'<h3 class="sub">{UI[lang]["more_projects"]}</h3>\n<div class="rows">\n{rows}\n</div>'
    )


def render_stack(data: dict, lang: str) -> str:
    rows = []
    for group in data["stack"]:
        items = inline_list([t(i, lang) for i in group["items"]])
        rows.append(f'<div class="kv"><dt>{e(group["category"], lang)}</dt><dd>{items}</dd></div>')
    return f'<dl class="stack">{"".join(rows)}</dl>'


def render_focus(data: dict, lang: str) -> str:
    rows = "".join(
        f'<div class="kv"><dt>{e(f["topic"], lang)}</dt><dd>{e(f["status"], lang)}</dd></div>'
        for f in data["focus"]
    )
    return f'<dl class="focus">{rows}</dl>'


def render_education(data: dict, lang: str) -> str:
    ui = UI[lang]
    schools = "".join(
        f'<li><strong>{e(s["degree"], lang)}</strong>, <a href="{escape(s["url"])}" rel="noopener">{escape(s["school"])}</a>'
        f' <span class="meta">{month(s["start"], lang)} – {month(s["end"], lang)}</span></li>'
        for s in data["education"]
    )
    training = "".join(
        f'<li>{escape(c["title"])}{", " + escape(c["issuer"]) if c.get("issuer") else ""} <span class="meta">{c["year"]}</span></li>'
        for c in data["training"]
    )
    langs = "".join(f'<li>{e(l["name"], lang)}: {e(l["level"], lang)}</li>' for l in data["languages"])
    return (
        f'<div class="two"><div><ul class="plain">{schools}</ul>'
        f'<h3 class="sub">{ui["training"]}</h3><ul class="plain">{training}</ul></div>'
        f'<div><h3 class="sub first">{ui["languages"]}</h3><ul class="plain">{langs}</ul></div></div>'
    )


def json_ld(data: dict, lang: str) -> str:
    person = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": data["name"],
        "jobTitle": t(data["experience"][0]["role"], lang),
        "worksFor": {"@type": "Organization", "name": data["experience"][0]["company"]},
        "alumniOf": {"@type": "CollegeOrUniversity", "name": data["education"][0]["school"]},
        "address": {"@type": "PostalAddress", "addressLocality": "Loja", "addressCountry": "EC"},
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
    gh, li = escape(data["links"]["github"]), escape(data["links"]["linkedin"])
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(META[lang])}">
<meta name="theme-color" content="#0c111b">
<meta name="color-scheme" content="dark">
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="es" href="{data["site"]}">
<link rel="alternate" hreflang="en" href="{data["site"]}en/">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(META[lang])}">
<meta property="og:type" content="profile">
<meta property="og:url" content="{canonical}">
<link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{prefix}assets/style.css">
<script type="application/ld+json">{json_ld(data, lang)}</script>
</head>
<body>
<a class="skip" href="#main">{ui["skip"]}</a>
<header class="top">
  <div class="bar">
    <a class="brand" href="#top">{escape(data["name"])}</a>
    <nav aria-label="{ui["nav"]}">
      <a href="#experience">{ui["experience"]}</a>
      <a href="#projects">{ui["projects"]}</a>
      <a href="#stack">{ui["stack"]}</a>
      <a href="#education">{ui["education"]}</a>
      <a href="#focus">{ui["focus"]}</a>
      <a href="#contact">{ui["contact"]}</a>
      <a class="lang" href="{other_href}" hreflang="{other}" lang="{other}" aria-label="{ui["other_lang_label"]}">{ui["other_lang"]}</a>
    </nav>
  </div>
</header>
<main id="main">
<section class="hero" id="top">
  <div class="hero-copy">
    <h1>{escape(ui["h1"])}</h1>
    <p class="lead">{escape(ui["lead"])}</p>
    <p class="actions">
      <a class="button" href="#projects">{ui["see_projects"]}</a>
      <a class="button ghost" href="{gh}" rel="me noopener">GitHub</a>
      <a class="button ghost" href="{li}" rel="me noopener">LinkedIn</a>
    </p>
  </div>
  {flow_diagram(lang)}
</section>
<section id="about"><h2>{ui["about"]}</h2><div class="prose">{about}</div></section>
<section id="experience"><h2>{ui["experience"]}</h2>
<div class="timeline">
{render_experience(data, lang)}
</div>
</section>
<section id="projects"><h2>{ui["projects"]}</h2>
{render_projects(data, lang)}
<p class="note">{ui["more"]} <a href="{gh}" rel="me noopener">github.com/xavy26</a>.</p>
</section>
<section id="stack"><h2>{ui["stack"]}</h2>
{render_stack(data, lang)}
</section>
<section id="education"><h2>{ui["education"]}</h2>
{render_education(data, lang)}
</section>
<section id="focus"><h2>{ui["focus"]}</h2>
<p class="prose">{ui["focus_intro"]}</p>
{render_focus(data, lang)}
</section>
<section id="contact"><h2>{ui["contact"]}</h2>
<p class="prose">{ui["contact_text"]}</p>
<p class="actions">
  <a class="button" href="{li}" rel="me noopener">LinkedIn</a>
  <a class="button ghost" href="{gh}" rel="me noopener">GitHub</a>
</p>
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
