"""Small localization helpers for the deterministic chat path. Keeps hardcoded
English strings out of chat_service.py and gives Hindi/Hinglish users a reply
in their own language for the most common intents, instead of always English."""


def greeting(language: str) -> str:
    if language == "hi":
        return (
            "नमस्ते! 👋 मैं आपको टेस्ट खोजने, पैकेज compare करने, कीमत जानने और preparation "
            "समझने में मदद कर सकता हूं। आप क्या जानना चाहेंगे?"
        )
    if language == "hinglish":
        return (
            "Hi! 👋 Main aapko tests dhoondhne, packages compare karne, prices check karne aur "
            "preparation samajhne mein help kar sakta hoon. Aap kya jaanna chahenge?"
        )
    return (
        "Hi! 👋 I can help you find diagnostic tests, compare packages, check "
        "prices, and understand test preparation. What would you like to know?"
    )


def test_price_found(language: str, name: str, price: float, tests_count: int) -> str:
    if language == "hi":
        msg = f"{name} की कीमत ₹{price:.0f} है"
        if tests_count > 1:
            msg += f" और इसमें {tests_count} टेस्ट शामिल हैं।"
        else:
            msg += "।"
        return msg
    if language == "hinglish":
        msg = f"{name} ki price ₹{price:.0f} hai"
        if tests_count > 1:
            msg += f" aur ismein {tests_count} tests included hain."
        else:
            msg += "."
        return msg
    msg = f"{name} costs ₹{price:.0f}"
    msg += f" and includes {tests_count} tests." if tests_count > 1 else "."
    return msg


def test_not_found(language: str) -> str:
    if language == "hi":
        return "यह टेस्ट हमारे मौजूदा catalog में नहीं मिला। कृपया spelling जांचें या कोई related term आज़माएं।"
    if language == "hinglish":
        return "Yeh test humare current catalog mein nahi mila. Spelling check kariye ya koi related term try kariye."
    return "I couldn't find that test in our current catalog. Could you check the spelling or try a related term?"


def tests_under_price_header(language: str, limit: float) -> str:
    if language == "hi":
        return f"₹{limit:.0f} से कम कीमत के टेस्ट यहाँ हैं:"
    if language == "hinglish":
        return f"₹{limit:.0f} se kam price ke tests yeh hain:"
    return f"Here are tests under ₹{limit:.0f}:"


def no_tests_under_price(language: str, limit: float) -> str:
    if language == "hi":
        return f"₹{limit:.0f} से कम कीमत में हमारे catalog में कोई टेस्ट नहीं मिला।"
    if language == "hinglish":
        return f"₹{limit:.0f} se kam price mein humare catalog mein koi test nahi mila."
    return f"I couldn't find any tests under ₹{limit:.0f} in our current catalog."


def package_not_found(language: str) -> str:
    if language == "hi":
        return "हमारे मौजूदा catalog में यह package नहीं मिला।"
    if language == "hinglish":
        return "Humare current catalog mein yeh package nahi mila."
    return "I couldn't find a matching package in our current catalog."


def packages_under_price_header(language: str, limit: float) -> str:
    if language == "hi":
        return f"₹{limit:.0f} से कम कीमत के packages यहाँ हैं:"
    if language == "hinglish":
        return f"₹{limit:.0f} se kam price ke packages yeh hain:"
    return f"Here are packages under ₹{limit:.0f}:"


def no_packages_under_price(language: str, limit: float) -> str:
    if language == "hi":
        return f"₹{limit:.0f} से कम कीमत में अभी कोई package नहीं मिला।"
    if language == "hinglish":
        return f"₹{limit:.0f} se kam price mein abhi koi package nahi mila."
    return f"I couldn't find any packages under ₹{limit:.0f} right now."


def cheapest_full_body(language: str, name: str, price: float, tests_count: int) -> str:
    if language == "hi":
        return f"अभी सबसे सस्ता full body package {name} है — ₹{price:.0f} में ({tests_count} टेस्ट)।"
    if language == "hinglish":
        return f"Abhi sabse sasta full body package {name} hai — ₹{price:.0f} mein ({tests_count} tests)."
    return f"The most affordable full body package right now is {name} at ₹{price:.0f} ({tests_count} tests)."


def preparation_info(language: str, name: str, fasting_required: bool, preparation: str) -> str:
    if language == "hi":
        fasting = "के लिए fasting (उपवास) ज़रूरी है (8-12 घंटे, पानी पी सकते हैं)" if fasting_required \
            else "के लिए fasting ज़रूरी नहीं है"
        return f"{name} {fasting}। {preparation}".strip()
    if language == "hinglish":
        fasting = "ke liye fasting zaroori hai (8-12 hours, paani pi sakte hain)" if fasting_required \
            else "ke liye fasting zaroori nahi hai"
        return f"{name} {fasting}. {preparation}".strip()
    fasting = "requires fasting (8-12 hours, water is fine)" if fasting_required else "does not require fasting"
    return f"{name} {fasting}. {preparation}".strip()


def report_time_info(language: str, name: str, report_time: str) -> str:
    if language == "hi":
        return f"{name} की report आमतौर पर {report_time} में तैयार हो जाती है।"
    if language == "hinglish":
        return f"{name} ki report generally {report_time} mein ready ho jaati hai."
    return f"{name} report is typically ready in {report_time}."


def llm_fallback_no_catalog(language: str) -> str:
    if language == "hi":
        return (
            "अभी AI response process करने में दिक्कत आ रही है। आप अभी भी catalog से tests और "
            "prices देख सकते हैं। कृपया अपना मुख्य लक्षण (symptom) बताएं?"
        )
    if language == "hinglish":
        return (
            "Abhi AI response process karne mein thodi dikkat aa rahi hai. Aap abhi bhi catalog "
            "se tests aur prices dekh sakte hain. Please apna main symptom bataiye?"
        )
    return (
        "I'm having trouble processing the AI response right now. You can still search "
        "tests and prices using the test catalog. Could you tell me your main symptom?"
    )


def llm_fallback_with_tests_intro(language: str) -> str:
    if language == "hi":
        return "आपके बताए गए लक्षणों के आधार पर, ये टेस्ट relevant हो सकते हैं:"
    if language == "hinglish":
        return "Aapke bataye gaye symptoms ke basis par, yeh tests relevant ho sakte hain:"
    return "Based on what you've described, these tests may be relevant:"


def llm_fallback_with_tests_closing(language: str) -> str:
    if language == "hi":
        return (
            "सही टेस्ट आपके लक्षणों और clinical evaluation पर निर्भर करता है। कृपया सही "
            "जांच के लिए किसी doctor से सलाह लें।"
        )
    if language == "hinglish":
        return (
            "Sahi test aapke symptoms aur clinical evaluation par depend karta hai. Sahi "
            "assessment ke liye kisi doctor se consult kariye."
        )
    return (
        "The appropriate test depends on your symptoms and clinical evaluation. "
        "Please consult a doctor for a proper assessment."
    )