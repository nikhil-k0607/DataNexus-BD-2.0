import { lazy, Suspense } from "react";

import {
    BrowserRouter,
    Routes,
    Route,
} from "react-router-dom";

import Sidebar from "./components/Sidebar";
import ErrorBoundary from "./components/ErrorBoundary";

import "./index.css";

const Overview = lazy(() => import("./pages/Overview"));
const Stocks = lazy(() => import("./pages/Stocks"));
const Energy = lazy(() => import("./pages/Energy"));
const ESG = lazy(() => import("./pages/ESG"));
const Forecasting = lazy(() => import("./pages/Forecasting"));
const Anomalies = lazy(() => import("./pages/Anomalies"));
const Pipeline = lazy(() => import("./pages/Pipeline"));

function PageLoader() {
    return (
        <div className="page-loader">
            <div className="spinner" />
            <h3>Loading DataNexus BD</h3>
            <p>Preparing your analytics workspace...</p>
        </div>
    );
}

function NotFound() {
    return (
        <div className="page">
            <h1>404 — Page Not Found</h1>
            <p className="muted">
                Select an analytics module from the sidebar.
            </p>
        </div>
    );
}

export default function App() {
    return (
        <BrowserRouter>

            <div className="app-shell">

                <Sidebar />

                <main className="main-content">

                    <header className="topbar">
                        <span>Analytics Workspace</span>

                        <span className="environment-label">
                            DataNexus BD v2.0
                        </span>
                    </header>

                    <ErrorBoundary>
<Suspense fallback={<PageLoader />}>

                        <Routes>

                            <Route
                                path="/"
                                element={<Overview />}
                            />

                            <Route
                                path="/stocks"
                                element={<Stocks />}
                            />

                            <Route
                                path="/energy"
                                element={<Energy />}
                            />

                            <Route
                                path="/esg"
                                element={<ESG />}
                            />

                            <Route
                                path="/forecasting"
                                element={<Forecasting />}
                            />

                            <Route
                                path="/anomalies"
                                element={<Anomalies />}
                            />

                            <Route
                                path="/pipeline"
                                element={<Pipeline />}
                            />

                            <Route
                                path="*"
                                element={<NotFound />}
                            />

                        </Routes>

                    </Suspense>
</ErrorBoundary>

                </main>

            </div>

        </BrowserRouter>
    );
}
