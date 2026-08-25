# Raw data

Raw data are immutable local inputs and are ignored by Git.

- `metadata/taxonomy/`: static company and industry-taxonomy snapshots.
- `prices/sina/`: one Parquet file per Sina-available stock, downloaded through
  AKShare with the prototype `qfq` convention.
- `prices/eastmoney_prototype/`: the isolated one-stock Eastmoney validation
  artifact; it is not part of the uniform research panel.
- `legacy_exports/`: preserved non-core source exports and provenance logs that
  require manual provider, license, and version verification before reuse.

Never silently edit or overwrite files in this layer. Derived universe,
validation, and panel artifacts belong in `data/intermediate/` or
`data/processed/`.
