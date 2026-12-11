# Content status — what's real, what's placeholder

The site was built from `SYNC Website Aug 11 2026.pptx`. The deck referenced 12
Word documents ("Web Developer Briefs") that were **not included** with it, so
every page that depends on one has placeholder copy written from the deck's own
notes plus industry context.

Placeholder copy is marked `DRAFT` in the source. To find all of it:

```bash
grep -rn "DRAFT\|TODO" src/
```

---

## Confirmed from the deck (do not change without checking)

| Item | Source |
|---|---|
| Brand colors — Navy `#01234C`, Primary Blue `#0070D6`, Secondary Blue `#0152A2`, Dark Accent `#01356E`, Steel Blue `#27476C`, Metallic Gray `#8497AA` | Slide 2 |
| Logo artwork | Extracted from slide 3 (see *Logo* below) |
| Navigation: Markets, Solutions, About Us, Careers, Locations, Contact Us | Slide 3 |
| Six markets and their order | Slide 4 |
| Four solution categories and all 15 sub-capabilities, verbatim | Slide 5 graphic |
| Acquisition timeline and dates | Slide 7 |
| All three plant addresses, phone numbers, fax | Slide 10 |
| `HRCarsoncity@syncmfg.com`, `HR@syncmfg.com` | Slide 11 |
| ITAR and AS9100 | Slide 9 |
| Ohio and Mexico "coming soon" | Slide 10 map graphic |

---

## Missing documents → the pages waiting on them

| Document referenced in the deck | Page | File to edit |
|---|---|---|
| `Sync_Aerospace_Landing_Page_Web_Developer_Brief.docx` | /markets/aerospace | `src/lib/markets.ts` |
| `Sync_Defense_Landing_Page_Web_Developer_Brief.docx` | /markets/defense | `src/lib/markets.ts` |
| `Sync_Medical_Landing_Page_Web_Developer_Brief.docx` | /markets/medical | `src/lib/markets.ts` |
| `Sync_Utilities_Landing_Page_Web_Developer_Brief.docx` | /markets/utilities | `src/lib/markets.ts` |
| `Sync_Oil_Gas_Landing_Page_Web_Developer_Brief.docx` | /markets/oil-and-gas | `src/lib/markets.ts` |
| `Sync_Industrial_Landing_Page_Web_Developer_Brief.docx` | /markets/industrial | `src/lib/markets.ts` |
| `Sync_Plastic_Molding_Capability_Web_Developer_Brief.docx` | /solutions/molding | `src/lib/solutions.ts` |
| ~~`Sync_Manufacturing_Website_History_FINAL.docx`~~ ✅ replaced by Sept 26 deck copy | /about/history | `src/app/about/history/page.tsx` |
| ~~`Langdale_Holdings_Landing_Page_Web_Developer_Brief.docx`~~ ✅ replaced by Sept 26 deck copy | /about/langdale | `src/app/about/langdale/page.tsx` |
| ~~Canton acquisition announcement~~ ✅ added verbatim 2026-10-12 from `Canton Acquisition Announcement.docx` | /about/press/canton-acquisition | `src/lib/press.ts` |
| `Langdale_Holdings_Southwest_Plastics_Acquisition_FINAL.docx` | press release | `src/lib/press.ts` |
| `Langdale_Holdings_REDCO_Acquisition_FINAL.docx` | press release | `src/lib/press.ts` |
| `Langdale_Holdings_REDCO_Santa_Fe_Rubber_Acquisition_FINAL.docx` | press release | `src/lib/press.ts` |
| `Langdale_Holdings_Verona_Rubber_Works_Acquisition_FINAL.docx` | press release | `src/lib/press.ts` |

Because content is separated into `src/lib/*.ts`, replacing copy for a market or
a press release means editing one object — no layout work.

---

## Sept 26 update — applied from `Website Updates Sept 26.pptx`

Client-approved copy now on /about (hero, Who we are, four pillars),
/about/langdale (hero, platform, acquisition criteria, CTA) and /about/history
(hero and all three sections). SYNC Canton added to every location list; Mexico
removed. Hero photos from the slides are on About, Langdale, History and
Locations — see IMAGES.md.

**Counts are now generated from data.** "Four plants", "five companies",
"seven molding processes" etc. are computed from `src/lib/site.ts` and
`src/lib/solutions.ts`, so adding a location or acquisition updates every page.
Historical statements ("four companies unified in August 2026") were left as
written because they stay true.

Choices made that need a yes/no:

1. **Canton HR inbox** wasn't supplied, so Canton applicants are routed to
   `HR@syncmfg.com`. (Canton's phone, (330) 966-2111, was added 2026-10-11.)
2. ~~Canton acquisition date~~ — now October 1, 2026, per the announcement.
3. **Locations slogan.** The deck says "Background slogan" without the words; I
   used *"One network. Coast to coast."*
4. **"Remove Mexico but keep Coming soon"** was read as: drop Mexico, keep an
   unnamed *"More locations — Coming soon"* entry.
5. **Molding process count** went from "6" to "7" — the slide 5 list has seven
   items; the old 6 was a miscount.
6. **Quality wording** was softened from "AS9100 … across every SYNC facility"
   to "coordinated quality systems", since Canton's certification status is
   unknown. The header strip still says "AS9100 Certified · ITAR Registered".
7. ~~Latex dip molding isn't in the Solutions list~~ — added under Molding
   Solutions 2026-10-11.

## Oct 9 update — applied from the two `Website Update Oct 9` decks

Client-approved copy now on: the whole homepage (hero, stats band, Solutions,
Markets, Why SYNC, Locations, closing CTA), /contact (hero, RFQ intro, form
wording), /careers (hero, Working at SYNC, Why people choose SYNC), the
Newsroom hero (now "News & Updates") and the About timeline heading.

Design changes from the mockups: rotating homepage hero photos, faded photos
behind the Solutions and Markets cards, and state silhouettes behind the
Locations cards.

Not done, waiting on the client:

1. ~~Canton press release~~ — added 2026-10-12. Reworded 2026-12-07 at the
   client's direction (Nov 24): Canton is the first acquisition completed
   under the SYNC Manufacturing brand; all plants now operate under the
   broader SYNC platform.
2. **Plant photos / homepage photo ideas** — also SharePoint folders. The
   homepage rotation currently uses three existing photos; the list is
   `HOME_ROTATION` in `src/lib/heroes.ts`.
3. ~~Dip molding missing from Solutions~~ — added under Molding Solutions
   2026-10-11 at the client's direction.
4. The homepage mockup put "AS9100 Certified | ITAR Registered" beside the
   Request a Quote button; the site still shows it in the strip above the menu.

## November update — 13 landing pages + `November updates.pptx`

Every capability in Molding Solutions and Compounding & Bonding now has the
client's own landing page at `/solutions/<family>/<capability>`, word for word
from its Word document (see README, "Client landing pages"). Valve & Flow
Control is a new, seventh market at `/markets/valve-and-flow-control`.

Also applied: "Compression Molding" without the size in the name, the names
Rubber-to-Metal Bonding / Custom Rubber Rollers / Refurbished Rubber Rollers,
the capability order from the client's list, 46x46 → 48x48 everywhere, and
"Silicone molding" added to Blackstone (deck slide).

Choices made that the client may want to revisit:

1. The roller documents place roller work at Carson City, so Carson City now
   lists custom and refurbished rollers. Blackstone still lists rollers too
   (an earlier guess, see item 3 below).
2. Thermoplastic Injection Molding, Dip Molding and Valve & Flow Control came
   with no header photo; theirs are AI-generated (IMAGES.md) and can be
   swapped for real plant photos.
3. Several documents reuse the same photos, so some heroes repeat
   (thermoset, silicone, transfer and refurbished rollers).
4. The homepage and Markets copy still name six markets; the cards show seven
   plus a "Don't see your industry?" card that fills the last row.
5. The Thermoplastic document says Glendora holds AS9100; the Thermoset
   document lists three plants (no Canton). Both kept as written.
6. Cutting Solutions and Additional Capabilities have no documents yet and
   keep the short draft cards.

## Technical Center — 6 articles imported 2026-12-10 (live)

Six of the client's article packages (LEG-001, -006, -015, -016, -022, -023)
are live at `/technical-center`, word for word from part A of
each package (README, "Technical Center"). Before launch:

1. **Engineering sign-off is pending** for all six (each brief says so).
2. **Dates:** all six show December 10, 2026, their real launch date (set
   in `ARTICLES`, scripts/import-tech-articles.py).
3. **Images:** LEG-006, -015 and -016 use the client's photo
   (`public/images/technical/precision-molding.jpg`). LEG-001, -022 and -023
   reuse site photos pending the client's own approved photography (the
   briefs ask for specific shots); the hub uses `about`, which is
   AI-generated (IMAGES.md).
4. **Legacy redirects** are built from the client-approved map (README,
   "Legacy domain redirects") and take effect when the old domains are pointed
   at this Vercel project. Each article's JSON still keeps its legacy URL.
5. ~~Applications & Industries and Quality & Technical Standards have no
   articles yet~~: batch 2 fills both (LEG-012, LEG-004), so they lost
   noindex and joined the sitemap when batch 2 went live (2026-12-10).
6. DRAFT copy written for the build: the hub intro, the empty-topic text,
   the sidebar and CTA band wording.

## Technical Center batch 2 — 6 articles imported 2026-12-10 (live 2026-12-10)

LEG-002 (ABS), -003 (Delrin/acetal), -004 (defense supplier qualification),
-012 (medical device molding), -024 (transfer rubber molding) and -025
(rubber compression molding), live 2026-12-10 (the client approved publishing
them that day).
These packages embed their header photo in part A; the importer publishes it
with its alt text (README, "Technical Center"; photo provenance in IMAGES.md).
The photo captions are not published per the client (Dec 10); photo notes
belong in the brief.

1. **Dates:** all six show December 10, 2026, their real launch date (set
   in `ARTICLES`, scripts/import-tech-articles.py).
2. **Photos:** each brief asks to verify provenance/permissions (IMAGES.md
   quotes the notes); four name a preferred replacement image.

## Technical Center batch 3 — 6 articles imported 2026-12-10 (live 2026-12-10)

LEG-009 (Ryton/PPS), -010 (Ultem/PEI), -019 (replacing metal with engineered
plastics), -026 (rubber material selection), NEW-002 (rubber-to-metal
bonding design guidelines) and NEW-009 (rubber roller covering and
refurbishment), live 2026-12-10 (the client approved publishing them that
day). Same layout as batch 2 (embedded header photo, caption not published;
photo provenance in IMAGES.md).

1. **Dates:** all six show December 10, 2026, their real launch date (set
   in `ARTICLES`, scripts/import-tech-articles.py).
2. **Photos:** each brief asks to verify provenance/permissions (IMAGES.md
   quotes the notes); LEG-009, -010 and -019 name a preferred replacement.
   Four repeat a batch 2 photo (LEG-009/-003, LEG-010/-002, LEG-019/-004,
   NEW-002/LEG-024), so each pair shares a header photo (listings show none).
3. **NEW-002 and NEW-009 are new articles with no legacy URL to redirect.**
   Their brief's "Legacy source" is the REDCO service page they draw on
   (redco1.com/services/rubber-to-metal-bonding,
   redco1.com/refurbishing-rubber-rollers); it is stored in the JSON like a
   legacy URL, so leave NEW-xxx out of any redirect map. LEG-019 and LEG-026
   are rewrites as usual (southwestplastics.com, redco1.com).
4. **NEW-009's URL differs from its title — question to the client, no
   answer yet.** The brief's URL is
   `/technical-center/rubber-roller-covering-and-refurbishment`; the title is
   "Rubber Roller Manufacturing and Recovering: Regrind, Recover or Replace?".
   The article is live at that URL, so changing it later needs a redirect
   from the old URL.

## Technical Center batches 4–8 — 30 articles, LIVE 2026-12-10

Approved for launch 2026-12-10 (branch `technical-center-batch4`). Same layout as
batches 2 and 3 (embedded header photo, no caption in these packages; photo
provenance in IMAGES.md).

| Category | Articles in batches 4–8 | Total with the 18 live |
|---|---|---|
| Process Selection & Molding | LEG-013, -018, NEW-001, -005, -006, -014, -015, -018, -023 | 14 |
| Materials & Compounds | NEW-003, -007, -011, -016, -019, -020 | 14 |
| Tooling & Engineering | LEG-011, -017, NEW-004 | 5 |
| Applications & Industries | LEG-005, -007, -008, -014, NEW-008, -010, -021, -022 | 10 |
| Quality & Technical Standards | NEW-012, -013, -017, -024 | 5 |

1. **Dates are real.** All 30 show December 10, 2026 (`ARTICLES` in
   scripts/import-tech-articles.py), the day they were approved and launched.
2. **Engineering sign-off is pending** for all 30 (each brief's Status line).
3. **Legacy redirects.** Only the eight LEG articles have a real legacy URL
   (all southwestplastics.com); all are in the redirect map (README, "Legacy
   domain redirects"):
   - LEG-005 → /articles/plane-manufacturing
   - LEG-007 → /articles/overseas-manufacturing-delays-raises-injection-molding-demand-in-the-u.s.
   - LEG-008 → /articles/case-study-thermoset-plastics
   - LEG-011 → /articles/the-benefits-of-having-plastic-molds-engineered-and-manufactured-in-the-usa
   - LEG-013 → /2021-trends-in-micro-injection-molding (no /articles/)
   - LEG-014 → /articles/southwest-plastics-case-study
   - LEG-017 → /articles/a-commitment-to-protect-your-ip-bringing-home-manufacturing-to-the-u.s.
   - LEG-018 → /articles/a-primer-on-plastics-a-brief-history-of-plastic-injection-molding

   The 22 NEW articles have **no redirect**. NEW-001 to NEW-018 say "New
   article — no legacy article URL"; NEW-019 to NEW-024 name REDCO/Verona
   legacy items by ID only (LEG-029 to LEG-033, which we don't have) and say
   they are not (sole) redirect targets. Their text is stored as
   `legacy.title` with no URL.
4. **Closing button.** These packages end the closing section with a lone
   "Request a quote" paragraph linked to /contact (no "Explore …" link row).
   The importer treats it as a one-button row, so each article shows one
   "Request a quote" button (to the RFQ form, /contact#quote) rather than a
   text link plus the page's own button.
5. **Photos:** many repeat (IMAGES.md lists the groups). Resolved
   2026-12-11: the client sent replacement photos for NEW-004 (its embedded
   photo was only 500×500) and NEW-021 (its embedded photo showed another
   maker's name, "HILLS McCANNA"); both are set in `ARTICLES`. The
   replacements are pictures already on the site: NEW-004 now shares
   LEG-008's header photo and NEW-021 shares LEG-005's.
6. LEG-014's SEO title is 62 characters (the importer warns above 60).

## Things invented that need a decision before launch

These are placeholders that look real and will ship as fact if nobody checks
them.

1. **Email addresses.** Only `HRCarsoncity@` and `HR@` came from the deck.
   Invented: `HRBlackstone@syncmfg.com`, `HRGlendora@syncmfg.com`,
   `sales@syncmfg.com`, `info@syncmfg.com`. → `src/lib/site.ts`
2. **Press release dates.** The deck gave month and year only; each release is
   dated the 1st of that month. → `src/lib/press.ts`
3. **Per-plant capability lists.** Which processes actually run at Carson City
   vs. Blackstone vs. Glendora is an educated guess from the legacy company
   names. Operations should confirm. → `src/lib/site.ts`
4. **Market materials and applications.** Standard elastomer/plastic lists, not
   Sync's actual qualified compounds. → `src/lib/markets.ts`
5. **AS9100 / ITAR specifics.** No registrar, certificate number, scope
   statement or audit date — the page says "available on request" instead.
   → `src/app/about/quality/page.tsx`
6. **"Two business days" RFQ response** and **"Ohio / Mexico"** descriptions.
7. **Privacy policy.** Placeholder describing what the site actually does.
   Needs counsel review. → `src/app/privacy/page.tsx`
8. ~~Glendora naming~~ — resolved 2026-12-07: the client confirmed it is
   Southwest Plastics ("Southwest Mold" was the Tempe/MDI name).

---

## Logo

Done: the client supplied the vector logo `SYNC_Logo_Final.svg` on
2026-11-24. It replaced the earlier raster logo (extracted 2026-10-12 from the
artwork in `Canton Acquisition Announcement.docx`).

| File | What it is | Used by |
|---|---|---|
| `public/sync-logo.svg` | the client's file as supplied (whitespace only minified) | header |
| `public/sync-logo-white.svg` | same paths, every fill `#ffffff`, no gradients | navy footer |
| `public/sync-mark.svg` | the hexagon mark alone (4 gradient paths), square viewBox `7.14 12.64 684.72 684.72` | favicon |
| `public/sync-logo.png` | 800×258, transparent | schema.org Organization logo (must stay PNG) |
| `public/sync-logo-white.png` | 800×258, transparent | not referenced; kept as a raster copy |
| `public/sync-mark.png` | 256×256, transparent | PNG favicon fallback |
| `public/sync-mark-apple.png` | 180×180 on white, mark at about 80% | apple-touch-icon (iOS turns transparency black) |

The PNGs are generated from the SVGs. After changing an SVG, rebuild them with:

```bash
node scripts/build-logo-assets.mjs
```

and bump the `?v=` on the references (Header, Footer, `layout.tsx` icons,
`src/lib/seo.ts`).

`public/og.jpg` still carries the earlier white logo, which is visually the same.

## Photography

The site currently uses no product photography. The deck's "Solutions We
Provide" graphic contains excellent product shots (molded boots, O-rings, die-cut
gaskets, rollers, scan-to-part). Getting those original images would let the
solution pages carry real product imagery instead of icons alone.

Also worth requesting: plant exteriors/interiors for the Locations page, and
people-at-work shots for Careers.
