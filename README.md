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

