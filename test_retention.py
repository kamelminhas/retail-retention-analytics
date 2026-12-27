"""Checks for the bundled snapshot and the transaction-level SQL. Standard library only."""

import csv
import json
import sqlite3
import unittest
from pathlib import Path
from datetime import date, timedelta

ROOT = Path(__file__).resolve().parent
ROWS = list(csv.DictReader((ROOT / "cohorts.csv").read_text().splitlines()))
BI = ROOT / "PowerBI"
REPORT = BI / "Retention.Report" / "definition" / "pages"
MODEL = json.loads((BI / "Retention.SemanticModel" / "model.bim").read_text())["model"][
    "tables"
][0]


def sql(rows):
    views, query = (ROOT / "cohorts.sql").read_text().split("-- Cohort export")
    with sqlite3.connect(":memory:") as conn:
        conn.row_factory = sqlite3.Row
        conn.execute(
            "CREATE TABLE sales(id INTEGER,day TEXT,units INTEGER,cents INTEGER)"
        )
        conn.executemany(
            "INSERT INTO sales VALUES (?,?,?,?)",
            [
                (i, (date(1997, 1, 1) + timedelta(days=t)).isoformat(), u, s)
                for i, t, u, s in rows
            ],
        )
        conn.executescript(views)
        return [dict(r) for r in conn.execute(query)]


class CohortTests(unittest.TestCase):
    def test_single_visit(self):
        (row,) = sql([(1, 0, 1, 1000), (1, 0, 2, 1200)])
        self.assertEqual(row["Basket"], "3+ CDs")
        self.assertEqual(
            (row["Acquired"], row["Eligible31"], row["RepeatCents90"]), (1, 1, 0)
        )

    def test_early_buyer_cannot_reenter(self):
        (row,) = sql([(1, 0, 1, 500), (1, 30, 1, 1200), (1, 31, 1, 700)])
        self.assertEqual(
            (row["Eligible31"], row["LateBuyers"], row["LateCents"]), (0, 0, 0)
        )
        self.assertEqual(row["RepeatCents90"], 1900)

    def test_window_boundaries_and_distinct_customers(self):
        (row,) = sql(
            [
                (1, 0, 1, 300),
                (1, 31, 1, 400),
                (1, 90, 1, 100),
                (2, 0, 1, 400),
                (2, 91, 5, 2000),
                (3, 0, 1, 100),
                (3, 90, 1, 300),
            ]
        )
        self.assertEqual(
            (row["Eligible31"], row["LateBuyers"], row["LateCents"]), (3, 2, 800)
        )

    def test_snapshot(self):
        self.assertEqual(len({(r["Cohort"], r["Basket"]) for r in ROWS}), 9)
        for r in ROWS:
            self.assertEqual(
                int(r["Acquired"]), int(r["Eligible31"]) + int(r["Buyers30"])
            )
            self.assertEqual(
                int(r["Buyers90"]), int(r["LateBuyers"]) + int(r["Buyers30"])
            )
        self.assertEqual(
            [
                sum(int(r[k]) for r in ROWS)
                for k in (
                    "Acquired",
                    "Buyers30",
                    "Buyers90",
                    "Eligible31",
                    "LateBuyers",
                    "LateCents",
                )
            ],
            [23570, 4115, 6887, 19455, 2772, 13523783],
        )

    def test_embedded_values(self):
        html = (ROOT / "index.html").read_text()
        embedded = json.loads(html.split('id="cohorts">')[1].split("</script>")[0])
        self.assertEqual([{k: str(v) for k, v in r.items()} for r in embedded], ROWS)
        source = MODEL["partitions"][0]["source"]["expression"]
        self.assertEqual([c["name"] for c in MODEL["columns"]], list(ROWS[0]))
        self.assertEqual(len(source[1:-1]), len(ROWS))
        for line, row in zip(source[1:-1], embedded):
            self.assertEqual(
                json.loads("[" + line.strip(",{}") + "]"), list(row.values())
            )

    def test_power_bi_bindings(self):
        valid = {
            t: {x["name"] for x in MODEL[t.lower() + "s"]}
            for t in ["Measure", "Column"]
        }
        pages = json.loads((REPORT / "pages.json").read_text())["pageOrder"]
        self.assertEqual(len(set(pages)), 2)
        for name in pages:
            page = REPORT / name
            self.assertEqual(json.loads((page / "page.json").read_text())["name"], name)
            visuals = list(page.rglob("visual.json"))
            self.assertEqual(len(visuals), 4)
            for v in visuals:
                states = json.loads(v.read_text())["visual"]["query"]["queryState"]
                for state in states.values():
                    for projection in state["projections"]:
                        for kind, field in projection["field"].items():
                            self.assertEqual(
                                field["Expression"]["SourceRef"]["Entity"],
                                MODEL["name"],
                            )
                            self.assertIn(field["Property"], valid[kind])


if __name__ == "__main__":
    unittest.main()
