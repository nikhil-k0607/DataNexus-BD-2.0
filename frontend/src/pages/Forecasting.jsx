import { useEffect, useState } from "react";

import {
    BrainCircuit,
    Target,
    Activity,
    TrendingUp,
} from "lucide-react";

import {
    ResponsiveContainer,
    LineChart,
    Line,
    BarChart,
    Bar,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    Legend,
    ScatterChart,
    Scatter,
    ReferenceLine,
} from "recharts";

import KpiCard from "../components/KpiCard";

import {
    getDataset,
    getModelMetrics,
} from "../services/api";

const tooltipStyle = {
    backgroundColor: "#111c2e",
    border: "1px solid #26354a",
    borderRadius: "8px",
    color: "#f1f5f9",
};

const format = (value, digits = 4) =>
    value == null
        ? "—"
        : Number(value).toFixed(digits);

const modelName = value =>
    String(value || "Unavailable")
        .replaceAll("_", " ")
        .replace(/\b\w/g, char => char.toUpperCase());

export default function Forecasting() {

    const [domain, setDomain] = useState("stocks");

    const [stockData, setStockData] = useState([]);
    const [energyData, setEnergyData] = useState([]);

    const [metrics, setMetrics] = useState(null);

    const [symbol, setSymbol] = useState("NVDA");
    const [country, setCountry] = useState("India");
    const [technology, setTechnology] = useState("all");

    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    useEffect(() => {

        let cancelled = false;

        async function loadForecasts() {

            try {

                const [stocks, energy, evaluation] =
                    await Promise.all([
                        getDataset("stock_predictions", {
                            limit: 10000,
                        }),
                        getDataset("energy_predictions", {
                            limit: 10000,
                        }),
                        getModelMetrics(),
                    ]);

                if (cancelled) return;

                setStockData(stocks.data);
                setEnergyData(energy.data);
                setMetrics(evaluation);

                const symbols = [
                    ...new Set(
                        stocks.data.map(row => row.symbol)
                    )
                ].sort();

                const countries = [
                    ...new Set(
                        energy.data.map(row => row.country)
                    )
                ].sort();

                setSymbol(
                    symbols.includes("NVDA")
                        ? "NVDA"
                        : symbols[0] || ""
                );

                setCountry(
                    countries.includes("India")
                        ? "India"
                        : countries[0] || ""
                );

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

        loadForecasts();

        return () => {
            cancelled = true;
        };

    }, []);

    const isStock = domain === "stocks";

    const modelMetrics = isStock
        ? metrics?.stock_forecasting || []
        : metrics?.energy_forecasting || [];

    const validationMetrics = modelMetrics
        .filter(row => row.split === "validation")
        .sort((a, b) => a.rmse - b.rmse);

    const selectedModel = validationMetrics[0]?.model;

    const testMetrics = modelMetrics.find(
        row =>
            row.split === "test" &&
            row.model === selectedModel
    );

    const symbols = [
        ...new Set(stockData.map(row => row.symbol))
    ].sort();

    const countries = [
        ...new Set(energyData.map(row => row.country))
    ].sort();

    const technologies = [
        ...new Set(
            energyData
                .filter(row => row.country === country)
                .map(row => row.technology)
        )
    ].sort();

    const stockPredictions = stockData
        .filter(row => row.symbol === symbol)
        .map(row => ({
            ...row,
            display_date:
                String(row.target_date).slice(0, 10),
            actual: row.actual_return_pct,
            predicted: row.predicted_return_pct,
        }))
        .sort((a, b) =>
            a.display_date.localeCompare(b.display_date)
        );

    const energyPredictions = energyData
        .filter(row =>
            row.country === country &&
            (
                technology === "all" ||
                row.technology === technology
            )
        )
        .map(row => ({
            ...row,
            label:
                `${row.technology} (${row.target_year})`,
            actual: row.target_generation_gwh,
            predicted: row.prediction,
        }));

    const predictions = isStock
        ? stockPredictions
        : energyPredictions;

    const comparison = validationMetrics.map(row => ({
        ...row,
        display_model: modelName(row.model),
    }));

    const metricScale = isStock ? 100 : 1;

    const unit = isStock
        ? "percentage points"
        : "GWh";

    if (loading) {
        return (
            <div className="loading">
                Loading machine learning results...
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
                        DATANEXUS / PREDICTIVE INTELLIGENCE
                    </div>

                    <h1>ML Forecasting</h1>

                    <p>
                        Historical out-of-sample predictions,
                        model evaluation and baseline comparisons.
                    </p>

                </div>

            </div>

            <div className="information-banner">
                These predictions are historical test results,
                not live forecasts. Models are selected using
                validation RMSE and evaluated on unseen test data.
            </div>

            <div className="domain-tabs">

                <button
                    className={isStock ? "active" : ""}
                    onClick={() => setDomain("stocks")}
                >
                    Stock Forecasting
                </button>

                <button
                    className={!isStock ? "active" : ""}
                    onClick={() => setDomain("energy")}
                >
                    Energy Forecasting
                </button>

            </div>

            <section className="kpi-grid four-columns">

                <KpiCard
                    title="Selected model"
                    value={modelName(selectedModel)}
                    icon={BrainCircuit}
                    color="#a78bfa"
                    description="Lowest validation RMSE"
                />

                <KpiCard
                    title="Test RMSE"
                    value={
                        testMetrics?.rmse == null
                            ? "—"
                            : format(
                                testMetrics.rmse * metricScale,
                                2
                            )
                    }
                    icon={Target}
                    color="#38bdf8"
                    description={unit}
                />

                <KpiCard
                    title="Test MAE"
                    value={
                        testMetrics?.mae == null
                            ? "—"
                            : format(
                                testMetrics.mae * metricScale,
                                2
                            )
                    }
                    icon={Activity}
                    color="#f59e0b"
                    description={unit}
                />

                <KpiCard
                    title="Test R²"
                    value={format(testMetrics?.r2)}
                    icon={TrendingUp}
                    color="#34d399"
                    description="Overall test evaluation"
                />

            </section>

            <article className="chart-card analytics-panel">

                <div className="page-heading">

                    <div>
                        <h2>Actual vs Predicted</h2>
                        <p>
                            {isStock
                                ? "Next-session return (%)"
                                : "Annual electricity generation (GWh)"}
                        </p>
                    </div>

                    <div className="filter-group">

                        {isStock ? (

                            <select
                                aria-label="Select stock"
                                value={symbol}
                                onChange={e =>
                                    setSymbol(e.target.value)
                                }
                            >
                                {symbols.map(value => (
                                    <option key={value}>
                                        {value}
                                    </option>
                                ))}
                            </select>

                        ) : (

                            <>

                                <select
                                    aria-label="Select country"
                                    value={country}
                                    onChange={e => {
                                        setCountry(e.target.value);
                                        setTechnology("all");
                                    }}
                                >
                                    {countries.map(value => (
                                        <option key={value}>
                                            {value}
                                        </option>
                                    ))}
                                </select>

                                <select
                                    aria-label="Select technology"
                                    value={technology}
                                    onChange={e =>
                                        setTechnology(e.target.value)
                                    }
                                >
                                    <option value="all">
                                        All technologies
                                    </option>

                                    {technologies.map(value => (
                                        <option key={value}>
                                            {value}
                                        </option>
                                    ))}
                                </select>

                            </>

                        )}

                    </div>

                </div>

                {!predictions.length ? (

                    <p className="muted">
                        No matching predictions available.
                    </p>

                ) : (

                    <ResponsiveContainer width="100%" height={400}>

                        {isStock ? (

                            <LineChart data={predictions}>

                                <CartesianGrid
                                    stroke="#26354a"
                                    strokeDasharray="3 3"
                                />

                                <XAxis
                                    dataKey="display_date"
                                    stroke="#94a3b8"
                                    minTickGap={50}
                                />

                                <YAxis
                                    stroke="#94a3b8"
                                    unit="%"
                                />

                                <Tooltip
                                    contentStyle={tooltipStyle}
                                    formatter={v => `${format(v, 2)}%`}
                                />

                                <Legend />

                                <ReferenceLine
                                    y={0}
                                    stroke="#64748b"
                                />

                                <Line
                                    dataKey="actual"
                                    name="Actual return"
                                    stroke="#38bdf8"
                                    dot={false}
                                />

                                <Line
                                    dataKey="predicted"
                                    name="Predicted return"
                                    stroke="#a78bfa"
                                    dot={false}
                                    strokeDasharray="5 3"
                                />

                            </LineChart>

                        ) : (

                            <BarChart data={predictions}>

                                <CartesianGrid
                                    stroke="#26354a"
                                    strokeDasharray="3 3"
                                />

                                <XAxis
                                    dataKey="label"
                                    stroke="#94a3b8"
                                />

                                <YAxis
                                    stroke="#94a3b8"
                                    width={85}
                                />

                                <Tooltip
                                    contentStyle={tooltipStyle}
                                    formatter={v =>
                                        `${format(v, 2)} GWh`
                                    }
                                />

                                <Legend />

                                <Bar
                                    dataKey="actual"
                                    name="Actual generation"
                                    fill="#38bdf8"
                                    radius={[4, 4, 0, 0]}
                                />

                                <Bar
                                    dataKey="predicted"
                                    name="Predicted generation"
                                    fill="#a78bfa"
                                    radius={[4, 4, 0, 0]}
                                />

                            </BarChart>

                        )}

                    </ResponsiveContainer>

                )}

            </article>

            <section className="chart-grid equal-columns">

                <article className="chart-card">

                    <h2>Validation RMSE Comparison</h2>

                    <p>
                        Lower values indicate smaller
                        prediction errors.
                    </p>

                    <ResponsiveContainer width="100%" height={320}>

                        <BarChart
                            data={comparison}
                            layout="vertical"
                        >

                            <CartesianGrid
                                stroke="#26354a"
                                strokeDasharray="3 3"
                            />

                            <XAxis
                                type="number"
                                stroke="#94a3b8"
                            />

                            <YAxis
                                type="category"
                                dataKey="display_model"
                                stroke="#94a3b8"
                                width={150}
                                tick={{ fontSize: 11 }}
                            />

                            <Tooltip
                                contentStyle={tooltipStyle}
                            />

                            <Bar
                                dataKey="rmse"
                                name={
                                    isStock
                                        ? "RMSE (decimal return)"
                                        : "RMSE (GWh)"
                                }
                                fill="#a78bfa"
                                radius={[0, 5, 5, 0]}
                            />

                        </BarChart>

                    </ResponsiveContainer>

                </article>

                <article className="chart-card">

                    <h2>Actual vs Predicted Scatter</h2>

                    <p>
                        Model fit on selected test observations.
                        Both axes use the same measurement unit.
                    </p>

                    <ResponsiveContainer width="100%" height={320}>

                        <ScatterChart>

                            <CartesianGrid stroke="#26354a" />

                            <XAxis
                                type="number"
                                dataKey="actual"
                                name="Actual"
                                stroke="#94a3b8"
                            />

                            <YAxis
                                type="number"
                                dataKey="predicted"
                                name="Predicted"
                                stroke="#94a3b8"
                                width={85}
                            />

                            <Tooltip
                                contentStyle={tooltipStyle}
                            />

                            <Scatter
                                name="Test observations"
                                data={predictions}
                                fill="#38bdf8"
                                fillOpacity={0.6}
                            />

                        </ScatterChart>

                    </ResponsiveContainer>

                </article>

            </section>

            <article className="chart-card analytics-panel">

                <h2>Model Evaluation Metrics</h2>

                <p>
                    Global model metrics, independent
                    of company and country filters.
                </p>

                <div className="table-wrapper">

                    <table>

                        <thead>
                            <tr>
                                <th>Model</th>
                                <th>Dataset split</th>
                                <th>RMSE ({unit})</th>
                                <th>MAE ({unit})</th>
                                <th>R²</th>

                                {isStock && (
                                    <th>Directional accuracy</th>
                                )}
                            </tr>
                        </thead>

                        <tbody>

                            {[...modelMetrics]
                                .sort((a, b) =>
                                    a.split.localeCompare(b.split)
                                    || a.rmse - b.rmse
                                )
                                .map(row => (

                                <tr key={`${row.model}-${row.split}`}>

                                    <td>

                                        {modelName(row.model)}

                                        {row.model === selectedModel && (
                                            <span className="selected-model">
                                                {" · Selected"}
                                            </span>
                                        )}

                                    </td>

                                    <td>{row.split}</td>

                                    <td>
                                        {row.rmse == null
                                            ? "—"
                                            : format(
                                                row.rmse * metricScale,
                                                2
                                            )}
                                    </td>

                                    <td>
                                        {row.mae == null
                                            ? "—"
                                            : format(
                                                row.mae * metricScale,
                                                2
                                            )}
                                    </td>

                                    <td>{format(row.r2)}</td>

                                    {isStock && (

                                        <td>
                                            {row.directional_accuracy == null
                                                ? "—"
                                                : `${format(
                                                    row.directional_accuracy
                                                    * 100,
                                                    2
                                                )}%`}
                                        </td>

                                    )}

                                </tr>

                            ))}

                        </tbody>

                    </table>

                </div>

            </article>

            <article className="chart-card">

                <h2>Prediction Records</h2>

                <p>Up to 30 selected test observations</p>

                <div className="table-wrapper">

                    <table>

                        <thead>
                            <tr>
                                <th>Observation</th>
                                <th>Actual</th>
                                <th>Predicted</th>
                                <th>Absolute error</th>
                            </tr>
                        </thead>

                        <tbody>

                            {predictions
                                .slice(-30)
                                .reverse()
                                .map((row, index) => (

                                    <tr key={index}>

                                        <td>
                                            {isStock
                                                ? row.display_date
                                                : row.label}
                                        </td>

                                        <td>{format(row.actual, 2)}</td>

                                        <td>{format(row.predicted, 2)}</td>

                                        <td>
                                            {format(
                                                Math.abs(
                                                    row.actual -
                                                    row.predicted
                                                ),
                                                2
                                            )}
                                        </td>

                                    </tr>

                                ))}

                        </tbody>

                    </table>

                </div>

            </article>

            <p className="muted">
                Models trained using Apache Spark MLlib.
                Experiments tracked using MLflow.
                Historical test performance does not guarantee
                future forecasting performance.
            </p>

        </div>

    );
}
