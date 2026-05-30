"use client";

import { useEffect, useState } from "react";
import Navbar from "@/components/Navbar";
import ProjectCard from "@/components/ProjectCard";
import CreateProjectModal from "@/components/CreateProjectModal";
import ProtectedRoute from "@/components/ProtectedRoute";
import { createProject, getProjects, getTaskStatus } from "@/lib/api";

export default function DashboardPage() {
  const [projects, setProjects] = useState([]);
  const [modalOpen, setModalOpen] = useState(false);
  const [embeddingTaskByProjectId, setEmbeddingTaskByProjectId] = useState({});
  const [embeddingStatusByProjectId, setEmbeddingStatusByProjectId] = useState({});

  useEffect(() => {
    loadProjects();
  }, []);

  async function loadProjects() {
    const response = await getProjects();

    setProjects(response.projects || []);
  }

  async function handleCreateProject({ project_name, github_url }) {
    const res = await createProject({ project_name, github_url });
    const projectId = res?.data?.project_id;
    const embeddingTaskId = res?.data?.embedding_task_id;

    await loadProjects();

    if (projectId && embeddingTaskId) {
      setEmbeddingTaskByProjectId((m) => ({ ...m, [projectId]: embeddingTaskId }));
      setEmbeddingStatusByProjectId((m) => ({ ...m, [projectId]: "PENDING" }));
    }
  }

  useEffect(() => {
    const entries = Object.entries(embeddingTaskByProjectId);
    if (entries.length === 0) return;

    const interval = setInterval(async () => {
      for (const [projectId, taskId] of entries) {
        try {
          const status = await getTaskStatus(taskId);
          setEmbeddingStatusByProjectId((m) => ({ ...m, [projectId]: status.status }));
          if (status.status === "SUCCESS" || status.status === "FAILURE") {
            await loadProjects();
          }
        } catch {
          // keep last known status
        }
      }
    }, 2500);

    return () => clearInterval(interval);
  }, [embeddingTaskByProjectId]);

  return (
    <ProtectedRoute>
      <main className="page">
        <Navbar />

        <div className="container" style={{ paddingTop: 26, paddingBottom: 50 }}>
          <div className="rowBetween" style={{ marginBottom: 16 }}>
            <div style={{ fontSize: 26, fontWeight: 600, letterSpacing: "-0.03em" }}>
              Projects
            </div>
            <button className="btn btnPrimary" onClick={() => setModalOpen(true)}>
              New project
            </button>
          </div>

          {projects.length === 0 ? (
            <div className="card" style={{ padding: 18 }}>
              <div style={{ fontWeight: 600, letterSpacing: "-0.02em" }}>
                No projects yet.
              </div>
              <div className="secondary" style={{ marginTop: 6, lineHeight: "24px" }}>
                Create your first project to index a repository and start analysis.
              </div>
              <div style={{ marginTop: 14 }}>
                <button className="btn btnPrimary" onClick={() => setModalOpen(true)}>
                  Create project
                </button>
              </div>
            </div>
          ) : (
            <div className="gridCards">
              {projects.map((project) => (
                <ProjectCard
                  key={project.pid}
                  project={project}
                  embeddingStatus={embeddingStatusByProjectId[project.pid]}
                />
              ))}
            </div>
          )}
        </div>

        <CreateProjectModal
          open={modalOpen}
          onClose={() => setModalOpen(false)}
          onCreate={handleCreateProject}
        />
      </main>
    </ProtectedRoute>
  );
}
