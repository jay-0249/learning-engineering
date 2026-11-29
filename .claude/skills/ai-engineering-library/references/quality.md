# Quality gate (run before anything is published)

## Content
- [ ] **Need-first:** it opens with the need or problem, and every term is defined at first use.
- [ ] **Pattern fit:** the pattern suits the concept type, with no forced storytelling or analogy.
- [ ] **Facts:** checked against primary sources, with numbers recomputed in python3.
      Unverified items are labelled, and time-sensitive facts are dated.
- [ ] **Expert layer:** it adds something new rather than repeating the section.
- [ ] **Exercises:** they span industries and show "how to think".
- [ ] **Honesty:** the limits are stated, and the "bugs we hit" and "not run" lists are present
      for labs.
- [ ] **Rubric:** the draft is scored against the rubric (references/patterns.md), and weak
      criteria are fixed.

## Rendering (look at it; don't assume)
Serve the site locally:

```bash
cd docs && python3 -m http.server 8790
```

Use Playwright through `require('/opt/node-tools/node_modules/playwright')`, or the installed
`webapp-testing` skill.

- [ ] **Viewports:** 1440, 1280, 1024, 820 (tablet), 760 (half-desktop), 390 and 360 (phones).
- [ ] **Themes:** light and dark, both from the system setting and forced with the switch.
- [ ] **Width:** `scrollWidth == innerWidth` at every width.
- [ ] **Errors:** no console errors and no JS exceptions.
- [ ] **Screenshots:** look at them for clipping, overlap, alignment, text that is too small, empty
      areas, and contrast.
- [ ] **Links:** a crawl of all internal links finds no 404s.
- [ ] **Deck:** no element sits below 925 px on a 1920×1080 slide.
- [ ] **Design pass:** for visual work, use the installed `impeccable` (audit, critique, polish,
      craft-floor) and `taste-skill` rules as a second opinion.

## After publishing
- [ ] Check the live URL once the deploy lands, about a minute later.
- [ ] Re-crawl the live site.
