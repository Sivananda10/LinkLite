import { Link, useNavigate } from "react-router-dom";

export default function Navbar({ authenticated = false }) {
  const navigate = useNavigate();
  function logout() {
    localStorage.removeItem("linklite_token");
    navigate("/login");
  }

  return (
    <nav className="navbar" aria-label="Main navigation">
      <Link className="brand" to={authenticated ? "/dashboard" : "/"}>
        <span className="brand-mark" aria-hidden="true">L</span>
        <span>LinkLite</span>
      </Link>
      <div className="nav-actions">
        {authenticated ? (
          <button className="button ghost" type="button" onClick={logout}>Log out</button>
        ) : (
          <>
            <Link className="button ghost" to="/login">Sign in</Link>
            <Link className="button primary" to="/register">Get started</Link>
          </>
        )}
      </div>
    </nav>
  );
}
