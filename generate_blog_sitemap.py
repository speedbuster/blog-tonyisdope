from datetime import datetime, timezone
from pathlib import Path
import xml.etree.ElementTree as ET

BASE_URL = "https://blog.tonyisdope.com.ng"
SITE_DIR = Path(".")
OUTPUT_SITEMAP = SITE_DIR / "sitemap.xml"
ROBOTS_FILE = SITE_DIR / "robots.txt"

# Files that should never appear in the sitemap
EXCLUDE_FILES = {
    "post-template.html",
    "404.html",
    "google-site-verification.html",
}


def build_sitemap():
    html_files = sorted(
        p for p in SITE_DIR.glob("*.html")
        if p.name not in EXCLUDE_FILES and not p.name.startswith("_")
    )

    urlset = ET.Element(
        "urlset",
        xmlns="http://www.sitemaps.org/schemas/sitemap/0.9",
    )

    for html_file in html_files:
        url_el = ET.SubElement(urlset, "url")
        loc_el = ET.SubElement(url_el, "loc")
        lastmod_el = ET.SubElement(url_el, "lastmod")
        changefreq_el = ET.SubElement(url_el, "changefreq")
        priority_el = ET.SubElement(url_el, "priority")

        if html_file.name == "index.html":
            loc_el.text = f"{BASE_URL}/"
            changefreq_el.text = "weekly"
            priority_el.text = "1.0"
        else:
            loc_el.text = f"{BASE_URL}/{html_file.name}"
            changefreq_el.text = "monthly"
            priority_el.text = "0.8"

        mtime = datetime.fromtimestamp(html_file.stat().st_mtime, tz=timezone.utc)
        lastmod_el.text = mtime.strftime("%Y-%m-%d")

    ET.indent(urlset, space="  ")
    tree = ET.ElementTree(urlset)
    tree.write(OUTPUT_SITEMAP, encoding="utf-8", xml_declaration=True)
    print(f"Generated {OUTPUT_SITEMAP} with {len(html_files)} URL(s).")


def ensure_robots_txt():
    sitemap_line = f"Sitemap: {BASE_URL}/sitemap.xml"
    if ROBOTS_FILE.exists():
        content = ROBOTS_FILE.read_text(encoding="utf-8")
        if sitemap_line not in content:
            updated = content.rstrip() + f"\n\n{sitemap_line}\n"
            ROBOTS_FILE.write_text(updated, encoding="utf-8")
            print("Added Sitemap directive to existing robots.txt.")
    else:
        ROBOTS_FILE.write_text(
            f"User-agent: *\nAllow: /\n\n{sitemap_line}\n",
            encoding="utf-8",
        )
        print("Created robots.txt with Sitemap directive.")


if __name__ == "__main__":
    build_sitemap()
    ensure_robots_txt()