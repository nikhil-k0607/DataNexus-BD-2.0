import { useEffect, useState } from "react";

import {
    Activity,
    AlertTriangle,
    Percent,
    BrainCircuit,
} from "lucide-react";

import {
    ResponsiveContainer,
    ComposedChart,
    LineChart,
    Line,
    Scatter,
    BarChart,
    Bar,
    Cell,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    Legend,
    ReferenceLine,
} from "recharts";

import KpiCard from "../components/KpiCard";
import { getDataset } from "../services/api";

const tooltipStyle = {
    backgroundColor: "#111c2e",
    border: "1px solid #26354a",
    borderRadius: "8px",
    color: "#f1f5f9",
};

const format = (value, digits = 2) =>
    value == null
        ? "—"
        : Number(value).toFixed(digits);

export default function Anomalies() {

    const [records, setRecords] = useState([]);
    const [summaries, setSummaries] = useState([]);

    const [symbol, setSymbol] = useState("INTC");
    const [anomaliesOnly, setAnomaliesOnly] = useState(true);
    const [sortBy, setSortBy] = useState("score");

    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    useEffect(() => {

        let cancelled = false;

        async function loadAnomalies() {

            try {

                const [observations, summary] =
                    await Promise.all([
                        getDataset("anomalies", {
                            limit: 10000,
                        }),
                        getDataset("anomaly_summary", {
                            limit: 100,
                        }),
                    ]);

                if (cancelled) return;

                setRecords(observations.data);

                const ranked = [...summary.data].sort(
                    (a, b) =>
                        b.anomaly_rate_pct -
                        a.anomaly_rate_pct
                );

                setSummaries(ranked);

                if (ranked.length) {
                    setSymbol(ranked[0].symbol);
                }

            } catch (err) {

                if (!cancelled) {
                    setError(err.message);
                }

            } finally {

                if (!cancelled) {
                    setLoading(false);
                }
            }
        }

        loadAnomalies();

        return () => {
            cancelled = true;
        };

    }, []);

    const totalEvaluated = summaries.reduce(
        (sum, row) => sum + row.test_records,
        0
    );

    const totalAnomalies = summaries.reduce(
        (sum, row) => sum + row.anomaly_count,
        0
    );

    const anomalyRate = totalEvaluated
        ? totalAnomalies / totalEvaluated * 100
        : null;

    const companyRecords = records
        .filter(row => row.symbol === symbol)
        .map(row => ({
            ...row,

            date: String(row.date).slice(0, 10),

            anomaly_price: row.is_anomaly
                ? row.adjusted_close
                : null,

            return_pct:
                row.daily_return == null
                    ? null
                    : row.daily_return * 100,

            volatility_pct:
                row.volatility_20 == null
                    ? null
                    : row.volatility_20 * 100,

        }))
        .sort((a, b) =>
            a.date.localeCompare(b.date)
        );

    const selectedSummary = summaries.find(
        row => row.symbol === symbol
    );

    const companyAnomalies = companyRecords.filter(
        row => row.is_anomaly
    );

    const tableRecords = companyRecords
        .filter(row =>
            !anomaliesOnly || row.is_anomaly
        )
        .sort((a, b) =>
            sortBy === "score"
                ? b.anomaly_score - a.anomaly_score
                : b.date.localeCompare(a.date)
        );

    if (loading) {
        return (
            <div className="loading">
                Loading financial anomaly analytics...
            </div>
        );
    }

    if (error) {
        return (
            <div className="error-panel">{error}</div>
        );
    }

    return (

        <div className="page">

            <div className="page-heading">

                <div>

                    <div className="eyebrow">
                        DATANEXUS / ANOMALY INTELLIGENCE
                    </div>

                    <h1>Financial Anomaly Detection</h1>

                    <p>
                        Unsupervised machine learning for
                        unusual financial market observations.
                    </p>

                </div>

                <div className="filter-group">

                    <select
                        value={symbol}
                        aria-label="Select company"
                        onChange={e => setSymbol(e.target.value)}
                    >
                        {summaries.map(row => (
                            <option
                                key={row.symbol}
                                value={row.symbol}
                            >
                                {row.symbol}
                            </option>
                        ))}
                    </select>

                </div>

            </div>

            <div className="information-banner">
                Isolation Forest detects unusual statistical
                behaviour. Flagged observations do not necessarily
                indicate fraud, manipulation or incorrect data.
                Results are based on historical test observations.
            </div>

            <section className="kpi-grid four-columns">

                <KpiCard
                    title="Evaluated observations"
                    value={totalEvaluated}
                    icon={Activity}
                    color="#38bdf8"
                    description="All companies"
                />

                <KpiCard
                    title="Detected anomalies"
                    value={totalAnomalies}
                    icon={AlertTriangle}
                    color="#f87171"
                    description="Historical test observations"
                />

                <KpiCard
                    title="Overall anomaly rate"
                    value={
                        anomalyRate == null
                            ? "—"
                            : `${format(anomalyRate)}%`
                    }
                    icon={Percent}
                    color="#f59e0b"
                    description="Across all evaluated records"
                />

                <KpiCard
                    title="Company models"
                    value={summaries.length}
                    icon={BrainCircuit}
                    color="#a78bfa"
                    description="Individual Isolation Forest models"
                />

            </section>

            <article className="chart-card analytics-panel">

                <h2>{symbol} — Historical Price & Anomalies</h2>

                <p>
                    {selectedSummary?.anomaly_count ?? 0}
                    {" detected anomalies across "}
                    {selectedSummary?.test_records ?? 0}
                    {" test observations"}
                </p>

                <ResponsiveContainer width="100%" height={420}>

                    <ComposedChart data={companyRecords}>

                        <CartesianGrid
                            stroke="#26354a"
                            strokeDasharray="3 3"
                        />

                        <XAxis
                            dataKey="date"
                            stroke="#94a3b8"
                            minTickGap={50}
                        />

                        <YAxis
                            stroke="#94a3b8"
                            domain={["auto", "auto"]}
                        />

                        <Tooltip contentStyle={tooltipStyle} />

                        <Legend />

                        <Line
                            dataKey="adjusted_close"
                            name="Adjusted close (USD)"
                            stroke="#38bdf8"
                            strokeWidth={2}
                            dot={false}
                        />

                        <Scatter
                            dataKey="anomaly_price"
                            name="Detected anomaly"
                            fill="#f87171"
                        />

                    </ComposedChart>

                </ResponsiveContainer>

            </article>

            <section className="chart-grid equal-columns">

                <article className="chart-card">

                    <h2>Company Anomaly Rates</h2>
                    <p>Historical out-of-sample detection rate</p>

                    <ResponsiveContainer width="100%" height={340}>

                        <BarChart data={summaries}>

                            <CartesianGrid
                                stroke="#26354a"
                                strokeDasharray="3 3"
                            />

                            <XAxis
                                dataKey="symbol"
                                stroke="#94a3b8"
                            />

                            <YAxis
                                unit="%"
                                stroke="#94a3b8"
                            />

                            <Tooltip
                                contentStyle={tooltipStyle}
                                formatter={v => `${format(v)}%`}
                            />

                            <Bar
                                dataKey="anomaly_rate_pct"
                                name="Anomaly rate"
                                radius={[4, 4, 0, 0]}
                            >

                                {summaries.map(row => (
                                    <Cell
                                        key={row.symbol}
                                        fill={
                                            row.symbol === symbol
                                                ? "#f87171"
                                                : "#38bdf8"
                                        }
                                    />
                                ))}

                            </Bar>

                        </BarChart>

                    </ResponsiveContainer>

                </article>

                <article className="chart-card">

                    <h2>{symbol} — Anomaly Score</h2>

                    <p>
                        Positive scores indicate observations
                        beyond the model's anomaly threshold.
                    </p>

                    <ResponsiveContainer width="100%" height={340}>

                        <LineChart data={companyRecords}>

                            <CartesianGrid
                                stroke="#26354a"
                                strokeDasharray="3 3"
                            />

                            <XAxis
                                dataKey="date"
                                stroke="#94a3b8"
                                minTickGap={50}
                            />

                            <YAxis stroke="#94a3b8" />

                            <Tooltip contentStyle={tooltipStyle} />

                            <ReferenceLine
                                y={0}
                                stroke="#f87171"
                                strokeDasharray="5 5"
                            />

                            <Line
                                dataKey="anomaly_score"
                                name="Anomaly score"
                                stroke="#a78bfa"
                                strokeWidth={1.5}
                                dot={false}
                            />

                        </LineChart>

                    </ResponsiveContainer>

                </article>

            </section>

            <article className="chart-card analytics-panel">

                <h2>Company-Level Model Summary</h2>

                <p>
                    Separate Isolation Forest models
                    for each semiconductor company.
                </p>

                <div className="table-wrapper">

                    <table>

                        <thead>
                            <tr>
                                <th>Company</th>
                                <th>Training records</th>
                                <th>Test records</th>
                                <th>Anomalies</th>
                                <th>Anomaly rate</th>
                            </tr>
                        </thead>

                        <tbody>

                            {summaries.map(row => (

                                <tr
                                    key={row.symbol}
                                    onClick={() =>
                                        setSymbol(row.symbol)
                                    }
                                    className={
                                        row.symbol === symbol
                                            ? "selected-row"
                                            : "clickable-row"
                                    }
                                >

                                    <td>{row.symbol}</td>

                                    <td>{row.training_records}</td>

                                    <td>{row.test_records}</td>

                                    <td>{row.anomaly_count}</td>

                                    <td>
                                        {format(row.anomaly_rate_pct)}%
                                    </td>

                                </tr>

                            ))}

                        </tbody>

                    </table>

                </div>

            </article>

            <article className="chart-card">

                <div className="page-heading">

                    <div>
                        <h2>{symbol} — Observation Explorer</h2>

                        <p>
                            {companyAnomalies.length}
                            {" flagged observations"}
                        </p>
                    </div>

                    <div className="filter-group">

                        <select
                            value={
                                anomaliesOnly ? "anomalies" : "all"
                            }
                            onChange={e =>
                                setAnomaliesOnly(
                                    e.target.value === "anomalies"
                                )
                            }
                        >
                            <option value="anomalies">
                                Anomalies only
                            </option>

                            <option value="all">
                                All observations
                            </option>
                        </select>

                        <select
                            value={sortBy}
                            onChange={e =>
                                setSortBy(e.target.value)
                            }
                        >
                            <option value="score">
                                Highest anomaly score
                            </option>

                            <option value="date">
                                Most recent first
                            </option>
                        </select>

                    </div>

                </div>

                <div className="table-wrapper esg-table">

                    <table>

                        <thead>
                            <tr>
                                <th>Date</th>
                                <th>Adjusted close</th>
                                <th>Daily return</th>
                                <th>20-day volatility</th>
                                <th>Anomaly score</th>
                                <th>Status</th>
                            </tr>
                        </thead>

                        <tbody>

                            {tableRecords.map(row => (

                                <tr key={`${row.symbol}-${row.date}`}>

                                    <td>{row.date}</td>

                                    <td>
                                        ${format(row.adjusted_close)}
                                    </td>

                                    <td className={
                                        row.return_pct >= 0
                                            ? "positive"
                                            : "negative"
                                    }>
                                        {format(row.return_pct)}%
                                    </td>

                                    <td>
                                        {format(row.volatility_pct)}%
                                    </td>

                                    <td>
                                        {format(row.anomaly_score, 4)}
                                    </td>

                                    <td>
                                        <span className={
                                            row.is_anomaly
                                                ? "anomaly-label"
                                                : "normal-label"
                                        }>
                                            {row.is_anomaly
                                                ? "Anomaly"
                                                : "Normal"}
                                        </span>
                                    </td>

                                </tr>

                            ))}

                        </tbody>

                    </table>

                    {!tableRecords.length && (
                        <p className="muted">
                            No matching observations.
                        </p>
                    )}

                </div>

            </article>

            <p className="muted">
                Algorithm: Isolation Forest.
                Training contamination: 3%.
                Features: 13 financial indicators.
                Evaluation: chronological 80/20 split
                for each company.
            </p>

        </div>

    );
}
