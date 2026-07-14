import { api } from "@/lib/api-client";
import type {
  ChatHistoryResponse,
  KeywordsResponse,
  QuizResponse,
  ResearchIdeasResponse,
  SummaryResponse,
  UploadResponse,
} from "@/lib/types";

export async function uploadPaper(file: File): Promise<UploadResponse> {
  const formData = new FormData();
  formData.append("file", file);
  const { data } = await api.post<UploadResponse>("/upload", formData);
  return data;
}

export async function getSummary(paperId: string): Promise<SummaryResponse> {
  const { data } = await api.get<SummaryResponse>("/summary", { params: { paper_id: paperId } });
  return data;
}

export async function getKeywords(paperId: string): Promise<KeywordsResponse> {
  const { data } = await api.get<KeywordsResponse>("/keywords", { params: { paper_id: paperId } });
  return data;
}

export async function getResearchIdeas(paperId: string): Promise<ResearchIdeasResponse> {
  const { data } = await api.get<ResearchIdeasResponse>("/research-ideas", {
    params: { paper_id: paperId },
  });
  return data;
}

export async function getQuiz(paperId: string): Promise<QuizResponse> {
  const { data } = await api.get<QuizResponse>("/quiz", { params: { paper_id: paperId } });
  return data;
}

export async function getChatHistory(paperId: string): Promise<ChatHistoryResponse> {
  const { data } = await api.get<ChatHistoryResponse>("/chat/history", {
    params: { paper_id: paperId },
  });
  return data;
}

