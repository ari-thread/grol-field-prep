#!/usr/bin/env python3
"""Write the site origin into every page, the sitemap, robots.txt, and llms.txt.

The origin comes from site.config.json ("siteOrigin"), or from an argument:
    python3 set_site_url.py [https://new-domain.example]
"""
import json, re, sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
CFG = ROOT / "site.config.json"
PAGES = ["", "fcc-grol-practice-test", "fcc-element-1-mrop-study-guide", "fcc-element-3-study-guide",
         "mrop-vs-grol", "grol-electronics-formulas", "sources"]

def main():
    cfg = json.loads(CFG.read_text())
    if len(sys.argv) == 2:
        cfg["siteOrigin"] = sys.argv[1].strip()
    origin = cfg["siteOrigin"].rstrip("/")
    p = urlparse(origin)
    if p.scheme != "https" or not p.netloc or p.path:
        sys.exit("siteOrigin must be an https origin such as https://example.com")
    cfg["siteOrigin"] = origin
    CFG.write_text(json.dumps(cfg, indent=2) + "\n")
    for x in PAGES:
        f = ROOT / ((x or "index") + ".html")
        s = f.read_text()
        s = s.replace("{{ORIGIN}}", origin)
        s = re.sub(r'(<link rel="canonical" href=")https://[^/"]+', r"\g<1>" + origin, s)
        s = re.sub(r'(<meta property="og:(?:url|image)" content=")https://[^/"]+', r"\g<1>" + origin, s)
        s = re.sub(r'("(?:url|mainEntityOfPage)":\s*")https://[^/"]+', r"\g<1>" + origin, s)
        f.write_text(s)
    entries = "\n".join(f"  <url><loc>{origin}/{x}</loc><lastmod>2026-12-30</lastmod></url>" for x in PAGES)
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + entries + "\n</urlset>\n")
    (ROOT / "robots.txt").write_text("User-agent: *\nAllow: /\n\nSitemap: " + origin + "/sitemap.xml\n")
    llms = ROOT / "llms.txt"
    if llms.exists():
        llms.write_text(re.sub(r"https://[a-z0-9.-]*pages\.dev", origin, llms.read_text()).replace("{{ORIGIN}}", origin))
    print("Site origin set to", origin)

if __name__ == "__main__":
    main()
