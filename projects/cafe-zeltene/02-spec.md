# Café Zeltene: spec

Written by: Solutions Architect. Read by: Frontend / Full-Stack Developer, Backend / AI Engineer, QA & Test Engineer.

## Sitemap
A multi-page site with four pages, each in Latvian and English. Latvian is the default language at the site root, and English sits under `/en/`. Four pages stay within the agreed package (up to 5 pages) and leave one page spare.

| # | Page | Latvian path | English path | Contents |
| --- | --- | --- | --- | --- |
| 1 | Home | `/index.html` | `/en/index.html` | Café name and logo (if supplied), one-line introduction (small café in Riga), one featured photo, opening hours summary, buttons to the Menu and Visit us pages |
| 2 | Menu | `/edienkarte.html` | `/en/menu.html` | Menu grouped by section (for example coffee, other drinks, cakes), each item with its price |
| 3 | Gallery | `/galerija.html` | `/en/gallery.html` | Grid of the café photos the client supplies, each with alt text |
| 4 | Visit us | `/kontakti.html` | `/en/visit.html` | Opening hours table, street address, phone, email, embedded map, link to open the address in a map app |

On every page:
- A header with the café name or logo, navigation to all four pages, and a language switch.
- The language switch links to the **same page** in the other language (for example `/edienkarte.html` ↔ `/en/menu.html`), not to the home page.
- A footer with address, phone, email and opening hours summary.

## Stack and why
Static HTML and one shared CSS file. No build step, no framework and no dependencies. JavaScript is not needed, and the site must work fully without it. Eight small pages are easy to keep in step by hand, and the café can update the menu by editing one HTML file per language.

- Each page sets `<html lang="lv">` or `<html lang="en">`.
- Each page has `<link rel="alternate" hreflang="lv">` and `hreflang="en"` tags that point to its pair.
- Each page has its own `<title>` and meta description in its own language.
- Photos: served from `site/images/`, resized to at most 1600 px wide, with `width`, `height` and `loading="lazy"` (except the Home page photo), so pages stay fast on mobile.

## Content and data
- **Where content comes from:** only from the client. `00-client-request.md` gives no real text, menu, hours or address, so every item below is a placeholder until the client sends it. Use clearly marked placeholders: `[CLIENT TO CONFIRM]` in the visible text.
  - Menu items and prices: [CLIENT TO CONFIRM]
  - Opening hours: [CLIENT TO CONFIRM]
  - Street address (for the map): [CLIENT TO CONFIRM]
  - Photos of the café: [CLIENT TO CONFIRM]. Until they arrive, use plain grey placeholder boxes labelled `[CLIENT TO CONFIRM: photo]`. Do not use stock photos or generated images of food or the café.
  - Logo: [CLIENT TO CONFIRM] whether one exists. Until then, show the café name as styled text.
  - Phone number and contact email to show on the site: [CLIENT TO CONFIRM]. Do not publish laura@example.com unless the client confirms it.
  - Latvian and English text: the client writes or approves both. Do not machine-translate and publish. [CLIENT TO CONFIRM]
  - Do not invent staff names, reviews, awards, history or specialities.
- **Map:** an OpenStreetMap embed (`<iframe>` with a `title` attribute) of the confirmed address, plus the address as plain text and a link to open it on openstreetmap.org. OpenStreetMap sets no advertising cookies, so no cookie banner is needed. Until the address is confirmed, show a marked placeholder box instead of a map.
- **Contact:** plain links, no form. A `mailto:` link to the confirmed email and a `tel:` link to the confirmed phone number, on the Visit us page and in the footer. A form is not needed for a café, and leaving it out means no form service and no personal data to handle.
- **Forms:** none.
- **Online ordering and payments:** out of scope (see brief). The Menu page has no basket, order buttons, quantity fields or payment links. Prices are shown for information only.
- **Backend needed: no.** Nothing on the site is dynamic.

## Hosting
A static host such as Netlify or GitHub Pages. The client provides the domain. HTTPS on.

## Acceptance checks
Run each check on all 8 pages unless it says otherwise.

General (every project):
- [ ] Each page has exactly one H1
- [ ] Every navigation link on every page goes to an existing page (no 404s, no broken relative paths in `/en/`)
- [ ] No horizontal scrolling at 390 px and 1280 px wide
- [ ] Every form field has a visible label linked to it (passes because the site has no forms; fail if any form field appears)
- [ ] Text contrast is at least 4.5 to 1 (including text on buttons, over photos and in the footer)
- [ ] All placeholder content is visibly marked `[CLIENT TO CONFIRM]`; no made-up prices, hours, addresses, phone numbers, emails, names or reviews appear

Specific to this client:
- [ ] There are 4 Latvian pages at the root and 4 English pages under `/en/`, matching the sitemap table
- [ ] Latvian pages have `lang="lv"` and English pages have `lang="en"` on the `<html>` element
- [ ] On every page, the language switch goes to the matching page in the other language (8 links checked)
- [ ] Every page has `hreflang` alternate links for `lv` and `en` that point to existing pages
- [ ] Every page has a unique `<title>` in its own language
- [ ] No page shows text in the wrong language, apart from the café name and placeholders
- [ ] The Menu page shows each item with a price (or a marked placeholder), grouped in sections, in both languages
- [ ] The Menu page has no order buttons, basket, quantity inputs, checkout or payment links
- [ ] The Gallery page shows the client's photos (or marked placeholders); every `<img>` has meaningful alt text in the page's language
- [ ] No stock or generated images are used anywhere
- [ ] Every image is at most 1600 px wide and has `width` and `height` attributes
- [ ] The Visit us page shows opening hours, address, phone, email and a map (or a marked map placeholder); the map `<iframe>` has a `title`
- [ ] Phone and email are `tel:` and `mailto:` links using confirmed details (or marked placeholders)
- [ ] The site has no `<form>` elements
- [ ] No Google Maps, analytics, tracking scripts or third-party cookies are loaded
- [ ] Every page works with JavaScript turned off
