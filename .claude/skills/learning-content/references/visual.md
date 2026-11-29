# Visual language

## Site and animations (Anthropic-inspired palette)
**Tokens, light:**

| Token | Value |
|---|---|
| `--bg` | #faf9f5 |
| `--surface` | #fff |
| `--ink` | #141413 |
| `--muted` | #5e5d59 |
| `--line` | #e8e6dc |
| `--clay` | #d97757 (accent; "new/active") |
| `--sky` | #6a9bcc (inputs/info) |
| `--olive` | #788c5d (outputs/success) |
| `--amber` | #c9a227 (warnings) |

Each colour also has a `-soft` variant for fills.

**Tokens, dark:** `--bg` #141413, `--surface` #1f1e1c and `--ink` #f0eee6, plus lighter
clay/sky/olive/amber.

**Rules:**
- **Colour:** always use tokens, never literal hex inside components. Colour carries meaning.
- **Fonts:** Poppins for UI and headings, Lora for body text, JetBrains Mono for code and numbers.
- **Light and dark:** every page except the deck supports both. Dark rules use
  `@media (prefers-color-scheme: dark){:root:not([data-theme="light"]){…}}`, and the build adds a
  `:root[data-theme="dark"]` copy. The site-wide Auto/Light/Dark switch (stored in `le-theme`) is
  injected by `tools/build_site.py`. Components must use tokens so the switch works.
- **Motion:**
  - Use purposeful motion only: show cause and effect, or a reveal on scroll.
  - Respect `prefers-reduced-motion`.
  - Avoid motion that loops forever on content the reader needs to study.

## Notebooks
These use the hand-drawn notebook style (Caveat, Kalam, dotted paper), with its own tokens and
dark mode. They are under review by the Learning Engine, so don't mix the two styles on one page.

## Deck
A paper-coloured slide style (Inter, Space Grotesk). It stays light by design.

## Layout rules
- **Width:** no horizontal scroll at any width from 320 px up. Tables wrap or stack into cards on
  phones.
- **Navigation:**
  - Keep it reachable at every width, using a menu button when the links don't fit.
  - Nav items share one centre line.
  - Sticky headers must not cover anchors: set `scroll-padding-top`.
- **Accessibility:**
  - Body text contrast meets WCAG AA in both themes.
  - Focus states are visible.
  - Tap targets are at least 40 px.
- **Avatar:** the curator card uses an initials fallback, with the photo from `tools/site.json`.
