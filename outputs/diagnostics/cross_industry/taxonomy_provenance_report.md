# Cross-Industry Taxonomy Provenance Report

## Provisional policy

- Authoritative extension snapshot: `company(2).parquet`.
- `taxonomy_point_in_time = False`.
- `taxonomy_effective_date = unknown`.
- `taxonomy_provider = unknown`.
- Membership is not altered or supplemented from another taxonomy.

## Snapshot comparison

| Check | company(2) primary | company(1)(1) legacy |
|---|---:|---:|
| Rows / unique tickers | 2,483 | 1,172 |
| SHA-256 | `0a2858604f0020c54859ddb6b124484fdba460f56bc2bcc8aa465f278cfe0d0c` | `76d0573911488856ede184c47976685ee29ed06be6143c49fdc4830b7438eb9e` |

- Schemas identical: True.
- Common tickers: 689.
- Exact common rows across name/province/C1/C2/C3: 689.
- Common taxonomy mismatches: 0.
- Primary-only tickers: 1,794.
- Legacy-only tickers: 483.

The files contain no provider, version, effective date, or extraction date. Their
relationship cannot be established objectively. `company(1)(1).parquet` remains
unresolved legacy metadata and is not merged into the extension universe.
