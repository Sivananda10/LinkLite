import { useState } from "react";
import { Link } from "react-router-dom";
import Icon from "./Icon";

export default function URLCard({ link, onDelete }) {
  const [copyText, setCopyText] = useState("Copy");

  async function copy() {
    try {
      await navigator.clipboard.writeText(link.short_url);
      setCopyText("Copied!");
      window.setTimeout(() => setCopyText("Copy"), 1600);
    } catch {
      setCopyText("Copy failed");
    }
  }

  async function share() {
    try {
      if (navigator.share) {
        await navigator.share({ title: "LinkLite link", url: link.short_url });
        return;
      }
      await copy();
    } catch {
      setCopyText("Share cancelled");
      window.setTimeout(() => setCopyText("Copy"), 1600);
    }
  }

  function remove() {
    if (window.confirm("Delete this short link? This cannot be undone.")) {
      onDelete(link.id);
    }
  }

  return (
    <article className="link-card">
      <div className="link-main">
        <div className="favicon" aria-hidden="true"><Icon name="links" /></div>
        <div className="link-copy">
          <a className="short-link" href={link.short_url} target="_blank" rel="noreferrer">
            {link.short_url}
          </a>
          <p className="original-link" title={link.original_url}>{link.original_url}</p>
        </div>
      </div>
      <div className="link-meta">
        <span>{new Date(link.created_at).toLocaleDateString()}</span>
        <strong>{link.click_count} {link.click_count === 1 ? "click" : "clicks"}</strong>
      </div>
      <div className="card-actions">
        <button className="icon-button" type="button" onClick={copy} title={copyText} aria-label="Copy short link"><Icon name="copy" /></button>
        <button className="icon-button" type="button" onClick={share} title="Share short link" aria-label="Share short link"><Icon name="share" /></button>
        <Link className="icon-button" to={`/analytics/${link.id}`} title="View analytics" aria-label="View analytics"><Icon name="dashboard" /></Link>
        <button className="icon-button danger" type="button" onClick={remove} title="Delete link" aria-label="Delete link"><Icon name="trash" /></button>
      </div>
      {copyText !== "Copy" && <span className="card-feedback" role="status">{copyText}</span>}
    </article>
  );
}
