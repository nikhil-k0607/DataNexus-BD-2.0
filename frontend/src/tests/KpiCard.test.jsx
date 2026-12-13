import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";

import KpiCard from "../components/KpiCard";

describe("KpiCard", () => {

    it("renders the title", () => {
        render(
            <KpiCard title="Total records" value={25412} />
        );

        expect(
            screen.getByText("Total records")
        ).toBeInTheDocument();
    });

    it("formats numeric values", () => {
        render(
            <KpiCard title="Records" value={25412} />
        );

        expect(
            screen.getByText("25,412")
        ).toBeInTheDocument();
    });

    it("renders string values", () => {
        render(
            <KpiCard title="Status" value="Healthy" />
        );

        expect(
            screen.getByText("Healthy")
        ).toBeInTheDocument();
    });

    it("renders the description", () => {
        render(
            <KpiCard
                title="Records"
                value={100}
                description="Historical observations"
            />
        );

        expect(
            screen.getByText("Historical observations")
        ).toBeInTheDocument();
    });

    it("handles missing values", () => {
        render(
            <KpiCard title="Missing" value={null} />
        );

        expect(
            screen.getByText("—")
        ).toBeInTheDocument();
    });

    it("displays zero correctly", () => {
        render(
            <KpiCard title="Errors" value={0} />
        );

        expect(
            screen.getByText("0")
        ).toBeInTheDocument();
    });

});
