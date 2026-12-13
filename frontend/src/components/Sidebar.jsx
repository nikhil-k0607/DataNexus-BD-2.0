import { NavLink } from "react-router-dom";
import {
    Database,
    LayoutDashboard,
    ChartCandlestick,
    Zap,
    Leaf,
    BrainCircuit,
    Activity,
    Workflow,
} from "lucide-react";

const navigation = [
    { name: "Overview", path: "/", icon: LayoutDashboard },
    { name: "Stock Intelligence", path: "/stocks", icon: ChartCandlestick },
    { name: "Renewable Energy", path: "/energy", icon: Zap },
    { name: "ESG Intelligence", path: "/esg", icon: Leaf },
    { name: "ML Forecasting", path: "/forecasting", icon: BrainCircuit },
    { name: "Anomaly Detection", path: "/anomalies", icon: Activity },
    { name: "Pipeline Monitor", path: "/pipeline", icon: Workflow },
];

export default function Sidebar() {
    return (
        <aside className="sidebar">
            <div className="brand">
                <Database size={30} />
                <div>
                    <h2>DataNexus<span> BD</span></h2>
                    <small>INTELLIGENCE PLATFORM</small>
                </div>
            </div>

            <div className="navigation-label">
                ANALYTICS WORKSPACE
            </div>

            <nav>
                {navigation.map(({ name, path, icon: Icon }) => (
                    <NavLink
                        key={path}
                        to={path}
                        end={path === "/"}
                        className={({ isActive }) =>
                            `nav-link ${isActive ? "active" : ""}`
                        }
                    >
                        <Icon size={19} />
                        <span>{name}</span>
                    </NavLink>
                ))}
            </nav>

            <div className="sidebar-footer">
                <div className="architecture-label">
                    <Database size={16} />
                    Delta Lakehouse
                </div>
                <small>DataNexus BD v2.0</small>
            </div>
        </aside>
    );
}
