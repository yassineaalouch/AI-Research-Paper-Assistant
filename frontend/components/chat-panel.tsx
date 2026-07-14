"use client";

import { useChatHistory } from "@/hooks/use-paper-queries";
import MarkdownView from "./markdown-view";
import { streamChat } from "@/services/chat-stream";
import { useQueryClient } from "@tanstack/react-query";
import { FormEvent, useState } from "react";

type Props = {
  paperId: string;
};

export default function ChatPanel({ paperId }: Props) {
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const queryClient = useQueryClient();
  const { data: history } = useChatHistory(paperId);

  const onSubmit = async (event: FormEvent) => {
    event.preventDefault();
    if (!paperId || !question.trim()) return;

    setAnswer("");
    setError("");
    setLoading(true);

    try {
      await streamChat(paperId, question.trim(), {
        onToken: (token) => setAnswer((prev) => prev + token),
        onFinal: (payload) => {
          if (payload.answer) {
            setAnswer(payload.answer);
          }
        },
        onError: (message) => setError(message),
      });
      await queryClient.invalidateQueries({ queryKey: ["chat-history", paperId] });
      setQuestion("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Chat failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="card space-y-4">
      {history?.messages.length ? (
        <div className="max-h-96 space-y-4 overflow-y-auto rounded-xl border border-zinc-200 p-4 dark:border-zinc-700">
          {history.messages.map((item) => (
            <div key={item.id} className="space-y-2">
              <div className="rounded-xl bg-zinc-100 p-3 text-sm dark:bg-zinc-800">
                <strong>You:</strong> {item.question}
              </div>
              <div className="rounded-xl border border-zinc-200 p-3 text-sm dark:border-zinc-700">
                <strong>Assistant:</strong>
                <MarkdownView content={item.answer} />
              </div>
            </div>
          ))}
        </div>
      ) : null}

      <form onSubmit={onSubmit} className="flex gap-2">
        <input
          className="w-full rounded-xl border border-zinc-300 px-3 py-2 text-sm dark:border-zinc-700 dark:bg-zinc-950"
          placeholder="Ask about the paper..."
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
        />
        <button
          className="rounded-xl bg-zinc-900 px-4 py-2 text-sm text-zinc-100 dark:bg-zinc-100 dark:text-zinc-900"
          type="submit"
          disabled={loading || !paperId}
        >
          {loading ? "..." : "Send"}
        </button>
      </form>

      {loading ? (
        <p className="text-sm text-zinc-500">Generating answer... This can take 10-30 seconds on the free API.</p>
      ) : null}

      {error ? (
        <div className="rounded-xl border border-red-300 bg-red-50 p-3 text-sm text-red-700 dark:border-red-800 dark:bg-red-950 dark:text-red-300">
          {error}
        </div>
      ) : null}

      {answer ? (
        <div className="rounded-xl border border-zinc-200 p-3 dark:border-zinc-700">
          <p className="mb-2 text-sm font-medium">Latest answer</p>
          <MarkdownView content={answer} />
        </div>
      ) : null}
    </div>
  );
}
