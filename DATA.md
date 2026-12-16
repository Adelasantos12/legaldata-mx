# Data and figure dictionary

Files use UTF-8 and comma-delimited fields. Import identifiers as text to preserve leading zeros. A source article is identified by the ordered pair `source, article`. Distinct legal entities retain different identifiers even if one instrument succeeds another.

| Input | Fields and interpretation |
|---|---|
| `source_register.csv` | Catalogue ID, original Spanish title, original publication, dated catalogue description, official consolidation and reform-history URLs, and inclusion flag (1 or 0). |
| `versions.csv` | Original-language snapshot metadata for each catalogue ID. The fields give the cutoff, original publication, latest catalogue act, its type, latest visible cover reform, documented later effect if applicable, status, and SHA-256 of source PDF and deposited Markdown. Blank dates remain unknown or inapplicable. |
| `instruments.csv` | One row per selected instrument. ID, title, principal Spanish sector, number of ordinary articles. Includes instruments with no observed incoming or outgoing edge. |
| `sector_labels.csv` | Full Spanish classification and shortened English figure label for all twelve sectors. |
| `edges.csv` | Parent statute ID, article label, destination ID, number of accepted mentions, number of mentions with a recognised locator (`has_locator`), number matched by the official title, PDF page and global plain-text line of the first accepted mention. Locator and official-title columns are counts, not necessarily Boolean. |
| `enumerations.csv` | One additional incidence per row. Source law, article, fraction, target and its official name, article in the decree, path to the frozen Markdown, first and last Markdown lines in the passage (1-based and inclusive). |
| `verified_passages.csv` | Original Spanish legal wording, one row for each of the five provisions. Whitespace is normalised across the two lines in the General Communication Routes Act. |
| `decree.csv` | Each of the 68 substantive decree articles, title as enacted, matching catalogue ID and sector. Empty ID and sector at article 41 mark an unmatched former law. |
| `seeded_nominal.csv`, `seeded_audited.csv` | Fixed R draws. Seed, retained draw, number of four-cycles, accepted swaps and attempted swaps since the preceding stored state (or end of burn-in). |
| `archived_draws.csv` | Earlier Python draws for the nominal extraction. `semilla, replica, ciclos, aceptados, intentos` denote the corresponding seed, draw, count and swap fields. |
| `boveda/2026-12-15/*.md` | One paginated Spanish source per register entry with content hashes, title and documentary history in the front matter. The inventory includes all 322 records so that exclusions and title identities can be checked. |

| Result | How to read it |
|---|---|
| `*_metrics.csv` | Full-network counts and fractions. Shares range from zero to one. |
| `*_sectors.csv`, `*_sector_pairs.csv` | Origin totals, recipient totals and external counts by field, plus a complete directed 12 by 12 mixing table including zeros. Figure 1 uses the nominal origin totals. |
| `*_recipients.csv`, `*_delete_targets.csv` | Ranked destinations and effect of omitting 0, 1, 3, 5 or 10 recipients. Figure 2 uses the nominal deletion table and the original cross-sector count. |
| `*_leave_one_out.csv` | Fractions and within-sector excess after removing one instrument in both roles. |
| `*_repeated_pairs.csv`, `cycle_origins.csv` | Counts by unordered pair of targets. Total cycles split into pairs of articles from one law and from different laws. Only target pairs forming at least one cycle appear in the detailed table. |
| `*_draws.csv`, `*_chain_checks.csv`, `four_cycles.csv` | Retained draws, chain-level diagnostics and observed and simulated summaries. Figure 3 displays both scenarios. Percentiles use the ordinary R type-7 quantile. |
| `decree_crosswalk.csv` | Instrument coverage of the national procedural code before and after audit. The article counts refer to citing articles in each matched instrument. |
| `R-session.txt` | Tested analytical environment recorded by R. |

The operating system, R graphics backend and the time of rendering can change image bytes. The tables and seeded values are the appropriate numerical comparison across machines. The figures have the same data and visual scales in PDF and PNG.
