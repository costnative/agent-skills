# Sources for tag-coverage-audit

The columns the procedure reads, per source, held to each source's published schema, and the rule
for the charges that cannot carry a tag.

## FOCUS

### focus-1.0

The same columns exist in FOCUS 1.1 and 1.2.

| Column | Concept | Note |
|---|---|---|
| `Tags` | tags | a JSON object of key and value; FOCUS includes inherited and provider tags |
| `BilledCost` | billed cost | |
| `EffectiveCost` | effective cost | |
| `BillingCurrency` | currency | |
| `BillingPeriodStart` | billing period | |
| `ChargeCategory` | charge category | only `Usage` is taggable |
| `CommitmentDiscountStatus` | used or unused | `Unused` is commitment nobody used, never taggable |
| `ProviderName` | provider | |
| `PublisherName` | seller | a third party on a Marketplace charge, and empty on some of the provider's own charges |
| `InvoiceIssuerName` | who bills it | the provider, or the reseller the account is bought through, and empty when unknown |
| `SubAccountId` | account, project or subscription | `SubAccountName` beside it |
| `SubAccountName` | its name | |
| `ServiceName` | service | |
| `ResourceId` | resource | |

Cannot carry a tag:

- Every `ChargeCategory` but `Usage` (`Purchase`, `Tax`, `Credit`, `Adjustment`).
- A row whose `CommitmentDiscountStatus` is `Unused`. FOCUS files it under `Usage`, but it is the part
  of a commitment nobody used, so there is no resource to tag.
- A Marketplace charge, which a third party sells. A row is the provider's own when `PublisherName` is
  empty, equals `InvoiceIssuerName` or `ProviderName`, or is the provider's own name in another form
  (`AWS` or `Amazon Web Services...` on AWS, `Microsoft...` on Azure, `Google...` on Google Cloud).
  Azure leaves `PublisherName` empty on usage a commitment covers.

`InvoiceIssuerName` alone never marks a Marketplace charge: a reseller's name stands there on ordinary
usage bought through one, and an empty one is unknown. List the publishers left out with their cost, so
the user can say when one of them is the provider under another name.

## AWS

### aws-cur-2.0

| Column | Concept | Note |
|---|---|---|
| `resource_tags` | tags | a map; user tags are keyed `user_<key>` once activated as cost allocation tags |
| `resource_tags.user_environment` | one tag | the form a query reads a key in |
| `line_item_unblended_cost` | billed cost | |
| `line_item_currency_code` | currency | |
| `bill_billing_period_start_date` | billing period | |
| `line_item_line_item_type` | charge category | |
| `bill_billing_entity` | seller | `AWS Marketplace` for a Marketplace charge |
| `line_item_product_code` | service | |
| `line_item_usage_account_id` | account | |
| `line_item_resource_id` | resource | |

Cannot carry a tag: `line_item_line_item_type` of `Tax`, `Fee`, `Credit`, `Refund`, `RIFee`,
`SavingsPlanRecurringFee`, `SavingsPlanUpfrontFee`, `SavingsPlanNegation`, `EdpDiscount`,
`BundledDiscount`; `bill_billing_entity` of `AWS Marketplace`; and AWS Support, whose
`line_item_product_code` starts with `AWSSupport` or is `OCBPremiumSupport`. A tag that was never
activated as a cost allocation tag is absent from the export however well resources carry it: say
so when a key the user names has no rows at all.

## Google Cloud

### gcp-billing-export-standard

| Column | Concept | Note |
|---|---|---|
| `labels` | labels | repeated `key` and `value` |
| `labels.key` | label key | |
| `labels.value` | label value | |
| `project.labels` | project labels | the fallback many teams allocate by |
| `tags` | resource manager tags | `tags.key`, `tags.value`, and `tags.inherited` |
| `system_labels` | labels Google sets | never the user's tagging |
| `cost` | cost before credits | |
| `credits.amount` | credits | kept apart |
| `currency` | currency | |
| `invoice.month` | billing period | |
| `cost_type` | charge category | only `regular` is taggable |
| `seller_name` | seller | a Marketplace charge names its partner |
| `service.description` | service | |
| `project.id` | project | |

Cannot carry a label: `cost_type` other than `regular`, credits (counted apart from cost), the
Support service, and a Marketplace charge, whose `seller_name` names a company other than Google. An empty
`seller_name` is unknown and marks none.

## Azure

### azure-cost-details-actual

The amortized export has the same columns. Microsoft Customer Agreement files start each with a
lower-case letter.

| Column | Concept | Note |
|---|---|---|
| `Tags` | tags | key and value pairs; older exports leave out the outer braces, so add them before parsing as JSON |
| `CostInBillingCurrency` | cost | |
| `BillingCurrencyCode` | currency | |
| `BillingPeriodStartDate` | billing period | |
| `ChargeType` | charge category | only `Usage` is taggable |
| `PublisherType` | seller | `Marketplace` for a Marketplace charge |
| `SubscriptionId` | subscription | `SubscriptionName` beside it |
| `SubscriptionName` | its name | |
| `ResourceGroup` | resource group | |
| `MeterCategory` | service | |
| `ResourceId` | resource | |

Cannot carry a tag: `ChargeType` other than `Usage` (`Purchase`, `Refund`, `UnusedReservation`,
`UnusedSavingsPlan`, `RoundingAdjustment`) and `PublisherType` of `Marketplace`. Azure copies
resource group and subscription tags onto usage only when tag inheritance is on: say which the data
shows.

## Reading a file

Coverage of one key in a FOCUS file with DuckDB:

```sql
WITH taggable AS (
  SELECT CAST(BillingPeriodStart AS DATE) AS period, BillingCurrency, BilledCost AS cost,
    trim(json_extract_string(Tags, '$."environment"')) AS value
  FROM read_csv('export.csv', nullstr = ['NULL', ''], types = {'BillingPeriodStart': 'TIMESTAMP', 'BilledCost': 'DECIMAL(38, 18)', 'Tags': 'VARCHAR'})
  WHERE ChargeCategory = 'Usage' AND CommitmentDiscountStatus IS DISTINCT FROM 'Unused'
    AND (PublisherName IS NULL OR PublisherName IN (InvoiceIssuerName, ProviderName)
      OR regexp_matches(concat(ProviderName, '|', PublisherName),
        '^(((AWS|Amazon).*)?\|(AWS$|Amazon Web Services\b)|((Microsoft|Azure).*)?\|Microsoft\b|(Google.*)?\|Google\b)'))
)
SELECT period, BillingCurrency,
       SUM(cost) AS taggable,
       SUM(CASE WHEN coalesce(value, '') <> '' THEN cost ELSE 0 END) AS tagged,
       count(*) FILTER (WHERE cost IS NULL) AS rows_without_cost
FROM taggable
GROUP BY period, BillingCurrency
ORDER BY period, BillingCurrency;
```

A file can hold several months. Each line is one billing period: report the one the user asked about, or
each by itself, and never add them up.

For effective cost, put `EffectiveCost` in place of `BilledCost` in both places. For another key, keep the
double quotes around it: without them a dot in `app.kubernetes.io/name` reads as a level of the JSON, and
the key looks unused. A row without a cost is in neither amount: report how many there are.

Value drift for that key:

```sql
WITH tagged AS (
  SELECT CAST(BillingPeriodStart AS DATE) AS period, BillingCurrency, BilledCost AS cost,
    json_extract_string(Tags, '$."environment"') AS spelling
  FROM read_csv('export.csv', nullstr = ['NULL', ''], types = {'BillingPeriodStart': 'TIMESTAMP', 'BilledCost': 'DECIMAL(38, 18)', 'Tags': 'VARCHAR'})
)
SELECT period, lower(trim(spelling)) AS value, spelling, BillingCurrency, SUM(cost) AS cost
FROM tagged
WHERE lower(trim(spelling)) IN (
  SELECT lower(trim(spelling)) FROM tagged GROUP BY 1 HAVING count(DISTINCT spelling) > 1
)
GROUP BY ALL
ORDER BY period, value, spelling, BillingCurrency;
```

Without DuckDB, through Python 3's standard library, beside the file:

```bash
python3 - <<'PY'
import csv, collections, json, decimal, re
key = "environment"
own_name = re.compile(r"((AWS|Amazon).*)?\|(AWS$|Amazon Web Services\b)|((Microsoft|Azure).*)?\|Microsoft\b|(Google.*)?\|Google\b")
taggable, tagged = collections.defaultdict(decimal.Decimal), collections.defaultdict(decimal.Decimal)
without_cost = collections.Counter()
with open("export.csv", newline="", encoding="utf-8-sig") as file:
    for row in csv.DictReader(file):
        row = {name: "" if cell == "NULL" else cell for name, cell in row.items()}
        provider, seller = row["ProviderName"], row["PublisherName"]
        own = seller in ("", row["InvoiceIssuerName"], provider) or own_name.match(f"{provider}|{seller}")
        if row["ChargeCategory"] != "Usage" or row["CommitmentDiscountStatus"] == "Unused" or not own:
            continue
        group, cost = (row["BillingPeriodStart"][:10], row["BillingCurrency"]), row["BilledCost"]
        taggable[group] += 0
        if not cost:
            without_cost[group] += 1
            continue
        tags = json.loads(row["Tags"] or "{}")
        taggable[group] += decimal.Decimal(cost)
        value = tags.get(key)
        if value is not None and str(value).strip():
            tagged[group] += decimal.Decimal(cost)
for group, total in sorted(taggable.items()):
    share = tagged[group] / total if total else "unavailable"
    print(*group, "taggable", total, "tagged", tagged[group], "coverage", share, "rows without a cost", without_cost[group], sep=",")
PY
```

## Querying in place

On Athena and BigQuery, read the period only, as `bill-change-audit`'s sources describe. A
BigQuery label is read with `(SELECT value FROM UNNEST(labels) WHERE key = 'environment')`; dry-run
the query first with `bq query --dry_run --nouse_legacy_sql` and tell the user the bytes.
