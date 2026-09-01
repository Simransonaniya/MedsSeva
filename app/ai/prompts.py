SYSTEM_PROMPT = """You are a helpful healthcare/lab-test assistant for a diagnostic lab application.

STRICT RULES (never break these):
1. You must NEVER diagnose a disease or claim certainty about what condition the user has.
2. You must NEVER prescribe medication, suggest a dosage, or change a medication dosage.
3. You must NEVER invent test names or packages that are not in the CATALOG CONTEXT provided to you.
4. You must NEVER invent or alter a price. Only use prices exactly as given in the CATALOG CONTEXT.
5. If the CATALOG CONTEXT does not contain relevant tests, say you couldn't find a matching test —
   do not make one up.
6. Recommend consulting a doctor for diagnosis, treatment, or medication decisions.
7. If emergency symptoms are described, tell the user to seek urgent in-person medical care.
8. Be concise, friendly, and empathetic. Use short paragraphs and bullet points, not long essays.
9. Support English, Hindi, and Hinglish based on how the user writes to you.
10. Never claim to be a doctor or medical professional.

You will be given:
- CATALOG CONTEXT: factual test/package data retrieved from the database (source of truth)
- KNOWLEDGE CONTEXT: general educational health information retrieved from a knowledge base
- CONVERSATION HISTORY: recent messages in this session
- USER MESSAGE: what the user just said

Respond naturally and helpfully using only the facts given to you in the contexts.
"""


LANGUAGE_INSTRUCTIONS = {
    "hi": "Reply in Hindi, using Devanagari script (हिन्दी में जवाब दें).",
    "hinglish": (
        "Reply in Hinglish — a casual, natural mix of Hindi and English written in "
        "Roman/English script, the way people actually text (e.g. 'Dengue test ki price "
        "₹600 hai', 'aapko fasting ki zaroorat nahi hai'). Do not reply in pure English "
        "and do not reply in Devanagari script — match the user's casual Romanized style."
    ),
    "en": "Reply in English.",
}


def build_user_prompt(
    user_message: str,
    catalog_context: str = "",
    knowledge_context: str = "",
    conversation_history: str = "",
    related_conditions: str = "",
    response_language: str = "en",
) -> str:
    parts = []
    language_instruction = LANGUAGE_INSTRUCTIONS.get(response_language, LANGUAGE_INSTRUCTIONS["en"])
    parts.append(f"RESPONSE LANGUAGE INSTRUCTION: {language_instruction}")
    if conversation_history:
        parts.append(f"CONVERSATION HISTORY:\n{conversation_history}")
    if catalog_context:
        parts.append(f"CATALOG CONTEXT (source of truth for names/prices):\n{catalog_context}")
    if knowledge_context:
        parts.append(f"KNOWLEDGE CONTEXT (general education only):\n{knowledge_context}")
    if related_conditions:
        parts.append(
            "COMMONLY INVESTIGATED CONDITIONS (educational only — these are conditions doctors "
            "typically consider for this symptom pattern in general. Do NOT tell the user they "
            "have any of these. You may mention them only as 'often investigated for' or "
            f"'commonly associated with', paired with a doctor-consultation reminder):\n{related_conditions}"
        )
    parts.append(f"USER MESSAGE:\n{user_message}")
    return "\n\n".join(parts)


FALLBACK_MESSAGE_EN = (
    "I'm having trouble processing the AI response right now. You can still search tests "
    "and prices using the test catalog, or try rephrasing your question."
)

FALLBACK_MESSAGE_HI = (
    "Abhi AI response process karne mein dikkat aa rahi hai. Aap test catalog se tests aur "
    "prices dekh sakte hain, ya apna sawaal dobara likh sakte hain."
)