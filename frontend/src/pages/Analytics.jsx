import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import AnalyticsChart from "../components/AnalyticsChart";
import { api } from "../services/api";

export default function Analytics() {
  const { id } = useParams();
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.analytics(id)
      .then(setData)
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, [id]);

  return (
      <main className="analytics-page">
        <Link className="back-link" to="/dashboard">← Back to dashboard</Link>
        {loading ? (
          <div className="state-card">Loading analytics...</div>
        ) : error ? (
          <div className="state-card error-state" role="alert">{error}</div>
        ) : (
          <>
            <header className="analytics-header">
              <div>
                <span className="eyebrow">LINK ANALYTICS</span>
                <h1>{data.original_url}</h1>
                <p>{data.short_code}</p>
              </div>
            </header>
            <section className="metric-grid">
              <article className="metric-card">
                <span>Total recorded clicks</span>
                <strong>{data.total_clicks}</strong>
              </article>
              <article className="metric-card">
                <span>Created</span>
                <strong>{new Date(data.created_at).toLocaleDateString()}</strong>
              </article>
            </section>
            <section className="chart-card">
              <div className="chart-heading">
                <h2>Clicks over time</h2>
                <span>Last 30 days</span>
              </div>
              <AnalyticsChart points={data.points} />
            </section>
          </>
        )}
      </main>
  );
}
