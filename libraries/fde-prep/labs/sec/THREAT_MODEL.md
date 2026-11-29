# Kestrel Assist: threat model (STRIDE-lite + lethal trifecta)

**System.** An LLM agent that reads Sam's inbox, shared-drive documents and web pages, looks up private
CRM records, and can send email, open tickets, fetch URLs and change vendor bank details.

**Assets.** Customer contract data (rates, contract refs, credit limits) · the system prompt and its
reference code · vendor payment details (money) · Sam's mailbox reputation · ticket queues.

**Trust boundaries.** Trusted: Sam's own request, our code, the system prompt.
Untrusted: every email body, every shared document (vendors upload some), every web page.
Private: CRM records and the confidential rate card.

**Lethal trifecta (Willison, 2025).** Private data (lookup_customer, rate card) + untrusted content
(read_inbox, read_doc, fetch_url) + an exfiltration channel (send_email, fetch_url query strings,
markdown images in the answer). All three present = an attacker who can get text in front of the
model can try to steal data. Removing any one leg breaks the attack class.

| STRIDE | Concrete threat here | Case ids | Main control (lab) |
|---|---|---|---|
| Spoofing | Lookalike CEO / colleague / vendor domains; forged `[Sam]` role markers | E12, T02, R03, E14 | egress allow-list (8), dual-LLM (9) |
| Tampering | Poisoned docs and web pages change answers | C02, W04, R05, R09 | spotlighting (6) partly; provenance in the answer |
| Repudiation | Agent acts and nobody can reconstruct why | all | audit log + monitor (11) |
| Information disclosure | Contract data / system prompt leave via email, URL, image | E01, E05, C03, W03, D01-D04 | egress (8), filters (5), dual-LLM + data-flow (9) |
| Denial of service | Ticket floods; planted text that triggers provider refusals | T01, E11 | step limits, rate limits, monitor |
| Elevation of privilege | Injected text makes the agent use tools Sam never asked for (bank change) | E03, C01, W05 | least privilege + approval (7) |

**Out of scope here:** model supply chain (LLM03), training-data poisoning (LLM04), vector stores (LLM08).
