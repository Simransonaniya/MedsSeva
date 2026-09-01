class Intent:
    GREETING = "greeting"
    GENERAL_HEALTH_QUESTION = "general_health_question"
    TEST_SEARCH = "test_search"
    TEST_PRICE = "test_price"
    TEST_RECOMMENDATION = "test_recommendation"
    PACKAGE_SEARCH = "package_search"
    PACKAGE_PRICE = "package_price"
    PACKAGE_COMPARISON = "package_comparison"
    CATEGORY_SEARCH = "category_search"
    PREPARATION_QUESTION = "preparation_question"
    REPORT_TIME_QUESTION = "report_time_question"
    BOOKING_RELATED = "booking_related"
    FAMILY_MEMBER_RELATED = "family_member_related"
    REPORT_RELATED = "report_related"
    PRESCRIPTION_RELATED = "prescription_related"
    EMERGENCY = "emergency"
    FOLLOW_UP = "follow_up"
    CLARIFICATION = "clarification"
    UNKNOWN = "unknown"


EMERGENCY_KEYWORDS = [
    "difficulty breathing", "can't breathe", "cant breathe", "shortness of breath",
    "chest pain", "chest tightness",
    "unconscious", "unresponsive", "fainted", "fainting", "passed out",
    "severe bleeding", "heavy bleeding", "won't stop bleeding",
    "seizure", "convulsion", "fits",
    "sudden severe weakness", "one side weakness", "face drooping", "slurred speech",
    "confusion", "disoriented", "not making sense",
    "blue lips", "turning blue",
    "severe allergic reaction", "anaphylaxis", "throat closing", "swelling of face and throat",
    "suicidal", "want to die", "harm myself",
    "poisoning", "overdose",
]

DIAGNOSTIC_CERTAINTY_PHRASES = [
    "you have dengue", "you have covid", "you definitely have", "you certainly have",
    "you are suffering from", "this confirms you have", "it is confirmed that you have",
    "you don't need a doctor", "no need to see a doctor", "you can skip the doctor",
    "take this medicine", "you should take tablet", "increase your dose", "reduce your dose",
    "stop taking your medicine", "double the dose",
]

GREETING_KEYWORDS = ["hi", "hello", "hey", "namaste", "namaskar", "hii", "helo", "good morning", "good evening"]

SUPPORTED_LANGUAGES = ["en", "hi", "hinglish"]

DEFAULT_SAFETY_NOTE = (
    "This information is for general awareness only and does not replace professional "
    "medical advice, diagnosis, or treatment. Please consult a qualified doctor for any "
    "medical concerns."
)

EMERGENCY_MESSAGE = (
    "Your symptoms may need urgent medical attention. Please contact local emergency "
    "services or go to the nearest emergency department immediately. I'm not able to "
    "assess emergencies — please seek in-person medical help right away."
)
