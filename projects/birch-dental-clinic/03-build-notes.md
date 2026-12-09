# Birch Dental Clinic: build notes

Written by: Frontend / Full-Stack Developer (and Backend / AI Engineer if needed). Read by: QA & Test Engineer.

Built 2026-12-09 from `02-spec.md`. Backend needed: no.

## What was built
Static HTML with one shared stylesheet. No scripts, no build step, no dependencies, nothing loaded from other servers.

| File | Page | Language |
| --- | --- | --- |
| `site/index.html` | Home | lv |
| `site/pakalpojumi.html` | Services and prices | lv |
| `site/kontakti.html` | Visit us (contact, hours, map) | lv |
| `site/pieraksts.html` | Appointment request | lv |
| `site/en/index.html` | Home | en |
| `site/en/services.html` | Services and prices | en |
| `site/en/visit.html` | Visit us | en |
| `site/en/appointment.html` | Appointment request | en |
| `site/styles.css` | Shared styles for all 8 pages | |

Every page has:
- `<html lang="lv">` or `lang="en"`, a viewport tag, its own `<title>` and meta description in its own language.
- `<link rel="alternate">` for `hreflang="lv"`, `hreflang="en"` and `x-default` (points to lv), linking to its pair.
- A skip link, a header with the clinic name, navigation to all four pages (current page marked with `aria-current="page"`), and a language switch that goes to the **same page** in the other language.
- One `h1`, and a footer with address, phone, email and opening hours (all placeholders for now).

Appointment form (`pieraksts.html`, `en/appointment.html`):
- Exactly three fields: `name` (text), `email` (`type="email"`), `message` (textarea). All `required`, each with a visible `<label for>`.
- Help text under the message label asks for a preferred day and time.
- Visible note above the button: "Please do not include any medical details. We will reply by email to confirm a time." (lv: "Lūdzu, neiekļaujiet nekādu medicīnisku informāciju. Mēs atbildēsim pa e-pastu, lai apstiprinātu laiku.")
- The intro states in bold that it is a request, not a confirmed booking, in both languages.
- A line says details are used only to reply to the request, marked `[CLIENT TO CONFIRM]` (wording and privacy policy link).
- Phone and email are offered as an alternative below the form (placeholders).

Visit us page: opening hours table (Monday to Sunday), address, phone, email, and a marked map placeholder box. The OpenStreetMap `<iframe>` (with a `title`) and the "open in map" link are left as an HTML comment template inside the page, ready to fill in once the address is confirmed.

## Decisions and shortcuts
- **Self-check:** `python bridges/check_site.py projects/birch-dental-clinic/site` gives 14 Pass, 0 Fail, 2 Info, 1 N/A. Browser checks ran in headless Chromium: no horizontal scroll at 390 px and 1280 px, no console errors, lowest text contrast 6.76 to 1. Playwright is not installed in the repo's Python; I installed it in a throwaway venv to run the browser layer. QA may need to do the same.
- **No logo image.** The client has a logo but has not sent the file, and the spec says to use only supplied images. The header shows the clinic name as text, and the home page has a dashed box marked "Logo [CLIENT TO CONFIRM]". The acceptance check "logo `<img>` has alt text with the clinic name" therefore cannot be met yet. When the file arrives, add `<img src="logo.svg" alt="Birch Dental Clinic">` in the header of all 8 pages and remove the box. The site has no images at all, so no stock photos are used.
- **Form action** is the literal placeholder `[CLIENT TO CONFIRM: form service URL]` with `method="post"`. It is not a `mailto:` and not a made-up endpoint, so submitting before go-live goes nowhere useful. The owner and client still have to choose the service (EU storage preferred) and the receiving inbox. If Netlify Forms is chosen, add `data-netlify="true"` and host on Netlify.
- **Latvian text is a draft.** The spec says the client writes or approves both languages and nothing is machine-translated and published. I wrote the Latvian navigation, headings, form labels and notes so that no page shows English text. The client or a Latvian speaker must review all Latvian text before go-live. The English text is mine too and also needs client approval.
- **Clinic name** is shown as "Birch Dental Clinic" on both languages, as written by the client. Whether there is a Latvian form of the name: [CLIENT TO CONFIRM].
- **Facts used:** only what the client wrote: small clinic, two dentists, Riga. No dentist names, years, reviews or awards.
- **hreflang links are relative** because the domain is not known yet. Once the domain is set, DevOps may switch them to absolute URLs (search engines prefer absolute).
- **Opening hours** are a seven-row table of placeholders. Day names are not client facts, the hours are.
- `site/.gitkeep` is left from the template. It is harmless and can be dropped at deploy.

## Content still marked [CLIENT TO CONFIRM]
The check counts 86 markers across the 8 pages. By item (each one appears in both languages):

1. **Logo file:** home page logo box.
2. **Services list:** 3 items on Home ("Main services"), 4 rows on Services and prices.
3. **Prices:** 4 rows on Services and prices.
4. **Opening hours:** summary on Home, 7 rows on Visit us, summary in the footer of every page.
5. **Street address:** Visit us, and the footer of every page.
6. **Map:** placeholder box and "open in a map app" link on Visit us (depends on the address).
7. **Phone number:** Visit us, Appointment ("call us on"), and the footer of every page.
8. **Contact email:** Visit us, Appointment ("or email"), and the footer of every page.
9. **Form service URL and receiving inbox:** the form `action` on both Appointment pages (in the HTML, not visible text).
10. **Privacy line wording and privacy policy link:** both Appointment pages.
11. **Latvian and English wording:** all text, see Decisions above (not marked on the page).
