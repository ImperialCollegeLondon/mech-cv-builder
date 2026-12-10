#!/usr/bin/env python3
"""Create one private CV repo per student, from the template, and invite them.

  python3 create_repos.py responses.xlsx --cohort 2027          # dry run: shows what would happen
  python3 create_repos.py responses.xlsx --cohort 2027 --go     # does it

Needs the GitHub CLI (`gh`), logged in as someone who can create repos in the org.

INPUT: the Microsoft Forms results workbook (.xlsx), or any CSV with a header row.
Columns are found by their heading, so you don't need to rename them:
  name    - heading containing "name" + "cv" (e.g. "Name as displayed on CV"), or just "name"
  github  - heading containing "github"
  email   - heading containing "email" (optional, for sending invite links)
  repo    - heading "repo" (optional: repo name to use instead of <first>-<last>-cv)
If a student submitted the form twice, their last answer is used.
GitHub usernames are tidied up: "@alex", "github.com/alex" and "https://github.com/alex" all become "alex".

For each new student it:
  1. creates ORG/<first>-<last>-cv from the template (private)
  2. tags it with topics:  imperial-mech-cv, cohort-<year>
  3. turns on GitHub Pages (private) and puts the website link on the repo page
  4. adds .cv/id.yml (cohort, name, GitHub username), which starts the first build
  5. invites the student as admin of their repo

Staff: --staff alice,bob adds those GitHub users as admins of every student repo (new and existing),
so other staff can help and act as backup.

Safe to re-run, e.g. a week later. For repos that already exist it checks the invite:
already accepted -> nothing to do; pending -> nothing to do; expired or missing -> invites again.

OUTPUT: one line per student is appended to a log CSV (default: created_repos.csv next to the
input), including their email and direct invite link, ready for a mail merge.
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
    if r.returncode != 0 and isinstance(data, dict) and "message" not in data:
        data["message"] = r.stderr.strip()
    return r.returncode == 0, data


def repo_name(name):
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    s = re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()
    return f"{s}-cv"


def clean_github(u):
    u = u.strip().rstrip("/")
    u = re.sub(r"^(https?://)?(www\.)?github\.com/", "", u, flags=re.I)
    return u.lstrip("@").strip()


def read_rows(path):
    """Rows as dicts, from a .csv or an Excel .xlsx file (e.g. the Forms results workbook)."""
    if path.suffix.lower() in (".xlsx", ".xlsm"):
        try:
            import openpyxl
        except ImportError:
            sys.exit("Reading .xlsx needs openpyxl (pip3 install openpyxl), or save the file as CSV.")
        ws = openpyxl.load_workbook(path, read_only=True, data_only=True).active
        values = [["" if v is None else str(v) for v in r] for r in ws.iter_rows(values_only=True)]
        if not values:
            return []
        return [dict(zip(values[0], r)) for r in values[1:] if any(c.strip() for c in r)]
    with path.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def read_students(path):
    rows = read_rows(path)
    if not rows:
        sys.exit("The CSV is empty.")
    heads = list(rows[0].keys())

    def find(test, what, required=True):
        hits = [h for h in heads if h and test(h.lower())]
        if not hits and required:
            sys.exit(f"Can't find the {what} column. Headings found: {heads}")
        return hits[0] if hits else None

    col_github = find(lambda h: "github" in h, "GitHub username")
    col_name = (find(lambda h: "name" in h and "cv" in h, "name", required=False)
                or find(lambda h: h.strip() == "name", "name"))
    col_email = find(lambda h: "email" in h, "email", required=False)
    col_repo = find(lambda h: h.strip() == "repo", "repo", required=False)
    print(f"Columns used: name = '{col_name}', github = '{col_github}'"
          + (f", email = '{col_email}'" if col_email else "") + (f", repo = '{col_repo}'" if col_repo else ""))

    students, problems = {}, []
    for i, row in enumerate(rows, start=2):
        s = {"name": (row.get(col_name) or "").strip(),
             "github": clean_github(row.get(col_github) or ""),
             "email": (row.get(col_email) or "").strip() if col_email else "",
             "repo": (row.get(col_repo) or "").strip() if col_repo else ""}
        if not s["name"] or not s["github"]:
            problems.append(f"line {i}: missing name or GitHub username")
            continue
        if not re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})", s["github"]):
            problems.append(f"line {i}: '{s['github']}' is not a valid GitHub username ({s['name']})")
            continue
        students[s["github"].lower()] = s  # a later answer from the same person replaces an earlier one
    return list(students.values()), problems


def id_file(cohort, name, github):
    return (
        "# Identifies this repo for the module staff. Please don't edit or delete this file.\n"
        f"programme: {TOPIC}\n"
        f"cohort: {cohort}\n"
        f'name: "{name}"\n'
        f"github: {github}\n"
        f"created: {datetime.date.today().isoformat()}\n"
    )


def invite_state(full, github):
    """'accepted', 'pending', 'expired' or 'none'."""
    ok, _ = gh_api(f"repos/{full}/collaborators/{github}")
    if ok:
        return "accepted", None
    ok, invites = gh_api(f"repos/{full}/invitations")
    for inv in invites if ok else []:
        if inv["invitee"]["login"].lower() == github.lower():
            return ("expired" if inv.get("expired") else "pending"), inv["id"]
    return "none", None


def invite(full, github, old_invite_id=None):
    if old_invite_id:
        gh_api(f"repos/{full}/invitations/{old_invite_id}", "DELETE")
    return gh_api(f"repos/{full}/collaborators/{github}", "PUT", {"permission": "admin"})


def staff_missing(full, staff):
    """Staff who are neither collaborators nor have a live invite on this repo."""
    if not staff:
        return []
    ok, invs = gh_api(f"repos/{full}/invitations")
    pending = {i["invitee"]["login"].lower() for i in invs if not i.get("expired")} if ok else set()
    return [u for u in staff if u.lower() not in pending and not gh_api(f"repos/{full}/collaborators/{u}")[0]]


def check(student, org):
    """Read-only. Returns (repo, action, detail). action: create | invite | nothing | problem."""
    repo = student["repo"] or repo_name(student["name"])
    full = f"{org}/{repo}"
    ok, _ = gh_api(f"users/{student['github']}")
    if not ok:
        return repo, "problem", f"GitHub user '{student['github']}' not found (typo?)"
    ok, info = gh_api(f"repos/{full}")
    if not ok:
        return repo, "create", None
    if TOPIC not in info.get("topics", []):
        return repo, "problem", f"{full} is taken by another repo: add a 'repo' column to choose another name"
    state, inv_id = invite_state(full, student["github"])
    if state in ("accepted", "pending"):
        return repo, "nothing", f"repo exists, invite {state}"
    return repo, "invite", (state, inv_id)


def create(student, repo, org, template, cohort):
    full = f"{org}/{repo}"
    steps = []

    def step(desc, ok, data=None):
        steps.append(desc + ("" if ok else f" FAILED: {(data or {}).get('message')}"))
        if not ok:
            raise RuntimeError(", ".join(steps))

    r = subprocess.run(["gh", "repo", "create", full, "--private", "--template", template,
                        "--description", f"CV of {student['name']}"], capture_output=True, text=True)
    step("created", r.returncode == 0, {"message": r.stderr.strip()})

    for _ in range(30):  # the template copy finishes in the background
        ok, data = gh_api(f"repos/{full}/contents/cv.md")
        if ok:
            break
        time.sleep(2)
    step("template copied", ok, data)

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

    ok, data = invite(full, student["github"])
    step("student invited", ok, data)
    return pages_url, ", ".join(steps)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv", type=Path)
    ap.add_argument("--cohort", required=True, help="e.g. 2027")
    ap.add_argument("--org", default="ImperialCollegeLondon")
    ap.add_argument("--template", default="ImperialCollegeLondon/mech-cv-template")
    ap.add_argument("--log", type=Path, help="log CSV (default: created_repos.csv next to the input)")
    ap.add_argument("--staff", default="", help="comma-separated GitHub usernames to add as admins")
    ap.add_argument("--go", action="store_true", help="actually do it (default: dry run)")
    a = ap.parse_args()

    staff = [u.strip() for u in a.staff.split(",") if u.strip()]
    students, problems = read_students(a.csv)
    repos = [s["repo"] or repo_name(s["name"]) for s in students]
    dupes = sorted({r for r in repos if repos.count(r) > 1})
    if dupes:
        sys.exit(f"Two students would get the same repo name: {dupes}. Add a 'repo' column for one of them.")

    log_path = a.log or a.csv.with_name("created_repos.csv")
    print(("DOING IT" if a.go else "DRY RUN (nothing will change; add --go to do it)")
          + f": {len(students)} students, cohort {a.cohort}, org {a.org}\n")
    for p in problems:
        print(f"  ! {p}")
    counts = {"created": 0, "invited": 0, "nothing": 0, "problem": len(problems)}
    new_log = not log_path.exists()
    with log_path.open("a", newline="") as logf:
        log = csv.writer(logf)
        if new_log and a.go:
            log.writerow(["time", "name", "github", "email", "repo", "invite_link", "website", "result"])
        for s in students:
            repo, action, detail = check(s, a.org)
            full = f"{a.org}/{repo}"
            link = f"https://github.com/{full}/invitations"
            label = f"{s['name']} ({s['github']}) -> {full}"
            if action == "problem":
                counts["problem"] += 1
                print(f"  ! {label}: {detail}")
                continue
            missing = staff_missing(full, staff) if action != "create" else staff
            extra = f"; staff to add: {', '.join(missing)}" if missing else ""
            if action == "nothing" and not missing:
                counts["nothing"] += 1
                print(f"  - {label}: {detail}")
                continue
            if not a.go:
                if action != "nothing":
                    counts["created" if action == "create" else "invited"] += 1
                what = {"create": "create and invite", "nothing": f"{detail}"}.get(
                    action, f"invite again (invite {detail[0] if detail else ''})")
                print(f"  + {label}: would {what}{extra}" if action != "nothing" else f"  + {label}: {what}{extra}")
                continue
            url = ""
            try:
                if action == "create":
                    url, result = create(s, repo, a.org, a.template, a.cohort)
                    counts["created"] += 1
                elif action == "nothing":
                    result = detail
                else:
                    ok, data = invite(full, s["github"], detail[1])
                    if not ok:
                        raise RuntimeError(f"invite FAILED: {data.get('message')}")
                    result = f"invited again (invite was {detail[0]})"
                    counts["invited"] += 1
                for u in missing:
                    ok, data = gh_api(f"repos/{full}/collaborators/{u}", "PUT", {"permission": "admin"})
                    result += f", staff {u} " + ("invited" if ok else f"FAILED: {data.get('message')}")
                print(f"  + {label}: {result}")
            except RuntimeError as e:
                result = f"ERROR: {e}"
                counts["problem"] += 1
                print(f"  ! {label}: {result}")
            log.writerow([datetime.datetime.now().isoformat(timespec="seconds"), s["name"], s["github"],
                          s["email"], full, link, url, result])
            logf.flush()
    verb = "" if a.go else "would be "
    print(f"\nRepos {verb}created: {counts['created']}, {verb}invited again: {counts['invited']}, "
          f"nothing to do: {counts['nothing']}, problems: {counts['problem']}"
          + (f"\nLog (with invite links for a mail merge): {log_path}" if a.go else ""))


if __name__ == "__main__":
    main()
