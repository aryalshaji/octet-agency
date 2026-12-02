# Maple Lane Café: spec

Written by: Solutions Architect. Read by: Frontend / Full-Stack Developer, Backend / AI Engineer, QA & Test Engineer.

## Sitemap
One page with five sections, in this order: Home (hero), Menu, Opening hours, Find us, Contact. A top navigation links to each section.

## Stack and why
Static HTML and CSS with no build step, no JavaScript and no dependencies. It is small, fast, free to host, and there is nothing to patch.

## Content and data
- Text comes from the brief. Prices, hours and the address are placeholders until the client confirms them. [CLIENT TO CONFIRM]
- Forms: one contact form with name, email and message. In this sample it uses a `mailto:` link, which opens the visitor's email app. For a real client, use a form service such as Netlify Forms or Formspree once the client picks one. [CLIENT TO CONFIRM]
- No sensitive personal data is collected.
- Backend needed: no.

## Hosting
A static host such as Netlify or GitHub Pages. The client provides the domain.

## Acceptance checks
- [ ] One H1, sections in the order above, and every navigation link works
- [ ] No horizontal scrolling at 390px and 1280px wide
- [ ] Every form field has a label
- [ ] Text contrast is at least 4.5 to 1
- [ ] The page works without JavaScript
- [ ] Placeholder content is clearly marked as such
