# Explanation patterns and the rubric

The source of truth is the Learning Engine (`engine/PATTERNS.md`, `RUBRIC.md` and `PLAYBOOK.md`) once
the user approves them. This file holds the phase-1 summary, so it still works before then. The
exemplars it is drawn from are arjay_the_dev (the user's favourite), KodeKloud, Hello Interview,
3Blue1Brown, ByteByteGo, Karpathy, Fireship and the vox-director skill.

## Patterns (pick by concept type, not habit)
| Pattern | Fits |
|---|---|
| Toy worked trace | mechanisms (attention, KV cache, backprop) |
| Break-and-fix ladder | failures and production problems ("your agent loops forever") |
| Real-event causal chain | incidents and outages |
| Measured experiment on a fixed yardstick | performance and cost claims (e.g. a "$12 server") |
| Result-first teardown | surprising outcomes |
| Same-task comparison → decision rule | X vs Y choices |
| Map or catalogue with repeated slots | landscapes and option sets |
| Predict-then-reveal | misconceptions and recall |
| Objection-driven Q&A | trade-offs people argue about |
| One model, derived consequences | a single principle with many effects |

## Findings to respect (from 75 Shorts plus the long-form exemplars)
- **Start with the need:** open with the problem. Show something concrete within ~3 seconds or the
  first lines, and never start with an overview.
- **Analogies:** they are rare. Draw the real mechanism at toy scale instead. Use at most one drawn
  analogy, and say where it breaks.
- **One frame, one change:** keep one persistent frame with one thing changing inside it, and about
  10 words on screen at a time.
- **Two depths at once:** plain speech, with exact figures and rules on the diagram.
- **Story or skit:** use one only when the order of events *is* the explanation.
- **Keep our strengths:** sources and caveats, plus recall (cards and exercises). The exemplars are
  weak on these.

## Pending user decisions (check engine/FINDINGS.md for the latest)
- **Analogy:** none by default, or allow one drawn analogy?
- **Voice:** narrated or silent?
- **Depth:** one pass plus a separate deep page, or folds?
- **Pace:** 180–200 words per minute?
- **Dialogue:** only for failure-and-fix topics?

## Draft rubric (weights total 100)
| Criterion | Weight |
|---|---|
| Pattern–topic fit | 14 |
| Correct, sourced, scoped | 14 |
| Concreteness | 12 |
| Crispness vs depth | 12 |
| Picture and words in step | 12 |
| Need-first opening | 8 |
| Visual economy | 7 |
| Novice | 6 |
| Practitioner | 5 |
| Expert | 5 |
| Close and recall | 5 |

Score drafts against the rubric before showing them to the user, and say how they scored.
