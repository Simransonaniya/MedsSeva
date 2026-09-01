import logging

from app.db.mongodb import get_database

logger = logging.getLogger(__name__)


async def create_indexes() -> None:
    db = get_database()

    await db.tests.create_index([("name", "text"), ("keywords", "text")])
    await db.tests.create_index("category")
    await db.tests.create_index("price")
    await db.tests.create_index("active")

    await db.packages.create_index([("package_name", "text")])
    await db.packages.create_index("category")
    await db.packages.create_index("price")
    await db.packages.create_index("active")

    await db.categories.create_index("name", unique=True)

    await db.chat_sessions.create_index("session_id", unique=True)
    await db.chat_sessions.create_index("user_id")

    await db.chat_messages.create_index("session_id")
    await db.chat_messages.create_index("created_at")

    await db.bookings.create_index("booking_id", unique=True)
    await db.bookings.create_index("user_id")
    await db.bookings.create_index("session_id")
    await db.bookings.create_index("status")
    await db.bookings.create_index("created_at")

    logger.info("MongoDB indexes ensured")