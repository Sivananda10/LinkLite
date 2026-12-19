import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../services/api";

export default function Settings() {
  const navigate = useNavigate();
  const [status, setStatus] = useState("not-checked");
  const [checking, setChecking] = useState(false);

  async function checkApi() {
    setChecking(true);
    setStatus("checking");
    try {
      await api.health();
      setStatus("online");
    } catch {
      setStatus("offline");
    } finally {
      setChecking(false);
    }
  }

  function logout() {
    localStorage.removeItem("linklite_token");
    navigate("/login");
  }

  return (
    <main className="workspace-content settings-page">
      <header className="dashboard-header">
        <div><span className="eyebrow">PREFERENCES</span><h1>Settings</h1></div>
      </header>
      <section className="settings-card">
        <div>
          <h2>Service status</h2>
          <p>Check that LinkLite can reach its API.</p>
        </div>
        <div className="settings-action">
          {status === "online" && <span className="service-status online">API online</span>}
          {status === "offline" && <span className="service-status offline">API unavailable</span>}
          {status === "checking" && <span className="service-status">Checking...</span>}
          <button className="button primary" type="button" onClick={checkApi} disabled={checking}>
            {checking ? "Checking..." : "Check connection"}
          </button>
        </div>
      </section>
      <section className="settings-card account-settings">
        <div>
          <h2>Account session</h2>
          <p>Sign out of this LinkLite account on this device.</p>
        </div>
        <button className="button outline-danger" type="button" onClick={logout}>Log out</button>
      </section>
    </main>
  );
}
