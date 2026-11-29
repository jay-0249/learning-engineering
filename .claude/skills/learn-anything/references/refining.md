# Refining: the passes that make material trustworthy

Run these after a first draft exists. Each is a separate pass with one job. Combining them makes
each one sloppier.

## 1 · Fact-check pass
1. **Extract every checkable claim:** numbers, dates, names, versions, prices, "X causes Y", "most
   teams do Z" and quotes.
2. **Check each one against a primary source** (sourcing.md). Recompute arithmetic in code.
3. **Record each claim in a verification table:**
   `claim | source | status | action`. Status is one of: verified, corrected, softened,
   unverified, or removed.
4. **Fix with the smallest honest edit.** Correct it, add "about", attribute it ("X reports…"),
   or remove it. Never keep a confident number you couldn't confirm.
5. **Date-stamp fast-moving facts**, and note when to re-check them.
6. **Hand the check to a fresh reviewer** (a subagent that didn't write the draft). Writers miss
   their own errors.

## 2 · Case studies
- **Use real deployments,** not invented success stories. Fictional companies are fine for
  exercises and labs, but label them fictional.
- **Grade the evidence for each claimed outcome:**
  - **Supported:** independent evidence agrees.
  - **Mixed:** the evidence is partial or conflicting.
  - **Disputed:** credible evidence disagrees.
  - **Unverified:** only the vendor's word.
- **Tell each case in this structure:**
  1. the situation;
  2. the constraint;
  3. what they did;
  4. what happened, with numbers;
  5. what it teaches;
  6. what we don't know.
- **Include failures and incidents.** Postmortems often teach more than success stories.
- **Use diverse contexts:** different industries, scales and regions, so the lessons transfer.

## 3 · Glossary
- **Coverage:** every term used anywhere in the material, including the obvious ones a beginner
  won't know.
- **Each entry:** the term, a one-line plain definition, and the precise or technical meaning if it
  differs, linked to where it's explained in depth.
- **Consistency:** one name per idea across the whole material. Pick a canonical term, list its
  aliases, and fix any drift.
- **In the text:** define each term inline at first use, *and* keep the glossary. Readers jump in
  anywhere.

## 4 · Clarity and crispness pass
- **Open each section on the need,** not background.
- **Cut** repetition (especially the same idea restated at each level), filler and hedging that
  isn't uncertainty.
- **Split dense paragraphs.** Aim for one idea per paragraph, and one per screen in visual formats.
- **Show it:** replace abstractions with a concrete example or number.
- **Read it aloud,** or have a model read it as a novice: where would a beginner stop
  understanding?

## 5 · Depth pass
- **Check each level is served:** novice (can follow), practitioner (can act), expert (learns
  something new).
- **Expert additions:** exact mechanisms, edge cases, failure modes, current practice, and open
  questions. Add only what's missing; don't repeat.

## 6 · Critic review (before a human sees it)
Use three independent reviewer subagents with different personas:
- **Beginner:** "Where did I get lost? Which terms weren't defined?"
- **Expert:** "What's shallow, outdated or wrong? What's missing?"
- **Fact-checker:** "Which claims are unsupported?"

Score the material against the rubric, fix the top issues, then show it to the user with the
scores.

## 7 · Keeping it current
- **Note re-check dates** for fast-moving sections, and a "last verified" date on each page.
- **When a source changes** (a new version, a price, a law), update the content, the glossary and
  the flash cards together.
- **Log meaningful corrections** in the material's changelog. Trust grows when errors are fixed in
  the open.
