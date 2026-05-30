"use client";

import { useState } from "react";
import Link from "next/link";
import { signup } from "@/lib/api";

export default function SignupPage() {
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSignup() {
    setError("");
    setLoading(true);

    try {
      const res = await signup({ username, email, password });

      if (res.access_token) {
        localStorage.setItem("token", res.access_token);
        window.location.href = "/dashboard";
        return;
      }

      window.location.href = "/login";
    } catch (e) {
      setError(e.message || "Signup failed");
      setLoading(false);
    }
  }

  return (
    <div className="page" style={{ display: "grid", placeItems: "center" }}>
      <div className="card" style={{ width: "100%", maxWidth: 420, padding: 22 }}>
        <div style={{ fontSize: 22, fontWeight: 600, letterSpacing: "-0.02em" }}>
          Create account
        </div>

        <div className="stack stackMd" style={{ marginTop: 16 }}>
          <div className="stack stackSm">
            <div className="label">Name</div>
            <input
              className="input"
              placeholder="Your name"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              autoComplete="name"
            />
          </div>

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
              placeholder="Create a password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete="new-password"
            />
          </div>

          {error ? <div className="errorText">{error}</div> : null}

          <button
            onClick={handleSignup}
            className="btn btnPrimary"
            disabled={loading}
            style={{ width: "100%" }}
          >
            {loading ? "Creating..." : "Create account"}
          </button>

          <div className="muted" style={{ fontSize: 13, textAlign: "center" }}>
            Already have an account?{" "}
            <Link href="/login" style={{ color: "var(--accent)", fontWeight: 500 }}>
              Log in
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
