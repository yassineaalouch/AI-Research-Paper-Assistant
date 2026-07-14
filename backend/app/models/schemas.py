from datetime import datetime

from pydantic import BaseModel, Field


class UploadResponse(BaseModel):
    paper_id: str
    filename: str
    pages: int
    chunks: int
    created_at: datetime


class ChatRequest(BaseModel):
    paper_id: str = Field(min_length=1)
    message: str = Field(min_length=1)


class Citation(BaseModel):
    chunk_id: str
    page: int
    score: float


class ChatFinalPayload(BaseModel):
    answer: str
    citations: list[Citation]


class SummarySection(BaseModel):
    title: str
    content: str


class SummaryResponse(BaseModel):
    paper_id: str
    sections: list[SummarySection]
    markdown: str


class KeywordsResponse(BaseModel):
    paper_id: str
    authors: list[str]
    institution: list[str]
    datasets: list[str]
    models: list[str]
    metrics: list[str]
    keywords: list[str]


class ResearchIdeasResponse(BaseModel):
    paper_id: str
    ideas: list[str]


class QuizItem(BaseModel):
    question: str
    options: list[str]
    answer: str
    explanation: str


class QuizResponse(BaseModel):
    paper_id: str
    items: list[QuizItem]


class ChatHistoryItem(BaseModel):
    id: str
    question: str
    answer: str
    citations: list[Citation]
    created_at: datetime


class ChatHistoryResponse(BaseModel):
    paper_id: str
    messages: list[ChatHistoryItem]

