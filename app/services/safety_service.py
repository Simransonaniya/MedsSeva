import logging
import re
from typing import List

from app.core.constants import (
    DEFAULT_SAFETY_NOTE,
    DIAGNOSTIC_CERTAINTY_PHRASES,
    EMERGENCY_KEYWORDS,
    EMERGENCY_MESSAGE,
)

logger = logging.getLogger(__name__)

PRICE_PATTERN = re.compile(r"₹\s*([\d,]+(?:\.\d+)?)|(?:rs\.?|inr)\s*([\d,]+(?:\.\d+)?)", re.IGNORECASE)


class SafetyService:
    def check_emergency(self, text: str) -> bool:
        lowered = text.lower()
        return any(keyword in lowered for keyword in EMERGENCY_KEYWORDS)

    def get_emergency_message(self) -> str:
        return EMERGENCY_MESSAGE

    def get_default_safety_note(self) -> str:
        return DEFAULT_SAFETY_NOTE

    def sanitize_llm_output(self, text: str) -> str:
        """Final safety check: strip/replace diagnostic-certainty or
        medication-instruction language that may have slipped into the LLM output."""
        cleaned = text
        for phrase in DIAGNOSTIC_CERTAINTY_PHRASES:
            pattern = re.compile(re.escape(phrase), re.IGNORECASE)
            cleaned = pattern.sub(
                "this may be related to (please consult a doctor for confirmation)", cleaned
            )
        return cleaned

    def extract_prices(self, text: str) -> List[float]:
        """Pull every ₹/Rs/INR amount mentioned in a piece of text."""
        prices: List[float] = []
        for rupee_group, rs_group in PRICE_PATTERN.findall(text):
            raw = (rupee_group or rs_group).replace(",", "")
            try:
                prices.append(float(raw))
            except ValueError:
                continue
        return prices

    def validate_prices(self, text: str, allowed_prices: List[float]) -> bool:
        """True only if every price mentioned in `text` exactly matches a price that
        was actually provided in the catalog context. An LLM response mentioning any
        other amount is treated as a hallucinated price and must not reach the user."""
        mentioned = self.extract_prices(text)
        if not mentioned:
            return True
        allowed_set = {round(p, 2) for p in allowed_prices}
        for price in mentioned:
            if round(price, 2) not in allowed_set:
                logger.warning(
                    "Blocked LLM response: price ₹%.2f not found in catalog context %s",
                    price, sorted(allowed_set),
                )
                return False
        return True


safety_service = SafetyService()