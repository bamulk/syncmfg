#!/usr/bin/env python3
"""Legacy redirect map → src/content/legacy-redirects.json

    python3 -I scripts/build-legacy-redirects.py [<folder with the map files>]

Reads the client-approved map in docs/legacy-redirects/ (or the folder given):

- SYNC-legacy-url-redirect-map.csv  the 159 sitemap URLs of the three legacy
                                    sites (Site, Old URL, ..., New URL, Match,
                                    Notes)
- SYNC-legacy-url-redirect-map.xlsx only its "Not in sitemaps" sheet: legacy
                                    URLs found linked from the old pages
                                    (certificate PDFs, old internal redirects,
                                    WordPress archives) with suggested targets

then applies OVERRIDES (changes the client approved on top of the map) and
writes one rule per legacy URL. next.config.ts turns each rule into a 301
that only fires when the request's Host is that legacy domain (apex or www);
a catch-all per domain sends every other path to the homepage.

Standard library only. Refuses to write anything if a URL is on a domain it
doesn't know, a target isn't on syncmfg.com, two rows collide (same path once
case, trailing slash and %-encoding are ignored) with different targets, or an
override no longer matches a row.
"""

import csv
import json
import re
import sys
import zipfile
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "src/content/legacy-redirects.json"
CSV_NAME = "SYNC-legacy-url-redirect-map.csv"
XLSX_NAME = "SYNC-legacy-url-redirect-map.xlsx"
EXTRA_SHEET = "Not in sitemaps"

NEW_SITE = "https://syncmfg.com"

# Legacy domains (apex; www. is always accepted too). The catch-all sends any
# path that has no row to `fallback`.
DOMAINS = {
    "southwestplastics.com": "Southwest Plastics",
    "redco1.com": "REDCO",
    "veronarubberworks.com": "Verona Rubber Works",
}
CATCH_ALL = f"{NEW_SITE}/"

CERTS = "/documents/certificates"

# Client-approved changes on top of the map (2026-12-11). Key: legacy URL as
# written in the map. "why" is kept in the JSON next to the rule.
OVERRIDES = {
    # 1. REDCO service pages go to the service pages, not the articles.
    "https://www.redco1.com/services/rubber-to-metal-bonding": (
        f"{NEW_SITE}/solutions/compounding-and-bonding/rubber-to-metal-bonding",
        "Client: send the service page to the service page, not the Technical Center article.",
    ),
    "https://www.redco1.com/refurbishing-rubber-rollers": (
        f"{NEW_SITE}/solutions/compounding-and-bonding/refurbished-rubber-rollers",
        "Client: send the service page to the service page, not the Technical Center article.",
    ),
    # 2. Supplier terms are preserved on /supplier-terms.
    "https://www.southwestplastics.com/terms-of-use": (
        f"{NEW_SITE}/supplier-terms",
        "Client: supplier terms preserved on /supplier-terms (Southwest Plastics section).",
    ),
    "https://www.southwestplastics.com/supplier-terms-and-conditions": (
        f"{NEW_SITE}/supplier-terms",
        "Client: supplier terms preserved on /supplier-terms (old site 301'd this to /terms-of-use).",
    ),
    "https://www.redco1.com/supplier-terms-and-conditions": (
        f"{NEW_SITE}/supplier-terms",
        "Client: supplier terms preserved on /supplier-terms (REDCO section).",
    ),
    # 3. Current certificates and the quality policy are kept as files; the
    #    old URL goes straight to the new file. Expired certificates keep the
    #    map's /about/quality target (see the "Certificates" list there).
    "https://www.redco1.com/uploads/AS9100D%20Certification%20Download.pdf": (
        f"{NEW_SITE}{CERTS}/carson-city-redco-as9100-iso-9001-certificate.pdf",
        "Current certificate (NQA 23463, valid until 2028-01-16): kept on /about/quality.",
    ),
    "https://www.southwestplastics.com/uploads/NQA%20Cert.pdf": (
        f"{NEW_SITE}{CERTS}/glendora-southwest-plastics-as9100-iso-9001-certificate.pdf",
        "Current certificate (NQA 11725, valid until 2028-02-27): kept on /about/quality.",
    ),
    "https://www.redco1.com/uploads/redco_quality_policy2.pdf": (
        f"{NEW_SITE}{CERTS}/carson-city-redco-quality-policy.pdf",
        "Quality policy (dated 2024-03-01, no expiry): kept on /about/quality.",
    ),
}


# ----------------------------------------------------------------- reading

def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return [dict(r, origin="sitemap") for r in csv.DictReader(f)]


def read_xlsx_sheet(path, sheet_name):
    """Rows of one sheet as dicts keyed by the header row (stdlib only)."""
    ns = {
        "m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
        "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    }
    rel_ns = "{http://schemas.openxmlformats.org/package/2006/relationships}"
    with zipfile.ZipFile(path) as z:
        shared = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("m:si", ns):
                shared.append("".join(t.text or "" for t in si.iter(f"{{{ns['m']}}}t")))
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = {
            r.get("Id"): r.get("Target")
            for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels")).iter(f"{rel_ns}Relationship")
        }
        target = None
        for s in wb.find("m:sheets", ns):
            if s.get("name") == sheet_name:
                target = rels[s.get(f"{{{ns['r']}}}id")]
        if target is None:
            sys.exit(f"{path.name}: no sheet named {sheet_name!r}")
        target = target.lstrip("/")
        sheet = ET.fromstring(z.read(target if target.startswith("xl/") else f"xl/{target}"))

    def col(ref):
        n = 0
        for ch in re.match(r"[A-Z]+", ref).group():
            n = n * 26 + ord(ch) - 64
        return n - 1

    rows = []
    for row in sheet.iter(f"{{{ns['m']}}}row"):
        cells = {}
        for c in row.findall("m:c", ns):
            t, v = c.get("t"), c.find("m:v", ns)
            if t == "s":
                val = shared[int(v.text)]
            elif t == "inlineStr":
                val = "".join(x.text or "" for x in c.iter(f"{{{ns['m']}}}t"))
            else:
                val = v.text if v is not None else ""
            cells[col(c.get("r"))] = val or ""
        if cells:
            rows.append([cells.get(i, "") for i in range(max(cells) + 1)])
    header, body = rows[0], rows[1:]
    return [dict(zip(header, r + [""] * (len(header) - len(r)))) for r in body if any(r)]


# ----------------------------------------------------------------- rules

# Characters path-to-regexp treats as syntax in a `source` (escaped with \).
PTR_SPECIAL = re.compile(r"([(){}:*+?\\])")
# Characters that are syntax inside a regular expression.
RE_SPECIAL = re.compile(r"([.^$*+?()\[\]{}|\\])")
ESCAPE = re.compile(r"%[0-9A-Fa-f]{2}")
# Optional trailing slash, as a path-to-regexp group.
SLASH = "{/}?"


def source_for(path):
    """Next.js `source` matching `path` with or without a trailing slash.

    Matching is case-insensitive in Next.js and on Vercel. A %XX escape in
    the legacy URL also matches the decoded character, since browsers send
    `%20` but a router may compare the decoded path.
    """
    if path == "/":
        return "/"
    base = path.rstrip("/")
    if not ESCAPE.search(base):
        return PTR_SPECIAL.sub(r"\\\1", base) + SLASH
    # The last segment becomes one parameter with a custom pattern, so each
    # escape can be an alternation of its encoded and decoded forms.
    head, _, last = base.rpartition("/")
    if "%" in head:
        sys.exit(f"{path}: %-escape outside the last segment is not supported")
    pattern, pos = "", 0
    for m in ESCAPE.finditer(last):
        pattern += RE_SPECIAL.sub(r"\\\1", last[pos:m.start()])
        pattern += "(?:%s|%s)" % (m.group(0), RE_SPECIAL.sub(r"\\\1", unquote(m.group(0))))
        pos = m.end()
    pattern += RE_SPECIAL.sub(r"\\\1", last[pos:])
    return PTR_SPECIAL.sub(r"\\\1", head) + "/:legacyFile(" + pattern + ")" + SLASH


def key_for(path):
    return unquote(path).rstrip("/").lower() or "/"


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs/legacy-redirects"
    rows = read_csv(folder / CSV_NAME)
    extra = [dict(r, origin="not-in-sitemap") for r in read_xlsx_sheet(folder / XLSX_NAME, EXTRA_SHEET)]
    if len(rows) != 159:
        sys.exit(f"{CSV_NAME}: expected 159 rows, found {len(rows)}")

    unused = set(OVERRIDES)
    rules, seen = [], {}
    for r in rows + extra:
        old, mapped = r["Old URL"].strip(), r["New URL"].strip()
        u = urlsplit(old)
        domain = re.sub(r"^www\.", "", u.hostname)
        if domain not in DOMAINS:
            sys.exit(f"{old}: unknown legacy domain")
        if DOMAINS[domain] != r["Site"].strip():
            sys.exit(f"{old}: Site column says {r['Site']!r}")
        if u.query or u.fragment:
            sys.exit(f"{old}: legacy URL with a query or fragment is not supported")
        dest, why = mapped, ""
        if old in OVERRIDES:
            dest, why = OVERRIDES[old]
            unused.discard(old)
        if not dest.startswith(f"{NEW_SITE}/"):
            sys.exit(f"{old}: target {dest} is not on {NEW_SITE}")
        path = u.path or "/"
        k = (domain, key_for(path))
        if k in seen:
            if seen[k] != dest:
                sys.exit(f"{old}: collides with another row for the same path, different target")
            continue
        seen[k] = dest
        rules.append({
            "domain": domain,
            "site": DOMAINS[domain],
            "oldUrl": old,
            "path": path,
            "source": source_for(path),
            "destination": dest,
            "match": r["Match"].strip(),
            "list": r["origin"],
            **({"mapTarget": mapped, "override": why} if why else {}),
        })
    if unused:
        sys.exit(f"Overrides that matched no row: {sorted(unused)}")

    out = {
        "_generated": "by scripts/build-legacy-redirects.py from docs/legacy-redirects; do not edit by hand",
        "catchAll": CATCH_ALL,
        "domains": [
            {"domain": d, "site": s, "host": f"(?:www\\.)?{re.escape(d)}"}
            for d, s in DOMAINS.items()
        ],
        "rules": rules,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    per = {d: sum(1 for r in rules if r["domain"] == d) for d in DOMAINS}
    print(f"{len(rows)} sitemap rows + {len(extra)} extra rows -> {len(rules)} rules "
          f"({', '.join(f'{d} {n}' for d, n in per.items())}), {len(OVERRIDES)} overrides; "
          f"+ {len(DOMAINS)} catch-alls -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
