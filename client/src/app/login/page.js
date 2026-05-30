"use client";

import { useState } from "react";
import { login } from "@/lib/api";
import Link from "next/link";

export default function LoginPage() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleLogin = async () => {
    setError("");
    setLoading(true);

    try {
      const response = await login({ email, password });

      localStorage.setItem("token", response.access_token);

      window.location.href = "/dashboard";
    } catch (e) {
      setError(e.message || "Login failed");
      setLoading(false);
    }
  };
  return (
    <div className="page" style={{ display: "grid", placeItems: "center" }}>
      <div className="card" style={{ width: "100%", maxWidth: 420, padding: 22 }}>
        <div style={{ fontSize: 22, fontWeight: 600, letterSpacing: "-0.02em" }}>
          Log in
        </div>

        <div className="stack stackMd" style={{ marginTop: 16 }}>
          <div className="stack stackSm">
            <div className="label">Email</div>
            <input
              className="input"
              placeholder="you@company.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              autoComplete="email"
            />
          </div>

          <div className="stack stackSm">
            <div className="label">Password</div>
            <input
              className="input"
              type="password"
              placeholder="Your password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete="current-password"
            />
          </div>

          {error ? <div className="errorText">{error}</div> : null}

          <button
            onClick={handleLogin}
            className="btn btnPrimary"
            disabled={loading}
            style={{ width: "100%" }}
          >
            {loading ? "Logging in..." : "Log in"}
          </button>

          <div className="muted" style={{ fontSize: 13, textAlign: "center" }}>
            New here?{" "}
            <Link href="/signup" style={{ color: "var(--accent)", fontWeight: 500 }}>
              Create an account
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
