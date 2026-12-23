import { useEffect, useState } from "react";
import "./App.css";

function App() {
  const [apiStatus, setApiStatus] = useState("checking");

  useEffect(() => {
    const controller = new AbortController();

    async function checkApi() {
      try {
        const response = await fetch("/api/v1/health", {
          signal: controller.signal
        });

        if (!response.ok) {
          throw new Error("API health check failed");
        }

        const result = await response.json();
        setApiStatus(result.status === "ok" ? "online" : "unavailable");
      } catch (error) {
        if (error.name !== "AbortError") {
          setApiStatus("unavailable");
        }
      }
    }

    checkApi();
    return () => controller.abort();
  }, []);

  const statusLabel = {
    checking: "Checking connection",
    online: "Backend connected",
    unavailable: "Backend unavailable"
  }[apiStatus];

  return (
    <main className="page-shell">
      <nav className="topbar">
        <a className="brand" href="/" aria-label="SupplySentry2 home">
          <span className="brand-mark">S</span>
          <span>SupplySentry<span className="brand-light">2</span></span>
        </a>
        <span className="environment-label">DEVELOPMENT WORKSPACE</span>
      </nav>

      <section className="hero">
        <p className="eyebrow">PROJECT FOUNDATION</p>
        <h1>See the signals.<br /><span>Understand the risk.</span></h1>
        <p className="hero-copy">
          The SupplySentry2 workspace is up. This starter connects the React
          interface, FastAPI backend, and PostgreSQL with PostGIS.
        </p>

        <div className="status-card">
          <div className="status-copy">
            <span className="status-heading">API connection</span>
            <span className="status-description">
              {apiStatus === "online"
                ? "The frontend can reach the backend."
                : apiStatus === "checking"
                  ? "Waiting for the backend health response."
                  : "Start the backend service and refresh this page."}
            </span>
          </div>
          <span className={"status-pill " + apiStatus}>
            <span className="status-dot" />
            {statusLabel}
          </span>
        </div>
      </section>

      <section className="foundation-grid" aria-label="Project services">
        <article className="service-card">
          <span className="service-index">01</span>
          <h2>Frontend</h2>
          <p>React and Vite</p>
          <span className="service-detail">localhost:5173</span>
        </article>
        <article className="service-card">
          <span className="service-index">02</span>
          <h2>Backend</h2>
          <p>FastAPI and SQLAlchemy</p>
          <a className="service-detail" href="http://localhost:8000/docs">
            Open API documentation ↗
          </a>
        </article>
        <article className="service-card">
          <span className="service-index">03</span>
          <h2>Database</h2>
          <p>PostgreSQL and PostGIS</p>
          <span className="service-detail">localhost:5433</span>
        </article>
      </section>

      <footer className="footer">
        <span>SupplySentry2</span>
        <span>Foundation build · 0.1.0</span>
      </footer>
    </main>
  );
}

export default App;
