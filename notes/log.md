# Site log

## 2026-11-27 — first build
Static personal site to replace the Google Sites page at www.jacopotozzo.com.

Style: academic serif (option A) — ivory paper, Source Serif 4 with Georgia fallback,
burgundy accent, single column, dark mode and print stylesheet included.
Pages: Home, Research, Policy, CV.

Structure
- `content/*.yaml` — all text and links. The only files that need editing to change the site.
- `templates/*.html` — Jinja2 page layouts.
- `static/style.css` — the single stylesheet.
- `papers/`, `figures/` — PDFs and images; copied into the build as-is.
- `site/` — generated output, overwritten on every build. Do not edit by hand.

Build: `python build.py` (env: myenv). `python build.py --serve` previews at localhost:8765.

Open
- All content is placeholder text; real publications, policy items and CV entries still needed.
- No host yet. Google Sites cannot serve these files; GitHub Pages or Netlify needed
  before pointing the domain. `CNAME` is already written into the build for GitHub Pages.

## 2026-11-28 — real content
Pulled all text from the Google Sites page (home, research, cv, other, contacts) into
`content/*.yaml`. Old "Other" page became "Policy and other work".

Changes made while transcribing
- SSRN draft link: the old site used an expiring signed S3 download URL (dead since Oct 2026).
  Replaced with the stable abstract page, abstract_id=5241716 — needs checking.
- Email switched from the gmail placeholder to jacopo.tozzo@bancaditalia.it, as on the old site.
- No start date given for the Bank of Italy position, so the CV entry has no year.
- Photo on the old home page not carried over; the layout has no image slot yet.
- CV PDF still points at the Dropbox file CVTozzo_0324.pdf (dated March 2024).

## 2026-11-28 — home page restructured
Home is now a two-column hero: square photo on the left (11rem; dashed placeholder
until `figures/photo.jpg` exists), name, affiliation, a two-paragraph bio and the
profile links on the right. Below it, "Recent papers" lists the working papers only.
Policy work no longer appears on the home page; the long research paragraph moved to
the Research page intro.

New settings in site.yaml: `photo`, `photo_alt`, `home_papers` (title + from_groups,
which must match group titles in research.yaml).

Also: stylesheet links now carry a `?v=<mtime>` cache-busting token, and the middot
separator is written as a CSS escape — the browser was decoding the stylesheet as
latin-1 and showing mojibake.

## 2026-11-28 — paper list updated
Home section renamed "Most recent papers" and now driven by `featured: true` flags in
research.yaml rather than by group name, so the home list and the Research page can differ.

Working papers now: When gas is expensive (featured); Can't Lend or Won't Lend, with
Bellifemine and Couturier (featured, draft on marcobellifemine.com); The Sentiment Channel
of Fiscal Policy (featured); Bank beliefs and firm lending, with Farroni (Research page only).

"The Business Confidence Channel of Fiscal Policy" was a retitle of The Sentiment Channel
and has been removed; its Dropbox draft link (bct_draft.pdf) carried over to the new title
and should be checked against the current draft.

## 2026-11-29 — published as a Claude artifact
Live copy at https://claude.ai/artifact/TsvqEYmXSPkjTfN8Au58N2 (private to the account).
Four pages plus style.css.

To republish after a rebuild: copy site/*.html and site/style.css to a temp folder,
strip the "?v=<mtime>" token from the stylesheet links (the artifact server serves files
by plain path), then publish index.html with the other three pages and the CSS as
supporting files, passing the URL above so it updates in place.

## 2026-11-29 — hero tweaks and email menu
Subtitle split into two rows (role/institution/unit, then the DG). CV link removed from
the hero; the CV page keeps its download button. The email address now has a hover menu
with "Copy address" (clipboard, with an execCommand fallback) and "Send an email" (mailto).

That adds the site's first JavaScript: static/site.js, loaded with a ?v=<mtime> token.
The menu opens on hover, on focus and on tap, closes on Escape or an outside click, and
is hidden when printing. Builds now skip .DS_Store and similar junk when copying assets.

## 2026-11-29 — link repository
Added papers/links.yaml: a named collection of external links (VoxEU columns, press,
code, published versions) that any paper can reuse. A paper references one with
`- {ref: key}` in its links list; build.py resolves it and fails loudly on a bad key.
The file is a source file, so it is excluded from the published site.

First entry: sentiment-voxeu. The Sentiment Channel of Fiscal Policy now shows
Draft and VoxEU, on the home page and on Research.

## 2026-11-29 — drafts served locally
All four working-paper Draft buttons now point at the PDFs in papers/, checked against
the title page of each file:
  When gas is expensive        -> when_gas_is_expensive_20261128.pdf
  Can't Lend or Won't Lend?    -> bct2_20261127.pdf
  The Sentiment Channel        -> bct1_2026oct.pdf
  Bank beliefs and firm lending-> ft_2024nov.pdf
Note bct1/bct2 are the reverse of what the titles suggest: bct1 is the Sentiment Channel,
bct2 is Can't Lend or Won't Lend.

Replaced: the Dropbox draft, the link to Bellifemine's site, and the SSRN download.
SSRN kept as a second button on Bank beliefs. Drafts are now served from the site itself,
so nothing depends on Dropbox or a coauthor's page.

## 2026-11-29 — two fixes
PDF and paper links now carry target="_blank" rel="noopener", so they open in a new tab
instead of navigating away. The server already sends Content-type: application/pdf with no
Content-Disposition, so a browser renders them inline; a forced download is the browser's
own PDF setting (or the preview pane), not the site.

Email menu: the 0.4rem gap between the address and the panel was bridged by a ::before
that the panel's own overflow:hidden clipped, so the pointer crossed a dead zone and the
menu closed. The panel now starts flush under the address with inner padding instead.

## 2026-11-29 — viewer pages for drafts
target="_blank" was not enough: whether a PDF opens or downloads is decided by the
browser, and the app's preview pane refuses to render PDFs at all.

build.py now generates one viewer page per local PDF (site/papers/<name>.html): a thin
bar with a back link, the paper title and a download link, above a full-height iframe of
the PDF, with a direct link underneath as a fallback. Links in the content files are still
written as papers/<name>.pdf; the build rewrites them to the viewer page automatically.
Verified: the viewer renders the paper inside the preview pane.

Known limit: the back link always points to research.html, so a policy item with a local
PDF would need that made conditional. iOS Safari renders only the first page of a PDF in
an iframe — the fallback link covers that.

## 2026-11-29 — abstracts and status badge
Abstracts for all four working papers copied from the PDFs into research.yaml.
An "Abstract" button sits before Draft and expands a panel under the row of links
(research page and home page). Progressive enhancement: site.js adds a "js" class,
so without JavaScript the button is hidden and the abstract shows as plain text.
Abstracts are always expanded when printing.

New item field: badge. "Submitted" shows in grey next to the Sentiment Channel title.

Transcription note: the Temi di discussione abstract numbers its last point "(iii)"
twice; written here as "(iv)".

## 2026-11-29 — spacing
Badge italic with 0.75rem of space after the title. Content column widened from 40rem
to 46rem and side padding cut to 1.25rem, so the page uses more of the window. The
abstract panel's own width cap removed; page intro cap raised to 38rem.

## 2026-11-29 — larger type, tighter margins
Root font size set to 112.5% (18px). Every size on the site is in rem, so all text,
spacing and the photo scale together by the same factor. Column cap 48rem, side padding
1rem (1rem on small screens too). One knob — html { font-size } — adjusts the whole scale.

## 2026-11-29 — CV page
Contact lines under the title on the left, "Download CV" button on the right.
Position: Feb 2023 – present, Economist, Inflation Unit, Bank of Italy (no second line).
Education: 2024, PhD in Economics and Finance, Bocconi University (no second line).
Research interests and the old Contact section removed. Date column widened to 8.5rem so
"Feb 2023 - present" fits on one line. The PDF behind the button is still CVTozzo_0324.

## 2026-12-03 — research list
"Local weather and global food prices" renamed "Weather extremes and food prices", with
the note "Draft available upon request." under it. The On hold section and its one item
(Bankers expectations and monetary policy, with Simone Auer) removed.
---

## 2026-12-04 — hosting prepared
- Decision: Netlify, deploying from a private GitHub repository. Free on both.
  Netlify runs no build; `site/` is committed pre-built (`netlify.toml`:
  `publish = "site"`, no build command).
- Added `netlify.toml` (publish dir + `Content-Disposition: inline` header for
  `/*.pdf`, so drafts open in the browser on the real host) and `.gitignore`
  (macOS junk, `__pycache__`, `.claude/`).
- `git init` on branch `main`; repo-local identity
  `jacopotozzo <jacopotozzo@users.noreply.github.com>` to keep the private
  address out of the commit log. First commit: 36 files.
- System git credential helper is already `osxkeychain`, so after the user's
  one-time authenticated push the token is stored and later pushes need no
  input.
- Step-by-step instructions and the timing estimate: `notes/go-live.md`.
- Not done: no remote added, nothing pushed, Netlify not touched.

## 2026-12-07 — pushed to GitHub
- Repo: github.com/jacopotozzo/jacopotozzo-website (private), branch `main`.
- Auth: fine-grained token, stored in the macOS keychain. Later pushes need no
  input.
- Apple git 2.23 is linked against LibreSSL and cannot complete a single large
  HTTPS push: 12 MB failed with `HTTP 400 curl 22`, then
  `LibreSSL SSL_read ... bad record mac`. Raising `http.postBuffer` to 500 MB
  and forcing `http.version HTTP/1.1` (both set in .git/config) was not enough
  on its own.
- Fix: history split so each push is small — one text-only commit, then one
  commit per paper PDF (largest 5.4 MB). Pushed commit by commit
  (`git push origin <sha>:refs/heads/main`); all five succeeded.
- Consequence for future work: keep new PDFs in separate commits. If a push
  ever fails this way again, push commit by commit. A lasting fix would be a
  newer git (needs Homebrew) or switching the remote to SSH.

## 2026-12-10 — domain blocked by an orphaned Netlify claim
- IONOS DNS is correct: A `@` and A `www` -> 75.2.60.5 (Netlify), mail records
  (MX, SPF, DKIM, DMARC) untouched. TTL 60s.
- Netlify refuses the domain: "Another project is already using this domain".
- Netlify API (personal access token, scripts in the session scratchpad):
  one team `jacopotozzo` created 2019-12-12T16:42Z — 90 minutes after the
  domain was registered, so this IS the original account. Zero DNS zones.
  One project, created 2026-12-07, with no custom domain.
  => the claim is orphaned from a project deleted years ago.
- Ownership proof: TXT `verified-for-netlify.jacopotozzo.com` now holds the
  real user id `5df26df967ef71b5d0299dbe` (the earlier `1246934` was wrong;
  the UUID is the support reference). Verified live on 8.8.8.8 and 1.1.1.1.
  Netlify still refuses.
- CONSEQUENCE: jacopotozzo.com and www both return Netlify's 404. The site is
  down for visitors; the old Google Sites page is no longer reachable there.
- Open: Netlify support ticket, or move to GitHub Pages, or revert the www
  record to ghs.googlehosted.com to bring the old Google site back meanwhile.

## 2026-12-10 — build output moved to docs/ for GitHub Pages
- GitHub Pages can only serve a branch root or `/docs`, not an arbitrary
  folder, so `site/` became `docs/`. build.py's OUT and netlify.toml's
  `publish` follow; nothing else changes. Netlify stays usable if its support
  ever releases the domain.
- `docs/.nojekyll` (already written by build.py) matters on Pages: without it
  Jekyll would process the folder and drop files it does not recognise.
- `docs/CNAME` holds jacopotozzo.com; Pages reads it to set the custom domain
  and to redirect the non-canonical host.
- Pages supports no custom headers, so the `Content-Disposition: inline` rule
  in netlify.toml has no effect there. PDFs are served as application/pdf and
  browsers display them inline by default, so Draft buttons still open in a
  tab — verify once live.

## 2026-12-10 — live on GitHub Pages
- Repository made public; Pages serving branch `main`, folder `/docs`.
- IONOS: the four GitHub A records (185.199.108-111.153) sit on BOTH `@` and
  `www`. A records on `www` work; GitHub documents a CNAME there instead, but
  a CNAME cannot coexist with other records on the same name, which is why
  IONOS warned when one was attempted. Current setup is valid as it stands.
- Mail records untouched throughout (MX, SPF, DKIM, DMARC verified after the
  change).
- Verified live: http://jacopotozzo.com 200 (Server: GitHub.com),
  www 301 -> apex, research/policy/cv all 200. PDFs serve as
  application/pdf with no Content-Disposition, so Draft buttons open in the
  browser — the Netlify header turned out to be unnecessary.
- Outstanding: HTTPS. GitHub issues the certificate after its DNS check
  passes; then "Enforce HTTPS" must be ticked in Settings -> Pages.
- netlify.toml is kept and still valid, in case Netlify support ever releases
  the orphaned claim.

## 2026-12-10 — content edits
- Home: the photo slot is gone, not just the placeholder. `site.photo` is now
  empty; index.html only emits `.hero__photo` when a photo is set and adds
  `.hero--nophoto`, which drops the two-column grid so the text starts at the
  left margin. Setting `photo:` again restores the layout.
- Policy: the "Non-research publications" heading is removed. items.html now
  prints a group heading only when the group has a title, so an empty `title:`
  renders the items with no heading. Reusable on any page.
- Policy: the VoxEU column "The sentiment channel of fiscal policy" added as
  the first item, linked through the `sentiment-voxeu` key in papers/links.yaml.
  No publication date on it yet — ask the user.
- CV: four education entries (2024 PhD Bocconi, 2018 Collegio Carlo Alberto,
  2018 Turin, 2015 Bologna). `pdf:` emptied, so the Download CV button is gone;
  put a URL back to restore it.

## 2026-12-10 — old Google Sites URLs returned 404
- Reported: arriving from a Google search result gave 404. Cause: Google still
  indexes the old Google Sites addresses /home, /other and /contacts, which do
  not exist here. (/research, /cv and /policy already resolve: GitHub Pages
  serves extensionless URLs on its own, so those were never broken.)
- Fix: `redirects:` in content/site.yaml maps an old address to its
  replacement, and build.py writes docs/<old>/index.html from
  templates/redirect.html — canonical link, noindex, meta refresh, plus a
  visible link if refresh is blocked. Add a line there for any other old
  address that turns up.
- Also added templates/404.html -> docs/404.html, which GitHub Pages serves
  for any unknown address on a custom domain. It is standalone and uses
  absolute asset paths, because it is served at arbitrary depths where
  relative paths would not resolve.
- HTTPS is live: Let's Encrypt certificate CN=jacopotozzo.com. "Enforce HTTPS"
  still to be ticked in the repository's Pages settings.

## 2026-12-10 — go-live complete
- HTTPS enforced. http://jacopotozzo.com/* -> 301 -> https://, certificate
  CN=jacopotozzo.com (Let's Encrypt), www -> apex.
- Full sweep over https: /, /research, /policy, /cv, /home, /other,
  /contacts all 200; papers/*.pdf 200 application/pdf.
- Hosting settled: GitHub Pages from `main` /docs, DNS at IONOS, mail at
  IONOS untouched. Netlify ticket still open; netlify.toml kept, so moving
  back is two DNS records if they ever release the claim.
- Still open for the user: date of the VoxEU column; verdict on the proposed
  CV; a photo for figures/; a current CV PDF for the Download button.

## 2026-12-10 — /home-page
- The address Google actually indexes is /home-page, not /home: Google Sites
  used a "-page" suffix. Added to `redirects:`; verified live (200).
- Siblings in the same style (/research-page, /cv-page, /policy-page,
  /contact-page) have no redirect and 404. Whether any of them is indexed is
  unknown — add a line to `redirects:` if one turns up.

## 2026-12-10 — unknown addresses now land on the home page
- templates/404.html carries `<meta http-equiv="refresh" content="4; url=/">`.
  The HTTP status stays 404, so search engines still drop the dead address,
  but a visitor who followed an old link is carried to the home page after
  four seconds, with a visible link if they prefer not to wait.
- This covers every old address, including ones not in `redirects:`. A named
  entry in `redirects:` is still better where the old page has a real
  counterpart: /other -> /policy.html sends the reader to the right page
  rather than the home page.

## 2026-12-10 — home page: email under the affiliation
- The email block moved above the bio, so the order is name, affiliation
  rows, email, bio. Spacing retuned to keep the three identity lines as one
  block: `.affil` bottom margin 1.75rem -> 0.9rem, `.profile-links` margin
  1.75rem top -> 1.6rem bottom.

## 2026-12-11 — content edits and two design proposals
- Photo recovered from the old Google Sites page (republished uncropped by JT) into
  figures/photo.jpg, 1536x2048. Not yet used: site.yaml still has photo: "".
- research.yaml: SSRN link relabelled "SSRN WP". Convention noted in the header comment —
  "Draft" for a PDF kept here, "BoI WP" for a Bank of Italy working paper, "SSRN WP" for
  an SSRN page. No link is a BoI WP yet.
- research.yaml: abstract added to "Weather extremes and food prices" (work in progress).
- items.html + style.css: a group with no heading of its own now gets .items--open —
  2.75rem of space under the page title and a rule above the first item. This is the
  Policy page; the Research page is unchanged because its groups have headings.
- items.html, index.html: `for l in it.links or []`. An item with an abstract and no links
  crashed the build, because resolve_links returns None rather than [] when empty.
- proposals/home-head.html (not part of the site, not copied into docs/): four layouts for
  the head of the home page and three ways of putting icons on the links under a paper.
- Nothing committed, nothing pushed; the live site is unchanged.
- Co-author links: a "coauthors" map in site.yaml (name -> page) and link_coauthors() in
  build.py, applied to each item's authors field before the meta line is built. Marco
  Bellifemine, Adrien Couturier, Nicolò Gnocato. The ?pli=1&authuser=0 on Gnocato's
  address was dropped: those are sign-in parameters, not part of the page. Links in the
  byline are muted with a dotted underline, accent on hover. All three return 200.
- Home head rebuilt as the letterhead (option B): name, position in small caps, rule,
  research statement at 1.125rem, email last. .hero__rule added; .lede, .affil and
  .profile-links retuned.
- Link icons (option 1): inline SVG sprite in base.html, LINK_ICONS map in build.py,
  rendered before the label in items.html and index.html. Draft, BoI WP and SSRN WP share
  the document icon; VoxEU, Article, Media coverage share the newspaper; Published,
  Slides, Video, Code, Data have their own. Unlisted labels get no icon. Icons inherit the
  link colour and are hidden from screen readers.
- Abstract caret enlarged (0.7em -> 1.1em) and spaced from the word.
- Checked on all pages at localhost; the toggle still opens and closes.
- Home: email moved above the rule, so it sits with the name and the position; the rule
  now separates the identity block from the research statement.
- Sentiment channel badge: "Reject and Resubmit, Quarterly Journal of Economics". The
  badge no longer forces nowrap, otherwise a status that names a journal would run off a
  phone screen; checked at 375px, where it wraps under the title.
- Research statement restyled so it stops reading like a paper title: italic, 1.15rem,
  ink-soft, measure 30rem, scoped to .hero__text .lede so the 404 text is untouched
  (.lede itself is back to what it was).
- proposals/statement.html: the same head in three settings — italic (applied), caption
  (sans, small), indented note (italic with a hairline).
- proposals/head-columns.html: setting 1 (italic statement) placed in a right-hand column
  beside the position and email, in three arrangements — name across the top, two columns
  with a hairline, two columns with the rule underneath. Frames are 48rem, the real page
  measure. In a narrow side column the position reads stacked, one part per line, instead
  of strung on middots. The site itself is unchanged this round.
- Research statement: the caption setting with italic on top of it — sans, 0.95rem,
  tracked, ink-muted, italic — on the single line under the contact details, in the
  letterhead layout. The two-column heads in proposals/head-columns.html were not used.
- Policy: the lavoce.info piece's link label is now "LaVoce" instead of "Article";
  "lavoce" added to LINK_ICONS so it keeps the newspaper icon.
- Published: commit e0abe05 pushed to main; Pages served the new build about 30 s later.
  All four pages return 200. figures/ and proposals/ were left out of the commit — the
  photo is not used by the site yet and the mock-ups are working material.
- Home: the email moved up against the directorate line (affil margin-bottom 1.05 ->
  0.3rem) and now carries an envelope icon; .email is an inline-flex so the icon sits on
  the text and the hover panel still lines up under it. New #i-mail symbol in the sprite.
- Home: the research statement is set against the right margin (margin-left auto,
  text-align right), opposite the name and position. Below 34rem it goes back to plain
  left alignment, where the measure is too narrow for the effect to read.
- Footer note: "Last updated December 2026".
- proposals/logo.html: seven marks — JT plain, JT in a disc, J·T, JT in a rule, lowercase
  jt, the step, step with initials — each at 64/32/24/16px, on dark, in a browser-tab chip
  and beside the name in the masthead. Nothing applied; the site still has no favicon.
- proposals/logo.html rewritten for the second round: the stepped JT line
  (M5 24.5 H11.5 V7 H27 V21) in four treatments — sharp, heavier, rounded, red — plus the
  kept marks 1, 4 and 5, with a geometry diagram. Nothing applied.
- proposals/logo.html short list: stepped line 8 (M5 24.5H11.5V7H27V21) and 8b with the
  T's stem carried to the floor (…V24.5), side by side on a baseline, plus marks 1, 4, 5.
- The mark is on the site: path M3.5 24.5H14V7H28V24.5 (8b with a longer foot on the J),
  as #i-mark in the base sprite and repeated inline in 404.html, which does not extend
  base. It sits at the left of the masthead on every page, on the navigation's line, above
  the rule, and replaces the name text that inner pages used to carry; the link still
  announces "Jacopo Tozzo — home" to screen readers. .masthead__name rules removed, the
  masthead is centre-aligned, and on phones it stays one row instead of stacking.
  No favicon yet.
- Favicon: the same mark reversed out of a rounded tile in the accent red — static/
  favicon.svg, favicon-32.png and apple-touch-icon.png (180px), generated from the same
  path. A tile rather than a bare stroke, because ink on transparent disappears in a dark
  tab bar and a PNG cannot follow the colour scheme. Linked with absolute paths from
  base.html and 404.html.
- Favicon redrawn black on white: ink stroke (#1C1B18) on a white tile, same path. The red
  tile is gone.
- Icon links now carry ?v=<mtime of favicon.svg>, and /favicon.ico exists (16/32/48) for
  clients that ask for that address without reading the HTML. Browsers cache favicons in a
  store of their own, which is why an old one can survive a reload.
- proposals/logo-variant.html: three ways out of the pi reading — A stem past the foot,
  B foot longer than the bar, C two different floors — each beside a capital pi.
- VoxEU column dated 2025 on the Policy page. proposals/ deleted now the mark is settled.
- Policy link label lowercased to "lavoce"; the status line keeps lavoce.info.
- 2026-12-14: gas paper draft replaced with when_gas_is_expensive_20261214.pdf; the
  November copy removed from docs/papers so the old draft is no longer served.
- 2026-12-15: gas paper draft updated to when_gas_is_expensive_20261215.pdf; the 14
  December copy removed from papers/ and docs/papers (still in git history at d1bd11f).
