import { useState } from "react";

export default function CreateProjectModal({ open, onClose, onCreate }) {
  const [project_name, setProjectName] = useState("");
  const [github_url, setGithubUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  if (!open) return null;

  async function handleSubmit() {
    setError("");
    setLoading(true);

    try {
      await onCreate({ project_name, github_url });
      setProjectName("");
      setGithubUrl("");
      onClose();
    } catch (e) {
      setError(e.message || "Failed to create project");
      setLoading(false);
    }
  }

  return (
    <div
      role="dialog"
      aria-modal="true"
      onMouseDown={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
      style={{
        position: "fixed",
        inset: 0,
        background: "rgba(10,10,10,0.25)",
        display: "grid",
        placeItems: "center",
        padding: 18,
        zIndex: 60,
      }}
    >
      <div className="card" style={{ width: "100%", maxWidth: 520, padding: 18 }}>
        <div className="rowBetween">
          <div style={{ fontSize: 16, fontWeight: 600, letterSpacing: "-0.02em" }}>
            New project
          </div>
          <button className="btnText" onClick={onClose}>
            Close
          </button>
        </div>

        <div className="stack stackMd" style={{ marginTop: 14 }}>
          <div className="stack stackSm">
            <div className="label">Project name</div>
            <input
              className="input"
              placeholder="e.g. payments-service"
              value={project_name}
              onChange={(e) => setProjectName(e.target.value)}
            />
          </div>

          <div className="stack stackSm">
            <div className="label">GitHub URL</div>
            <input
              className="input"
              placeholder="https://github.com/org/repo"
              value={github_url}
              onChange={(e) => setGithubUrl(e.target.value)}
            />
          </div>

          {error ? <div className="errorText">{error}</div> : null}

          <div className="row" style={{ justifyContent: "flex-end", gap: 10 }}>
            <button className="btn" onClick={onClose} disabled={loading}>
              Cancel
            </button>
            <button className="btn btnPrimary" onClick={handleSubmit} disabled={loading}>
              {loading ? "Creating..." : "Create"}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
