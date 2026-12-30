# Phase 1 data audit · 29 December 2026

All dates and times UTC. See the [registry](../../docs/methodology/source_registry.md) for links, terms and access constraints and the [dictionary](../../docs/methodology/data_dictionary.md) for units and null rules. This is a snapshot of the first successful run. Subsequent refreshes may change latest pointers.

## Current GP · PASS

Expected and received one CelesTrak CSV row per verified candidate. Each returned HTTP 200 with all 17 source columns populated. Eight distinct IDs and designators, no extra rows, name and ID pairs matched. No latitude or longitude is measured by this feed. Epoch heights below are Skyfield estimates, rounded to 0.1 km. Both time columns are on 2026-12-29.

| Reference | NORAD | Designator | Epoch | Retrieved | Height km |
|---|---|---|---|---|---|
| Sentinel-1C | 62261 | 2024-235A | 06:53:06.725760 | 15:31:08.823717 | 698.7 |
| Sentinel-1D | 66315 | 2025-251A | 06:03:57.294144 | 15:31:09.716902 | 698.7 |
| Sentinel-2B | 42063 | 2017-013A | 07:29:53.996064 | 15:31:10.617893 | 791.9 |
| Sentinel-2C | 60989 | 2024-157A | 03:18:08.572608 | 15:31:11.558759 | 792.1 |
| Landsat 8 | 39084 | 2013-008A | 06:04:07.084128 | 15:31:12.482922 | 705.6 |
| Landsat 9 | 49260 | 2021-088A | 03:35:50.043264 | 15:31:13.498996 | 705.7 |
| NOAA-20 | 43013 | 2017-073A | 05:54:19.431936 | 15:31:14.424901 | 829.4 |
| NOAA-21 | 54234 | 2022-150A | 04:56:12.218208 | 15:31:15.418840 | 828.4 |

Status is evidence-limited. Sentinel-1C/D have a June constellation notice, Sentinel-2B/C have dated plans, Landsat and NOAA have agency listings. No health, instrument readiness or actual imaging inferred. The eight-row reference catalog joins seven distinct sensor IDs. Sentinel-2A excluded from current GP selection because historical acquisitions alone cannot establish present status. Historical GP request pending, zero historical sets.

## Geographic and product context

- **Natural Earth PASS.** One public-domain 5.1.1 ZIP with seven members including SHP, SHX, DBF, PRJ, CPG, version and readme. WGS84 verified. First validation stopped on Russia at 180.00000000000006 degrees. Reviewed and acquired the archive for diagnosis. Round to 1e-9 degrees and revalidate. All 177 features within [-180,-90,180,90], 148 polygons and 29 multipart, zero excluded. Five absent ISO codes (-99) retained as null. No duplicate nonnull ISO codes. Use unique row IDs. The ZIP count below is members. GeoJSON count is countries.
- **CDSE PASS.** Initial discovery page lacked the target. Four 100-record discovery pages exposed sentinel-2-l2a. Queried [-122.6,37.5,-122.1,38.0] from 2025-01-07 through 2025-01-12 for up to three items. Received three distinct IDs with intersecting valid footprints and no missing acquisition or publication timestamps. All are historical Sentinel-2A. On January 8 acquisition 18:57:51.024, publication 23:26:15.312223. On January 11 two different tiles acquired at 19:07:41.024, published at 23:15:27.498514 and 23:18:15.536611. No imagery. Discovery records counted per page, not audited as a complete catalog.
- **NASA FIRMS PASS.** Two scoped area requests for [-119,33,-117,35] on 2025-01-08 UTC. The NOAA-20 CSV failed validation and was discarded. Its exact failing field is unknown. NOAA-21 returned HTTP 200 with 1,485 VIIRS_NOAA21_SP detections. Revalidated the original private response offline after correcting the HHMM parser (901 means 09:01 UTC). Retrieval time uses the same-request validation failure timestamp as an approximation. Both initial failure records were archived after review.
- No duplicate longitude/latitude/time triples or missing required fields. Observed longitude -118.72215 to -117.33401, latitude 33.61357 to 34.60881. UTC times 09:01 (740), 10:41 (494), 20:20 (182), 22:01 (69). Confidence low 17, nominal 1,219, high 249. All FRP values present, 0 to 767.38 MW. Publication and ingestion unknown. Retrospective detections are independent of the 2026 GP display. Credit NASA FIRMS / LANCE, NOAA-21 VIIRS. Redistribution unresolved.
- **Offline PASS.** Three invented GP rows at 2026-01-01T00:00Z generate 363 position triples over two hours. Synthetic artifacts have null retrieval and HTTP status. No real GP, STAC or FIRMS data in static assets.

## File inventory

Raw metadata and GP are local with unresolved redistribution. Natural Earth and authored fixtures are permitted. Raw paths and sanitized requests are in data/manifests/local/{key}.json, historical manifests in matching subdirectories. The two earlier validation stops for superseded keys countries and collections remain local for diagnosis. Public artifact manifests are directly under data/manifests. A dash denotes no retrieval.

| Key | Records | Bytes | Retrieval UTC | SHA-256 |
|---|---:|---:|---|---|
| admin0-zip | 7 | 214976 | 2026-12-29T15:32:06.056041Z | 0f243aeac8ac6cf26f0417285b0bd33ac47f1b5bdb719fd3e0df37d03ea37110 |
| cdse-list-100 | 100 | 667229 | 2026-12-29T15:32:54.050543Z | 7685b1e8822cfae1f55addc47c984f4c8480eda05f4f883282729aaf71c26231 |
| cdse-list-200 | 100 | 923031 | 2026-12-29T15:32:54.492041Z | b22541645ed9aa6663f3b3b53c4abb2c3275eb08d82e510728e9bcce2a6fecab |
| cdse-list-300 | 100 | 926938 | 2026-12-29T15:32:55.010188Z | 59829c49aa33e60c4001c946ff4e67faecedcd33a8d153cc2846436539432573 |
| cdse-list | 100 | 944143 | 2026-12-29T15:32:04.835841Z | 342689c2b29d92b289c6de65886ad183d9903562b1c341864100b79979d96648 |
| gp-l8 | 1 | 373 | 2026-12-29T15:31:12.482922Z | b20cd12dcadbdbf31f99530b16310951b8722b51685f7b958d922064422e63a5 |
| gp-l9 | 1 | 374 | 2026-12-29T15:31:13.498996Z | 8bd27f5389b66d985c7f79150e7b78dbe56c2a5c6f111070ce83dbfd83e285a3 |
| gp-n20 | 1 | 380 | 2026-12-29T15:31:14.424901Z | 332cd89fb647b93d991eb9e5de30bd3ad95dc2a1d8b5935908d1b5943c1f1315 |
| gp-n21 | 1 | 380 | 2026-12-29T15:31:15.418840Z | 92867513bc4eeca24bd2b33ef04198603ac6e825262b3be1ddf412ae36b3b6ea |
| gp-s1c | 1 | 373 | 2026-12-29T15:31:08.823717Z | 07f7efcc46a868a5456dc07756cee0ffe802c1b4753ba9af5fba7124904cf56f |
| gp-s1d | 1 | 371 | 2026-12-29T15:31:09.716902Z | 7400cac89b4f6b573619213430c46a80b9b9342f5e41ede8966160ce0d1c379f |
| gp-s2b | 1 | 374 | 2026-12-29T15:31:10.617893Z | 8a7f657ada1287b725abdc058d1a660bb05643c11f4cbb50373e55c4f152948b |
| gp-s2c | 1 | 374 | 2026-12-29T15:31:11.558759Z | 36707529a3c6ddfcef00d60852df7d25f7a83d62b2e9d192fc178edbfbb37930 |
| stac-sentinel-2-l2a | 3 | 195732 | 2026-12-29T15:32:55.265353Z | 3cf0072e95365469236c51895975739e97b2a8ccff8d48809265341504e8289e |
| countries | 177 | 308243 | 2026-12-29T15:32:06.056041Z | 481156c86a9c4ac3db10093c9bcd7c005ef03a02de5f5461a45df768c845f4ae |
| environmental_events | 1 | 296 | - | dd7648ca3e841a949c83c7a6b5c7677dee256ac4361385dc0cd4c02336c99b98 |
| synthetic | 3 | 32019 | - | 789d9d69826a436ca3aeb5a7533220672492c927793fde6d7e6d56be9f91cae0 |
| synthetic_firms | 1 | 117 | - | e2e2b8630711f2ce7fd509a8753645baebe4590323e49afe2946dd6c034e4ad6 |
| synthetic_gp | 3 | 487 | - | 295f367e38cb4e9ab6bc16da64379eb35942bbab5408ee76adaece0bbb2a9c1f |
| firms-n21-2025-01-08 (private) | 1485 | 121402 | 2026-12-29T15:46:38.634541+00:00 | abaeeb0d02e11d890a82d15a5e725a0c54908996acd579ff1fb0a08c45871a1f |
| environmental_events (private) | 1485 | 440008 | 2026-12-29T15:46:38.634541+00:00 | 55b4e97bdff6a30a14561528b124f673f6901a80e972bdeda2bbe6a29e5c01a2 |
