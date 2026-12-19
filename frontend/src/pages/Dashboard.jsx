import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import URLForm from "../components/URLForm";
import URLCard from "../components/URLCard";
import Icon from "../components/Icon";
import { api } from "../services/api";

const linkTools = [
  { name: "Copy", icon: "copy", description: "Copy a short URL to your clipboard." },
  { name: "Share", icon: "share", description: "Send a link with your device's share options." },
  { name: "Analytics", icon: "dashboard", description: "Review traffic and activity over time." },
  { name: "Delete", icon: "trash", description: "Remove a link you no longer need." },
  { name: "Clicks", icon: "dashboard", description: "See how many visits each link receives." },
];

export default function Dashboard({ section = "dashboard" }) {
  const navigate = useNavigate();
  const [data, setData] = useState({ items: [], total: 0, total_clicks: 0, page: 1, pages: 0 });
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [latest, setLatest] = useState(null);
  const [sortBy, setSortBy] = useState("created");
  const isDashboard = section === "dashboard";
  const isCustomPage = section === "custom-link";
  const isLinksPage = section === "links";

  async function load(page = 1, selectedSection = section) {
    setLoading(true);
    setError("");
    try {
      const selectedType = selectedSection === "custom-link"
        ? "custom"
        : selectedSection === "links"
          ? "generated"
          : null;
      const pageSize = selectedSection === "dashboard" ? 100 : 10;
      setData(await api.listUrls(page, pageSize, selectedType));
    } catch (err) {
      if (err.status === 401) {
        localStorage.removeItem("linklite_token");
        navigate("/login");
        return;
      }
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    setLatest(null);
    load(1, section);
  }, [section]);

  async function remove(id) {
    try {
      await api.deleteUrl(id);
      setLatest(null);
      await load(data.page, section);
    } catch (err) {
      setError(err.message);
    }
  }

  function created(link) {
    setLatest(link);
    load(1, section);
  }

  const orderedLinks = [...data.items].sort((a, b) =>
    sortBy === "clicks"
      ? b.click_count - a.click_count
      : new Date(b.created_at) - new Date(a.created_at)
  );
  const bars = orderedLinks.slice(0, 12);
  const maxClicks = Math.max(...bars.map((item) => item.click_count), 0);
  const recentLinks = [...data.items].sort(
    (a, b) => new Date(b.created_at) - new Date(a.created_at)
  );
  const linkCollection = (
    <>
      {loading ? (
        <div className="state-card">Loading links...</div>
      ) : error ? (
        <div className="state-card error-state" role="alert">{error}</div>
      ) : recentLinks.length === 0 ? (
        <div className="state-card empty-state"><div className="empty-icon">↗</div><h2>No links yet</h2><p>Create your first short link to see it here.</p></div>
      ) : (
        <section className="link-list" aria-label="Short links">
          {recentLinks.map((link) => <URLCard key={link.id} link={link} onDelete={remove} />)}
        </section>
      )}
      {data.pages > 1 && (
        <div className="pagination">
          <button className="button ghost" type="button" disabled={data.page === 1} onClick={() => load(data.page - 1, section)}>Previous</button>
          <span>Page {data.page} of {data.pages}</span>
          <button className="button ghost" type="button" disabled={data.page === data.pages} onClick={() => load(data.page + 1, section)}>Next</button>
        </div>
      )}
    </>
  );

  return (
      <main className={`workspace-content${isDashboard ? " dashboard-home" : ""}${isLinksPage ? " links-page" : ""}${isCustomPage ? " custom-links-page" : ""}`}>
        <header className="dashboard-header">
          <div>
            <span className="eyebrow">{isCustomPage ? "MAKE IT YOURS" : section === "links" ? "YOUR LIBRARY" : "OVERVIEW"}</span>
            <h1>{isCustomPage ? "Custom links" : isLinksPage ? "Your links" : "Performance"}</h1>
          </div>
          <span className="link-total">{data.total} links</span>
        </header>
        {isCustomPage ? (
          <>
            <section className="custom-page-card">
              <div className="panel-title">
                <span className="panel-icon link-panel-icon">↗</span>
                <div><h2>Create a custom link</h2><p>Choose the exact name that appears after your domain.</p></div>
              </div>
              <URLForm allowCustomAlias onCreated={created} />
              {latest && <div className="success-result" role="status"><span>Custom link ready</span><strong>{latest.short_url}</strong></div>}
            </section>
            <section className="link-collection custom-link-collection">
              <div className="section-heading">
                <div><span className="eyebrow">CUSTOM LINKS</span><h2>Your custom links</h2></div>
                <span>{data.total} {data.total === 1 ? "result" : "results"}</span>
              </div>
              {linkCollection}
            </section>
          </>
        ) : isLinksPage ? (
          <div className="workspace-grid">
            <section className="performance-column">
              <section className="link-collection">
                <div className="section-heading">
                  <div><span className="eyebrow">AUTOMATIC LINKS</span><h2>Generated links</h2></div>
                  <span>{data.total} {data.total === 1 ? "result" : "results"}</span>
                </div>
                {linkCollection}
              </section>
            </section>
            <aside className="create-column">
              <section className="create-panel">
                <div className="panel-title">
                  <span className="panel-icon">＋</span>
                  <div><h2>Create new link</h2><p>Shorten a destination URL with an automatic code.</p></div>
                </div>
                {latest && <div className="latest-link"><span>Latest link</span><strong>{latest.short_url}</strong></div>}
                <URLForm onCreated={created} />
              </section>
            </aside>
          </div>
        ) : (
          <>
            <div className="workspace-grid dashboard-overview-grid">
              <section className="performance-column">
                <section className="performance-panel">
                  <div className="performance-heading">
                    <div><span className="eyebrow">PERFORMANCE</span><h2>Link activity</h2></div>
                    <div className="chart-controls" role="group" aria-label="Sort links">
                      <button className={sortBy === "created" ? "selected" : ""} type="button" onClick={() => setSortBy("created")}>Date created</button>
                      <button className={sortBy === "clicks" ? "selected" : ""} type="button" onClick={() => setSortBy("clicks")}>Top performing</button>
                    </div>
                  </div>
                  <div className="stat-strip">
                    <div className="stat-item">
                      <span className="stat-icon">↗</span>
                      <span><small>Total clicks</small><strong>{data.total_clicks.toLocaleString()}</strong></span>
                    </div>
                    <div className="stat-item">
                      <span className="stat-icon secondary">⌁</span>
                      <span><small>Active links</small><strong>{data.total.toLocaleString()}</strong></span>
                    </div>
                  </div>
                  <div className="activity-chart" aria-label="Clicks by link">
                    {bars.length === 0 ? (
                      <div className="chart-empty">Add a link from the Links page to see activity here.</div>
                    ) : (
                      <>
                        <div className="chart-y-labels"><span>{maxClicks}</span><span>{Math.round(maxClicks * .66)}</span><span>{Math.round(maxClicks * .33)}</span><span>0</span></div>
                        <div className="bar-chart">
                          {bars.map((link) => (
                            <div className="bar-item" key={link.id} title={`${link.short_code}: ${link.click_count} clicks`}>
                              <span className="bar-count">{link.click_count}</span>
                              <i style={{ height: `${link.click_count ? Math.max(4, (link.click_count / maxClicks) * 100) : 0}%` }} />
                              <span className="bar-label">{link.short_code}</span>
                            </div>
                          ))}
                        </div>
                      </>
                    )}
                  </div>
                </section>
              </section>
              <aside className="project-purpose-panel">
                <span className="eyebrow">WHY LINKLITE?</span>
                <h2>Make every link easier to share and measure.</h2>
                <p>LinkLite turns long URLs into simple links, keeps them organized, and helps you understand the visits they receive.</p>
                <div className="purpose-highlight">
                  <span className="purpose-mark">↗</span>
                  <span><strong>One place for your links</strong><small>Create, share, and track them with ease.</small></span>
                </div>
              </aside>
            </div>
            <section className="dashboard-tool-guide" aria-labelledby="link-tools-title">
              <div className="tool-guide-heading">
                <span className="eyebrow">LINK TOOLS</span>
                <h2 id="link-tools-title">What you can do with a link</h2>
              </div>
              <div className="tool-guide-grid">
                {linkTools.map((tool) => (
                  <article className="tool-guide-card" key={tool.name}>
                    <span className="tool-guide-icon"><Icon name={tool.icon} size={16} /></span>
                    <span><strong>{tool.name}</strong><small>{tool.description}</small></span>
                  </article>
                ))}
              </div>
            </section>
          </>
        )}
      </main>
  );
}
