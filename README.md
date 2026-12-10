# mech-cv-builder

Turns a CV written in plain Markdown into a **PDF** and a **website**, using GitHub Actions and GitHub Pages. Made for Mechanical Engineering students at Imperial College London, and open for anyone to use (MIT licence).

**Project website and student guide:** https://imperialcollegelondon.github.io/mech-cv-builder/

## How it works

- Each student has their own repo, made from [mech-cv-template](https://github.com/ImperialCollegeLondon/mech-cv-template). They edit `cv.md`.
- On every commit, the student repo's workflow calls [`build-cv.yml`](.github/workflows/build-cv.yml) in this repo. It fetches this repo and runs [`build.py`](build.py):
  - `cv.md` → `<Name>-CV.pdf` (pandoc → Typst) and the website home page.
  - Any other `.md` file → its own web page, linked from the menu. Folders get a contents page.
  - Images and other files are copied as they are.
  - **Feedback**: friendly checks (PDF over 2 pages, example text left in, missing images, empty sections…) appear on the build's summary page.
- Because every student repo uses this one builder, a fix or a new theme here reaches all students on their next commit.

## Themes

Themes live in [`themes/`](themes/). Each is one folder with two files:

| File | What it does |
|---|---|
| `cv.typ` | PDF layout ([Typst](https://typst.app/docs) template; pandoc puts the CV at `$body$`) |
| `style.css` | Website style |
| `page.html` *(optional)* | Website page layout; defaults to [`lib/page.html`](lib/page.html) |

Students choose one with a line at the top of `cv.md`:

```
<!-- theme: modern -->
```

All themes use sans-serif fonts. A `cv.typ` must define `entry(title, date)`, used for `### Title` followed by a line of `*dates*`.

### Make your own theme

1. In your CV repo, create a folder `themes/my-theme/` and copy `cv.typ` and `style.css` from one of the themes here into it.
2. Edit them, and set `<!-- theme: my-theme -->` in `cv.md`. Your repo's theme is used in preference to the built-in ones.
3. To share it with everyone, open a pull request adding your folder to `themes/` here. Staff check that it's professional before merging.

## Run it locally

Needs [pandoc](https://pandoc.org) 3.x and [typst](https://typst.app) (no PDF without it):

```bash
python3 build.py --src path/to/cv-repo --out _site
```

## Creating student repos (staff)

[`tools/create_repos.py`](tools/create_repos.py) creates one private repo per student from a CSV. It does a dry run first: nothing changes until you add `--go`. See the top of the script for details.

Keep student lists out of this public repo.
