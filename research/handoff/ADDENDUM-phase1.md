# Addendum to phase 1 (replaces any earlier addendum; from the main session, at the user's request)

Before phase 2, deepen the analysis. The coded statistics show what the creators do on average,
not how they reason through one explanation. The user considers this the most important part.

## A. New exemplars (long-form and depth; the current set is all short-form)
Sample deliberately. For long videos, prefer transcripts plus scene-change frames over dense
frames: adapt collect_shorts.py to take a frame every 5 s plus scene changes, and keep the
1.5 s rate for clips under 3 min.

- **3Blue1Brown** (YouTube): visual intuition. Use 4–5 videos, including the neural-networks /
  transformers / attention series. Study how a picture is built before any formula, how one
  visual model is reused and extended, and how questions are posed before answers.
- **ByteByteGo** (YouTube shorts and long videos; the blog and newsletter where publicly
  readable): system-design diagrams. Use 8–10 pieces. Study diagram grammar, how a diagram is
  revealed step by step, and the density of labels, arrows and colour.
- **Andrej Karpathy** (YouTube "Neural Networks: Zero to Hero", "Let's build GPT", "Let's build
  the GPT tokenizer"): building from scratch. Use 2–3 videos, sampling 3–4 segments of about
  10 min each, chosen via chapters. Study how complexity is added one step at a time, live
  debugging, what is typed versus explained, and how intuition is checked with code.
- **Fireship** (YouTube, especially "X in 100 Seconds" and "Code Report"): fast pacing. Use 8–10
  pieces. Study density, jokes and pattern interrupts, visual cut rhythm, and what is sacrificed
  for speed.

Analyse each with the same lens as the Shorts, plus how depth is layered over a longer runtime.
Keep downloads and frames local; never publish them.

## B. Close readings (the core gap)
Cover about 12 standout Shorts, 4 per channel. Spread them across concept types and include
the strong and weak arjay shorts already scored. Add one segment each from 3Blue1Brown,
ByteByteGo, Karpathy and Fireship.

For each, write a beat-by-beat "director's commentary" in `analysis/close/<id>.md`:
- transcript and frames side by side for every beat;
- the single idea, and what was deliberately left out;
- prerequisite order, and how each new term is introduced;
- how the toy numbers and the example were chosen;
- where the "aha" lands, and what is on screen at that moment;
- how the diagram builds, sentence by sentence;
- the alternative approach they could have taken, and why theirs is better.

## C. Simplifying without lying
What do they omit, and how do they stay correct anyway?

## D. Topic and question selection
- Where topics come from: interview questions, viewer comments, news, misconceptions.
- How series are structured.
- Whether comments shape the next video.

## E. Voice and delivery
Use the audio, especially for arjay and Fireship. Measure:
- speaking speed;
- pauses (ffmpeg silencedetect);
- emphasis;
- where humour lands.

## F. Short vs long
For 3–4 topics, compare a short with a long-form version of the same topic, from the same
creator where possible (otherwise 3Blue1Brown, ByteByteGo or Karpathy). How is depth layered,
and what is cut?

## G. Weak cases
Study low-view shorts and shorts with confused comments. What went wrong?

## H. Head-to-head test
Pick 3 concepts the exemplars cover. Have a subagent that has NOT seen the exemplar write its
own explanation of each. Compare side by side, and turn each gap into a rubric anchor.

## I. Fold in
Fold everything, plus the slides, into PATTERNS, FORMATS, VISUALS, RUBRIC and FINDINGS. Add
`engine/PLAYBOOK.md`: "how a great explainer reasons through a concept, step by step",
distilled from the close readings. Note where the long-form exemplars need patterns the Shorts
lacked.

## J. Model routing (save tokens; use the cheapest model that does the job well)
| Model | Use it for |
|---|---|
| **Haiku** (`model: haiku`) | Mechanical work: cleaning and segmenting transcripts, silence and pace statistics, simple per-frame descriptions ("what text or diagram is on screen"), filling CSV columns that have clear definitions, format checks. |
| **Sonnet** (`model: sonnet`) | Per-video coding and first-pass analysis; ordinary web research; drafting the individual analysis files. |
| **OpenAI Codex CLI** (`codex exec`), where installed and the user allows | Bulk coding across many videos, web lookups that Claude's tools refuse, and an independent second coder. Reconcile its labels with Claude's. |
| **Fable 5.2** (`model: fable`) | Judgement-heavy work only: close readings, cross-source synthesis, PLAYBOOK.md, PATTERNS.md, the RUBRIC, the head-to-head comparison, and the final FINDINGS.md. |
| **Opus** | Orchestration in the main session, and spot-checking about 10% of the cheaper models' outputs before trusting them. |

Record which model did each task, and the approximate token use, in `analysis/LOG.md`. If a
cheaper model's sample fails the spot-check, redo that batch one tier up.

## Then
Build `findings.zip` containing `engine/`, `analysis/*.md` and `analysis/close/*.md` (no frames,
no full transcripts), and present FINDINGS.md to the user.
