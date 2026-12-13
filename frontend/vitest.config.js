import { defineConfig } from "vitest/config";
import react from "@vitejs/plugin-react";

export default defineConfig({
    plugins: [react()],

    test: {
        environment: "jsdom",
        globals: true,
        setupFiles: ["./src/tests/setup.js"],
        include: ["src/tests/**/*.test.{js,jsx}"],

        coverage: {
            provider: "v8",
            reporter: ["text", "html"],
            include: [
                "src/components/KpiCard.jsx",
                "src/components/Sidebar.jsx",
                "src/services/api.js",
            ],
        },
    },
});
