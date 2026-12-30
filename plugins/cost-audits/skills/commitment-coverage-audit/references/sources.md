# Sources for commitment-coverage-audit

The columns the procedure reads, per source, held to each source's published schema, and how each
provider marks covered usage, unused commitment and purchases.

## FOCUS

### focus-1.0

| Column | Concept | Note |
|---|---|---|
| `CommitmentDiscountId` | commitment | |
| `CommitmentDiscountName` | its name | |
| `CommitmentDiscountType` | its kind | the provider's label, such as `Reservation` or `Savings Plan` |
| `CommitmentDiscountCategory` | spend or usage based | |
| `CommitmentDiscountStatus` | used or unused | `Used` on covered usage, `Unused` on the commitment's unused part |
| `ChargeCategory` | charge category | `Purchase` for the commitment's purchase or recurring fee |
| `ChargeFrequency` | upfront or recurring | `One-Time` for an upfront purchase |
| `EffectiveCost` | effective cost | the commitment's cost amortized onto covered and unused rows |
| `ListCost` | on-demand equivalent | missing or zero on covered rows in some exports |
| `ContractedCost` | contracted cost | |
| `BilledCost` | billed cost | |
| `BillingCurrency` | currency | |
| `BillingPeriodStart` | billing period | |
| `ChargePeriodStart` | day | |
| `ServiceName` | service | eligible usage is that of the services the commitments cover |
| `PricingQuantity` | quantity | |

Unused cost is `EffectiveCost` on rows with `CommitmentDiscountStatus` `Unused`. FOCUS carries no
commitment end date.

### focus-1.1

FOCUS 1.1 and 1.2 add the commitment's own quantity:

| Column | Concept | Note |
|---|---|---|
| `CommitmentDiscountQuantity` | committed quantity used or unused | |
| `CommitmentDiscountUnit` | its unit | `Hours` or the spend currency |

## AWS

### aws-cur-2.0

| Column | Concept | Note |
|---|---|---|
| `line_item_line_item_type` | row kind | `SavingsPlanCoveredUsage` and `DiscountedUsage` are covered usage; `SavingsPlanRecurringFee`, `SavingsPlanUpfrontFee` and `RIFee` are fees; `SavingsPlanNegation` offsets covered usage |
| `savings_plan_savings_plan_a_r_n` | savings plan | |
| `savings_plan_savings_plan_effective_cost` | effective cost of covered usage | |
| `savings_plan_total_commitment_to_date` | commitment for the hour | on `SavingsPlanRecurringFee` rows |
| `savings_plan_used_commitment` | commitment used | on `SavingsPlanRecurringFee` rows |
| `savings_plan_end_time` | savings plan end | |
| `reservation_reservation_a_r_n` | reservation | |
| `reservation_effective_cost` | effective cost of covered usage | |
| `reservation_unused_amortized_upfront_fee_for_billing_period` | unused upfront fee | on `RIFee` rows |
| `reservation_unused_recurring_fee` | unused recurring fee | on `RIFee` rows |
| `reservation_unused_quantity` | unused reserved hours | |
| `reservation_end_time` | reservation end | |
| `pricing_public_on_demand_cost` | on-demand equivalent | |
| `line_item_unblended_cost` | billed cost | |
| `line_item_currency_code` | currency | |
| `line_item_product_code` | service | |
| `bill_billing_period_start_date` | billing period | |

Savings plan utilisation is `savings_plan_used_commitment` over `savings_plan_total_commitment_to_date`,
summed over the period's `SavingsPlanRecurringFee` rows; its unused cost is their difference.
A reservation's unused cost is the two unused fee columns on its `RIFee` rows.

## Google Cloud

### gcp-billing-export-standard

| Column | Concept | Note |
|---|---|---|
| `credits.type` | committed use discount credit | `COMMITTED_USAGE_DISCOUNT` (resource based), `COMMITTED_USAGE_DISCOUNT_DOLLAR_BASE` (spend based, legacy) or `FEE_UTILIZATION_OFFSET` (spend based, current) |
| `credits.amount` | the credit | negative; the discount on covered usage, or on a fee row the used part of the fee |
| `consumption_model.description` | the price a row was billed at | `Default`, or the commitment's own on usage a current spend-based commitment covers |
| `credits.name` | the credit's name | |
| `sku.description` | SKU | a resource-based commitment's fee rows start with `Commitment` |
| `cost` | cost before credits | |
| `cost_at_list` | on-demand equivalent | |
| `currency` | currency | |
| `service.description` | service | |
| `invoice.month` | billing period | |
| `usage_start_time` | day | |

### gcp-billing-export-detailed

The detailed export holds every standard column, and the commitment itself:

| Column | Concept | Note |
|---|---|---|
| `subscription.instance_id` | commitment | on a commitment's fee rows |
| `consumption_model.applied_subscription_instance_id` | the commitment that covered the row | set on usage a current spend-based commitment covers, empty on every other row |

Google bills spend-based commitments in two ways, which
https://docs.cloud.google.com/docs/cuds-multiprice describes:

- **Current**: Compute flexible commitments, AlloyDB, Backup and DR for Oracle, BigQuery, Bigtable,
  Cloud SQL, Dataflow, Firestore, Managed Service for Apache Kafka, Memorystore, Spanner, Cloud Run and
  GKE Autopilot. Covered usage is billed at the commitment's price and carries no credit. The fee row
  carries a `FEE_UTILIZATION_OFFSET` credit for the part that was used, so the unused cost is the fee
  plus its offset and utilisation is the offset over the fee, both measured. Covered usage is the rows
  with a `consumption_model.applied_subscription_instance_id`. The query under **Querying in place**
  gives each commitment's figures from the detailed export. The standard export names no commitment:
  sum the rows of each `sku.description` that carries the offset, and say that a commitment no usage
  touched carries none and is missing from that figure.
- **Legacy**: VMware Engine, Backup and DR for VMware Engine, NetApp Volumes and Backup for GKE, any
  bill from before the billing account's migration, and every resource-based commitment. Covered usage
  carries a `COMMITTED_USAGE_DISCOUNT_DOLLAR_BASE` or `COMMITTED_USAGE_DISCOUNT` credit. Give
  utilisation per commitment type, the credits applied over the commitment fees, marked estimated (it
  assumes each credit equals the on-demand price of the usage it covered).

Which model a bill is on shows in its credits, not in its date: list the distinct `credits.type` first.
`gcloud compute commitments list` gives each resource-based commitment and its end.

## Azure

### azure-cost-details-amortized

Microsoft Customer Agreement files start each column with a lower-case letter.

| Column | Concept | Note |
|---|---|---|
| `PricingModel` | how usage was priced | `Reservation` or `SavingsPlan` on covered usage |
| `ChargeType` | row kind | `UnusedReservation` and `UnusedSavingsPlan` are the unused part; `Purchase` the purchase |
| `benefitId` | commitment | reservation or savings plan |
| `benefitName` | its name | |
| `ReservationId` | reservation | older exports |
| `ReservationName` | its name | |
| `CostInBillingCurrency` | effective cost | in the amortized export |
| `PayGPrice` | on-demand unit price | on-demand equivalent is it times `Quantity` |
| `Quantity` | quantity | |
| `Term` | commitment term | |
| `BillingCurrencyCode` | currency | |
| `Date` | day | |
| `MeterCategory` | service | |

Unused cost is `CostInBillingCurrency` on `UnusedReservation` and `UnusedSavingsPlan` rows, and
utilisation is one minus it over the commitment's amortized cost for the period. End dates come from
`az reservations reservation-order list`.

## Reading a file

Coverage and utilisation in a FOCUS file with DuckDB:

```sql
WITH usage AS (
  SELECT *, CAST(BillingPeriodStart AS DATE) AS period
  FROM read_csv('export.csv', nullstr = ['NULL', ''],
                types = {'BillingPeriodStart': 'TIMESTAMP', 'EffectiveCost': 'DECIMAL(38, 18)', 'ListCost': 'DECIMAL(38, 18)'})
  WHERE ChargeCategory = 'Usage'
), marked AS (
  SELECT *, CommitmentDiscountStatus IS DISTINCT FROM 'Unused'
    AND bool_or(CommitmentDiscountId IS NOT NULL) OVER (PARTITION BY period, ServiceName) AS eligible
  FROM usage
)
SELECT
  period,
  BillingCurrency,
  SUM(EffectiveCost) FILTER (WHERE CommitmentDiscountStatus = 'Used') AS covered_effective,
  SUM(EffectiveCost) FILTER (WHERE eligible) AS eligible_effective,
  count(*) FILTER (WHERE CommitmentDiscountStatus = 'Used' AND coalesce(ListCost, 0) = 0) AS covered_rows_without_list_cost,
  count(*) FILTER (WHERE CommitmentDiscountStatus = 'Unused') AS unused_rows,
  SUM(EffectiveCost) FILTER (WHERE CommitmentDiscountStatus = 'Unused') AS unused_cost
FROM marked
GROUP BY period, BillingCurrency
ORDER BY period, BillingCurrency;
```

A file can hold several months. Each line is one billing period, with the services its own commitments
are for: report the one the user asked about, or each by itself, and never add them up.

An `Unused` row is commitment nobody used, not usage: it is never in the eligible total, and it counts
in the unused cost whether or not its service has any covered usage.

Without DuckDB, through Python 3's standard library, beside the file:

```bash
python3 - <<'PY'
import csv, decimal
D = decimal.Decimal
EMPTY = ("", "NULL")
rows = [r for r in csv.DictReader(open("export.csv", newline="", encoding="utf-8-sig")) if r["ChargeCategory"] == "Usage"]
def period(row):
    return row["BillingPeriodStart"][:10]
services = {(period(r), r["ServiceName"]) for r in rows if r["CommitmentDiscountId"] not in EMPTY}
def effective(found):
    return sum(D(r["EffectiveCost"]) for r in found if r["EffectiveCost"] not in EMPTY)
for group in sorted({(period(r), r["BillingCurrency"]) for r in rows}):
    own = [r for r in rows if (period(r), r["BillingCurrency"]) == group]
    covered = effective(r for r in own if r["CommitmentDiscountStatus"] == "Used")
    total = effective(r for r in own if r["CommitmentDiscountStatus"] != "Unused" and (period(r), r["ServiceName"]) in services)
    unused = [r for r in own if r["CommitmentDiscountStatus"] == "Unused"]
    coverage = covered / total if total else "unavailable"
    print(*group, "covered", covered, "eligible", total, "coverage by effective cost", coverage,
          "unused rows", len(unused), "unused cost", effective(unused), sep=",")
PY
```

## Querying in place

On Athena and BigQuery, read the period only, as `bill-change-audit`'s sources describe, and dry-run
on BigQuery first with `bq query --dry_run --nouse_legacy_sql`.

Utilisation and unused cost of each current spend-based commitment, from Google Cloud's detailed
export. A row that carries the offset is a fee of this model whatever its SKU is called. Any other fee
row names its commitment and was covered by none. Resource-based and legacy fees, and usage under a
legacy credit, are left out, because no offset nets them:

```sql
WITH fees AS (
  SELECT subscription.instance_id AS commitment, currency, cost,
    (SELECT COALESCE(SUM(c.amount), 0) FROM UNNEST(credits) AS c WHERE c.type = 'FEE_UTILIZATION_OFFSET') AS used_part
  FROM `project.dataset.gcp_billing_export_resource_v1_XXXXXX`
  WHERE DATE(_PARTITIONTIME) >= '2026-01-01' AND invoice.month = '202601'
    AND subscription.instance_id IS NOT NULL
    AND (EXISTS (SELECT 1 FROM UNNEST(credits) AS c WHERE c.type = 'FEE_UTILIZATION_OFFSET')
      OR (consumption_model.applied_subscription_instance_id IS NULL
        AND sku.description NOT LIKE 'Commitment%'
        AND NOT EXISTS (SELECT 1 FROM UNNEST(credits) AS c WHERE c.type LIKE 'COMMITTED_USAGE_DISCOUNT%')))
)
SELECT commitment, currency, SUM(cost) AS fees, SUM(cost) + SUM(used_part) AS unused_cost,
  -SUM(used_part) / NULLIF(SUM(cost), 0) AS utilisation
FROM fees
GROUP BY commitment, currency
ORDER BY unused_cost DESC;
```
