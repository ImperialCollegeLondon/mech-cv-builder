#!/usr/bin/env python3
"""Weekly topics: read site/topics.yml, and write the Weekly topics page (site/topics.md).

  python3 tools/topics.py site/topics.yml site/topics.md

Also imported by the staff dashboard (load_topics) to show one column per topic week.
"""
import datetime as dt
import sys


def as_list(v):
    """A YAML value that may be missing, one item, or a list -> list of strings."""
    return [str(x).strip() for x in (v if isinstance(v, list) else [v] if v else [])]


def load_topics(path):
    """Returns (cohort, [{"n", "date", "end", "topic", "questions"}, ...]). Each week ends the day before the next."""
    import yaml
    data = yaml.safe_load(open(path, encoding="utf-8"))
    weeks = sorted(data.get("weeks", []), key=lambda w: str(w["date"]))
    out = []
    for i, w in enumerate(weeks):
        start = dt.date.fromisoformat(str(w["date"]))
        end = (dt.date.fromisoformat(str(weeks[i + 1]["date"])) if i + 1 < len(weeks)
               else start + dt.timedelta(days=7)) - dt.timedelta(days=1)
        out.append({"n": i + 1, "date": start, "end": end, "topic": str(w["topic"]),
                    "questions": as_list(w.get("question")), "self_study": as_list(w.get("self_study"))})
    return str(data.get("cohort", "")), out


def page(cohort, weeks):
    lines = ["# Weekly topics", "",
             "Each activity covers a topic that engineering employers care about. "
             "**After each activity, do three things:**", "",
             "1. **Show it on your CV.** Make sure your CV has a project or experience that shows this topic. "
             "If it hasn't, add one: a university project, a placement, a club, a part-time job, volunteering… "
             "they all count.",
             "2. **Give the details on your website.** Your CV only has room for a line or two. Add a page about "
             "that project (see [the guide, step 9](guide.md#add-pages-and-pictures)): what you did, how, and "
             "what happened.",
             "3. **Practise the interview question.** Interviewers pick something from your CV and ask you to "
             "tell them more. Prepare a 2-minute answer about your project using **STAR**, and say it out loud.",
             "",
             "| Activity | Topic | Self-study | Interview question to practise |",
             "|------|----------|------------------------------|------------------------------|"]
    for w in weeks:
        cells = ["<br><br>".join(x.replace("|", "\\|").replace("\n", "<br>") for x in items) for items in (w["self_study"], w["questions"])]
        lines.append(f"| {w['date']:%-d %b} | **{w['topic']}** | {cells[0]} | {cells[1]} |")
    lines += ["",
              "## Answering with STAR", "",
              "- **Situation:** where and when? Set the scene in a sentence or two.",
              "- **Task:** what needed doing, and what was your part?",
              "- **Action:** what did *you* do? Most of your answer goes here. Say \"I\", not \"we\".",
              "- **Result:** what happened? Use numbers if you can. What did you learn?", "",
              "## Practise with Copilot", "",
              "Open your repository, click the **Copilot** icon and paste in:", "",
              "> Act as an interviewer for a graduate mechanical engineering job. Ask me this question: "
              "\"[the question]\". Wait for my answer. Then give me feedback using the STAR method, and ask me "
              "one follow-up question.", "",
              "Then type your answer as you would say it. Better still, also practise out loud with a friend.", ""]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    import yaml
    src, dest = (sys.argv[1:3] + ["site/topics.yml", "site/topics.md"][len(sys.argv[1:3]):])
    try:
        cohort, weeks = load_topics(src)
    except yaml.YAMLError as e:
        mark = getattr(e, "problem_mark", None)
        where = f" near line {mark.line + 1}" if mark else ""
        print(f"::error::Problem in {src}{where}: {getattr(e, 'problem', e)}.\n"
              "Tip: if a line contains a colon followed by a space (e.g. 'videos: ...'), "
              "put the whole text in \"double quotes\".")
        sys.exit(1)
    open(dest, "w", encoding="utf-8").write(page(cohort, weeks))
    print(f"{dest}: {len(weeks)} weeks, cohort {cohort}")
