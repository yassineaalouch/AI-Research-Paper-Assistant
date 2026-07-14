import { API_BASE_URL } from "@/lib/constants";

export type ChatStreamEvents = {
  onToken: (token: string) => void;
  onFinal: (payload: { answer: string; citations: unknown[] }) => void;
  onError?: (message: string) => void;
};

function parseSseBlock(rawEvent: string): { eventType: string; data: string } | null {
  const lines = rawEvent.split("\n").map((line) => line.trim()).filter(Boolean);
  const eventType = lines.find((line) => line.startsWith("event:"))?.slice(6).trim() ?? "";
  const data = lines.find((line) => line.startsWith("data:"))?.slice(5).trim() ?? "";
  if (!eventType && !data) return null;
  return { eventType, data };
}

function handleSseBlock(rawEvent: string, handlers: ChatStreamEvents) {
  const parsed = parseSseBlock(rawEvent);
  if (!parsed) return;

  if (parsed.eventType === "token" && parsed.data) {
    handlers.onToken(parsed.data);
  }

  if (parsed.eventType === "final" && parsed.data) {
    try {
      const payload = JSON.parse(parsed.data) as { answer?: string; citations?: unknown[] };
      handlers.onFinal({
        answer: payload.answer ?? "",
        citations: payload.citations ?? [],
      });
    } catch {
      handlers.onFinal({ answer: parsed.data, citations: [] });
    }
  }

  if (parsed.eventType === "error" && parsed.data) {
    let message = parsed.data;
    try {
      const payload = JSON.parse(parsed.data) as { detail?: string };
      message = payload.detail ?? parsed.data;
    } catch {
      message = parsed.data;
    }
    handlers.onError?.(message);
    throw new Error(message);
  }
}

export async function streamChat(
  paperId: string,
  message: string,
  handlers: ChatStreamEvents,
): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ paper_id: paperId, message }),
  });

  if (!response.ok || !response.body) {
    throw new Error("Chat request failed");
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    buffer += decoder.decode(value, { stream: true }).replace(/\r\n/g, "\n");
    const events = buffer.split("\n\n");
    buffer = events.pop() ?? "";

    for (const rawEvent of events) {
      handleSseBlock(rawEvent, handlers);
    }
  }

  buffer = buffer.replace(/\r\n/g, "\n").trim();
  if (buffer) {
    handleSseBlock(buffer, handlers);
  }
}
