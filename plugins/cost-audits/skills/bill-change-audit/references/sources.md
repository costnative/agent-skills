# Sources for bill-change-audit

The column for each concept the procedure uses, per source. Every column below is held to the
source's published schema. Read the header of the user's file or table first: an export that leaves
a column out (a resource id without resource-level detail, for example) makes that step
unavailable, which the report says.

## FOCUS

### focus-1.0

The same columns exist in FOCUS 1.1 and 1.2.

| Column | Concept | Note |
|---|---|---|
| `BilledCost` | billed cost | what the invoice shows |
| `EffectiveCost` | effective cost | commitments amortized onto the usage they cover |
| `ListCost` | list cost | at the public price |
| `ContractedCost` | contracted cost | at the negotiated price |
| `BillingCurrency` | currency | |
| `ChargePeriodStart` | day | the start of the charge period; group by its date |
| `BillingPeriodStart` | billing period | filter on it first |
| `ChargeCategory` | charge category | `Usage`, `Purchase`, `Tax`, `Credit`, `Adjustment` |
| `ChargeClass` | correction | `Correction` marks a fix to an earlier period |
| `ServiceName` | service | |
| `ProviderName` | provider | a file can hold several |
| `SubAccountId` | account, project or subscription | `SubAccountName` beside it |
| `SubAccountName` | its name | |
| `ResourceId` | resource | |
| `SkuId` | SKU | |
| `SkuPriceId` | SKU price | |
| `PricingQuantity` | quantity | |
| `PricingUnit` | unit of the quantity | |
| `CommitmentDiscountId` | commitment | savings plan, reservation or committed use discount |
| `CommitmentDiscountType` | its kind | |

## AWS

### aws-cur-2.0

| Column | Concept | Note |
|---|---|---|
| `line_item_unblended_cost` | billed cost | |
| `line_item_net_unblended_cost` | billed cost after discounts | present when the account has discounts |
| `savings_plan_savings_plan_effective_cost` | effective cost of usage a savings plan covers | |
| `reservation_effective_cost` | effective cost of usage a reservation covers | |
| `pricing_public_on_demand_cost` | list cost | |
| `line_item_currency_code` | currency | |
| `line_item_usage_start_date` | day | |
| `bill_billing_period_start_date` | billing period | |
| `line_item_line_item_type` | charge category | `Usage`, `Tax`, `Fee`, `Credit`, `Refund`, `RIFee`, `SavingsPlanRecurringFee`, `SavingsPlanUpfrontFee`, `DiscountedUsage`, `SavingsPlanCoveredUsage`, `SavingsPlanNegation`, `EdpDiscount`, `BundledDiscount` |
| `line_item_product_code` | service | |
| `line_item_usage_account_id` | account | |
| `line_item_resource_id` | resource | only with resource-level detail turned on |
| `product_sku` | SKU | |
| `line_item_usage_type` | usage type | |
| `line_item_usage_amount` | quantity | |
| `pricing_unit` | unit of the quantity | |
| `savings_plan_end_time` | savings plan end | |
| `reservation_end_time` | reservation end | |
| `savings_plan_total_commitment_to_date` | savings plan commitment for the hour | on `SavingsPlanRecurringFee` rows |
| `savings_plan_used_commitment` | the part of it used | on `SavingsPlanRecurringFee` rows |
| `reservation_unused_amortized_upfront_fee_for_billing_period` | unused upfront fee | on `RIFee` rows |
| `reservation_unused_recurring_fee` | unused recurring fee | on `RIFee` rows |
| `reservation_reservation_a_r_n` | reservation | on its `Fee` row, the upfront payment |

Effective cost in CUR 2.0 depends on the row's type, by the rule AWS gives for `amortized_cost` at
https://docs.aws.amazon.com/cur/latest/userguide/table-dictionary-cur-dashboard.html. The query under
**Querying in place** applies it. The part of a commitment nobody used is on no usage row: it is on
the `SavingsPlanRecurringFee` and `RIFee` rows, and leaving it out shows a drop in a month where the
same money was spent. The unblended cost of those rows is never added, because the usage they cover
already carries its share.

## Google Cloud

### gcp-billing-export-standard

| Column | Concept | Note |
|---|---|---|
| `cost` | billed cost before credits | |
| `credits.amount` | credits | negative; billed cost after credits is `cost` plus their sum |
| `credits.type` | credit kind | `COMMITTED_USAGE_DISCOUNT`, `COMMITTED_USAGE_DISCOUNT_DOLLAR_BASE`, `FEE_UTILIZATION_OFFSET` (the used part of a spend-based commitment's fee, on the fee row), `SUSTAINED_USAGE_DISCOUNT`, `PROMOTION`, and others |
| `cost_at_list` | list cost | |
| `currency` | currency | |
| `usage_start_time` | day | |
| `invoice.month` | billing period | `YYYYMM` |
| `cost_type` | charge category | `regular`, `tax`, `adjustment`, `rounding error` |
| `service.description` | service | |
| `project.id` | project | |
| `sku.id` | SKU | `sku.description` beside it |
| `sku.description` | SKU name | |
| `usage.amount_in_pricing_units` | quantity | |
| `usage.pricing_unit` | unit of the quantity | |

### gcp-billing-export-detailed

The detailed export holds every standard column, and the resource:

| Column | Concept | Note |
|---|---|---|
| `resource.name` | resource | |
| `resource.global_name` | resource, globally unique | |

## Azure

### azure-cost-details-actual

Use the actual cost export for billed cost and the amortized one for effective cost: the columns are
the same. Enterprise Agreement files spell them as below; Microsoft Customer Agreement files start
each with a lower-case letter (`costInBillingCurrency`).

| Column | Concept | Note |
|---|---|---|
| `CostInBillingCurrency` | cost | billed in the actual export, effective in the amortized one |
| `PayGPrice` | list price per unit | list cost is it times `Quantity` |
| `BillingCurrencyCode` | currency | `billingCurrency` in an MCA file |
| `billingCurrency` | currency, MCA | |
| `Date` | day | |
| `BillingPeriodStartDate` | billing period | |
| `ChargeType` | charge category | `Usage`, `Purchase`, `Refund`, `UnusedReservation`, `UnusedSavingsPlan`, `RoundingAdjustment` |
| `PricingModel` | how it was priced | `OnDemand`, `Reservation`, `SavingsPlan`, `Spot` |
| `MeterCategory` | service | |
| `SubscriptionId` | subscription | `SubscriptionName` beside it |
| `SubscriptionName` | its name | |
| `ResourceId` | resource | |
| `MeterId` | SKU | `MeterName` beside it |
| `MeterName` | SKU name | |
| `Quantity` | quantity | |
| `UnitOfMeasure` | unit of the quantity | |
| `benefitId` | commitment | a reservation or savings plan |

## Reading a file

With DuckDB, one statement per question. The daily series of the top services, for example:

```sql
SELECT CAST(ChargePeriodStart AS DATE) AS day, ServiceName, BillingCurrency, SUM(BilledCost) AS billed_cost
FROM read_csv('export.csv', nullstr = ['NULL', ''],
              types = {'ChargePeriodStart': 'TIMESTAMP', 'BilledCost': 'DECIMAL(38, 18)'})
WHERE ChargePeriodStart >= '2024-09-01' AND ChargePeriodStart < '2024-10-01'
GROUP BY ALL
ORDER BY day, billed_cost DESC;
```

`types` keeps the money exact and the day in UTC: name every cost column the query sums there, since
DuckDB otherwise reads it as a binary float. A Parquet file carries its own types, so
`read_parquet('export.parquet')` replaces the whole `read_csv(...)` call, and a cost column it holds as
a `DOUBLE` is summed as `CAST(BilledCost AS DECIMAL(38, 18))`.

Without DuckDB, the same through Python 3's standard library, from the directory that holds the
file:

```bash
python3 - <<'PY'
import csv, collections, decimal
totals = collections.defaultdict(decimal.Decimal)
with open("export.csv", newline="", encoding="utf-8-sig") as file:
    for row in csv.DictReader(file):
        value = row["BilledCost"]
        if value in ("", "NULL"):
            continue
        totals[(row["ChargePeriodStart"][:10], row["ServiceName"], row["BillingCurrency"])] += decimal.Decimal(value)
for (day, service, currency), cost in sorted(totals.items()):
    print(day, service, currency, cost, sep=",")
PY
```

## Querying in place

**Athena** (CUR 2.0 or FOCUS in S3). The table is the one the export's Glue crawler or the user
created. Filter on its billing period partition in every query, so Athena scans one period, and tell
the user that each run writes its result to the workgroup's S3 output location:

```bash
aws athena start-query-execution --work-group primary --query-string "SELECT line_item_product_code, line_item_currency_code, SUM(line_item_unblended_cost) FROM cur2 WHERE billing_period = '2024-09' GROUP BY 1, 2"
aws athena get-query-execution --query-execution-id <id>
aws athena get-query-results --query-execution-id <id>
```

Effective cost by service in two periods, in the same way. Each `WHEN` names the rows whose cost AWS
puts in another column, and every type it does not name counts at its unblended cost:

```sql
SELECT billing_period, line_item_product_code, line_item_currency_code,
  SUM(CASE
    WHEN line_item_line_item_type = 'SavingsPlanCoveredUsage' THEN savings_plan_savings_plan_effective_cost
    WHEN line_item_line_item_type = 'SavingsPlanRecurringFee' THEN savings_plan_total_commitment_to_date - savings_plan_used_commitment
    WHEN line_item_line_item_type IN ('SavingsPlanNegation', 'SavingsPlanUpfrontFee') THEN 0
    WHEN line_item_line_item_type = 'DiscountedUsage' THEN reservation_effective_cost
    WHEN line_item_line_item_type = 'RIFee' THEN COALESCE(reservation_unused_amortized_upfront_fee_for_billing_period, 0) + COALESCE(reservation_unused_recurring_fee, 0)
    WHEN line_item_line_item_type = 'Fee' AND reservation_reservation_a_r_n <> '' THEN 0
    ELSE line_item_unblended_cost
  END) AS effective_cost
FROM cur2
WHERE billing_period IN ('2024-09', '2024-10')
GROUP BY 1, 2, 3
ORDER BY 1, 4 DESC;
```

AWS gives no amortized upfront fee for a Dedicated Host reservation, so the unused part of one paid
upfront is unavailable from the export: say so when the period holds one.

To read the files locally instead, list the period's folder with
`aws s3 ls s3://<bucket>/<prefix>/<export-name>/data/BILLING_PERIOD=2024-09/`. An export set to
create new files on each refresh keeps one subfolder per refresh, and copying them all counts the
period several times: copy only the newest refresh, the one the period's manifest under
`metadata/BILLING_PERIOD=2024-09/` names, with
`aws s3 sync s3://<bucket>/<prefix>/<export-name>/data/BILLING_PERIOD=2024-09/<refresh>/ ./export`.
An export that overwrites holds one copy.

**BigQuery** (a Google Cloud billing export, or its FOCUS view). Read the table's partitioning
first with `bq show --format=prettyjson project:dataset.table`: when it is partitioned, filter on its
partition field as well as on the period, so the query scans only the period's partitions. Dry-run
every query and tell the user the bytes `--dry_run` reports before running it without the flag.

```bash
bq query --dry_run --nouse_legacy_sql 'SELECT service.description, currency, SUM(cost) FROM `project.dataset.gcp_billing_export_v1_XXXXXX` WHERE DATE(_PARTITIONTIME) >= "2024-09-01" AND invoice.month = "202409" GROUP BY 1, 2'
```

Late rows land in partitions after the period, so the partition filter bounds the start only.

**Azure.** Cost details exports are files in the storage account the export writes to. Download
them from the storage account, then read them as a file.
