import { test, expect } from "@playwright/test";

test("FastAPI is healthy", async ({ request }) => {

    const response = await request.get(
        "http://127.0.0.1:8000/api/health"
    );

    expect(response.ok()).toBeTruthy();

    const data = await response.json();

    expect(data.status).toBe("healthy");
    expect(data.available_datasets).toBe(14);
});


test("overview dashboard loads actual analytics", async ({ page }) => {

    await page.goto("/");

    await expect(
        page.getByRole("heading", {
            name: "Market Intelligence Overview",
        })
    ).toBeVisible();

    await expect(
        page.getByText("Total source records", {
            exact: true,
        })
    ).toBeVisible();

    await expect(
        page.getByRole("heading", {
            name: "Dataset Distribution",
        })
    ).toBeVisible();
});


const pages = [
    ["/stocks", "Stock Intelligence"],
    ["/energy", "Renewable Energy Intelligence"],
    ["/esg", "ESG Intelligence"],
    ["/forecasting", "ML Forecasting"],
    ["/anomalies", "Financial Anomaly Detection"],
    ["/pipeline", "Pipeline Monitor"],
];


for (const [path, heading] of pages) {

    test(`${heading} page loads`, async ({ page }) => {

        await page.goto(path);

        await expect(
            page.getByRole("heading", {
                name: heading,
                exact: true,
            })
        ).toBeVisible();

        await expect(
            page.locator(".kpi-card").first()
        ).toBeVisible();

        await expect(
            page.locator(".error-panel")
        ).toHaveCount(0);
    });
}


test("stock company selection works", async ({ page }) => {

    await page.goto("/stocks");

    await expect(
        page.getByRole("heading", {
            name: "NVIDIA — Price History",
        })
    ).toBeVisible();

    await page.locator("select").first().selectOption("AMD");

    await expect(
        page.getByRole("heading", {
            name: "Advanced Micro Devices — Price History",
        })
    ).toBeVisible();
});


test("energy country selection works", async ({ page }) => {

    await page.goto("/energy");

    await page.getByLabel("Select country").selectOption("India");

    await expect(
        page.getByRole("heading", {
            name: "India — Historical Generation",
        })
    ).toBeVisible();
});


test("forecasting tabs work", async ({ page }) => {

    await page.goto("/forecasting");

    await page.getByRole("button", {
        name: "Energy Forecasting",
    }).click();

    await expect(
        page.getByLabel("Select country")
    ).toBeVisible();

    await page.getByRole("button", {
        name: "Stock Forecasting",
    }).click();

    await expect(
        page.getByLabel("Select stock")
    ).toBeVisible();
});


test("anomaly company selection works", async ({ page }) => {

    await page.goto("/anomalies");

    await page.getByLabel("Select company").selectOption("NVDA");

    await expect(
        page.getByRole("heading", {
            name: "NVDA — Historical Price & Anomalies",
        })
    ).toBeVisible();
});


test("pipeline displays dataset inventory", async ({ page }) => {

    await page.goto("/pipeline");

    await expect(
        page.getByRole("heading", {
            name: "Analytics Dataset Inventory",
        })
    ).toBeVisible();

    await expect(
        page.getByRole("table").locator("tbody tr")
    ).toHaveCount(14);
});


test("sidebar navigation works", async ({ page }) => {

    await page.goto("/");

    await page.getByRole("link", {
        name: "ESG Intelligence",
    }).click();

    await expect(page).toHaveURL(/\/esg$/);

    await expect(
        page.getByRole("heading", {
            name: "ESG Intelligence",
        })
    ).toBeVisible();
});


test("unknown route displays 404 page", async ({ page }) => {

    await page.goto("/unknown-page");

    await expect(
        page.getByRole("heading", {
            name: "404 — Page Not Found",
        })
    ).toBeVisible();
});
