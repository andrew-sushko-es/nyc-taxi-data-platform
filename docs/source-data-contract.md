# Source Data Contract

## 1. Source

- **Provider:** NYC Taxi & Limousine Commission (TLC)
- **Dataset:** Yellow Taxi Trip Records
- **Period:** January 2025
- **Format:** Apache Parquet
- **Source page:** https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page
- **Source file:** https://d37ci6vzuryxchx.cloudfront.net/trip-data/yellow_tripdata_2025-01.parquet

This contract describes the first local pipeline iteration. The initial implementation is scoped to this monthly file; schema evolution across months/years must be handled explicitly rather than assumed away.

## 2. Selected Input Columns

The first analytical scope uses six columns:

| Column | Parquet logical type observed | Purpose |
|---|---|---|
| `tpep_pickup_datetime` | `timestamp[us]` | Trip start time and time-based aggregation |
| `tpep_dropoff_datetime` | `timestamp[us]` | Trip end time and trip duration |
| `trip_distance` | `double` | Distance analysis |
| `fare_amount` | `double` | Base fare analysis |
| `total_amount` | `double` | Total amount charged to the passenger |
| `payment_type` | `int64` | Payment method/category analysis |

The source file contains 20 columns. The six columns above are the initial projection, not a claim that other source fields are irrelevant for every future use case.

## 3. Initial Validation Rules

The following rules define the first pipeline's intended handling. Rules based on business semantics remain subject to confirmation against the TLC data dictionary and further data investigation.

| Column / rule | Initial expectation | Handling |
|---|---|---|
| `tpep_pickup_datetime` | Required; timestamp | Reject a record if NULL |
| `tpep_dropoff_datetime` | Required; timestamp | Reject a record if NULL |
| Trip time order | Pickup must be less than or equal to dropoff | Reject a record when pickup is later than dropoff |
| `trip_distance` | Required; numeric; non-negative | Reject NULL or negative values; accept zero but flag it for quality monitoring |
| `fare_amount` | Required; numeric | Reject NULL; flag negative values for investigation rather than assuming they are invalid |
| `total_amount` | Required; numeric | Reject NULL; flag negative values for investigation rather than assuming they are discounts or valid adjustments |
| `payment_type` | Required; integer code documented by TLC | Reject NULL or codes outside the documented set; retain the original code |

The documented Yellow Taxi payment type codes are 0–6. Codes such as 5 (Unknown) and 6 (Voided trip) are valid source codes and should not be silently rewritten or dropped solely because they are unusual.

### Cross-field checks

Negative fare/total values are flagged independently of `payment_type` in the initial version. The first 10,000-row sample showed negative amounts under payment types 2, 3, and 4, but this observation does not establish which combinations are valid business outcomes. Do not encode a payment-type-specific allowance until supported by authoritative documentation or an agreed business rule.

## 4. Handling Semantics

- **Accept:** record passes the blocking validation rules and can proceed to staging.
- **Flag:** record is retained, but a quality issue is recorded for monitoring/investigation.
- **Reject:** record is excluded from the curated staging load because it violates a blocking rule.

Rejecting a record must not mean deleting its source data. The raw source file remains unchanged. The pipeline should preserve enough record-level context and a rejection reason to support investigation and replay. The exact rejected-record storage mechanism will be designed during ingestion implementation.

## 5. Initial Source Profiling Notes

The following observations were collected from the first 10,000 rows only. They are sample findings, not assertions about the full January dataset.

- The Parquet file metadata reports 3,475,226 rows, 20 columns, and 4 row groups.
- No NULLs were observed in the sampled `passenger_count`, `trip_distance`, `fare_amount`, or `total_amount` columns.
- The sample contained 79 rows with `passenger_count = 0` and 133 rows with `trip_distance = 0`.
- The sample contained 230 rows with negative `fare_amount` and 236 rows with negative `total_amount`.
- There were 236 rows where either amount was negative: 150 with `payment_type = 4`, 58 with `payment_type = 2`, and 28 with `payment_type = 3`.
- All 230 sampled rows with negative `fare_amount` also had negative `total_amount`; six additional rows had negative `total_amount` only.

These observations justify flagging and investigating unusual values. They do not justify automatic correction or deletion.

## 6. Schema Evolution and Scope

The pipeline must validate the actual file schema before processing. A missing required column, incompatible type, or unexpected schema change must fail clearly rather than being silently ignored.

The TLC dataset may evolve over time. For example, the January 2025 Yellow Taxi schema includes `cbd_congestion_fee`. This first input contract intentionally selects only six columns, but future source periods should be checked against their own documented and observed schemas.

## 7. Out of Scope for This Iteration

- Loading the full monthly file into memory.
- Cleaning or modifying source records.
- Inferring business meaning for negative amounts without evidence.
- Adding orchestration, cloud storage, dbt, Spark, or a warehouse.
- Designing a generalized multi-year schema compatibility framework.
