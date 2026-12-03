# kbqs.co.za

Website for Bismilla & Associates: turnkey construction and maintenance, from plans to handover.
Plain static site served with GitHub Pages.

## Making changes

All page text, services, projects, team and contact details live in `build.py`.
Edit it, then run `python3 build.py` to regenerate every page, `assets/data.js` and `sitemap.xml`.

- Styles: `assets/site.css`
- Behaviour (menu, counters, map, filters, WhatsApp quote form): `assets/site.js`
- Own project photos: `img/` (used only in project sections)

The folders `about-us/`, `services/`, `clients/`, `projects/`, `obligation/` and `contact-us/` redirect the old kbqs.co.za addresses to the new pages.
