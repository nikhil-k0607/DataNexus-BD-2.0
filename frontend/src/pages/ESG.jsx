import { useEffect, useState, useMemo } from "react";

import {
    Leaf,
    Building2,
    ShieldAlert,
    Layers3,
} from "lucide-react";

import {
    ResponsiveContainer,
    PieChart,
    Pie,
    Cell,
    BarChart,
    Bar,
    RadarChart,
    Radar,
    PolarGrid,
    PolarAngleAxis,
    PolarRadiusAxis,
    XAxis,
    YAxis,
    CartesianGrid,
    Tooltip,
    Legend,
} from "recharts";

import KpiCard from "../components/KpiCard";
import { getDataset } from "../services/api";

const RISK_COLORS = {
    Negligible: "#22c55e",
    Low: "#34d399",
    Medium: "#eab308",
    High: "#f97316",
    Severe: "#ef4444",
};

const tooltipStyle = {
    backgroundColor: "#111c2e",
    border: "1px solid #26354a",
    borderRadius: "8px",
    color: "#f1f5f9",
};

const format = value =>
    value == null ? "—" : Number(value).toFixed(2);

function average(rows, column) {

    const values = rows
        .map(row => row[column])
        .filter(value =>
            value != null && Number.isFinite(Number(value))
        )
        .map(Number);

    return values.length
        ? values.reduce((sum, value) => sum + value, 0)
            / values.length
        : null;
}


export default function ESG() {

    const [records, setRecords] = useState([]);

    const [sector, setSector] = useState("all");
    const [category, setCategory] = useState("all");
    const [search, setSearch] = useState("");
    const [sortOrder, setSortOrder] = useState("asc");
    const [selectedSymbol, setSelectedSymbol] = useState("");

    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    useEffect(() => {

        let cancelled = false;

        async function loadESG() {

            try {

                const response = await getDataset("esg", {
                    limit: 10000,
                });

                if (!cancelled) {
                    setRecords(response.data);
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

        loadESG();

        return () => {
            cancelled = true;
        };

    }, []);

    const sectors = useMemo(() => [
        ...new Set(
            records.map(row => row.sector).filter(Boolean)
        )
    ].sort(), [records]);

    const filtered = useMemo(() => {

        return records.filter(row => {

            const matchesSector =
                sector === "all" || row.sector === sector;

            const matchesCategory =
                category === "all" ||
                row.risk_category === category;

            const query = search.toLowerCase().trim();

            const matchesSearch =
                !query ||
                String(row.company || "")
                    .toLowerCase().includes(query) ||
                String(row.symbol || "")
                    .toLowerCase().includes(query);

            return matchesSector &&
                matchesCategory &&
                matchesSearch;
        });

    }, [records, sector, category, search]);

    const sorted = [...filtered].sort((a, b) => {

        const difference =
            a.esg_risk_score - b.esg_risk_score;

        return sortOrder === "asc"
            ? difference
            : -difference;
    });

    const selectedCompany =
        sorted.find(row => row.symbol === selectedSymbol)
        || sorted[0];

    const highRisk = filtered.filter(row =>
        ["High", "Severe"].includes(row.risk_category)
    ).length;

    const distribution = Object.keys(RISK_COLORS)
        .map(name => ({
            name,
            value: filtered.filter(
                row => row.risk_category === name
            ).length,
        }))
        .filter(row => row.value > 0);

    const sectorComparison = sectors.map(name => {

        const companies = records.filter(
            row => row.sector === name
        );

        return {
            sector: name,
            risk: average(companies, "esg_risk_score"),
            companies: companies.length,
        };

    }).filter(row => row.risk != null)
      .sort((a, b) => b.risk - a.risk);

    const componentScores = selectedCompany ? [
        {
            component: "Environmental",
            score: selectedCompany.environmental_risk_score,
        },
        {
            component: "Social",
            score: selectedCompany.social_risk_score,
        },
        {
            component: "Governance",
            score: selectedCompany.governance_risk_score,
        },
    ] : [];

    const completeComponents =
        componentScores.length === 3 &&
        componentScores.every(row =>
            row.score != null &&
            Number.isFinite(Number(row.score))
        );

    if (loading) {
        return (
            <div className="loading">
                Loading ESG intelligence...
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
                        DATANEXUS / SUSTAINABILITY INTELLIGENCE
                    </div>

                    <h1>ESG Intelligence</h1>

                    <p>
                        Environmental, social and governance
                        risk analysis.
                    </p>

                </div>

                <div className="filter-group">

                    <select
                        value={sector}
                        aria-label="Filter by sector"
                        onChange={e => setSector(e.target.value)}
                    >
                        <option value="all">All sectors</option>

                        {sectors.map(name => (
                            <option key={name} value={name}>
                                {name}
                            </option>
                        ))}
                    </select>

                    <select
                        value={category}
                        aria-label="Filter by risk category"
                        onChange={e => setCategory(e.target.value)}
                    >
                        <option value="all">All risk categories</option>

                        {Object.keys(RISK_COLORS).map(name => (
                            <option key={name} value={name}>
                                {name}
                            </option>
                        ))}
                    </select>

                </div>

            </div>

            <div className="information-banner">
                Historical ESG snapshot — these ratings do not
                represent current company ESG assessments.
                Lower risk scores indicate lower assessed risk.
            </div>

            <section className="kpi-grid four-columns">

                <KpiCard
                    title="Companies covered"
                    value={new Set(
                        filtered.map(row => row.symbol)
                    ).size}
                    icon={Building2}
                    description="Matching ESG records"
                    color="#38bdf8"
                />

                <KpiCard
                    title="Average ESG risk"
                    value={format(
                        average(filtered, "esg_risk_score")
                    )}
                    icon={Leaf}
                    description="Mean total risk score"
                    color="#34d399"
                />

                <KpiCard
                    title="Sectors covered"
                    value={new Set(
                        filtered.map(row => row.sector)
                        .filter(Boolean)
                    ).size}
                    icon={Layers3}
                    description="Industry coverage"
                    color="#818cf8"
                />

                <KpiCard
                    title="High & severe risk"
                    value={highRisk}
                    icon={ShieldAlert}
                    description="Matching high-risk records"
                    color="#f97316"
                />

            </section>

            <section className="chart-grid equal-columns">

                <article className="chart-card">

                    <h2>ESG Risk Distribution</h2>

                    <p>
                        Risk classifications for selected records
                    </p>

                    <ResponsiveContainer width="100%" height={330}>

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
                                        fill={RISK_COLORS[row.name]}
                                    />
                                ))}
                            </Pie>

                            <Tooltip contentStyle={tooltipStyle} />

                            <Legend />

                        </PieChart>

                    </ResponsiveContainer>

                </article>

                <article className="chart-card">

                    <h2>Company ESG Risk Profile</h2>

                    <p>
                        Environmental, social and governance
                        risk components
                    </p>

                    <div className="filter-group">

                        <select
                            aria-label="Select ESG company"
                            value={selectedCompany?.symbol || ""}
                            onChange={e =>
                                setSelectedSymbol(e.target.value)
                            }
                        >
                            {sorted.map(row => (
                                <option
                                    key={`${row.symbol}-${row.rating_date}`}
                                    value={row.symbol}
                                >
                                    {row.symbol} — {row.company}
                                </option>
                            ))}
                        </select>

                    </div>

                    {completeComponents ? (

                        <ResponsiveContainer
                            width="100%"
                            height={280}
                        >

                            <RadarChart data={componentScores}>

                                <PolarGrid stroke="#334155" />

                                <PolarAngleAxis
                                    dataKey="component"
                                    tick={{ fill: "#94a3b8", fontSize: 12 }}
                                />

                                <PolarRadiusAxis
                                    tick={{ fill: "#64748b" }}
                                />

                                <Radar
                                    name="Risk score"
                                    dataKey="score"
                                    stroke="#34d399"
                                    fill="#34d399"
                                    fillOpacity={0.25}
                                />

                                <Tooltip contentStyle={tooltipStyle} />

                            </RadarChart>

                        </ResponsiveContainer>

                    ) : (

                        <p className="muted">
                            Complete component scores unavailable.
                        </p>

                    )}

                    {selectedCompany && (

                        <p>
                            Total risk: {format(
                                selectedCompany.esg_risk_score
                            )}
                            {" · "}
                            {selectedCompany.risk_category}
                            {" · "}
                            Rating date: {
                                String(
                                    selectedCompany.rating_date || ""
                                ).slice(0, 10)
                            }
                        </p>

                    )}

                </article>

            </section>

            <article className="chart-card analytics-panel">

                <h2>Sector Risk Comparison</h2>

                <p>
                    Average ESG risk across all sectors in
                    the archived dataset, independent of filters
                </p>

                <ResponsiveContainer
                    width="100%"
                    height={Math.max(
                        350,
                        sectorComparison.length * 40
                    )}
                >

                    <BarChart
                        data={sectorComparison}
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
                            dataKey="sector"
                            width={145}
                            stroke="#94a3b8"
                        />

                        <Tooltip
                            contentStyle={tooltipStyle}
                            formatter={value => format(value)}
                        />

                        <Bar
                            dataKey="risk"
                            name="Average ESG risk"
                            fill="#34d399"
                            radius={[0, 5, 5, 0]}
                        />

                    </BarChart>

                </ResponsiveContainer>

            </article>

            <article className="chart-card">

                <div className="page-heading">

                    <div>

                        <h2>Company ESG Rankings</h2>

                        <p>
                            {filtered.length} matching records
                        </p>

                    </div>

                    <div className="filter-group">

                        <input
                            type="search"
                            placeholder="Search company or ticker"
                            value={search}
                            onChange={e =>
                                setSearch(e.target.value)
                            }
                        />

                        <select
                            value={sortOrder}
                            onChange={e =>
                                setSortOrder(e.target.value)
                            }
                        >
                            <option value="asc">
                                Lowest risk first
                            </option>

                            <option value="desc">
                                Highest risk first
                            </option>

                        </select>

                    </div>

                </div>

                <div className="table-wrapper esg-table">

                    <table>

                        <thead>
                            <tr>
                                <th>Symbol</th>
                                <th>Company</th>
                                <th>Sector</th>
                                <th>Environmental</th>
                                <th>Social</th>
                                <th>Governance</th>
                                <th>Total risk</th>
                                <th>Category</th>
                            </tr>
                        </thead>

                        <tbody>

                            {sorted.map(row => (

                                <tr key={`${row.symbol}-${row.rating_date}`}>

                                    <td>{row.symbol}</td>
                                    <td>{row.company}</td>
                                    <td>{row.sector || "—"}</td>

                                    <td>
                                        {format(row.environmental_risk_score)}
                                    </td>

                                    <td>
                                        {format(row.social_risk_score)}
                                    </td>

                                    <td>
                                        {format(row.governance_risk_score)}
                                    </td>

                                    <td>
                                        {format(row.esg_risk_score)}
                                    </td>

                                    <td>

                                        <span
                                            className="risk-label"
                                            style={{
                                                color:
                                                    RISK_COLORS[
                                                        row.risk_category
                                                    ] || "#94a3b8",
                                            }}
                                        >
                                            {row.risk_category}
                                        </span>

                                    </td>

                                </tr>

                            ))}

                        </tbody>

                    </table>

                    {!sorted.length && (
                        <p className="muted">
                            No companies match your filters.
                        </p>
                    )}

                </div>

            </article>

            <p className="muted">
                Source: archived Yahoo Finance ESG dataset.
                Ratings are historical and are not current
                sustainability assessments or investment advice.
            </p>

        </div>

    );
}
