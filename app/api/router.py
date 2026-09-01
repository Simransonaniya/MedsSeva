from fastapi import APIRouter

from app.api.routes import bookings, categories, chat, health, packages, recommendations, sessions, tests

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(chat.router)
api_router.include_router(tests.router)
api_router.include_router(packages.router)
api_router.include_router(categories.router)
api_router.include_router(recommendations.router)
api_router.include_router(sessions.router)
api_router.include_router(bookings.router)