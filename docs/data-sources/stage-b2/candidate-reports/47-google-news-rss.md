# Stage B2 supplementary assessment — Google News RSS

**Candidate:** Google News RSS search feeds  
**Source universe:** additional user-proposed candidate, outside the original 46 B1 KEEP/CONDITIONAL entries  
**Research date:** 2026-12-24  
**Assessment state:** HISTORICAL_ENDPOINT_AND_PIPELINE_TESTED; TERMS-OF-USE GATE UNRESOLVED  
**Project role:** broad supply-chain news discovery and early event leads

## 1. What it provides

Google News RSS search feeds return news-item metadata in RSS/XML form. In the user's earlier experiments, targeted searches for materials and supply-chain disruptions returned relevant article titles, publisher names, publication dates and Google News links. This makes the feed useful for discovering possible events that structured operational feeds may not cover.

It is a discovery source, not a verified event database. A headline alone does not prove that an event happened as described, that it is current, or that it affected a specific supplier, port, route or shipment.

## 2. Evidence from the user's earlier experiments

The user's prior experiments provide concrete evidence of technical usefulness:

- A targeted Sigma Lithium query returned **9 articles**, with all 9 titles judged relevant to the query during that test. The articles covered a disruption, related legal developments and a later recovery. These were multiple reports about a related event sequence, not nine independent incidents.
- A later collection run gathered approximately **822 RSS items across 11 targeted queries**. Earlier collection summaries also report 859 items in a separate run; counts differ by run and should not be combined as one dataset.
- The pipeline applied date-window filtering, duplicate-candidate detection and event-relationship candidate detection. One recorded run retained 160 items in the 30-day window, with 44 event-correlation candidates; later iterations changed duplicate and relationship counts as rules were refined.
- The user found this approach more useful for targeted supply-chain discovery than the earlier GDELT experiments.

These results support a strong technical-fit rating for discovery. They do not prove full article-text access, source truth, stable long-term feed behaviour or permission for this project's automated use.

## 3. Data fields and practical limits

Observed RSS items included headline/title, publisher/source, publication date and a Google News article link. The feed does not provide a dependable structured incident record with verified event type, affected assets, exact location, severity or supply-chain impact. Links may redirect through Google News, and article access depends on the publisher.

The pipeline must:
- preserve the original headline, publisher, publication timestamp, feed URL and retrieval timestamp;
- store each article as a source observation, not a confirmed incident;
- resolve duplicates and related coverage without counting every article as a separate event;
- retain links and provenance;
- send candidate observations to the later event-intelligence and verification stages;
- never invent facts from a headline or infer shipment impact without separate evidence.

## 4. Coverage and query design

Search coverage depends on the selected query terms, language, publisher indexing and Google News ranking. Material-specific queries (for example lithium, nickel, cobalt, graphite, copper and rare-earth magnets) were useful in earlier experiments. Narrow query design is preferable to broad queries that produce noisy results or exceed the feed's practical item window.

The feed should not be treated as exhaustive global news coverage. Missing an article does not mean an event did not happen.

## 5. Access, cost and usage rights

The feeds were technically accessible without an API key in earlier tests. However, the feed's own copyright notice states that it is made available for rendering Google News results in a personal feed reader for personal, non-commercial use. That language creates a material question for a programmatic supply-chain monitoring pipeline, even if the project is an academic prototype and not a commercial product.

The current review does not establish that automated collection, database persistence, derived analysis, dashboard display or use in a multi-agent application is permitted. A non-commercial academic purpose should not be assumed to override the feed's stated restriction.

No paid API, account, subscription or alternative provider was purchased or configured. Before any Stage C automation, the intended use should be checked against the current feed notice and applicable terms; if the use is outside the permitted scope, use a source whose licence expressly supports the intended research workflow.

## 6. Project fit

**Strengths:** broad discovery, material-specific search, fast coverage of emerging disruptions, useful publisher/date metadata, low technical setup.

**Weaknesses:** noisy results, repeated coverage of one event, incomplete article metadata, Google redirect links, no authoritative event verification, variable query coverage, undocumented feed behaviour and restrictive stated use.

Google News RSS complements official operational sources because it can surface events before a structured provider publishes a matching alert. It does not replace UKMTO, IMD, PortWatch, traffic feeds or aviation observations.

## 7. Stage B disposition

**TECHNICAL FIT: ADVANCE — STRONG DISCOVERY CANDIDATE.**  
**OVERALL DISPOSITION: HOLD — RIGHTS / AUTOMATED-USE CLARIFICATION.**

The prior experiments justify retaining Google News RSS as a serious candidate rather than dismissing it as a weak source. However, the stated personal, non-commercial feed-reader restriction is a blocker for recommending it as an automated project connector without clarification. It should not enter the approved Stage C automated test set until the intended use is confirmed as permitted.

If permission is confirmed, Stage C should test a small number of focused material queries, repeat collection over time, inspect feed item stability, resolve publisher URLs where allowed, measure duplicate/event-cluster quality, and record the exact RSS copyright notice. No full-text scraping should be assumed.

## 8. Questions to resolve before Stage C

1. Does the current Google News RSS feed notice permit this academic project's automated collection and internal processing?
2. Are persistent storage, derived classification, internal dashboard display and presentation/demo use permitted?
3. Can the project retain only limited metadata and publisher links, or does the restriction still prohibit this use?
4. If the intended use is not permitted, which alternative news source has terms that expressly allow academic automated monitoring?

## Sources

- User's earlier Google News RSS experiments and pipeline reports (December 2026): 9/9 relevant titles in one targeted test; approximately 822 items across 11 queries in a later collection run; subsequent deduplication/event-correlation experiments.
- [Google News feed terms and use notice](https://news.google.com/rss)
- [Google News Terms of Service](https://www.google.com/intl/en_us/terms_google_news.html)
- [Google for Developers — Feedfetcher](https://developers.google.com/crawling/docs/crawlers-fetchers/feedfetcher)
