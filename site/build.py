#!/usr/bin/env python3
"""Static website generator for giemp95.github.io.

The site text is derived from the CV sources, never written by hand:
  cv/curriculum.tex       order and selection of the entries (full variant)
  cv/content/**/*.tex     one CV entry per file
  cv/bibliography.bib     publications
  cv/technical/left_column.tex   name, role, profile summary, public links

Only the Python standard library is used.  Usage:

    python3 site/build.py [--out _site]

Anything unexpected in the sources (unparsable file, unknown entry, missing PDF)
stops the build with an error, so a broken CV never produces a half-empty site.
"""
import argparse
import datetime
import html
import json
import re
import shutil
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CV = ROOT / "cv"
STATIC = Path(__file__).resolve().parent / "static"
BASE_URL = "https://giemp95.github.io"
PDF_FULL = ("curriculum_censored.pdf", "Gianluca_Mittone_CV.pdf")
PDF_SHORT = ("curriculum_short_censored.pdf", "Gianluca_Mittone_CV_short.pdf")

UNKNOWN_MACROS = set()


def fail(msg):
    sys.exit("build.py: " + msg)


# --------------------------------------------------------------------------
# Minimal LaTeX helpers (only the subset used by the CV sources)
# --------------------------------------------------------------------------
def read(path):
    return Path(path).read_text(encoding="utf-8")


def strip_comment_lines(text):
    """Drop whole-line comments (the entries never use trailing comments)."""
    return "\n".join(l for l in text.split("\n") if not l.lstrip().startswith("%"))


def group_end(s, i):
    """s[i] == '{': return the index just after the matching '}'."""
    depth, n = 0, len(s)
    j = i
    while j < n:
        c = s[j]
        if c == "\\":
            j += 2
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return j + 1
        j += 1
    fail("unbalanced braces in: " + s[i:i + 60])


def take_group(s, i):
    """Skip spaces; if a '{...}' group follows, return (content, next_index)."""
    n = len(s)
    while i < n and s[i] in " \t\n":
        i += 1
    if i < n and s[i] == "{":
        e = group_end(s, i)
        return s[i + 1:e - 1], e
    return None, i


def skip_spaces(s, i):
    while i < len(s) and s[i] in " \t":
        i += 1
    return i


def clean_url(u):
    return u.replace("\\%", "%").replace("\\_", "_").replace("\\&", "&").strip()


DROP_NOARG = {
    "normalsize", "small", "large", "Large", "tiny", "footnotesize", "raggedright",
    "centering", "bfseries", "mdseries", "itshape", "relax", "noindent", "par",
    "textregistered_", "selectfont", "hfill", "null",
}
DROP_ONE_ARG = {"color", "vspace", "hspace", "mbox_"}
DROP_TWO_ARGS = {"setlength"}


def tex(s):
    """Convert a LaTeX fragment (inline subset) to HTML."""
    out = []
    i, n = 0, len(s)
    while i < n:
        c = s[i]
        if c == "\\":
            nxt = s[i + 1] if i + 1 < n else ""
            if nxt == "\\":  # line break (optional [..] argument is dropped)
                i += 2
                m = re.match(r"\[[^\]]*\]", s[i:])
                if m:
                    i += m.end()
                out.append("<br>")
                continue
            if nxt in "&%_#$":
                out.append(html.escape(nxt))
                i += 2
                continue
            if nxt in ",; !":
                out.append(" ")
                i += 2
                continue
            if nxt in "{}":
                out.append(nxt)
                i += 2
                continue
            m = re.match(r"\\([A-Za-z@]+)", s[i:])
            if not m:
                i += 2
                continue
            name = m.group(1)
            i += m.end()
            if name in ("textbf", "emph", "textit", "textsuperscript"):
                arg, i = take_group(s, i)
                tag = {"textbf": "strong", "emph": "em", "textit": "em", "textsuperscript": "sup"}[name]
                out.append("<%s>%s</%s>" % (tag, tex(arg or ""), tag))
            elif name == "href":
                url, i = take_group(s, i)
                text, i = take_group(s, i)
                out.append('<a href="%s">%s</a>' % (html.escape(clean_url(url or ""), quote=True), tex(text or "")))
            elif name in ("smaller",):
                arg, i = take_group(s, i)
                out.append(tex(arg or ""))
            elif name == "colorbox":
                _, i = take_group(s, i)
                arg, i = take_group(s, i)
                out.append('</p><div class="highlight"><p>%s</p></div><p>' % tex(arg or ""))
            elif name == "parbox":
                _, i = take_group(s, i)
                arg, i = take_group(s, i)
                out.append(tex(arg or ""))
            elif name in DROP_TWO_ARGS:
                _, i = take_group(s, i)
                _, i = take_group(s, i)
            elif name in DROP_ONE_ARG:
                _, i = take_group(s, i)
            elif name == "textregistered":
                out.append("\u00ae")
                i = skip_spaces(s, i)
            elif name == "textbullet":
                out.append("\u2022")
                i = skip_spaces(s, i)
            elif name in DROP_NOARG:
                i = skip_spaces(s, i)
            else:
                UNKNOWN_MACROS.add(name)
                i = skip_spaces(s, i)
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return j + 1
        j += 1
    fail("unbalanced braces in: " + s[i:i + 60])


def take_group(s, i):
    """Skip spaces; if a '{...}' group follows, return (content, next_index)."""
    n = len(s)
    while i < n and s[i] in " \t\n":
        i += 1
    if i < n and s[i] == "{":
        e = group_end(s, i)
        return s[i + 1:e - 1], e
    return None, i


def clean_url(u):
    return u.replace("\\%", "%").replace("\\_", "_").replace("\\&", "&").strip()


DROP_NOARG = {
    "normalsize", "small", "large", "Large", "tiny", "footnotesize", "raggedright",
    "centering", "bfseries", "mdseries", "itshape", "relax", "noindent", "par",
    "textregistered_", "selectfont", "hfill", "null",
}
DROP_ONE_ARG = {"color", "vspace", "hspace", "mbox_"}
DROP_TWO_ARGS = {"setlength"}


def tex(s):
    """Convert a LaTeX fragment (inline subset) to HTML."""
    out = []
    i, n = 0, len(s)
    while i < n:
        c = s[i]
        if c == "\\":
            nxt = s[i + 1] if i + 1 < n else ""
            if nxt == "\\":  # line break (optional [..] argument is dropped)
                i += 2
                m = re.match(r"\[[^\]]*\]", s[i:])
                if m:
                    i += m.end()
                out.append("<br>")
                continue
            if nxt in "&%_#$":
                out.append(html.escape(nxt))
                i += 2
                continue
            if nxt in ",; !":
                out.append(" ")
                i += 2
                continue
            if nxt in "{}":
                out.append(nxt)
                i += 2
                continue
            m = re.match(r"\\([A-Za-z@]+)", s[i:])
            if not m:
                i += 2
                continue
            name = m.group(1)
            i += m.end()
            if name in ("textbf", "emph", "textit", "textsuperscript"):
                arg, i = take_group(s, i)
                tag = {"textbf": "strong", "emph": "em", "textit": "em", "textsuperscript": "sup"}[name]
                out.append("<%s>%s</%s>" % (tag, tex(arg or ""), tag))
            elif name == "href":
                url, i = take_group(s, i)
                text, i = take_group(s, i)
                out.append('<a href="%s">%s</a>' % (html.escape(clean_url(url or ""), quote=True), tex(text or "")))
            elif name in ("smaller",):
                arg, i = take_group(s, i)
                out.append(tex(arg or ""))
            elif name == "colorbox":
                _, i = take_group(s, i)
                arg, i = take_group(s, i)
                out.append('</p><div class="highlight"><p>%s</p></div><p>' % tex(arg or ""))
            elif name == "parbox":
                _, i = take_group(s, i)
                arg, i = take_group(s, i)
                out.append(tex(arg or ""))
            elif name in DROP_TWO_ARGS:
                _, i = take_group(s, i)
                _, i = take_group(s, i)
            elif name in DROP_ONE_ARG:
                _, i = take_group(s, i)
            elif name == "textregistered":
                out.append("\u00ae")
                i = skip_spaces(s, i)
            elif name == "textbullet":
                out.append("\u2022")
                i = skip_spaces(s, i)
            elif name in DROP_NOARG:
                pass
            else:
                UNKNOWN_MACROS.add(name)
            # TeX ignores spaces after a control word
            while i < n and s[i] in " \t":
                i += 1
                if i < n and s[i] not in " \t":
                    out.append(" ")
                    break
            continue
        if c == "{":
            e = group_end(s, i)
            out.append(tex(s[i + 1:e - 1]))
            i = e
            continue
        if c == "}":
            i += 1
            continue
        if c == "~":
            out.append("\u00a0")
            i += 1
            continue
        if s.startswith("---", i):
            out.append("\u2014")
            i += 3
            continue
        if s.startswith("--", i):
            out.append("\u2013")
            i += 2
            continue
        out.append(html.escape(c))
        i += 1
    return "".join(out)


MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def fmt_dates(d):
    d = d.replace("--", "\u2013")
    return re.sub(r"(\d\d)/(\d{4})", lambda m: "%s %s" % (MONTHS[int(m.group(1)) - 1], m.group(2)), d)


def extract_macro(raw, name):
    """Remove the first \\name{...} from raw; return (content or None, rest)."""
    m = re.search(r"\\" + name + r"\s*\{", raw)
    if not m:
        return None, raw
    e = group_end(raw, m.end() - 1)
    return raw[m.end():e - 1], raw[:m.start()] + raw[e:]


# --------------------------------------------------------------------------
# CV entries
# --------------------------------------------------------------------------
class Entry:
    def __init__(self, path):
        self.path = path
        raw = strip_comment_lines(read(CV / path))
        title, raw = extract_macro(raw, "entrytitle")
        dates, raw = extract_macro(raw, "dates")
        self.title = tex(title) if title else None
        self.dates = fmt_dates(dates.strip()) if dates else None
        self.items = []  # (kind, html) with kind in {"meta", "bullet"}
        for block in re.split(r"\\is(?![A-Za-z])", raw):
            for line in re.split(r"\\\\(?:\[[^\]]*\])?", block):
                line = line.strip()
                if not line:
                    continue
                if line.startswith("\\smaller"):
                    self.items.append(("bullet", tex(line)))
                else:
                    h = tex(line).replace("<br>", " ").strip()
                    if h:
                        self.items.append(("meta", h))

    def html(self):
        parts = ['<article class="entry">']
        parts.append('<div class="when">%s</div>' % (self.dates or ""))
        parts.append('<div class="what">')
        if self.title:
            parts.append("<h3>%s</h3>" % self.title)
        ul = False
        for kind, h in self.items:
            if kind == "bullet" and not ul:
                parts.append("<ul>")
                ul = True
            if kind != "bullet" and ul:
                parts.append("</ul>")
                ul = False
            parts.append("<li>%s</li>" % h if kind == "bullet" else '<p class="meta">%s</p>' % h)
        if ul:
            parts.append("</ul>")
        parts.append("</div></article>")
        return "".join(parts)


def review_html(path):
    raw = strip_comment_lines(read(CV / path))
    lines = [l.strip() for l in re.split(r"\\\\(?:\[[^\]]*\])?", raw) if l.strip()]
    return '<div class="review">%s</div>' % "".join("<p>%s</p>" % tex(l).replace("<br>", " ") for l in lines)


def statement_html(path):
    raw = strip_comment_lines(read(CV / path)).strip()
    raw = raw[len("\\small{"):-1] if raw.startswith("\\small{") else raw
    paras = [p.strip() for p in re.split(r"\n\s*\n", raw) if p.strip()]
    out = []
    for p in paras:
        h = tex(p)
        h = h.replace("<p></p>", "")
        if '<div class="highlight">' in h:
            h = re.sub(r"^</p>", "", h)
            h = re.sub(r"<p>$", "", h)
            out.append(h)
        else:
            out.append("<p>%s</p>" % h)
    return "\n".join(out)


# --------------------------------------------------------------------------
# Curriculum structure (full variant)
# --------------------------------------------------------------------------
def parse_curriculum():
    text = read(CV / "curriculum.tex")
    body = text[text.index("\\begin{document}"):text.index("\\end{document}")]
    stack, active_lines = [], []
    for line in body.split("\n"):
        s = line.strip()
        if not s or s.startswith("%"):
            continue
        if s.startswith("\\ifdefined\\shortcv"):
            stack.append(s.endswith("\\else"))
            continue
        if s == "\\else" and stack:
            stack[-1] = True
            continue
        if s == "\\fi" and stack:
            stack.pop()
            continue
        if all(in_else for in_else in stack):  # full variant: keep the \else branch
            active_lines.append(s)
    sections = []
    for s in active_lines:
        m = re.match(r"\\(cvsection|cvsubsection|entry|pub)\{([^}]*)\}", s)
        if not m:
            continue
        kind, arg = m.groups()
        if kind == "cvsection":
            sections.append({"title": arg, "subs": [{"title": None, "items": []}]})
        elif kind == "cvsubsection":
            sections[-1]["subs"].append({"title": arg, "items": []})
        else:
            sections[-1]["subs"][-1]["items"].append((kind, arg))
    name = re.search(r"\\addboldnames\{\{([^,}]+),\s*([^}]+)\}\}", text)
    if not name:
        fail("cannot find \\addboldnames{{Surname, Name}} in curriculum.tex")
    return sections, (name.group(2).strip(), name.group(1).strip())


# --------------------------------------------------------------------------
# Bibliography
# --------------------------------------------------------------------------
ACCENTS = {"'": "\u0301", "`": "\u0300", "^": "\u0302", '"': "\u0308", "~": "\u0303", "=": "\u0304",
           ".": "\u0307", "v": "\u030c", "c": "\u0327", "H": "\u030b", "u": "\u0306", "k": "\u0328"}
SPECIAL = {"\\l": "\u0142", "\\L": "\u0141", "\\o": "\u00f8", "\\O": "\u00d8", "\\ss": "\u00df",
           "\\i": "i", "\\&": "&", "\\%": "%", "\\_": "_", "\\#": "#", "\\$": "$"}


def delatex(s):
    s = re.sub(r"\\i(?![A-Za-z])", "i", s)

    def acc(m):
        return m.group(2) + ACCENTS[m.group(1)]

    s = re.sub(r"\\([\'`^\"~=.])\s*\{?\s*([A-Za-z])\s*\}?", acc, s)
    s = re.sub(r"\\([vcHuk])\s*\{?\s*([A-Za-z])\s*\}?", acc, s)
    for k, v in SPECIAL.items():
        s = s.replace(k, v)
    s = s.replace("{", "").replace("}", "").replace("--", "\u2013").replace("~", " ")
    s = re.sub(r"\s+", " ", s).strip()
    return unicodedata.normalize("NFC", s)


def parse_bib(text):
    entries = {}
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", text):
        etype, key = m.group(1).lower(), m.group(2)
        if etype in ("comment", "string", "preamble"):
            continue
        end = group_end(text, text.index("{", m.start()))
        body = text[m.end():end - 1]
        fields, i = {}, 0
        while True:
            fm = re.compile(r"\s*(\w+)\s*=\s*").search(body, i)
            if not fm:
                break
            j = fm.end()
            if body[j] == "{":
                e = group_end(body, j)
                val, i = body[j + 1:e - 1], e
            elif body[j] == '"':
                e = body.index('"', j + 1)
                val, i = body[j + 1:e], e + 1
            else:
                e = re.compile(r"[,\n}]").search(body, j)
                e = e.start() if e else len(body)
                val, i = body[j:e].strip(), e
            fields[fm.group(1).lower()] = val
        entries[key] = (etype, fields)
    return entries


def fmt_author(name, me):
    if "," in name:
        last, first = [x.strip() for x in name.split(",", 1)]
        name = first + " " + last
    name = delatex(name)
    h = html.escape(name)
    if name == me:
        h = "<strong>%s</strong>" % h
    return name, h


def pub_html(key, bib, me):
    if key not in bib:
        fail("bibliography key not found: " + key)
    etype, f = bib[key]
    authors = [fmt_author(a, me) for a in re.split(r"\s+and\s+", f.get("author", ""))]
    names = [a[1] for a in authors]
    if len(names) > 8:
        head = names[:3]
        mine = [a[1] for a in authors if a[0] == me]
        extra = ["\u2026"] + mine if mine and mine[0] not in head else []
        auth = ", ".join(head + extra + ["et\u00a0al."])
    else:
        auth = ", ".join(names[:-1]) + (" and " if len(names) > 1 else "") + names[-1]
    title = html.escape(delatex(f.get("title", "")))
    venue = f.get("journal") or f.get("booktitle") or ""
    venue = html.escape(delatex(venue))
    detail = ""
    if f.get("volume") and etype == "article":
        detail = " %s" % delatex(f["volume"])
        if f.get("number"):
            detail += "(%s)" % delatex(f["number"])
    if f.get("pages"):
        detail += ", pp. %s" % delatex(f["pages"]) if etype != "article" else ", %s" % delatex(f["pages"])
    doi = clean_url(f["doi"]) if f.get("doi") else None
    url = ("https://doi.org/" + doi) if doi else (clean_url(f["url"]) if f.get("url") else None)
    link = ' <a class="paper" href="%s">%s</a>' % (html.escape(url, quote=True), "DOI" if doi else "Paper") if url else ""
    year = f.get("year", "")
    return ('<article class="entry pub"><div class="when">%s</div><div class="what">'
            '<p class="pub-title">%s</p><p class="meta">%s</p>'
            '<p class="meta venue"><em>%s</em>%s, %s.%s</p></div></article>'
            % (year, title, auth, venue, html.escape(detail), year, link))


# --------------------------------------------------------------------------
# Site data taken from the sidebar and the statement
# --------------------------------------------------------------------------
def sidebar_data():
    s = strip_comment_lines(read(CV / "technical/left_column.tex"))
    m = re.search(r"\\textls\[80\]\{([^}]*)\}", s)
    org = re.search(r"\\small\\linespread\{1\.25\}\\selectfont (.*?)\\par", s)
    summary = re.search(r"\\headleft\{Profile Summary\}\s*\{\\small\s*(.*?)\}\s*\\headleft\{Contact details\}", s, re.S)
    email = re.search(r"\\MVAt\\ (\S+@\S+)", s)
    if not (m and org and summary and email):
        fail("cannot parse technical/left_column.tex (role, affiliation, summary or email)")
    online = s[s.index("\\headleft{Online}"):]
    links = {}
    for url, text in re.findall(r"\\href\{([^}]*)\}\{([^}]*)\}", online):
        for key in ("orcid", "github", "linkedin", "alpha.di.unito"):
            if key in url:
                links[key] = url
    for key in ("orcid", "github", "linkedin"):
        if key not in links:
            fail("missing %s link in left_column.tex" % key)
    return {
        "role": m.group(1).title(),
        "focus": tex(org.group(1).split("\\\\")[0]).replace("<br>", ""),
        "university": re.sub(r"<.*?>", "", tex(org.group(1).split("\\\\")[1])),
        "summary": " ".join(tex(summary.group(1)).split()),
        "email": email.group(1),
        "links": links,
    }


def department():
    s = read(CV / "content/service/2022_department_council.tex")
    m = re.search(r"\\small\{(Department of [^,]+),", s)
    return m.group(1) if m else "Department of Computer Science"


def scholar_url():
    s = read(CV / "content/statements/personal_statement.tex")
    m = re.search(r"\\href\{(https://scholar\.google\.com[^}]*)\}", s)
    if not m:
        fail("Google Scholar link not found in personal_statement.tex")
    return clean_url(m.group(1))


# --------------------------------------------------------------------------
# HTML pages
# --------------------------------------------------------------------------
NAV = [("index.html", "Home"), ("publications.html", "Publications"), ("activities.html", "Projects &amp; activities")]

TITLES = {
    "Research Experience": "Experience",
    "Scientific Conferences Participations": "Conferences",
    "Events Organization": "Events organisation",
    "Review activity": "Review activity and committees",
    "Awards and Mentions": "Awards",
    "Open-Source Software": "Open-source software",
}


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def page(title, current, body, desc, data, jsonld="", base=""):
    nav = "".join('<a href="%s"%s>%s</a>' % (h, ' aria-current="page"' if h == current else "", t) for h, t in NAV)
    today = datetime.date.today().strftime("%-d %B %Y") if sys.platform != "win32" else datetime.date.today().isoformat()
    canonical = BASE_URL + "/" + ("" if current == "index.html" else current)
    base_tag = '<base href="%s/">\n' % BASE_URL if base else ""
    return f"""<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc, quote=True)}">
{base_tag}<link rel="canonical" href="{canonical}">
<meta property="og:title" content="{html.escape(title, quote=True)}">
<meta property="og:description" content="{html.escape(desc, quote=True)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{BASE_URL}/assets/img/profile.jpg">
<meta name="theme-color" content="#1f3558">
<link rel="preload" href="assets/fonts/source-sans-3-latin-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="assets/style.css">
{jsonld}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
<div class="bar">
<a class="brand" href="index.html"><span>{html.escape(data['name'][0])}</span> {html.escape(data['name'][1])}</a>
<nav aria-label="Main">{nav}<a class="nav-cv" href="{PDF_FULL[1]}">CV (PDF)</a></nav>
</div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
<p>&copy; {datetime.date.today().year} {html.escape(' '.join(data['name']))} &middot; {html.escape(data['university'])} &middot; Last updated {today}</p>
<p class="small">Generated from the LaTeX CV sources.</p>
</footer>
</body>
</html>
"""


def section(title, inner, extra_cls=""):
    return '<section id="%s" class="%s"><h2>%s</h2>%s</section>' % (slug(title), extra_cls, TITLES.get(title, title), inner)


def render_items(items, bib, me):
    out = []
    for kind, arg in items:
        if kind == "entry":
            if arg.endswith("review_activity/review.tex"):
                out.append(review_html(arg))
            else:
                out.append(Entry(arg).html())
        else:
            out.append(pub_html(arg, bib, me))
    return "".join(out)


def render_section(sec, bib, me):
    parts = []
    for sub in sec["subs"]:
        inner = render_items(sub["items"], bib, me)
        if sub["title"]:
            parts.append('<h3 class="sub">%s</h3>%s' % (html.escape(sub["title"]), inner))
        else:
            parts.append(inner)
    return section(sec["title"], "".join(parts))


def build(out_dir):
    sections, name = parse_curriculum()
    by_title = {s["title"]: s for s in sections}
    bib = parse_bib(read(CV / "bibliography.bib"))
    me = " ".join(name)
    side = sidebar_data()
    data = {"name": name, "university": side["university"]}
    scholar = scholar_url()

    def need(t):
        if t not in by_title:
            fail("section not found in curriculum.tex: " + t)
        return by_title[t]

    # --- index -----------------------------------------------------------
    links = [("Email", "mailto:" + side["email"]), ("Google Scholar", scholar), ("ORCID", side["links"]["orcid"]),
             ("GitHub", side["links"]["github"]), ("LinkedIn", side["links"]["linkedin"])]
    if "alpha.di.unito" in side["links"]:
        links.append(("ALPHA group page", side["links"]["alpha.di.unito"]))
    pills = "".join('<a class="pill" href="%s">%s</a>' % (html.escape(u, quote=True), l) for l, u in links)
    hero = f"""<section class="hero">
<img class="portrait" src="assets/img/profile.jpg" width="280" height="280" alt="Portrait of {html.escape(me)}">
<div class="hero-text">
<h1><span>{html.escape(name[0])}</span> {html.escape(name[1])}</h1>
<p class="role">{html.escape(side['role'])}</p>
<p class="affil">{side['focus']}<br>{html.escape(department())}, {html.escape(side['university'])}</p>
<p class="lead">{side['summary']}</p>
<p class="pills">{pills}</p>
<p class="cta"><a class="btn primary" href="{PDF_FULL[1]}">Download CV (PDF)</a> <a class="btn" href="{PDF_SHORT[1]}">Short CV (PDF)</a></p>
</div>
</section>"""
    about = section("About", statement_html("content/statements/personal_statement.tex"), "about")
    exp = render_section(need("Research Experience"), bib, me)
    edu_sec = need("Education")
    edu_parts = []
    for sub in edu_sec["subs"]:
        inner = render_items(sub["items"], bib, me)
        if sub["title"]:
            edu_parts.append('<details class="more"><summary>%s</summary>%s</details>' % (html.escape(sub["title"]), inner))
        else:
            edu_parts.append(inner)
    edu = section("Education", "".join(edu_parts))
    sel = need("Selected Publications")
    selected = section("Selected Publications", render_items(sel["subs"][0]["items"], bib, me)
                       + '<p class="more-link"><a href="publications.html">All publications &rarr;</a></p>')
    awards = render_section(need("Awards and Mentions"), bib, me)
    software = render_section(need("Open-Source Software"), bib, me)
    contact = section("Contact", '<p>Email: <a href="mailto:%s">%s</a>. For collaborations, supervision or '
                                 'academic opportunities, feel free to get in touch.</p>' % (side["email"], side["email"]))
    jsonld = '<script type="application/ld+json">%s</script>' % json.dumps({
        "@context": "https://schema.org", "@type": "Person", "name": me, "jobTitle": side["role"],
        "affiliation": {"@type": "Organization", "name": side["university"]},
        "url": BASE_URL + "/", "image": BASE_URL + "/assets/img/profile.jpg",
        "sameAs": [scholar, side["links"]["orcid"], side["links"]["github"], side["links"]["linkedin"]],
    }, ensure_ascii=False)
    pages = {}
    pages["index.html"] = page(me + " \u2013 " + side["role"], "index.html",
                               hero + about + exp + edu + selected + awards + software + contact,
                               "%s, %s at the %s. %s" % (me, side["role"].lower(), side["university"],
                                                         re.sub(r"<.*?>", "", side["summary"])[:140]),
                               data, jsonld)

    # --- publications ----------------------------------------------------
    pub_sec = need("Complete List of Publications")
    chips = ""
    body = '<section class="page-head"><h1>Publications</h1><p class="lead">Complete list. '
    body += 'See also <a href="%s">Google Scholar</a> and <a href="%s">ORCID</a>.</p></section>' % (
        html.escape(scholar, quote=True), html.escape(side["links"]["orcid"], quote=True))
    for sub in [x for x in pub_sec["subs"] if x["items"]]:
        body += '<section id="%s"><h2>%s</h2>%s</section>' % (slug(sub["title"] or "list"), html.escape(sub["title"] or "Publications"),
                                                             render_items(sub["items"], bib, me))
    pages["publications.html"] = page("Publications \u2013 " + me, "publications.html", body,
                                      "Complete list of publications of " + me + ".", data)

    # --- activities ------------------------------------------------------
    order = ["Research Projects", "Experience Abroad", "Teaching and Supervision", "Review activity",
             "Events Organization", "Scientific Conferences Participations", "Service and Outreach", "Miscellaneous"]
    chips = "".join('<a class="pill" href="#%s">%s</a>' % (slug(t), TITLES.get(t, t)) for t in order)
    body = '<section class="page-head"><h1>Projects &amp; activities</h1><p class="pills">%s</p></section>' % chips
    body += "".join(render_section(need(t), bib, me) for t in order)
    pages["activities.html"] = page("Projects & activities \u2013 " + me, "activities.html", body,
                                    "Research projects, visiting positions, teaching, committees and events of " + me + ".", data)
    pages["404.html"] = page("Page not found", "", '<section class="page-head"><h1>Page not found</h1>'
                             '<p class="lead"><a href="index.html">Back to the home page</a></p></section>', "Page not found", data, base=True)

    # --- write -----------------------------------------------------------
    if UNKNOWN_MACROS:
        fail("unhandled LaTeX macros in the CV sources (add them to build.py): " + ", ".join(sorted(UNKNOWN_MACROS)))
    out = Path(out_dir)
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(STATIC, out / "assets", ignore=shutil.ignore_patterns("robots.txt"))
    shutil.copy(STATIC / "robots.txt", out / "robots.txt")
    for src, dst in (PDF_FULL, PDF_SHORT):
        if not (CV / src).exists():
            fail("missing PDF (build it with cv/build.sh): " + src)
        shutil.copy(CV / src, out / dst)
    for fname, content in pages.items():
        (out / fname).write_text(content, encoding="utf-8")
    today = datetime.date.today().isoformat()
    urls = "".join("<url><loc>%s/%s</loc><lastmod>%s</lastmod></url>" % (BASE_URL, "" if f == "index.html" else f, today)
                   for f in pages if f != "404.html")
    (out / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">%s</urlset>' % urls,
                                     encoding="utf-8")
    print("site written to", out, "-", len(pages), "pages")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "_site"))
    build(ap.parse_args().out)
