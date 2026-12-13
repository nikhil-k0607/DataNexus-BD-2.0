import { useEffect, useState, useCallback } from "react";

import {
    Database,
    Activity,
    Clock,
    Layers3,
    Server,
    Workflow,
    ArrowDown,
    CheckCircle2,
    AlertTriangle,
    RefreshCw,
    ExternalLink,
} from "lucide-react";

import KpiCard from "../components/KpiCard";

import {
    getPipelineStatus,
    getOverview,
} from "../services/api";

const architecture = [
    {
        title: "Data Sources",
        description: "Yahoo Finance · OWID · Archived ESG",
        technology: "CSV / External data",
        color: "#38bdf8",
    },
    {
        title: "Data Ingestion",
        description: "Batch ingestion and event streaming",
        technology: "Python / Apache Kafka",
        color: "#818cf8",
    },
    {
        title: "Bronze Layer",
        description: "Raw records and ingestion metadata",
        technology: "Spark / Delta Lake",
        color: "#cd7f32",
    },
    {
        title: "Silver Layer",
        description: "Validation, cleaning and deduplication",
        technology: "PySpark / Delta Lake",
        color: "#cbd5e1",
    },
    {
        title: "Gold Layer",
        description: "Business analytics and ML outputs",
        technology: "Spark SQL / MLlib / Delta Lake",
        color: "#eab308",
    },
    {
        title: "Serving Layer",
        description: "Analytics snapshots and warehouse exports",
        technology: "JSON / HDFS / Hive",
        color: "#a78bfa",
    },
    {
        title: "Application Layer",
        description: "REST API and interactive dashboards",
        technology: "FastAPI / React",
        color: "#34d399",
    },
];

const services = [
    {
        name: "FastAPI",
        description: "REST API documentation",
        url: "http://localhost:8000/docs",
        technology: "Application backend",
    },
    {
        name: "Apache Airflow",
        description: "Workflow orchestration",
        url: "http://localhost:8080",
        technology: "Pipeline scheduling",
    },
    {
        name: "MLflow",
        description: "Experiment tracking",
        url: "http://localhost:5000",
        technology: "Model lifecycle",
    },
    {
        name: "Hadoop NameNode",
        description: "Distributed storage interface",
        url: "http://localhost:9870",
        technology: "HDFS",
    },
];

const formatDate = value =>
    value
        ? new Date(value).toLocaleString("en-IN")
        : "Unavailable";

export default function Pipeline() {

    const [status, setStatus] = useState(null);
    const [overview, setOverview] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");
    const [lastChecked, setLastChecked] = useState(null);

    const loadStatus = useCallback(async () => {

        setLoading(true);
        setError("");

        try {

            const results = await Promise.allSettled([
                getPipelineStatus(),
                getOverview(),
            ]);

            if (results[0].status === "rejected") {
                throw results[0].reason;
            }

            setStatus(results[0].value);

            setOverview(
                results[1].status === "fulfilled"
                    ? results[1].value
                    : null
            );

            setLastChecked(new Date());

        } catch (err) {

            setError(err.message);

        } finally {

            setLoading(false);
        }

    }, []);

    useEffect(() => {
        loadStatus();
    }, [loadStatus]);

    return (

        <div className="page">

            <div className="page-heading">

                <div>

                    <div className="eyebrow">
                        DATANEXUS / DATA ENGINEERING
                    </div>

                    <h1>Pipeline Monitor</h1>

                    <p>
                        Lakehouse architecture, dataset availability
                        and analytics infrastructure.
                    </p>

                </div>

                <button
                    className="refresh-button"
                    onClick={loadStatus}
                    disabled={loading}
                >
                    <RefreshCw size={16} />
                    {loading ? "Checking..." : "Refresh status"}
                </button>

            </div>

            <div className="information-banner">
                This monitor checks the actual analytics snapshots
                exposed by FastAPI. Snapshot availability does not
                guarantee that every upstream service is running.
            </div>

            {error && (

                <div className="error-panel">
                    API connection failed: {error}
                </div>

            )}

            {status && (

                <>

                    <section className="kpi-grid four-columns">

                        <KpiCard
                            title="Snapshot health"
                            value={
                                error
                                    ? "Unreachable"
                                    : status.status === "healthy"
                                        ? "Healthy"
                                        : "Degraded"
                            }
                            icon={Activity}
                            color={
                                !error &&
                                status.status === "healthy"
                                    ? "#34d399"
                                    : "#f87171"
                            }
                            description={
                                lastChecked
                                    ? `Checked ${lastChecked.toLocaleTimeString()}`
                                    : "API health check"
                            }
                        />

                        <KpiCard
                            title="Available datasets"
                            value={
                                `${status.available_datasets} / ${status.total_datasets}`
                            }
                            icon={Database}
                            color="#38bdf8"
                            description="Readable analytics snapshots"
                        />

                        <KpiCard
                            title="Source records"
                            value={overview?.total_records}
                            icon={Layers3}
                            color="#a78bfa"
                            description="Across three source domains"
                        />

                        <KpiCard
                            title="Serving storage"
                            value={
                                `${(status.total_size_kb / 1024).toFixed(2)} MB`
                            }
                            icon={Server}
                            color="#f59e0b"
                            description="Combined JSON snapshot size"
                        />

                    </section>

                    <article className="chart-card analytics-panel">

                        <h2>Latest Snapshot Update</h2>

                        <div className="refresh-timestamp">
                            <Clock size={22} />
                            {formatDate(status.last_refresh)}
                        </div>

                        <p>
                            Most recently modified analytics snapshot.
                            This is not an Airflow execution timestamp.
                        </p>

                    </article>

                </>

            )}

            <section className="chart-grid equal-columns">

                <article className="chart-card">

                    <h2>Lakehouse Architecture</h2>

                    <p>
                        Primary batch analytics and serving flow
                    </p>

                    <div className="architecture-flow">

                        {architecture.map((stage, index) => (

                            <div key={stage.title}>

                                <div
                                    className="architecture-stage"
                                    style={{
                                        borderColor:
                                            `${stage.color}50`,
                                        background:
                                            `${stage.color}09`,
                                    }}
                                >

                                    <strong
                                        style={{
                                            color: stage.color,
                                        }}
                                    >
                                        {stage.title}
                                    </strong>

                                    <span>
                                        {stage.description}
                                    </span>

                                    <small>
                                        {stage.technology}
                                    </small>

                                </div>

                                {index < architecture.length - 1 && (

                                    <div className="architecture-arrow">
                                        <ArrowDown size={19} />
                                    </div>

                                )}

                            </div>

                        ))}

                    </div>

                    <p>
                        Kafka streaming uses a separate Bronze
                        and Silver processing branch.
                    </p>

                </article>

                <article className="chart-card">

                    <h2>Infrastructure Services</h2>

                    <p>
                        Open local development service interfaces
                    </p>

                    {services.map(service => (

                        <a
                            className="service-card"
                            key={service.name}
                            href={service.url}
                            target="_blank"
                            rel="noopener noreferrer"
                        >

                            <div className="service-icon">
                                <Server size={21} />
                            </div>

                            <div className="service-info">

                                <strong>{service.name}</strong>

                                <span>{service.description}</span>

                                <small>
                                    {service.technology}
                                </small>

                            </div>

                            <ExternalLink size={17} />

                        </a>

                    ))}

                    <p>
                        Service links do not represent live
                        infrastructure health checks.
                    </p>

                    <div className="information-banner">
                        <Workflow size={18} />
                        <p>
                            Airflow orchestrates batch processing.
                            Kafka handles event ingestion.
                            Spark processes data, while MLflow
                            tracks model experiments.
                        </p>
                    </div>

                </article>

            </section>

            {status && (

                <article className="chart-card">

                    <h2>Analytics Dataset Inventory</h2>

                    <p>
                        {status.available_datasets} available datasets
                        {" · "}
                        {status.total_serving_records.toLocaleString()}
                        {" serving records across all snapshots"}
                    </p>

                    <div className="table-wrapper">

                        <table>

                            <thead>

                                <tr>
                                    <th>Dataset</th>
                                    <th>Status</th>
                                    <th>Records</th>
                                    <th>Size (KB)</th>
                                    <th>Last updated</th>
                                </tr>

                            </thead>

                            <tbody>

                                {status.datasets.map(row => (

                                    <tr key={row.dataset}>

                                        <td>
                                            {row.dataset.replaceAll("_", " ")}
                                        </td>

                                        <td>

                                            <span className={
                                                row.status === "available"
                                                    ? "dataset-status available"
                                                    : "dataset-status unavailable"
                                            }>

                                                {row.status === "available"
                                                    ? <CheckCircle2 size={15} />
                                                    : <AlertTriangle size={15} />
                                                }

                                                {row.status}

                                            </span>

                                        </td>

                                        <td>
                                            {row.records?.toLocaleString() ?? "—"}
                                        </td>

                                        <td>
                                            {row.size_kb ?? "—"}
                                        </td>

                                        <td>
                                            {formatDate(row.last_updated)}
                                        </td>

                                    </tr>

                                ))}

                            </tbody>

                        </table>

                    </div>

                </article>

            )}

        </div>

    );
}
