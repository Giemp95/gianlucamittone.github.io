# gianlucamittone.github.io – repository rules

This repo is the main endpoint for Gianluca Mittone's CV and (soon) his GitHub Pages site (`https://gianlucamittone.github.io`). It holds two things: the LaTeX source of the CV, and the website that presents it.

## Layout

| Path | Role |
|---|---|
| `cv/` | Self-contained LaTeX CV project (source, bibliography, build outputs). Rules: [cv/CLAUDE.md](cv/CLAUDE.md). Work from inside this folder when building. |
| `README.md` | Short public description of the repo. |
| *(future)* site files at the repo root (`index.html`, `assets/`, ...) | The GitHub Pages site. Not created yet; add a `site/`-specific section to this file when it is. |

Pages serves the repo root, so anything committed here is publicly reachable by URL, e.g. `/cv/curriculum_censored.pdf`, `/cv/curriculum_short_censored.pdf`. Keep the CV project in `cv/` (don't move it to the root): the site must stay decoupled from the LaTeX tree.

## Rules

1. **Public repo = public data.** The repo backs a public GitHub Pages site, so nothing private may be committed (history included). Decided 2026-12-02: personal contact data (phone, home address, birth year, family status, alternative email) lives only in the git-ignored `cv/technical/private_data.tex`; the full CV `cv/curriculum.pdf` and the `reports/` folder (annual reports) are git-ignored too. Only the two censored PDFs (`cv/curriculum_censored.pdf`, `cv/curriculum_short_censored.pdf`) are published; the private `curriculum.pdf` and `curriculum_short.pdf` are git-ignored. Never commit or link `curriculum.pdf`, `private_data.tex` or `reports/`, and check `git status` for them before every commit.
2. **What is versioned.** Sources (`.tex`, `.bib`, `profile.jpg`, `CLAUDE.md`) and the two PDFs the site links to (`cv/curriculum_censored.pdf`, `cv/curriculum_short_censored.pdf`). Build intermediates and `*-boldnames.bib` are ignored (see `.gitignore`). Rebuild all variants with `cv/build.sh` before committing a CV change, so the published PDF matches the sources.
3. **Site content comes from the CV, never the other way.** When building the page, derive text from `cv/content/` and `cv/bibliography.bib`; don't duplicate facts by hand, and don't fabricate any. If a fact is missing, ask.
4. **Commits.** Commit only when asked. One logical change per commit (e.g. "Add 2027 award entry", not mixed with layout changes). Don't commit `.DS_Store`.
5. Language: British English.
