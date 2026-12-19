# Portfolio — Mohammad Musharraf Nawaz

A static, single-page portfolio: plain HTML + a prebuilt Tailwind stylesheet. No server or build step
is needed to host it; GitHub Pages, Netlify, Vercel or any static host works.

```
index.html              the site
404.html                "page not found" page (same look)
assets/
  tailwind.css          compiled styles (rebuild with `npm run build` after changing classes)
  city-3d.svg           3D contribution city   } redrawn daily from GitHub by the deploy workflow,
  fish.svg              fish tank              } each in a PC, tablet (-medium) and phone (-compact)
  stats.json            hero numbers           } version
  skills.svg            skills & tools card (+ -medium / -compact versions)
  og-image.png          link-preview image (LinkedIn, X, WhatsApp, Slack)
  favicon.svg
robots.txt, sitemap.xml, .nojekyll
.github/workflows/deploy.yml   publishes to GitHub Pages + daily refresh
scripts/                city.py, fish.py, stats.py (GitHub data -> SVG/JSON), skills_variants.py, retheme.py
tailwind.config.js, package.json, src/   only for rebuilding tailwind.css
```

## Deploy on GitHub Pages (free, about 5 minutes)

1. On GitHub, create a **public** repository named exactly **`Musharraf-nawaz.github.io`**.
2. Push this folder to it:
   ```sh
   cd portfolio
   git init -b main
   git add .
   git commit -m "Portfolio"
   git remote add origin https://github.com/Musharraf-nawaz/Musharraf-nawaz.github.io.git
   git push -u origin main
   ```
3. In the repo: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
4. Open the **Actions** tab: the "Deploy portfolio" run publishes the site to
   **https://musharraf-nawaz.github.io** (first run takes 1–2 minutes; re-run it if it started before step 3).
5. **Web3Forms:** in your Web3Forms dashboard, change the allowed domain from `localhost` to
   `musharraf-nawaz.github.io`, then send yourself a test message from the live site.

After that, every push to `main` redeploys, and once a day the workflow redraws the city, the fish tank and
the hero numbers from your live GitHub data. To refresh right away: **Actions → Deploy portfolio → Run workflow**.
If the redraw step ever fails with "Resource not accessible", create a classic personal access token with
no scopes and add it as the repository secret `STATS_TOKEN`. The site still deploys either way.

**Different domain?** Replace `https://musharraf-nawaz.github.io/` in `index.html` (canonical + og tags),
`robots.txt` and `sitemap.xml`.

## Preview locally

```sh
cd portfolio
python -m http.server 8000      # open http://localhost:8000
```

Opening `index.html` directly also works, but the contact form, live PR status and stats.json need http(s).

## Screen sizes

The PC layout (1024px and wider) is the original design. Below that the page adapts on its own:

| Screen | What changes |
|---|---|
| Tablet, 768–1023px | City, fish tank and skills use tablet cards (`*-medium.svg`, fish uses the PC strip); skill lists stack. |
| Phone, under 768px | Portrait cards (`*-compact.svg`): the city stacks its stats and languages under it, the fish tank wraps the year into two rows, the skills icons form a 4×4 grid. Tighter page margins, full-width buttons, swipeable chip rows, ↑/↓ step arrows, the code editor scrolls sideways instead of wrapping. |

## What each feature does

| Feature | Behaviour |
|---|---|
| Terminal tabs | Switch between `whoami`, `automate`, `shipped`, `certs` output; lines with links open them. |
| Terminal prompt | Type `help`. Real commands: `prs` (live status), `skills`, `contact`, `open github`, `cd skills`, `run`, `clear`, ↑/↓ history. |
| Workflow builder | Load a blueprint, add / reorder / remove steps, view, **copy** or **download** the generated `workflow.yml`. "Trigger Run" plays a labelled, simulated dry run. |
| Code sandbox | Runs your edited JavaScript in a Web Worker with a 2-second limit, so an infinite loop shows "TIMEOUT" instead of freezing the page. |
| Project filters | Automation / Backend APIs / Front-end / Salesforce & Data. Every card links to its repo; Job-Reach also to the live app. |
| Pull requests | Status badges load live from the GitHub API (fall back to the built-in status). "Inspect Diff" shows a real excerpt; "Full diff" opens the PR's files on GitHub. |
| Contribution city / fish tank | Your real last-12-months GitHub data, redrawn daily. |
| Contact form | Sends to your inbox through Web3Forms; if that's unreachable, opens the visitor's email app with the message filled in. "Copy Email" copies the address. |

## Updating content

- **Text, projects, PRs:** edit `index.html`. If you use Tailwind classes that weren't on the page before,
  run `npm install` once, then `npm run build`.
- **Profile photo:** the hero uses your GitHub avatar, so updating your GitHub profile photo updates the site.
  To use a different picture, add it as `assets/profile.jpg` and change the `src` of `#profile-avatar-img`.
- **Skills image:** replace `assets/skills.svg` (`python scripts/retheme.py skills <in.svg> assets/skills.svg`
  recolours a card made with the original colours), then rebuild the phone/tablet versions:
  `python scripts/skills_variants.py assets/skills.svg assets/skills-compact.svg assets/skills-medium.svg`.
- **Redraw the city / fish tank by hand:** from `scripts/`, with a GitHub token in `GITHUB_TOKEN`:
  `python city.py Musharraf-nawaz ../assets/city-3d.svg ../assets/city-3d-compact.svg ../assets/city-3d-medium.svg`
  and `python fish.py Musharraf-nawaz ../assets/fish.svg ../assets/fish-compact.svg`.
- **PR list:** the `PRS` array near the top of the script plus the matching cards in `#featured-work`.
