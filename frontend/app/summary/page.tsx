"use client";

import MarkdownView from "@/components/markdown-view";
import { usePaperId } from "@/hooks/use-paper-id";
import { useSummary } from "@/hooks/use-paper-queries";
import { getApiErrorMessage } from "@/lib/errors";

export default function SummaryPage() {
  const { paperId } = usePaperId();
  const { data, isLoading, isError, error, isFetching } = useSummary(paperId);

  return (
    <div className="card space-y-3">
      <h1 className="text-2xl font-semibold">Automatic Summary</h1>
      {!paperId ? <p>Upload a paper first.</p> : null}
      {isLoading || isFetching ? (
        <p>Generating summary... This can take 15-30 seconds on the free API.</p>
      ) : null}
      {isError ? (
        <div className="rounded-xl border border-red-300 bg-red-50 p-3 text-sm text-red-700 dark:border-red-800 dark:bg-red-950 dark:text-red-300">
          {getApiErrorMessage(error)}
        </div>
      ) : null}
      {data ? <MarkdownView content={data.markdown} /> : null}
    </div>
  );
}
