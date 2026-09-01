from app.core.constants import Intent

# Intents handled purely by direct DB lookup — fast, no LLM call needed for the facts
# (an LLM may still be used only to phrase the final sentence, never to invent data).
DETERMINISTIC_INTENTS = {
    Intent.TEST_PRICE,
    Intent.TEST_SEARCH,
    Intent.PACKAGE_PRICE,
    Intent.PACKAGE_SEARCH,
    Intent.PACKAGE_COMPARISON,
    Intent.CATEGORY_SEARCH,
    Intent.PREPARATION_QUESTION,
    Intent.REPORT_TIME_QUESTION,
    Intent.GREETING,
}

# Intents that need the recommendation engine + RAG + LLM for a natural response
COMPLEX_INTENTS = {
    Intent.TEST_RECOMMENDATION,
    Intent.GENERAL_HEALTH_QUESTION,
    Intent.FOLLOW_UP,
}

# Intents that are stubs today (future features) but must not error out
STUB_INTENTS = {
    Intent.BOOKING_RELATED,
    Intent.FAMILY_MEMBER_RELATED,
    Intent.REPORT_RELATED,
    Intent.PRESCRIPTION_RELATED,
}


def get_handling_path(intent: str) -> str:
    """Returns 'deterministic' | 'complex' | 'stub' | 'emergency' | 'clarification' | 'unknown'."""
    if intent == Intent.EMERGENCY:
        return "emergency"
    if intent == Intent.CLARIFICATION:
        return "clarification"
    if intent in DETERMINISTIC_INTENTS:
        return "deterministic"
    if intent in COMPLEX_INTENTS:
        return "complex"
    if intent in STUB_INTENTS:
        return "stub"
    return "unknown"
