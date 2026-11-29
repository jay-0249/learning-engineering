# ANALYSIS (PRE-TRANSCRIPT DRAFT) — how three Shorts channels explain technical ideas in under a minute

**Status: pre-transcript draft, 26 Nov 2026.** No audio, no transcripts, no full video were available. Everything here rests on (a) 180 titles with view counts, (b) 3–4 still frames from each of 75 sampled shorts, (c) public written pages, and (d) the learning-science literature. Skills have deliberately NOT been written yet; section 9 lists what the transcripts and dense frame sequences must settle first.

Every claim is tagged:

- **[O]** observed directly (frame, title, or written page; the source is named)
- **[I]** inferred — plausible, untested
- **[L]** from the learning literature (section 7)

A note on the frames. The brief described them as roughly 25 / 50 / 75 % of each video. What I saw is different in one respect: the cover image is pixel-identical to the middle frame, and the first frame very often carries the hook or title card (captions such as "GitHub is dying.", "RUST OR JAVA THE", "I asked developers to"; title cards such as "Interview question", "Why is Python slow compared to C and C++?"). So the first frame is probably much closer to the opening than 25 %. Treat the three frames as "near start / middle / near end" **[I]**. Frame positions are not known precisely.

---

## 1. Headline findings

1. **All three channels put a specific, checkable thing on screen instead of an abstract definition** **[O]**. arjay_the_dev shows a measured number on a named cheap machine (280,000 concurrent users, 26,683 req/s, p95 141 ms on a 1-vCPU $12 box). KodeKloud shows a tiny worked instance (the word BANANA being Huffman-coded; row 6,204,117 "Nina" found in "4 steps" in a 10,000,000-row table). Hello Interview shows a contrast with units (HashSet 1 TB vs HyperLogLog 12 KB; "2.3M queries/s, over 40 million daily users").
2. **The dominant story shape visible in the stills is problem → naive attempt → how it breaks → fix** **[O for the pieces, I for the order]**. Pieces seen: "3,000 requests/sec → 3,000 connections, 1 handshake each → expensive → pool" (arjay, connection pooling); "Filters in the URL → 8 KB → 414 → where QUERY helps" (KodeKloud); "Way too slow! O(2^n) → Pick the best, that's DP!" (Hello Interview); red X on "I'd use a REST API" (Hello Interview).
3. **Titles that promise a gap in the viewer's knowledge outperform titles that name a topic** **[O, small n]**. "Most engineers…/53 % of developers…/Tricky…" titles have a median 1.7–2.7x the rest of their channel; "Why…" titles about 3x on two channels. Plain topic labels that are LeetCode names or career advice sit at 0.4–0.6x.
4. **Each channel has one signature device that the others lack** **[O]**: arjay's recurring benchmark rig ("$12 server", 10 of 60 titles), KodeKloud's "Interview:" prefix on a faceless animated explainer (10 of 60, median 2.1x channel), Hello Interview's counted ladder ("4 ways… most engineers only know 1", "Part 1 of 4").
5. **What cannot be seen from stills is exactly what the skills need most**: the words of the first three seconds, how many seconds each beat gets, how the analogy is introduced, and how the video ends. That is why the skills are on hold.

---

## 2. Channel: @arjay_the_dev (the user's favourite)

Evidence: 25 sheets. Background from a third-party profile (creatordb.app, AI-assisted text, so weak): Austin-based, ex-Amazon engineer now at a startup, promotes his own system-design app and a free guide. No interview or essay by him about his process was found.

### Formats seen [O]

| Format | Sheets | What is on screen |
|---|---|---|
| A. Split screen: graphic panel on top (~55 %), presenter below | Cr69N5pG258, RzxecLNxd34, OnzEz_m9Ito, diqAgn-kEYc, KmALeOL4XLk, TJWr9AbQb_Q, FBs--2nSPLQ, OLoExjCdHZ8, k_q24LqzWxI, QYxiS3hvSs4, qIS5lNj1b5w, BMldY3IOHh0, a3t_k_Dy8mY | Off-white (sometimes navy) panel, one diagram or one big serif number, lime-green highlight, 2–4 word captions on the seam; he sits in a kitchen holding a small clip mic |
| B. Two-character skit | zUiYQudvqbA, r1eZMDB-3v4, _XvGKXk_pJI, qH2kD_kvhy4, l8jpiy6nePI, ryXCOsmqOEM, Fw_85AOO7Fg | Same person in two outfits: one on a sofa asking or pushing a naive idea, one standing at a TV showing a box-and-arrow diagram and pointing at it. Captions like "ALRIGHT SO HOW CAN", "JUST SEND THE EVENT", "SHIPPING SERVICE NEVER GOT IT", "AND WHY IS THAT", "ALRIGHT JUST ADD MORE", "THERE ANYTHING ELSE WE" |
| C. Straight to camera at a desk | DfcNqN9TPp8, 57qpNldaTIo, kl5-1XGnvgY, 8z-4eQ9Qbc0, u5NKNWPpLOw | Almost no graphics; one cut-in panel or one giant number ("364", "your dependencies"); used for news, opinion and announcements |

Format B appears to be the older style and A the newer one **[I — list order is newest-first and the skits sit lower in the list, but only 7 were sampled]**.

### Hooks [O from titles and first frames]

- A verdict on something the viewer uses: "GitHub is dying." (720k, his top short; first-frame caption is the same sentence).
- A contest with an unknown result: first frame of the benchmark shorts shows the contenders with "?" above empty bars and the "$12 server" badge (RzxecLNxd34, QYxiS3hvSs4, BMldY3IOHh0, a3t_k_Dy8mY).
- A question a junior would ask, voiced by the sofa character ("What's the difference between…", Fw_85AOO7Fg).
- A second-person situation: "POV: your side project goes viral?", "POV: intern goes oncall".
- A tension between two facts: "If AI has solved coding, why is Microsoft down?"

### Making it concrete [O]

- **A fixed, cheap yardstick.** "$12/mo · 1 vCPU · 2 GB RAM" is drawn as a labelled box in at least five sampled shorts. The same rig makes every result comparable and the price makes it personal.
- **Stated pass criteria.** FBs--2nSPLQ shows the test rules: "p95 < 500 ms, p99 < 1 s, errors < 1 %, held 5 min", "SQLite only, same schema", caching responses crossed out.
- **Exact, odd-looking numbers**, not round ones: 26,683 req/s; 10,250 users; 949 vs 1,092 vs 1,305 req/s; 65,536 max entries in the connection-tracking table; "22 services · 46 dependencies"; "2,400 lines of glue code"; "144 build answers, 1 square each → 51 % Python + Flask (73 of 144)".
- **The arithmetic shown.** "17,000 ÷ 12,000 = 1.42 → +42 %"; "24 × 60 × 60 = 86,400 seconds per day"; "150 ms ≈ 1,000,000× a RAM access".
- **Unit-of-one charts.** One square per answer, one dot per model run (OnzEz_m9Ito), one figure per user.
- **Cost framing.** "users per dollar … 229 users/$ on the $14 box" (a3t_k_Dy8mY) turns a hardware question into a spending decision.

### Scenario framing and resolution [O for fragments, I for sequence]

The skits hold the scenario-design pattern: the sofa character states a product need or a naive fix ("just send the event", "just add more servers"), the expert names the failure ("shipping service never got it"), the sofa character asks "and why is that", and the expert draws the fix on the TV (ID generation: servers computing "1+2 / 2+2 / ??" replaced by an ID-assignment server). "THERE ANYTHING ELSE WE" near the end of zUiYQudvqbA suggests the dialogue climbs more than one rung **[I]**. Titles confirm the scenario is a small, familiar feature, not a whole product: "Typing Bubble", "Deleting Posts", "How companies stop account sharing".

### Beginner-friendly yet rigorous — why [I, to be tested]

Everyday setting and plain captions lower the barrier; the rigor comes from published test conditions, percentiles instead of averages, and showing the surprising mechanism behind the number (io_uring submission and completion queues; a B-tree leaf holding "last 20 rows"). He also points to a long-form video with "every implementation, the code line by line, full load-test numbers" (8z-4eQ9Qbc0), so the short is a claim and the long video is the proof.

---

## 3. Channel: @KodeKloud

Evidence: 25 sheets; kodekloud.com/about-us; CNCF profile of the founder. The founder's stated aim is "to make complex DevOps technologies simple and easy to understand", with "byte-sized" lectures each paired with a hands-on lab **[O, written]**. Nothing was found about how the Shorts are produced.

### Format [O]

Faceless, fully animated, near-black background. Hand-lettered marker-style headings in pink, blue, yellow and purple; monospace for data. One heading per scene ("Stolen passwords", "Filters in the URL", "Where QUERY helps", "False positive", "Both cases", "Big picture", "Built for companies"). No burned-in captions in the sampled frames, so the narration is unknown. A course card or a subscribe card closes some shorts (DBxwI8QKS4c, wEjgtknhLUQ, 0wKkxR-n2ok).

### Hooks [O]

- A title card that reframes a topic as a test: "Interview question" (fUxLOKoAhTg), "System Design Interview Question" (weFC9-w9J6s).
- The question itself, hand-lettered: "Why is Python slow compared to C and C++?", "How to build authentication system?", "How does Slack deliver in real time?", "How can you instantly answer if the username is free?", "MCP is dead?".
- A scale number in the opening seconds: "100 million", "600 PB of Git traffic a day".

### Making it concrete [O]

- **One tiny instance carried through the whole video.** BANANA with counts A×3, B×1, N×2 and the resulting codes 0, 10, 11 (Hp-fPImMNfs). One line of code, `total = total + i`, shown as a C `long long` box versus a grid of 28-byte Python int objects (gPOaMdNDpto). A 64-bit Bloom filter with three hashes landing on bits 4, 27 and 61 (ZSFSA1Tx6lk).
- **Named people and real-looking values.** "Alan's app" creating tickets SUP-142 and SUP-143; "John" at 192.168.1.10; "Mike" signing up; "Nina, Sydney"; port 50001 mapped to public 203.0.113.7 (x_gawkBbIpg).
- **The real artefact, not a description of it.** The actual long URL with its query string and the "8 KB → 414" rejection (kTBWEkqBIgg); the `ansible-playbook -i inventory.ini site.yml` command (tfIPJVW3Pgs); the shadow-file line and the 256-vs-300-character buffer (0wKkxR-n2ok).
- **Who-sees-what panels.** "ISP sees / VPN sees" log boxes (ukxwB7tHY64) turn a privacy argument into two lists.
- **Persistent layout.** The same boxes stay in place and only one element changes between frames (browser → OS → router → resolver in wEjgtknhLUQ; session ID → access token in Ifd31fTxzgc).

### Scenario framing and resolution [O for fragments, I for sequence]

The system-design shorts open on a scale statement, show the obvious design under that load (three Redis boxes outlined in red at "1 million requests every second"), then swap in the alternative (signed access token checked locally: "signature, expiry, for messages, John's chats"). weFC9-w9J6s shows the failure concretely — "Wi-Fi disconnected" during a 20 GB upload — before "Resumable upload".

### Beginner-friendly yet rigorous — why [I]

Zero assumed vocabulary on screen (labels read "fetch data / send data", "your files", "settings"); rigor comes from using the true mechanism at toy scale, where the viewer can check it by eye.

---

## 4. Channel: @hello_interview

Evidence: 25 sheets; hellointerview.com pages (Delivery Framework, Real-time Updates, Scaling Reads, Bitly breakdown); their Substack post "How I'd Prepare for a System Design Interview if I Were Starting From Scratch" (10 Apr 2025). Later sections of the two pattern pages are paywalled; only their headings were readable.

### Formats [O]

| Format | Sheets | On screen |
|---|---|---|
| A. Presenter cut out over a flat dark-teal background, graphics above the head | 338NIknyedw, 38IqoJd7j5E, 4p9PY-4YboA, 5wiJvT7EY3o, 9HDu7pizcs8, AMMnSWYzaxs, DUcxGJ4k7AU, FCNwMYzCgno, MPFkGLZGe9M, Q3f5jmIwN3Y, SkLdk9JVIZ8, _6ef7AQ83rc, dW-meGlxS0c, fYxRC710KeI, ik-jcWtTtgU, ljd4WmSHUoY, rXgqzbkN6NU, t1y-iCAWVyk, LjCVenIae7g, Jla1aOtI9ao | Two presenters. Short sentence-fragment captions with punctuation ("The fix is", "That's it.", "Why?"). Big two-tone term cards ("SAGA PATTERN", "PRESIGNED URL", "SHORT POLLING"), numbered option cards ("1 Last Write Wins", "3 Cache"), pros/cons columns, logos, emoji and reaction memes |
| B. Coding walkthrough: animation on top, small presenter below or in a circle | 646JqBD6Wxo, HUY_YZX9oWs, H_JCFKfNA5s, h-tLxMBKA0g, xI3mes6_X7w | Title card "Dynamic Programming · Longest Increasing Subsequence · in 60 seconds"; one small array traced step by step with a one-line insight as the heading ("Only as big as the smallest", "Pop → height locked in", "Problem reduces to: can I make sum = 15?") |

### Hooks [O]

- Interview role-play in two speech bubbles: "Design the API layer for a social app" / "I'd use a REST API" marked with a red X (Q3f5jmIwN3Y).
- Workplace jeopardy: caption "And your boss is livid." then "You didn't ship a bug" (fYxRC710KeI).
- A cost shock: HashSet 1 TB vs HyperLogLog 12 KB (4p9PY-4YboA).
- A real company at a real scale: Slack, "2.3M queries/s", "over 40 million daily users" (ik-jcWtTtgU).
- A promise of a single trick: "until you see this trick", "what the stack is really storing".

### How the written material teaches [O, written pages]

- **Pattern pages follow one template:** The Problem (a named product: Google Docs, an Instagram feed) → The Solution as an ordered progression → When to Use in Interviews → When NOT to Use → Common Deep Dives phrased as the interviewer's follow-up questions in quotes ("What happens when multiple requests try to rebuild an expired cache entry simultaneously?"). Scaling Reads says the progression runs "from simple optimization to complex distributed systems": optimise inside the database, then scale it horizontally, then add external caches.
- **Problem breakdowns grade each option:** "Bad Solution / Good Solution / Great Solution", each with an "Approach" and a "Challenges" paragraph (Bitly page). The bad option is described with a concrete input so the failure is visible.
- **Numbers are derived in the open:** 100M DAU × 5 redirects = 500M/day ÷ 86,400 ≈ 5,787/s (Bitly page; I re-checked the arithmetic: 5,787.04).
- **Level expectations are explicit:** "What is Expected at Each Level? Mid-level / Senior / Staff+".
- **Stated philosophy:** deliver a working simple design first and add complexity in deep dives ("Stay focused!"); learn by "work[ing] backwards from common problems"; "not passively consume content"; expect to see "patterns emerge" after 5–6 problems.

The Shorts look like single cells lifted from this template **[I]**: one deep-dive question ("4 Ways to Fix Cache Stampede"), one ladder ("5 ways to scale reads"), one X-vs-Y decision, or one bad-versus-great contrast ("Why your upload server should never touch the file bytes" → "The fix is" → PRESIGNED URL).

### Beginner-friendly yet rigorous — why [I]

Emoji and sitcom reaction clips carry the emotion, so the words can stay technical. Rigor comes from stating when NOT to use the thing ("offset pagination: admin dashboards, small scale" in 9HDu7pizcs8; serializable's costs "lower throughput, lock waits, retries, higher latency" in _6ef7AQ83rc).

---

## 5. Cross-channel patterns

| Pattern | arjay_the_dev | KodeKloud | hello_interview | Basis |
|---|---|---|---|---|
| Opens on a question, verdict or stake, never on a definition | "GitHub is dying." | "Interview question" card | "And your boss is livid." | [O] first frames |
| One concrete instance or number carries the video | $12 box, 26,683 req/s | BANANA, Nina's row | 1 TB vs 12 KB | [O] |
| Shows the naive approach failing before the fix | 3,000 handshakes | 8 KB URL → 414 | REST answer with red X | [O] pieces; order [I] |
| One idea on screen at a time; a short heading names it | panel title + progress dots | marker heading per scene | term card / numbered card | [O] |
| Colour used as meaning, kept stable through a video | lime = the thing to watch; red = failing | pink/blue/yellow per entity | teal = right, red/orange = problem | [O] |
| Real products and logos as anchors | Postgres, Bun, Microsoft | Jira, YouTube, Google, Slack | Yelp, Uber, Cloudflare, Kafka | [O] |
| Interview used as the reason to care | skits; "System Design:" titles | "Interview:" prefix | speech-bubble role-play; level expectations | [O] |
| Bounded lists with a count | "5 stacks", "Step 3/5" | 20 servers, 4 steps | "4 ways", "Part 1 of 4" | [O] |
| States limits or when not to use | pass criteria, same hardware | "false positive" scene | "When NOT to use", pros/cons cards | [O] |
| Ends by pointing to depth elsewhere | long video, "link in bio" | course card | "Follow us for more DP tips" | [O] |

Differences that matter for skill design **[I]**:

- **Source of authority.** arjay: "I ran it." KodeKloud: "watch the mechanism run." Hello Interview: "this is what the interviewer is grading."
- **Who the viewer is cast as.** arjay: a builder with a small budget. KodeKloud: a curious beginner. Hello Interview: a candidate in the room.
- **Human presence.** Two channels keep a face on screen throughout; KodeKloud has none and still reaches the same top view counts. A face is not required for the explanation to land.

---
## 6. Title analytics (all 180 titles)

Method: 60 most recent shorts per channel; view counts as listed (rounded by YouTube). For each title feature I compare the median views of titles with the feature against titles without it, inside the same channel. "Lift" is that ratio. Script: `titlestats.py`, `topics.py`; raw output in `title_stats.md`, `topic_stats.md`.

**Read these as hints, not effects.** Samples are small (many cells under 10), views depend on the video and the algorithm as well as the title, and newer uploads have had less time to collect views. The last point is serious for KodeKloud (see 6.4).

### 6.1 Baselines

| Channel | n | Median views | Mean | Min | Max | Share of views from top 6 shorts |
|---|---|---|---|---|---|---|
| arjay_the_dev | 60 | 93,500 | 118,133 | 13,000 | 720,000 | 30 % |
| KodeKloud | 60 | 72,000 | 131,563 | 3,600 | 711,000 | 42 % |
| hello_interview | 60 | 44,000 | 54,940 | 6,400 | 186,000 | 28 % |

arjay has the highest floor: only 3 of 60 shorts are under 40k. KodeKloud is the most hit-driven.

### 6.2 Title features against views

Cells read: number of titles, median views with the feature, lift against the rest of that channel.

| feature | arjay_the_dev: n, med with, lift | KodeKloud: n, med with, lift | hello_interview: n, med with, lift |
|---|---|---|---|
| question (ends ? or starts How/Why/What/Is/Should) | 19, 92,000, 0.97x | 40, 77,500, 1.44x | 13, 41,000, 0.91x |
| ends with ? | 16, 95,000, 1.02x | 24, 72,500, 1.06x | 5, 15,000, 0.33x |
| starts How | 5, 66,000, 0.69x | 21, 83,000, 1.28x | 4, 40,500, 0.92x |
| starts Why | 1, 91,000, 0.96x | 7, 201,000, 3.05x | 3, 137,000, 3.19x |
| starts What | 3, 92,000, 0.97x | 8, 64,500, 0.83x | 2, 26,000, 0.58x |
| X vs Y | 8, 100,000, 1.09x | 7, 72,000, 1.00x | 4, 64,500, 1.54x |
| contains a number | 10, 104,500, 1.12x | 6, 107,500, 1.56x | 15, 59,000, 1.59x |
| list count (N ways/Top N/N step) | 1, 51,000, 0.54x | 0 | 8, 65,000, 1.65x |
| $12 server / benchmark | 10, 91,000, 0.95x | 0 | 0 |
| POV | 2, 126,000, 1.38x | 0 | 0 |
| "Interview" in title | 1, 13,000, 0.14x | 13, 99,000, 1.57x | 11, 27,000, 0.57x |
| prefix "Interview:" | 0 | 10, 135,500, 2.12x | 0 |
| "System Design" in title | 5, 133,000, 1.46x | 6, 98,500, 1.50x | 5, 45,000, 1.05x |
| named product/company | 11, 91,000, 0.96x | 19, 66,000, 0.92x | 6, 56,000, 1.33x |
| AI topic | 9, 118,000, 1.28x | 13, 65,000, 0.78x | 4, 11,000, 0.24x |
| in 60s / under 60 seconds / N mins | 0 | 1, 63,000, 0.88x | 5, 58,000, 1.41x |
| social-proof gap (Most engineers/53%/every SWE/you need/wrong/tricky) | 3, 162,000, 1.78x | 4, 122,000, 1.69x | 4, 110,500, 2.70x |
| alarm/death/hack | 9, 120,000, 1.32x | 4, 108,000, 1.57x | 4, 66,000, 1.57x |
| first person (I/my) | 4, 105,000, 1.12x | 0 | 1, 15,000, 0.33x |
| second person (you/your) | 6, 58,000, 0.60x | 8, 45,000, 0.58x | 7, 43,000, 0.96x |
| explained / for beginners | 0 | 7, 65,000, 0.90x | 5, 28,000, 0.62x |
| LeetCode problem name | 0 | 0 | 13, 27,000, 0.55x |
| behavioral/career | 4, 73,500, 0.77x | 0 | 8, 20,000, 0.41x |
| emoji | 1, 102,000, 1.11x | 19, 83,000, 1.28x | 0 |
| short title (<=4 words) | 26, 100,000, 1.16x | 11, 58,000, 0.79x | 13, 39,000, 0.87x |
| long title (>=9 words) | 3, 120,000, 1.30x | 14, 42,500, 0.49x | 19, 50,000, 1.35x |

Pooled across channels, after dividing each short's views by its channel median (1.00 = a typical short for that channel):

| Feature | n of 180 | Median, titles with it | Median, the rest |
|---|---|---|---|
| Starts with "Why" | 11 | 2.79 | 0.98 |
| Knowledge-gap claim ("Most engineers…", "53 % of developers…", "Tricky…", "every SWE should know") | 11 | 1.93 | 0.97 |
| Alarm or failure word (dying, hacked, never, broke, dangerous) | 17 | 1.42 | 0.97 |
| Contains a number | 31 | 1.32 | 0.93 |
| "X vs Y" | 18 | 1.06 | 0.98 |
| Career / behavioural / personality | 16 | 0.42 | 1.06 |

What this suggests **[I]**:

- **"Why" beats "What" and "How".** A "why" title implies a surprising cause; a "what is" title implies a definition. "What…" titles sit at or below channel median on all three channels.
- **A claim that most people get it wrong is the most reliable lift on every channel** (1.7x, 1.7x, 2.7x), though each cell has only 3–4 titles.
- **Numbers help when they are a scale or a count of options** ("1.5 billion messages a day", "4 ways", "31 Tbps"), on all three channels.
- **"X vs Y" alone is neutral.** It lifts only when a yardstick or verdict is attached ("Rust vs Java on a $12 Server" 323k; "REST vs GraphQL vs gRPC: which API wins…" 113k) and not when it is a bare pairing ("Docker Compose vs Kubernetes" 33k, "NGINX vs HAProxy" 40k).
- **"$12 server" is a series brand, not a guaranteed hit.** The ten benchmark-style arjay titles have the same median as the rest of his channel (0.95x) but contain his #2 and #3 shorts. High variance: the result has to be surprising (Lean, Rust-vs-Java) to break out.
- **"POV:" worked both times it was used** (148k, 104k; n = 2, an anecdote).
- **"in 60s / under 60 seconds"** gives hello_interview 1.4x (n = 5), mostly from one short (Maximal Square, 144k).
- **Second-person titles ("you/your") underperform on two channels** (0.6x). The winning titles describe the world or the trap rather than addressing the viewer.
- **Topic matters more than phrasing at the bottom.** Career advice, guest-personality clips (KodeKloud's four Kelsey Hightower shorts: 3.6k–10k) and bare LeetCode problem names are the weakest group everywhere.
- **AI topics are not automatically strong.** arjay 1.28x, KodeKloud 0.78x, hello_interview 0.24x (their two vector-search shorts are also their newest uploads, so that last figure is confounded).

### 6.3 Topic selection — what each channel chooses to explain

Hand-built keyword classes (imperfect; a title belongs to the first class it matches). Cells: number of shorts, median views, share of the channel's total views.

| topic class | arjay_the_dev (n, median, share of views) | KodeKloud (n, median, share of views) | hello_interview (n, median, share of views) |
|---|---|---|---|
| career/behavioral/vlog | 6, 54,000, 5% | 5, 8,400, 1% | 10, 18,500, 6% |
| coding problem (DSA) | 0 | 0 | 15, 27,000, 17% |
| benchmark/experiment (I measured it) | 12, 91,000, 25% | 0 | 0 |
| news/incident/hot take | 9, 120,000, 23% | 15, 66,000, 30% | 0 |
| AI engineering concept | 6, 51,500, 7% | 5, 63,000, 5% | 3, 11,000, 2% |
| system design: product/scenario | 7, 104,000, 11% | 9, 91,000, 13% | 5, 40,000, 13% |
| X vs Y / choice | 4, 93,000, 6% | 4, 68,000, 3% | 4, 90,500, 10% |
| pattern / building block | 16, 98,500, 24% | 22, 92,500, 48% | 23, 65,000, 51% |

Observed selection habits **[O from titles]**:

- **arjay_the_dev** rotates four content types of roughly equal weight: measured experiments (12), patterns and building blocks (16), news or incident reactions (9), and small product scenarios (7). His scenarios are features, not products: a typing bubble, deleting posts, account sharing, going offline. His news shorts have the highest median (120k).
- **KodeKloud** picks "how does the thing you use every day actually work" (DNS, cookies, passwords, compression, routers, NAT, VPN vs HTTPS, YouTube resume, Google Maps traffic) and fast reactions to new releases (MCP vs UTCP 654k, HTTP QUERY 463k, Anthropic's Git replacement 416k). Fundamentals framed as interview questions are its best performers; pure DevOps tooling (Kubernetes disaster recovery 24k, Vault 24k, Docker Compose vs Kubernetes 33k) is among its weakest, although tooling is the company's core product.
- **hello_interview** draws from a fixed syllabus: database internals and concurrency (locking, isolation, transactions, indexes), scaling reads and writes, real-time updates, plus DP/stack coding problems and behavioural advice. System-design fundamentals carry it (51 % of views from 23 shorts); coding problems and behavioural content are 25 of 60 uploads but 23 % of views.
- **Shared sweet spot:** a mechanism the viewer already depends on but has never looked inside, at a scale or price they can picture.

Recurring series **[O]**: arjay "$12 Server" (plus "System Design: <feature>", "POV: <situation>", "The Advent of System Design"); KodeKloud "Interview: <question>" and "System Design: How <product> …"; hello_interview "Scaling Writes: Part N of 4", "<topic> in (under) 60s", "N ways to …. Most engineers only know M."

### 6.4 Recency check

Lists are newest-first. Spearman correlation between list position and views (positive means older shorts have more views):

| Channel | rho | Median, newest 20 | Middle 20 | Oldest 20 |
|---|---|---|---|---|
| arjay_the_dev | −0.18 | 97,000 | 118,000 | 75,500 |
| KodeKloud | +0.61 | 39,500 | 67,500 | 186,500 |
| hello_interview | −0.07 | 47,500 | 51,000 | 29,500 |

KodeKloud's older shorts have far more views, so any feature concentrated in its older uploads looks better than it is. All ten "Interview:" titles are in the older half. Restricting to KodeKloud's oldest 30 shorts, "Interview:" titles have a median of 135,500 against 100,000 for the other twenty: the advantage shrinks from 2.1x to about 1.35x. It is also unknown whether KodeKloud dropped the prefix because it stopped working or for another reason. For the other two channels recency is not a meaningful confound.

---
## 7. Learning-science foundations (evidence-independent)

These are the published findings the later skills should rest on. Effect sizes are quoted only where I confirmed them in this session; elsewhere I give the direction of the finding.

| # | Principle | What the research says | What it implies for a 60–90 s explanation | Seen on the channels |
|---|---|---|---|---|
| 1 | **Limited working memory; cognitive load** | People hold only about four new chunks at once (Cowan 2001). Instruction should cut load that does not serve the idea (Sweller 1988; Sweller, van Merriënboer & Paas 2019). | One idea per short. At most 3–4 new terms. Every new term is defined in plain words the moment it appears. | One heading per scene; arjay's "Key Term: CMS" card |
| 2 | **Coherence** | Removing interesting but irrelevant material improves learning. Mayer (2021) reports a median effect of 0.86 across 19 tests. | Cut anything the viewer could not be quizzed on. Jokes and memes must sit on the idea, not beside it. | Mostly followed; Hello Interview's reaction memes are the open question |
| 3 | **Signaling** | Cues that point at the essential part help (median effect 0.70 across 28 tests, Mayer 2021). | Highlight the one element that changes; name each beat with 2–4 words. | Lime highlight, dashed outlines, marker headings |
| 4 | **Spatial and temporal contiguity** | Words and the picture they describe should be near each other and appear together (Mayer 2021; Noetel et al. 2022 rank contiguity and signaling among the largest effects). | Labels on the diagram, not in a legend. Say the number as it appears. | Labels sit on every box; captions on the seam next to the panel |
| 5 | **Modality and redundancy** | Spoken words plus pictures beat on-screen paragraphs plus pictures; reading the narration aloud from full on-screen text adds little or hurts (Mayer 2021 lists redundancy at about 0.10). | On-screen text = keywords and numbers only. Full sentences are spoken. | Captions are 2–4 word fragments, not sentences |
| 6 | **Segmenting** | Breaking a lesson into short units improves retention and transfer, small-to-medium effects (Rey et al. 2019, 56 studies). | Build in visible beats with a hard cut between them; a series beats one long video. | "Part 1 of 4", "Step 3/5", numbered cards |
| 7 | **Personalization and embodiment** | Conversational wording and a visible, gesturing instructor help (Mayer 2021). Guo, Kim & Rubin (2014), from about 6.9 million edX sessions, found shorter videos, informal talking-head segments and hand-drawn tablet styles more engaging. Engagement is not the same as learning. | Talk to one person in plain speech. Hand-drawn or informal visuals are fine. | Kitchen setting, sofa skits, marker lettering |
| 8 | **Curiosity as an information gap** | Curiosity rises when people notice a specific gap between what they know and what they want to know (Loewenstein 1994). | Open with a question the viewer almost can answer, or a result that contradicts what they expect. | "?" bars before the benchmark; "Most engineers only know 2" |
| 9 | **Concreteness and "stickiness"** | Concrete, unexpected, credible, story-shaped messages are remembered (Heath & Heath 2007, a practitioner synthesis rather than a controlled study). Concrete examples before the abstract rule, then fading to the rule, aid transfer (Fyfe, McNeil, Son & Goldstone 2014). | Start from one instance with real values; state the general rule only after it. | BANANA; Nina's row; $12 box |
| 10 | **Worked examples** | Novices learn more from studying a worked solution than from solving unaided (Sweller & Cooper 1985; Renkl 2014). | Trace one small case fully, step by step, with the intermediate values visible. | DP table filling in; "4 steps" down the B-tree |
| 11 | **Analogy by structure** | Analogies help when the relations map, not just the surface; comparing two cases produces a transferable schema (Gentner 1983; Gick & Holyoak 1983; Alfieri, Nokes-Malach & Schunn 2013 meta-analysis). | Choose the analogy by matching the relationships, state where it breaks, and prefer two contrasting cases over one example. | "Index = a book's table of contents" (Bitly page); X-vs-Y shorts |
| 12 | **Problem before solution** | Meeting a problem, or contrasting cases, before being told the answer prepares people to learn from the telling (Schwartz & Bransford 1998; Kapur 2008; Sinha & Kapur 2021 meta-analysis). | Show the naive approach and let it fail before naming the fix. | Naive → breaks → fix pieces on all three channels |
| 13 | **Refuting misconceptions** | Stating the common wrong idea and then correcting it works better than a clear exposition alone, which can leave the wrong idea intact (Muller, Bewes, Sharma & Reimann 2008; Tippett 2010). | Name the wrong belief out loud, show why it fails, then give the right model. | "REPEATABLE READ won't save you"; "More CPU cores = more users?"; "Never trust average latency" |
| 14 | **Retrieval practice** | Trying to recall strengthens memory more than re-reading (Roediger & Karpicke 2006; Dunlosky et al. 2013 rate practice testing "high utility"). | End with one question the viewer must answer from memory, or a prediction to make before the reveal. | Not visible in stills — open question |
| 15 | **Self-explanation** | Learners who explain each step to themselves understand more (Chi et al. 1989). | Ask "why does this step work?" in the middle; the skit's "and why is that" does this for the viewer. | arjay's sofa character |
| 16 | **Expertise reversal** | Supports that help novices can slow experts (Kalyuga, Ayres, Chandler & Sweller 2003). | A skill must ask who the audience is; the beginner version and the interview version of the same topic differ. | Hello Interview's Mid / Senior / Staff expectations |

Two cautions. First, Mayer's median effect sizes come largely from short lab lessons with immediate tests; a separate meta-analysis of his own studies, found in search, puts the overall effect nearer g = 0.37 and shrinking over time (authors not verified in this session). Second, view counts measure attention, not understanding. None of the evidence here shows that viewers of these channels learn more; the user's own judgement that beginners understand them is the only outcome evidence we have.

References

- Alfieri, L., Nokes-Malach, T. J., & Schunn, C. D. (2013). Learning through case comparisons: a meta-analytic review. *Educational Psychologist*, 48(2).
- Chi, M. T. H., Bassok, M., Lewis, M., Reimann, P., & Glaser, R. (1989). Self-explanations. *Cognitive Science*, 13.
- Cowan, N. (2001). The magical number 4 in short-term memory. *Behavioral and Brain Sciences*, 24.
- Dunlosky, J., et al. (2013). Improving students' learning with effective learning techniques. *Psychological Science in the Public Interest*, 14.
- Fyfe, E. R., McNeil, N. M., Son, J. Y., & Goldstone, R. L. (2014). Concreteness fading in mathematics and science instruction. *Educational Psychology Review*, 26.
- Gentner, D. (1983). Structure-mapping. *Cognitive Science*, 7.
- Gick, M. L., & Holyoak, K. J. (1983). Schema induction and analogical transfer. *Cognitive Psychology*, 15.
- Guo, P. J., Kim, J., & Rubin, R. (2014). How video production affects student engagement. *Proc. ACM Learning @ Scale*. doi:10.1145/2556325.2566239
- Heath, C., & Heath, D. (2007). *Made to Stick*. Random House.
- Kalyuga, S., Ayres, P., Chandler, P., & Sweller, J. (2003). The expertise reversal effect. *Educational Psychologist*, 38.
- Kapur, M. (2008). Productive failure. *Cognition and Instruction*, 26.
- Loewenstein, G. (1994). The psychology of curiosity. *Psychological Bulletin*, 116.
- Mayer, R. E. (2021). *Multimedia Learning* (3rd ed.). Cambridge University Press; and Mayer & Fiorella (eds.), *The Cambridge Handbook of Multimedia Learning* (3rd ed., 2022).
- Muller, D. A., Bewes, J., Sharma, M. D., & Reimann, P. (2008). Saying the wrong thing: improving learning with multimedia by including misconceptions. *Journal of Computer Assisted Learning*, 24.
- Noetel, M., et al. (2022). Multimedia design for learning: an overview of reviews with meta-meta-analysis. *Review of Educational Research*, 92.
- Renkl, A. (2014). Toward an instructionally oriented theory of example-based learning. *Cognitive Science*, 38.
- Rey, G. D., et al. (2019). A meta-analysis of the segmenting effect. *Educational Psychology Review*, 31.
- Roediger, H. L., & Karpicke, J. D. (2006). Test-enhanced learning. *Psychological Science*, 17.
- Schwartz, D. L., & Bransford, J. D. (1998). A time for telling. *Cognition and Instruction*, 16.
- Sinha, T., & Kapur, M. (2021). When problem solving followed by instruction works. *Review of Educational Research*, 91.
- Sweller, J. (1988). Cognitive load during problem solving. *Cognitive Science*, 12.
- Sweller, J., & Cooper, G. A. (1985). The use of worked examples as a substitute for problem solving in learning algebra. *Cognition and Instruction*, 2.
- Sweller, J., van Merriënboer, J. J. G., & Paas, F. (2019). Cognitive architecture and instructional design: 20 years later. *Educational Psychology Review*, 31.
- Tippett, C. D. (2010). Refutation text in science education. *International Journal of Science and Mathematics Education*, 8.

Citations other than Mayer (2021), Guo et al. (2014), Rey et al. (2019) and Noetel et al. (2022) are given from memory of the standard literature; volume numbers and page details were not re-checked online in this session.

---

## 8. Written-material research — what was found

| Source | Reached | What it gave |
|---|---|---|
| hellointerview.com Delivery Framework | Yes (full) | Timed interview structure: Requirements ~5 min, Core Entities ~2, API ~5, optional Data Flow ~5, High-Level Design ~10–15, Deep Dives ~10. "Stay focused!" — simple design first |
| hellointerview.com patterns: Real-time Updates, Scaling Reads | Partly (opening sections full, later sections headings only — paywalled) | The page template in section 4; the "two hops" split; the three-stage read-scaling progression; deep-dive questions in the interviewer's voice |
| hellointerview.com Bitly breakdown | Yes | Bad / Good / Great grading with Approach and Challenges; open arithmetic; per-level expectations |
| Hello Interview Substack, 10 Apr 2025 | Yes | Four-step preparation plan; "work backwards from common problems"; active practice over passive viewing |
| kodekloud.com/about-us; CNCF "Humans of Cloud Native" profile | Yes | Founder's aim of making complex technology simple; byte-sized lectures paired with labs. Nothing on Shorts production |
| creatordb.app profile of arjay_the_dev | Yes, but low reliability (AI-assisted summary) | Background only: ex-Amazon, startup, system-design app, free guide |
| Interviews or podcasts where any of the three describe how they script or produce Shorts | **Not found** in three searches | — |
| arjay's own site, guide, newsletter or LinkedIn posts | **Not found**; URL unknown | — |

Note for the coordinator: the WebFetch tool could not resolve these hosts in this session; the pages were retrieved with curl through the session proxy instead. Saved copies are in `web/`.

---

## 9. What the transcripts and dense frame sequences must answer

Please send, per short: the transcript with timestamps (word-level if possible), frames every ~1.5 s, duration, and if available the description and pinned comment. The questions below are the ones whose answers will change what goes into the skills.

**A. The first five seconds**

1. What are the exact first one or two sentences, and how many seconds pass before the first technical term? Before the first number?
2. Which hook type opens each short: verdict, question, contest, scenario ("you're on call…"), misconception, or scale number? Does the hook type track views inside a channel?
3. Does the spoken hook repeat the title, or does it add to it?
4. Is the topic named before or after the problem is posed?

**B. Structure and pacing**

5. What is the beat sequence of each short, with a timestamp for each beat? Is "problem → naive → breaks → fix" really the modal order, and what share of shorts use it?
6. How long is each beat, and how many beats fit in a short? What is the total length distribution per channel (the brief says "under a minute"; KodeKloud has a title "Explained in 3 Mins")?
7. Speaking rate in words per minute, and total word count. This sets the word budget for a script.
8. How many distinct concepts and how many new terms appear per short? Is each new term defined, and in how many words?
9. Where does the single most important sentence sit — at the end, or stated early and repeated?
10. How do they end: a one-line takeaway, a question to the viewer, a trade-off, a call to action, a cliff-hanger to the next part? How many seconds is the outro?

**C. Explanation moves**

11. Is there an analogy? Where in the timeline, how long, from what domain (everyday object, another system), and do they say where it breaks?
12. When a number appears, is it measured, quoted from a named source, or illustrative? Do they say which?
13. How is the naive approach introduced — owned by "you", by a character, or by "most people"? Is it treated as reasonable or as silly?
14. Is the failure quantified (a count, a latency, a cost) or only described?
15. How many fixes are offered — one, or a ladder? If a ladder, how many seconds per rung and is the trade-off of each rung stated?
16. Do they say when NOT to use the fix? In how many words?
17. Is there any question to the viewer, a pause before a reveal, or a "guess first" moment?
18. For hello_interview: what is the literal "one-sentence answer" and where does it fall? Do they name the interviewer's likely follow-up?
19. For arjay's skits: how many turns, who speaks first, and how much of the explanation is carried by the questioner's lines?
20. For arjay's benchmarks: are method and caveats spoken (hardware, load pattern, pass criteria), and how much time do they get relative to the result?

**D. Visuals and their timing**

21. How often does the picture change (seconds per visual state)? Does each change coincide with a new spoken clause?
22. Is each diagram built up piece by piece, or shown complete and then highlighted?
23. Does on-screen text repeat the spoken words, compress them to keywords, or add information that is not spoken?
24. Does a layout persist while one element changes, and for how long before a full scene change?
25. How is colour assigned — per entity, per state (good/bad), per speaker — and is it stable across a whole short and across the series?
26. What is the first visual state and the last one? Does the final frame hold a summary?
27. For KodeKloud: what does the narration sound like — second person, questions, named characters ("Alan", "John", "Mike")? Is the voice human or synthetic? Are there captions at all?
28. For hello_interview: do the meme and emoji inserts land on a content beat or between beats, and how long do they stay?

**E. Topic and question selection**

29. Do descriptions, pinned comments or spoken lines reveal where topics come from: viewer comments, the creator's own incident, a news item, a course syllabus, a sponsor?
30. Which shorts are sponsored (e.g. the Elastic demo card in TJWr9AbQb_Q), and does the structure change when they are?
31. For news-reaction shorts: how soon after the event were they posted, and do they add a mechanism or only a summary?
32. Upload dates, so that views can be normalised by age (this would settle the KodeKloud "Interview:" question in 6.4).
33. Likes and comment counts, and the top comments: do viewers report understanding, ask follow-ups, or dispute the claims? Disputes mark where rigor was questioned.

**F. To check claims in this draft**

34. Are the still-frame fragments I ordered as naive → fix really in that order?
35. Is arjay's skit format older than his split-screen format, and did views change with the switch?
36. Do Hello Interview shorts map one-to-one onto sections of their written pages?

---

## 10. Evidence notes

- **Frames reviewed:** all 75 sampled shorts (25 per channel). I re-cut each contact sheet into centre-cropped tiles at higher zoom (`crops/`, `hi2/`) so captions and labels were legible; the originals in `sheets/` show the same frames.
- **Sheet IDs behind each observation** are given inline in sections 2–4.
- **Stills per short:** 4 for most arjay and KodeKloud shorts, 3 for most hello_interview shorts; in every case one of them duplicates the cover.
- **Numbers quoted from frames** are what the graphic displayed. I did not verify any creator's benchmark or company statistic.
- **Files produced:** `ANALYSIS.md` (this file), `title_stats.md`, `topic_stats.md`, `titles.json`, `titlestats.py`, `topics.py`, `web/*.txt` (saved pages).

## 11. Limits of this draft

- No audio or transcript: wording, order, timing, tone, pacing and endings are unknown or inferred.
- Three effective stills per short cannot show motion, build-up or transitions, which are central to how KodeKloud and arjay explain.
- The sample is the 60 most recent shorts per channel; 75 of 180 were looked at. Older formats and any deleted shorts are missing.
- Title statistics are observational, small-sample, unadjusted for upload date, and say nothing about learning.
- The topic classes in 6.3 are my own keyword rules; a few titles could sit in two classes.
- arjay_the_dev has almost no written footprint that I could find, so his section rests on stills and titles alone. He is the user's favourite and the least documented, which makes his transcripts the highest priority.
- hellointerview.com pattern pages were only partly readable (paywall); KodeKloud's site describes courses, not Shorts.
- Some sampled titles refer to products or events I cannot verify (for example "ARTEX", "Claude Duet", "Scion"); I report what the frames show and make no claim about them.

Credit: the techniques described are those of @arjay_the_dev, @KodeKloud and @hello_interview. This document describes them in my own words and reproduces no script.
