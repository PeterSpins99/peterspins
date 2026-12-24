#!/usr/bin/env python3
"""Bouwt index.html en sitemap.xml voor peterspins.nl.

Gebruik:  python3 _build/build.py
Leest _build/agenda.json en _build/index.template.html.
Optioneel: zet je Formspree-ID in _build/config.json als {"formspree_id": "abcdwxyz"}.
"""
import datetime as dt
import html
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
BUILD = ROOT / "_build"
SITE_URL = "https://peterspins.nl/"
MONTHS = ["jan", "feb", "mrt", "apr", "mei", "jun", "jul", "aug", "sep", "okt", "nov", "dec"]
PAST_COUNT = 6


def amsterdam_offset(d: dt.date) -> str:
    """+02:00 tussen laatste zondag maart en laatste zondag oktober, anders +01:00."""
    def last_sunday(year, month):
        day = dt.date(year, month + 1, 1) - dt.timedelta(days=1) if month < 12 else dt.date(year, 12, 31)
        return day - dt.timedelta(days=(day.weekday() + 1) % 7)
    start, end = last_sunday(d.year, 3), last_sunday(d.year, 10)
    return "+02:00" if start <= d < end else "+01:00"


def parse(ev):
    d = dt.date.fromisoformat(ev["date"])
    start = ev.get("start", "20:00")
    end = ev.get("end")
    end_date = d
    if end and end < start:  # na middernacht
        end_date = d + dt.timedelta(days=1)
    # een optreden telt als voorbij zodra het einde (of anders 23:59 die dag) voorbij is
    finish = dt.datetime.combine(end_date, dt.time.fromisoformat(end or "23:59"))
    return d, start, end, end_date, finish


def esc(s):
    return html.escape(s, quote=True)


def main():
    data = json.loads((BUILD / "agenda.json").read_text(encoding="utf-8"))
    cfg_path = BUILD / "config.json"
    cfg = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.exists() else {}
    venues = data.get("venues", {})
    now = dt.datetime.now()

    upcoming, past = [], []
    for ev in data["events"]:
        d, start, end, end_date, finish = parse(ev)
        item = dict(ev, _d=d, _start=start, _end=end, _end_date=end_date, _finish=finish)
        (upcoming if finish >= now else past).append(item)
    upcoming.sort(key=lambda e: (e["_d"], e["_start"]))
    past = [e for e in past if e.get("public", True)]
    past.sort(key=lambda e: (e["_d"], e["_start"]), reverse=True)

    def label(d):
        return f"{d.day:02d}.{d.month:02d}"

    def venue_html(name):
        url = venues.get(name, {}).get("url")
        if name and url:
            return f'<a href="{esc(url)}" target="_blank" rel="noopener">{esc(name)}</a>'
        return esc(name)

    up_html = []
    for e in upcoming:
        when = e["_start"] + (f" – {e['_end']}" if e["_end"] else "")
        where = " · ".join(x for x in [venue_html(e.get("venue", "")), esc(when)] if x)
        tag = e.get("tag", "")
        private = "" if e.get("public", True) else ' data-private="1"'
        up_html.append(
            f'<li class="event" data-end="{e["_finish"].isoformat(timespec="minutes")}"'
            f' data-label="{label(e["_d"])}" data-venue="{esc(e.get("venue", ""))}" data-venue-url="{esc(venues.get(e.get("venue", ""), {}).get("url", ""))}"{private}>'
            f'<time datetime="{e["_d"].isoformat()}">{label(e["_d"])}</time>'
            f'<div><strong>{esc(e["title"])}</strong><br><span class="where">{where}</span></div>'
            + (f'<span class="tag">{esc(tag)}</span>' if tag else "")
            + "</li>"
        )

    past_html = []
    for e in past[:PAST_COUNT]:
        venue = f' · {venue_html(e["venue"])}' if e.get("venue") else ""
        past_html.append(
            f'<li><time datetime="{e["_d"].isoformat()}">{label(e["_d"])}</time>{esc(e["title"])}{venue}</li>'
        )

    # gestructureerde gegevens voor Google
    graph = [
        {
            "@type": ["LocalBusiness", "EntertainmentBusiness"],
            "@id": SITE_URL + "#peterspins",
            "name": "PeterSpins",
            "alternateName": "Peter Spins",
            "description": "Vinyl-only DJ en pub- en popquizmaster in Rotterdam. Soul, funk, disco, jazz, rare grooves, New Orleans, pop en rock uit de jaren 70, 80 en 90 en hits van nu.",
            "url": SITE_URL,
            "image": SITE_URL + "og-image.jpg",
            "logo": SITE_URL + "apple-touch-icon.png",
            "address": {"@type": "PostalAddress", "addressLocality": "Rotterdam", "addressRegion": "Zuid-Holland", "addressCountry": "NL"},
            "areaServed": [
                {"@type": "City", "name": "Rotterdam"},
                {"@type": "AdministrativeArea", "name": "Zuid-Holland"},
                {"@type": "AdministrativeArea", "name": "Noord-Brabant"},
                {"@type": "AdministrativeArea", "name": "Zeeland"},
                {"@type": "AdministrativeArea", "name": "Utrecht"},
            ],
            "founder": {"@type": "Person", "name": "Peter"},
            "knowsAbout": ["vinyl DJ", "soul", "funk", "disco", "jazz", "rare grooves", "New Orleans", "pubquiz", "popquiz"],
            "makesOffer": [
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Vinyl DJ voor feesten, cafés, borrels en bedrijfsfeesten"}},
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": "Pubquiz en popquiz"}},
            ],
            "sameAs": ["https://g.page/r/CWvrJIYoYA3MECE"],
        },
        {"@type": "WebSite", "@id": SITE_URL + "#website", "url": SITE_URL, "name": "PeterSpins", "inLanguage": "nl-NL"},
    ]
    for e in upcoming:
        if not e.get("public", True):
            continue
        v = venues.get(e.get("venue", ""), {})
        address = {"@type": "PostalAddress", "addressCountry": "NL"}
        if v.get("street"):
            address["streetAddress"] = v["street"]
        if v.get("city"):
            address["addressLocality"] = v["city"]
        if v.get("postcode"):
            address["postalCode"] = v["postcode"]
        ev = {
            "@type": "MusicEvent",
            "name": f'{e["title"]} · PeterSpins',
            "startDate": f'{e["_d"].isoformat()}T{e["_start"]}{amsterdam_offset(e["_d"])}',
            "eventStatus": "https://schema.org/EventScheduled",
            "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
            "location": dict({"@type": "Place", "name": e.get("venue") or "Rotterdam", "address": address}, **({"url": v["url"]} if v.get("url") else {})),
            "performer": {"@id": SITE_URL + "#peterspins"},
            "organizer": {"@type": "Organization", "name": e.get("venue") or "PeterSpins"},
            "image": SITE_URL + "og-image.jpg",
            "url": SITE_URL + "#agenda",
        }
        if e["_end"]:
            ev["endDate"] = f'{e["_end_date"].isoformat()}T{e["_end"]}{amsterdam_offset(e["_end_date"])}'
        graph.append(ev)
    jsonld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)

    tpl = (BUILD / "index.template.html").read_text(encoding="utf-8")
    out = (tpl.replace("{{UPCOMING}}", "\n".join(up_html))
              .replace("{{PAST}}", "\n".join(past_html))
              .replace("{{EMPTY_HIDDEN}}", " hidden" if up_html else "")
              .replace("{{JSONLD}}", jsonld)
              .replace("{{FORMSPREE_ID}}", cfg.get("formspree_id", "JOUW_FORMSPREE_ID"))
              .replace("{{YEAR}}", str(now.year))
              .replace("{{VERSION}}", now.strftime("%Y%m%d%H%M")))
    (ROOT / "index.html").write_text(out, encoding="utf-8")

    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f'  <url><loc>{SITE_URL}</loc><lastmod>{now.date().isoformat()}</lastmod></url>\n'
        '</urlset>\n', encoding="utf-8")
    print(f"index.html gebouwd: {len(upcoming)} komend, {min(len(past), PAST_COUNT)} laatst gedraaid")


if __name__ == "__main__":
    main()
