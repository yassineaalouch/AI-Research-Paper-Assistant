export type UploadResponse = {
  paper_id: string;
  filename: string;
  pages: number;
  chunks: number;
  created_at: string;
};

export type Citation = {
  chunk_id: string;
  page: number;
  score: number;
};

export type SummarySection = {
  title: string;
  content: string;
};

export type SummaryResponse = {
  paper_id: string;
  sections: SummarySection[];
  markdown: string;
};

export type KeywordsResponse = {
  paper_id: string;
  authors: string[];
  institution: string[];
  datasets: string[];
  models: string[];
  metrics: string[];
  keywords: string[];
};

export type ResearchIdeasResponse = {
  paper_id: string;
  ideas: string[];
};

export type QuizItem = {
  question: string;
  options: string[];
  answer: string;
  explanation: string;
};

export type QuizResponse = {
  paper_id: string;
  items: QuizItem[];
};

export type ChatHistoryItem = {
  id: string;
  question: string;
  answer: string;
  citations: Citation[];
  created_at: string;
};

export type ChatHistoryResponse = {
  paper_id: string;
  messages: ChatHistoryItem[];
};

