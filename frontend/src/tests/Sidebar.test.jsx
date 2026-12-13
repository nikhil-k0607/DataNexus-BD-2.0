import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";

import Sidebar from "../components/Sidebar";

function renderSidebar(path = "/") {
    return render(
        <MemoryRouter initialEntries={[path]}>
            <Sidebar />
        </MemoryRouter>
    );
}

describe("Sidebar", () => {

    it("renders all seven navigation links", () => {

        renderSidebar();

        expect(
            screen.getAllByRole("link")
        ).toHaveLength(7);
    });

    const routes = [
        ["Overview", "/"],
        ["Stock Intelligence", "/stocks"],
        ["Renewable Energy", "/energy"],
        ["ESG Intelligence", "/esg"],
        ["ML Forecasting", "/forecasting"],
        ["Anomaly Detection", "/anomalies"],
        ["Pipeline Monitor", "/pipeline"],
    ];

    it.each(routes)(
        "renders %s navigation correctly",
        (name, path) => {

            renderSidebar();

            expect(
                screen.getByRole("link", { name })
            ).toHaveAttribute("href", path);
        }
    );

    it("highlights the active page", () => {

        renderSidebar("/stocks");

        expect(
            screen.getByRole("link", {
                name: "Stock Intelligence",
            })
        ).toHaveClass("active");
    });

});
