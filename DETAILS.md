# Technical details

How the site is built, deployed and maintained. For what it does and how to
use it, see the [README](README.md).

- [How it's built](#how-its-built)
- [Folders](#folders)
- [Deployment](#deployment)
- [Security](#security)
- [CyLab Academy Solves: data](#cylab-academy-solves-data)
- [Album Reviews: data and scripts](#album-reviews-data-and-scripts)

---

## How it's built

Everything is plain HTML/CSS/JS - no build step, no bundler, no framework, no
package manager. The 3D scenes use [Three.js](https://threejs.org/) loaded
from a CDN, pinned to an exact version and integrity-checked. Each project
lives in its own top-level folder; `vercel.json` at the repo root stitches
them together into one deployed site.

Data files are JavaScript files that define a constant (not `.json`), so every
page also works when opened straight from disk.

## Folders

```
vercel.json                  rewrites, redirects, security headers, cache rules
404.html                     custom not-found page
robots.txt, sitemap.xml      crawler files
llms.txt                     plain-text summary of the site for AI tools
serve.py                     local preview server (applies the vercel.json rules)

MainPortfolioPage/           front page, resume viewer, privacy + accessibility pages
  js/main.js                 scroll choreography, project ring, navigator, keyboard
  js/scene.js                Three.js scene: coin, lock, helix
  img/og.png                 link-preview image

CyLabWriteupsWebsite/        CyLab Academy Solves (served at /ctf)
  js/particles.js            particle shapes, cursor wind, orbiting camera
  js/catview.js              category view (shared by the landing page and category.html)
  js/palette.js              Ctrl+K search
  js/render.js               shared helpers, safe Markdown rendering, category order
  data/writeups-data.js      generated from the write-up repo
  scripts/parse_writeups.py  builds the data file

AlbumReviewsWebsite/         Album Reviews (served at /albums)
  reviews.html, review.html, all.html,
  subscribe.html, stats.html site pages
  review/                    generated page per review (link previews)
  feed.xml                   generated RSS feed
  data/                      generated + hand-written data (reviews, about text, genre overrides, queue, colours)
  css/liner.css              shared palette for the list pages
  js/                        shared scripts (score colouring, search, On deck search, album colours)
  scripts/                   Python tooling (parser, cover art, review pages, email drafts, RSS feed)
  covers/                    downloaded album art
  reviews/                   source .docx files (local only, not in the repo)
```

## Deployment

The whole repo is one Vercel project; pushing to `main` redeploys
automatically, and other branches get preview deployments. `vercel.json`
rewrites map clean URLs to each folder's real files - for example `/albums`
is served from `AlbumReviewsWebsite/reviews.html`. The write-ups were
previously at `/picoctf`; those addresses permanently redirect to `/ctf`.

**Cache versioning:** scripts and stylesheets are loaded with a `?v=` tag
(for example `particles.js?v=20261201a`). When you change a JS or CSS file,
bump the tag in every page that loads it, or returning visitors will keep
running their cached copy.

**Local preview:** `python3 serve.py` from the repo root serves the whole site
at `http://localhost:8000/` with the same rewrites and redirects as Vercel.

## Security

- Content Security Policy and other security headers are set in `vercel.json`
- CDN libraries are version-pinned with Subresource Integrity hashes
- Write-up Markdown is rendered with raw HTML shown as text and links limited to safe protocols
- Search input and URL parameters are escaped before display
- The album sign-up and request forms have a spam honeypot and a per-browser submission limit
- Rate limiting is configured in Vercel's Firewall (one rule on the Hobby plan)

## CyLab Academy Solves: data

The write-ups are written in a separate repo,
[ZackCrawford/CyLabAcademyWriteups](https://github.com/ZackCrawford/CyLabAcademyWriteups).
`parse_writeups.py` downloads them and writes `data/writeups-data.js`, which is
what the pages read; the live site never contacts the write-up repo. Run it
from inside `CyLabWriteupsWebsite/` (standard library only, no installs):

```bash
python scripts/parse_writeups.py                                     # rebuild from GitHub
python scripts/parse_writeups.py --check                             # is the site's copy behind the repo? (writes nothing)
python scripts/parse_writeups.py --local ../../CyLabAcademyWriteups  # preview unpushed edits from a local copy
```

A challenge counts as solved once its write-up text is published; category
order and colours update automatically.

## Album Reviews: data and scripts

Reviews are written as Word documents, kept locally (not in the repo). A
Python script parses them into `data/reviews-data.js`, which is what the pages
read. All scripts are standard library only; run them from inside
`AlbumReviewsWebsite/`:

```bash
python scripts/parse_reviews.py reviews      # .docx reviews -> data/reviews-data.js
python scripts/fetch_covers.py               # download missing album art -> covers/
python scripts/build_pages.py                # one page per review + sitemap entries
python scripts/build_feed.py                 # RSS feed
```

Adding or editing just one review doesn't need a full rescan - `--only`
reparses a single file and merges it into the existing data, leaving every
other review untouched:

```bash
python scripts/parse_reviews.py reviews --only "Madvillainy Album Review.docx"
```

To draft (never auto-send) an email announcing a new review:

```bash
python scripts/draft_email.py <slug>
```

### Pages

| Page | What it does |
|---|---|
| [`reviews.html`](AlbumReviewsWebsite/reviews.html) | Front page - genre tabs, featured + latest grids, On deck search |
| [`review.html`](AlbumReviewsWebsite/review.html) | Template for every review (copied to `review/<slug>.html` by `build_pages.py`) |
| [`all.html`](AlbumReviewsWebsite/all.html) | Browse all reviews - sort and filter by genre, score, decade, text |
| [`subscribe.html`](AlbumReviewsWebsite/subscribe.html) | Email sign-up (all reviews or specific albums) and album requests |
| [`stats.html`](AlbumReviewsWebsite/stats.html) | Cover chart by score, genres, decades, highest and lowest |

See <a href="AlbumReviewsWebsite/CLAUDE.md"><code>AlbumReviewsWebsite/CLAUDE.md</code></a>
for the full internal conventions - slug rules, the document format the
parser expects, album colours, and known gotchas.
