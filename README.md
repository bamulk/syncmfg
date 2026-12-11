# syncmfg.com

Marketing site for SYNC Manufacturing — Next.js 16 (App Router) + Tailwind v4 +
TypeScript. Built from `SYNC Website Aug 11 2026.pptx`.

**Read [CONTENT.md](./CONTENT.md) before editing copy** — a lot of the text is
placeholder standing in for Word documents that were never supplied.

## Running it

```bash
npm install && npm run dev
```

## Structure

```
src/
  app/
    page.tsx                    home
    markets/                    index + [slug] (7 markets)
    solutions/                  index + [slug] (4 families) + [slug]/[capability]
                                (one page per capability that has a client document)
    about/                      overview, langdale, history, quality, press/[slug]
    technical-center/           hub + [slug] (the 5 category pages and the articles)
    locations/  careers/  contact/  privacy/  supplier-terms/
    api/contact/route.ts        RFQ handler
    sitemap.ts  robots.ts  not-found.tsx
  components/
    Header.tsx  Footer.tsx      shell
    ui.tsx                      Container, PageHero, Card, CtaBand, CheckList…
    Icons.tsx                   inline SVG set
    QuoteForm.tsx               RFQ form (client); reads ?process= / ?market=
    LandingPage.tsx             renders a client landing page document
    TechnicalCenter.tsx         article body, article and topic cards
  content/landing/*.json        generated from the client's Word documents
  content/technical/            generated from the client's article packages
  lib/
    site.ts                     company facts, nav, locations, timeline
    markets.ts  solutions.ts  press.ts
    landing.ts  capabilities.ts landing page content + capability page helpers
    technical.ts                Technical Center articles + helpers
    technical-categories.ts     its 5 categories (also used by the menu)
scripts/
  deploy.py                     production deploy (see Deploying)
  import-landing-pages.py       Word documents → src/content/landing
  import-tech-articles.py       article packages → src/content/technical
  build-legacy-redirects.py     redirect map → src/content/legacy-redirects.json
  check-legacy-redirects.py     tests the legacy redirects on a running server
```

**All copy lives in `src/lib/`.** Pages read from those files, so updating a
market or press release is a data edit, not a layout edit. Adding a market to
`markets.ts` generates its page, nav entry, footer link and sitemap row
automatically.

### Client landing pages (Word documents)

Since November 2026 the client writes full landing pages as Word documents,
one per capability (plus Valve & Flow Control under Markets). They are
converted, word for word, by:

```
python3 -I scripts/import-landing-pages.py "<folder with the .docx files>"
```

The script maps each document to a page (`PAGES` at the top), extracts the
photos into `public/images/landing/<page>/`, and refuses to write anything if
a single paragraph of the document would be lost or changed. Heading sizes in
the document decide the structure (title, sections, sub-sections), bold lines
become card titles and buttons. To change a page, edit the document and re-run
the script; don't edit the JSON by hand. A capability gets its page by setting
`page:` in `solutions.ts`; a market by setting `page:` in `markets.ts`.

### Technical Center (Word article packages)

`/technical-center` publishes the client's technical articles. Each one
arrives as a Word "package" whose file name contains its article ID
(`LEG-006…docx` for a rewrite of a legacy article, `NEW-002…docx` for a new
one), and is converted, word for word, by:

```
python3 -I scripts/import-tech-articles.py "<folder with the LEG-*.docx / NEW-*.docx files>"
```

- **Only part "A / WEBSITE ARTICLE" is published:** the title (H1), the
  byline's category, the header photo (if embedded), the intro, the Heading2 sections with their paragraphs,
  lists and tables (first row = header), "Frequently asked questions" (bold
  question + answer in one paragraph) and the closing section with its link
  row ("Explore …  |  Request a quote"; "Request a quote" goes to the RFQ
  form). A closing paragraph that is only a linked "Request a quote" (batch 4
  onwards) is a row of one, so it becomes the button too. Links to
  syncmfg.com become site paths (any fixed page under `src/app`, e.g.
  `/locations`, plus capability, market and article pages); other links open
  in a new tab.
- **Part "B / PUBLICATION BRIEF" supplies the metadata:** the article URL (its
  last segment is the slug), the SEO title (used as the whole page title), the
  meta description, the search terms (keywords) and the "Legacy source". The
  legacy source is kept in the JSON (`legacy.title` and/or `legacy.url`, the
  URL only when the brief gives an http(s) one) for reference; the redirects
  themselves come from the client's map (see Legacy domain redirects). It comes as a title with the URL on the next line, a
  URL alone (batch 4 LEG-xxx), or prose with no URL (most NEW-xxx); a missing
  one never stops the import. NEW-xxx articles have no legacy article: a URL
  in their legacy source (NEW-002, NEW-009) is the REDCO service page the
  article draws on and must not be redirected. CONTENT.md lists which
  articles have a real legacy URL.
- **Header photo embedded in part A** (batch 2 onwards): a picture on its own
  line directly under the byline becomes the hero. The script writes it to
  `public/images/technical/<slug>.jpg` (JPEG quality 82, progressive, no
  metadata, at most 2000px wide; rewritten only when the bytes change) and
  uses Word's alt text (Edit Alt Text) as the alt text; it warns if the
  brief's "Alt text" line differs. An all-italic line right under the photo is
  its caption: captions are not published per the client (Dec 10), so the
  script drops it (noting "caption not published, per client") and leaves it
  out of the word-for-word check; photo notes belong in the brief. A package
  with no caption works the same. The script fails if the photo has no alt
  text, if its Word title names another article ID (a stale photo from a
  copied package), or if part A has any other picture (inline images aren't
  supported yet).
- **Parts C and D (social copy) are ignored** (newer packages have only C).
  The script fails if any text from B, C or D would reach the page.
- **`ARTICLES` at the top of the script** gives each article ID its
  `published` date and, optionally, a `hero` photo plus alt text, which
  overrides an embedded photo; with neither the script
  fails. The first six launched 2026-12-10 with real dates and came without
  photos: LEG-006, -015 and -016 use the client's photo
  (`public/images/technical/precision-molding.jpg`); the others reuse
  existing site photos. Batch 2 (LEG-002, -003, -004, -012, -024, -025) and
  batch 3 (LEG-009, -010, -019, -026, NEW-002, NEW-009) use their embedded
  photos; both batches went live 2026-12-10 with real dates. Batches 4–8 (30
  articles, LEG-005 to NEW-024; CONTENT.md) use their embedded photos too and
  went live 2026-12-10 with real dates.
- The script refuses to write anything if a paragraph of part A would be lost
  or changed, a category isn't one of the five, a slug clashes with a category
  or another article, or an internal link points to a page that doesn't exist.

Output is `src/content/technical/<slug>.json` plus the generated import list
`src/content/technical/index.ts`, read by `src/lib/technical.ts`. Both are
generated: don't edit them by hand, change the document and re-run. To add an
article, put its package in the folder, add an `ARTICLES` entry and re-run;
its page, topic listing and sitemap row follow. The hub groups articles by
topic: a jump row of topic links, then each topic's three newest cards and a
"View all n" link to its topic page. The five categories live in
`src/lib/technical-categories.ts` (and the script's `CATEGORIES`).

## Brand tokens

Defined once in `src/app/globals.css` under `@theme`, per the brand guide on
slide 2:

| Token | Hex | Use |
|---|---|---|
| `navy` | `#01234C` | headlines, primary text, footer |
| `blue` | `#0070D6` | buttons, links, CTAs |
| `blue-600` | `#0152A2` | supporting graphics |
| `navy-800` | `#01356E` | borders, dividers |
| `steel` | `#27476C` | secondary UI text |
| `gray-metal` | `#8497AA` | muted text, cube highlights |

Use `text-navy`, `bg-blue`, etc. Don't hardcode hex values in components.

## Contact form

`POST /api/contact` sends via Resend's REST API. Set in the hosting environment:

```
RESEND_API_KEY=...        # added by the Resend integration on Vercel
RESEND_EMAIL_DOMAIN=...   # added by the integration
CONTACT_TO=<the inbox that should receive RFQs>
CONTACT_FROM=...          # optional; defaults to rfq@<RESEND_EMAIL_DOMAIN>
```

Each submission sends two emails: the RFQ to `CONTACT_TO` (reply-to is the
customer), and a fixed-text confirmation to the customer (reply-to is
`CONTACT_TO`), which is the email the form tells them to reply to with drawings.
`syncmfg.com` must be verified in Resend first; the domain's DMARC policy is
`quarantine`, so unverified mail would land in spam.

Without those it logs submissions to the server console and still returns
success, so the form works in local dev. It validates required fields and email
format, and drops bot submissions via a honeypot field.

Drawings are deliberately **not** uploaded through the form — the confirmation
copy asks customers to reply to the email with attachments, which keeps
potentially ITAR-controlled prints off a public upload endpoint. If Sync wants
real uploads later, that should go to a private bucket with access controls, not
a public form.

### Google Analytics

GA4 is set by `site.googleAnalyticsId` in `src/lib/site.ts` and loads on
production deploys only (`VERCEL_ENV=production`), never locally or on previews.

Events sent:

- `generate_lead` — quote form submitted (`form`, `market`, `process`)
- `email_click` — a mailto: link clicked (`link_area`, `contact_category`)
- `phone_click` — a tel: link clicked (`link_area`)

No personal data or form contents are sent (no names, addresses, numbers or
messages). Mark `generate_lead`, `email_click` and `phone_click` as key events
in GA Admin. Don't also install the client's Google Tag Manager container
(`GTM-N3R6CPGQ`) with a GA4 tag, or page views will be counted twice.

## Legacy domain redirects

southwestplastics.com, redco1.com and veronarubberworks.com (apex and www) are
being retired: every old URL 301s, in one hop, to its page on
https://syncmfg.com. The rules only fire when the request's Host is a legacy
domain, so they **take effect only once that domain is added to the Vercel
project and its DNS points here**; until then nothing changes.

- **Data:** the client-approved map is kept in `docs/legacy-redirects/` (the
  CSV of 159 sitemap URLs and the .xlsx whose "Not in sitemaps" sheet adds 17
  more). `scripts/build-legacy-redirects.py` reads both, applies the approved
  changes listed in its `OVERRIDES` (service pages, supplier terms →
  `/supplier-terms`, current certificates → their PDFs) and writes
  `src/content/legacy-redirects.json`. `src/lib/legacy-redirects.ts` turns
  that into `redirects()` in `next.config.ts`, plus a catch-all per domain to
  the homepage for any path without a row.
- **Regenerate** after editing the map or the overrides (don't edit the JSON):
  `python3 -I scripts/build-legacy-redirects.py`
- **Check:** `npm run build && npx next start -p 4010`, then
  `python3 -I scripts/check-legacy-redirects.py http://127.0.0.1:4010 --live`.
  It requests every legacy URL with the legacy Host header (apex/www, with and
  without trailing slash), expects a single 301 to the mapped URL, checks
  unmapped paths, that syncmfg.com's own pages are untouched, and that every
  target answers 200 locally and (with `--live`) on syncmfg.com.
- Matching is case-insensitive, `%20` and a decoded space both match, and the
  request's query string is passed on to the target. `next.config.ts` sets
  `skipTrailingSlashRedirect` and re-adds Next's own trailing-slash rule after
  the legacy rules, so `/about-us/` on a legacy domain doesn't take an extra
  hop; syncmfg.com's `/about/` → `/about` (308) is unchanged.
- The certificate PDFs are in `public/documents/certificates/` and listed on
  /about/quality; replace or remove one when it expires (and its override).

## Deploying

The site is hosted on the client's Vercel project (`syncmfg`), live at
https://syncmfg.com. `www.syncmfg.com` and the old preview address
`syncmfg-pi.vercel.app` both redirect (308) to it. The project has **no Git
connection**, so pushing to GitHub does not deploy. Deploy the committed tree with:

```bash
python3 scripts/deploy.py
```

It needs `VERCEL_TOKEN=...` in `.env.local` (gitignored) and a clean working
tree. Set `site.url` in `src/lib/site.ts` if the domain changes — sitemap,
robots and Open Graph tags all read from it.

## Not built yet

- Product photography (icons only today) — see CONTENT.md
- Interactive careers page / job board — the deck asks for a generic landing
  page first, which is what this is
- Locations map graphic — the deck's map is Langdale-branded and shows legacy
  logos, so the page uses address cards with Google Maps links instead
