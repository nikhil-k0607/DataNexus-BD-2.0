import {
    describe,
    it,
    expect,
    vi,
    afterEach,
} from "vitest";

import api, {
    getHealth,
    getOverview,
    getDataset,
    getModelMetrics,
    getPipelineStatus,
} from "../services/api";

afterEach(() => {
    vi.restoreAllMocks();
});

describe("DataNexus API service", () => {

    it("retrieves API health", async () => {

        vi.spyOn(api, "get").mockResolvedValue({
            data: { status: "healthy" },
        });

        expect(await getHealth()).toEqual({
            status: "healthy",
        });

        expect(api.get).toHaveBeenCalledWith("/health");
    });

    it("retrieves overview statistics", async () => {

        vi.spyOn(api, "get").mockResolvedValue({
            data: { total_records: 25412 },
        });

        const result = await getOverview();

        expect(result.total_records).toBe(25412);
    });

    it("passes dataset filters correctly", async () => {

        vi.spyOn(api, "get").mockResolvedValue({
            data: {
                total: 1,
                data: [{ symbol: "NVDA" }],
            },
        });

        await getDataset("stocks", {
            symbol: "NVDA",
            limit: 10,
        });

        expect(api.get).toHaveBeenCalledWith(
            "/data/stocks",
            {
                params: {
                    symbol: "NVDA",
                    limit: 10,
                },
            }
        );
    });

    it("retrieves model metrics", async () => {

        vi.spyOn(api, "get").mockResolvedValue({
            data: {
                stock_forecasting: [],
                energy_forecasting: [],
            },
        });

        const result = await getModelMetrics();

        expect(result).toHaveProperty("stock_forecasting");
        expect(result).toHaveProperty("energy_forecasting");
    });

    it("retrieves pipeline status", async () => {

        vi.spyOn(api, "get").mockResolvedValue({
            data: { available_datasets: 14 },
        });

        const result = await getPipelineStatus();

        expect(result.available_datasets).toBe(14);
    });

    it("propagates network errors", async () => {

        vi.spyOn(api, "get").mockRejectedValue(
            new Error("Network Error")
        );

        await expect(getOverview()).rejects.toThrow(
            "Network Error"
        );
    });

});
