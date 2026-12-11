# Student guide

Everything you need, in one place. Everything happens in your web browser: you don't need to install anything.

## Contents

**Getting started**

1. [Create a GitHub account](#create-a-github-account)
2. [Tell us your GitHub username](#tell-us-your-github-username)
3. [Accept your invitation](#accept-your-invitation)

**Your CV**

4. [Edit your CV](#edit-your-cv)
5. [See your website and PDF](#see-your-website-and-pdf)
6. [Read your feedback](#read-your-feedback)
7. [Get help from GitHub Copilot](#get-help-from-github-copilot)

**Every week**

8. [Weekly topics](#every-week-weekly-topics)

**Going further**

9. [Add pages and pictures](#add-pages-and-pictures)
10. [Tailor your CV for each job](#tailor-your-cv-for-each-job)
11. [Change the design](#change-the-design)
12. [Make your website public](#make-your-website-public)

## 1. Create a GitHub account

We'll do this together in class.

1. Go to [github.com/signup](https://github.com/signup).
2. Use an email address you'll keep after you graduate. You can add your Imperial email later.
3. Choose a **professional username**, e.g. `alexexample` or `alex-example`. Employers may see it.
4. Verify your email address when GitHub sends you a code.

Tip: add your Imperial email to your account (**Settings → Emails**). Then you can apply for the free [GitHub Student Developer Pack](https://education.github.com/pack), which includes Copilot (step 7).

## 2. Tell us your GitHub username

Fill in this form. Sign in with your Imperial account if asked.

**[Open the form in a new tab](https://forms.cloud.microsoft/Pages/ResponsePage.aspx?id=B3WJK4zudUWDC0-CZ8PTBxVHWEVn8ilBnIwsKLgAKmBURDVFNzk0SFJIRUNZQ000MDBBWUozSUxDQi4u)** if it doesn't show below.

<iframe src="https://forms.cloud.microsoft/Pages/ResponsePage.aspx?id=B3WJK4zudUWDC0-CZ8PTBxVHWEVn8ilBnIwsKLgAKmBURDVFNzk0SFJIRUNZQ000MDBBWUozSUxDQi4u&embed=true" title="CV repository sign-up form" style="width:100%; height:640px; border:1px solid #ddd; border-radius:6px;" allowfullscreen></iframe>

## 3. Accept your invitation

We'll create your CV repository, usually during the class, and GitHub will send you an invitation. Accept it **within 7 days**: invitations expire.

The quickest way is to go straight to it. Use your name as you gave it in the form, in lower case, with hyphens and no accents:

`https://github.com/ImperialCollegeLondon/your-name-cv/invitations`

For example, Lewis Hamilton → `github.com/ImperialCollegeLondon/lewis-hamilton-cv/invitations`. Click **Accept invitation**.

Or look for the email from GitHub ("…invited you to collaborate"). Check your junk folder too. Can't find it, or it expired? Tell us in class and we'll send a new one.

## 4. Edit your CV

Your CV is the file **`cv.md`** in your repository. It's your **master CV**: everything relevant you've done, up to 3 pages. (For each job you apply for, you'll make a shorter one: see step 10.)

1. Open your repository and click **`cv.md`**.
2. Click the **pencil ✏️** (top right of the file).
3. Replace the example text with your own. The notes in the file explain how. Use **Preview** to check how it looks.
4. Click **Commit changes…**, then **Commit changes** again.

About a minute later your PDF and website are updated.

The format:

```
<!-- theme: classic -->             <- the design (step 11). Keep this line.
# Your Name                         <- your name, once, at the top
London · you@example.com · ...      <- your contact details
## Education                        <- a section
### MEng Mechanical Engineering     <- an entry (a degree, job, project...)
*October 2025 – June 2029*          <- its dates, in *stars*, on the next line
- A bullet point
**bold**  *italic*  [a link](https://example.com)
<!-- a note to yourself -->         <- never appears on your CV
```

**What's what in your repository:**

| File or folder | What it is |
|---|---|
| `cv.md` | Your master CV |
| `wind-turbine.md` | An **example** extra web page. Rewrite it about your own project, or delete it (step 9). |
| `images` | Your pictures (step 9) |
| `applications` | Your tailored CVs, one folder per job (step 10) |
| `.github`, `.cv`, `README.md` | Make the build work. **Please leave them alone.** |

## 5. See your website and PDF

- Your website link is on your repository page, under **About** on the right.
- Click **Download PDF** on your website.
- At first your website is **private**: only you and the module staff can see it (step 12 makes it public).

## 6. Read your feedback

Every time you commit, your CV is checked automatically.

1. In your repository, click the **Actions** tab (top of the page).
2. Click the latest run, at the top of the list.
3. Scroll down to the **CV feedback** box.

Tip: bookmark your repository's Actions page, e.g. `github.com/ImperialCollegeLondon/your-name-cv/actions`.

It tells you about, for example:

- length: up to 3 pages for your master CV, 2 for a tailored CV
- example text still in your CV, or the example page still unchanged
- empty sections, a missing email address
- pictures that can't be found or can't go in a PDF
- links to pages that don't exist
- for tailored CVs: anything that isn't in your master CV, and words from the job advert you haven't covered

A red ❌ means the build failed. Usually it's your last change: look at it again, or undo it. If you're stuck, ask in class.

## 7. Get help from GitHub Copilot

GitHub has an AI assistant, **Copilot**, built in. It can draft and improve your CV with you. As a student it's free with the [GitHub Student Developer Pack](https://education.github.com/pack). There's also a free version with a monthly limit.

**How:** open a file in your repository (e.g. `cv.md`), click the **Copilot** icon at the top of the page, and ask in plain English. Copy the suggestions you like into your file (pencil ✏️), then commit as usual. Copilot already knows how your repository works.

**Things to ask:**

- "Rewrite the bullet points in my Experience section to start with strong action verbs, and keep them to one line each."
- "Check cv.md for spelling, grammar and consistent date formats."
- "Here are my notes about my Formula Student work: … Turn them into a project page in the same style as cv.md."
- "My CV is 4 pages. Suggest what to shorten to get it to 3."
- "My build failed with this message: … What's wrong in cv.md?"
- "Act as an interviewer for a graduate engineering job…" (see [weekly topics](topics.md))

**Your responsibility:**

- **Check every word.** Copilot can invent things that sound good but aren't true. Never let it add skills, grades or experience you don't have: an interviewer will ask you about them.
- **Keep your own voice.** Employers read a lot of AI-written CVs. Make the final version sound like you.
- **Don't paste in other people's personal details**, or anything confidential from a placement.

## 8. Every week: weekly topics

Each week's activity covers a topic that engineering employers care about, such as decisions, quality, EDI or teamwork. After each activity:

1. **Make sure a project on your CV shows that topic.** Add one if needed.
2. **Give the details on a page** of your website (step 9).
3. **Practise the interview question** for that topic.

See **[Weekly topics](topics.md)** for the topics, dates and questions.

## 9. Add pages and pictures

Your CV is short. Your website can say more: about a project, a placement, your Formula Student work, a portfolio… whatever helps you. These pages are on your website only, not in your PDF.

**Add a page:**

1. On your repository page, click **Add file → Create new file**.
2. Name it, e.g. `formula-student.md` (lower case, hyphens, ending in `.md`).
3. Start it with a title line, `# Formula Student`, then write in the same format as your CV.
4. Commit. The page appears in your website's menu automatically.

To link to it from your CV: `[more about Formula Student](formula-student.md)`. On the website it's a link; in the PDF it's plain text.

**`wind-turbine.md` is an example page.** Rewrite it about one of your own projects (and rename it: click ✏️ and change the name at the top), or delete it (**⋯ → Delete file**). The feedback reminds you until you do.

**Add a picture:**

1. Open the `images` folder and click **Add file → Upload files**.
2. Use JPG or PNG files under 2 MB, with simple names: lower case, no spaces, e.g. `wind-tunnel-test.jpg`. iPhone HEIC photos won't work in the PDF: convert them to JPG first.
3. Show it in a page or your CV with `![What it shows](images/wind-tunnel-test.jpg)`.

Use project photos and drawings. UK CVs don't usually include a photo of you.

## 10. Tailor your CV for each job

Employers want a short CV that fits *their* job. So for each job you apply for, make a **tailored CV** (2 pages at most), drawn from your master CV.

**Where:** tailored CVs go in the folder called **`applications`**: that name is fixed, and it's already in your repository. Inside it, make **one folder per job**. You choose that folder's name, e.g. `rolls-royce-graduate-design` or `arup-summer-2027`. Each job folder holds:

| File | What it is |
|---|---|
| `job.md` | The job advert, pasted in |
| `cv.md` | Your tailored CV, in the same format as your master CV |
| `Your-Name-CV.pdf` | Made for you automatically: the PDF to send |

**How:**

1. Open the `applications` folder and click **Add file → Create new file**.
2. Type the job folder's name, a `/`, then `job.md`. For example: `rolls-royce-graduate-design/job.md`. Typing the `/` creates the folder.
3. Paste the job advert in, and commit.
4. Ask Copilot: *"Using my cv.md and applications/rolls-royce-graduate-design/job.md, write a tailored 2-page CV as applications/rolls-royce-graduate-design/cv.md. Use only facts from my master CV."* Or do it yourself: copy your master CV and cut it down.
5. In the same job folder, **Add file → Create new file**, name it `cv.md`, paste in the tailored CV, check every word, and commit.

About a minute later your tailored PDF appears in the job folder. Click it to view it, then use the download button.

- **Private:** nothing in `applications` ever appears on your website.
- **Feedback** (step 6) checks the length, warns about anything **that isn't in your master CV** (check it's true, then add it to your master too), and lists important words from the job advert that your CV doesn't mention.
- **Keep the folder** after you apply. It's exactly what you sent, so read it again before an interview.
- A tailored CV uses the same design as your master CV. To use a different one, start the tailored `cv.md` with e.g. `<!-- theme: modern -->`.

## 11. Change the design

Change the first line of `cv.md` to `<!-- theme: classic -->`, `<!-- theme: modern -->` or `<!-- theme: minimal -->`. See them all on the [themes](themes.md) page. The design changes both your PDF and your website.

**Make your own design** (for the keen):

1. In your repository, create a folder `themes/my-theme/` (**Add file → Create new file**, type `themes/my-theme/style.css`).
2. Copy into it the two files from one of the [built-in themes](https://github.com/ImperialCollegeLondon/mech-cv-builder/tree/main/themes): `cv.typ` (the PDF layout) and `style.css` (the website style).
3. Edit them, and set `<!-- theme: my-theme -->` in `cv.md`.
4. Proud of it? Ask us about sharing it with everyone.

## 12. Make your website public

When you're happy with it: in your repository, **Settings → Pages → Visibility → Public**. Your files stay private: only the website becomes public, so you can put its link on LinkedIn or in applications. Your tailored CVs (step 10) are never on the website.
