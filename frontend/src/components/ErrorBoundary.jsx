import { Component } from "react";

export default class ErrorBoundary extends Component {

    constructor(props) {
        super(props);

        this.state = {
            hasError: false,
        };
    }

    static getDerivedStateFromError() {
        return {
            hasError: true,
        };
    }

    componentDidCatch(error, info) {
        console.error(
            "DataNexus application error:",
            error,
            info
        );
    }

    render() {

        if (this.state.hasError) {
            return (
                <div className="error-panel">

                    <h2>Something went wrong</h2>

                    <p>
                        An unexpected application error occurred.
                        Please reload the dashboard.
                    </p>

                    <button
                        onClick={() =>
                            window.location.reload()
                        }
                    >
                        Reload Dashboard
                    </button>

                </div>
            );
        }

        return this.props.children;
    }
}
