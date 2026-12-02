# CV project – general rules

LaTeX CV of Gianluca Mittone (based on the *LuxSleek-CV 1.1* template, heavily modified). The CV is assembled in [curriculum.tex](curriculum.tex) from many small single-entry `.tex` files. Output: `curriculum.pdf`.

This folder is the `cv/` subfolder of the repo `gianlucamittone.github.io`; its PDFs will be linked from the GitHub Pages site. Repo-level rules: [../CLAUDE.md](../CLAUDE.md). All paths and commands below are relative to this `cv/` folder.

Folder-specific rules: [content/CLAUDE.md](content/CLAUDE.md) (entries) and [technical/CLAUDE.md](technical/CLAUDE.md) (layout/macros). Read the relevant one before editing there.

## Layout of the project

| Path | Role |
|---|---|
| `curriculum.tex` | Main file: preamble, page structure, section headings, and the ordered list of `\entry{...}` / `\pub{...}` calls. Source of truth for what appears in the CV. |
| `content/<topic>/YYYY_name.tex` | One CV entry per file (see content/CLAUDE.md). |
| `technical/` | Style macros (`commands.tex`), automatic page-flow macros (`layout.tex`), page-1 sidebar (`left_column.tex`), left strip for pages 2+ (`left_banner.tex`). |
| `bibliography.bib` | BibTeX/biblatex database for the Publications section. Entries are printed with `\printpublication{key}`. |
| `profile.jpg` | Photo: shown in the sidebar of the **private** builds only; omitted from the censored PDFs (and used by the website). |
| `build.sh` | Builds the four variants (below). |
| `technical/private_data.tex` | **Git-ignored, never commit.** Phone, address, birth year, family status (macros `\privatecontact`, `\privatepersonal` used by `left_column.tex`). Missing on a fresh clone: the build then simply omits these lines. |
| `curriculum_censored.pdf`, `curriculum_short_censored.pdf` | The published CVs (full and short), built without `private_data.tex`. Versioned. |
| `curriculum.pdf`, `curriculum_short.pdf` | Private builds with contact data. **Git-ignored**, never publish. |

Generated files, never edit by hand and never treat as source: `curriculum.pdf`, `.aux`, `.bbl`, `.bcf`, `.log`, `.out`, `.run.xml`, `.synctex.gz`, `.blg`, `.fdb_latexmk`, `.fls`, and **`curriculum-boldnames.bib`** (auto-written by `\addboldnames` in the preamble). `.DS_Store` files are noise.

## Build

Engine is **pdflatex** + **biber** (biblatex, `backend=biber`). Build from the project root (this `cv/` folder, not the repo root):

```
latexmk -pdf -interaction=nonstopmode curriculum.tex
```

Build **all four variants** with `./build.sh` (full/short × private/censored):

| Output | Flags (`-pretex`) | Versioned |
|---|---|---|
| `curriculum.pdf` | none | no (private) |
| `curriculum_short.pdf` | `\def\shortcv{}` | no (private) |
| `curriculum_censored.pdf` | `\def\censored{}` | yes |
| `curriculum_short_censored.pdf` | `\def\censored{}\def\shortcv{}` | yes |

The short CV (3–4 pages, for RTD-A/B and EU postdoc applications) is the same source with the full-only parts wrapped in `\ifdefined\shortcv\else ... \fi` in `curriculum.tex`. A heading must be wrapped together with its entries, otherwise it would glue to the next visible entry. Rebuild all variants after every source change, and check that `curriculum_censored.pdf` contains no phone number, street address, birth year or private email. Paths are relative to the project root, so always compile from the root. After any change, rebuild and check the log for errors, missing bib keys, and `Overfull \hbox` warnings (there should be none), and look at the PDF pages. Only report a change as working once it compiled. Page count is whatever the content needs (full 8 pages, short 4 pages on 2026-12-02); don't try to hit a page count by shrinking spacing unless asked.

**Bibliography gotcha:** never write `\'{\i}` / `{\'{\i}}` in `bibliography.bib` – biber turns it into a combining accent (U+0301) that pdflatex's `inputenc` rejects. Use `\'i` or the literal `í`.

## Page layout: automatic flow (never insert manual page breaks)

Pagination is fully automatic (implemented in [technical/layout.tex](technical/layout.tex)); **content can no longer overflow, and you must never add `\newpage`, `\clearpage`, minipages per page, or page-specific `\vspace` hacks** to curriculum.tex.

- Every entry (`\entry{content/...}`) and publication (`\pub{key}`) is typeset in an unbreakable box and the boxes are stacked by TeX's normal page builder, so pages fill and break by themselves and an entry never splits across pages.
- Page 1 has the blue sidebar (`left_column.tex`, drawn in the page background), so its text column is narrow (0.57 of the page width). The first entry that no longer fits in the space left on page 1 switches the layout, permanently, to the wide column (0.87) used by all following pages. Pages 2+ get the blue left strip from `left_banner.tex` (drawn in the page background).
- **Always visually check that pages 2+ use the wide column** (text starts right next to the blue strip and spans almost the whole page; only page 1 may be narrow). A bug once left the whole CV in the narrow column without any warning; it was a missing `\relax` after a `\advance` in `layout.tex`'s fit test. If you edit `layout.tex`, keep those `\relax` and re-check.
- Headings (`\cvsection`, `\cvsubsection`) are queued and glued to the next entry, so a heading is never left alone at the bottom of a page.
- Page margins: left/right 0 mm (placement is done by the boxes), top 6 mm, bottom 8 mm; changing them is a layout decision for the user.
- `\let\clearpage\relax` before `\end{document}` avoids blank trailing pages (empty `\clearpage` at `\enddocument` produces them); keep it.
- Only entry boxes and the two heading macros may appear in the body of curriculum.tex between `\begin{document}` and the end. Raw text/`\vspace`/`\textbf` in the body would bypass the box mechanism (it would flow in the zero-margin galley, touching the page edge).

## Structure of `curriculum.tex`

- **Section order** (full CV): Personal Statement (with highlights: publications, citations, H-index, awards, funding), Research Experience, Education (+ PhD Schools), Selected Publications (6 `\pub`), Awards, Research Projects (subsections *Principal and Co-Principal Investigator* / *Participant and Collaborator*, grouped by role), Open-Source Software, Experience Abroad, Teaching and Supervision, Review activity, Events Organization, Scientific Conferences, Service and Outreach, Complete List of Publications, Miscellaneous. Rationale: evidence-based academic-CV guidelines (strongest material first, selective, role-grouped). The role-grouped project subsections replace the earlier international/national split (the `projects/international` and `projects/national` folders remain as storage).
- Sections: `\cvsection{Section Title}` (main heading, blue, with rule). Sub-headings inside a section: `\cvsubsection{Title}` (spacing above is added automatically when it is not directly under a section heading). No `\is` after them.
- Entries within a section are inserted with `\entry{content/<topic>/<file>.tex}` (not `\input`), one per line, indented 4 spaces. Separator comment `%-------------------------------%` precedes every section heading.
- **Order**: sections appear in the order currently in the file; entries inside a section are **reverse-chronological** (newest first), matching the filename year prefix. Ordering key is the **start date (month and year)** of each entry, latest first; ties keep the existing relative order. Filename suffixes (`_1/_2/_3`) never override dates (e.g. `2024_xffl_2` 11/2024, `2024_xffl_3` 10/2024, `2024_xffl_1` 03/2024). Re-check the order whenever you insert or re-date an entry.
- Publications: `\pub{bibkey}` (wraps `\printpublication`), split into *Journal Articles* and *Conference Proceedings*, newest first.
- Spelling convention: British English (`en_GB`).

## ToDos live as comments in `curriculum.tex`

Not-yet-created entries are recorded as comments in `curriculum.tex` and are **ToDos**, not dead code. Recognised forms:

1. Free-text notes right under a section heading, e.g. `% PC FRAME@Europar26`, `% ICTP/SISSA MHPC 2026`, `% È attualmente guest editor della special issue...` (Review activity, Teaching, Events Organization, Awards, and the bottom `%%% Tesisti` list of thesis students). Each is an entry (or a fact) that still has to be turned into a `.tex` file / text.
2. `% CLAIRE-COVID?`-style notes: an uncertain candidate; ask before creating.
3. Commented-out `%\entry{...} %` lines (trailing `%`): entries that **exist as files but are intentionally hidden** from the current CV (e.g. `2024_prof_suiss` – a legitimate, distinct entry from `teaching/2024_tweb` –, tutor entries, `2009_hs`, the `Research Groups` section). These are not ToDos; do not enable them unless asked.

Rules for ToDos:
- Never delete a ToDo comment unless the entry it describes has been created (then replace the comment with the `\entry` line, in the right chronological position).
- Never invent details (dates, roles, URLs, amounts) to complete a ToDo from a one-line note. Ask the user for missing facts, or create the file with only what is known and flag the gaps in your reply.
- When asked to "work on the ToDos", list them first, then process the ones requested.
- Do not add new ToDo comments silently; if you propose one, say so.

## General editing rules

1. **Minimal changes.** Touch only what was requested. Do not reformat, rename, reorder, or "clean up" other entries, and only fix typos/inconsistencies in the entry you are editing; for other files report them (a project-wide consistency pass is done only on request – one was done on 2026-12-02: naming, ordering, dates, wording).
2. **Never fabricate** facts about the person (dates, affiliations, awards, publication counts, grades, URLs). Everything must come from the user or existing files.
3. **Privacy.** Contact data (phone, address, birth year, family status) lives only in the git-ignored `technical/private_data.tex`. Do not copy it into tracked files, commits, the website or external services.
4. **Keep numbers in sync.** `content/statements/personal_statement.tex` and `technical/left_column.tex` contain hard-coded claims (number of publications, H-index, years of experience, current roles, awards) that must be consistent with the rest of the CV. When adding publications, awards, projects, or ending/starting a position, check whether these need updating, and *tell the user* rather than silently changing a metric you cannot verify (the H-index comes from Google Scholar).
5. **Current/ongoing items** use `present` as end date; when an item ends, replace it with the actual end date only if the user says so.
6. This folder lives in the git repo `gianlucamittone.github.io` (see [../CLAUDE.md](../CLAUDE.md) for repo-level rules: privacy of the public repo, what is versioned, commits). Build intermediates are git-ignored; `curriculum_censored.pdf` is versioned and must be rebuilt after any source change; `curriculum.pdf` is git-ignored. Do not delete any file without asking.
7. The same real-world thing can legitimately appear in several sections (e.g. XFFL appears as project ×3, software, PhD thesis; ICTP as teaching; ITADATA as event and conference). Keep these consistent in names/dates, but they are separate files in separate folders.
