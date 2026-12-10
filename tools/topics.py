#!/usr/bin/env python3
"""Weekly topics: read site/topics.yml, and write the Weekly topics page (site/topics.md).

  python3 tools/topics.py site/topics.yml site/topics.md

Also imported by the staff dashboard (load_topics) to show one column per topic week.
"""
import datetime as dt
import sys


def load_topics(path):
    """Returns (cohort, [{"n", "date", "end", "topic", "task"}, ...]). Each week ends the day before the next."""
    import yaml
    data = yaml.safe_load(open(path, encoding="utf-8"))
    weeks = sorted(data.get("weeks", []), key=lambda w: str(w["date"]))
    out = []
    for i, w in enumerate(weeks):
        start = dt.date.fromisoformat(str(w["date"]))
        end = (dt.date.fromisoformat(str(weeks[i + 1]["date"])) if i + 1 < len(weeks)
               else start + dt.timedelta(days=7)) - dt.timedelta(days=1)
        out.append({"n": i + 1, "date": start, "end": end, "topic": str(w["topic"]),
                    "task": str(w.get("task", "")).strip()})
    return str(data.get("cohort", "")), out


def page(cohort, weeks):
    lines = ["# Weekly topics", "",
             "After each lecture, update your CV with what you've learned. Small changes every week "
             "are better than a big rewrite at the end.", "",
             "| Week | Lecture | Topic | On your CV this week |", "|---|---|---|---|"]
    for w in weeks:
        task = w["task"].replace("|", "\\|")
        lines.append(f"| {w['n']} | {w['date']:%a %-d %b} | **{w['topic']}** | {task} |")
    lines += ["", "Stuck? See the [student guide](guide.md), or ask Copilot for ideas "
                  "(step 7 of the guide). Then check every word yourself."]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    src, dest = (sys.argv[1:3] + ["site/topics.yml", "site/topics.md"][len(sys.argv[1:3]):])
    cohort, weeks = load_topics(src)
    open(dest, "w", encoding="utf-8").write(page(cohort, weeks))
    print(f"{dest}: {len(weeks)} weeks, cohort {cohort}")
