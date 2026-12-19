import { Navigate, Route, Routes, useLocation } from "react-router-dom";
import { useEffect } from "react";
import Navbar from "./components/Navbar";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Dashboard from "./pages/Dashboard";
import Analytics from "./pages/Analytics";
import WorkspaceLayout from "./components/WorkspaceLayout";
import Settings from "./pages/Settings";

function isAuthenticated() {
  return Boolean(localStorage.getItem("linklite_token"));
}

function ProtectedRoute({ children }) {
  return isAuthenticated() ? children : <Navigate to="/login" replace />;
}

function ScrollToTop() {
  const { pathname } = useLocation();

  useEffect(() => {
    window.scrollTo(0, 0);
  }, [pathname]);

  return null;
}

function Landing() {
  return (
    <div className="landing">
      <Navbar />
      <main className="hero">
        <section className="hero-copy">
          <span className="eyebrow">SMALL LINKS. BIG POSSIBILITIES.</span>
          <h1>Make every link <em>count.</em></h1>
          <p>Turn long URLs into clean, shareable links—and understand every click.</p>
          <div className="hero-actions">
            <a className="button primary large" href="/register">Create a free account</a>
            <a className="button ghost large" href="/login">Sign in</a>
          </div>
        </section>
        <section className="hero-preview" aria-label="LinkLite preview">
          <div className="preview-card">
            <div className="preview-top">
              <span className="preview-dot"></span>
              <span className="preview-dot"></span>
              <span className="preview-dot"></span>
            </div>
            <div className="preview-url">https://example.com/very/long/article-title</div>
            <div className="preview-result">
              <span>linklite.app/my-link</span>
              <span className="preview-copy-label">Ready to share</span>
            </div>
            <div className="preview-stats">
              <div><strong>1,248</strong><span>Total clicks</span></div>
              <div className="mini-chart" aria-hidden="true">
                <i></i><i></i><i></i><i></i><i></i><i></i><i></i>
              </div>
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}

export default function App() {
  return (
    <>
      <ScrollToTop />
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/dashboard" element={<ProtectedRoute><WorkspaceLayout pageTitle="LinkLite"><Dashboard /></WorkspaceLayout></ProtectedRoute>} />
        <Route path="/links" element={<ProtectedRoute><WorkspaceLayout pageTitle="LinkLite"><Dashboard section="links" /></WorkspaceLayout></ProtectedRoute>} />
        <Route path="/custom-link" element={<ProtectedRoute><WorkspaceLayout pageTitle="LinkLite"><Dashboard section="custom-link" /></WorkspaceLayout></ProtectedRoute>} />
        <Route path="/settings" element={<ProtectedRoute><WorkspaceLayout pageTitle="LinkLite"><Settings /></WorkspaceLayout></ProtectedRoute>} />
        <Route path="/analytics/:id" element={<ProtectedRoute><WorkspaceLayout pageTitle="LinkLite"><Analytics /></WorkspaceLayout></ProtectedRoute>} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </>
  );
}
