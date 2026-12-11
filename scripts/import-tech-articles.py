#!/usr/bin/env python3
"""
Turn the client's Technical Center article packages (Word) into site content.

    python3 -I scripts/import-tech-articles.py "<folder with the LEG-*.docx / NEW-*.docx files>"

Each package has three or four parts; only part A is published:

    A / WEBSITE ARTICLE      the article: Title, byline "By SYNC Manufacturing
                             |  <Category>", optionally the header photo on its
                             own line (embedded picture; its Word alt text is
                             the alt text) and optionally an all-italic caption
                             line under it (internal, never published: client
                             decision 2026-12-10; photo notes belong in part B),
                             then the intro, Heading2 sections with
                             paragraphs, ListNumber/ListBullet items and tables,
                             "Frequently asked questions" (bold question + answer
                             in one paragraph), and a closing section whose last
                             line may be a link row ("Explore …  |  Request a quote")
    B / PUBLICATION BRIEF    label/value lines: article URL, SEO title, meta
                             description, search terms, legacy source (and, in
                             packages with a photo, "Hero image" / "Alt text").
                             "Legacy source" is free text: a title with the URL
                             on the next line, a URL alone, or prose with no URL
                             (new articles); whatever is there is stored, a
                             missing one never fails the import
    C / SOCIAL DISTRIBUTION  never used (older packages also have D / LINKEDIN)

Writes src/content/technical/<slug>.json (one per article), the generated
import list src/content/technical/index.ts and, for packages with an embedded
header photo, public/images/technical/<slug>.jpg (only rewritten when its
bytes change). The client's wording is kept exactly: the script refuses to
write anything if a paragraph or run of part A would be lost or changed
(the photo caption excepted: it is internal and dropped on purpose), or if
text from parts B-D would end up on the page. Any other picture in part A is refused: inline images aren't supported.

ARTICLES below maps each article ID to its publication date and, optionally,
a header photo that overrides the one embedded in the package.
Re-run the script whenever the client sends revised packages.
"""
import io
import json
import math
import os
import re
import site
import sys
import zipfile
import xml.etree.ElementTree as ET
from urllib.parse import urlsplit

try:
    from PIL import Image, ImageOps
except ImportError:  # running with -I hides the user site-packages
    sys.path.append(site.getusersitepackages())
    from PIL import Image, ImageOps

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PR = "{http://schemas.openxmlformats.org/package/2006/relationships}"
DML = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
WP = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"

# The Technical Center categories, from the client's tracker ("Knowledge
# Center Map"). Keep in step with src/lib/technical-categories.ts.
CATEGORIES = {
    "Process Selection & Molding": "processes",
    "Materials & Compounds": "materials",
    "Tooling & Engineering": "tooling",
    "Applications & Industries": "applications",
    "Quality & Technical Standards": "quality",
}

# One entry per article package. `published` is the date shown on the page
# and in search results. The first six articles and batches 2 and 3 have real
# dates (all launched 2026-12-10, client approval the same day). Batches 4-8
# (the 30 entries at the end) are preview only: their 2026-12-10 is a
# placeholder, so set the real date at launch.
# `hero` (optional) is a photo (path under public/) and alt text describing
# that photo. It overrides the header photo embedded in the package; without
# it the embedded photo is used (written to public/images/technical/<slug>.jpg),
# and a package with neither fails. The first six came without photos, so
# LEG-006, -015 and -016 use the client's supplied photo and the others reuse
# existing site photos; batches 2 to 8 have their photos embedded.
# IDs are LEG-nnn (rewrites of legacy pages) or NEW-nnn (new articles).
ARTICLES = {
    "LEG-001": dict(
        published="2026-12-10",
        hero=("/images/landing/thermoset-molding/hero.jpg",
              "Orange and green molded thermoset plastic components with ribbed walls on a steel surface"),
    ),
    "LEG-006": dict(
        published="2026-12-10",
        hero=("/images/technical/precision-molding.jpg",
              "SYNC operator setting up an injection molding machine at its touchscreen control panel, with black molded parts on the bench and in a bin"),
    ),
    "LEG-015": dict(
        published="2026-12-10",
        hero=("/images/technical/precision-molding.jpg",
              "Operator in a SYNC shirt running a SYNC Manufacturing injection molding machine from its touchscreen, with a bin of black molded parts in front"),
    ),
    "LEG-016": dict(
        published="2026-12-10",
        hero=("/images/technical/precision-molding.jpg",
              "SYNC operator at the touchscreen controls of an injection molding machine, beside a bench of black molded plastic parts and a bin of finished parts"),
    ),
    "LEG-022": dict(
        published="2026-12-10",
        hero=("/images/landing/rubber-molding/hero.jpg",
              "Molded rubber seals, gaskets, a diaphragm and bellows in black, orange, green and yellow"),
    ),
    "LEG-023": dict(
        published="2026-12-10",
        hero=("/images/landing/rubber-compounding/hero.jpg",
              "SYNC operator milling a sheet of rubber compound on a two-roll mill"),
    ),
    # batch 2: launched 2026-12-10 (real date)
    "LEG-002": dict(published="2026-12-10"),
    # batch 2: launched 2026-12-10 (real date)
    "LEG-003": dict(published="2026-12-10"),
    # batch 2: launched 2026-12-10 (real date)
    "LEG-004": dict(published="2026-12-10"),
    # batch 2: launched 2026-12-10 (real date)
    "LEG-012": dict(published="2026-12-10"),
    # batch 2: launched 2026-12-10 (real date)
    "LEG-024": dict(published="2026-12-10"),
    # batch 2: launched 2026-12-10 (real date)
    "LEG-025": dict(published="2026-12-10"),
    # batch 3: launched 2026-12-10 (real date)
    "LEG-009": dict(published="2026-12-10"),
    # batch 3: launched 2026-12-10 (real date)
    "LEG-010": dict(published="2026-12-10"),
    # batch 3: launched 2026-12-10 (real date)
    "LEG-019": dict(published="2026-12-10"),
    # batch 3: launched 2026-12-10 (real date)
    "LEG-026": dict(published="2026-12-10"),
    # batch 3: launched 2026-12-10 (real date)
    "NEW-002": dict(published="2026-12-10"),
    # batch 3: launched 2026-12-10 (real date)
    "NEW-009": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "LEG-005": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "LEG-007": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "LEG-008": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "LEG-011": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "LEG-013": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "LEG-014": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "LEG-017": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "LEG-018": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "NEW-001": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "NEW-003": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "NEW-004": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "NEW-005": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "NEW-006": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "NEW-007": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "NEW-008": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "NEW-010": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "NEW-011": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "NEW-012": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "NEW-013": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "NEW-014": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "NEW-015": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "NEW-016": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "NEW-017": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "NEW-018": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "NEW-019": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "NEW-020": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "NEW-021": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "NEW-022": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "NEW-023": dict(published="2026-12-10"),
    # batches 4–8: preview only — set the real date at launch
    "NEW-024": dict(published="2026-12-10"),
}

QUOTE_HREF = "/contact#quote"
SITE_HOSTS = {"syncmfg.com", "www.syncmfg.com"}
WORDS_PER_MINUTE = 225
FAQ_HEADING = "frequently asked questions"
# Paragraph styles that are plain body text in part A.
BODY_STYLES = {"", "Normal", "BodyText", "ListParagraph"}
# Elements inside a paragraph that carry no text and can be skipped.
SKIP_IN_P = {"pPr", "bookmarkStart", "bookmarkEnd", "proofErr", "permStart", "permEnd"}
# Pictures (DrawingML, VML, embedded objects).
MEDIA_TAGS = {W + "drawing", W + "pict", W + "object"}
# Header photos written from the packages: public/images/technical/<slug>.jpg
HERO_DIR = ("images", "technical")
HERO_MAX_W = 2000
HERO_QUALITY = 82


def fail(msg):
    raise SystemExit(f"ERROR: {msg}")


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower().replace("&", "and")).strip("-")


# ------------------------------------------------------------------ routes

def site_routes():
    """Internal paths an article may link to, read from the site's own data."""
    with open(os.path.join(REPO, "src", "lib", "solutions.ts")) as f:
        sol_src = f.read()
    with open(os.path.join(REPO, "src", "lib", "markets.ts")) as f:
        mkt_src = f.read()
    families = [(m.start(), m.group(1)) for m in
                re.finditer(r'slug:\s*"([^"]+)",\s*name:\s*"[^"]*",\s*seoTitle:', sol_src)]
    if not families:
        fail("could not read the solution families from src/lib/solutions.ts")
    capabilities = {}  # path -> capability name
    for n, (pos, fam) in enumerate(families):
        end = families[n + 1][0] if n + 1 < len(families) else len(sol_src)
        for m in re.finditer(r'slug:\s*"([^"]+)",\s*page:\s*"[^"]+",\s*name:\s*"([^"]+)"', sol_src[pos:end]):
            capabilities[f"/solutions/{fam}/{m.group(1)}"] = m.group(2)
    paths = {"/", "/solutions", "/markets", "/contact", "/technical-center"}
    # Fixed pages (src/app/**/page.tsx outside dynamic [segments]), e.g. /locations.
    app_dir = os.path.join(REPO, "src", "app")
    for dirpath, dirnames, filenames in os.walk(app_dir):
        rel = os.path.relpath(dirpath, app_dir)
        segs = [] if rel == "." else rel.split(os.sep)
        if "page.tsx" in filenames and not any(x.startswith(("[", "(", "_", "@")) for x in segs):
            paths.add("/" + "/".join(segs))
    paths |= {f"/solutions/{fam}" for _, fam in families}
    paths |= set(capabilities)
    paths |= {f"/markets/{s}" for s in re.findall(r'^\s+slug:\s*"([^"]+)"', mkt_src, re.M)}
    paths |= {f"/technical-center/{s}" for s in CATEGORIES.values()}
    return paths, capabilities


def check_internal(path, routes, article_paths):
    bare = re.split(r"[?#]", path)[0].rstrip("/") or "/"
    if bare in routes or bare in article_paths or bare == "/about" or bare.startswith("/about/"):
        return
    fail(f"internal link to {path!r}, which is not a page on the site")


# ----------------------------------------------------------------- reading

def is_on(rpr, tag):
    el = rpr.find(W + tag) if rpr is not None else None
    return el is not None and el.get(W + "val") not in ("0", "false", "none")


def run_text(r):
    out = ""
    for x in r.iter():
        if x.tag == W + "t":
            out += x.text or ""
        elif x.tag in (W + "tab", W + "br", W + "cr"):
            out += " "
        elif x.tag in (W + "instrText", W + "fldChar", W + "drawing", W + "object", W + "pict"):
            fail(f"unsupported content in a run ({x.tag.split('}')[1]}); simplify the document")
    return out


def para_runs(p, rels):
    """A paragraph as (text, bold, italic, href) runs, hyperlinks resolved."""
    out = []

    def add(r, href):
        rpr = r.find(W + "rPr")
        out.append((run_text(r), is_on(rpr, "b"), is_on(rpr, "i"), href))

    for ch in p:
        tag = ch.tag.split("}")[1]
        if ch.tag == W + "r":
            add(ch, None)
        elif ch.tag == W + "hyperlink":
            rid, anchor = ch.get(R + "id"), ch.get(W + "anchor")
            if rid:
                if rid not in rels:
                    fail(f"hyperlink {rid} has no target in document.xml.rels")
                href = rels[rid]
            elif anchor:
                fail(f"hyperlink to a bookmark ({anchor!r}) inside the document is not supported")
            else:
                href = None
            for r in ch:
                if r.tag == W + "r":
                    add(r, href)
                elif r.tag.split("}")[1] not in SKIP_IN_P:
                    fail(f"unsupported element {r.tag} inside a hyperlink")
        elif tag not in SKIP_IN_P:
            fail(f"unsupported element <w:{tag}> in a paragraph (tracked changes or fields?); "
                 f"accept changes and simplify the document")
    return out


def brief_runs(p):
    """Part B paragraph runs: text and bold only (links there are notes)."""
    out = []
    for r in p.iter(W + "r"):
        rpr = r.find(W + "rPr")
        out.append(("".join(x.text or "" for x in r.iter(W + "t")), is_on(rpr, "b"), False, None))
    return out


def para_style(p):
    ppr = p.find(W + "pPr")
    st = ppr.find(W + "pStyle") if ppr is not None else None
    return st.get(W + "val") if st is not None else ""


def list_kind(p, style, numfmt):
    """'ol', 'ul' or None."""
    if style.startswith("ListNumber"):
        return "ol"
    if style.startswith("ListBullet"):
        return "ul"
    num = p.find(f"{W}pPr/{W}numPr")
    if num is None:
        return None
    lvl = num.find(W + "ilvl")
    if lvl is not None and lvl.get(W + "val") != "0":
        fail("nested list items are not supported")
    nid = num.find(W + "numId")
    fmt = numfmt.get(nid.get(W + "val") if nid is not None else None)
    return "ul" if fmt == "bullet" else "ol"


def numbering_formats(z):
    """numId -> numFmt of level 0, for lists not marked by a List style."""
    if "word/numbering.xml" not in z.namelist():
        return {}
    root = ET.fromstring(z.read("word/numbering.xml"))
    abstract = {}
    for a in root.iter(W + "abstractNum"):
        lvl = next((l for l in a.iter(W + "lvl") if l.get(W + "ilvl") == "0"), None)
        fmt = lvl.find(W + "numFmt") if lvl is not None else None
        abstract[a.get(W + "abstractNumId")] = fmt.get(W + "val") if fmt is not None else None
    out = {}
    for n in root.iter(W + "num"):
        aid = n.find(W + "abstractNumId")
        out[n.get(W + "numId")] = abstract.get(aid.get(W + "val") if aid is not None else None)
    return out


def has_media(el):
    return any(x.tag in MEDIA_TAGS for x in el.iter())


def embedded_image(p, z, rels_root, name):
    """The picture in a picture-only paragraph of part A: its bytes, the
    zip member they came from, and Word's alt text (docPr descr) and title."""
    media = [x for x in p.iter() if x.tag in MEDIA_TAGS]
    blips = list(p.iter(DML + "blip"))
    if len(media) != 1 or media[0].tag != W + "drawing" or len(blips) != 1:
        fail(f"{name}: the picture line in part A must hold exactly one inserted picture")
    rid = blips[0].get(R + "embed")
    if not rid or blips[0].get(R + "link"):
        fail(f"{name}: the picture in part A is linked, not embedded in the document")
    # Resolve only this id: the packages carry stale relationships.
    rel = next((r for r in rels_root.iter(PR + "Relationship") if r.get("Id") == rid), None)
    if rel is None:
        fail(f"{name}: picture {rid} has no target in document.xml.rels")
    target = rel.get("Target") or ""
    if rel.get("TargetMode") == "External" or not rel.get("Type", "").endswith("/image"):
        fail(f"{name}: picture {rid} is not an image stored in the document ({target!r})")
    if (not target or target.startswith(("/", "\\")) or ".." in re.split(r"[\\/]", target)
            or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target)):
        fail(f"{name}: picture {rid} has an unsafe target {target!r}")
    member = f"word/{target}"
    if member not in z.namelist():
        fail(f"{name}: picture {rid} points at {member}, which is not in the file")
    doc_pr = next(p.iter(WP + "docPr"), None)
    return {
        "member": member,
        "data": z.read(member),
        "descr": norm(doc_pr.get("descr") or "") if doc_pr is not None else "",
        "title": norm(doc_pr.get("title") or "") if doc_pr is not None else "",
    }


def read_package(path):
    """Split the document into parts A, B and C/D, as lists of items.

    Items: ("p", style, runs, listkind), ("image", embedded_image(...)) or
    ("table", rows) where rows is a list of rows, each a list of cells, each a
    list of paragraph run lists.
    """
    name = os.path.basename(path)
    z = zipfile.ZipFile(path)
    root = ET.fromstring(z.read("word/document.xml"))
    rels_root = ET.fromstring(z.read("word/_rels/document.xml.rels"))
    # Only targets of r:ids actually used in part A are ever resolved; the
    # packages were cloned from each other and carry stale relationships.
    rels = {r.get("Id"): r.get("Target") for r in rels_root.iter(PR + "Relationship")
            if r.get("TargetMode") == "External"}
    numfmt = numbering_formats(z)
    parts = {"pre": [], "A": [], "B": [], "CD": []}
    part = "pre"
    for el in root.find(W + "body"):
        if el.tag == W + "p":
            text = norm("".join(x.text or "" for x in el.iter(W + "t")))
            if text.startswith("A / WEBSITE ARTICLE"):
                part = "A"
                continue
            if text.startswith("B / PUBLICATION BRIEF"):
                if part == "A":
                    part = "B"
                continue
            if re.match(r"^[CD] / ", text):
                part = "CD"
                continue
            if part in ("pre", "CD"):
                parts[part].append(("p", "", [(text, False, False, None)], None))
                continue
            if part == "B":
                parts["B"].append(("p", para_style(el), brief_runs(el), None))
                continue
            if has_media(el):
                if text:
                    fail(f"{name}: a picture shares a line with text in part A ({text[:60]!r}); "
                         f"inline images aren't supported yet, only the header photo on its "
                         f"own line under the byline")
                parts["A"].append(("image", embedded_image(el, z, rels_root, name)))
                continue
            style = para_style(el)
            parts["A"].append(("p", style, para_runs(el, rels), list_kind(el, style, numfmt)))
        elif el.tag == W + "tbl":
            if part != "A":
                cells = [norm("".join(x.text or "" for x in tc.iter(W + "t"))) for tc in el.iter(W + "tc")]
                parts[part].extend(("p", "", [(c, False, False, None)], None) for c in cells)
                continue
            if has_media(el):
                fail(f"{name}: a picture inside a table in part A; inline images aren't supported yet")
            rows = []
            for tr in el.findall(W + "tr"):
                row = []
                for tc in tr.findall(W + "tc"):
                    tcpr = tc.find(W + "tcPr")
                    if tcpr is not None and (tcpr.find(W + "gridSpan") is not None or tcpr.find(W + "vMerge") is not None):
                        fail("merged table cells are not supported")
                    if tc.find(f".//{W}tbl") is not None:
                        fail("nested tables are not supported")
                    row.append([para_runs(p, rels) for p in tc.findall(W + "p")])
                rows.append(row)
            parts["A"].append(("table", rows))
        elif el.tag == W + "sectPr":
            continue
        elif part == "A":
            fail(f"unsupported element {el.tag} in part A")
    if not parts["A"]:
        fail(f"{name}: no 'A / WEBSITE ARTICLE' part found")
    if not parts["B"]:
        fail(f"{name}: no 'B / PUBLICATION BRIEF' part found")
    return parts


# --------------------------------------------------------------- inlines

def to_href(url, routes, article_paths):
    u = urlsplit(url.strip())
    if u.scheme in ("http", "https") and u.hostname in SITE_HOSTS:
        path = (u.path or "/") + (f"?{u.query}" if u.query else "") + (f"#{u.fragment}" if u.fragment else "")
        check_internal(path, routes, article_paths)
        return path
    if u.scheme in ("http", "https", "mailto") and (u.netloc or u.scheme == "mailto"):
        return url.strip()
    fail(f"unsupported link target {url!r}")


def inlines(runs, ctx):
    """Runs -> Inline[]: adjacent runs with the same formatting merged,
    whitespace collapsed, the paragraph's outer whitespace trimmed."""
    out = []
    for text, bold, italic, href in runs:
        if not text:
            continue
        item = {"text": re.sub(r"\s+", " ", text)}
        if bold:
            item["bold"] = True
        if italic:
            item["italic"] = True
        if href:
            item["href"] = to_href(href, *ctx)
        if out and {k: v for k, v in out[-1].items() if k != "text"} == {k: v for k, v in item.items() if k != "text"}:
            out[-1]["text"] = re.sub(r" +", " ", out[-1]["text"] + item["text"])
        else:
            out.append(item)
    if out:
        out[0]["text"] = out[0]["text"].lstrip()
        out[-1]["text"] = out[-1]["text"].rstrip()
    # Whitespace-only runs between two formatted runs: keep as plain spaces
    # but drop empty leftovers.
    return [i for i in out if i["text"]]


def plain(inl):
    return norm("".join(i["text"] for i in inl))


def runs_text(runs):
    return norm("".join(t for t, *_ in runs))


def link_row(runs):
    """A closing link row ("Explore X  |  Request a quote"): one segment per
    "|"-separated label, with the hyperlink(s) on it. None if not a row.
    A paragraph that is only one fully linked "Request a quote" or
    "Explore …" (batch 4 onwards) is a row of one."""
    if "|" not in "".join(t for t, *_ in runs):
        label = runs_text(runs)
        if (re.match(r"^(explore\b|request a quote$)", label, re.I)
                and all(h for t, _, _, h in runs if t.strip())):
            return [(label, {h for t, _, _, h in runs if t.strip()})]
        return None
    segs, cur = [], {"text": "", "hrefs": set(), "unlinked": ""}
    for t, _, _, h in runs:
        for k, piece in enumerate(t.split("|")):
            if k:
                segs.append(cur)
                cur = {"text": "", "hrefs": set(), "unlinked": ""}
            cur["text"] += piece
            if h and piece.strip():
                cur["hrefs"].add(h)
            elif not h:
                cur["unlinked"] += piece
    segs.append(cur)
    segs = [s for s in segs if norm(s["text"])]
    if len(segs) < 2:
        return None
    for s in segs:
        label = norm(s["text"])
        fully_linked = not norm(s["unlinked"])
        if not fully_linked and not re.match(r"^(explore\b|request a quote$)", label, re.I):
            return None
    return [(norm(s["text"]), s["hrefs"]) for s in segs]


def simple_cell(inl):
    """A cell is a plain string unless it carries a link or mixed formatting."""
    if any(i.get("href") or i.get("italic") for i in inl):
        return inl
    if len({bool(i.get("bold")) for i in inl}) > 1:
        return inl
    return plain(inl)


# ------------------------------------------------------------- structuring

def parse_brief(items):
    brief, legacy_url_next = {}, False
    for _, _, runs, _ in items:
        text = runs_text(runs)
        if not text:
            continue
        if legacy_url_next:
            legacy_url_next = False
            # Older briefs: "Legacy source  <title>" then the URL on its own
            # line. Newer ones put the URL (or prose) on the label line itself.
            if not any(b and t.strip() for t, b, *_ in runs) and re.match(r"^https?://\S+$", text):
                brief["Legacy URL"] = text
                continue
        lead = ""
        for t, bold, *_ in runs:
            if not bold:
                break
            lead += t
        m = re.match(r"^(.+?)\s{2,}(.*)$", "".join(t for t, *_ in runs).strip())
        if lead.strip() and m and norm(m.group(1)) == norm(lead):
            label, value = norm(m.group(1)), norm(m.group(2))
            if label in brief:
                fail(f"brief has '{label}' twice")
            brief[label] = value
            if label == "Legacy source":
                legacy_url_next = True
    return brief


def is_caption(it):
    """A line of text whose every non-empty run is italic (no links)."""
    if it[0] != "p" or it[1] not in BODY_STYLES or it[3]:
        return False
    runs = [r for r in it[2] if r[0].strip()]
    return bool(runs) and all(r[2] and not r[3] for r in runs)


def encode_hero(art_id, data):
    """The embedded photo as the site's JPEG: RGB, at most HERO_MAX_W wide
    (never upscaled), progressive, no metadata. Returns (bytes, w, h)."""
    try:
        with Image.open(io.BytesIO(data)) as src_im:
            im = ImageOps.exif_transpose(src_im).convert("RGB")
    except Exception as e:  # noqa: BLE001 - any decoder error means a bad file
        fail(f"{art_id}: the header photo could not be read ({e})")
    if im.width > HERO_MAX_W:
        im = im.resize((HERO_MAX_W, round(im.height * HERO_MAX_W / im.width)), Image.LANCZOS)
    # Rebuild from raw pixels so no EXIF, ICC or comment travels along.
    clean = Image.frombytes("RGB", im.size, im.tobytes())
    out = io.BytesIO()
    clean.save(out, "JPEG", quality=HERO_QUALITY, optimize=True, progressive=True)
    return out.getvalue(), clean.width, clean.height


def build(art_id, cfg, parts, routes, capabilities, article_paths):
    ctx = (routes, article_paths)
    items = parts["A"]
    brief = parse_brief(parts["B"])
    for need in ("Article ID / category", "Proposed article URL", "SEO title", "Meta description"):
        if not brief.get(need):
            fail(f"{art_id}: brief is missing '{need}'")

    # Title and byline
    if not items or items[0][0] != "p" or items[0][1] != "Title":
        fail(f"{art_id}: part A must start with a Title paragraph")
    title = runs_text(items[0][2])
    if len(items) < 2 or items[1][0] != "p":
        fail(f"{art_id}: no byline after the title")
    byline = runs_text(items[1][2])
    m = re.match(r"^By SYNC Manufacturing\s*\|\s*(.+)$", byline)
    if not m:
        fail(f"{art_id}: byline {byline!r} is not 'By SYNC Manufacturing  |  <Category>'")
    category_name = m.group(1).strip()
    if category_name not in CATEGORIES:
        fail(f"{art_id}: category {category_name!r} is not one of {list(CATEGORIES)}")
    m = re.match(r"^((?:LEG|NEW)-\d+)\s*/\s*(.+?)\s*(\((?:Proposed\s+)?P\d\))?$", brief["Article ID / category"])
    if not m or m.group(1) != art_id:
        fail(f"{art_id}: brief's Article ID is {brief['Article ID / category']!r}")
    if m.group(2) != category_name:
        fail(f"{art_id}: brief's category {m.group(2)!r} differs from the byline's {category_name!r}")

    # Header photo embedded in part A: a picture-only line directly under the
    # byline, optionally followed by an all-italic caption line. The caption is
    # internal, not published (client decision 2026-12-10): it is recognised so
    # it isn't taken for the intro, then dropped and left out of the
    # word-for-word check on both sides.
    image_at = [n for n, it in enumerate(items) if it[0] == "image"]
    if len(image_at) > 1:
        fail(f"{art_id}: {len(image_at)} pictures in part A; only one header photo, on its own "
             f"line directly under the byline, is supported (inline images aren't supported yet)")
    if image_at and image_at[0] != 2:
        fail(f"{art_id}: a picture in part A that is not the header photo directly under the "
             f"byline; inline images aren't supported yet")
    embedded, consumed, skip = None, set(image_at), set()
    if image_at:
        img = items[2][1]
        if not img["descr"]:
            fail(f"{art_id}: the header photo has no alt text (in Word: Edit Alt Text)")
        others = sorted(set(re.findall(r"(?:LEG|NEW)-\d+", img["title"] or "")) - {art_id})
        if others:
            fail(f"{art_id}: the header photo's title {img['title']!r} names {', '.join(others)}; "
                 f"a stale photo from a copied package?")
        embedded = dict(img, caption=False)
        if len(items) > 3 and is_caption(items[3]) and runs_text(items[3][2]):
            embedded["caption"] = True
            consumed.add(3)
            skip.add(3)
        if brief.get("Alt text") and norm(brief["Alt text"]) != img["descr"]:
            print(f"WARNING {art_id}: the brief's Alt text {brief['Alt text']!r} differs from the "
                  f"photo's alt text in Word {img['descr']!r}; using Word's")

    m = re.match(r"^https://syncmfg\.com/technical-center/([a-z0-9]+(?:-[a-z0-9]+)*)$", brief["Proposed article URL"])
    if not m:
        fail(f"{art_id}: proposed URL {brief['Proposed article URL']!r} is not https://syncmfg.com/technical-center/<slug>")
    slug = m.group(1)

    # Legacy source: not published, kept for a future redirect map. Store
    # what the brief has; `url` only when it is an http(s) URL.
    legacy = {}
    source = brief.get("Legacy source", "")
    if re.match(r"^https?://\S+$", source):
        legacy["url"] = source
    elif source:
        legacy["title"] = source
    if brief.get("Legacy URL"):
        legacy["url"] = brief["Legacy URL"]

    keywords = []
    for label in ("Primary keyword", "Target search terms", "Supporting terms"):
        for k in brief.get(label, "").split(";"):
            k = k.strip().rstrip(".").strip()
            if k and k.lower() not in [x.lower() for x in keywords]:
                keywords.append(k)

    # Body: intro paragraphs, then h2 sections
    blocks, faq, h2_ids = [], None, set()
    sections = []  # (heading, items)
    intro = []
    cur = None
    for n, it in enumerate(items[2:], 2):
        if n in consumed:
            continue
        if it[0] == "p" and it[1] == "Heading2":
            cur = (runs_text(it[2]), [])
            sections.append(cur)
        elif it[0] == "p" and it[1].startswith("Heading") or it[0] == "p" and it[1] == "Title":
            fail(f"{art_id}: unsupported heading style {it[1]!r}: {runs_text(it[2])[:60]!r}")
        else:
            (cur[1] if cur else intro).append(it)
    if len(sections) < 2:
        fail(f"{art_id}: expected sections plus a closing section")

    def body_blocks(its, where):
        out = []
        for it in its:
            if it[0] == "table":
                rows = it[1]
                cells = [[simple_cell(inlines([r for p in cell for r in p + [(" ", False, False, None)]], ctx))
                          for cell in row] for row in rows]
                head = cells[0]
                if any(not isinstance(h, str) for h in head):
                    fail(f"{art_id}: table header cells may not contain links in {where!r}")
                if any(len(r) != len(head) for r in cells):
                    fail(f"{art_id}: table rows have different lengths in {where!r}")
                bold_first = all(
                    all(r[1] for p in row[0] for r in p if r[0].strip()) and any(r[0].strip() for p in row[0] for r in p)
                    for row in rows[1:])
                blk = {"type": "table", "head": head, "rows": cells[1:]}
                if bold_first:
                    blk["rowHeader"] = True
                out.append(blk)
                continue
            _, style, runs, kind = it
            inl = inlines(runs, ctx)
            if not inl:
                continue  # empty paragraph or line break only
            if style not in BODY_STYLES and not kind:
                fail(f"{art_id}: unsupported paragraph style {style!r}: {plain(inl)[:60]!r}")
            if kind:
                if out and out[-1]["type"] == kind:
                    out[-1]["items"].append(inl)
                else:
                    out.append({"type": kind, "items": [inl]})
            else:
                out.append({"type": "p", "content": inl})
        return out

    blocks += body_blocks(intro, "intro")
    if not blocks or blocks[0]["type"] != "p":
        fail(f"{art_id}: no intro paragraph under the byline")
    summary = plain(blocks[0]["content"])

    closing_heading, closing_items = sections[-1]
    if norm(closing_heading).lower() == FAQ_HEADING:
        fail(f"{art_id}: the last section is the FAQ; expected a closing section after it")
    for heading, its in sections[:-1]:
        if norm(heading).lower() == FAQ_HEADING:
            if faq is not None:
                fail(f"{art_id}: two FAQ sections")
            faq = []
            for it in its:
                if it[0] != "p" or it[3]:
                    fail(f"{art_id}: the FAQ may only contain question paragraphs")
                inl = inlines(it[2], ctx)
                if not inl:
                    continue
                if not inl[0].get("bold") or len(inl) < 2:
                    fail(f"{art_id}: FAQ paragraph without a bold question: {plain(inl)[:60]!r}")
                q = inl[0]["text"].strip()
                a = inl[1:]
                a[0]["text"] = a[0]["text"].lstrip()
                a = [i for i in a if i["text"]]
                if not a:
                    fail(f"{art_id}: FAQ question without an answer: {q!r}")
                faq.append({"q": q, "a": a})
            if not faq:
                fail(f"{art_id}: empty FAQ section")
            continue
        hid = slugify(heading)[:60].rstrip("-") or "section"
        base, n = hid, 2
        while hid in h2_ids or hid == "faq":
            hid, n = f"{base}-{n}", n + 1
        h2_ids.add(hid)
        blocks.append({"type": "h2", "id": hid, "text": norm(heading)})
        blocks += body_blocks(its, heading)
    if faq is None:
        fail(f"{art_id}: no 'Frequently asked questions' section")

    # Closing: paragraphs, then an optional link row "A  |  B"
    closing = {"heading": norm(closing_heading), "body": [], "links": []}
    for it in closing_items:
        if it[0] != "p" or it[3]:
            fail(f"{art_id}: the closing section may only contain paragraphs")
        runs = it[2]
        text = runs_text(runs)
        if not text:
            continue
        row = link_row(runs)
        if row is None:
            if closing["links"]:
                fail(f"{art_id}: text after the closing link row: {text[:60]!r}")
            closing["body"].append(inlines(runs, ctx))
            continue
        for label, hrefs in row:
            if len(hrefs) > 1:
                fail(f"{art_id}: link-row label {label!r} has more than one hyperlink")
            if label.lower() == "request a quote":
                href = QUOTE_HREF
            elif hrefs:
                href = to_href(next(iter(hrefs)), *ctx)
            else:
                name = re.sub(r"^explore\s+(our\s+)?", "", label, flags=re.I).lower()
                href = next((p for p, n in capabilities.items() if n.lower() == name), None)
                if not href:
                    fail(f"{art_id}: link-row label {label!r} has no hyperlink and matches no capability")
            # Guard against stale hyperlinks: "Explore X" must point at X's page.
            m = re.match(r"^explore\s+(?:our\s+)?(.+?)(?:\s+capabilities)?$", label, re.I)
            if m and href in capabilities and slugify(m.group(1)) != href.rsplit("/", 1)[1] \
                    and m.group(1).lower() != capabilities[href].lower():
                fail(f"{art_id}: link-row label {label!r} points at {href} ({capabilities[href]})")
            closing["links"].append({"label": label, "href": href})
    if not closing["body"]:
        fail(f"{art_id}: the closing section has no text")

    # Header photo: ARTICLES `hero` wins over the embedded one.
    hero_image = None
    if cfg.get("hero"):
        hero_src, hero_alt = cfg["hero"]
        if embedded:
            print(f"NOTE {art_id}: ARTICLES hero {hero_src} overrides the photo embedded in part A")
        hero_file = os.path.join(REPO, "public", hero_src.lstrip("/"))
        if not os.path.isfile(hero_file):
            fail(f"{art_id}: hero image {hero_src} does not exist")
        with Image.open(hero_file) as im:
            w, h = im.size
        hero = {"src": hero_src, "alt": hero_alt, "width": w, "height": h}
    elif embedded:
        data, w, h = encode_hero(art_id, embedded["data"])
        hero = {"src": "/" + "/".join(HERO_DIR + (f"{slug}.jpg",)), "alt": embedded["descr"],
                "width": w, "height": h}
        hero_image = data
    else:
        fail(f"{art_id}: no header photo: the package has none embedded and ARTICLES gives no hero")

    article = {
        "id": art_id,
        "slug": slug,
        "title": title,
        "category": CATEGORIES[category_name],
        "seoTitle": brief["SEO title"],
        "metaDescription": brief["Meta description"],
        "keywords": keywords,
        "legacy": legacy,
        "published": cfg["published"],
        "hero": hero,
        "summary": summary,
        "readingMinutes": 0,
        "blocks": blocks,
        "faq": faq,
        "closing": closing,
        "relatedCapabilities": [],
    }

    # Capability pages linked anywhere in part A, in order of appearance.
    related = []
    for href in re.findall(r'"href": "(/solutions/[^"#?]+)', json.dumps(content_of(article))):
        if href not in related:
            related.append(href)
    article["relatedCapabilities"] = related

    words = len(" ".join(content_strings(article)).split())
    article["readingMinutes"] = max(1, math.ceil(words / WORDS_PER_MINUTE))
    return article, category_name, hero_image, skip


# ------------------------------------------------------------------ checks

CONTENT_KEYS = ("title", "blocks", "faq", "closing")


def content_of(article):
    return {k: article[k] for k in CONTENT_KEYS}


def content_strings(article):
    """Published text as one string per source paragraph, table cell or link."""
    out = [article["title"]]
    for b in article["blocks"]:
        if b["type"] == "p":
            out.append(plain(b["content"]))
        elif b["type"] == "h2":
            out.append(b["text"])
        elif b["type"] in ("ol", "ul"):
            out += [plain(i) for i in b["items"]]
        elif b["type"] == "table":
            for row in [b["head"]] + b["rows"]:
                out += [c if isinstance(c, str) else plain(c) for c in row]
    for f in article["faq"]:
        out.append(norm(f"{f['q']} {plain(f['a'])}"))
    out.append(article["closing"]["heading"])
    out += [plain(p) for p in article["closing"]["body"]]
    out += [l["label"] for l in article["closing"]["links"]]
    return out


def source_strings(items, skip=()):
    """Part A the same way, from the document: byline and FAQ heading are
    structure (checked in build), link rows count one entry per label. The
    header photo is not text; `skip` is the photo caption, internal and
    never published (client decision 2026-12-10)."""
    out = []
    for n, it in enumerate(items):
        if it[0] == "image" or n in skip:
            continue
        if it[0] == "table":
            for row in it[1]:
                out += [norm(" ".join(runs_text(p) for p in cell)) for cell in row]
            continue
        text = runs_text(it[2])
        if not text or n == 1:  # empty line / byline
            continue
        if it[1] == "Heading2" and text.lower() == FAQ_HEADING:
            continue
        row = link_row(it[2])
        if row is not None:
            out += [label for label, _ in row]
            continue
        out.append(text)
    return out


def source_runs(items, skip=()):
    out = []
    for n, it in enumerate(items):
        if n == 1 or it[0] == "image" or n in skip:  # byline: checked in build
            continue
        if it[0] == "p" and it[1] == "Heading2" and runs_text(it[2]).lower() == FAQ_HEADING:
            continue  # rendered by the page as its FAQ heading
        paras = [p for row in it[1] for cell in row for p in cell] if it[0] == "table" else [it[2]]
        for runs in paras:
            for t, *_ in runs:
                t = norm(t.replace("|", " "))
                if t:
                    out.append(t)
    return out


def verify(art_id, article, parts, skip=()):
    items = parts["A"]
    src = source_strings(items, skip)
    produced = content_strings(article)
    if sorted(src) != sorted(produced):
        lost = [t for t in src if t not in produced]
        extra = [t for t in produced if t not in src]
        fail(f"{art_id}: text mismatch\n lost: {lost[:5]}\n extra: {extra[:5]}")
    corpus = "\n".join(produced)
    missing = [t for t in source_runs(items, skip) if t not in corpus]
    if missing:
        fail(f"{art_id}: runs missing from the output: {missing[:5]}")
    if article["category"] not in CATEGORIES.values() or runs_text(items[1][2]).split("|")[-1].strip() not in CATEGORIES:
        fail(f"{art_id}: byline category not carried into the output")
    # Nothing from B, C or D on the page (unless the same words are in A).
    a_paras = set(src) | {runs_text(it[2]) for it in items if it[0] == "p"}
    leaked = []
    for _, _, runs, _ in parts["B"] + parts["CD"]:
        for t in [runs_text(runs)] + [norm(r[0]) for r in runs]:
            if len(t) < 20 or t in a_paras or any(t in p for p in a_paras):
                continue
            if t in corpus:
                leaked.append(t)
    if leaked:
        fail(f"{art_id}: internal text would be published: {leaked[:3]}")
    return len(src)


# -------------------------------------------------------------------- main

def camel(slug):
    head, *rest = slug.split("-")
    name = head + "".join(w.capitalize() for w in rest)
    return name if re.match(r"^[a-zA-Z_]", name) else f"a{name}"


def main(src):
    out_dir = os.path.join(REPO, "src", "content", "technical")
    routes, capabilities = site_routes()

    files = {}
    for fn in sorted(os.listdir(src)):
        m = re.search(r"(?:LEG|NEW)-\d+", fn)
        if not fn.lower().endswith(".docx") or fn.startswith("~$") or not m:
            continue
        if m.group(0) in files:
            fail(f"two files for {m.group(0)}: {files[m.group(0)]} and {fn}")
        files[m.group(0)] = fn
    unknown = sorted(set(files) - set(ARTICLES))
    if unknown:
        fail(f"no ARTICLES entry for {unknown}: add their date (and photo, if not embedded) at the top of this script")
    missing = sorted(set(ARTICLES) - set(files))
    if missing:
        fail(f"no document for {missing} in {src}")

    packages = {a: read_package(os.path.join(src, files[a])) for a in sorted(ARTICLES)}

    # First pass: slugs, so articles may link to each other.
    slugs = {}
    for a, parts in packages.items():
        url = parse_brief(parts["B"]).get("Proposed article URL", "")
        slug = url.rstrip("/").rsplit("/", 1)[-1]
        if slug in CATEGORIES.values():
            fail(f"{a}: article slug {slug!r} is a category page's URL")
        if slug in slugs.values():
            fail(f"{a}: slug {slug!r} is already used by {next(k for k, v in slugs.items() if v == slug)}")
        slugs[a] = slug
    article_paths = {f"/technical-center/{s}" for s in slugs.values()}

    os.makedirs(out_dir, exist_ok=True)
    written = []
    for a, parts in packages.items():
        cfg = ARTICLES[a]
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", cfg["published"]):
            fail(f"{a}: published must be YYYY-MM-DD")
        article, cat_name, hero_image, skip = build(a, cfg, parts, routes, capabilities, article_paths)
        n_paras = verify(a, article, parts, skip)

        hero_note = f"{article['hero']['src']} {article['hero']['width']}x{article['hero']['height']}"
        if hero_image is not None:
            dest = os.path.join(REPO, "public", *HERO_DIR, f"{article['slug']}.jpg")
            old = None
            if os.path.isfile(dest):
                with open(dest, "rb") as f:
                    old = f.read()
            if old != hero_image:
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                with open(dest, "wb") as f:
                    f.write(hero_image)
            hero_note += (f", {len(hero_image)} bytes, embedded photo "
                          f"({'written' if old != hero_image else 'unchanged'})")
        if 3 in skip:
            hero_note += "\n         caption not published, per client"

        with open(os.path.join(out_dir, f"{article['slug']}.json"), "w") as f:
            json.dump(article, f, indent=2, ensure_ascii=False)
            f.write("\n")
        written.append(article)
        counts = {t: sum(1 for b in article["blocks"] if b["type"] == t) for t in ("h2", "p", "ol", "ul", "table")}
        warn = []
        if len(article["seoTitle"]) > 60:
            warn.append(f"SEO title {len(article['seoTitle'])} chars")
        if len(article["metaDescription"]) > 160:
            warn.append(f"meta description {len(article['metaDescription'])} chars (will be clipped)")
        print(f"{a}  {article['slug']}\n"
              f"         {cat_name} | {counts['h2']} sections, {counts['p']} paragraphs, "
              f"{counts['ol'] + counts['ul']} lists, {counts['table']} tables, {len(article['faq'])} FAQs, "
              f"{len(article['closing']['links'])} closing links | {article['readingMinutes']} min | "
              f"{n_paras} source paragraphs/cells matched word for word\n"
              f"         related: {', '.join(article['relatedCapabilities']) or '-'}\n"
              f"         hero: {hero_note}"
              + (f"\n         WARNING: {'; '.join(warn)}" if warn else ""))

    # Remove JSON left over from articles no longer in ARTICLES.
    keep = {f"{x['slug']}.json" for x in written}
    for fn in sorted(os.listdir(out_dir)):
        if fn.endswith(".json") and fn not in keep:
            os.remove(os.path.join(out_dir, fn))
            print(f"removed stale {fn}")

    lines = [
        "/**",
        " * GENERATED by scripts/import-tech-articles.py. Don't edit by hand:",
        " * re-run the importer, which rewrites this file and the JSON beside it.",
        " */",
    ]
    for x in sorted(written, key=lambda x: x["slug"]):
        lines.append(f'import {camel(x["slug"])} from "./{x["slug"]}.json";')
    lines.append("")
    lines.append("export const articleData = [")
    for x in sorted(written, key=lambda x: x["slug"]):
        lines.append(f"  {camel(x['slug'])},")
    lines.append("];")
    with open(os.path.join(out_dir, "index.ts"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"\n{len(written)} articles written to src/content/technical/")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
