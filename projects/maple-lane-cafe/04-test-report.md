# Maple Lane Café: test report

Written by: QA & Test Engineer. Read by: Frontend / Full-Stack Developer, DevOps & Security Engineer.

## What was checked, and how
Checks ran in headless Chrome against `site/index.html` at 390px and 1280px wide.

| Check | Result | Evidence |
| --- | --- | --- |
| One H1, sections in order, navigation links work | Pass | 1 H1, 7 in-page links, all point to an existing section |
| No horizontal scrolling at 390px and 1280px | Pass | Page width equals the window width at both sizes |
| Every form field has a label | Pass | 3 fields, 3 labels |
| Text contrast at least 4.5 to 1 | Pass | Lowest pair measured 6.63 to 1 (grey-brown text on the hero band). Body text 15.99 to 1, white on the button 8.32 to 1 |
| Works without JavaScript | Pass | The page contains no scripts |
| Placeholder content marked | Pass | Banner at the top, footer note, address labelled fictional |
| Images have alt text | Not applicable | The page has no images |
| Browser console errors | Pass | None at either width |

## Not tested
- Real phones and browsers other than Chrome
- Screen readers
- The form's email hand-off, which depends on the visitor's email app
- Page speed on a real host

## Bugs
None found.

## Verdict
Pass. Stage 5 can start.
