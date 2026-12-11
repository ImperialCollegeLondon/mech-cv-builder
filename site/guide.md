# Student guide

Everything happens in your web browser. You don't need to install anything.

## 1. Create a GitHub account (we'll do this together in class)

1. Go to [github.com/signup](https://github.com/signup).
2. Use an email address you'll keep after you graduate. You can add your Imperial email later.
3. Choose a **professional username**, e.g. `alexexample` or `alex-example`. Employers may see it.
4. Verify your email address when GitHub sends you a code.

Tip: add your Imperial email to your account (**Settings → Emails**). Then you can apply for the free [GitHub Student Developer Pack](https://education.github.com/pack).

## 2. Tell us your GitHub username

Fill in this form. Sign in with your Imperial account if asked.

**[Open the form in a new tab](https://forms.cloud.microsoft/Pages/ResponsePage.aspx?id=B3WJK4zudUWDC0-CZ8PTBxVHWEVn8ilBnIwsKLgAKmBURDVFNzk0SFJIRUNZQ000MDBBWUozSUxDQi4u)** if it doesn't show below.

<iframe src="https://forms.cloud.microsoft/Pages/ResponsePage.aspx?id=B3WJK4zudUWDC0-CZ8PTBxVHWEVn8ilBnIwsKLgAKmBURDVFNzk0SFJIRUNZQ000MDBBWUozSUxDQi4u&embed=true" title="CV repository sign-up form" style="width:100%; height:640px; border:1px solid #ddd; border-radius:6px;" allowfullscreen></iframe>

## 3. Accept your invitation

We'll create your CV repository, usually during the class, and GitHub will send you an invitation. Accept it **within 7 days**: invitations expire.

The quickest way is to go straight to it. Use your name as you gave it in the form, in lower case, with hyphens and no accents:

`https://github.com/ImperialCollegeLondon/your-name-cv/invitations`

For example, Lewis Hamilton → `github.com/ImperialCollegeLondon/lewis-hamilton-cv/invitations`. Click **Accept invitation**.

Or look for the email from GitHub ("…invited you to collaborate"). Check your junk folder too.

Can't find it, or it expired? Tell us in class and we'll send a new one.

## 4. Edit your CV

1. Open your repository and click **`cv.md`**.
2. Click the **pencil ✏️** (top right of the file).
3. Replace the example text with your own. The notes in the file explain how.
4. Click **Commit changes…**, then **Commit changes** again.

About a minute later your PDF and website are updated.

**Every week:** after each lecture, update your CV with what you've learned. See the [weekly topics](topics.md).

The basics of the format:

```
# Your Name                         <- your name, once, at the top
## Education                        <- a section
### MEng Mechanical Engineering     <- an entry
*October 2025 – June 2029*          <- dates for the entry, in *stars*
- A bullet point
**bold**  *italic*  [a link](https://example.com)
```

## 5. See your website and PDF

- Your website link is on your repository page, under **About** on the right.
- Click **Download PDF** on your website.
- At first your website is **private**: only you and the module staff can see it.

## 6. Read your feedback

Every time you commit, your CV is checked automatically: length (up to 3 pages for your master CV, 2 for a tailored one), leftover example text, missing images and so on.

1. Click the ✅ or ❌ next to your latest commit (or the **Actions** tab).
2. Click the latest run, then scroll down to **CV feedback**.

A red ❌ means the build failed. Usually it's your last change: look at it again, or undo it. If you're stuck, ask in class.

## 7. Get help from GitHub Copilot

GitHub has an AI assistant, **Copilot**, built in. It can draft and improve your CV with you. As a student it's free: get the [GitHub Student Developer Pack](https://education.github.com/pack) (see step 1). There's also a free version with a monthly limit.

**How:** open `cv.md` in your repository, then click the **Copilot** icon at the top of the page and ask in plain English. Copy the suggestions you like into your file (pencil ✏️), then commit as usual.

**Things to ask:**

- "Rewrite the bullet points in my Experience section to start with strong action verbs, and keep them to one line each."
- "Check cv.md for spelling, grammar and consistent date formats."
- "I'm applying for a summer placement in aerospace design. What should I emphasise or cut?"
- "Here are my notes about my Formula Student work: … Turn them into a project page in the same Markdown style as cv.md."
- "My CV is 3 pages. Suggest what to shorten to get it to 2."
- "My build failed with this message: … What's wrong in cv.md?"
- "How do I add a picture with a caption to a page?"

**Your responsibility:**

- **Check every word.** Copilot can invent things that sound good but aren't true. Never let it add skills, grades or experience you don't have: an interviewer will ask you about them.
- **Keep your own voice.** Employers read a lot of AI-written CVs. Make the final version sound like you.
- **Don't paste in other people's personal details**, or anything confidential from a placement.

## 8. Tailor your CV for each job

Your `cv.md` is your **master CV**: everything you've done (up to 3 pages). Employers want a short CV that fits *their* job. So for each application, make a **tailored CV** of 2 pages at most, drawn from your master.

1. Open the `applications` folder in your repository and click **Add file → Create new file**.
2. Type a folder and file name, e.g. `rolls-royce-graduate-design/job.md`, and paste in the job advert. Commit.
3. Ask Copilot (step 7): *"Using my cv.md and applications/rolls-royce-graduate-design/job.md, write a tailored 2-page CV as applications/rolls-royce-graduate-design/cv.md. Use only facts from my master CV."*
4. Create `cv.md` in the same folder with the result, check every word, and commit.

About a minute later your tailored PDF appears in that folder, ready to send.

- **Private:** nothing in `applications` ever appears on your website.
- **Feedback** for each tailored CV: length, anything that **isn't in your master CV** (check it's true, then add it to your master too), and important words from the job advert that your CV doesn't mention.
- Keep the folder after you apply. It's exactly what you sent, so read it again before an interview.

## 9. Go further

- **Change the design:** edit the first line of `cv.md`, e.g. `<!-- theme: modern -->`. See the [themes](themes.md).
- **Add pages:** any new `.md` file becomes a page on your website, linked from the menu. Use them to show projects, work experience, a portfolio… whatever helps you. Click **Add file → Create new file**, call it e.g. `formula-student.md`, and start it with `# Formula Student`.
- **Add pictures:** open the `images` folder, click **Add file → Upload files**. Then show a picture with `![What it shows](images/my-picture.jpg)`.
- **Make your own design:** see [Make your own theme](https://github.com/ImperialCollegeLondon/mech-cv-builder#make-your-own-theme). Good ones can be shared with everyone.

## 10. Make your website public (when you're ready)

In your repository: **Settings → Pages → Visibility → Public**. Your files stay private. Only the website becomes public, so you can put its link on LinkedIn or in applications.
