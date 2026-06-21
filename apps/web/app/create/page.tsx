"use client";

import { useRouter } from "next/navigation";
import { FormEvent, useState } from "react";
import { generateProject } from "@/lib/api";

export default function CreatePage() {
  const router = useRouter();
  const [topic, setTopic] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    if (!topic.trim()) return;
    setLoading(true);
    setError(null);
    try {
      const result = await generateProject(topic.trim());
      router.push(`/editor/${result.project_id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "생성 실패");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="mx-auto flex min-h-screen max-w-xl flex-col justify-center px-6 py-12">
      <p className="mb-2 text-sm font-medium text-violet-400">AI-ShortGen MVP</p>
      <h1 className="mb-2 text-3xl font-bold tracking-tight">숏폼 주제 입력</h1>
      <p className="mb-8 text-zinc-400">
        주제를 입력하면 30초·5씬 분량의 대본이 생성됩니다.
      </p>

      <form onSubmit={onSubmit} className="space-y-4">
        <textarea
          value={topic}
          onChange={(e) => setTopic(e.target.value)}
          maxLength={500}
          rows={5}
          placeholder="예: 겨울철 피부 관리 꿀팁 3가지"
          className="w-full resize-none rounded-xl border border-zinc-700 bg-zinc-900 p-4 text-white outline-none ring-violet-500 focus:ring-2"
        />
        <p className="text-right text-xs text-zinc-500">{topic.length}/500</p>
        {error && (
          <p className="rounded-lg bg-red-950/50 px-3 py-2 text-sm text-red-300">
            {error}
          </p>
        )}
        <button
          type="submit"
          disabled={loading || !topic.trim()}
          className="w-full rounded-xl bg-violet-600 py-3 font-semibold text-white transition hover:bg-violet-500 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {loading ? "대본 생성 중..." : "대본 생성"}
        </button>
      </form>
    </main>
  );
}
