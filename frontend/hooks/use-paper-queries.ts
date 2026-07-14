"use client";

import { useMutation, useQuery } from "@tanstack/react-query";
import {
  getChatHistory,
  getKeywords,
  getQuiz,
  getResearchIdeas,
  getSummary,
  uploadPaper,
} from "@/services/paper-api";

const queryOptions = {
  retry: false,
  staleTime: 5 * 60_000,
};

export function useUploadPaper() {
  return useMutation({
    mutationFn: uploadPaper,
  });
}

export function useSummary(paperId: string) {
  return useQuery({
    queryKey: ["summary", paperId],
    queryFn: () => getSummary(paperId),
    enabled: Boolean(paperId),
    ...queryOptions,
  });
}

export function useKeywords(paperId: string) {
  return useQuery({
    queryKey: ["keywords", paperId],
    queryFn: () => getKeywords(paperId),
    enabled: Boolean(paperId),
    ...queryOptions,
  });
}

export function useResearchIdeas(paperId: string) {
  return useQuery({
    queryKey: ["ideas", paperId],
    queryFn: () => getResearchIdeas(paperId),
    enabled: Boolean(paperId),
    ...queryOptions,
  });
}

export function useQuiz(paperId: string) {
  return useQuery({
    queryKey: ["quiz", paperId],
    queryFn: () => getQuiz(paperId),
    enabled: Boolean(paperId),
    ...queryOptions,
  });
}

export function useChatHistory(paperId: string) {
  return useQuery({
    queryKey: ["chat-history", paperId],
    queryFn: () => getChatHistory(paperId),
    enabled: Boolean(paperId),
    ...queryOptions,
  });
}
