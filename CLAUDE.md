# gianlucamittone.github.io – repository rules

This repo is the main endpoint for Gianluca Mittone's CV and (soon) his GitHub Pages site (`https://gianlucamittone.github.io`). It holds two things: the LaTeX source of the CV, and the website that presents it.

## Layout

| Path | Role |
|---|---|
| `cv/` | Self-contained LaTeX CV project (source, bibliography, build outputs). Rules: [cv/CLAUDE.md](cv/CLAUDE.md). Work from inside this folder when building. |
| `README.md` | Short public description of the repo. |
| `site/` | Website generator: `build.py` (stdlib Python), `static/` (CSS, self-hosted Source Sans 3 fonts, web-sized photo, robots.txt). See *Website* below. |
| `.github/workflows/deploy.yml` | GitHub Actions: runs `site/build.py` and deploys to GitHub Pages (Pages source = GitHub Actions) on every push to `main`. |

Pages is deployed from a **generated artifact** (`_site/`, git-ignored), not from the repo root: only what `site/build.py` writes is public (HTML, assets, the two censored PDFs under the names `Gianluca_Mittone_CV.pdf` and `Gianluca_Mittone_CV_short.pdf`). Committed files are not reachable by URL, but the repo may become public, so rule 1 still applies in full. Keep the CV project in `cv/` (don't move it): the site stays decoupled from the LaTeX tree.

## Rules

1. **Public repo = public data.** The repo backs a public GitHub Pages site, so nothing private may be committed (history included). Decided 2026-12-02: personal contact data (phone, home address, birth year, family status, alternative email) lives only in the git-ignored `cv/technical/private_data.tex`; the full CV `cv/curriculum.pdf` and the `reports/` folder (annual reports) are git-ignored too. Only the two censored PDFs (`cv/curriculum_censored.pdf`, `cv/curriculum_short_censored.pdf`) are published; the private `curriculum.pdf` and `curriculum_short.pdf` are git-ignored. Never commit or link `curriculum.pdf`, `private_data.tex` or `reports/`, and check `git status` for them before every commit.
2. **What is versioned.** Sources (`.tex`, `.bib`, `profile.jpg`, `CLAUDE.md`) and the two PDFs the site links to (`cv/curriculum_censored.pdf`, `cv/curriculum_short_censored.pdf`). Build intermediates and `*-boldnames.bib` are ignored (see `.gitignore`). Rebuild all variants with `cv/build.sh` before committing a CV change, so the published PDF matches the sources.
3. **Site content comes from the CV, never the other way.** When building the page, derive text from `cv/content/` and `cv/bibliography.bib`; don't duplicate facts by hand, and don't fabricate any. If a fact is missing, ask.
4. **Commits.** Commit only when asked. One logical change per commit (e.g. "Add 2027 award entry", not mixed with layout changes). Don't commit `.DS_Store`.
5. Language: British English.

## Website

- **Generated, never hand-written.** `site/build.py` derives everything from the CV: entry order and selection from `cv/curriculum.tex` (full variant, `\ifdefined\shortcv` handled), entries from `cv/content/**`, publications from `cv/bibliography.bib`, name/role/summary/public links from `cv/technical/left_column.tex`, the Scholar link from the statement. Don't duplicate facts in the HTML/CSS (rule 3). If the generator hits an unknown LaTeX macro or a missing file it **fails on purpose**: extend `build.py` (the `tex()` macro table) instead of working around it.
- **Pages:** `index.html` (hero, About, Experience, Education, Selected Publications, Awards, Software, Contact), `publications.html` (complete list), `activities.html` (projects, abroad, teaching, committees, events, conferences, service), `404.html`, `sitemap.xml`, `robots.txt`.
- **Local preview:** `python3 site/build.py` writes `_site/`; open `_site/index.html`.
- **Privacy:** the site only contains what the censored CV contains (institutional email, ORCID, GitHub, LinkedIn, Scholar) plus the photo `site/static/img/profile.jpg` (web-sized copy of `cv/profile.jpg`). The workflow greps the generated files for private values and fails if it finds any. Never link `curriculum.pdf`/`curriculum_short.pdf`.
- **PDFs are not compiled in CI:** the committed `cv/curriculum_censored.pdf` and `cv/curriculum_short_censored.pdf` are published as they are, so rebuild them (`cv/build.sh`) and commit them together with any CV change, otherwise the site serves stale PDFs.
- **Design:** same system as the PDF CV (navy `#1f3558`, one teal accent `#178a94`, Source Sans 3, tracked-capital headings with a teal bar), plus automatic dark mode. Fonts are self-hosted (no third-party requests, no cookies, no analytics).
