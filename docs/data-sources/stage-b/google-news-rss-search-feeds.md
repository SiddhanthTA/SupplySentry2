# Stage B source assessment: Google News RSS search feeds

**Research date:** 2026-12-24  
**Branch:** phase-2/source-feasibility  
**Stage:** B  
**Assessment status:** Third-party live-feed evidence and official Google terms reviewed. Direct retrieval from this hosted runtime failed; local inspection of the current feed copyright element remains pending.  
**Role:** News discovery for headlines and publisher metadata across regional Google News editions.

## 1. What it provides

Google News exposes RSS-style URLs for top stories, topic/section feeds and keyword/search feeds. A commonly observed search URL pattern is:

    https://news.google.com/rss/search?q=YOUR_QUERY&hl=en-IN&gl=IN&ceid=IN:en

Commonly observed parameters:
- q: search phrase/keywords and some search operators.
- hl: interface language/locale.
- gl: country edition.
- ceid: country-language edition identifier.

This can help discover media reports about port/airport/rail/road disruptions, factory shutdowns, strikes, supplier incidents, border restrictions, sanctions, export bans, natural hazards and geopolitical events.

It is a news-discovery mechanism, not an authoritative operational feed. Headlines are candidate reports, not confirmed incident records.

## 2. Documentation status

Google does not publish a formal, versioned public developer specification for a Google News RSS search API in the documentation reviewed on 2026-12-24. The URL shape and fields are observed behaviour described by independent feed-reader and developer tests.

References:
- Recent Google News RSS live tests and URL construction (2026-10-31): https://sparkfeed.dev/guides/google-news-rss/
- Independent live-feed inspection, including the feed copyright element (2026-09-17): https://answerline.dev/blog/google-news-rss/
- Independent Python/RSS test (2026-10-30): https://dev.to/siftwright/google-news-rss-vs-a-google-news-api-what-you-actually-get-with-working-python-484i
- Google News Help: https://support.google.com/googlenews/
- Current Google Terms of Service (effective 2026-07-30): https://policies.google.com/terms
- Google Feedfetcher documentation (this describes retrieval of publisher feeds added by users, not the consumer Google News search RSS interface): https://developers.google.com/crawling/docs/crawlers-fetchers/feedfetcher

Do not confuse Google News RSS search results with publisher-owned RSS feeds, Google's Feedfetcher, or third-party paid scraping/API services.

## 3. Authentication and access

- Public RSS URLs have been observed to work without an API key, Google account or paid subscription.
- No OAuth flow, API-key registration or developer product was identified for this RSS interface.
- Observed output is RSS 2.0 XML over HTTPS.
- There is no published developer support contract, uptime guarantee or versioned API schema.

This makes the feed technically easy to try, but it should not be described as a supported developer API.

## 4. Format and observed fields

The response is RSS 2.0 XML, parseable with a standard RSS parser or Python's XML standard library.

Independent live-feed inspections in September and October 2026 reported these fields:

| Element | Observed meaning | Limitation |
|---|---|---|
| title | Headline, often followed by a publisher suffix | Suffix formatting may vary |
| link | Google News article/redirect URL | Not necessarily the publisher's canonical article URL |
| guid | Opaque item identifier, observed with isPermaLink=false | Stability across query variants is not guaranteed |
| pubDate | RFC 822-style publication timestamp | Not the event time or first-seen time |
| source | Publisher name, with a url attribute for publisher homepage | Homepage is not the exact article URL |
| description | Escaped HTML / related-coverage links in inspected samples | Not a reliable summary or full article text |

Channel metadata observed includes title, link, language, lastBuildDate, copyright and generator information.

Observed samples did not provide a reliable article body, author, guaranteed summary snippet, image/thumbnail or article ranking. Some samples' description was a set of related-story links rather than a synopsis.

## 5. Search and regional controls

The parameters commonly observed are:
- hl: language/locale, for example en-IN;
- gl: country edition, for example IN;
- ceid: country-language pair, for example IN:en;
- q: search query.

Third-party tests have observed quoted phrases, exclusions, OR, site restrictions and time operators such as when:1d or when:1h. RSS-specific operator behaviour is undocumented and may change.

A country edition does not guarantee that every result is published in or about that country. It is an edition context. A feed configured for India may still include international publishers and international events. Actual publisher mix, language and geographic relevance must be checked.

Example manual search topics:
- "port closure" OR "port disruption";
- railway strike OR rail freight disruption;
- airport closure OR flight disruption;
- factory shutdown OR supplier strike;
- lithium supply OR nickel mine disruption.

Broad terms can return general politics, market commentary, old background stories or unrelated uses of a keyword.

## 6. Result caps, pagination and request limits

### Observed result count

Independent 2026 live tests reported around 100 items in a Google News search RSS response. Some tests observed 99 or 100 depending on the query/run. This is observed behaviour, not an official documented limit.

There is no documented offset/page parameter or supported pagination method for retrieving older results from the same query. A busy query can fill the recent result window and push older stories out between polls.

### Request/rate limits

- Google publishes no Google News RSS requests-per-minute, requests-per-day, monthly quota or QPS limit.
- No published API pricing or paid RSS tier was found.
- Occasional successful third-party tests do not establish a permitted production polling frequency.
- Google's general Terms say automated access to content must not violate machine-readable instructions on Google webpages, such as robots.txt.
- The hosted research runtime could not retrieve news.google.com/robots.txt, so the RSS-specific machine-readable instructions were not verified.

Do not assume that no published quota means unlimited access. Do not build a frequent collector around an undocumented endpoint.

## 7. Update frequency and history

- The feed contains articles Google currently returns for the search/topic query.
- The q parameter has been observed to accept time operators such as when:1h and when:1d.
- Independent tests saw recent items, but no official update interval or indexing-latency guarantee exists.
- There is no documented historical archive, from/to date API contract, pagination or guaranteed retention window.
- lastBuildDate is channel/feed metadata, not the publication time of each article.
- pubDate is article publication time as reported by the feed, not when the underlying event occurred.

For any manual review, preserve the RSS fetch time in UTC, pubDate, exact query, region/language parameters, publisher, GUID and original Google link. Do not infer event time from pubDate alone.

## 8. Price and licence: critical finding

### Technical access price

The public RSS interface has been observed to return feeds without a key or subscription and without a usage fee. This does **not** establish that the feed can be used for automated collection, database storage, product use or redistribution.

### Feed-level copyright notice

An independent 2026 inspection of a live Google News RSS search feed reported that the channel-level copyright element restricts the feed to rendering Google News results in a personal, non-commercial feed reader and states that other use is prohibited.

This is a material restriction for SupplySentry2. Our intended workflow would automatically collect search results, persist metadata in PostgreSQL, deduplicate and analyse records, and potentially expose results or derived alerts through a project dashboard/demo. That is materially different from displaying a feed in a personal RSS reader.

On the evidence currently available, **do not assume this RSS feed is licensed for SupplySentry2's automated ingestion or public dashboard.**

This hosted runtime could not retrieve the live feed to inspect the copyright element directly. The one-request local test below is intended to confirm the current notice. Until then, treat the reported restriction as a high-risk blocker.

### Publisher article rights and Google's general terms

Google News indexes and links to publisher content. The feed does not grant ownership of the underlying publisher article text, images or other copyrighted material. Do not store or republish full article bodies or images merely because an RSS item exists.

Google's current Terms of Service (effective 2026-07-30) prohibit automated access to content from Google services where that access violates machine-readable instructions on Google webpages. They also prohibit using services/content to violate other parties' legal rights. The RSS-specific machine-readable instructions were not verified in this pass.

**Provisional licence decision:** unsuitable for SupplySentry2 automated source ingestion unless Google provides written permission or a product-specific licence for this exact use. A public, free URL is not enough.

## 9. Geographic and publisher coverage

- Country/language editions can be selected through hl, gl and ceid.
- Independent 2026 tests observed India English results and other regional edition behaviour.
- No official country-by-country coverage table exists for this feed.
- No guaranteed publisher list, language completeness, geographic recall or indexing latency is documented.
- Coverage depends on Google's news index, query and edition.

This is not a census of all news outlets, all local-language reporting, all official government notices or all real-world disruptions. A factory strike may first appear in a local-language publication or agency notice that an English query does not surface.

## 10. Data quality and operational limitations

Potential strengths:
- easy keyword feeds;
- no API key observed;
- machine-readable XML;
- publisher name/homepage and publication timestamp in observed records;
- useful for a person discovering stories across multiple publishers.

Limitations:
- undocumented, non-versioned interface;
- no guaranteed quota, result count, pagination, update interval or history;
- one-page result window around 100 in observed tests;
- Google redirect links rather than publisher canonical URLs;
- title may repeat publisher suffix;
- description is not a reliable article synopsis;
- syndicated reports and duplicates can inflate counts;
- no event verification or severity;
- no guaranteed country/language completeness;
- feed-level copyright notice reportedly restricts use to personal, non-commercial feed reading;
- publisher copyright remains separate.

## 11. Complementarity with SupplySentry2 and GDELT

Google News RSS could discover media reports about company/factory incidents, transport disruptions, border restrictions and supplier strikes.

However, it overlaps heavily with GDELT DOC and the project's earlier Google News RSS experiments:
- GDELT DOC also discovers recent articles by query.
- GDELT raw feeds add structured Events, Mentions and GKG records.
- Google News RSS is simpler XML, but has fewer usable fields and a reported feed-level usage restriction.

Google News RSS and GDELT are not independent corroborating sources merely because they return different article lists. Both draw from media coverage, and syndicated reports can appear in both.

More suitable alternatives to investigate include GDELT raw feeds/DOC under GDELT's own terms, direct publisher RSS feeds whose terms permit this use, official government/agency press-release feeds, or a licensed news API with explicit ingestion, storage and display rights.

## 12. Practical test status

**Completed:**
- reviewed recent third-party live-feed tests from September–October 2026;
- checked URL pattern and hl/gl/ceid parameters;
- reviewed observed RSS item/channel fields, result counts and redirect-link behaviour;
- reviewed the reported feed-level copyright notice from a live feed inspection;
- reviewed Google's current Terms of Service (effective 2026-07-30);
- distinguished Google News RSS from publisher feeds and Feedfetcher.

**Not completed:**
- direct Google News RSS URL retrieval failed in the hosted web tool;
- news.google.com/robots.txt was not accessible in the hosted web tool;
- no direct HTTP/XML response, current item count, current copyright node or redirect was captured in this pass;
- no local request was run;
- no rate-limit, polling frequency or uptime SLA is documented;
- no written Google permission was obtained.

### Suggested one-request PowerShell inspection for Stage C

Because of the reported feed-level restriction, this is an inspection only. Do not schedule recurring collection or build a database collector around the feed.

    $q = [uri]::EscapeDataString('"port closure"')
    $url = "https://news.google.com/rss/search?q=$q&hl=en-IN&gl=IN&ceid=IN:en"

    try {
        $response = Invoke-WebRequest -Uri $url -Method Get -TimeoutSec 30
        "HTTP: $($response.StatusCode)"
        "Content-Type: $($response.Headers['Content-Type'])"
        [xml]$xml = $response.Content

        "Channel title: $($xml.rss.channel.title)"
        "Channel copyright: $($xml.rss.channel.copyright)"
        "Feed language: $($xml.rss.channel.language)"
        "Item count: $($xml.rss.channel.item.Count)"

        $xml.rss.channel.item | Select-Object -First 3 title, link, guid, pubDate,
            @{Name="Publisher";Expression={$_.source.'#text'}},
            @{Name="PublisherHome";Expression={$_.source.url}} |
            Format-List
    } catch {
        "Google News RSS inspection failed: $($_.Exception.Message)"
    }

Share the output with account/session data removed. A successful HTTP 200 response does not imply permission for automated ingestion.

## 13. Provisional assessment

**Provisional fit: technically simple news discovery, but not suitable for SupplySentry2 automated ingestion under the feed-level personal/non-commercial restriction reported by current third-party inspection. Not approved for integration.**

Why it initially appears attractive:
- simple RSS 2.0 XML;
- no API key or subscription observed;
- keyword and regional/language searches;
- publisher name and publication date in observed responses;
- quick manual discovery across news outlets.

Why it should not be selected for the project:
- no official API specification or support contract;
- no documented rate limit, result guarantee, pagination or historical retention;
- observed result window around 100 items;
- article links are redirects and metadata is thin;
- feed-level copyright notice reportedly limits use to personal, non-commercial feed reading;
- Google general terms and publisher copyrights still apply;
- significant overlap with GDELT and previous news collection experiments.

**Stage B disposition:** NOT_APPROVED_FOR_AUTOMATED_PROJECT_INGESTION_PENDING_WRITTEN_PERMISSION. It may remain a manual personal research tool, but do not use it as a SupplySentry2 connector, persist its feed results in the project database, or expose them on the public dashboard unless Google expressly authorises the intended use.
