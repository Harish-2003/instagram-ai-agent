# Instagram AI Agent

Create branded **1080 × 1350** Instagram carousels from Groq-generated educational content using HTML/CSS and Playwright. No Gemini, Cloudinary, HyperFrames, or paid image-generation API.

## Windows setup

```powershell
git clone https://github.com/Harish-2003/instagram-ai-agent.git
cd instagram-ai-agent
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m playwright install chromium
python main.py --demo
```

Five JPEG images and their `post.json` manifest appear under `output/post-*/`. A deployable static website bundle appears under `site/`. Demo mode makes **zero external API calls**.

To generate fresh educational content, copy `.env.example` to `.env`, set `GROQ_API_KEY` and run `python main.py`. Optional: `python main.py --topic "Python generators"`.

Run tests with `python -m unittest discover -s tests -v`.

## Daily GitHub Actions (safe preview by default)

The [Daily Instagram carousel workflow](.github/workflows/generate.yml) is scheduled at approximately **08:00 IST** and can be triggered manually from the Actions tab. It renders five JPEGs and stores them in a downloadable `generated-carousel` artifact for seven days. Scheduled runs do not publish until `ENABLE_DAILY_PUBLISH=true`.

Add `GROQ_API_KEY` to GitHub **Settings → Secrets and variables → Actions → New repository secret**. Without that secret, the workflow produces the fixed Redis demo rather than live AI content. The schedule can be delayed; GitHub does not guarantee on-the-minute execution.

**Nothing is published to Instagram by default.**

## Safely test GitHub Pages first

1. In **Settings → Pages → Build and deployment**, select **GitHub Actions** as the Source.
2. Open the **Daily Instagram carousel** workflow in **Actions** and click **Run workflow** using the `main` branch.
3. Leave the **publish** checkbox **unchecked**. This runs tests, generates a Groq carousel and deploys the images to GitHub Pages, but does **not** post anything to Instagram.
4. Inspect the preview under `https://harish-2003.github.io/instagram-ai-agent/posts/<run-slug>/slide_01.jpg`, using the actual slug listed in the workflow artifact. The job also provides a 7-day downloadable `generated-carousel` artifact.

## Enable a single Instagram test post

1. Confirm your Meta **Unified Login** professional account permits `instagram_content_publish` and has the correct system-user token for the Facebook Graph API.
2. Add GitHub secrets `GROQ_API_KEY`, `INSTAGRAM_ACCESS_TOKEN`, and `INSTAGRAM_USER_ID`.
3. Under **Settings → Secrets and variables → Actions → Variables**, set `ENABLE_INSTAGRAM_PUBLISH` to `true`.
4. Manually run **Daily Instagram carousel**, this time **checking** the **publish** checkbox. Inspect the result on the Instagram account.
5. `ENABLE_INSTAGRAM_PUBLISH` only authorizes manual test posts; it does not enable unattended daily publishing.

## Enable unattended daily posts

Only after the single-post test succeeds, add the repository variable `ENABLE_DAILY_PUBLISH=true`. The 08:00 IST scheduled workflow will then generate, deploy, and publish each day. Remove or set this variable to `false` to stop automatic posting. If you wish to block manual test posts too, set `ENABLE_INSTAGRAM_PUBLISH=false`.

The workflow publishes its generated images temporarily via GitHub Pages, verifies that their public HTTPS URLs return the exact JPEG bytes, then uses the official Instagram API. After success, it commits `data/history.json` to rotate topics and prevent routine same-day duplicates.

## Limitations and safety

- Instagram's official photo-carousel publishing API does **not** support attaching music from Instagram's native music library.
- **No live Instagram publishing test** can occur until the user provides the Meta credentials and account authorization.
- API tiers have quotas. Instagram access tokens can expire and need maintenance/refresh for reliable unattended publishing.
- If the Instagram post succeeds but recording history fails, manually check the account before rerunning to prevent duplicates.
- GitHub Pages keeps only the most recently deployed carousel; generated output is also stored as a seven-day Actions artifact.
- AI text is escaped by a fixed Jinja2 template rather than interpreted as executable HTML or JavaScript.
- Invalid content or text overflow stops rendering instead of posting broken images.
- `.env`, `output/` and `site/` are ignored; never commit secrets.

## Code layout

| File | Purpose |
|---|---|
| `insta_agent/content.py` | Groq content generation and validation |
| `insta_agent/history.py` | Topic rotation and publishing history |
| `insta_agent/renderer.py` | HTML to Instagram JPEG rendering |
| `templates/slide.html` | Branded reusable design |
| `insta_agent/hosting.py` | GitHub Pages image bundles |
| `insta_agent/instagram.py` | Instagram API client |
| `main.py` | Generate images and caption |
| `publish.py` | Verify hosted JPEGs then publish |
| `tests/` | Unit and rendering tests |



## Daily hiring carousels from AI-Job-Hunter

The Instagram agent now supports two modes: `concepts` (existing Groq education posts) and `jobs` (actual employer listings from the [AI Job Hunter](https://github.com/Harish-2003/AI-Job-Hunter) repository).

The Job Hunter runs at approximately **07:00 IST**, checks configured public ATS boards and exports up to 30 *newly discovered* listings to `data/instagram_jobs.json`. Each record includes the actual company, title, location, mentioned experience, skill keywords and application URL. Job posts do **not** use Groq to invent employment details.

The Instagram workflow runs at approximately **08:00 IST** and, in jobs mode, pulls that public JSON feed, validates freshness (36-hour maximum), requires at least nine verified, not-previously-posted listings, and renders **10 slides**:
1. A **Today's Job Openings** cover with the current India date.
2. **Nine actual job cards** (slides 2–10), showing the employer, role, location, experience and known skills.

The cover and the final job slide point viewers to the clickable job directory in the profile website. Educational `concepts` posts retain their existing **five-slide** layout.

The Pages homepage becomes a directory of clickable employer application links. **Put `https://harish-2003.github.io/instagram-ai-agent/` in the Instagram profile website field** so the "link in bio" call-to-action is accurate.

### Safe test

1. Manually run **AI Job Hunter** in the source repository to create `data/instagram_jobs.json`. That run also sends Telegram messages normally; source repository actions are independent from Instagram.
2. Manually run **Daily Instagram carousel** in this repository with **Content for this run = jobs**, **Publish carousel to Instagram = unchecked**.
3. Inspect the rendered slides and the Pages homepage.
4. Once happy, run again with **Content = jobs** and **Publish = checked** to make one real Instagram post.
5. For future scheduled runs, set the repository variable **`CONTENT_MODE=jobs`**. Leave **`ENABLE_DAILY_PUBLISH`** unset until the one-time test succeeds. With `ENABLE_DAILY_PUBLISH=true`, the workflow publishes at approximately 08:00 IST.

If the feed is missing, stale, or there are fewer than nine unposted validated listings, generation stops rather than publishing invented or potentially outdated jobs. GitHub Actions schedules may run late. The generator consumes the current active-jobs feed and excludes jobs already posted by this Instagram agent; previously notified Telegram jobs can still appear in the feed. Some days may not have nine fresh listings, so job-mode generation safely skips publishing rather than repeating roles.

To return to programming concepts, set `CONTENT_MODE=concepts`. No additional AI API keys are required for jobs mode.


### Multiple job carousels on the same day

Job-mode publishing is **not limited to one post per calendar day**. Every run checks the nine job IDs in its carousel against **all previously published Instagram job IDs** in `data/history.json`. If all nine are new, another jobs carousel can publish even when a previous jobs carousel was published earlier that day. If **any** job ID was previously published, the entire carousel is skipped rather than showing duplicate vacancies. The job generator itself filters out previously posted IDs before selecting nine openings.

The automatic schedule remains **08:00 IST once daily**, but manual **Content = jobs, Publish = checked** workflow runs can publish additional nonduplicate carousels. Scheduled publishing still requires `ENABLE_DAILY_PUBLISH=true`, and manual posting still requires `ENABLE_INSTAGRAM_PUBLISH=true`. Concept-mode posts may also publish multiple times per day, provided the topic has never been published before. If there are fewer than nine currently unposted jobs in the source feed, the generator does not invent or reuse vacancies.

### GitHub Pages deployment retries

The Pages deploy job uploads the already generated website only once, using an artifact name unique to each workflow run attempt. Because GitHub occasionally accepts the deployment and then reports a transient failure, the job retries the Pages deploy operation up to **three times**, waiting 20 seconds after the first failure and 40 seconds after the second. A successful attempt skips later retries. If all three fail, the deploy job fails and the downstream Instagram publish job is **not started**. Publishing is **never enabled automatically** by this retry change. For a safe manual verification, select **Content = jobs** and leave **Publish carousel to Instagram** unchecked.


## Daily DSA Reels — same Instagram credentials

The independent [Daily Instagram DSA Reels workflow](.github/workflows/reels.yml) generates up to three animated English DSA reels at **07:00 IST**, with the question-first Blender format, original music, captions, and an offline voice fallback. The renderer and tests live in `dsa_reels/`. These are separate from the existing job-carousel workflows (08:00, 16:00, 22:00 IST).

No additional secrets or variables are needed:
- `INSTAGRAM_ACCESS_TOKEN` and `INSTAGRAM_USER_ID`: the existing repository secrets.
- `ENABLE_INSTAGRAM_PUBLISH=true`: permits a manual run with **publish_reels** checked.
- `ENABLE_DAILY_PUBLISH=true`: permits scheduled Reels as well as the existing scheduled carousels.

For a preview, select a topic and leave **publish_reels** unchecked. To publish one test Reel, select a topic and check the checkbox. Leaving the topic blank generates up to three not-yet-completed topics. A preview-only run does not consume topics. The migrated history starts from the four already completed video topics in the original private agent. Publishing history and the original Telegram preview history are independent. The public repository contains the original renderer code, soundtrack and non-secret topic/Instagram container history; credentials remain GitHub Secrets. The original private AI-Video-Agent remains available for existing Telegram previews and does not publish Reels automatically.

The workflow uses official Meta direct MP4 upload, no public video-hosting service. It validates the renderer first and records each Instagram publication checkpoint to avoid duplicate posting. A live publish depends on the existing token being valid and authorized for the professional account. Both types of Instagram workflows share a concurrency group to avoid overlapping publishes and history pushes.
