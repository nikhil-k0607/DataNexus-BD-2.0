import { chromium } from "playwright";
import { mkdir } from "node:fs/promises";

const directory = "../docs/screenshots";

await mkdir(directory, { recursive: true });

const browser = await chromium.launch({
    headless: true,
});

const page = await browser.newPage({
    viewport: {
        width: 1920,
        height: 1080,
    },
    deviceScaleFactor: 1,
});

const pages = [
    ["/", "overview", "Market Intelligence Overview"],
    ["/stocks", "stocks", "Stock Intelligence"],
    ["/energy", "energy", "Renewable Energy Intelligence"],
    ["/esg", "esg", "ESG Intelligence"],
    ["/forecasting", "forecasting", "ML Forecasting"],
    ["/anomalies", "anomalies", "Financial Anomaly Detection"],
    ["/pipeline", "pipeline", "Pipeline Monitor"],
];

try {
    for (const [route, name, heading] of pages) {

        console.log(`Capturing ${name}...`);

        await page.goto(
            `http://localhost:3000${route}`,
            { waitUntil: "networkidle" }
        );

        await page.getByRole("heading", {
            name: heading,
            exact: true,
        }).waitFor({ state: "visible" });

        await page.locator(".kpi-card")
            .first()
            .waitFor({ state: "visible" });

        if (await page.locator(".error-panel").count()) {
            throw new Error(`Dashboard error: ${name}`);
        }

        await page.waitForTimeout(1500);

        await page.screenshot({
            path: `${directory}/${name}.png`,
            fullPage: true,
            animations: "disabled",
        });

        console.log(`Saved ${name}.png`);
    }

    console.log("All seven screenshots captured successfully.");

} finally {
    await browser.close();
}
