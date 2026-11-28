# rajacsp.github.io

Personal blog built with [Pelican](https://getpelican.com/) and deployed to GitHub Pages via GitHub Actions.

🔗 **Live site:** [https://rajacsp.github.io](https://rajacsp.github.io)

## Setup

```bash
pip install -r requirements.txt
```

## Local Development

```bash
make devserver
```

Serves the site locally with auto-reload.

## Build for Production

```bash
make publish
```

Generates the site using `publishconf.py` into the `output/` directory.

## Switching Themes

The default theme is `theme/`. To use the dark magazine-style `theme-james/` (ported from the Jekyll sample), edit one line in `pelicanconf.py`:

```python
THEME = 'theme-james'   # or 'theme' for the default
```

Restart the dev server after changing it. `theme-james` settings (`SITE_TAGLINE`, `SITE_DESCRIPTION`, `BRAND_MARK`) live in `pelicanconf.py`. Optional: `GOATCOUNTER = 'code'` enables analytics, and `GISCUS = {repo, repo_id, category, category_id}` enables comments.

## Shortcuts / Aliases

Add these to your shell config (`~/.zshrc`) for convenience:

```bash
alias mds="make devserver"   # start the local dev server
alias mp="make publish"      # build for production
```

## Deployment

Pushes to `main` automatically trigger a GitHub Actions workflow that builds and deploys the site to GitHub Pages.

## Project Structure

```
content/          # Blog posts and pages (Markdown)
content/images/   # Static images
content/pages/    # Static pages (e.g., About)
theme/            # Custom Pelican theme (Flex-based)
theme-james/      # Alternate dark theme (select via THEME in pelicanconf.py)
pelicanconf.py    # Development config
publishconf.py    # Production config
```

## Screenshots

![1775872959937](image/README/1775872959937.png)
