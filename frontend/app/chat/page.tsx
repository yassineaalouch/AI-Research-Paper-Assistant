"use client";

import ChatPanel from "@/components/chat-panel";
import { usePaperId } from "@/hooks/use-paper-id";

export default function ChatPage() {
  const { paperId } = usePaperId();
  return (
    <div className="space-y-4">
      <div className="card">
        <h1 className="text-2xl font-semibold">Chat with Paper</h1>
        <p className="text-sm text-zinc-500">Active paper_id: {paperId || "None"}</p>
      </div>
      <ChatPanel paperId={paperId} />
    </div>
  );
}

