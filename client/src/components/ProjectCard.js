import Link from "next/link";

export default function ProjectCard({ project, embeddingStatus }) {
  const badge =
    embeddingStatus === "SUCCESS"
      ? { label: "Ready", className: "pill pillSuccess" }
      : embeddingStatus === "FAILURE"
        ? { label: "Index failed", className: "pill pillDanger" }
        : embeddingStatus
          ? { label: "Indexing", className: "pill pillPending" }
          : null;

  return (
    <Link href={`/project/${project.pid}`}>
      <div className="card" style={{ padding: 16 }}>
        <div className="rowBetween" style={{ gap: 12 }}>
          <div style={{ fontWeight: 600, letterSpacing: "-0.02em" }}>
            {project.project_name}
          </div>
          {badge ? <div className={badge.className}>{badge.label}</div> : null}
        </div>

        <div className="muted" style={{ fontSize: 13, marginTop: 8, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>
          {project.github_url}
        </div>

        <div className="secondary" style={{ fontSize: 13, marginTop: 12, lineHeight: "22px" }}>
          {project.repo_summary || "Repository summary will appear after indexing."}
        </div>
      </div>
    </Link>
  );
}