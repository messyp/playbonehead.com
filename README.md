# playbonehead.com

The site for Bonehead, a pixel-art card game by Beautiful Distraction. One page of plain HTML with its CSS inline, no build step, and two short scripts: the film's sound, pause and full-screen buttons (which also stop the film autoplaying for people who ask for less motion), and the sections below it rising into view. Hosted on Cloudflare Pages (project `playbonehead-com`, also at playbonehead-com.pages.dev; `playbonehead.com` and `www` are its custom domains), which deploys every push to `main`.

## Release state

Pre-launch: the page has no App Store badge, and only its link-preview description says "Coming soon to iPhone and iPad" (Paul took the button off, 16 Dec). When the app is live, change that description and put Apple's "Download on the App Store" badge under the words (one per page, from watchpinball.com's assets) linking to `https://apps.apple.com/app/id<ID>`. Don't print a price or version.

## Assets

- `assets/img`: sprites exported at 1x from the game's own art code (`buildLogo`, `wordmark` in `dist/js/art/logo.js`, `Cards` in `dist/js/art/cards.js`) and scaled up in CSS with `image-rendering: pixelated`. Card files are `card-<rank>-<suit>.png`; `back-void.png` is the card back, The Void (`voidBack`). Re-export them if the game's art changes.
- `assets/shots`: three of the App Store screenshots in the game's dark style (`appstore/iphone-6.9/05` to `07` in the Bonehead repo: the crypt, the Daily Deal, the Pawnbroker), 720 wide, as WebP. The set uploaded to the App Store is the bright `appstore/style-e`; Paul chose the dark one here because it matches the game and this page. The gameplay inside the phones is the same.
- `assets/img/plus`: the Bonehead Plus section's icons. `ticket` and `digger` are the game's own Plus tricks (`trickIcon('ticket')` and `('digger')` in `dist/js/art/sprites.js`) and `check` is its `checkIcon(true)`, exported at 1x; `noads` is drawn for the site from the game font's A and D. The section's wording follows the in-game Plus sheet (`appstore/review/plus-review.png`), without the price.
- `assets/share.jpg`: the 1200×630 link preview, built from the same sprites. Raise its `?v=` in `index.html` when it changes, so link previews refetch it.
- `assets/bonehead-promo.mp4` and `.jpg`: the 16:9 promo film and its still, muted until someone turns the sound on. Browsers keep them for four hours, so after replacing either, raise the `?v=` on both in `index.html`. Made from `~/dev/media/bonehead/promo/bonehead-promo.mp4` (the film is `dev/films/promo` in the Bonehead repo; what to run is in its `appstore/videos.md`). Its end card already says "Available on iPhone and iPad"; Paul chose to put it up before release.
- `assets/favicon.png`, `assets/apple-touch-icon.png`: the game's icon.
- `assets/beautiful-distraction.png`: the studio badge, as on the other sites.
- `assets/fonts/bonehead.woff2`: the game's own lettering as a web font, for every heading, button and line of display text. The game has no font file (it draws each letter from the bitmaps in `FONT`, `dist/js/core/font.js` in the Bonehead repo), so `tools/font.py` traces those bitmaps into outlines, pixel for pixel; rerun it with `uv run --with fonttools --with brotli python3 tools/font.py` if the game's letters change. Its em is ten game pixels, so keep display sizes to whole multiples of 10px or the pixels stop being square.
- `assets/fonts/atkinson-hyperlegible*.woff2`: the body text (the small print under the headings), under the SIL Open Font License 1.1, self-hosted so the page loads nothing from third parties. Pixel lettering is hard going for whole paragraphs, so this stays.

Local preview: the `playbonehead` entry in `~/dev/.claude/launch.json` (port 8137).
