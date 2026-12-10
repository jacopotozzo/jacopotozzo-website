# Go-live: GitHub + Netlify

> SUPERSEDED in part: the site is live on GitHub Pages, not Netlify, because
> Netlify holds an orphaned claim on the domain. See notes/log.md from
> 2026-12-10 for what is actually running.

Decision (2026-12-04): host on **Netlify**, deploying from a **private GitHub
repository**. Both free at this size. No build runs on Netlify: the site is
built on this Mac and committed already built, in `site/`.

Everything on this Mac is ready: git repository initialised on branch `main`,
first commit made, `.gitignore` and `netlify.toml` in place.

---

## Step 1 — Create the GitHub repository (browser, ~2 min)

1. Go to <https://github.com/new>
2. Repository name: `jacopotozzo-website`
3. Visibility: **Private**
4. Do **not** tick "Add a README", ".gitignore" or "license" — the repository
   must be empty.
5. Click **Create repository**.

## Step 2 — Make an access token (browser, ~5 min)

Needed once, so this Mac can push. GitHub no longer accepts account passwords
over git.

1. Go to <https://github.com/settings/tokens?type=beta>
2. **Generate new token** → name it `mac-website`, expiration: whatever you
   prefer (`No expiration` is the least maintenance).
3. Repository access: **Only select repositories** → `jacopotozzo-website`.
4. Permissions → Repository permissions → **Contents: Read and write**.
5. Generate, then **copy the token** (it is shown only once).

## Step 3 — First push (Terminal, ~2 min)

Run these two commands. The second one asks for a username and a password:
username is your GitHub username, password is the **token** from step 2.
macOS stores it in the keychain, so this is asked only once.

    cd /Users/jacopotozzo/Dropbox/cl_projects/web
    git remote add origin https://github.com/<USERNAME>/jacopotozzo-website.git

    git push -u origin main

After this, Claude can push updates without the token being typed again.

## Step 4 — Connect Netlify (browser, ~5 min)

1. Log in at <https://app.netlify.com>. Old unused sites can stay; they cost
   nothing. If the old site also used this domain, remove the domain from it
   first (Site configuration → Domain management) or Netlify will refuse it.
2. **Add new site → Import an existing project → GitHub**. Authorise Netlify
   if asked, granting access to `jacopotozzo-website` only.
3. Netlify reads `netlify.toml`, so leave build command empty and publish
   directory `site`. Click **Deploy**.
4. Deploy takes ~30 seconds. The site is then live on a
   `random-name-123.netlify.app` address — check it before touching the domain.

## Step 5 — Point jacopotozzo.com at it (~10 min + waiting)

1. In Netlify: Site configuration → Domain management → **Add a custom domain**
   → `jacopotozzo.com`. Netlify then displays the exact DNS records to create.
   **Use the records Netlify shows**, not records remembered from elsewhere.
2. Log in wherever jacopotozzo.com is registered (whoever bills you for it —
   with Google Sites it is often Google Domains, now Squarespace Domains).
3. Keep DNS at the registrar (do **not** switch nameservers to Netlify: that
   would move any email/MX records on the domain too). Then:
   - replace the existing A record for the bare domain (`@`) with the Netlify
     A record — currently `75.2.60.5`, but confirm against Netlify's screen;
   - point `www` with a CNAME to your `*.netlify.app` address;
   - delete the old Google Sites records for `@` and `www`.
   - leave MX, TXT and any other records alone.
4. Netlify issues the HTTPS certificate automatically once DNS resolves.

## Timing

| Stage | Time |
|---|---|
| Steps 1–4 (repo, token, push, Netlify) | ~15–25 min of your own work |
| Live on a `.netlify.app` address | immediately after step 4 |
| DNS change takes effect | usually 15 min – 2 h; up to 24–48 h worst case |
| HTTPS certificate | automatic, 1–10 min after DNS resolves |

**Realistically: live on the real domain the same afternoon.** Budget one
hour of attention and allow until the next day before worrying.

## Afterwards

Updates become: you ask for a change in chat → Claude edits the content,
rebuilds `site/` and pushes → Netlify redeploys in ~30 seconds. Nothing for
you to do.

## Open points

- `.git/` now holds ~12 MB inside Dropbox. Dropbox and git can produce sync
  conflicts in `.git`. Harmless so far, but if Dropbox ever reports conflicted
  copies in `.git`, the project should move out of Dropbox.
- `figures/` is still empty: the home page shows the dashed PHOTO placeholder
  until a `figures/photo.jpg` is added.
- The Download CV button still points at the old Dropbox PDF.
