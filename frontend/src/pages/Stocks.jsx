import { useEffect, useState } from "react";

import {
    TrendingUp,
    Activity,
    Shield,
    DollarSign,
} from "lucide-react";

import {
    ResponsiveContainer,
    LineChart,
    Line,
    AreaChart,
    Area,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    Legend,
    ReferenceLine,
} from "recharts";

import KpiCard from "../components/KpiCard";
import { getDataset } from "../services/api";

const COMPANIES = {
    NVDA: "NVIDIA",
    AMD: "Advanced Micro Devices",
    INTC: "Intel",
    TSM: "Taiwan Semiconductor",
    AVGO: "Broadcom",
    QCOM: "Qualcomm",
    ASML: "ASML Holding",
};

const tooltipStyle = {
    backgroundColor: "#111c2e",
    border: "1px solid #26354a",
    borderRadius: "8px",
    color: "#f1f5f9",
};

const format = (value, decimals = 2) =>
    value == null ? "—" : Number(value).toFixed(decimals);

export default function Stocks() {
    const [symbol, setSymbol] = useState("NVDA");
    const [period, setPeriod] = useState("365");
    const [stocks, setStocks] = useState([]);
    const [risk, setRisk] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    useEffect(() => {
        let cancelled = false;

        async function loadStocks() {
            setLoading(true);
            setError("");

            try {
                const [prices, risks] = await Promise.all([
                    getDataset("indicators", {
                        symbol,
                        limit: 10000,
                    }),
                    getDataset("risk", {
                        symbol,
                        limit: 10,
                    }),
                ]);

                if (cancelled) return;

                setStocks(
                    prices.data
                        .map(row => ({
                            ...row,
                            date: row.date.slice(0, 10),
                        }))
                        .sort((a, b) =>
                            a.date.localeCompare(b.date)
                        )
                );

                setRisk(risks.data[0] || null);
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

        loadStocks();

        return () => {
            cancelled = true;
        };
    }, [symbol]);

    const latest = stocks.at(-1);

    const cutoff = latest ? new Date(latest.date) : null;

    if (cutoff && period !== "all") {
        cutoff.setUTCDate(
            cutoff.getUTCDate() - Number(period)
        );
    }

    const visible = stocks.filter(row =>
        period === "all" ||
        !cutoff ||
        new Date(row.date) >= cutoff
    );

    return (
        <div className="page">

            <div className="page-heading">
                <div>
                    <div className="eyebrow">
                        DATANEXUS / FINANCIAL INTELLIGENCE
                    </div>

                    <h1>Stock Intelligence</h1>

                    <p>
                        Historical semiconductor market
                        performance and risk analytics.
                    </p>
                </div>

                <div className="filter-group">
                    <select
                        value={symbol}
                        onChange={e => setSymbol(e.target.value)}
                    >
                        {Object.entries(COMPANIES).map(
                            ([ticker, company]) => (
                                <option
                                    key={ticker}
                                    value={ticker}
                                >
                                    {ticker} — {company}
                                </option>
                            )
                        )}
                    </select>

                    <select
                        value={period}
                        onChange={e => setPeriod(e.target.value)}
                    >
                        <option value="30">1 Month</option>
                        <option value="90">3 Months</option>
                        <option value="180">6 Months</option>
                        <option value="365">1 Year</option>
                        <option value="all">All History</option>
                    </select>
                </div>
            </div>

            {loading ? (
                <div className="loading">
                    Loading stock analytics...
                </div>
            ) : error ? (
                <div className="error-panel">{error}</div>
            ) : !latest ? (
                <div className="error-panel">
                    No records available for {symbol}.
                </div>
            ) : (
                <>

                    <section className="kpi-grid four-columns">

                        <KpiCard
                            title="Latest adjusted close"
                            value={`$${format(latest.adjusted_close)}`}
                            icon={DollarSign}
                            description={`As of ${latest.date}`}
                        />

                        <KpiCard
                            title="Daily return"
                            value={`${format(latest.daily_return_pct)}%`}
                            icon={TrendingUp}
                            color={
                                latest.daily_return >= 0
                                    ? "#34d399"
                                    : "#f87171"
                            }
                            description="Latest trading session"
                        />

                        <KpiCard
                            title="Annualized volatility"
                            value={
                                risk
                                    ? `${format(risk.annualized_volatility * 100)}%`
                                    : "—"
                            }
                            icon={Activity}
                            color="#f59e0b"
                            description="Full historical period"
                        />

                        <KpiCard
                            title="Sharpe ratio"
                            value={format(risk?.sharpe_ratio)}
                            icon={Shield}
                            color="#818cf8"
                            description="Assuming zero risk-free rate"
                        />

                    </section>

                    <article className="chart-card analytics-panel">
                        <h2>{COMPANIES[symbol]} — Price History</h2>
                        <p>
                            Adjusted closing price and moving
                            averages in USD
                        </p>

                        <ResponsiveContainer width="100%" height={420}>
                            <LineChart data={visible}>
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
                                    name="Adjusted close"
                                    stroke="#38bdf8"
                                    strokeWidth={2}
                                    dot={false}
                                />

                                <Line
                                    dataKey="sma_20"
                                    name="SMA 20"
                                    stroke="#34d399"
                                    dot={false}
                                />

                                <Line
                                    dataKey="sma_50"
                                    name="SMA 50"
                                    stroke="#f59e0b"
                                    dot={false}
                                />

                                <Line
                                    dataKey="sma_200"
                                    name="SMA 200"
                                    stroke="#a78bfa"
                                    dot={false}
                                />

                            </LineChart>
                        </ResponsiveContainer>
                    </article>

                    <section className="chart-grid equal-columns">

                        <article className="chart-card">
                            <h2>Daily Returns</h2>
                            <p>Adjusted price percentage change</p>

                            <ResponsiveContainer width="100%" height={280}>
                                <AreaChart data={visible}>
                                    <CartesianGrid
                                        stroke="#26354a"
                                        strokeDasharray="3 3"
                                    />
                                    <XAxis
                                        dataKey="date"
                                        minTickGap={50}
                                        stroke="#94a3b8"
                                    />
                                    <YAxis
                                        unit="%"
                                        stroke="#94a3b8"
                                    />
                                    <Tooltip contentStyle={tooltipStyle} />
                                    <ReferenceLine
                                        y={0}
                                        stroke="#64748b"
                                    />
                                    <Area
                                        dataKey="daily_return_pct"
                                        name="Daily return (%)"
                                        stroke="#38bdf8"
                                        fill="#38bdf820"
                                    />
                                </AreaChart>
                            </ResponsiveContainer>
                        </article>

                        <article className="chart-card">
                            <h2>Relative Strength Index</h2>
                            <p>14-session simple-average RSI</p>

                            <ResponsiveContainer width="100%" height={280}>
                                <LineChart data={visible}>
                                    <CartesianGrid
                                        stroke="#26354a"
                                        strokeDasharray="3 3"
                                    />
                                    <XAxis
                                        dataKey="date"
                                        minTickGap={50}
                                        stroke="#94a3b8"
                                    />
                                    <YAxis
                                        domain={[0, 100]}
                                        stroke="#94a3b8"
                                    />
                                    <Tooltip contentStyle={tooltipStyle} />

                                    <ReferenceLine
                                        y={70}
                                        stroke="#f87171"
                                        strokeDasharray="5 5"
                                    />

                                    <ReferenceLine
                                        y={30}
                                        stroke="#34d399"
                                        strokeDasharray="5 5"
                                    />

                                    <Line
                                        dataKey="rsi_14_simple"
                                        name="RSI 14"
                                        stroke="#a78bfa"
                                        strokeWidth={2}
                                        dot={false}
                                    />
                                </LineChart>
                            </ResponsiveContainer>
                        </article>

                    </section>

                    <article className="chart-card">
                        <h2>Recent Trading Records</h2>
                        <p>Latest 20 available trading sessions</p>

                        <div className="table-wrapper">
                            <table>
                                <thead>
                                    <tr>
                                        <th>Date</th>
                                        <th>Open</th>
                                        <th>High</th>
                                        <th>Low</th>
                                        <th>Close</th>
                                        <th>Volume</th>
                                        <th>Return</th>
                                    </tr>
                                </thead>

                                <tbody>
                                    {stocks.slice(-20).reverse().map(row => (
                                        <tr key={row.date}>
                                            <td>{row.date}</td>
                                            <td>${format(row.open)}</td>
                                            <td>${format(row.high)}</td>
                                            <td>${format(row.low)}</td>
                                            <td>${format(row.close)}</td>
                                            <td>
                                                {Number(row.volume).toLocaleString()}
                                            </td>
                                            <td className={
                                                row.daily_return >= 0
                                                    ? "positive"
                                                    : "negative"
                                            }>
                                                {format(row.daily_return_pct)}%
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    </article>

                    <p className="muted">
                        Source: Yahoo Finance historical data.
                        Analytics are educational and are not
                        live trading recommendations.
                    </p>

                </>
            )}
        </div>
    );
}
