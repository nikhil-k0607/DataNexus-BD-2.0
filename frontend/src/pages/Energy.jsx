import { useEffect, useMemo, useState } from "react";

import {
    Zap,
    TrendingUp,
    Layers3,
    Globe2,
} from "lucide-react";

import {
    ResponsiveContainer,
    BarChart,
    Bar,
    LineChart,
    Line,
    PieChart,
    Pie,
    Cell,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    Legend,
} from "recharts";

import KpiCard from "../components/KpiCard";
import { getDataset } from "../services/api";

const COLORS = {
    Solar: "#f59e0b",
    Wind: "#34d399",
    Hydropower: "#38bdf8",
    Bioenergy: "#a78bfa",
};

const tooltipStyle = {
    backgroundColor: "#111c2e",
    border: "1px solid #26354a",
    borderRadius: "8px",
    color: "#f1f5f9",
};

const format = value =>
    value == null
        ? "—"
        : Number(value).toLocaleString("en-IN", {
            maximumFractionDigits: 2,
        });

export default function Energy() {

    const [records, setRecords] = useState([]);
    const [rankings, setRankings] = useState([]);

    const [country, setCountry] = useState("India");
    const [year, setYear] = useState("");
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    useEffect(() => {

        let cancelled = false;

        async function loadEnergy() {

            try {

                const [energy, ranks] = await Promise.all([
                    getDataset("energy_growth", {
                        limit: 10000,
                    }),
                    getDataset("energy", {
                        limit: 10000,
                    }),
                ]);

                if (cancelled) return;

                setRecords(energy.data);
                setRankings(ranks.data);

                const countries = [
                    ...new Set(
                        energy.data.map(row => row.country)
                    ),
                ].sort();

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

        loadEnergy();

        return () => {
            cancelled = true;
        };

    }, []);

    const countries = useMemo(() =>
        [...new Set(
            records.map(row => row.country)
        )].sort(),
        [records]
    );

    const countryRecords = useMemo(() =>
        records.filter(row => row.country === country),
        [records, country]
    );

    const years = [
        ...new Set(countryRecords.map(row => row.year))
    ].sort((a, b) => b - a);

    const selectedYear = years.includes(Number(year))
        ? Number(year)
        : years[0];

    const selectedRecords = countryRecords.filter(
        row => row.year === selectedYear
    );

    const technologies = [
        ...new Set(
            countryRecords.map(row => row.technology)
        )
    ].sort();

    const totalGeneration = selectedRecords.reduce(
        (sum, row) => sum + row.generation_gwh,
        0
    );

    const previousRecords = countryRecords.filter(
        row => row.year === selectedYear - 1
    );

    const previousGeneration = previousRecords.reduce(
        (sum, row) => sum + row.generation_gwh,
        0
    );

    const currentTech = selectedRecords
        .map(row => row.technology).sort().join("|");

    const previousTech = previousRecords
        .map(row => row.technology).sort().join("|");

    const growth =
        previousGeneration > 0 &&
        currentTech === previousTech
            ? (
                (totalGeneration - previousGeneration)
                / previousGeneration
            ) * 100
            : null;

    const countryRank = rankings.find(
        row =>
            row.country === country &&
            row.year === selectedYear
    );

    const trend = useMemo(() => {

        const grouped = {};

        for (const row of countryRecords) {

            if (!grouped[row.year]) {
                grouped[row.year] = {
                    year: row.year,
                    total: 0,
                };
            }

            grouped[row.year][row.technology] =
                row.generation_gwh;

            grouped[row.year].total += row.generation_gwh;
        }

        return Object.values(grouped).sort(
            (a, b) => a.year - b.year
        );

    }, [countryRecords]);

    const distribution = selectedRecords.map(row => ({
        name: row.technology,
        value: row.generation_gwh,
    }));

    const topCountries = rankings
        .filter(row => row.year === selectedYear)
        .sort((a, b) => a.country_rank - b.country_rank)
        .slice(0, 10);

    if (loading) {
        return (
            <div className="loading">
                Loading renewable energy analytics...
            </div>
        );
    }

    if (error) {
        return (
            <div className="error-panel">{error}</div>
        );
    }

    if (!records.length) {
        return (
            <div className="error-panel">
                No renewable energy data available.
            </div>
        );
    }

    return (
        <div className="page">

            <div className="page-heading">
                <div>
                    <div className="eyebrow">
                        DATANEXUS / ENERGY INTELLIGENCE
                    </div>

                    <h1>Renewable Energy Intelligence</h1>

                    <p>
                        Historical electricity generation,
                        technology trends and country rankings.
                    </p>
                </div>

                <div className="filter-group">

                    <select
                        value={country}
                        aria-label="Select country"
                        onChange={e => {
                            setCountry(e.target.value);
                            setYear("");
                        }}
                    >
                        {countries.map(name => (
                            <option key={name} value={name}>
                                {name}
                            </option>
                        ))}
                    </select>

                    <select
                        value={selectedYear || ""}
                        aria-label="Select reporting year"
                        onChange={e => setYear(e.target.value)}
                    >
                        {years.map(value => (
                            <option key={value} value={value}>
                                {value}
                            </option>
                        ))}
                    </select>

                </div>
            </div>

            <section className="kpi-grid four-columns">

                <KpiCard
                    title="Reported generation"
                    value={format(totalGeneration)}
                    icon={Zap}
                    color="#34d399"
                    description={`GWh in ${selectedYear}`}
                />

                <KpiCard
                    title="Annual growth"
                    value={
                        growth == null
                            ? "—"
                            : `${growth.toFixed(2)}%`
                    }
                    icon={TrendingUp}
                    color={
                        growth == null || growth >= 0
                            ? "#34d399"
                            : "#f87171"
                    }
                    description="Comparable year-on-year data"
                />

                <KpiCard
                    title="Reported technologies"
                    value={selectedRecords.length}
                    icon={Layers3}
                    color="#818cf8"
                    description="Available energy categories"
                />

                <KpiCard
                    title="Country ranking"
                    value={
                        countryRank
                            ? `#${countryRank.country_rank}`
                            : "—"
                    }
                    icon={Globe2}
                    color="#38bdf8"
                    description="Among reporting countries"
                />

            </section>

            <article className="chart-card analytics-panel">

                <h2>{country} — Historical Generation</h2>

                <p>
                    Annual electricity generation by technology
                    in GWh
                </p>

                <ResponsiveContainer width="100%" height={400}>
                    <BarChart data={trend}>

                        <CartesianGrid
                            stroke="#26354a"
                            strokeDasharray="3 3"
                        />

                        <XAxis
                            dataKey="year"
                            stroke="#94a3b8"
                        />

                        <YAxis
                            stroke="#94a3b8"
                            tickFormatter={v =>
                                Number(v).toLocaleString()
                            }
                            width={85}
                        />

                        <Tooltip
                            contentStyle={tooltipStyle}
                            formatter={v => `${format(v)} GWh`}
                        />

                        <Legend />

                        {technologies.map(technology => (
                            <Bar
                                key={technology}
                                dataKey={technology}
                                stackId="energy"
                                fill={
                                    COLORS[technology] ||
                                    "#94a3b8"
                                }
                            />
                        ))}

                    </BarChart>
                </ResponsiveContainer>

            </article>

            <section className="chart-grid equal-columns">

                <article className="chart-card">

                    <h2>Technology Distribution</h2>
                    <p>{country} — {selectedYear}</p>

                    <ResponsiveContainer width="100%" height={320}>

                        <PieChart>

                            <Pie
                                data={distribution}
                                dataKey="value"
                                nameKey="name"
                                innerRadius={65}
                                outerRadius={110}
                                paddingAngle={3}
                            >
                                {distribution.map(row => (
                                    <Cell
                                        key={row.name}
                                        fill={
                                            COLORS[row.name] ||
                                            "#94a3b8"
                                        }
                                    />
                                ))}
                            </Pie>

                            <Tooltip
                                contentStyle={tooltipStyle}
                                formatter={v => `${format(v)} GWh`}
                            />

                            <Legend />

                        </PieChart>

                    </ResponsiveContainer>

                </article>

                <article className="chart-card">

                    <h2>Total Generation Trend</h2>
                    <p>Sum of available technologies</p>

                    <ResponsiveContainer width="100%" height={320}>

                        <LineChart data={trend}>

                            <CartesianGrid
                                stroke="#26354a"
                                strokeDasharray="3 3"
                            />

                            <XAxis
                                dataKey="year"
                                stroke="#94a3b8"
                            />

                            <YAxis
                                stroke="#94a3b8"
                                width={85}
                            />

                            <Tooltip
                                contentStyle={tooltipStyle}
                                formatter={v => `${format(v)} GWh`}
                            />

                            <Line
                                dataKey="total"
                                name="Generation"
                                stroke="#34d399"
                                strokeWidth={3}
                            />

                        </LineChart>

                    </ResponsiveContainer>

                </article>

            </section>

            <article className="chart-card analytics-panel">

                <h2>Top 10 Renewable Energy Countries</h2>

                <p>
                    Reported generation rankings — {selectedYear}
                </p>

                <ResponsiveContainer width="100%" height={400}>

                    <BarChart
                        data={topCountries}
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
                            dataKey="country"
                            stroke="#94a3b8"
                            width={120}
                        />

                        <Tooltip
                            contentStyle={tooltipStyle}
                            formatter={v => `${format(v)} GWh`}
                        />

                        <Bar
                            dataKey="total_generation_gwh"
                            name="Generation"
                            fill="#34d399"
                            radius={[0, 5, 5, 0]}
                        />

                    </BarChart>

                </ResponsiveContainer>

            </article>

            <article className="chart-card">

                <h2>Technology Performance</h2>

                <p>{country} — {selectedYear}</p>

                <div className="table-wrapper">

                    <table>
                        <thead>
                            <tr>
                                <th>Technology</th>
                                <th>Generation (GWh)</th>
                                <th>Share (%)</th>
                                <th>Annual growth (%)</th>
                            </tr>
                        </thead>

                        <tbody>

                            {selectedRecords.map(row => (

                                <tr key={row.technology}>

                                    <td>{row.technology}</td>

                                    <td>
                                        {format(row.generation_gwh)}
                                    </td>

                                    <td>
                                        {totalGeneration > 0
                                            ? format(
                                                row.generation_gwh /
                                                totalGeneration * 100
                                            )
                                            : "—"}
                                    </td>

                                    <td className={
                                        row.yoy_growth_pct == null
                                            ? ""
                                            : row.yoy_growth_pct >= 0
                                                ? "positive"
                                                : "negative"
                                    }>
                                        {format(row.yoy_growth_pct)}
                                    </td>

                                </tr>

                            ))}

                        </tbody>
                    </table>

                </div>

            </article>

            <p className="muted">
                Source: Our World in Data.
                Rankings and totals cover available reporting
                countries and technologies. Missing observations
                are not assumed to be zero.
                Generation is measured in GWh, not installed capacity.
            </p>

        </div>
    );
}
