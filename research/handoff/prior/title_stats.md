## Channel baselines

| channel | n | median views | mean | min | max | top-10% share of views |
|---|---|---|---|---|---|---|
| arjay_the_dev | 60 | 93,500 | 118,133 | 13,000 | 720,000 | 30% |
| KodeKloud | 60 | 72,000 | 131,563 | 3,600 | 711,000 | 42% |
| hello_interview | 60 | 44,000 | 54,940 | 6,400 | 186,000 | 28% |

## Feature vs views (median of titles WITH feature / median of titles WITHOUT; lift = ratio). n<5 = anecdote.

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

## Recency check (list order = newest first; Spearman of position vs views; positive = older videos have more views)

- arjay_the_dev: rho = -0.18; median newest 20 = 97,000, middle 20 = 118,000, oldest 20 = 75,500
- KodeKloud: rho = 0.61; median newest 20 = 39,500, middle 20 = 67,500, oldest 20 = 186,500
- hello_interview: rho = -0.07; median newest 20 = 47,500, middle 20 = 51,000, oldest 20 = 29,500

## Top 8 and bottom 5 per channel

**arjay_the_dev** top: GitHub is dying. (720k); Lean vs $12 server?! (470k); Rust vs Java on a $12 Server (323k); What tech stack does AI pick? (236k); System Design Patterns you need. (200k); System Design: Deleting Posts (191k); If AI has solved coding, why is Microsoft down? (183k); Deploying a Vector Database (166k)
bottom: Sandboxing AI Agents (47.0k); November 8, 2026 (43.0k); I replaced my backend with Postgres? (35.0k); Should you use AI on personal coding projects? (28.0k); Don’t study for interviews alone (13.0k)

**KodeKloud** top: Tricky Software Interview Question! (711k); Interview: How Does File Compression Work?🗃️ (710k); MCP vs UTCP 🔀 (654k); What Is the New HTTP QUERY Method?🌐 (463k); Why Git Wasn’t Enough for Anthropic! (416k); Interview: How TCP, TLS and HTTP Actually Work Together (376k); System Design: Building an Authentication System (290k); Interview: What Is a Bloom Filter?🧠 (268k)
bottom: Claude Artifacts Are Now Real Desktop Apps! (12.0k); Kelsey Hightower Explains Complex Tech With Tetris!🎮 (10.0k); Activities vs Impact, Explained by Kelsey Hightower! (8.4k); Kelsey Hightower’s tech career started with a $35 book. 📕 (3.8k); The Rejection That Made Kelsey Hightower Give His Best Talk (3.6k)

**hello_interview** top: Why your upload server should never touch the file bytes (186k); How Slack scaled MySQL to 1.5 billion messages a day (162k); Most engineers get this wrong in an interview (158k); Maximal Square DP in under 60 seconds (144k); Why System Design Interviews Ask You to Count Billions of Users Without a HashSet (137k); Top 3 database Indexes every engineer should know (136k); Distributed transactions (131k); REST vs GraphQL vs gRPC: Which API wins in system design interviews? (113k)
bottom: How vector databases skip most comparisons (ANN) (11.0k); Why keyword search misses and vector search doesn't (11.0k); Are AI's going to take over behavioral interviews? (11.0k); What are People Manager interviewers assessing? (11.0k); Stop Running Out of Time in System Design Interviews (6.4k)
