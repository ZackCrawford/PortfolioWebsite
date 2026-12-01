<div align="center">

# Zack Crawford - Portfolio

*A static, no-framework portfolio site with a 3D front page, a resume, and two
projects, live at [zackcrawford.com](https://zackcrawford.com).*

</div>

---

## What's here

| Page | What it is |
|---|---|
| [`/`](https://zackcrawford.com) | **Portfolio** - 3D intro, projects, experience and education, contact |
| [`/resume`](https://zackcrawford.com/resume) | Resume viewer with PDF download |
| [`/ctf`](https://zackcrawford.com/ctf) | **CyLab Academy Solves** - write-ups for CyLab Security Academy challenges, browsable by category and difficulty |
| [`/albums`](https://zackcrawford.com/albums) | **Album Reviews** - scoring, genre browsing, fuzzy search, RSS, email sign-up |
| [`/privacy`](https://zackcrawford.com/privacy), [`/accessibility`](https://zackcrawford.com/accessibility) | Privacy policy and accessibility statement |

## Front page

- **Coin intro** - a greyscale ZC coin falls in spinning and latches into a wireframe lock; scrolling unlocks it
- **Coin to helix** - the coin turns edge-on into a line of light, which unzips into a DNA double helix
- **Projects on the helix** - each project card is fixed to its own point on the strand; the camera descends and circles the helix as you scroll, and each card's attachment point glows
- **Record** - experience, education and certification as a centred timeline
- **Section navigator** - bottom-left control to jump between Main, Info, Projects, Record and Contact
- **Reduced motion** - with the system setting on, all 3D is skipped for a plain layout with the same content

## CyLab Academy Solves

- **Category ride** - a particle cloud forms a shape for each category (globe, padlock, magnifying glass, terminal...) as the camera turns and descends; the cursor scatters particles, which drift back
- **Dive in** - "Open category" flies into the shape and opens the category in place, with difficulty tabs and challenge cards
- **Write-ups** - a terminal-style page that opens downward from its title bar; unsolved challenges show clearly labelled placeholder text
- **Search** - `Ctrl + K` (or `/`) from any CTF page
- **Ordering** - categories are sorted from most to least solved

## Album Reviews

- **Track-by-track scoring** - every song scored out of 10, rolled up into a final album percentage and rating
- **Genre tabs** - each review can appear under multiple genres
- **Fuzzy search** - typo- and spacing-tolerant album lookup
- **Sort & filter** - by genre, score, decade, or free text
- **Album colours** - every review page takes its colours from the album's cover art, with text kept readable
- **On deck** - a searchable queue of albums planned for review
- **Card badges** - Top-rated, Best new, and Most recent review
- **Email sign-up** - get notified for every new review, or just specific albums; request an album to be reviewed
- **Stats page** - every album's cover stacked by score, genre and decade breakdowns, highest and lowest
- **Link previews** - each review has its own page with title and cover
- **Back keeps your place** - returning from a review restores the list, filters and scroll position
- **Random review** - one click to a random album from the browse page
- **RSS feed** - a no-email way to follow along

**How albums are scored:** each track is scored out of 10, and the album
percentage is **(sum of scored tracks + bonus points) &divide; (number of
scored tracks &times; 10)**. Interludes and skits are usually left unscored,
so a 15-track album with 2 interludes is scored out of 130, not 150.

## Keyboard

| Key | Action |
|---|---|
| `Page Down` / `Space` | Next section |
| `Page Up` / `Shift + Space` | Previous section |
| `Home` / `End` | Top / bottom |
| `Left` / `Right` | Previous / next CTF category or write-up |
| `Ctrl + K`, `/` | Search (CTF pages) |
| `Esc` | Close menus, back out of a category or write-up |

## Run it locally

Plain HTML/CSS/JS with no build step. From the repo root:

```bash
python3 serve.py      # then open http://localhost:8000/
```

---

How it's built, deployed and secured, and how the data is regenerated:
**[DETAILS.md](DETAILS.md)**.
