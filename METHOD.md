# Measurement and identification

## Network construction

The 322-entry catalogue supplies the title vocabulary even when the analytical graph excludes a historical or future instrument. Source and destination eligibility use the same 315-instrument cohort. The Federal Code of Civil Procedure (005) is retained during a gradual transition. Date of publication, date of most recent act and an expressly stated later effective date are recorded separately. Catalogue metadata may not resolve the date applicable to every provision or jurisdiction.

The source is the ordinary article within a particular federal instrument. The destination is a different included federal instrument. The extraction uses normalised title tokens and selects the longest applicable match. Former legal names are read from the catalogue. Three documented short labels cover the federal Constitution (two forms) and the Amparo Act. Shared titles, subnational qualifiers and references to a regulation of the named law are filtered. References to the source instrument do not enter this graph. An incidence counts once per source article and external target, regardless of repeated mentions, the target locator or its substantive legal function. Different articles in one instrument are different sources. All source articles, including those with no external reference, count towards the corpus denominator.

For each of 12 sectors, let outgoing and incoming shares be calculated from all incidences. The marginal within-sector fraction is the sum of their sector-by-sector products. This descriptive comparator allows unrestricted pairing of sector labels and does not enforce article-level structural zeros. The separate four-cycle comparison enforces the structural zero for each article's parent instrument. Instrument-pair statistics aggregate by both law identities before counting. There are 132 logically possible directed off-diagonal sector cells. Sector assignment is single-label, historical and based on the instrument's principal policy area.

Destinations are ranked by all incoming article incidences with stable catalogue ID as the tie-breaker. Target deletion retains articles from the removed destinations when they refer elsewhere. Leave-one-instrument-out deletion removes the instrument in both roles, then recomputes the sector margins. Neither exercise is a counterfactual repeal. Every result table identifies its scenario by filename.

## Recurrence

A four-cycle uses two distinct articles and two distinct instruments, with all four incidences present. Count each unordered target pair in each article. A pair with k supporting articles makes k(k−1)/2 four-cycles. Calculating the same sum separately inside each source law gives the within-source contribution. Subtracting it gives the number that connects different source instruments. Common pairs do not establish textual copying or cooperation.

The conditional matrix contains only articles naming at least two destinations and the targets they reach. The nominal matrix is 835 by 207 with 2,270 incidences. The audited matrix is 837 by 207 with 2,286 incidences. A proposal draws two different labelled edges uniformly and exchanges their targets. The state is retained when a proposal conflicts with the fixed source and target degrees, a duplicate incidence, or the prohibition on citing the parent instrument. Unproductive proposals count towards time. The procedure uses four separately seeded chains, burn-in of 50 attempted swaps per edge, and 250 stored states per chain at intervals of five attempted swaps per edge. Seeds are 20261215 to 20261218. R uses Mersenne-Twister, Inversion and Rejection; chain files record acceptance and lag-one autocorrelation. All chains start at the observed configuration. Sector mixing, legal family and amendment cohort are free to change. Draws from a chain need not be independent and the sampler provides no proof of complete mixing. Simulated ranges are descriptive.

The publication figures use the R draws. The earlier Python nominal run is archived in `data/archived_draws.csv` for independent comparison. Its mean was 2,925.84 and its maximum 3,611. The R run gives 2,920.29 and 3,573. Different random streams are expected across languages. The nominal observed count of 5,384 is deterministic. The 14 additions raise the observed count to 5,881.

## Legislative audit

The 14 November 2025 harmonisation decree names one instrument per substantive article. Article 41 concerns a former telecommunications law. Its fourth transitional article expressly limits operation in relation to abrogation. Substituting the successor would change identity. Sixty-seven instruments match across eleven sectors. For five, a single plural word introduces multiple abbreviated titles. The verified passages contain 14 previously omitted incidences and include the two-line passage in the General Communication Routes Act. All 14 destinations cross the assigned sector boundary. An appearance elsewhere in the same law counts for the instrument-level decree check. It does not identify the provision changed in the decree.

The first transitional article concerns the decree's formal entry into force. The second addresses application in federal and local orders and the default date of 1 April 2027. The third preserves treatment of pending proceedings unless the parties jointly opt into the new rules. These texts make timing observable in law. They do not measure service delivery. The separate example of the labour annex is documentary and contributes no edges or treatment outcomes to the measurement.

## Primary sources

- Cámara de Diputados, federal laws catalogue. https://www.diputados.gob.mx/LeyesBiblio/index.htm
- Civil and family procedure, constitutional reform of 15 September 2017. https://sidof.segob.gob.mx/notas/docFuente/5497456
- National Code of Civil and Family Procedure, decree of 7 June 2023. https://sidof.segob.gob.mx/notas/docFuente/5691385
- Mexico City declaration, 2 August 2024. https://sidof.segob.gob.mx/notas/docFuente/5737237
- Federal harmonisation, 14 November 2025. https://sidof.segob.gob.mx/notas/docFuente/5773097
- SCJN, Segunda Sala, supletoriedad, registro 2003161. https://sjf2.scjn.gob.mx/detalle/tesis/2003161
- USMCA, Chapter 23 and Annex 23-A. https://ustr.gov/sites/default/files/files/agreements/FTA/USMCA/Text/23%20Labor.pdf
- Federal labour justice reform of 1 May 2019 and subsequent Senate declaration for the third stage. https://sidof.segob.gob.mx/notas/docFuente/5559130 and https://sidof.segob.gob.mx/notas/docFuente/5664809
