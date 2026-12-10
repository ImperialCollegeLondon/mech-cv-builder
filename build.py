#!/usr/bin/env python3
"""Build a CV (PDF) and a small website from Markdown files.

Part of mech-cv-builder (MIT licence). Runs in each student's repo via the
reusable workflow in .github/workflows/build-cv.yml.

  python3 build.py --src . --out _site

- cv.md          -> <Name>-CV.pdf and the home page (index.html)
- index.md       -> home page, if there is no cv.md (used for the project site)
- any other .md  -> its own web page, linked from the menu
- other files    -> copied as they are (images etc.)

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
SKIP_DIRS = {"themes", "_site", "node_modules"}
SKIP_FILES = {"license", "license.md", "license.txt"}
EXAMPLE_TEXT = ["Alex Example", "alex.example", "Example Engineering", "Example School", "Example Shop"]
EXAMPLE_PAGE_TEXT = "Our turbine produced 4.2 W"  # from the template's example page, wind-turbine.md
NOT_PAGES = {"readme.md", "license.md", "agents.md", "claude.md", "copilot-instructions.md"}
PDF_IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"}

STAMP = str(int(__import__("time").time()))  # added to theme.css links so browsers fetch the new version
notes = []  # (level, message, file) - level is "warning" or "notice"


def note(level, msg, file=None):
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


def check_markdown(src, rel, text):
    """Friendly checks that apply to every page."""
    body = strip_comments(text)
    body = re.sub(r"^(```|~~~).*?^\1", "", body, flags=re.S | re.M)  # code examples
    body = re.sub(r"`[^`\n]*`", "", body)
    for m in re.finditer(r"!\[[^\]]*\]\(\s*<?([^)\s>]+)", body):
        target = m.group(1)
        if re.match(r"^[a-z]+:", target):
            continue
        path = (src / rel).parent / target.replace("%20", " ")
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
        if not ((src / rel).parent / m.group(1)).exists():
            note("warning", f"Link to a page that doesn't exist: `{m.group(1)}`.", rel)


def check_cv(rel, text, pages):
    """Formative feedback on the CV itself."""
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
        if pages > 2:
            note("warning", f"Your PDF is {pages} pages. Most employers expect 1 to 2 pages: "
                            "cut or shorten the least relevant parts.", rel)
        else:
            note("notice", f"Your PDF is {pages} page{'s' if pages != 1 else ''}: a good length.", rel)


def build_pdf(src, out, home, theme_dir, name):
    if not shutil.which("typst"):
        note("notice", "typst is not installed here, so no PDF was made.")
        return None, None
    pdf = re.sub(r"[^A-Za-z0-9]+", "-", name).strip("-") + "-CV.pdf"
    typ = src / ".cv-build.typ"
    r = run(["pandoc", str(home), "-f", "markdown", "-t", "typst",
             "--template", str(theme_dir / "cv.typ"), "--lua-filter", str(HERE / "lib" / "cv.lua"),
             "-M", f"pagetitle={name} - CV", "-o", str(typ)], cwd=src)
    if r.returncode != 0:
        raise SystemExit(friendly_fail("pandoc", r.stderr))
    with typ.open("a") as f:
        f.write("\n#context [#metadata(counter(page).final().first()) <cv-pages>]\n")
    try:
        r = run(["typst", "compile", "--root", str(src), str(typ), str(out / pdf)], cwd=src)
        if r.returncode != 0:
            raise SystemExit(friendly_fail("typst", r.stderr))
        q = run(["typst", "query", "--root", str(src), str(typ), "<cv-pages>",
                 "--field", "value", "--one"], cwd=src)
        pages = int(json.loads(q.stdout)) if q.returncode == 0 else None
    finally:
        typ.unlink(missing_ok=True)
    return pdf, pages


def friendly_fail(tool, err):
    msg = ("Your PDF could not be built. This is usually caused by your last change to cv.md. "
           "Look at what you changed, or undo it, and commit again. If you are stuck, ask in class.")
    print(f"::error::{msg}" if os.environ.get("GITHUB_ACTIONS") else msg)
    print(f"\nTechnical details ({tool}):\n{err}")
    summary(extra=f"## ❌ Build failed\n\n{msg}\n\n<details><summary>Technical details</summary>\n\n"
                  f"```\n{err}\n```\n</details>\n")
    return 1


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
        check_cv(home.relative_to(src), home_text, n_pages)

    for level, msg, file in notes:
        if os.environ.get("GITHUB_ACTIONS"):
            print(f"::{level}{' file=' + str(file) if file else ''}::{msg}")
    print(summary())
    print(f"Built {out} with theme '{theme}': {1 + len(pages)} page(s)" + (f", {pdf}" if pdf else ""))


if __name__ == "__main__":
    main()
