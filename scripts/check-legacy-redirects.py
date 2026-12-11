#!/usr/bin/env python3
"""Check the legacy-domain redirects against a running server.

    npm run build && npx next start -p 4010
    python3 -I scripts/check-legacy-redirects.py http://127.0.0.1:4010 [--live]

For every rule in src/content/legacy-redirects.json it requests the legacy
path from the server with the legacy Host header (apex and www, with and
without a trailing slash, plus an all-lowercase form for paths with capitals),
without following redirects, and expects a single 301 straight to the mapped
syncmfg.com URL. It also checks:

- every row of the client's map (docs/legacy-redirects) has a rule, with the
  map's target unless the rule records an override;
- unmapped paths on each legacy domain 301 to https://syncmfg.com/;
- syncmfg.com's own pages still answer 200 (and /about/ still 308s to /about),
  and legacy paths on syncmfg.com are not redirected;
- every distinct target answers 200 on the server (so there is no second hop),
  PDFs are served as application/pdf, and #anchors exist on their page;
- with --live, every target also answers 200 on https://syncmfg.com (pages
  added by this change are reported, not failed, until they are deployed).

Standard library only. Exits 1 if anything fails.
"""

import csv
import http.client
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "src/content/legacy-redirects.json"
MAP_CSV = ROOT / "docs/legacy-redirects/SYNC-legacy-url-redirect-map.csv"
NEW_SITE = "https://syncmfg.com"
UA = "syncmfg-redirect-check"

# Targets that only exist once this change is deployed.
NEW_ON_THIS_BRANCH = ("/supplier-terms", "/documents/certificates/")

OWN_PAGES = [
    "/", "/about", "/about/quality", "/technical-center", "/privacy",
    "/supplier-terms", "/locations", "/contact",
    "/technical-center/abs-injection-molding",
    "/technical-center/rubber-material-selection-guide",
    "/technical-center/epdm-vs-silicone-vs-fkm-for-seals",
    "/technical-center/rubber-to-metal-bonding-design-guidelines",
]
UNMAPPED = ["/this-page-never-existed", "/old/deep/path/", "/wp-login.php", "/index.html"]

failures = []


def fail(msg):
    failures.append(msg)
    print("FAIL", msg)


class Server:
    def __init__(self, base):
        u = urlsplit(base)
        self.https = u.scheme == "https"
        self.netloc = u.netloc

    def get(self, path, host=None):
        cls = http.client.HTTPSConnection if self.https else http.client.HTTPConnection
        conn = cls(self.netloc, timeout=30)
        headers = {"User-Agent": UA}
        if host:
            headers["Host"] = host
        conn.request("GET", path, headers=headers)
        r = conn.getresponse()
        body = r.read()
        conn.close()
        return r.status, r.getheader("Location"), r.getheader("Content-Type") or "", body


def with_query(dest, query):
    base, _, frag = dest.partition("#")
    return f"{base}?{query}" + (f"#{frag}" if frag else "")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    local = Server(args[0])
    live = "--live" in sys.argv
    data = json.loads(DATA.read_text(encoding="utf-8"))
    rules = data["rules"]

    # 1. Every row of the client's map has a rule with the map's target.
    by_url = {r["oldUrl"]: r for r in rules}
    with open(MAP_CSV, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        r = by_url.get(row["Old URL"])
        if not r:
            fail(f"map row has no rule: {row['Old URL']}")
        elif r["destination"] != row["New URL"] and r.get("mapTarget") != row["New URL"]:
            fail(f"{row['Old URL']}: rule target {r['destination']} is not the map's {row['New URL']}")
    extra = [r for r in rules if r["list"] == "not-in-sitemap"]
    print(f"map: {len(rows)} sitemap rows + {len(extra)} 'Not in sitemaps' rows -> {len(rules)} rules, "
          f"{sum('override' in r for r in rules)} overridden")

    # 2. Each legacy URL: apex + www, with/without trailing slash, lowercase.
    checked = 0
    for r in rules:
        base = r["path"].rstrip("/") or "/"
        paths = {base} if base == "/" else {base, base + "/"}
        if base.lower() != base:
            paths.add(base.lower())
        for host in (r["domain"], "www." + r["domain"]):
            for p in sorted(paths):
                status, loc, _, _ = local.get(p, host)
                checked += 1
                if status != 301 or loc != r["destination"]:
                    fail(f"{host}{p}: {status} -> {loc} (expected 301 -> {r['destination']})")
    print(f"legacy URLs: {checked} requests")

    # Query strings: what the server does with them (reported, then checked).
    sample = rules[1]
    status, loc, _, _ = local.get(sample["path"].rstrip("/") + "?utm_source=test", sample["domain"])
    print(f"query string: {sample['domain']}{sample['path']}?utm_source=test -> {status} {loc}")
    if loc != with_query(sample["destination"], "utm_source=test"):
        fail(f"query string not passed through as expected: {loc}")

    # 3. Unmapped paths → homepage.
    for d in data["domains"]:
        for host in (d["domain"], "www." + d["domain"]):
            for p in UNMAPPED:
                status, loc, _, _ = local.get(p, host)
                checked += 1
                if status != 301 or loc != data["catchAll"]:
                    fail(f"unmapped {host}{p}: {status} -> {loc}")
    print(f"unmapped paths: {len(UNMAPPED) * 2 * len(data['domains'])} requests")

    # 4. syncmfg.com itself is untouched.
    for p in OWN_PAGES:
        for host in ("syncmfg.com", "www.syncmfg.com"):
            status, loc, _, _ = local.get(p, host)
            if status != 200:
                fail(f"{host}{p}: {status} {loc or ''} (expected 200)")
    status, loc, _, _ = local.get("/about/", "syncmfg.com")
    if (status, loc) != (308, "/about"):
        fail(f"syncmfg.com/about/: {status} -> {loc} (expected 308 -> /about, as before)")
    for p in ("/terms-of-use", "/about-us/", "/gallery/Rubber_To_Metal/83"):
        status, loc, _, _ = local.get(p, "syncmfg.com")
        if status in (301, 302, 307) or (loc or "").startswith(NEW_SITE):
            fail(f"syncmfg.com{p} was redirected: {status} -> {loc}")
    print(f"syncmfg.com: {len(OWN_PAGES)} pages x 2 hosts checked, trailing-slash rule unchanged")

    # 5. Every distinct target answers 200 locally (single hop) and live.
    targets = sorted({r["destination"] for r in rules} | {data["catchAll"]})
    live_new = []
    for t in targets:
        u = urlsplit(t)
        if u.scheme != "https" or u.netloc != "syncmfg.com":
            fail(f"target not on syncmfg.com: {t}")
            continue
        status, loc, ctype, body = local.get(u.path, "syncmfg.com")
        if status != 200:
            fail(f"target {t}: local {status} {loc or ''} (expected 200, no further hop)")
            continue
        if u.path.endswith(".pdf") and not ctype.startswith("application/pdf"):
            fail(f"target {t}: Content-Type {ctype}")
        if u.fragment and f'id="{u.fragment}"'.encode() not in body:
            fail(f"target {t}: no element with id={u.fragment!r} on the page")
        if live:
            lstatus, lloc, lctype, _ = Server(NEW_SITE).get(u.path)
            if lstatus != 200:
                if u.path.startswith(NEW_ON_THIS_BRANCH):
                    live_new.append(f"{u.path} ({lstatus})")
                else:
                    fail(f"target {t}: live {lstatus} {lloc or ''}")
            elif u.path.endswith(".pdf") and not lctype.startswith("application/pdf"):
                fail(f"target {t}: live Content-Type {lctype}")
    print(f"targets: {len(targets)} distinct, all checked locally" + (" and live" if live else ""))
    if live_new:
        print(f"  not live yet (added by this change): {', '.join(live_new)}")

    print()
    if failures:
        print(f"{len(failures)} FAILED")
        sys.exit(1)
    print(f"ALL PASSED ({checked} legacy-host requests, {len(targets)} targets)")


if __name__ == "__main__":
    main()
