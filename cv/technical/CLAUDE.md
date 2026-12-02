# technical/ – layout and macros

These files define the look of the CV. Changes here affect **every page**; modify only when explicitly asked, and rebuild and visually check all pages afterwards. Global rules: ../CLAUDE.md.

## Files

- `commands.tex` – all custom macros, loaded from the preamble of `curriculum.tex` via `\input{technical/commands.tex}`:
  - `\headright{Title}` main section heading (large, `cvblue`, with rule); `\headleft{Title}` sidebar heading (bold, with rule).
  - `\is` inter-entry skip; `\dates{..}` right-aligned grey unbreakable dates; `\smaller{..}` small `◇` description bullet.
  - `\resume{a}{b}` dot-based skill bar (used in the sidebar Skills list).
  - Bold-author machinery (`\addboldnames`, `\hlblx@...`, `\printpublication`, `\printpublicationbase`, `\colorlinks`): writes `curriculum-boldnames.bib` and makes the name given to `\addboldnames{{Mittone, Gianluca}}` bold in every printed reference (max 5 names shown, `\tempmaxup` raises `maxcitenames`). Delicate low-level biblatex code: do not touch unless the bibliography rendering is the task.
- `left_column.tex` – page 1 only: the blue sidebar (name, photo, Profile Summary, Contact details, Personal information, Skills, Online links). The private lines (phone, address, birth year, family status, alternative email) are **not** in this tracked file: they are macros (`\privatecontact`, `\privatepersonal`) defined in the git-ignored `private_data.tex`, loaded by `curriculum.tex` unless the censored build defines `\censored`. Never write private data into `left_column.tex`; keep the commented-out public lines (e.g. Facebook) as they are.
- `layout.tex` – the automatic page flow, loaded from the preamble. Defines `\cvsection`, `\cvsubsection`, `\entry`, `\pub` (see ../CLAUDE.md for how it works): entries are unbreakable boxes placed at an x-offset with a width that depends on the mode (narrow beside the page-1 sidebar: offset `0.33\paperwidth+2em`, width `0.57`; wide afterwards: offset `0.03\paperwidth+2em`, width `0.87`). The mode switch happens when an entry does not fit on page 1. These numbers must stay consistent with the sidebar width (`0.33`) and strip width (`0.03`).
- `left_banner.tex` – pages 2+: an `eso-pic` background (`\AddToShipoutPictureBG`) drawing the slim blue strip (5 mm dark top block + `cvblue!83` below) on every page with number > 1. It no longer breaks pages.
- The page-1 sidebar (`left_column.tex`) is saved in a box in `curriculum.tex` and drawn in the page-1 background.

## Rules

- **Design system** (redesign of 2026-12-02): one typeface family, *Source Sans Pro* (`sourcesanspro`, semibold via `\fontseries{sb}`); a deep navy `cvblue` (`#1F3558`: sidebar, titles, links) plus **one** teal accent `cvaccent` (`#178A94`; `cvaccentlight` `#7BD0D5` on dark backgrounds) and neutrals `cvgray`, `cvrule`, `cvlight`, all defined in `curriculum.tex`. Don't introduce other colours or fonts.
- Entry anatomy macros (`commands.tex`): `\entrytitle{..}` (semibold navy title), `\dates{..}` (accent, right-aligned), `\smaller{..}` (accent square bullet), `\headright`/`\headleft` (tracked capitals; the section heading has a teal bar over a grey rule), sub-headings in `layout.tex` (accent). Every entry title uses `\entrytitle`, never `\textbf{\normalsize ..}`.
- `left_banner.tex` also draws the footer (name and page `n / N`, via `lastpage`) in the bottom margin of every page; it has no effect on the layout.
- Don't change `\is`, spacing constants or the column widths/offsets (`0.57`, `0.87`, `0.33`, `0.03`) casually; they appear both in `layout.tex` and in the sidebar/strip files. The sidebar keeps its fixed `293mm` height.
- `\headright`/`\headleft` are the rendering macros for headings; in curriculum.tex headings are produced only through `\cvsection`/`\cvsubsection` (which call `\headright`/the sub-heading style inside the next entry's box). Entries must not define their own headings.
- New macros go in `commands.tex` with a one-line `%` comment above, matching the existing style (tab indentation).
- Sidebar text edits (Profile Summary, Skills) are content edits in disguise: keep claims consistent with `../content/statements/personal_statement.tex` and don't invent skills or proficiency levels (`\resume{x}{y}` values come from the user).
- The photo `profile.jpg` appears in the sidebar of the private builds only (`\ifdefined\censored` in `left_column.tex`); the censored PDFs omit it.
