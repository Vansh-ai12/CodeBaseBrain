import { useMemo, useState } from "react";

function Section({ title, body }) {
  const [open, setOpen] = useState(false);

  return (
    <div className="card" style={{ padding: 16 }}>
      <button
        className="btnText"
        onClick={() => setOpen((v) => !v)}
        style={{
          width: "100%",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          padding: 0,
          background: "transparent",
        }}
      >
        <span style={{ fontWeight: 600, letterSpacing: "-0.02em", color: "var(--text-primary)" }}>
          {title}
        </span>
        <span className="muted" style={{ fontSize: 12 }}>
          {open ? "Hide" : "Show"}
        </span>
      </button>

      {open ? (
        <div
          className="secondary"
          style={{
            marginTop: 10,
            fontSize: 13,
            lineHeight: "24px",
            whiteSpace: "pre-wrap",
          }}
        >
          {body}
        </div>
      ) : null}
    </div>
  );
}

export default function AnalysisPanel({ analysis }) {
  const sections = useMemo(() => {
    if (!analysis) return [];
    const map = [
      ["Section Detected", analysis.section_detected],
      ["AI Summary", analysis.ai_summary],
      ["Architecture", analysis.architecture_explanation],
      ["Dependencies", analysis.dependency_mapping],
      ["Auth Flow", analysis.authentication_flow],
      ["Modules", analysis.module_summary],
    ];
    return map.filter(([, v]) => typeof v === "string" && v.trim().length > 0);
  }, [analysis]);

  if (!analysis) return null;

  return (
    <div className="stack stackMd">
      {sections.map(([title, body]) => (
        <Section key={title} title={title} body={body} />
      ))}
    </div>
  );
}
