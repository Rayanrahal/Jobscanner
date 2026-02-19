# JobScanner 🏛️ — 100% Free

Automated architecture & design job scanner for Germany.
**No API key needed.** Uses free web scraping via python-jobspy, RSS feeds & public endpoints.
Runs 3× daily on GitHub Actions (free). Hosted on GitHub Pages (free).

## What it scrapes (all free)
- LinkedIn public job search (no login)
- Indeed Germany
- StepStone RSS feed
- German-Architects.com RSS
- Competitionline.com RSS

## Setup (5 steps — no credit card, no API key)

### Step 1 — Create GitHub account
Go to github.com and sign up (free)

### Step 2 — Create repository
- Click "New repository"
- Name: jobscanner
- Set to Public
- Click "Create repository"

### Step 3 — Upload files
Upload all files keeping this structure:
```
.github/workflows/scan.yml
public/index.html
public/jobs.json
scanner.py
README.md
```

### Step 4 — Enable GitHub Pages
- Repo → Settings → Pages
- Source: Deploy from branch
- Branch: main | Folder: /public
- Save

### Step 5 — Test it manually
- Go to Actions tab → JobScanner (Free) → Run workflow
- Wait ~2 minutes → check your site!

## Live site
https://YOUR-USERNAME.github.io/jobscanner/

## Scan times (CET)
- 🌅 10:00 AM — Morning
- ☀️  3:00 PM — Afternoon
- 🌙  7:00 PM — Evening

## Cost
$0.00 — completely free forever.
