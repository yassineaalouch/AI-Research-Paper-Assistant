from fastapi import APIRouter

from app.api.routes import chat, health, keywords, quiz, research_ideas, summary, upload

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(upload.router, tags=["upload"])
api_router.include_router(chat.router, tags=["chat"])
api_router.include_router(summary.router, tags=["summary"])
api_router.include_router(keywords.router, tags=["keywords"])
api_router.include_router(research_ideas.router, tags=["research-ideas"])
api_router.include_router(quiz.router, tags=["quiz"])

