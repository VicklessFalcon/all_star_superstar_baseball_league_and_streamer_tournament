# All-Star Superstar Baseball League and Streamer Tournament stats site

Two pages, no sign-in needed once it's on GitHub Pages:

- `index.html` — the two-season recap
- `players.html` — player reports with a player dropdown. Link straight to one player with `players.html?player=LilAggy`.

All numbers live in `data/` as JSON files. To update the site later, replace those files.

## Put it on GitHub Pages

1. On github.com, click **New repository**. Name it (for example `assblast-stats`), set it to **Public**, and create it.
2. On the new repo's page, click **uploading an existing file**. Drag in everything inside this folder (`index.html`, `players.html`, `README.md`, and the `assets` and `data` folders), then click **Commit changes**.
3. Go to **Settings → Pages**. Under "Build and deployment", set Source to **Deploy from a branch**, pick the `main` branch and the `/ (root)` folder, and click **Save**.
4. After a minute or two the site is live at `https://YOUR-USERNAME.github.io/assblast-stats/`.

Opening `index.html` straight from your computer won't load the data (browsers block that), but it works once it's on GitHub Pages.
