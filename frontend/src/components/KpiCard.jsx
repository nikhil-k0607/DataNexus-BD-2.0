export default function KpiCard({
    title,
    value,
    icon: Icon,
    description,
    color = "#38bdf8",
}) {
    return (
        <article className="kpi-card">
            <div className="kpi-heading">
                <span>{title}</span>
                <div
                    className="kpi-icon"
                    style={{
                        color,
                        backgroundColor: `${color}18`,
                    }}
                >
                    {Icon && <Icon size={22} />}
                </div>
            </div>

            <div className="kpi-value">
                {typeof value === "number"
                    ? value.toLocaleString("en-IN")
                    : value ?? "—"}
            </div>

            <div className="kpi-description">
                {description}
            </div>
        </article>
    );
}
