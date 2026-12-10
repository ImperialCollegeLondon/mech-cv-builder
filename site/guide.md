# Student guide

Everything happens in your web browser. You don't need to install anything.

## 1. Create a GitHub account (we'll do this together in class)

1. Go to [github.com/signup](https://github.com/signup).
2. Use an email address you'll keep after you graduate. You can add your Imperial email later.
3. Choose a **professional username**, e.g. `alexexample` or `alex-example`. Employers may see it.
4. Verify your email address when GitHub sends you a code.

Tip: add your Imperial email to your account (**Settings → Emails**). Then you can apply for the free [GitHub Student Developer Pack](https://education.github.com/pack).

## 2. Link your account to Imperial

1. Go to [github.com/orgs/ImperialCollegeLondon/sso](https://github.com/orgs/ImperialCollegeLondon/sso).
2. Sign in with your usual Imperial login.

You may be asked to do this again from time to time. It's normal.

## 3. Tell us your GitHub username

Fill in the form your lecturer gives you, with your name as you'd like it on your CV and your GitHub username.

## 4. Accept your invitation

A day or two later you'll get an email from GitHub inviting you to a repository called something like `alex-example-cv`. Click **View invitation**, then **Accept invitation**.

You can also find it at [github.com/notifications](https://github.com/notifications).

## 5. Edit your CV

1. Open your repository and click **`cv.md`**.
2. Click the **pencil ✏️** (top right of the file).
3. Replace the example text with your own. The notes in the file explain how.
4. Click **Commit changes…**, then **Commit changes** again.

About a minute later your PDF and website are updated.

The basics of the format:

```
# Your Name                         <- your name, once, at the top
## Education                        <- a section
### MEng Mechanical Engineering     <- an entry
*October 2025 – June 2029*          <- dates for the entry, in *stars*
- A bullet point
**bold**  *italic*  [a link](https://example.com)
```

## 6. See your website and PDF

- Your website link is on your repository page, under **About** on the right.
- Click **Download PDF** on your website.
- At first your website is **private**: only you and the module staff can see it.

## 7. Read your feedback

Every time you commit, your CV is checked automatically: length, leftover example text, missing images and so on.

1. Click the ✅ or ❌ next to your latest commit (or the **Actions** tab).
2. Click the latest run, then scroll down to **CV feedback**.

A red ❌ means the build failed. Usually it's your last change: look at it again, or undo it. If you're stuck, ask in class.

## 8. Go further

- **Change the design:** edit the first line of `cv.md`, e.g. `<!-- theme: modern -->`. See the [themes](themes.md).
- **Add pages:** any new `.md` file becomes a page on your website, linked from the menu. Use them to show projects, work experience, a portfolio… whatever helps you. Click **Add file → Create new file**, call it e.g. `formula-student.md`, and start it with `# Formula Student`.
- **Add pictures:** open the `images` folder, click **Add file → Upload files**. Then show a picture with `![What it shows](images/my-picture.jpg)`.
- **Make your own design:** see [Make your own theme](https://github.com/ImperialCollegeLondon/mech-cv-builder#make-your-own-theme). Good ones can be shared with everyone.

## 9. Make your website public (when you're ready)

In your repository: **Settings → Pages → Visibility → Public**. Your files stay private. Only the website becomes public, so you can put its link on LinkedIn or in applications.
