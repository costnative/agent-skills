#!/usr/bin/env python3
"""The recipes each skill publishes, cut out of its page of sources and run as they stand on small
files with known answers and on the eval fixtures.

A Python recipe runs through bash as an agent pastes it. A SQL recipe runs in DuckDB when `duckdb` is
on the PATH; without it those cases are skipped and a line on stderr says so, but where `CI` is set the
run fails, because nobody reads a skipped case there. The recipes written
for Athena and BigQuery, the ones quoted in an `aws` or `bq` command included, use only what DuckDB
reads too, so they run on a table of the same columns: only the BigQuery table's placeholder name and
the double quotes BigQuery allows around a text are replaced.
"""
from __future__ import annotations

import csv
import decimal
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PLUGIN = Path(__file__).resolve().parents[1]
FIXTURES = PLUGIN / "evals" / "fixtures"
DUCKDB = shutil.which("duckdb")
D = decimal.Decimal
FENCE = re.compile(r"^```(\w+)\n(.*?)^```$", re.MULTILINE | re.DOTALL)
NUMBER = re.compile(r"^-?\d+(?:\.\d+)?$")
BIGQUERY_TABLE = re.compile(r"`project\.dataset\.\w+`")
# A query quoted as an argument of a command, such as `bq query '...'`.
QUOTED_QUERY = re.compile(r"""(["'])((?:SELECT|WITH)\b.*?)\1""", re.IGNORECASE | re.DOTALL)
SELECT = re.compile(r"\bSELECT\b", re.IGNORECASE)
CURRENCY = re.compile(r"\b(?:BillingCurrency|line_item_currency_code|currency)\b")

BILL, TAGS, COMMITMENTS, AI = "bill-change-audit", "tag-coverage-audit", "commitment-coverage-audit", "ai-model-spend-audit"
# Every recipe a skill publishes, by a text only that recipe holds. One that is added without a case
# here fails test_every_published_recipe_has_a_case.
RECIPES = {
    (BILL, "sql"): ("ChargePeriodStart", "line_item_line_item_type", "FROM cur2 WHERE", "gcp_billing_export_v1"),
    (BILL, "python"): ("ChargePeriodStart",),
    (TAGS, "sql"): ("taggable", "DISTINCT spelling"),
    (TAGS, "python"): ("taggable",),
    (COMMITMENTS, "sql"): ("CommitmentDiscountStatus", "FEE_UTILIZATION_OFFSET"),
    (COMMITMENTS, "python"): ("CommitmentDiscountStatus",),
    (AI, "sql"): ("read_csv",),
    (AI, "python"): ("openai.csv",),
}

needs_duckdb = unittest.skipUnless(DUCKDB, "duckdb is not on the PATH")


def fences(skill: str) -> list[tuple[str, str]]:
    return FENCE.findall((PLUGIN / "skills" / skill / "references" / "sources.md").read_text())


def published(skill: str, kind: str) -> list[str]:
    if kind == "sql":
        quoted = [query for language, body in fences(skill) if language == "bash" for _, query in QUOTED_QUERY.findall(body)]
        return [body for language, body in fences(skill) if language == "sql"] + quoted
    return [body for language, body in fences(skill) if language == "bash" and "python3 -" in body]


def recipe(skill: str, kind: str, holds: str) -> str:
    found = [body for body in published(skill, kind) if holds in body]
    if len(found) != 1:
        raise AssertionError(f"{len(found)} {kind} recipes of {skill} hold {holds!r}, not one")
    return found[0]


class RecipeCase(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        # A zone behind UTC: a day taken in the machine's own zone would be the day before. HOME keeps
        # a developer's own ~/.duckdbrc out of the run.
        self.env = {"PATH": os.environ["PATH"], "HOME": str(self.folder), "TZ": "America/New_York"}

    def write(self, name: str, rows: list[dict[str, str]], encoding: str = "utf-8") -> None:
        with open(self.folder / name, "w", newline="", encoding=encoding) as file:
            writer = csv.DictWriter(file, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)

    def copy(self, fixture: str, name: str = "export.csv") -> None:
        shutil.copyfile(FIXTURES / fixture, self.folder / name)

    def run_in(self, command: list[str], text: str) -> str:
        done = subprocess.run(command, input=text, cwd=self.folder, env=self.env, capture_output=True, text=True, timeout=120, check=False)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stderr, "")
        return done.stdout

    def python(self, block: str) -> list[str]:
        return self.run_in(["bash", "-s"], block).splitlines()

    def sql(self, block: str, setup: str = "") -> list[dict]:
        output = self.run_in([str(DUCKDB), "-json"], setup + block)
        rows = json.loads(output, parse_float=D, parse_int=D) if output.strip() else []
        # DuckDB writes a DECIMAL or a HUGEINT, which a sum of either is, as a JSON string.
        return [{name: D(value) if isinstance(value, str) and NUMBER.match(value) else value for name, value in row.items()} for row in rows]


SEPTEMBER, OCTOBER = "2024-09-01", "2024-10-01"


def charge(**values: str) -> dict[str, str]:
    """A FOCUS row of on-demand usage, with the columns the recipes read; `values` replace its cells."""
    row = {
        "BilledCost": "0", "EffectiveCost": "0", "ListCost": "0", "BillingCurrency": "USD", "ChargeCategory": "Usage",
        "BillingPeriodStart": "2024-09-01T00:00:00Z", "ChargePeriodStart": "2024-09-10T00:00:00Z", "ServiceName": "EC2", "ProviderName": "AWS", "PublisherName": "AWS", "InvoiceIssuerName": "AWS",
        "CommitmentDiscountId": "", "CommitmentDiscountStatus": "", "Tags": "{}",
    }
    assert set(values) <= set(row), values
    return {**row, **values}


def covered(cost: str, service: str = "EC2", **values: str) -> dict[str, str]:
    return charge(EffectiveCost=cost, ListCost=cost, ServiceName=service, CommitmentDiscountId="plan", CommitmentDiscountStatus="Used", **values)


def unused(cost: str, service: str = "EC2", **values: str) -> dict[str, str]:
    return charge(EffectiveCost=cost, ServiceName=service, CommitmentDiscountId="plan", CommitmentDiscountStatus="Unused", **values)


class PublishedRecipes(unittest.TestCase):
    def test_every_published_recipe_has_a_case(self) -> None:
        for skill in sorted(p.name for p in (PLUGIN / "skills").iterdir() if p.is_dir()):
            for kind in ("sql", "python"):
                with self.subTest(skill=skill, kind=kind):
                    texts = RECIPES.get((skill, kind), ())
                    self.assertEqual(sorted(recipe(skill, kind, text) for text in texts), sorted(published(skill, kind)))

    def test_no_query_hides_in_a_command_from_these_cases(self) -> None:
        for skill, _ in RECIPES:
            for language, body in fences(skill):
                if language == "bash":
                    with self.subTest(skill=skill, body=body[:60]):
                        self.assertNotRegex(QUOTED_QUERY.sub("", body), SELECT)

    def test_every_recipe_names_the_currency_of_its_money(self) -> None:
        for skill, kind in RECIPES:
            for body in published(skill, kind):
                with self.subTest(skill=skill, kind=kind, body=body[:60]):
                    self.assertRegex(body, CURRENCY)


class DailyCost(RecipeCase):
    def by_sql(self) -> list[tuple]:
        return sorted((r["day"], r["ServiceName"], r.get("BillingCurrency"), r["billed_cost"]) for r in self.sql(recipe(BILL, "sql", "ChargePeriodStart")))

    def by_python(self) -> list[tuple]:
        rows = [line.split(",") for line in self.python(recipe(BILL, "python", "ChargePeriodStart"))]
        return sorted((*row[:-1], D(row[-1])) for row in rows)

    TWO_CURRENCIES = [charge(BilledCost="100"), charge(BilledCost="100", BillingCurrency="EUR")]
    IN_TWO_CURRENCIES = [("2024-09-10", "EC2", "EUR", D(100)), ("2024-09-10", "EC2", "USD", D(100))]
    ODD_CELLS = [charge(BilledCost="1.5"), charge(BilledCost=""), charge(BilledCost="NULL"), charge(BilledCost="-1E-7"), charge(BilledCost="2", ChargePeriodStart="2024-08-31T23:00:00Z")]

    @needs_duckdb
    def test_sql_keeps_currencies_apart(self) -> None:
        self.write("export.csv", self.TWO_CURRENCIES)
        self.assertEqual(self.by_sql(), self.IN_TWO_CURRENCIES)

    def test_python_keeps_currencies_apart(self) -> None:
        self.write("export.csv", self.TWO_CURRENCIES)
        self.assertEqual(self.by_python(), self.IN_TWO_CURRENCIES)

    @needs_duckdb
    def test_sql_reads_empty_cells_and_exponents_and_only_the_period(self) -> None:
        self.write("export.csv", self.ODD_CELLS)
        self.assertEqual(self.by_sql(), [("2024-09-10", "EC2", "USD", D("1.4999999"))])

    def test_python_reads_empty_cells_exponents_and_a_byte_order_mark(self) -> None:
        self.write("export.csv", self.ODD_CELLS[:-1], encoding="utf-8-sig")
        self.assertEqual(self.by_python(), [("2024-09-10", "EC2", "USD", D("1.4999999"))])

    @needs_duckdb
    def test_sql_and_python_agree_to_the_last_digit_on_the_focus_sample(self) -> None:
        self.copy("focus-sample-step.csv")
        september = [row for row in self.by_python() if "2024-09-01" <= row[0] < "2024-10-01"]
        self.assertGreater(len(september), 100)
        self.assertEqual(self.by_sql(), september)


class AwsEffectiveCost(RecipeCase):
    """One savings plan of 100 a month, fully used in September and half used in October, and one
    reservation: what it cost, 40, is on its covered row and its RIFee row and nowhere else."""

    TYPES = {"billing_period": "VARCHAR", "line_item_line_item_type": "VARCHAR", "line_item_product_code": "VARCHAR", "line_item_currency_code": "VARCHAR", "reservation_reservation_a_r_n": "VARCHAR"}
    COSTS = (
        "line_item_unblended_cost", "savings_plan_savings_plan_effective_cost", "savings_plan_total_commitment_to_date", "savings_plan_used_commitment",
        "reservation_effective_cost", "reservation_unused_amortized_upfront_fee_for_billing_period", "reservation_unused_recurring_fee",
    )

    def line(self, period: str, kind: str, unblended: str, product: str = "AmazonEC2", arn: str = "", currency: str = "USD", **costs: str) -> dict[str, str]:
        row = {"billing_period": period, "line_item_line_item_type": kind, "line_item_product_code": product, "line_item_currency_code": currency, "reservation_reservation_a_r_n": arn}
        assert set(costs) <= set(self.COSTS), costs
        return {**row, **dict.fromkeys(self.COSTS, ""), "line_item_unblended_cost": unblended, **costs}

    def plan(self, period: str, used: str, on_demand: str) -> list[dict[str, str]]:
        return [
            self.line(period, "SavingsPlanCoveredUsage", on_demand, savings_plan_savings_plan_effective_cost=used),
            self.line(period, "SavingsPlanNegation", f"-{on_demand}"),
            self.line(period, "SavingsPlanRecurringFee", "100", savings_plan_total_commitment_to_date="100", savings_plan_used_commitment=used),
        ]

    def totals(self, rows: list[dict[str, str]]) -> dict[tuple, decimal.Decimal]:
        self.write("cur.csv", rows)
        types = ", ".join(f"'{name}': '{kind}'" for name, kind in {**self.TYPES, **dict.fromkeys(self.COSTS, "DOUBLE")}.items())
        found = self.sql(recipe(BILL, "sql", "line_item_line_item_type"), f"CREATE TABLE cur2 AS SELECT * FROM read_csv('cur.csv', types = {{{types}}});\n")
        return {(r["billing_period"], r["line_item_product_code"], r["line_item_currency_code"]): r["effective_cost"] for r in found}

    @needs_duckdb
    def test_an_unused_part_of_a_savings_plan_is_effective_cost(self) -> None:
        rows = self.plan("2024-09", "100", "150") + self.plan("2024-10", "50", "75") + self.plan("2024-11", "9", "9")
        self.assertEqual(self.totals(rows), {("2024-09", "AmazonEC2", "USD"): D(100), ("2024-10", "AmazonEC2", "USD"): D(100)})

    @needs_duckdb
    def test_a_reservation_counts_once_and_every_other_type_at_its_unblended_cost(self) -> None:
        arn = "arn:aws:rds:eu-central-1:111122223333:ri:one"
        rows = [
            self.line("2024-09", "DiscountedUsage", "0", "AmazonRDS", arn, reservation_effective_cost="30"),
            self.line("2024-09", "RIFee", "36", "AmazonRDS", arn, reservation_unused_amortized_upfront_fee_for_billing_period="4", reservation_unused_recurring_fee="6"),
            self.line("2024-09", "Fee", "500", "AmazonRDS", arn),
            # AWS gives no amortized upfront fee for a Dedicated Host reservation.
            self.line("2024-09", "RIFee", "20", "AmazonEC2", arn, reservation_unused_recurring_fee="5"),
            self.line("2024-09", "SavingsPlanUpfrontFee", "900", "ComputeSavingsPlans"),
            self.line("2024-09", "Fee", "10", "AWSSupportBusiness"),
            self.line("2024-09", "Usage", "7", "AmazonS3"),
            self.line("2024-09", "Tax", "2", "AmazonS3"),
            self.line("2024-09", "Credit", "-1", "AmazonS3"),
            self.line("2024-09", "Usage", "3", "AmazonS3", currency="EUR"),
        ]
        self.assertEqual(self.totals(rows), {
            ("2024-09", "AmazonRDS", "USD"): D(40), ("2024-09", "AmazonEC2", "USD"): D(5), ("2024-09", "ComputeSavingsPlans", "USD"): D(0),
            ("2024-09", "AWSSupportBusiness", "USD"): D(10), ("2024-09", "AmazonS3", "USD"): D(8), ("2024-09", "AmazonS3", "EUR"): D(3),
        })


class QuotedQueries(RecipeCase):
    @needs_duckdb
    def test_athena_sums_one_period_and_keeps_currencies_apart(self) -> None:
        columns = ("billing_period", "line_item_product_code", "line_item_currency_code", "line_item_unblended_cost")
        rows = [("2024-09", "AmazonS3", "USD", "1"), ("2024-09", "AmazonS3", "USD", "2"), ("2024-09", "AmazonS3", "EUR", "4"), ("2024-08", "AmazonS3", "USD", "8")]
        self.write("cur.csv", [dict(zip(columns, row)) for row in rows])
        setup = "CREATE TABLE cur2 AS SELECT * FROM read_csv('cur.csv', types = {'billing_period': 'VARCHAR', 'line_item_unblended_cost': 'DECIMAL(38, 18)'});\n"
        found = self.sql(recipe(BILL, "sql", "FROM cur2 WHERE"), setup)
        self.assertEqual(sorted(tuple(row.values()) for row in found), [("AmazonS3", "EUR", D(4)), ("AmazonS3", "USD", D(3))])

    @needs_duckdb
    def test_bigquery_sums_one_period_and_keeps_currencies_apart(self) -> None:
        rows = [("202409", "USD", 1), ("202409", "USD", 2), ("202409", "EUR", 4), ("202410", "USD", 8)]
        (self.folder / "rows.jsonl").write_text("".join(
            json.dumps({"_PARTITIONTIME": "2024-10-02 00:00:00", "invoice": {"month": month}, "service": {"description": "BigQuery"}, "currency": currency, "cost": cost}) + "\n"
            for month, currency, cost in rows
        ))
        block, replaced = BIGQUERY_TABLE.subn("billing_export", recipe(BILL, "sql", "gcp_billing_export_v1").replace('"', "'"))
        self.assertEqual(replaced, 1)
        found = self.sql(block, "CREATE TABLE billing_export AS SELECT * FROM read_json('rows.jsonl');\n")
        self.assertEqual(sorted(tuple(row.values()) for row in found), [("BigQuery", "EUR", D(4)), ("BigQuery", "USD", D(3))])


# A tag key as Kubernetes, AWS and people write them: read as a path, each would name another key.
ODD_KEYS = ("app.kubernetes.io/name", "aws:createdBy", "cost-center", "Cost department")


class TagCoverage(RecipeCase):
    PROD, EMPTY = '{"environment": "prod"}', '{"environment": " "}'

    def by_sql(self, metric: str = "BilledCost", key: str = "environment") -> list[tuple]:
        rows = self.sql(recipe(TAGS, "sql", "taggable").replace("BilledCost", metric).replace("environment", key))
        return [(r["period"], r["BillingCurrency"], r["taggable"], r["tagged"], r.get("rows_without_cost")) for r in rows]

    def by_python(self, metric: str = "BilledCost", key: str = "environment") -> list[tuple]:
        found = []
        for line in self.python(recipe(TAGS, "python", "taggable").replace("BilledCost", metric).replace("environment", key)):
            cells = line.split(",")
            self.assertEqual(cells[2::2], ["taggable", "tagged", "coverage", "rows without a cost"], line)
            found.append((cells[0], cells[1], D(cells[3]), D(cells[5]), D(cells[9])))
        return found

    def check_both(self, rows: list[dict[str, str]], expected: list[tuple], encoding: str = "utf-8", **read: str) -> None:
        self.write("export.csv", rows, encoding)
        with self.subTest("python"):
            self.assertEqual(self.by_python(**read), expected)
        if DUCKDB:
            with self.subTest("sql"):
                self.assertEqual(self.by_sql(**read), expected)

    @needs_duckdb
    def test_sql_counts_covered_usage_without_a_publisher_as_taggable(self) -> None:
        self.copy("ea-cost-focus-1.0-excerpt.csv")
        self.assertEqual(self.by_sql("EffectiveCost"), [("2024-06-01", "USD", D("116.888645595571203"), D(0), D(0))])

    def test_python_counts_covered_usage_without_a_publisher_as_taggable(self) -> None:
        self.copy("ea-cost-focus-1.0-excerpt.csv")
        self.assertEqual(self.by_python("EffectiveCost"), [("2024-06-01", "USD", D("116.888645595571203"), D(0), D(0))])

    def test_usage_the_provider_sells_is_taggable_whoever_bills_it(self) -> None:
        for provider, publisher, issuer in (
            ("AWS", "Amazon Web Services EMEA SARL", "Contoso Distribution"), ("AWS", "AWS", "Contoso Distribution"), ("Amazon Web Services", "AWS", "Contoso Distribution"),
            ("Microsoft", "Microsoft Corporation", "Contoso Distribution"), ("Microsoft", "", "Contoso Distribution"), ("Google Cloud", "Google LLC", "Contoso Distribution"),
            ("Oracle", "Oracle", "Contoso Distribution"), ("Nebius", "Nebius B.V.", "Nebius B.V."),
            ("AWS", "Amazon Web Services, Inc.", ""), ("Microsoft", "Microsoft", "NULL"), ("AWS", "", ""),
        ):
            with self.subTest(provider=provider, publisher=publisher, issuer=issuer):
                self.check_both([
                    charge(BilledCost="100", Tags=self.PROD, ProviderName=provider, PublisherName=publisher, InvoiceIssuerName=issuer), charge(BilledCost="1"),
                ], [(SEPTEMBER, "USD", D(101), D(100), D(0))])

    def test_usage_a_third_party_sells_is_not_taggable_whoever_bills_it(self) -> None:
        for provider, publisher, issuer in (
            ("AWS", "Datadog Inc.", "AWS"), ("Microsoft", "Datadog Inc.", "Contoso Distribution"), ("AWS", "Datadog Inc.", ""),
            ("AWS", "Microsoft Corporation", "AWS"), ("AWS", "AWSome Labs", "AWS"), ("Google Cloud", "Microsoft", "Google"),
        ):
            with self.subTest(provider=provider, publisher=publisher, issuer=issuer):
                self.check_both([
                    charge(BilledCost="100", Tags=self.PROD, ProviderName=provider, PublisherName=publisher, InvoiceIssuerName=issuer), charge(BilledCost="1"),
                ], [(SEPTEMBER, "USD", D(1), D(0), D(0))])

    def test_the_unused_part_of_a_commitment_is_not_untagged_usage(self) -> None:
        self.check_both([covered("50", Tags=self.PROD), unused("50", "Savings Plans for AWS Compute usage", Tags="NULL")], [(SEPTEMBER, "USD", D(50), D(50), D(0))], metric="EffectiveCost")

    def test_a_key_with_dots_slashes_colons_or_spaces_is_read(self) -> None:
        for key in ODD_KEYS:
            with self.subTest(key=key):
                self.check_both([charge(BilledCost="10", Tags=json.dumps({key: "x"})), charge(BilledCost="1", Tags=self.PROD)], [(SEPTEMBER, "USD", D(11), D(10), D(0))], key=key)

    def test_a_marketplace_charge_and_a_purchase_are_not_taggable(self) -> None:
        self.check_both([
            charge(BilledCost="10", Tags=self.PROD), charge(BilledCost="5", PublisherName=""), charge(BilledCost="4", PublisherName="NULL"),
            charge(BilledCost="100", PublisherName="Datadog"), charge(BilledCost="1000", ChargeCategory="Purchase"),
        ], [(SEPTEMBER, "USD", D(19), D(10), D(0))])

    def test_currencies_stay_apart(self) -> None:
        self.check_both([charge(BilledCost="100", Tags=self.PROD), charge(BilledCost="100", BillingCurrency="EUR", Tags=self.EMPTY)], [(SEPTEMBER, "EUR", D(100), D(0), D(0)), (SEPTEMBER, "USD", D(100), D(100), D(0))])

    def test_each_billing_period_has_its_own_figure(self) -> None:
        self.check_both([
            charge(BilledCost="10", Tags=self.PROD), charge(BilledCost="30", BillingPeriodStart="2024-10-01T00:00:00Z"),
        ], [(SEPTEMBER, "USD", D(10), D(10), D(0)), (OCTOBER, "USD", D(30), D(0), D(0))])

    def test_a_row_without_a_cost_is_counted_apart(self) -> None:
        self.check_both([charge(BilledCost="1", Tags=self.PROD), charge(BilledCost="", Tags=self.PROD), charge(BilledCost="NULL", Tags="")], [(SEPTEMBER, "USD", D(1), D(1), D(2))])

    def test_a_null_or_empty_tag_value_is_untagged(self) -> None:
        self.check_both([charge(BilledCost="1", Tags='{"environment": null}'), charge(BilledCost="2", Tags=self.EMPTY), charge(BilledCost="4", Tags="NULL")], [(SEPTEMBER, "USD", D(7), D(0), D(0))])

    def test_a_byte_order_mark_is_read_past(self) -> None:
        self.check_both([charge(BilledCost="3", Tags=self.PROD)], [(SEPTEMBER, "USD", D(3), D(3), D(0))], "utf-8-sig")

    @needs_duckdb
    def test_sql_and_python_agree_to_the_last_digit_on_the_focus_sample(self) -> None:
        self.copy("focus-sample-tags.csv")
        self.assertGreater(self.by_python()[0][3], 0)
        self.assertEqual(self.by_sql(), self.by_python())


class ValueDrift(RecipeCase):
    def drift(self, key: str = "environment") -> list[tuple]:
        rows = self.sql(recipe(TAGS, "sql", "DISTINCT spelling").replace("environment", key))
        return sorted((r["period"], r["value"], r["spelling"], r["BillingCurrency"], r["cost"]) for r in rows)

    @needs_duckdb
    def test_an_export_with_empty_tag_cells_is_read(self) -> None:
        self.copy("ea-cost-focus-1.0-excerpt.csv")
        self.assertEqual(self.drift(), [])

    @needs_duckdb
    def test_each_spelling_has_its_cost_per_currency(self) -> None:
        self.write("export.csv", [
            charge(BilledCost="1", Tags='{"environment": "Prod"}'), charge(BilledCost="2", Tags='{"environment": "prod "}'),
            charge(BilledCost="4", Tags='{"environment": "Prod"}'), charge(BilledCost="8", Tags='{"environment": "dev"}'), charge(BilledCost="16", Tags=""),
        ])
        self.assertEqual(self.drift(), [(SEPTEMBER, "prod", "Prod", "USD", D(5)), (SEPTEMBER, "prod", "prod ", "USD", D(2))])

    @needs_duckdb
    def test_a_key_with_dots_slashes_colons_or_spaces_is_read(self) -> None:
        for key in ODD_KEYS:
            with self.subTest(key=key):
                self.write("export.csv", [charge(BilledCost="1", Tags=json.dumps({key: "Prod"})), charge(BilledCost="2", Tags=json.dumps({key: "prod"}))])
                self.assertEqual(self.drift(key), [(SEPTEMBER, "prod", "Prod", "USD", D(1)), (SEPTEMBER, "prod", "prod", "USD", D(2))])

    @needs_duckdb
    def test_each_billing_period_has_its_own_cost_of_a_spelling(self) -> None:
        self.write("export.csv", [
            charge(BilledCost="1", Tags='{"environment": "Prod"}'), charge(BilledCost="2", Tags='{"environment": "prod"}'),
            charge(BilledCost="4", Tags='{"environment": "Prod"}', BillingPeriodStart="2024-10-01T00:00:00Z"),
        ])
        self.assertEqual(self.drift(), [(SEPTEMBER, "prod", "Prod", "USD", D(1)), (SEPTEMBER, "prod", "prod", "USD", D(2)), (OCTOBER, "prod", "Prod", "USD", D(4))])

    @needs_duckdb
    def test_two_spellings_in_two_currencies_are_still_drift(self) -> None:
        self.write("export.csv", [charge(BilledCost="1", Tags='{"environment": "Prod"}'), charge(BilledCost="2", BillingCurrency="EUR", Tags='{"environment": "prod"}')])
        self.assertEqual(self.drift(), [(SEPTEMBER, "prod", "Prod", "USD", D(1)), (SEPTEMBER, "prod", "prod", "EUR", D(2))])


class CommitmentCoverage(RecipeCase):
    def by_sql(self) -> list[tuple]:
        rows = self.sql(recipe(COMMITMENTS, "sql", "CommitmentDiscountStatus"))
        return [(r["period"], r["BillingCurrency"], r["covered_effective"], r["eligible_effective"], r["unused_rows"], r["unused_cost"]) for r in rows]

    def by_python(self) -> list[tuple]:
        found = []
        for line in self.python(recipe(COMMITMENTS, "python", "CommitmentDiscountStatus")):
            cells = line.split(",")
            self.assertEqual(cells[2::2], ["covered", "eligible", "coverage by effective cost", "unused rows", "unused cost"], line)
            covered_cost, eligible = D(cells[3]), D(cells[5])
            self.assertEqual(cells[7], str(covered_cost / eligible) if eligible else "unavailable")
            found.append((cells[0], cells[1], covered_cost, eligible, D(cells[9]), D(cells[11])))
        return found

    def check_both(self, rows: list[dict[str, str]], expected: list[tuple], encoding: str = "utf-8") -> None:
        self.write("export.csv", rows, encoding)
        with self.subTest("python"):
            self.assertEqual(self.by_python(), expected)
        if DUCKDB:
            with self.subTest("sql"):
                self.assertEqual(self.by_sql(), expected)

    def test_the_unused_half_of_a_plan_is_not_uncovered_usage(self) -> None:
        self.check_both([covered("50"), unused("50")], [(SEPTEMBER, "USD", D(50), D(50), D(1), D(50))])

    def test_a_reservation_nobody_used_is_reported(self) -> None:
        self.check_both([covered("10"), charge(EffectiveCost="10"), unused("900", "RDS")], [(SEPTEMBER, "USD", D(10), D(20), D(1), D(900))])

    def test_on_demand_usage_beside_an_idle_reservation_is_eligible(self) -> None:
        self.check_both([charge(EffectiveCost="30", ServiceName="RDS"), unused("900", "RDS"), covered("10"), charge(EffectiveCost="5", ServiceName="S3")], [(SEPTEMBER, "USD", D(10), D(40), D(1), D(900))])

    def test_currencies_stay_apart(self) -> None:
        rows = [covered("50"), unused("1"), covered("20", BillingCurrency="EUR"), unused("2", BillingCurrency="EUR"), charge(EffectiveCost="20", BillingCurrency="EUR")]
        self.check_both(rows, [(SEPTEMBER, "EUR", D(20), D(40), D(1), D(2)), (SEPTEMBER, "USD", D(50), D(50), D(1), D(1))])

    def test_a_commitment_bought_in_october_makes_no_september_usage_eligible(self) -> None:
        october = {"BillingPeriodStart": "2024-10-01T00:00:00Z"}
        self.check_both(
            [covered("50"), unused("1"), charge(EffectiveCost="30", ServiceName="RDS"), covered("20", "RDS", **october), unused("5", "RDS", **october), charge(EffectiveCost="7", **october)],
            [(SEPTEMBER, "USD", D(50), D(50), D(1), D(1)), (OCTOBER, "USD", D(20), D(20), D(1), D(5))],
        )

    def test_empty_cells_and_a_byte_order_mark_are_read(self) -> None:
        rows = [covered("50"), unused("50"), charge(EffectiveCost="", ListCost="", CommitmentDiscountId="NULL"), charge(EffectiveCost="NULL", ListCost="NULL")]
        self.check_both(rows, [(SEPTEMBER, "USD", D(50), D(50), D(1), D(50))], "utf-8-sig")

    def test_the_microsoft_sample(self) -> None:
        self.copy("ea-cost-focus-1.0-excerpt.csv")
        with self.subTest("python"):
            (period, currency, covered_cost, eligible, rows, cost), = self.by_python()
            self.assertEqual((period, currency, round(covered_cost, 2), round(eligible, 2), rows, cost), ("2024-06-01", "USD", D("100.18"), D("101.23"), D(3), D(0)))
        if DUCKDB:
            with self.subTest("sql"):
                self.assertEqual(self.by_sql(), self.by_python())

    @needs_duckdb
    def test_sql_counts_covered_rows_without_a_list_cost(self) -> None:
        self.write("export.csv", [{**covered("50"), "ListCost": ""}, {**covered("50"), "ListCost": "0"}, covered("50"), charge(EffectiveCost="1")])
        self.assertEqual(self.sql(recipe(COMMITMENTS, "sql", "CommitmentDiscountStatus"))[0]["covered_rows_without_list_cost"], D(2))


class GoogleSpendBasedCommitments(RecipeCase):
    """Google's example rows for a flexible commitment: one hour used in full, one used in part."""

    def fees(self, *extra: dict) -> list[dict]:
        rows = [json.loads(line) for line in (FIXTURES / "google-flex-commitment.jsonl").read_text().splitlines()]
        (self.folder / "rows.jsonl").write_text("".join(json.dumps(row) + "\n" for row in (*rows, *extra)))
        block, replaced = BIGQUERY_TABLE.subn("billing_export", recipe(COMMITMENTS, "sql", "FEE_UTILIZATION_OFFSET"))
        self.assertEqual(replaced, 1)
        return self.sql(block, "CREATE TABLE billing_export AS SELECT *, usage_start_time AS _PARTITIONTIME FROM read_json('rows.jsonl');\n")

    def fee(self, **values: object) -> dict:
        row = json.loads((FIXTURES / "google-flex-commitment.jsonl").read_text().splitlines()[0])
        return {**row, "credits": [], **values}

    @needs_duckdb
    def test_the_offset_over_the_fee_is_the_utilisation(self) -> None:
        (found,) = self.fees()
        self.assertEqual((round(found["fees"], 6), round(found["unused_cost"], 6), round(found["utilisation"], 4)), (D("0.288"), D("0.023007"), D("0.9201")))
        self.assertEqual((found["commitment"], found["currency"]), ("subscriptions/1fd3b130-40f8-4a79-ac6f-5753aaa0ceeb", "USD"))

    @needs_duckdb
    def test_a_fee_row_with_the_offset_is_kept_whatever_its_name(self) -> None:
        offset = [{"name": None, "amount": -6.0, "full_name": None, "id": None, "type": "FEE_UTILIZATION_OFFSET"}]
        found = self.fees(self.fee(subscription={"instance_id": "subscriptions/renamed"}, sku={"id": "x", "description": "Commitment - dollar based v1: GCE for 1 year"}, cost=8.0, credits=offset))
        renamed = [(row["fees"], row["unused_cost"], row["utilisation"]) for row in found if row["commitment"] == "subscriptions/renamed"]
        self.assertEqual(renamed, [(D(8), D(2), D("0.75"))])

    @needs_duckdb
    def test_a_commitment_never_used_is_all_unused(self) -> None:
        found = self.fees(self.fee(subscription={"instance_id": "subscriptions/idle"}, cost=5.0, currency="EUR"))
        idle = next(row for row in found if row["commitment"] == "subscriptions/idle")
        self.assertEqual((idle["currency"], idle["fees"], idle["unused_cost"], idle["utilisation"]), ("EUR", D(5), D(5), D(0)))

    @needs_duckdb
    def test_a_resource_based_fee_and_usage_under_a_legacy_credit_are_no_fee_of_this_model(self) -> None:
        legacy = [{"name": None, "amount": -1.0, "full_name": None, "id": None, "type": "COMMITTED_USAGE_DISCOUNT_DOLLAR_BASE"}]
        found = self.fees(self.fee(sku={"id": "x", "description": "Commitment v1: E2 Core"}, cost=9.0), self.fee(credits=legacy, cost=9.0))
        self.assertEqual([round(row["fees"], 6) for row in found], [D("0.288")])


class AiSpend(RecipeCase):
    COLUMNS = ("provider", "day", "source", "model", "token_type", "service_tier", "workspace_or_project", "key_id", "quantity", "cost", "currency")

    def row(self, provider: str, cost: str, currency: str = "USD", model: str = "m", source: str = "cost") -> dict[str, str]:
        return {**dict.fromkeys(self.COLUMNS, ""), "provider": provider, "day": "2026-11-01", "source": source, "model": model, "token_type": "output_tokens", "cost": cost, "currency": currency}

    ROWS = (("anthropic", "0.0000004"), ("anthropic", "0.0000004"), ("anthropic", "2", "EUR"), ("anthropic", "", "USD"), ("anthropic", "", "", "m", "usage"))

    @needs_duckdb
    def test_sql_keeps_currencies_apart_and_every_digit(self) -> None:
        self.write("anthropic.csv", [self.row(*values) for values in self.ROWS])
        found = sorted((r["currency"], r["cost"]) for r in self.sql(recipe(AI, "sql", "read_csv")))
        self.assertEqual(found, [("EUR", D(2)), ("USD", D("0.0000008"))])

    def test_python_keeps_currencies_apart_and_reads_a_byte_order_mark(self) -> None:
        self.write("anthropic.csv", [self.row(*values) for values in self.ROWS], "utf-8-sig")
        self.write("openai.csv", [self.row("openai", "1.5"), self.row("openai", "0.5", "USD", "")])
        lines = self.python(recipe(AI, "python", "openai.csv"))
        self.assertEqual(sorted(line for line in lines if "total" not in line), [
            "anthropic,m,output_tokens,EUR,2", "anthropic,m,output_tokens,USD,8E-7", "openai,m,output_tokens,USD,1.5",
        ])
        self.assertEqual(sorted(line for line in lines if "total" in line), [
            "anthropic,EUR,total,2,by model,2,difference,0", "anthropic,USD,total,8E-7,by model,8E-7,difference,0E-7", "openai,USD,total,2.0,by model,1.5,difference,0.5",
        ])

    @needs_duckdb
    def test_sql_and_python_agree_on_the_exported_file(self) -> None:
        self.copy("ai-usage.csv", "anthropic.csv")
        rows = {(r["provider"], r["model"], r["token_type"], r["currency"]): r["cost"] for r in self.sql(recipe(AI, "sql", "read_csv")) if r["model"]}
        self.write("openai.csv", [self.row("openai", "", source="usage")])
        lines = [line.split(",") for line in self.python(recipe(AI, "python", "openai.csv")) if "total" not in line]
        self.assertEqual({tuple(cells[:-1]): D(cells[-1]) for cells in lines}, rows)
        self.assertEqual(sum(rows.values()), D("145.75"))


class MissingDuckdb(unittest.TestCase):
    """This file run as a command where no `duckdb` is on the PATH, on the one case that needs neither."""

    def run_without_duckdb(self, **env: str) -> subprocess.CompletedProcess[str]:
        with tempfile.TemporaryDirectory() as empty:
            return subprocess.run([sys.executable, __file__, "PublishedRecipes.test_every_published_recipe_has_a_case"],
                                  env={"PATH": empty, **env}, capture_output=True, text=True, timeout=60, check=False)

    def test_ci_fails(self) -> None:
        for env, prefix in (({"CI": "true"}, ""), ({"CI": "true", "GITHUB_ACTIONS": "true"}, "::error::")):
            with self.subTest(env):
                done = self.run_without_duckdb(**env)
                self.assertEqual(done.returncode, 1, done.stderr)
                self.assertTrue(done.stderr.startswith(f"{prefix}test_recipes: duckdb is not on the PATH"), done.stderr)
                self.assertNotIn("Ran 1 test", done.stderr)

    def test_a_workstation_runs_the_rest(self) -> None:
        for env in ({}, {"CI": ""}):
            with self.subTest(env):
                done = self.run_without_duckdb(**env)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertIn("no SQL recipe was run", done.stderr)
                self.assertIn("Ran 1 test", done.stderr)


if __name__ == "__main__":
    if not DUCKDB:
        if os.environ.get("CI"):
            prefix = "::error::" if os.environ.get("GITHUB_ACTIONS") else ""
            sys.exit(f"{prefix}test_recipes: duckdb is not on the PATH, so no SQL recipe can be run; install the release the CI image pins")
        print("test_recipes: duckdb is not on the PATH, so no SQL recipe was run, only the Python ones", file=sys.stderr)
    unittest.main()
