# Your Website: Setup and Publishing Guide

The site is a folder of plain text files. GitHub stores them and turns them into the website for free. Every time you add or change a file, the site rebuilds itself in about a minute.

---

## Part 1. One-time setup (about 15 minutes)

**1. Create a GitHub account**
Go to github.com/signup. The free plan is enough. Your username becomes part of the site address, so pick something professional. For example, the username `amaljoseph-research` gives you `https://amaljoseph-research.github.io`.

**2. Create the repository (the site's folder on GitHub)**
- Click the **+** at the top right, then **New repository**.
- Repository name: type your username followed by `.github.io`, exactly. For example `amaljoseph-research.github.io`.
- Choose **Public**. Leave every other box unticked.
- Click **Create repository**.

**3. Upload the site files**
- Unzip `amal-site.zip` on your computer.
- On the new repository page, click **uploading an existing file**.
- Open the unzipped `amal-site` folder, select everything inside it (including the folder named `.github`), and drag it all into the upload box.
- Click **Commit changes**.
- Check that a folder called `.github` now shows in the file list. If it is missing, click **Add file > Create new file**, type `.github/workflows/deploy.yml` as the name, paste in the contents of that file from your computer, and commit.

**4. Switch on GitHub Pages**
- In the repository, open **Settings > Pages**.
- Under **Build and deployment > Source**, choose **GitHub Actions**.

**5. Run the first build**
- Open the **Actions** tab. You will see a run called **Publish site**.
- If it shows a red cross (because it started before step 4), click it and press **Re-run all jobs**.
- A green tick means the site is live. Open `https://YOUR-USERNAME.github.io`.

**6. Tell the site its own address**
- Open `site.yml`, click the pencil icon, and fill in the url line, for example:
  `url: "https://amaljoseph-research.github.io"`
- Click **Commit changes**. This turns on the sitemap that Google uses to find your pages.

---

## Part 2. Publishing a new article (works from a phone browser too)

1. In the repository, open the folder `content` then `articles`.
2. Open `_template.md` and copy all of it.
3. Go back to the `articles` folder and click **Add file > Create new file**.
4. Name the file with the date and a few words, ending in `.md`, for example:
   `2026-12-20-india-maldives-reset.md`
   (The words after the date become the web address of the article.)
5. Paste the template, then fill in the details at the top:
   - `title`, optional `subtitle`, `date` (in the form 2026-12-20), `topic`, `summary`
   - delete the line `draft: true`
6. Replace the instructions below the second `---` with your article. Leave an empty line between paragraphs. Put `## ` in front of a section heading.
7. Click **Commit changes**. The article is live in a minute or two.

**To edit an article:** open the file, click the pencil icon, make the change, commit.
**To take an article down:** open the file, click the **...** menu, choose **Delete file**, commit.
**To save a draft without publishing:** keep the line `draft: true` at the top.

---

## Part 3. Adding a new report

1. Upload the PDF to Google Drive and set sharing to **Anyone with the link**.
2. Copy the long code in the Drive link between `/d/` and `/view`.
3. In `content/reports`, copy `_template.md` into a new file named like `2026-12-report-short-title.md`.
4. Fill in title, subtitle, date (2026-12), pages, topic, summary, and paste the code into `pdf_drive_id`. Delete `draft: true`.
5. Commit. The report page shows the summary, a download button, and the full PDF readable on the page.

---

## Part 4. When you want Claude to publish for you

Send the article (text, Word file or PDF) and say where it should go. Claude prepares the file in the right format. If you are signed in to GitHub in Chrome, Claude can commit it for you there. You sign in yourself; Claude never handles your password.

---

## Part 5. Your own domain (later)

When you buy a domain (for example a `.in` or `.com` with your name):
1. Put it in `site.yml` on the `custom_domain` line, and update the `url` line to match.
2. Follow GitHub's guide to point the domain at your site:
   https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site
3. In **Settings > Pages**, enter the domain and tick **Enforce HTTPS** once it is offered.

---

## Part 6. Getting found

- Add the site to Google Search Console (search.google.com/search-console) and submit `https://YOUR-ADDRESS/sitemap.xml`.
- Put the site address on your LinkedIn profile, resume and email signature.
- Share each new piece on LinkedIn with a link back to the site, not just the PDF.

---

## What is in the folder

| Path | What it is |
|---|---|
| `content/articles/` | One file per article |
| `content/reports/` | One file per report |
| `content/pages/about.md`, `contact.md` | The About and Contact pages |
| `site.yml` | Site name, description, email, LinkedIn, address |
| `templates/`, `static/` | Page layouts and design. No need to touch these. |
| `build.py`, `.github/` | The machinery that builds the site. No need to touch these. |
