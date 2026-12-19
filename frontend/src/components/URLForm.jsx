import { useState } from "react";
import { api } from "../services/api";

const publicBaseUrl = import.meta.env.VITE_PUBLIC_BASE_URL || "http://localhost:8000";

export default function URLForm({ onCreated, allowCustomAlias = false }) {
  const [url, setUrl] = useState("");
  const [alias, setAlias] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function submit(event) {
    event.preventDefault();
    setError("");
    setLoading(true);
    try {
      const link = await api.shorten(url, allowCustomAlias ? alias : null);
      setUrl("");
      setAlias("");
      onCreated?.(link);
    } catch (err) {
      setError(err.status === 401 ? "Your session has expired. Please sign in again." : err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <form className={`shorten-form${allowCustomAlias ? " custom-link-form" : ""}`} onSubmit={submit}>
      <div className="destination-field">
        <label className="field-label" htmlFor="destination-url">Destination URL</label>
        <div className="shorten-row">
          <input
            id="destination-url"
            type="url"
            required
            value={url}
            onChange={(event) => setUrl(event.target.value)}
            placeholder="Paste the link you want to shorten"
          />
          {!allowCustomAlias && (
            <button className="button primary shorten-button" type="submit" disabled={loading}>
              {loading ? "Creating..." : "Create link"}
            </button>
          )}
        </div>
      </div>
      {allowCustomAlias && (
        <div className="alias-field">
          <label className="field-label alias-label" htmlFor="custom-alias">Custom Link Name</label>
          <div className="alias-input-wrap">
            <span className="alias-origin">{new URL(publicBaseUrl).host}/</span>
            <input
              id="custom-alias"
              type="text"
              required
              value={alias}
              onChange={(event) => setAlias(event.target.value)}
              placeholder="my-link"
              maxLength={32}
              pattern="[A-Za-z0-9_\-]{1,32}"
              title="Use 1-32 letters, numbers, hyphens, or underscores. The name is used exactly as entered."
              aria-describedby="alias-hint"
            />
          </div>
          <p className="field-hint" id="alias-hint">Allowed: letters, numbers, hyphens, and underscores. Your name is used exactly as entered, with no added characters.</p>
        </div>
      )}
      {allowCustomAlias && (
        <button className="button primary shorten-button custom-link-submit" type="submit" disabled={loading}>
          {loading ? "Creating..." : "Create link"}
        </button>
      )}
      {error && <p className="form-error" role="alert">{error}</p>}
    </form>
  );
}
