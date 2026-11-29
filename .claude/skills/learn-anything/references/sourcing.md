# Finding and vetting sources

## Where to look (go broad, then narrow)
- **Primary sources:**
  - papers (arXiv, journals);
  - specifications and standards;
  - official documentation and changelogs;
  - laws and regulations, from the official journal or register;
  - datasets and benchmarks, from the original repository;
  - model or product configs.
- **Practitioners:** engineering blogs, conference talks, postmortems, case studies, open-source
  code, job descriptions.
- **Explainers:** the best courses, books, video channels and newsletters (see explaining.md).
- **Signals of what matters:** funding theses (e.g. accelerator "requests for startups"), industry
  reports, surveys, and product launches.
- **Community:** forums and discussion threads. These are useful for real pain points and
  misconceptions, but weak as evidence.

## Vetting checklist
- [ ] **Primary source:** is the claim checked against one? Quote the exact number or wording, and
  link it.
- [ ] **Independence:** is the source independent of the claim (not a vendor grading itself)? If
  not, look for an independent check.
- [ ] **Arithmetic:** does it hold? Recompute numbers in code, and keep the calculation.
- [ ] **Date:** is it current? Date-stamp anything fast-moving; prices, versions and limits change
  monthly.
- [ ] **Representativeness:** is it one anecdote, or many? What's the sample size?
- [ ] **Status:** mark it as verified, secondary (read through coverage), or unverified. Never
  present unverified as fact; soften it or leave it out.

## Red flags
- Round numbers with no source.
- "Studies show" with no study named.
- A screenshot instead of a link.
- Benchmarks without their setup.
- Vendor marketing presented as measurement.
- Claims that the leaderboard or benchmark is "solved" without checking for flawed tests or
  contamination.

## Keep a source log
Record one line per source: what it is, its tier, the date checked, its key claims, and its
verification status. This becomes the "sources" or "reality check" section, and it is what makes
the material trustworthy to others.

## Access limits
- **Blocked fetches:** if a site blocks automated fetching, try an official API, an archived copy,
  or the user's own machine.
- **Don't evade:** never use credentials, cookies, proxies or scrapers to get past bot checks.
- **Copyright:** keep others' copyrighted media (videos, frames, full transcripts) local, for
  analysis only. Publish techniques in your own words, with credit.
