"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";

import Navbar from "@/components/Navbar";
import ProcessingSteps from "@/components/ProcessingSteps";
import ProtectedRoute from "@/components/ProtectedRoute";
import AnalysisPanel from "@/components/AnalysisPanel";

import {
  getProject,
  startAnalysis,
  getTaskStatus,
  getAnalyses,
  getAnalysis,
  deleteAnalysis,
} from "@/lib/api";

import ReactMarkdown from "react-markdown";

import { useRouter } from "next/navigation";

export default function ProjectDetailPage() {
  const params = useParams();

  const [project, setProject] = useState(null);

  const [query, setQuery] = useState("");

  const [loading, setLoading] = useState(false);

  const [analysis, setAnalysis] = useState(null);
  const [taskStatus, setTaskStatus] = useState(null);
  const [analyses, setAnalyses] = useState([]);
  const [summaryOpen, setSummaryOpen] = useState(false);

  const [error, setError] = useState("");

  const [historyOpen, setHistoryOpen] = useState(false);

  useEffect(() => {
    loadProject();
    loadAnalyses();
  }, []);

  const router = useRouter();

  async function loadProject() {
    try {
      const response = await getProject(params.id);

      setProject(response);
    } catch (error) {
      console.error(error);

      setError("Failed to load project");
    }
  }

  async function loadAnalyses() {
    try {
      const res = await getAnalyses(params.id);
      setAnalyses(res.analyses || []);
    } catch {
      // ignore
    }
  }

  async function handleAnalysis() {
    if (!query.trim()) {
      setError("Please enter a query");

      return;
    }

    setLoading(true);

    setError("");

    setAnalysis(null);
    setTaskStatus({ status: "PENDING" });

    try {
      const response = await startAnalysis(params.id, query);

      const taskId = response.task_id;

      if (!taskId) {
        setLoading(false);

        setError("Task creation failed");

        return;
      }

      const interval = setInterval(
        async () => {
          try {
            const taskResponse = await getTaskStatus(taskId);

            setTaskStatus(taskResponse);

            if (taskResponse.status === "SUCCESS") {
              clearInterval(interval);

              const result = taskResponse.result;
              if (result?.analysis_id) {
                const a = await getAnalysis(params.id, result.analysis_id);
                setAnalysis(a);
                await loadAnalyses();
              } else if (result?.type === "repository_summary") {
                setAnalysis({
                  ai_summary: result.summary,
                });
              } else {
                setAnalysis(result);
              }

              setLoading(false);
            }

            if (taskResponse.status === "FAILURE") {
              clearInterval(interval);

              setLoading(false);

              setError(
                typeof taskResponse.result === "string"
                  ? taskResponse.result
                  : "Analysis failed",
              );
            }
          } catch (error) {
            clearInterval(interval);

            setLoading(false);

            setError("Task polling failed");

            console.error(error);
          }
        },

        2500,
      );
    } catch (error) {
      setLoading(false);

      setError(error?.message || "Failed to start analysis");

      console.error(error);
    }
  }

  async function openAnalysis(analysisId) {
    try {
      const a = await getAnalysis(params.id, analysisId);
      setAnalysis(a);
    } catch (e) {
      setError(e.message || "Failed to load analysis");
    }
  }

  async function handleDeleteAnalysis(analysisId) {
    const confirmed = window.confirm("Delete this analysis?");

    if (!confirmed) return;

    try {
      await deleteAnalysis(params.id, analysisId);

      await loadAnalyses();

      if (analysis?.analysis_id === analysisId) {
        setAnalysis(null);
      }
    } catch (e) {
      setError(e.message || "Failed to delete analysis");
    }
  }

  return (
    <ProtectedRoute>
      <main className="page">
        <Navbar />

        <div
          className="container"
          style={{ paddingTop: 22, paddingBottom: 60, maxWidth: 980 }}
        >
          <div
            className="rowBetween"
            style={{
              alignItems: "center",
              marginBottom: 8,
            }}
          >
            <div className="muted" style={{ fontSize: 13 }}>
              Projects <span className="muted">/</span>{" "}
              <span style={{ color: "var(--text-secondary)" }}>
                {project?.project_name || "Project"}
              </span>
            </div>

            <button
              onClick={() => router.push("/dashboard")}
              className="btn btnPrimary"
              style={{
                padding: "8px 14px",
                fontSize: "13px",
                borderRadius: "8px",
              }}
            >
              ← Dashboard
            </button>
          </div>

          {project ? (
            <div style={{ marginTop: 10 }}>
              <div
                style={{
                  fontSize: 34,
                  fontWeight: 600,
                  letterSpacing: "-0.04em",
                }}
              >
                {project.project_name}
              </div>

              <a
                href={project.github_url}
                target="_blank"
                rel="noreferrer"
                style={{
                  display: "inline-block",
                  marginTop: 10,
                  fontSize: 13,
                  color: "var(--accent)",
                }}
              >
                {project.github_url}
              </a>

              <div className="card" style={{ padding: 16, marginTop: 14 }}>
                <div className="rowBetween">
                  <div style={{ fontWeight: 600, letterSpacing: "-0.02em" }}>
                    Repository summary
                  </div>
                  <button
                    className="btnText"
                    onClick={() => setSummaryOpen((v) => !v)}
                  >
                    {summaryOpen ? "Collapse" : "Expand"}
                  </button>
                </div>
                {summaryOpen ? (
                  <div
                    className="secondary"
                    style={{
                      marginTop: 10,
                      whiteSpace: "pre-wrap",
                      lineHeight: "24px",
                      fontSize: 13,
                    }}
                  >
                    <ReactMarkdown>
                      {project.repo_summary ||
                        "Repository summary will appear after indexing."}
                    </ReactMarkdown>
                  </div>
                ) : null}
              </div>
            </div>
          ) : null}

          <div className="card" style={{ padding: 16, marginTop: 18 }}>
            <div style={{ fontWeight: 600, letterSpacing: "-0.02em" }}>
              AI analysis
            </div>
            <div
              className="row"
              style={{ gap: 10, marginTop: 12, flexWrap: "wrap" }}
            >
              <div style={{ flex: "1 1 420px" }}>
                <input
                  type="text"
                  placeholder="Ask a question about this codebase..."
                  className="input"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                />
              </div>
              <button
                onClick={handleAnalysis}
                className="btn btnPrimary"
                disabled={loading}
              >
                {loading ? "Analyzing..." : "Analyze"}
              </button>
            </div>

            {error ? (
              <div className="errorText" style={{ marginTop: 10 }}>
                {error}
              </div>
            ) : null}
          </div>

          {loading ? <ProcessingSteps taskStatus={taskStatus} /> : null}

          {analysis ? (
            <div style={{ marginTop: 16 }}>
              <div className="rowBetween" style={{ marginBottom: 10 }}>
                <div
                  style={{
                    fontSize: 18,
                    fontWeight: 600,
                    letterSpacing: "-0.02em",
                  }}
                >
                  Results
                </div>
              </div>
              <AnalysisPanel analysis={analysis} />
            </div>
          ) : null}

          <div style={{ marginTop: 20 }}>
            <div className="rowBetween" style={{ marginBottom: 10 }}>
              <div
                style={{
                  fontSize: 15,
                  fontWeight: 600,
                  letterSpacing: "-0.02em",
                }}
              >
                Analysis History
              </div>

              <div
                style={{
                  display: "flex",
                  gap: "12px",
                  alignItems: "center",
                }}
              >
                <button
                  className="btnText"
                  onClick={() => setHistoryOpen(!historyOpen)}
                >
                  {historyOpen ? "Collapse" : "Expand"}
                </button>

                <button className="btnText" onClick={loadAnalyses}>
                  Refresh
                </button>
              </div>
            </div>
            {historyOpen && (
              <>
                {analyses.length === 0 ? (
                  <div className="card" style={{ padding: 14 }}>
                    <div className="secondary" style={{ fontSize: 13 }}>
                      No analyses yet.
                    </div>
                  </div>
                ) : (
                  <div className="stack stackSm">
                    {analyses
                      .slice()
                      .reverse()
                      .map((a) => (
                        <div
                          key={a.analysis_id}
                          className="card"
                          style={{ padding: 12 }}
                        >
                          <div className="rowBetween" style={{ gap: 12 }}>
                            <div
                              className="secondary"
                              style={{
                                fontSize: 13,
                                overflow: "hidden",
                                textOverflow: "ellipsis",
                                whiteSpace: "nowrap",
                              }}
                            >
                              {a.ai_summary
                                ? a.ai_summary.slice(0, 80) +
                                  (a.ai_summary.length > 80 ? "…" : "")
                                : "Analysis"}
                            </div>
                            <div
                              style={{
                                display: "flex",
                                alignItems: "center",
                                gap: "12px",
                              }}
                            >
                              <button
                                className="btnText"
                                onClick={() => openAnalysis(a.analysis_id)}
                              >
                                Open
                              </button>

                              <button
                                onClick={() =>
                                  handleDeleteAnalysis(a.analysis_id)
                                }
                                style={{
                                  border: "none",
                                  background: "transparent",
                                  cursor: "pointer",
                                  fontSize: "16px",
                                  color: "#ef4444",
                                }}
                              >
                                🗑
                              </button>
                            </div>
                          </div>
                        </div>
                      ))}
                  </div>
                )}
              </>
            )}
          </div>
        </div>
      </main>
    </ProtectedRoute>
  );
}
