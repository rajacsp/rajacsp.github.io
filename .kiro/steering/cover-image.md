---
inclusion: fileMatch
fileMatchPattern: 'content/*.md'
---

# Cover Image Workflow

## Trigger phrases

Run this workflow when the user says any of the following (case-insensitive),
e.g. "CIM", "cim", "CIm":

- "CIM" — shorthand for "cover image making" (the process described here)
- "Use this image on the cover page"
- "Set the cover for this post"

When asked to set/use an image as the cover page (OG/social preview) for a post:

1. Find every source image referenced in the post's body, e.g.
   `![id](image/<post-folder>/<file>.png)`. If the post has more than one
   image, the steps below apply to ALL of them (not just one). The first
   image that appears in the post body is the Cover.

2. Optimize each image with the repo script `optimize_image.py` (keeps images small
   enough for WhatsApp / Twitter / Open Graph crawlers to fetch and render):

   ```bash
   /opt/miniconda3/envs/test12/bin/python optimize_image.py content/image/<post-folder>/<file>.png
   ```

   This creates an optimized JPEG copy alongside the original with a `-opt`
   suffix, e.g. `<file>-opt.jpg` (default: max width 1200px, target under 300 KB).

3. Add (or update) a `Cover:` field in the post's front matter pointing to the
   optimized copy of the FIRST image in the post body. The path is relative to `content/` (no leading slash):

   ```
   Cover: image/<post-folder>/<file>-opt.jpg
   ```

4. Also update every image reference in the post body to point to its
   optimized copy, so the page and the cover use the same small files:

   ```
   ![id](image/<post-folder>/<file>.png)
   ->
   ![id](image/<post-folder>/<file>-opt.jpg)
   ```

5. Delete every original source image. CIM does this itself, without asking
   the user to do it:

   ```bash
   rm content/image/<post-folder>/<file>.png
   ```

   Only the `-opt.jpg` files are kept. Run this only after steps 3 and 4 are
   done and each `-opt.jpg` file exists. Before deleting each file, grep
   `content/` to confirm no other post still references the original. If one
   does, skip that delete and tell the user.

## Why optimize

The theme's `og:image` tag comes from the `Cover:` field
(`theme/templates/partial/og_article.html`), falling back to `SITELOGO`
(the profile pic) when no cover is set. WhatsApp and similar crawlers skip
preview images that are too large (multi-MB), so covers must be compressed.

## Notes

- `optimize_image.py` accepts optional flags: `--output PATH`, `--max-width`,
  `--max-kb`, `--suffix`.
- `image` is in `STATIC_PATHS`, so `content/image/...` is served at
  `/image/...`; the built tag resolves to `SITEURL + '/' + Cover`.
- After changing a cover, rebuild and deploy. WhatsApp caches previews per URL,
  so bust the cache by sharing the link once with a query string (e.g. `?v=2`).
