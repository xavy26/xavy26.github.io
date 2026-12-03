# Brand notes

Short guide so edits to the site stay consistent. Tokens live in `assets/style.css` (`:root`).

## Voice

- First person, plain verbs, sentence case. Say what I build and where, not how great it is.
- Facts only: dates, stacks and roles from `data/profile.json`. No superlatives, no invented numbers.
- AI work is always stated as *learning* or *in progress* until a project has measured results.
- Buttons name what happens: "Ver proyectos", "See projects". Links keep one name for one thing.
- Spanish is the source language; English is a faithful translation, not a rewrite.

## Look

| Token | Value | Use |
|---|---|---|
| ground | `#0c111b` | page |
| raise | `#121a29` | featured projects, row hover |
| line | `#243049` | borders, timeline, wires |
| text | `#e7ebf3` | body |
| muted | `#a3aec4` | secondary text (7:1 on ground) |
| accent | `#f2b84b` | one accent: primary button, current job, NATS bus, focus ring |

- Display: system serif stack (Iowan Old Style, Palatino, Charter, Georgia). Body: system sans. Monospace only for code-like labels (diagram nodes, repo names).
- No web fonts, trackers or external requests.
- Motion: one authored moment (the hero diagram, two passes, under 5 seconds), plus hover feedback. Everything stops under `prefers-reduced-motion`.
- Avoid: eyebrow labels above headings, numbered sections, gradient text, identical icon cards, arrow glyphs on links.
