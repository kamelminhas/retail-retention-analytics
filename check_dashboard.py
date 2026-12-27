"""Browser checks. Install Playwright and Chromium, then run this file."""

import os, csv
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
rows = list(csv.DictReader((ROOT / "cohorts.csv").read_text().splitlines()))
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM_PATH"))
    errors = []
    for width in (1280, 375):
        page = browser.new_page(viewport={"width": width, "height": 900})
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto((ROOT / "index.html").as_uri())
        assert page.locator("#net").inner_text() == "$89.13"
        assert page.locator(".sim").all_inner_texts() == [
            "-$106.94",
            "-$137.20",
            "$89.13",
        ]
        assert "2.64" in page.locator("#threshold").inner_text()
        if width == 1280 and os.getenv("SAVE_PREVIEW"):
            page.screenshot(path=str(ROOT / "preview.png"), full_page=True)
        for month in ["", "1997-01", "1997-02", "1997-03"]:
            page.select_option("#month", value=month)
            for i, basket in enumerate(["1 CD", "2 CDs", "3+ CDs"]):
                page.locator("#baskets button").nth(i).click()
                selected = [
                    r
                    for r in rows
                    if r["Basket"] == basket and r["Cohort"].startswith(month)
                ]
                eligible, buyers, cents = [
                    sum(int(r[k]) for r in selected)
                    for k in ["Eligible31", "LateBuyers", "LateCents"]
                ]
                expected = (
                    30 * (cents / 100 / buyers) * 0.40
                    - (1000 * buyers / eligible + 30) * 3
                    - 100
                )
                actual = float(
                    page.locator("#net").inner_text().replace("$", "").replace(",", "")
                )
                assert abs(actual - expected) < 0.0051, (actual, expected)
                assert (
                    page.locator(".metrics strong").first.inner_text()
                    == f"{eligible:,}"
                )
                assert page.evaluate(
                    "document.documentElement.scrollWidth <= innerWidth"
                )
        page.locator("#margin").press("Home")
        page.locator("#discount").press("End")
        assert "No feasible" in page.locator("#threshold").inner_text()
        page.locator("#reset").click()
        assert page.input_value("#margin") == "40"
        page.locator("#lift").press("Home")
        assert page.locator("#net").inner_text().startswith("-")
        page.close()
    browser.close()
    assert not errors, errors
    print(
        "24 scenarios matched the CSV. Reset and loss cases passed on desktop and mobile."
    )
