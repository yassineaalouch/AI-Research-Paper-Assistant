"use client";

import { usePaperId } from "@/hooks/use-paper-id";
import { useQuiz } from "@/hooks/use-paper-queries";
import { getApiErrorMessage } from "@/lib/errors";

export default function QuizPage() {
  const { paperId } = usePaperId();
  const { data, isLoading, isError, error, isFetching } = useQuiz(paperId);
  return (
    <div className="card space-y-4">
      <h1 className="text-2xl font-semibold">Quiz Generator</h1>
      {!paperId ? <p>Upload a paper first.</p> : null}
      {isLoading || isFetching ? <p>Generating quiz... This can take 20-40 seconds on the free API.</p> : null}
      {isError ? (
        <div className="rounded-xl border border-red-300 bg-red-50 p-3 text-sm text-red-700 dark:border-red-800 dark:bg-red-950 dark:text-red-300">
          {getApiErrorMessage(error)}
        </div>
      ) : null}
      {data ? (
        <div className="space-y-6">
          {data.items.map((item, idx) => (
            <div key={`${idx}-${item.question}`} className="rounded-xl border border-zinc-200 p-4 dark:border-zinc-700">
              <h2 className="font-medium">{idx + 1}. {item.question}</h2>
              <ul className="list-disc pl-5 text-sm">
                {item.options.map((option) => (
                  <li key={option}>{option}</li>
                ))}
              </ul>
              <p className="mt-2 text-sm"><strong>Answer:</strong> {item.answer}</p>
              <p className="text-sm text-zinc-600 dark:text-zinc-300">{item.explanation}</p>
            </div>
          ))}
        </div>
      ) : null}
    </div>
  );
}

