"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useCallback, useEffect, useState } from "react";
import {
  EXPECTED_RENDER_PIPELINE_VERSION,
  fullVideoUrl,
  getHealth,
  getProject,
  patchProject,
  renderProject,
  type Project,
  type Scene,
} from "@/lib/api";

export default function EditorPage() {
  const params = useParams();
  const projectId = params.id as string;

  const [project, setProject] = useState<Project | null>(null);
  const [scenes, setScenes] = useState<Scene[]>([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [rendering, setRendering] = useState(false);
  const [videoUrl, setVideoUrl] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);
  const [savedPath, setSavedPath] = useState<string | null>(null);
  const [apiOutdated, setApiOutdated] = useState(false);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const health = await getHealth();
      setApiOutdated(
        health.render_pipeline_version !== EXPECTED_RENDER_PIPELINE_VERSION
      );

      const data = await getProject(projectId);
      setProject(data);
      setScenes(data.script.scenes);
      if (data.video_url) setVideoUrl(fullVideoUrl(data.video_url, true));
    } catch (err) {
      setError(err instanceof Error ? err.message : "불러오기 실패");
    } finally {
      setLoading(false);
    }
  }, [projectId]);

  useEffect(() => {
    load();
  }, [load]);

  function updateSubtitle(index: number, subtitle: string) {
    setScenes((prev) =>
      prev.map((s, i) => (i === index ? { ...s, subtitle, ttsText: subtitle } : s))
    );
  }

  async function handleSave() {
    setSaving(true);
    setError(null);
    setMessage(null);
    try {
      const result = await patchProject(projectId, scenes);
      setProject(result.project);
      setSavedPath(result.saved_to);
      setMessage("로컬 파일에 저장되었습니다.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "저장 실패");
    } finally {
      setSaving(false);
    }
  }

  async function handleRender() {
    setRendering(true);
    setError(null);
    setMessage("영상 렌더 중입니다. 3~8분 소요될 수 있습니다...");
    try {
      const result = await patchProject(projectId, scenes);
      setProject(result.project);
      setSavedPath(result.saved_to);
      const render = await renderProject(projectId);
      const url = fullVideoUrl(render.video_url, true);
      setVideoUrl(url);
      setMessage("렌더 완료! 영상은 data/outputs 폴더에도 저장됩니다.");
    } catch (err) {
      setError(err instanceof Error ? err.message : "렌더 실패");
      setMessage(null);
    } finally {
      setRendering(false);
    }
  }

  if (loading) {
    return (
      <main className="flex min-h-screen items-center justify-center text-zinc-400">
        불러오는 중...
      </main>
    );
  }

  if (!project) {
    return (
      <main className="flex min-h-screen flex-col items-center justify-center gap-4">
        <p className="text-red-300">{error ?? "프로젝트를 찾을 수 없습니다."}</p>
        <Link href="/create" className="text-violet-400 underline">
          새로 만들기
        </Link>
      </main>
    );
  }

  return (
    <main className="mx-auto min-h-screen max-w-2xl px-6 py-10 text-zinc-100">
      <div className="mb-8 flex items-start justify-between gap-4">
        <div>
          <p className="text-sm text-violet-400">에디터</p>
          <h1 className="text-2xl font-bold text-white">{project.script.title}</h1>
          <p className="mt-1 text-sm text-zinc-400">주제: {project.topic}</p>
          <p className="mt-2 text-xs text-zinc-500">
            프로젝트 ID: <code className="text-zinc-300">{projectId}</code>
          </p>
        </div>
        <Link href="/create" className="text-sm text-zinc-400 underline hover:text-white">
          새 프로젝트
        </Link>
      </div>

      <div className="mb-6 rounded-xl border border-zinc-700 bg-zinc-900/80 p-4 text-sm text-zinc-300">
        <p className="font-medium text-white">저장 위치 (로컬 PC)</p>
        <p className="mt-1 break-all">
          대본 JSON: <code className="text-emerald-300">apps/api/data/projects/{projectId}.json</code>
        </p>
        <p className="mt-1 break-all">
          완성 영상: <code className="text-emerald-300">apps/api/data/outputs/</code>
        </p>
        <p className="mt-2 text-xs text-zinc-500">
          껍데기가 아닙니다. 저장 버튼을 누르면 API가 위 JSON 파일을 실제로 갱신합니다.
        </p>
      </div>

      {apiOutdated && (
        <p className="mb-4 rounded-lg border border-amber-600/50 bg-amber-950/40 px-3 py-2 text-sm text-amber-200">
          API가 예전 버전입니다. 자막·영상 길이 수정이 반영되지 않습니다. API 터미널을
          모두 닫고 아래 명령으로 다시 실행하세요:
          <code className="mt-2 block text-xs text-amber-100">
            .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8001
          </code>
        </p>
      )}

      <div className="space-y-4">
        {scenes.map((scene, index) => (
          <div
            key={scene.id}
            className="rounded-xl border border-zinc-700 bg-zinc-900/80 p-4"
          >
            <div className="mb-2 flex items-center justify-between text-xs text-zinc-400">
              <span>씬 {index + 1}</span>
              <span>
                {scene.startTimeSec}s – {scene.endTimeSec}s
              </span>
            </div>
            <label className="mb-1 block text-sm font-medium text-zinc-200">
              자막 · 음성 대본
            </label>
            <textarea
              value={scene.subtitle}
              onChange={(e) => updateSubtitle(index, e.target.value)}
              rows={2}
              className="w-full rounded-lg border border-zinc-600 bg-zinc-800 p-3 text-base text-white placeholder:text-zinc-500 outline-none focus:ring-2 focus:ring-violet-500"
            />
          </div>
        ))}
      </div>

      {error && (
        <p className="mt-4 rounded-lg bg-red-950/50 px-3 py-2 text-sm text-red-300">
          {error}
        </p>
      )}
      {message && (
        <div className="mt-4 rounded-lg bg-violet-950/40 px-3 py-2 text-sm text-violet-100">
          <p>{message}</p>
          {savedPath && (
            <p className="mt-1 break-all text-xs text-zinc-300">경로: {savedPath}</p>
          )}
        </div>
      )}

      <div className="mt-6 flex flex-wrap gap-3">
        <button
          onClick={handleSave}
          disabled={saving || rendering}
          className="rounded-xl border border-zinc-500 px-5 py-2.5 text-sm font-medium text-white hover:bg-zinc-800 disabled:opacity-50"
        >
          {saving ? "저장 중..." : "저장"}
        </button>
        <button
          onClick={handleRender}
          disabled={rendering || saving}
          className="rounded-xl bg-violet-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-violet-500 disabled:opacity-50"
        >
          {rendering ? "렌더 중..." : "영상 만들기"}
        </button>
      </div>

      {videoUrl && (
        <section className="mt-10 rounded-xl border border-zinc-700 bg-zinc-900/80 p-4">
          <h2 className="mb-3 font-semibold text-white">완성 영상</h2>
          <video
            src={videoUrl}
            controls
            className="mx-auto max-h-[480px] w-full max-w-[270px] rounded-lg bg-black"
          />
          <a
            href={videoUrl}
            download
            className="mt-3 inline-block text-sm text-violet-400 underline"
          >
            mp4 다운로드
          </a>
        </section>
      )}
    </main>
  );
}
