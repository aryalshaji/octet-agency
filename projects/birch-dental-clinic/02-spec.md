# Birch Dental Clinic: spec

Written by: Solutions Architect. Read by: Frontend / Full-Stack Developer, Backend / AI Engineer, QA & Test Engineer.

## Sitemap
A multi-page site with four pages, each in Latvian and English. Latvian is the default language at the site root, and English sits under `/en/`.

| # | Page | Latvian path | English path | Contents |
| --- | --- | --- | --- | --- |
| 1 | Home | `/index.html` | `/en/index.html` | Clinic name and logo, one-line introduction (two dentists, Riga), short list of main services, opening hours summary, button to the appointment page |
| 2 | Services and prices | `/pakalpojumi.html` | `/en/services.html` | Each service with its price, as a table or list |
| 3 | Visit us | `/kontakti.html` | `/en/visit.html` | Opening hours table, street address, phone, email, embedded map, link to open the address in a map app |
| 4 | Appointment request | `/pieraksts.html` | `/en/appointment.html` | The request form (see Forms), with phone and email as an alternative |

On every page:
- A header with the logo, navigation to all four pages, and a language switch.
- The language switch links to the **same page** in the other language (for example `/pakalpojumi.html` ↔ `/en/services.html`), not to the home page.
- A footer with address, phone, email and opening hours summary.

## Stack and why
Static HTML and one shared CSS file. No build step, no framework and no dependencies. JavaScript is not needed, and the site must work fully without it. Eight small pages are easy to keep in step by hand, and there is nothing to patch or pay for.

- Each page sets `<html lang="lv">` or `<html lang="en">`.
- Each page has `<link rel="alternate" hreflang="lv">` and `hreflang="en"` tags that point to its pair, so search engines can find both languages.
- Each page has its own `<title>` and meta description in its own language.

## Content and data
- **Where content comes from:** only from the client. Nothing in `00-client-request.md` gives real text, so every item below is a placeholder until the client sends it. Use clearly marked placeholders: `[CLIENT TO CONFIRM]` in the visible text.
  - Logo: the client has one; file not received. [CLIENT TO CONFIRM]
  - Services list: [CLIENT TO CONFIRM]
  - Prices: [CLIENT TO CONFIRM]
  - Opening hours: [CLIENT TO CONFIRM]
  - Street address (for the map): [CLIENT TO CONFIRM]
  - Phone number and contact email: [CLIENT TO CONFIRM]
  - Latvian and English text: the client writes or approves both. Do not machine-translate and publish. [CLIENT TO CONFIRM]
  - Photos: none. Do not use stock photos of people or invent images of the clinic. The design must look finished without photos (logo, colour and type only).
  - Do not invent dentist names, qualifications, reviews or awards.
- **Map:** an OpenStreetMap embed (`<iframe>` with a `title` attribute) of the confirmed address, plus the address as plain text and a link to open it on openstreetmap.org. OpenStreetMap is chosen over Google Maps because it sets no advertising cookies, so no cookie banner is needed. Until the address is confirmed, show a marked placeholder box instead of a map.
- **Forms:** one appointment request form, the same in both languages.
  - Fields: name (required), email (required, `type="email"`), message (required, a textarea). The message label or help text invites the patient to write a preferred day and time.
  - No other fields. No date of birth, personal code, phone, symptoms, treatment, insurance or file upload.
  - Above the submit button, a visible note in the page's language: "Please do not include any medical details. We will reply by email to confirm a time." (Latvian text to be approved by the client.)
  - A short line saying the details are used only to reply to this request. [CLIENT TO CONFIRM] the wording and whether the clinic has a privacy policy to link to.
  - Submissions go by email to the clinic, through a form service such as Formspree or Netlify Forms. Prefer one that stores data in the EU. The form `action` is a placeholder until the owner and client pick a service and the receiving inbox. [CLIENT TO CONFIRM]
  - The form must state that this is a request, not a confirmed booking.
  - No sensitive personal data is collected by design. A full booking calendar is out of scope (see brief).
- **Backend needed: no.** The only dynamic feature is the form, and a hosted form service handles it.

## Hosting
A static host such as Netlify or GitHub Pages. If Netlify Forms is chosen for the form, host on Netlify. The client provides the domain. HTTPS on.

## Acceptance checks
Run each check on all 8 pages unless it says otherwise.

General (every project):
- [ ] Each page has exactly one H1
- [ ] Every navigation link on every page goes to an existing page (no 404s, no broken relative paths in `/en/`)
- [ ] No horizontal scrolling at 390 px and 1280 px wide
- [ ] Every form field has a visible label linked to it (`<label for>` or wrapping label)
- [ ] Text contrast is at least 4.5 to 1 (including text on buttons and in the footer)
- [ ] All placeholder content is visibly marked `[CLIENT TO CONFIRM]`; no made-up prices, hours, addresses, phone numbers, names or reviews appear

Specific to this client:
- [ ] There are 4 Latvian pages at the root and 4 English pages under `/en/`, matching the sitemap table
- [ ] Latvian pages have `lang="lv"` and English pages have `lang="en"` on the `<html>` element
- [ ] On every page, the language switch goes to the matching page in the other language (8 links checked)
- [ ] Every page has `hreflang` alternate links for `lv` and `en` that point to existing pages
- [ ] Every page has a unique `<title>` in its own language
- [ ] No page shows text in the wrong language, apart from the clinic name and placeholders
- [ ] The Services and prices page lists each service with a price (or a marked placeholder) in both languages
- [ ] The Visit us page shows opening hours, address, phone, email and a map (or a marked map placeholder); the map `<iframe>` has a `title`
- [ ] The appointment form has exactly three fields: name, email, message, all `required`, with email as `type="email"`
- [ ] The form shows the "do not include medical details" note and says it is a request, not a confirmed booking, in both languages
- [ ] The form `action` is either the chosen form service URL or a marked placeholder; it is not a `mailto:` or a made-up endpoint
- [ ] No Google Maps, analytics, tracking scripts or third-party cookies are loaded
- [ ] Every page works with JavaScript turned off
- [ ] The logo `<img>` has alt text with the clinic name, and no stock photos are used
