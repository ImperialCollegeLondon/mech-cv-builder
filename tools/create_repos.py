#!/usr/bin/env python3
"""Create one private CV repo per student, from the template.

  python3 create_repos.py students.csv --cohort 2027          # dry run: shows what would happen
  python3 create_repos.py students.csv --cohort 2027 --go     # does it

Needs the GitHub CLI (`gh`), logged in as someone who can create repos in the org.
Safe to re-run: students whose repo already exists are skipped.

CSV (with a header row):
  name    - as the student wants it on their CV, e.g. "Alex Example"
  github  - their GitHub username
  repo    - optional: repo name to use instead of the one made from their name

For each student it:
  1. creates ORG/<first>-<last>-cv from the template (private)
  2. tags it with topics:  imperial-mech-cv, cohort-<year>
  3. turns on GitHub Pages (private) and puts the website link on the repo page
  4. adds .cv/id.yml (cohort, name, GitHub username), which starts the first build
  5. invites the student as admin of their repo
It appends one line per student to a log CSV (default: created_repos.csv next to the input).
Keep student lists and logs out of public repos.
"""
import argparse
import base64
import csv
import datetime
import json
import re
import subprocess
import sys
import time
import unicodedata
from pathlib import Path

TOPIC = "imperial-mech-cv"


def gh_api(path, method="GET", body=None):
    """Call the GitHub API via gh. Returns (ok, data)."""
    cmd = ["gh", "api", "-X", method, path]
    if body is not None:
        cmd += ["--input", "-"]
    r = subprocess.run(cmd, input=json.dumps(body) if body is not None else None,
                       capture_output=True, text=True)
    try:
        data = json.loads(r.stdout) if r.stdout.strip() else {}
    except json.JSONDecodeError:
        data = {"message": r.stdout.strip()}
    if r.returncode != 0 and "message" not in data:
        data["message"] = r.stderr.strip()
    return r.returncode == 0, data


def repo_name(name):
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    s = re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()
    return f"{s}-cv"


def id_file(cohort, name, github):
    return (
        "# Identifies this repo for the module staff. Please don't edit or delete this file.\n"
        f"programme: {TOPIC}\n"
        f"cohort: {cohort}\n"
        f'name: "{name}"\n'
        f"github: {github}\n"
        f"created: {datetime.date.today().isoformat()}\n"
    )


def plan(student, org):
    """Read-only checks. Returns (repo, problem or None)."""
    repo = (student.get("repo") or "").strip() or repo_name(student["name"])
    ok, user = gh_api(f"users/{student['github']}")
    if not ok:
        return repo, f"GitHub user '{student['github']}' not found"
    ok, info = gh_api(f"repos/{org}/{repo}")
    if ok:
        if TOPIC in info.get("topics", []):
            return repo, "SKIP: already created"
        return repo, f"repo name {org}/{repo} is taken by another repo: add a 'repo' column to choose another"
    return repo, None


def create(student, repo, org, template, cohort):
    full = f"{org}/{repo}"
    steps = []

    def step(desc, ok, data=None):
        steps.append(desc + ("" if ok else f" FAILED: {(data or {}).get('message')}"))
        if not ok:
            raise RuntimeError("; ".join(steps))

    r = subprocess.run(["gh", "repo", "create", full, "--private", "--template", template,
                        "--description", f"CV of {student['name']}"], capture_output=True, text=True)
    step("created", r.returncode == 0, {"message": r.stderr.strip()})

    for _ in range(30):  # the template copy finishes in the background
        ok, _data = gh_api(f"repos/{full}/contents/cv.md")
        if ok:
            break
        time.sleep(2)
    step("template copied", ok, _data)

    ok, data = gh_api(f"repos/{full}/topics", "PUT", {"names": [TOPIC, f"cohort-{cohort}"]})
    step("topics", ok, data)

    ok, data = gh_api(f"repos/{full}/pages", "POST", {"build_type": "workflow"})
    step("pages on", ok, data)
    pages_url = data.get("html_url", "")
    gh_api(f"repos/{full}/pages", "PUT", {"public": False})  # private website (Enterprise)
    ok, data = gh_api(f"repos/{full}", "PATCH", {"homepage": pages_url})
    step("website link", ok, data)

    content = base64.b64encode(id_file(cohort, student["name"], student["github"]).encode()).decode()
    ok, data = gh_api(f"repos/{full}/contents/.cv/id.yml", "PUT",
                      {"message": "Set up CV repo", "content": content})
    step("id file (first build started)", ok, data)

    ok, data = gh_api(f"repos/{full}/collaborators/{student['github']}", "PUT", {"permission": "admin"})
    step("student invited", ok, data)
    return pages_url, ", ".join(steps)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv", type=Path)
    ap.add_argument("--cohort", required=True, help="e.g. 2027")
    ap.add_argument("--org", default="ImperialCollegeLondon")
    ap.add_argument("--template", default="ImperialCollegeLondon/mech-cv-template")
    ap.add_argument("--log", type=Path, help="log CSV (default: created_repos.csv next to the input)")
    ap.add_argument("--go", action="store_true", help="actually create the repos (default: dry run)")
    a = ap.parse_args()

    with a.csv.open(newline="", encoding="utf-8-sig") as f:
        students = [{k.strip().lower(): (v or "").strip() for k, v in row.items()} for row in csv.DictReader(f)]
    missing = [i + 2 for i, s in enumerate(students) if not s.get("name") or not s.get("github")]
    if missing:
        sys.exit(f"Rows missing a name or github username (CSV line numbers): {missing}")
    repos = [(s.get("repo") or repo_name(s["name"])) for s in students]
    dupes = {r for r in repos if repos.count(r) > 1}
    if dupes:
        sys.exit(f"Two students would get the same repo name: {sorted(dupes)}. Add a 'repo' column for one of them.")

    log_path = a.log or a.csv.with_name("created_repos.csv")
    new_log = not log_path.exists()
    print(("CREATING" if a.go else "DRY RUN (nothing will change; add --go to do it)")
          + f": {len(students)} students, cohort {a.cohort}, org {a.org}\n")
    counts = {"ok": 0, "skip": 0, "problem": 0}
    with log_path.open("a", newline="") as logf:
        log = csv.writer(logf)
        if new_log and a.go:
            log.writerow(["time", "name", "github", "repo", "website", "result"])
        for s in students:
            repo, problem = plan(s, a.org)
            label = f"{s['name']} ({s['github']}) -> {a.org}/{repo}"
            if problem:
                kind = "skip" if problem.startswith("SKIP") else "problem"
                counts[kind] += 1
                print(f"  {'-' if kind == 'skip' else '!'} {label}: {problem}")
                continue
            if not a.go:
                counts["ok"] += 1
                print(f"  + {label}: would create")
                continue
            try:
                url, result = create(s, repo, a.org, a.template, a.cohort)
                counts["ok"] += 1
                print(f"  + {label}: {result}\n      website: {url}")
            except RuntimeError as e:
                url, result = "", f"ERROR: {e}"
                counts["problem"] += 1
                print(f"  ! {label}: {result}")
            log.writerow([datetime.datetime.now().isoformat(timespec="seconds"), s["name"], s["github"],
                          f"{a.org}/{repo}", url, result])
            logf.flush()
    print(f"\n{'Created' if a.go else 'Would create'}: {counts['ok']}, already done: {counts['skip']}, "
          f"problems: {counts['problem']}" + (f"\nLog: {log_path}" if a.go else ""))


if __name__ == "__main__":
    main()
