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

The [Daily Instagram carousel workflow](.github/workflows/generate.yml) is scheduled at approximately **08:00 IST** and can be triggered manually from the Actions tab. It renders five JPEGs and stores them in a downloadable `generated-carousel` artifact for seven days.

Add `GROQ_API_KEY` to GitHub **Settings → Secrets and variables → Actions → New repository secret**. Without that secret, the workflow produces the fixed Redis demo rather than live AI content. The schedule can be delayed; GitHub does not guarantee on-the-minute execution.

**Nothing is published to Instagram by default.**

## Enable fully automated publishing

1. Configure an eligible Instagram **Professional** account and a Meta Developer application for Instagram API with Instagram Login and content publishing permissions (for example, `instagram_business_basic` and `instagram_business_content_publish`). Obtain the Instagram user ID and user access token. Meta approval requirements and token lifecycle depend on your account/app.
2. Add repository secrets **`INSTAGRAM_ACCESS_TOKEN`**, **`INSTAGRAM_USER_ID`**, and **`GROQ_API_KEY`**.
3. Under **Settings → Pages → Build and deployment**, select **GitHub Actions** as the Source.
4. Under **Settings → Secrets and variables → Actions → Variables**, create **`ENABLE_INSTAGRAM_PUBLISH`** with the exact value **`true`**. This is the final opt-in switch.
5. Manually run the workflow once. The three jobs should execute in order: **generate → deploy → publish**. Check logs and the actual Instagram post.

The workflow publishes its generated images temporarily via GitHub Pages, verifies that the public HTTPS URLs return exactly the expected JPEG bytes, then uses the official Instagram API to publish. After success it commits `data/history.json` to rotate future topics and avoid publishing more than once per day.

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

