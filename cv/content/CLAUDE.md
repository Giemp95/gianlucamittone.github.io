# content/ – CV entries

Each `.tex` file here is **exactly one CV entry**, inserted from `../curriculum.tex` with `\entry{content/<topic>/<file>.tex}` (which `\input`s the file inside an unbreakable box). Files contain no preamble, no `\begin{document}`, and no section heading (headings live in `curriculum.tex`). Read ../CLAUDE.md for the global rules (build, pagination, ToDos).

## Folders = sections (topic → heading in the CV)

| Folder | Section in CV | Notes |
|---|---|---|
| `statements/` | Personal Statement | single file `personal_statement.tex`, free prose (no `\is`, no entry header) |
| `research_experience/` | Research Experience | positions held (postdoc, scholar, tutor, intern, adjunct) |
| `education/` | Education | BSc/MSc/PhD/high school (`2009_hs` is hidden) |
| `phd_schools/` | PhD Schools | summer schools attended; heading is a sub-heading style (`\large`) |
| `experience_abroad/` | Experience Abroad | visiting positions (one file per stay/supervisor) |
| `software/` | Open-Source Software | |
| `awards/` | Awards and Mentions | |
| `projects/international/`, `projects/national/` | Research Projects Participations → International / National Projects | |
| `events/` | Events Organization | workshops organised / PC or chair roles |
| `conferences/` | Scientific Conferences Participations | |
| `groups/` | Research Groups (section currently commented out) | |
| `review_activity/` | Review activity | single file `review.tex`: one `\small{}` paragraph of venues, alphabetical; old per-venue list kept as comments |
| `teaching/` | Teaching | |
| `service/` | Service and Outreach | departmental roles, outreach activities |
| `miscellaneous/` | Miscellaneous (after Publications) | broad entries: project proposals, ongoing collaborations |

Publications are **not** here: they are in `../bibliography.bib`.

A new topic folder requires a new section in `curriculum.tex` (and a page-fit check); don't create new folders unless asked.

## File naming

`YYYY_shortname.tex`: lowercase, ASCII, underscores (hyphen allowed only inside a short name, as in `2023_dml-icc`).

**Strict rule: `YYYY` is always the year of the *first (or only) date* shown in the entry's `\dates{...}`.** No exceptions: an award shown as `04/2026` is `2026_...` even if its name refers to 2025. Whenever you change a date, check that the filename still matches; if not, rename the file and update its `\entry` line (also commented ones) in `curriculum.tex`. Multi-part entries add a numeric/name suffix (`2024_xffl_1/2/3`, `2022_cambridge_lane/lio`); the suffix has no ordering meaning, order always follows the dates. Names are unique within a folder.

## Entry anatomy (follow it exactly)

```latex
\entrytitle{<Title>} \dates{<MM/YYYY -- MM/YYYY|present>} \\
\href{<URL>}{\color{cvblue}<URL>} \\                      % optional link line
\small{<Institution / venue / programme> - Role: \textit{<Role>}}
\is                                                          % entry terminator
\smaller{<Description bullet.>} \\                           % optional bullets
\smaller{<Description bullet.>}
\is
```

Conventions observed in all existing files:

- **Line 1**: `\entrytitle{...}` title (semibold navy), then `\dates{...}` (right-aligned, accent colour, unbreakable), then `\\`. Dates are `MM/YYYY`; ranges are always written `MM/YYYY -- MM/YYYY` (spaces around `--`); open ranges end in `present`; a single-month event is just `MM/YYYY`. `\dates{}` always sits on the **title line** (never inside the info line).
- **Link line** (optional, when a URL exists): `\href{URL}{\color{cvblue}URL} \\` (some files wrap it in `\small{...}` when it sits on its own line after the title; match siblings). Funded projects append the budget: `(ACRONYM -- \emph{€ 8M})`.
- **Info line(s)** in `\small{...}`: institution/place, then ` - Role: \textit{...}` or `- Supervisor: \textit{Prof. ...}`. For projects the role line is `\small{Participant}` / `Principal Investigator` / `Co-Principal Investigator`.
- **Description bullets** use `\smaller{...}` (renders a `◇` bullet), one per sentence-group, each terminated with ` \\` except the last. Only entries that need a description have them (software, research experience, education, experience abroad, teaching); awards, conferences, events, projects, PhD schools normally have none.
- **Every file ends with `\is`** (inter-entry vertical skip) – required, otherwise entries glue together. Keep the entry self-contained: no trailing text after `\is`, no `\vspace` inside entries.
- Emphasis: `\textbf{\color{cvblue}...}` for key terms in prose (personal statement) and for labels such as `\textbf{\color{cvblue}Final mark}`; `\textit{}` for names/roles/titles; `\emph{}` for software names and money amounts.
- Quotes in titles use plain `"..."`, euro as `€`, thousands with a dot (`3.000`), and non-ASCII characters are written directly (the file is UTF-8). Escape LaTeX specials (`&` → `\&`, `%`, `_`, `#`). Don't use a bare `%` in text.
- **Wording conventions**: roles and labels are capitalised (`Role: \textit{Speaker}`, `Supervisor: \textit{Prof. Name Surname}` – the whole `Prof. Name` inside `\textit`); no trailing full stop on the info line; no space before a comma; country names in normal case (`Spain`); "node-hours"; the conference series is spelled `Euro-Par`; `Intesa Sanpaolo`; thesis titles are `"\textit{...}"`; funding amounts as `(ACRONYM -- \emph{€ XM})`. Money/budget separator is always ` -- `, never ` - `.
- Commented lines inside an entry file (`%...`) are kept as history (see `review.tex`); don't delete them.

## Adding an entry – procedure

1. Pick the folder by topic; copy the structure of the **most similar existing sibling** (same role type) and adapt.
2. Name the file `YYYY_shortname.tex` as above.
3. Insert `\entry{content/<folder>/<file>.tex}` in `../curriculum.tex` in the correct reverse-chronological position inside the right section (and sub-section for projects: international vs. national).
4. If it came from a ToDo comment, replace/remove that comment.
5. Rebuild and check the PDF (see ../CLAUDE.md). Pagination is automatic: never add page breaks.
6. Check hard-coded claims in `statements/personal_statement.tex` / `../technical/left_column.tex` and mention anything that may need an update.

## Editing / removing

- Hiding an entry: comment out its `\entry` line and keep a trailing `%` (the existing convention), don't delete the file.
- Deleting an entry file only with explicit user request.
- When updating an ongoing entry (`present`), change only the requested fields.
- `research_experience/2024_prof_suiss.tex` (hidden) and `teaching/2024_tweb.tex` are intentionally distinct entries; `events/2024_itadata` and `conferences/2024_itadata` are different involvements in the same conference. None of these is a duplicate.
- Fix any typo or convention violation you *notice in the entry you are editing*; for other files, report rather than silently sweep (unless the user asks for a consistency pass).
