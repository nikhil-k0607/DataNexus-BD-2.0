import { useEffect, useState } from "react";

import {
    Database,
    Building2,
    Globe2,
    Leaf,
    Activity,
    Layers3,
    RefreshCw,
} from "lucide-react";

import {
    ResponsiveContainer,
    BarChart,
    Bar,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    PieChart,
    Pie,
    Cell,
} from "recharts";

import KpiCard from "../components/KpiCard";

import {
    getOverview,
    getDataset,
} from "../services/api";

const COLORS = ["#38bdf8", "#34d399", "#f59e0b"];

const tooltipStyle = {
    backgroundColor: "#111c2e",
    border: "1px solid #26354a",
    borderRadius: "8px",
    color: "#f1f5f9",
};

export default function Overview() {
    const [overview, setOverview] = useState(null);
    const [anomalies, setAnomalies] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    async function loadDashboard() {
        setLoading(true);
        setError("");

        try {
            const [summary, anomalyResponse] =
                await Promise.all([
                    getOverview(),
                    getDataset("anomaly_summary", {
                        limit: 100,
                    }),
                ]);

            setOverview(summary);

            setAnomalies(
                anomalyResponse.data.sort(
                    (a, b) =>
                        b.anomaly_rate_pct -
                        a.anomaly_rate_pct
                )
            );
        } catch (err) {
            setError(
                err.response?.data?.detail ||
                err.message ||
                "Unable to connect to FastAPI."
            );
        } finally {
            setLoading(false);
        }
    }

    useEffect(() => {
        loadDashboard();
    }, []);

    if (loading) {
        return (
            <div className="loading">
                Loading DataNexus analytics...
            </div>
        );
    }

    if (error) {
        return (
            <div className="error-panel">
                <h2>Unable to load dashboard</h2>
                <p>{error}</p>
                <button onClick={loadDashboard}>
                    Retry connection
                </button>
            </div>
        );
    }

    const distribution = [
        {
            name: "Semiconductor",
            value: overview.stock_records,
        },
        {
            name: "Renewable Energy",
            value: overview.energy_records,
        },
        {
            name: "ESG",
            value: overview.esg_records,
        },
    ];

    return (
        <div className="page">
            <div className="page-heading">
                <div>
                    <div className="eyebrow">
                        DATA INTELLIGENCE / OVERVIEW
                    </div>

                    <h1>Market Intelligence Overview</h1>

                    <p>
                        Semiconductor, renewable energy
                        and ESG analytics.
                    </p>
                </div>

                <button
                    className="refresh-button"
                    onClick={loadDashboard}
                >
                    <RefreshCw size={16} />
                    Refresh
                </button>
            </div>

            <section className="kpi-grid">
                <KpiCard
                    title="Total source records"
                    value={overview.total_records}
                    icon={Database}
                    description="Across three datasets"
                />

                <KpiCard
                    title="Semiconductor companies"
                    value={overview.stock_companies}
                    icon={Building2}
                    color="#818cf8"
                    description="Historical equity analytics"
                />

                <KpiCard
                    title="Energy countries"
                    value={overview.energy_countries}
                    icon={Globe2}
                    color="#34d399"
                    description="Renewable electricity generation"
                />

                <KpiCard
                    title="ESG companies"
                    value={overview.esg_companies}
                    icon={Leaf}
                    color="#22c55e"
                    description="Archived ESG risk dataset"
                />

                <KpiCard
                    title="Detected anomalies"
                    value={overview.detected_anomalies}
                    icon={Activity}
                    color="#f87171"
                    description={`${overview.anomaly_rate_pct}% test anomaly rate`}
                />

                <KpiCard
                    title="Gold analytics datasets"
                    value={overview.gold_datasets}
                    icon={Layers3}
                    color="#f59e0b"
                    description="Business-ready analytics"
                />
            </section>

            <section className="chart-grid">
                <article className="chart-card">
                    <h2>Dataset Distribution</h2>
                    <p>Records across business domains</p>

                    <ResponsiveContainer width="100%" height={300}>
                        <PieChart>
                            <Pie
                                data={distribution}
                                dataKey="value"
                                nameKey="name"
                                innerRadius={65}
                                outerRadius={105}
                                paddingAngle={3}
                            >
                                {distribution.map((entry, index) => (
                                    <Cell
                                        key={entry.name}
                                        fill={COLORS[index]}
                                    />
                                ))}
                            </Pie>

                            <Tooltip
                                contentStyle={tooltipStyle}
                                itemStyle={{ color: "#f1f5f9" }}
                            />
                        </PieChart>
                    </ResponsiveContainer>

                    <div className="chart-legend">
                        {distribution.map((entry, i) => (
                            <span key={entry.name}>
                                <i style={{ background: COLORS[i] }} />
                                {entry.name}
                            </span>
                        ))}
                    </div>
                </article>

                <article className="chart-card">
                    <h2>Financial Anomaly Monitoring</h2>
                    <p>Isolation Forest — test anomaly rates</p>

                    <ResponsiveContainer width="100%" height={330}>
                        <BarChart data={anomalies}>
                            <CartesianGrid
                                stroke="#26354a"
                                strokeDasharray="3 3"
                            />

                            <XAxis
                                dataKey="symbol"
                                stroke="#94a3b8"
                            />

                            <YAxis
                                stroke="#94a3b8"
                                unit="%"
                            />

                            <Tooltip
                                contentStyle={tooltipStyle}
                                itemStyle={{ color: "#f1f5f9" }}
                            />

                            <Bar
                                dataKey="anomaly_rate_pct"
                                name="Anomaly rate (%)"
                                radius={[5, 5, 0, 0]}
                            >
                                {anomalies.map((entry) => (
                                    <Cell
                                        key={entry.symbol}
                                        fill={
                                            entry.anomaly_rate_pct > 20
                                                ? "#f87171"
                                                : "#38bdf8"
                                        }
                                    />
                                ))}
                            </Bar>
                        </BarChart>
                    </ResponsiveContainer>
                </article>
            </section>

            <article className="chart-card">
                <h2>Semiconductor Anomaly Summary</h2>
                <p>Historical out-of-sample observations</p>

                <div className="table-wrapper">
                    <table>
                        <thead>
                            <tr>
                                <th>Company</th>
                                <th>Test records</th>
                                <th>Anomalies</th>
                                <th>Anomaly rate</th>
                            </tr>
                        </thead>
                        <tbody>
                            {anomalies.map((row) => (
                                <tr key={row.symbol}>
                                    <td>{row.symbol}</td>
                                    <td>{row.test_records}</td>
                                    <td>{row.anomaly_count}</td>
                                    <td>
                                        {row.anomaly_rate_pct.toFixed(2)}%
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </article>
        </div>
    );
}
