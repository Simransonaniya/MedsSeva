"""
Convenience runner. Equivalent to:
    uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
"""
import uvicorn

from app.core.config import settings

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
    )
