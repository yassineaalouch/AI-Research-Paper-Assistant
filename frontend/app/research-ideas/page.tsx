"use client";

import { usePaperId } from "@/hooks/use-paper-id";
import { useResearchIdeas } from "@/hooks/use-paper-queries";
import { getApiErrorMessage } from "@/lib/errors";

export default function ResearchIdeasPage() {
  const { paperId } = usePaperId();
  const { data, isLoading, isError, error, isFetching } = useResearchIdeas(paperId);

  return (
    <div className="card space-y-4">
      <h1 className="text-2xl font-semibold">Research Ideas</h1>
      {!paperId ? <p>Upload a paper first.</p> : null}
      {isLoading || isFetching ? (
        <p>Generating ideas... This can take 15-30 seconds on the free API.</p>
      ) : null}
      {isError ? (
        <div className="rounded-xl border border-red-300 bg-red-50 p-3 text-sm text-red-700 dark:border-red-800 dark:bg-red-950 dark:text-red-300">
          {getApiErrorMessage(error)}
        </div>
      ) : null}
      {data ? (
        <ol className="list-decimal space-y-2 pl-5">
          {data.ideas.map((idea, index) => (
            <li key={`${index}-${idea}`}>{idea}</li>
          ))}
        </ol>
      ) : null}
    </div>
  );
}
