# Stage B2 candidate 07 — World Bank Container Port Performance Index (CPPI)

**B1 inventory row:** 11  
**B1 disposition:** KEEP (BENCHMARK)  
**Research date:** 2026-12-24  
**Assessment state:** DOCUMENTATION_VERIFIED for benchmark purpose; exact downloadable series and data-use terms need review.

## 1. What this is

The Container Port Performance Index is an annual port-level benchmark of container-port efficiency based on the time container ships spend in port. It is not a live congestion alert or a real-time port status feed.

## 2. Evidence reviewed

- The World Bank's [CPPI 2025 page](https://www.worldbank.org/en/topic/transport/publication/cppi) describes the index as a data-driven global measure based on vessel time in port and provides a downloadable dataset.
- The [methodology note dated 10 June 2026](https://thedocs.worldbank.org/en/doc/aac122f6df85534428d66a7b9af4b7f6-0400012026/original/CPPI-Methodology-Note.pdf) says the index is measured at port level, not terminal level. It combines operational timestamps supplied by shipping lines through S&P Global Market Intelligence's Port Performance Program with AIS-derived vessel movement records. The note describes participating carriers as representing roughly 75–80% of global container fleet capacity; this is a methodology coverage statement, not a guarantee that every individual port has equal sample coverage.
- The World Bank cautions that external conditions such as trade disruptions, route changes and weather can influence port scores.

## 3. Project fit and coverage

**Primary role:** historical port-performance benchmark.  
**Mode:** maritime.  
**Geography:** global port comparison, subject to eligible port coverage in each edition.  
**Time behaviour:** annual edition/time series, not an operational stream.

CPPI may support the evaluation section of the project by giving a historical baseline for selected container ports. It cannot be used as evidence that a current disruption is happening at Chennai or Kamarajar, and it may not distinguish the two ports/terminals at the granularity required.

## 4. Access, cost and rights

The World Bank offers a dataset download on the public CPPI page. The exact download format, underlying source restrictions, storage, republication and derivative-use obligations still need to be read from the dataset metadata and applicable terms. Do not assume that a public ranking page confers unrestricted rights to republish the underlying data.

## 5. Limitations and risks

- Annual/periodic timing makes it unsuitable for current event monitoring.
- Port-level aggregation can hide terminal-level differences.
- Time in port is influenced by vessel mix, network conditions and external events, not only port productivity.
- The index is a diagnostic benchmark, not causal evidence of a specific disruption.
- Port coverage and comparability should be checked before interpreting rank changes.

## 6. B2 disposition

**Retain as a secondary evaluation benchmark**, not a Stage C live-feed candidate. It should be used only if the project includes a clearly defined historical port-performance evaluation. Otherwise, avoid adding it to the operational pipeline.

## 7. Unresolved questions

1. Does the downloadable series include the selected Indian ports and the relevant edition/year?
2. What is the exact time coverage and comparability of the released series?
3. What data-use terms apply to storing and displaying selected benchmark values?
4. What evaluation question would CPPI answer that PortWatch/UNCTAD data cannot?

## Sources

- [World Bank CPPI 2025](https://www.worldbank.org/en/topic/transport/publication/cppi)
- [CPPI methodology note, 10 June 2026](https://thedocs.worldbank.org/en/doc/aac122f6df85534428d66a7b9af4b7f6-0400012026/original/CPPI-Methodology-Note.pdf)
- [B1 consolidated matrix, row 11](../../source-screening-stage-b1.md)
