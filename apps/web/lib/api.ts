const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8001";

export const EXPECTED_RENDER_PIPELINE_VERSION = "burn-subtitle-v3";

export interface ImageTransform {
  x: number;
  y: number;
  scale: number;
  opacity: number;
}

export interface Scene {
  id: string;
  startTimeSec: number;
  endTimeSec: number;
  subtitle: string;
  ttsText: string;
  imagePrompt: string;
  imageUrl: string | null;
  imageTransform: ImageTransform;
}

export interface ProjectScript {
  title: string;
  aspectRatio: string;
  totalDurationSec: number;
  maxScenes: number;
  scenes: Scene[];
}

export interface Project {
  id: string;
  topic: string;
  script: ProjectScript;
  video_url?: string | null;
  status: string;
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options?.headers,
    },
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail ?? "Request failed");
  }
  return res.json();
}

export async function getHealth() {
  return request<{
    status: string;
    gemini_configured: boolean;
    pexels_configured: boolean;
    render_pipeline_version?: string;
  }>("/health");
}

export async function generateProject(topic: string) {
  return request<{ project_id: string; script: ProjectScript }>(
    "/api/v1/projects/generate",
    { method: "POST", body: JSON.stringify({ topic }) }
  );
}

export async function getProject(id: string) {
  return request<Project>(`/api/v1/projects/${id}`);
}

export async function patchProject(id: string, scenes: Scene[]) {
  return request<{ project: Project; saved_to: string }>(`/api/v1/projects/${id}`, {
    method: "PATCH",
    body: JSON.stringify({ scenes }),
  });
}

export async function renderProject(id: string) {
  return request<{ video_url: string; status: string }>(
    `/api/v1/render/${id}`,
    { method: "POST" }
  );
}

export function fullVideoUrl(relativePath: string, cacheBust = false) {
  const base = `${API_BASE}${relativePath}`;
  return cacheBust ? `${base}?t=${Date.now()}` : base;
}
