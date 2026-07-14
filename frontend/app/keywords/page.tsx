"use client";

import { useKeywords } from "@/hooks/use-paper-queries";
import { usePaperId } from "@/hooks/use-paper-id";
import { getApiErrorMessage } from "@/lib/errors";

const sections = ["authors", "institution", "datasets", "models", "metrics", "keywords"] as const;

export default function KeywordsPage() {
  const { paperId } = usePaperId();
  const { data, isLoading, isError, error, isFetching } = useKeywords(paperId);

  return (
    <div className="card space-y-4">
      <h1 className="text-2xl font-semibold">Keyword Extraction</h1>
      {!paperId ? <p>Upload a paper first.</p> : null}
      {isLoading || isFetching ? (
        <p>Extracting keywords... This can take 15-30 seconds on the free API.</p>
      ) : null}
      {isError ? (
        <div className="rounded-xl border border-red-300 bg-red-50 p-3 text-sm text-red-700 dark:border-red-800 dark:bg-red-950 dark:text-red-300">
          {getApiErrorMessage(error)}
        </div>
      ) : null}
      {data
        ? sections.map((key) => (
            <div key={key}>
              <h2 className="font-medium capitalize">{key}</h2>
              <p className="text-sm text-zinc-600 dark:text-zinc-300">{data[key].join(", ") || "-"}</p>
            </div>
          ))
        : null}
    </div>
  );
}
