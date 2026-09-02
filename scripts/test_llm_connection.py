"""
Standalone diagnostic — tests the Hugging Face connection directly, outside the
full app, so the exact error is easy to see without digging through server logs.

Usage (PowerShell, venv activated, from project root):
    python scripts/test_llm_connection.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.core.config import settings  # noqa: E402

print("=" * 60)
print("LLM CONNECTION DIAGNOSTIC")
print("=" * 60)
print(f"LLM_PROVIDER   = {settings.LLM_PROVIDER}")
print(f"PRIMARY_MODEL  = {settings.PRIMARY_MODEL}")
print(f"HF_TOKEN set   = {'yes (' + settings.HF_TOKEN[:8] + '...)' if settings.HF_TOKEN else 'NO — empty!'}")
print("=" * 60)

if not settings.HF_TOKEN:
    print("\nHF_TOKEN is empty in your .env — the app is using MockProvider, not a real LLM.")
    print("This diagnostic can't test a connection with no token. Add HF_TOKEN to .env first.")
    sys.exit(0)

print("\nAttempting a real call to Hugging Face...\n")

try:
    from huggingface_hub import InferenceClient

    client = InferenceClient(model=settings.PRIMARY_MODEL, token=settings.HF_TOKEN)
    response = client.chat_completion(
        messages=[{"role": "user", "content": "Say hello in one short sentence."}],
        max_tokens=50,
    )
    print("SUCCESS! The model responded:")
    print(response.choices[0].message.content)

except Exception as exc:  # noqa: BLE001
    print("FAILED. Here is the exact error:\n")
    print(f"Error type: {type(exc).__name__}")
    print(f"Error message: {exc}")
    print("\nFull traceback:")
    import traceback
    traceback.print_exc()