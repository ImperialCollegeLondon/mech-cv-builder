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
             "Each lecture covers a topic that engineering employers care about. "
             "**After each lecture, do three things:**", "",
             "1. **Show it on your CV.** Make sure your CV has a project or experience that shows this topic. "
             "If it hasn't, add one: a university project, a placement, a club, a part-time job, volunteering… "
             "they all count.",
             "2. **Give the details on your website.** Your CV only has room for a line or two. Add a page about "
             "that project (see [the guide, step 9](guide.md#add-pages-and-pictures)): what you did, how, and "
             "what happened.",
             "3. **Practise the interview question.** Interviewers pick something from your CV and ask you to "
             "tell them more. Prepare a 2-minute answer about your project using **STAR**, and say it out loud.",
             "",
             "## Overview", "",
             "| Week | Lecture | Topic |", "|---|---|---|"]
    for w in weeks:
        lines.append(f"| {w['n']} | {w['date']:%a %-d %b} | [{w['topic']}](#week-{w['n']}) |")
    for w in weeks:
        lines += ["", f"## Week {w['n']}: {w['topic']} {{#week-{w['n']}}}", "",
                  f"*Lecture: {w['date']:%A %-d %B %Y}*", ""]
        for one, many, items in (("Interview question", "Interview questions", w["questions"]),
                                 ("Self-study", "Self-study", w["self_study"])):
            if len(items) == 1:
                lines += [f"**{one}:** {items[0]}", ""]
            elif items:
                lines += [f"**{many}:**", ""] + [f"- {x}" for x in items] + [""]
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
    src, dest = (sys.argv[1:3] + ["site/topics.yml", "site/topics.md"][len(sys.argv[1:3]):])
    cohort, weeks = load_topics(src)
    open(dest, "w", encoding="utf-8").write(page(cohort, weeks))
    print(f"{dest}: {len(weeks)} weeks, cohort {cohort}")
