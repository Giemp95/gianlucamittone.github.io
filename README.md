# gianlucamittone.github.io

Personal homepage and CV of Gianluca Mittone, postdoctoral researcher in computer science (HPC and AI, Federated Learning) at the University of Turin.

## Status

| Part | State |
|---|---|
| LaTeX CV (`cv/`) | Done and checked against the PhD and postdoc annual reports. 8 pages, automatic layout. |
| Published CVs | `cv/curriculum_censored.pdf` (full) and `cv/curriculum_short_censored.pdf` (3–4 pages, for RTD-A/B and EU postdoc applications). Neither contains private contact data or a photo. |
| Website | Built (generator in `site/`), deployed by GitHub Actions to https://gianlucamittone.github.io. |

## Repository layout

| Path | Content |
|---|---|
| `cv/` | Self-contained LaTeX CV project. Rules for contributors and for Claude Code: [cv/CLAUDE.md](cv/CLAUDE.md). |
| `cv/curriculum.tex` | Main file: preamble, section headings and the ordered list of entries. |
| `cv/content/<topic>/YYYY_name.tex` | One CV entry per file (positions, education, projects, teaching, awards, events, service, ...). |
| `cv/bibliography.bib` | Publications (BibTeX/biblatex). |
| `cv/technical/` | Style macros, automatic page layout, sidebar. |
| `cv/curriculum_censored.pdf`, `cv/curriculum_short_censored.pdf` | The only PDFs versioned in the repo and linked from the site. |
| `cv/build.sh` | Builds the four CV variants. |
| `site/` | Website generator (`build.py`) and static assets (CSS, fonts, photo). |
| `.github/workflows/deploy.yml` | Builds and deploys the website. |
| `cv/profile.jpg` | Photo for the website; shown in the sidebar of the private PDFs only, never in the censored ones. |
| `CLAUDE.md` | Repository rules (privacy, what is versioned, commits). |

## How the CV works

- The CV is assembled from many small single-entry `.tex` files, so adding or changing an activity means editing one file and one `\entry{...}` line in `curriculum.tex`.
- Entries inside each section are listed newest first by start date. File names start with the year of the first date shown in the entry.
- Pagination is automatic: entries are unbreakable boxes, page 1 is narrow beside the blue sidebar and the following pages use the wide column. Never add manual page breaks.
- Entries commented out as `%\entry{...} %` exist as files but are deliberately hidden (for example tutorships, PhD courses and seminars, research groups, and the Program Committee roles that moved to the Review activity entry).
- Reviewing and Program Committee membership are kept in a single Review activity entry. Organised events have one entry each in Events Organization.

## Building

Requirements: `pdflatex`, `biber` and `latexmk` (TeX Live). Always build from inside `cv/`.

Build all variants (full and short, private and censored):

```
cd cv
./build.sh
```

The censored builds are the ones to publish and work on a fresh clone. The private builds (`curriculum.pdf`, `curriculum_short.pdf`) need the private file described below. Flags: `\def\censored{}` omits private contact data, `\def\shortcv{}` selects the short CV.

After a change, rebuild and check the log (no errors, no missing citations, no `Overfull \hbox`) and look at every page. Rebuild before committing, so the published PDF matches the sources.

## Privacy

The repository backs a public website, so nothing private is committed, history included.

- **Private contact data** (phone numbers, home address, birth year, family status, alternative email) lives only in `cv/technical/private_data.tex`, which is **git-ignored**. If the file is missing, the build simply leaves those lines out.
- **`cv/curriculum.pdf`** (full CV with contact data) and **`reports/`** (annual reports) are **git-ignored**. Never publish or link them.
- **Only the two censored PDFs are published** (`cv/curriculum_censored.pdf`, `cv/curriculum_short_censored.pdf`). Before every commit, check `git status` and run a quick search of the censored PDF for private values.
- The photo `cv/profile.jpg` is versioned for the website and the private PDFs (the censored PDFs omit it), so it becomes public with the site.
- If the old history was ever exposed, note that GitHub may keep unreachable commits fetchable by hash for a while. Deleting and recreating the repository is the only complete fix.

## Caveats

- Some figures are hard-coded in `cv/content/statements/personal_statement.tex` (publication count, H-index). The H-index comes from Google Scholar and must be updated by hand when it changes.
- The `\censored` flag only omits the private lines of the sidebar. If new private data is added elsewhere, move it into `private_data.tex` as well.
- `curriculum.tex` ends with a flush (`\par\penalty-10000`) that stops the final entry being lost when it falls alone on a new page. Keep it.
- Never write `\'{\i}` in `bibliography.bib`; use `\'i` or the literal `í`.
- Spelling is British English.

## Website

The site is **generated from the CV sources** by `site/build.py` (Python standard library only) and deployed by `.github/workflows/deploy.yml` on every push to `main` (Settings > Pages > Source: GitHub Actions).

- Pages: home (hero, about, experience, education, selected publications, awards, software), complete publications, and projects & activities.
- Text, order and selection come from `cv/curriculum.tex`, `cv/content/` and `cv/bibliography.bib`: edit the CV, not the site. Unknown LaTeX macros or missing files make the build fail on purpose.
- Only the two censored PDFs are published. Rebuild and commit them (`cv/build.sh`) together with any CV change, because CI does not compile LaTeX.
- Preview locally with `python3 site/build.py` and open `_site/index.html`.
- Design: same navy/teal identity and Source Sans typeface as the PDF, responsive, automatic dark mode, self-hosted fonts (no third-party requests or analytics).
- The workflow fails if private values appear in the generated site.
