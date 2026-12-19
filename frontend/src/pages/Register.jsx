import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import Navbar from "../components/Navbar";
import { api } from "../services/api";

export default function Register() {
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmation, setConfirmation] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(event) {
    event.preventDefault();
    setError("");
    if (password !== confirmation) {
      setError("Passwords do not match");
      return;
    }
    setLoading(true);
    try {
      const data = await api.register(email, password);
      localStorage.setItem("linklite_token", data.access_token);
      navigate("/dashboard");
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="auth-shell">
      <Navbar />
      <main className="auth-main">
        <form className="auth-card" onSubmit={submit}>
          <span className="eyebrow">GET STARTED</span>
          <h1>Create your account</h1>
          <label htmlFor="register-email">Email</label>
          <input id="register-email" type="email" required value={email} onChange={(e) => setEmail(e.target.value)} />
          <label htmlFor="register-password">Password</label>
          <input id="register-password" type="password" minLength="8" required value={password} onChange={(e) => setPassword(e.target.value)} />
          <label htmlFor="register-confirm">Confirm password</label>
          <input id="register-confirm" type="password" minLength="8" required value={confirmation} onChange={(e) => setConfirmation(e.target.value)} />
          {error && <p className="form-error" role="alert">{error}</p>}
          <button className="button primary full" type="submit" disabled={loading}>
            {loading ? "Creating account..." : "Create account"}
          </button>
          <p className="auth-switch">Already have an account? <Link to="/login">Sign in</Link></p>
        </form>
      </main>
    </div>
  );
}
