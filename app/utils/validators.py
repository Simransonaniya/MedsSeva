from typing import Optional


def is_valid_price(value: Optional[float]) -> bool:
    return value is not None and value >= 0


def is_valid_session_id(session_id: str) -> bool:
    return bool(session_id) and session_id.startswith("sess_")
