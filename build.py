#!/usr/bin/env python3
"""Build a CV (PDF) and a small website from Markdown files.

Part of mech-cv-builder (MIT licence). Runs in each student's repo via the
reusable workflow in .github/workflows/build-cv.yml.

  python3 build.py --src . --out _site

- cv.md          -> <Name>-CV.pdf and the home page (index.html)
- index.md       -> home page, if there is no cv.md (used for the project site)
- any other .md  -> its own web page, linked from the menu
- other files    -> copied as they are (images etc.)
- applications/<job>/cv.md -> a tailored CV PDF in --apps-out/<job>/ (private: never on the website).
  The workflow saves these PDFs back into the student's private repo. Optional
  applications/<job>/job.md (the job advert) gives feedback on how well the CV matches it.

Theme: a line `<!-- theme: NAME -->` in the home page file, or --theme.
Looks for themes/NAME in the student's repo first, then in this builder.
"""
import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_THEME = "classic"
APPS = "applications"  # one folder per job application; private, never published
SKIP_DIRS = {"themes", "_site", "node_modules", APPS}
SKIP_FILES = {"license", "license.md", "license.txt"}
EXAMPLE_TEXT = ["Alex Example", "alex.example", "Example Engineering", "Example School", "Example Shop"]
EXAMPLE_PAGE_TEXT = "Our turbine produced 4.2 W"  # from the template's example page, wind-turbine.md
NOT_PAGES = {"readme.md", "license.md", "agents.md", "claude.md", "copilot-instructions.md"}
MAX_PAGES = {"master": 3, "tailored": 2}
STOPWORDS = set("""about above after again against also among an and any are around based be because been
before being below between both but by can could did do does doing during each either etc every for from
further had has have having her here hers him his how however if in including into is it its itself just
like make making may more most must my no nor not now of off on once only or other our ours out over own
per role same she should so some such than that the their theirs them then there these they this those
through to too under until up upon us very via was we well were what when where which while who whom whose
why will with within without would you your yours able ability across apply applicant applicants candidate
candidates company day days experience great good help join looking new opportunity opportunities please
provide required requirements responsibilities skills strong team teams work working year years job jobs
excellent including within ensure across wide range graduate graduates""".split())
PDF_IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"}

STAMP = str(int(__import__("time").time()))  # added to theme.css links so browsers fetch the new version
notes = []  # (level, message, file) - level is "warning" or "notice"


def note(level, msg, file=None):
    if (level, msg, file) not in notes:
        notes.append((level, msg, file))


def run(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def first_heading(text):
    m = re.search(r"^#\s+(.+?)\s*#*\s*$", text, re.M)
    return m.group(1).strip() if m else None


def strip_comments(text):
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def find_pages(src, out):
    pages = []
    for root, dirs, files in os.walk(src):
        root = Path(root)
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in SKIP_DIRS
                         and (root / d).resolve() != out)
        for f in sorted(files):
            if f.lower().endswith(".md") and f.lower() not in NOT_PAGES:
                pages.append((root / f).relative_to(src))
    return pages


def copy_assets(src, out):
    for root, dirs, files in os.walk(src):
        root = Path(root)
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in SKIP_DIRS
                   and (root / d).resolve() != out]
        for f in files:
            if f.startswith(".") or f.lower().endswith(".md") or f.lower() in SKIP_FILES:
                continue
            rel = (root / f).relative_to(src)
            (out / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(root / f, out / rel)


def pick_theme(src, home_text, override):
    m = re.search(r"<!--\s*theme:\s*([\w-]+)\s*-->", home_text)
    name = override or (m.group(1) if m else DEFAULT_THEME)
    for base in (src / "themes", HERE / "themes"):
        if (base / name / "cv.typ").exists() and (base / name / "style.css").exists():
            return name, base / name
    available = ", ".join(sorted(p.name for p in (HERE / "themes").iterdir() if p.is_dir()))
    note("warning", f'Theme "{name}" not found, so the "{DEFAULT_THEME}" theme was used. '
                    f"Available themes: {available}.")
    return DEFAULT_THEME, HERE / "themes" / DEFAULT_THEME


def check_markdown(src, rel, text, base=None):
    """Friendly checks that apply to every page. base: folder that relative paths start from."""
    base = base or (src / rel).parent
    body = strip_comments(text)
    body = re.sub(r"^(```|~~~).*?^\1", "", body, flags=re.S | re.M)  # code examples
    body = re.sub(r"`[^`\n]*`", "", body)
    for m in re.finditer(r"!\[[^\]]*\]\(\s*<?([^)\s>]+)", body):
        target = m.group(1)
        if re.match(r"^[a-z]+:", target):
            continue
        path = base / target.replace("%20", " ")
        if not path.exists():
            note("warning", f"Image not found: `{target}`. Check the file name and folder "
                            "(capital letters matter, e.g. Photo.JPG is not photo.jpg).", rel)
        elif path.suffix.lower() not in PDF_IMAGE_TYPES:
            note("warning", f"`{target}` is a {path.suffix} file, which the PDF can't show. "
                            "Use JPG or PNG.", rel)
    if EXAMPLE_PAGE_TEXT in body:
        note("warning", f"{rel} is still the example page from the template. Rewrite it about one of "
                        "your own projects (and rename it), or delete it and its link in cv.md.", rel)
    for m in re.finditer(r"(?<!!)\[[^\]]*\]\(\s*<?([^)\s>#]+\.md)", body):
        if re.match(r"^[a-z][a-z0-9+.-]*:", m.group(1), re.I):
            continue  # a web link (e.g. to a file on GitHub), not one of the student's pages
        if not (base / m.group(1)).exists():
            note("warning", f"Link to a page that doesn't exist: `{m.group(1)}`.", rel)


def check_cv(rel, text, pages, kind="master"):
    """Formative feedback on a CV. kind: "master" (cv.md) or "tailored" (applications/<job>/cv.md)."""
    body = strip_comments(text)
    if not first_heading(body):
        note("warning", "No name found. The first line of cv.md should be `# Your Name`.", rel)
    left = [t for t in EXAMPLE_TEXT if t in body]
    if left:
        note("warning", "Example text is still in your CV: " + ", ".join(f'"{t}"' for t in left)
             + ". Replace it with your own details.", rel)
    sections = re.split(r"^##\s+", body, flags=re.M)[1:]
    for s in sections:
        title, _, content = s.partition("\n")
        if not content.strip():
            note("warning", f'The section "{title.strip()}" is empty. Fill it in or delete it.', rel)
    if not re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", body):
        note("notice", "Tip: add your email address under your name so employers can contact you.", rel)
    if pages is not None:
        limit = MAX_PAGES[kind]
        if pages > limit and kind == "master":
            note("warning", f"Your master CV is {pages} pages. It can be longer than a CV you send, but keep it "
                            f"to {limit} at most: cut the least relevant parts.", rel)
        elif pages > limit:
            note("warning", f"This tailored CV is {pages} pages. Most employers expect 1 to 2 pages: "
                            "keep only what matters for this job.", rel)
        else:
            note("notice", f"PDF: {pages} page{'s' if pages != 1 else ''}, a good length.", rel)


def words(text):
    return re.findall(r"[a-z0-9][a-z0-9+#.-]*[a-z0-9+#]|[a-z0-9]", text.lower())


def check_tailored(rel, text, master_text, job_text):
    """Tailored CV vs master CV (anything new might be invented) and vs the job advert (keywords)."""
    body, master = strip_comments(text), strip_comments(master_text)
    master_lower = master.lower()

    # Entries (### titles) that aren't in the master CV
    master_titles = [set(words(t)) for t in re.findall(r"^###\s+(.+)$", master, re.M)]
    new_titles = []
    for t in re.findall(r"^###\s+(.+)$", body, re.M):
        w = set(words(t))
        if w and not any(len(w & m) / len(w | m) >= 0.5 or w <= m for m in master_titles):
            new_titles.append(t.strip())
    # Numbers (grades, percentages, dates, amounts) that aren't in the master CV
    nums = sorted({n.rstrip(".,") for n in re.findall(r"[£$€]?\d[\d.,]*%?", body)
                   if n.rstrip(".,") not in master}, key=len, reverse=True)
    if new_titles or nums:
        items = [f'"{t}"' for t in new_titles] + nums[:8]
        note("warning", "Check these are true: they're in this tailored CV but not in your master CV: "
             + ", ".join(items) + ". If they're true, add them to your master CV too.", rel)

    # Job advert keywords missing from the CV
    if job_text is None:
        note("notice", f"Tip: paste the job advert into {rel.parent.as_posix()}/job.md to see how well "
                       "this CV matches it.", rel)
        return
    job = strip_comments(job_text)
    counts = {}
    for w in words(job):
        if w not in STOPWORDS and len(w) >= 4 and not w.isdigit():
            counts[w] = counts.get(w, 0) + 1
    acronyms = {a.lower() for a in re.findall(r"\b[A-Z][A-Z0-9+#]{1,6}\b", job)} - {"uk", "cv", "eu", "us"}
    for a in acronyms:
        counts[a] = counts.get(a, 0) + 2  # acronyms (CAD, FEA, MATLAB) are usually key skills
    cv_words = {w for w in words(body) if len(w) >= 3}

    def covered(w):  # same word or a close form: engineer / engineering, composite / composites
        return w in cv_words or any(len(c) >= 5 and (c.startswith(w) or w.startswith(c)) for c in cv_words)
    missing = [w for w, c in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])) if c >= 2 and not covered(w)]
    if missing:
        shown = [w.upper() if w in acronyms else w for w in missing[:10]]
        note("notice", "The job advert often mentions " + ", ".join(shown) + ", which this CV doesn't. "
             "Add them only where they're true for you.", rel)
    else:
        note("notice", "This CV covers the main words in the job advert.", rel)


def git_time(src, path):
    """Last commit time of a file, so the same CV always gives an identical PDF (no needless commits)."""
    r = run(["git", "log", "-1", "--format=%ct", "--", str(path)], cwd=src)
    return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else "0"


def build_pdf(src, out, home, theme_dir, name, timestamp=None):
    if not shutil.which("typst"):
        note("notice", "typst is not installed here, so no PDF was made.")
        return None, None
    pdf = re.sub(r"[^A-Za-z0-9]+", "-", name).strip("-") + "-CV.pdf"
    out.mkdir(parents=True, exist_ok=True)
    typ = src / ".cv-build.typ"
    r = run(["pandoc", str(home), "-f", "markdown", "-t", "typst",
             "--template", str(theme_dir / "cv.typ"), "--lua-filter", str(HERE / "lib" / "cv.lua"),
             "-M", f"pagetitle={name} - CV", "-o", str(typ)], cwd=src)
    if r.returncode != 0:
        raise SystemExit(friendly_fail("pandoc", r.stderr, home.relative_to(src)))
    with typ.open("a") as f:
        f.write("\n#context [#metadata(counter(page).final().first()) <cv-pages>]\n")
    try:
        cmd = ["typst", "compile", "--root", str(src), str(typ), str(out / pdf)]
        if timestamp:
            cmd[2:2] = ["--creation-timestamp", timestamp]
        r = run(cmd, cwd=src)
        if r.returncode != 0:
            raise SystemExit(friendly_fail("typst", r.stderr, home.relative_to(src)))
        q = run(["typst", "query", "--root", str(src), str(typ), "<cv-pages>",
                 "--field", "value", "--one"], cwd=src)
        pages = int(json.loads(q.stdout)) if q.returncode == 0 else None
    finally:
        typ.unlink(missing_ok=True)
    return pdf, pages


def friendly_fail(tool, err, file="cv.md"):
    msg = (f"Your PDF could not be built. This is usually caused by your last change to {file}. "
           "Look at what you changed, or undo it, and commit again. If you are stuck, ask in class.")
    print(f"::error::{msg}" if os.environ.get("GITHUB_ACTIONS") else msg)
    print(f"\nTechnical details ({tool}):\n{err}")
    summary(extra=f"## ❌ Build failed\n\n{msg}\n\n<details><summary>Technical details</summary>\n\n"
                  f"```\n{err}\n```\n</details>\n")
    return 1


def build_applications(src, apps_out, master_text, master_theme_dir, name, no_pdf):
    """applications/<job>/cv.md -> apps_out/<job>/<Name>-CV.pdf, with feedback. Returns number built."""
    apps = sorted(d for d in (src / APPS).iterdir() if d.is_dir() and not d.name.startswith(".")) \
        if (src / APPS).is_dir() else []
    built = 0
    for d in apps:
        cv, job = d / "cv.md", d / "job.md"
        rel = cv.relative_to(src)
        if not cv.exists():
            note("notice", f"{d.relative_to(src).as_posix()} has no cv.md yet. Create one: Copilot can draft it "
                           "from your master CV and the job advert.", d.relative_to(src))
            continue
        text = cv.read_text(encoding="utf-8")
        theme_dir = pick_theme(src, text, None)[1] if re.search(r"<!--\s*theme:", text) else master_theme_dir
        cv_name = first_heading(strip_comments(text)) or name
        pages = None
        if not no_pdf:
            pdf, pages = build_pdf(src, apps_out / d.name, cv, theme_dir, cv_name, git_time(src, rel))
            built += bool(pdf)
        check_markdown(src, rel, text, base=src)  # paths in a tailored CV work as in the master cv.md
        check_cv(rel, text, pages, kind="tailored")
        check_tailored(rel, text, master_text, job.read_text(encoding="utf-8") if job.exists() else None)
    return built


def nav_html(entries, current, root):
    if len(entries) < 2:
        return ""
    links = []
    for title, href in entries:
        cls = ' class="current"' if href == current else ""
        links.append(f'<a href="{root}{href}"{cls}>{html.escape(title)}</a>')
    return "\n".join(links)


def summary(extra=""):
    lines = [extra] if extra else []
    if notes:
        lines.append("## CV feedback\n")
        for level, msg, file in notes:
            icon = "⚠️" if level == "warning" else "💡"
            lines.append(f"- {icon} {msg}" + (f" *({file})*" if file else ""))
    else:
        lines.append("## CV feedback\n\n✅ No problems found.")
    text = "\n".join(lines) + "\n"
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a") as f:
            f.write(text)
    return text


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", default=".", help="folder with cv.md (default: .)")
    ap.add_argument("--out", default="_site", help="output folder (default: _site)")
    ap.add_argument("--theme", help="override the theme chosen in the file")
    ap.add_argument("--no-pdf", action="store_true", help="skip the PDF")
    ap.add_argument("--apps-out", default="_applications",
                    help="output folder for tailored CV PDFs (default: _applications)")
    a = ap.parse_args()

    src, out = Path(a.src).resolve(), Path(a.out).resolve()
    home = next((src / f for f in ("cv.md", "index.md") if (src / f).exists()), None)
    if not home:
        sys.exit("No cv.md (or index.md) found in " + str(src))
    is_cv = home.name == "cv.md"
    home_text = home.read_text(encoding="utf-8")
    theme, theme_dir = pick_theme(src, home_text, a.theme)
    name = first_heading(strip_comments(home_text)) or "CV"

    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    copy_assets(src, out)
    shutil.copy2(theme_dir / "style.css", out / "theme.css")

    # Pages: home first, then the rest. Menu = home + top-level pages + one item per folder.
    pages = [p for p in find_pages(src, out) if p != home.relative_to(src)]
    if is_cv and Path("index.md") in pages:
        pages.remove(Path("index.md"))
        note("warning", "index.md was ignored: cv.md is your home page. Rename index.md.")
    texts = {p: (src / p).read_text(encoding="utf-8") for p in pages}
    titles = {p: first_heading(strip_comments(texts[p])) or p.stem.replace("-", " ").capitalize()
              for p in pages}
    folders = sorted({p.parts[0] for p in pages if len(p.parts) > 1})
    menu = [("Home", "index.html")]
    menu += sorted(((titles[p], p.with_suffix(".html").as_posix()) for p in pages if len(p.parts) == 1),
                   key=lambda t: t[0].lower())
    menu += [(f.replace("-", " ").capitalize(), f"{f}/index.html") for f in folders]

    pdf, n_pages = (None, None)
    if is_cv and not a.no_pdf:
        pdf, n_pages = build_pdf(src, out, home, theme_dir, name)

    page_tpl = theme_dir / "page.html"
    if not page_tpl.exists():
        page_tpl = HERE / "lib" / "page.html"

    def render(rel_src, rel_out, title, text_path=None, content=None):
        depth = len(Path(rel_out).parts) - 1
        root = "../" * depth
        section = Path(rel_out).parts[0] + "/index.html" if depth else rel_out
        cmd = ["pandoc", "-f", "markdown", "-t", "html5", "-s", "--template", str(page_tpl),
               "--lua-filter", str(HERE / "lib" / "cv.lua"),
               "-M", f"pagetitle={title}" if title == name else f"pagetitle={title} | {name}",
               "-M", "lang=en-GB", "-V", f"root={root}", "-V", f"stamp={STAMP}", "-V", f"nav={nav_html(menu, section, root)}",
               "-o", str(out / rel_out)]
        if pdf:
            cmd += ["-V", f"pdf={pdf}"]
        (out / rel_out).parent.mkdir(parents=True, exist_ok=True)
        cwd = (src / rel_src).parent if rel_src else src
        r = subprocess.run(cmd + ([str(src / rel_src)] if rel_src else []), cwd=cwd,
                           input=content, capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit(friendly_fail("pandoc", r.stderr))

    render(home.relative_to(src), "index.html", name)
    for p in pages:
        render(p, p.with_suffix(".html").as_posix(), titles[p])
    for f in folders:
        if not (src / f / "index.md").exists():
            items = [p for p in pages if p.parts[0] == f]
            md = f"# {f.replace('-', ' ').capitalize()}\n\n" + "\n".join(
                f"- [{titles[p]}]({Path(*p.parts[1:]).with_suffix('.html').as_posix()})" for p in items)
            render(None, f"{f}/index.html", f.replace("-", " ").capitalize(), content=md)

    # Feedback
    check_markdown(src, home.relative_to(src), home_text)
    for p in pages:
        check_markdown(src, p, texts[p])
    if is_cv:
        check_cv(home.relative_to(src), home_text, n_pages, kind="master")
        apps_out = Path(a.apps_out).resolve()
        if apps_out.exists():
            shutil.rmtree(apps_out)
        n_apps = build_applications(src, apps_out, home_text, theme_dir, name, a.no_pdf)
        if n_apps:
            print(f"Built {n_apps} tailored CV PDF(s) in {apps_out}")

    for level, msg, file in notes:
        if os.environ.get("GITHUB_ACTIONS"):
            print(f"::{level}{' file=' + str(file) if file else ''}::{msg}")
    print(summary())
    print(f"Built {out} with theme '{theme}': {1 + len(pages)} page(s)" + (f", {pdf}" if pdf else ""))


if __name__ == "__main__":
    main()
