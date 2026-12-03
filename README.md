# Portafolio · Portfolio — Luis Paredes Cuenca

Static personal site (Spanish at `/`, English at `/en/`) listing work experience and projects. It is generated from a single data file, so adding a job or a project is a JSON edit, not an HTML edit.

- Live site (once Pages is enabled): <https://xavy26.github.io/>
- No framework, no trackers, no external fonts. The generator uses only the Python standard library.

## Edit the content

All content lives in [`data/profile.json`](data/profile.json). Every user-visible string is `{ "es": "...", "en": "..." }`, and tests fail if either language is missing.

| To add… | Edit |
|---|---|
| A job | a new object in `experience` (`start`/`end` as `YYYY-MM`, `end: null` for current). Keep the list newest first. |
| A project | a new object in `projects` with `group` = `work`, `open` or `other` |
| A technology | the matching category in `stack` |

```bash
python3 build.py                        # regenerate index.html and en/index.html
python3 -m unittest discover -s tests   # content and link checks
python3 -m http.server -d . 8000        # preview at http://localhost:8000
```

CI runs `python3 build.py --check`, so a change to the data without regenerating the pages fails the build.

## What is listed, and what is not

This is a public page about real work, so the rules are strict:

- Only claims that can be verified: employment backed by public commit history, and public repositories.
- Private company repositories and client product names are not listed. A private product may appear only as a high-level description or a public case study.
- AI skills are described as what they are: learning, or in progress, until a project has measured results.
- No secrets, internal hosts or credentials, ever. Tests scan the data for common key patterns.

## Deploy

The repository is named `xavy26.github.io`, so GitHub Pages can serve it as the user site: **Settings → Pages → Deploy from branch → `main` / root**. `.nojekyll` is included so files are served as they are.

## License

MIT. The content (text and project descriptions) is mine; the generator and styles can be reused.
