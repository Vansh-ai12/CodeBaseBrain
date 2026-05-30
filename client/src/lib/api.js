const API_BASE = "http://localhost:8000";

export function getToken() {
  return localStorage.getItem("token");
}

function buildError(payload, fallbackMessage) {
  const message =
    payload?.detail ||
    payload?.message ||
    fallbackMessage ||
    "Request failed";
  const err = new Error(message);
  err.payload = payload;
  return err;
}

export async function fetchWithAuth(endpoint, options = {}) {
  const token = getToken();
  if (!token) {
    throw new Error("Not authenticated. Please log in again.");
  }

  let response;
  try {
    response = await fetch(`${API_BASE}${endpoint}`, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
        ...(options.headers || {}),
      },
    });
  } catch (e) {
    // Usually indicates server down, CORS/network block, or browser interruption.
    throw new Error(
      `Failed to reach backend at ${API_BASE}. Is FastAPI running on :8000 and CORS enabled?`
    );
  }

  if (response.status === 401) {
    localStorage.removeItem("token");
    window.location.href = "/login";
    throw new Error("Session expired. Please log in again.");
  }

  const payload = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw buildError(payload, "Request failed");
  }

  return payload;
}

export async function signup({ username, email, password }) {
  const response = await fetch(`${API_BASE}/user/signup`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ username, email, password }),
  });

  const payload = await response.json().catch(() => ({}));
  if (!response.ok) throw buildError(payload, "Signup failed");
  return payload;
}

export async function login({ email, password }) {
  const response = await fetch(`${API_BASE}/user/login`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ email, password }),
  });

  const payload = await response.json().catch(() => ({}));
  if (!response.ok) throw buildError(payload, "Login failed");
  return payload;
}

export async function getProjects() {
  return fetchWithAuth("/projects/");
}

export async function createProject({ project_name, github_url }) {
  return fetchWithAuth("/projects/create", {
    method: "POST",
    body: JSON.stringify({ project_name, github_url }),
  });
}

export async function getProject(id) {
  return fetchWithAuth(`/projects/${id}`);
}

export async function deleteProject(id) {
  return fetchWithAuth(`/projects/${id}`, {
    method: "DELETE",
  });
}

export async function startAnalysis(projectId, userQuery) {
  return fetchWithAuth(
    `/projects/${projectId}/analysis?user_query=${encodeURIComponent(userQuery)}`,
    {
      method: "POST",
    }
  );
}

export async function getTaskStatus(taskId) {
  return fetchWithAuth(`/projects/tasks/${taskId}`);
}

export async function getAnalyses(projectId) {
  return fetchWithAuth(`/projects/${projectId}/analysis`);
}

export async function getAnalysis(projectId, analysisId) {
  return fetchWithAuth(`/projects/${projectId}/analysis/${analysisId}`);
}

export async function deleteAnalysis(
  projectId,
  analysisId
) {
  return fetchWithAuth(
    `/projects/${projectId}/analysis/${analysisId}`,
    {
      method: "DELETE",
    }
  );
}

