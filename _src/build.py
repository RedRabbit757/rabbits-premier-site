"""Assemble the static pages: python _src/build.py  (writes *.html into the site root)."""
import html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from partials import head, header, footer, page_url, CONTACT_STRIP, BUSINESS_LD, _SITE, _BIZ, _city

HOME_SCRIPTS = """<script>
  window.SCRUB_SECTIONS = [
    { section: "#hero", frameCount: 120, bg: "#2a2017", focusX: 0.5,
      framePath: (i) => `frames/mascot/frame_${String(i).padStart(4, "0")}.webp` },
    { section: "#work-reel", frameCount: 96, bg: "#0b1a12", lazy: true,
      framePath: (i) => `frames/work/frame_${String(i).padStart(4, "0")}.jpg` }
  ];
</script>
<script defer src="https://unpkg.com/lenis@1.3.21/dist/lenis.min.js"></script>
<script defer src="scroll-cinematic.js"></script>
<script defer src="site.js"></script>"""
# defer (2026-12-01): deferred scripts still run in document order and before DOMContentLoaded, so
# scroll-cinematic.js (which waits for DOMContentLoaded, then reads window.Lenis) and site.js behave as before.

PAGES = [
    ("index.html", "Rabbit's Premier Property Care | Virginia Beach Lawn Care",
     "Owner-operated lawn care, lighting & pressure washing in Portsmouth, Norfolk, Chesapeake, Virginia Beach & Suffolk, VA. Lawn visits from $75. Free estimates.",
     '<link rel="preload" as="image" type="image/webp" href="frames/mascot/frame_0001.webp" />\n' + BUSINESS_LD, HOME_SCRIPTS, True),
    ("services.html", "Services & Pricing | Rabbit's Premier Property Care",
     "Residential prices for lawn care, lighting, pressure washing, painting, and drywall in Portsmouth, Norfolk, Chesapeake, Virginia Beach, and Suffolk, VA.",
     "", None, True),
    ("about.html", "About | Rabbit's Premier Property Care",
     "Rabbit's Premier Property Care is owned and operated by Billy C. Hernandez, serving homeowners in five Virginia cities with clear, published pricing.",
     "", None, True),
    ("service-areas.html", "Service Areas | Rabbit's Premier Property Care",
     "Rabbit's Premier Property Care serves Portsmouth, Norfolk, Chesapeake, Virginia Beach, and Suffolk, Virginia.",
     "", None, True),
    ("policies.html", "Policies | Rabbit's Premier Property Care",
     "Deposit, cancellation, rescheduling, and satisfaction promise policies for Rabbit's Premier Property Care.",
     "", None, True),
    ("lawn-care-cost.html", "Lawn Care Cost in Virginia Beach & Hampton Roads, VA",
     "Lawn care costs $75 per visit for most average properties at Rabbit's Premier Property Care in Virginia Beach, VA. Pruning, leaf cleanup, and mulch prices.",
     "", None, True),
    ("lighting-cost.html", "Christmas Light Installation Cost in Hampton Roads, VA",
     "Christmas light installation costs $2.83 per linear foot (first story) at Rabbit's Premier Property Care; removal is 75% of labor. Examples and estimator.",
     "", None, True),
    ("pressure-washing-cost.html", "Pressure Washing Cost in Hampton Roads, VA",
     "Pressure washing costs $0.40 per sq. ft. for concrete at Rabbit's Premier Property Care; house soft wash from $300, $200 visit minimum. Examples and an estimator.",
     "", None, True),
    ("quote.html", "Request a Free Quote | Rabbit's Premier Property Care",
     "Request a free estimate for lawn care, lighting, pressure washing, painting, drywall, or hardscaping. Commercial properties get an on-site assessment and quote.",
     "", None, False),
]

def faq_ld(body):
    items = re.findall(r"<details><summary>(.*?)</summary><p>(.*?)</p></details>", body, re.S)
    strip = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s)).strip()
    data = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}} for q, a in items]}
    return '<script type="application/ld+json">\n' + json.dumps(data, indent=2, ensure_ascii=False) + "\n</script>\n"

# ---- Page-level structured data (GEO audit 2026-12-01) ----
# Every price below is copied from the visible price table on that same page. Change the table and this together.
# No ratings, reviews or coordinates here: nothing goes in that the page does not show.
CITIES = ("Portsmouth", "Norfolk", "Chesapeake", "Virginia Beach", "Suffolk")
USD = {"priceCurrency": "USD"}


def _unit(name, price, unit_text, unit_code=None, note=None):
    spec = dict({"@type": "UnitPriceSpecification", "price": price, "unitText": unit_text}, **USD)
    if unit_code:
        spec["unitCode"] = unit_code
    offer = {"@type": "Offer", "name": name, "priceSpecification": spec}
    if note:
        offer["description"] = note
    return offer


def _from(name, min_price, note):
    return {"@type": "Offer", "name": name, "description": note,
            "priceSpecification": dict({"@type": "PriceSpecification", "minPrice": min_price}, **USD)}


# fname -> (breadcrumb label, Service name, serviceType, offers, dateModified or None)
# dateModified "2026-11" comes from the line "Prices current as of November 2026" printed on each price page.
PRICE_PAGES = {
    "lawn-care-cost.html": ("Lawn care cost", "Residential lawn care and yard cleanup", "Lawn care", [
        _unit("Routine lawn maintenance: mowing, edging, and lawn trimming", 75, "per visit",
              note="For most average properties; size-dependent. Grass 6 inches or higher: +50% of the normal visit price."),
        _from("Shrub and hedge pruning", 50, "Starting at $50, based on number of bushes"),
        {"@type": "Offer", "name": "Haul away pruning clippings", "description": "$25 additional",
         "priceSpecification": dict({"@type": "PriceSpecification", "price": 25}, **USD)},
        _from("Leaf cleanup: raking/blowing and bagging", 150, "Starting at $150 per visit"),
        _unit("Flower-bed cleanup: hand weeding and loose debris removal", 75, "per hour", "HUR", "$75 minimum"),
        _unit("Mulch spreading in prepared beds, labor only", 75, "per cubic yard",
              note="$150 minimum; mulch materials and delivery are separate"),
    ], "2026-11"),
    "lighting-cost.html": ("Christmas light installation cost", "Seasonal and decorative lighting installation",
                           "Outdoor lighting installation", [
        _unit("Installation labor, first-story footage", 2.83, "per linear foot", "FOT",
              "Base labor rate; lights and materials are separate"),
        _unit("Installation labor, second-story footage", 4.245, "per linear foot", "FOT",
              "1.5 x base, on second-story footage only"),
        _unit("Installation labor, third-story footage", 5.66, "per linear foot", "FOT",
              "2 x base, on third-story footage only"),
        {"@type": "Offer", "name": "Optional seasonal removal",
         "description": "75% of installation labor; seasonal installations only; materials excluded"},
    ], "2026-11"),
    "pressure-washing-cost.html": ("Pressure washing cost", "Residential pressure washing", "Pressure washing", [
        _unit("Concrete driveways, sidewalks, walkways, patios and pool decks", 0.40, "per sq. ft.", "FTK",
              "$200 minimum per standalone cleaning visit, applied once per visit"),
        _unit("Wood/composite deck flooring (cleaning only)", 0.50, "per sq. ft.", "FTK"),
        _unit("Standard 6-foot privacy fence", 3, "per linear foot, per side", "FOT"),
        _from("One-story house exterior soft wash", 300, "Starting at $300"),
        _from("Two-story house exterior soft wash", 450, "Starting at $450"),
    ], "2026-11"),
}

# Inner pages that had no structured data: fname -> breadcrumb label.
PLAIN_PAGES = {"about.html": "About", "service-areas.html": "Service Areas", "policies.html": "Policies",
               "quote.html": "Request a Quote"}


def page_ld(fname, title, desc):
    url = page_url(fname)
    if fname in PRICE_PAGES:
        label, svc_name, svc_type, offers, modified = PRICE_PAGES[fname]
    elif fname in PLAIN_PAGES:
        label, svc_name, modified = PLAIN_PAGES[fname], None, None
    else:
        return ""
    webpage = {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": title, "description": desc,
               "inLanguage": "en-US", "isPartOf": {"@id": _SITE + "#website"}, "about": {"@id": _BIZ},
               "breadcrumb": {"@id": url + "#breadcrumb"}}
    if modified:
        webpage["dateModified"] = modified
    if fname in PRICE_PAGES:
        # The owner sets every published price; the same line is printed under the page's opening paragraph.
        webpage["author"] = {"@type": "Person", "@id": _SITE + "#owner", "name": "Billy C. Hernandez",
                             "jobTitle": "Owner and Operator", "url": _SITE + "about.html"}
    graph = [
        {"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": _SITE},
            {"@type": "ListItem", "position": 2, "name": label, "item": url}]},
        webpage,
    ]
    if svc_name:
        webpage["mainEntity"] = {"@id": url + "#service"}
        graph.append({"@type": "Service", "@id": url + "#service", "name": svc_name, "serviceType": svc_type,
                      "url": url, "provider": {"@id": _BIZ}, "areaServed": [_city(c) for c in CITIES],
                      "offers": offers})
    data = {"@context": "https://schema.org", "@graph": graph}
    return '<script type="application/ld+json">\n' + json.dumps(data, indent=2, ensure_ascii=False) + "\n</script>\n"


for fname, title, desc, extra, scripts, strip_contact in PAGES:
    with open(os.path.join(HERE, "pages", fname), encoding="utf-8") as f:
        body = f.read()
    extra += page_ld(fname, title, desc)
    if fname in ("services.html", "lawn-care-cost.html", "lighting-cost.html", "pressure-washing-cost.html"):
        extra += faq_ld(body)
    out = head(html.escape(title, quote=True), html.escape(desc, quote=True), extra, fname) + header(fname) + body
    if strip_contact:
        out += CONTACT_STRIP
    out += footer(scripts) if scripts else footer()
    with open(os.path.join(ROOT, fname), "w", encoding="utf-8", newline="\n") as f:
        f.write(out)
    print("wrote", fname)

import datetime
today = datetime.date.today().isoformat()
urls = "\n".join(f"  <url><loc>{page_url(p[0])}</loc><lastmod>{today}</lastmod></url>" for p in PAGES)
with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as f:
    f.write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
print("wrote sitemap.xml")

# llms.txt: the plain-text summary AI assistants read (GEO audit 2026-11-22). Edit _src/llms.txt, not the copy.
with open(os.path.join(HERE, "llms.txt"), encoding="utf-8") as src, \
        open(os.path.join(ROOT, "llms.txt"), "w", encoding="utf-8", newline="\n") as dst:
    dst.write(src.read())
print("wrote llms.txt")

# llms-full.txt: the full visible text of every page in one plain-text file (GEO audit 2026-12-01).
from llms_full import write_llms_full
write_llms_full(HERE, ROOT, [(p[0], p[1], page_url(p[0])) for p in PAGES])
print("wrote llms-full.txt")
