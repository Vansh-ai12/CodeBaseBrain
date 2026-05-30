import { useEffect, useMemo, useState } from "react";

const DEFAULT_STEPS = [
  "Connecting to repository",
  "Indexing codebase",
  "Running AI analysis",
  "Preparing results",
];

export default function ProcessingSteps({ taskStatus }) {
  const steps = DEFAULT_STEPS;
  const [visibleCount, setVisibleCount] = useState(1);

  const phase = useMemo(() => {
    const status = taskStatus?.status;
    if (status === "SUCCESS") return { kind: "success", activeIndex: steps.length - 1 };
    if (status === "FAILURE") return { kind: "failure", activeIndex: Math.min(visibleCount - 1, steps.length - 1) };
    return { kind: "running", activeIndex: Math.min(visibleCount - 1, steps.length - 1) };
  }, [taskStatus?.status, steps.length, visibleCount]);

  useEffect(() => {
    if (taskStatus?.status === "SUCCESS" || taskStatus?.status === "FAILURE") {
      setVisibleCount(steps.length);
      return;
    }

    const t = setInterval(() => {
      setVisibleCount((c) => Math.min(steps.length, c + 1));
    }, 600);

    return () => clearInterval(t);
  }, [steps.length, taskStatus?.status]);

  const title =
    taskStatus?.status === "SUCCESS"
      ? "Analysis complete"
      : taskStatus?.status === "FAILURE"
        ? "Analysis failed"
        : "Analysis in progress";

  return (
    <div className="card" style={{ padding: 18, marginTop: 16 }}>
      <div style={{ fontWeight: 600, letterSpacing: "-0.02em" }}>{title}</div>

      <div className="stack stackSm" style={{ marginTop: 14 }}>
        {steps.slice(0, visibleCount).map((label, idx) => {
          const isComplete = taskStatus?.status === "SUCCESS" || idx < phase.activeIndex;
          const isActive = taskStatus?.status !== "SUCCESS" && taskStatus?.status !== "FAILURE" && idx === phase.activeIndex;
          const isFailed = taskStatus?.status === "FAILURE" && idx === phase.activeIndex;

          return (
            <div key={label} className="row" style={{ gap: 12, opacity: isComplete || isActive || isFailed ? 1 : 0.65 }}>
              <div className="iconCircle" style={{ borderColor: isComplete ? "rgba(16,185,129,0.45)" : undefined }}>
                {isComplete ? <div className="check" /> : isFailed ? <div className="xmark" /> : isActive ? <div className="spinner" /> : null}
              </div>
              <div style={{ fontSize: 13, color: "var(--text-secondary)" }}>{label}</div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
