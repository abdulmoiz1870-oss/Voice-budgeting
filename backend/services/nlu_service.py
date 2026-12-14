import json
from groq import Groq
from config import Config


def _get_groq_client() -> Groq:
    api_key = Config.GROQ_API_KEY
    if not api_key or api_key.startswith("gsk_your_"):
        raise ValueError("GROQ_API_KEY is missing or still set to the placeholder value in backend/.env")
    return Groq(api_key=api_key)


def _build_system_prompt() -> str:
    expense_cats = ", ".join(Config.EXPENSE_CATEGORIES)
    income_cats = ", ".join(Config.INCOME_CATEGORIES)

    return f"""You are a financial transaction parser for a Pakistani user speaking English, Urdu, or mixed Roman Urdu.
Extract structured data from the transcript and return ONLY a valid JSON object with these exact keys:
- "type": strictly "expense" or "income"
- "amount": positive number in PKR (float or int), or null if no amount is stated
- "category": MUST match one of the allowed categories below
- "description": short, clean 2 to 6 word summary of the transaction
- "confidence": float between 0.0 and 1.0 reflecting how clear and unambiguous the transaction is

Allowed expense categories: [{expense_cats}]
Allowed income categories: [{income_cats}]

Rules:
1. Convert Urdu/Pakistani number expressions to digits:
   - "so" / "sau" = 100, "panch so" = 500
   - "hazar" = 1000, "dedh hazar" = 1500, "dhai hazar" = 2500
   - "lakh" = 100000, "5k" = 5000
2. Spending words ("kharch", "diye", "dalwaya", "liya", "spent", "paid", "bought") -> "expense".
3. Receiving words ("milay", "aaye", "received", "earned", "salary", "pocket money") -> "income".
4. If the transcript is unclear, missing an amount, or not a financial transaction, set "amount" to null and "confidence" below 0.5.
"""


def _normalize_result(raw: dict, transcript: str) -> dict:
    tx_type = str(raw.get("type", "expense")).strip().lower()
    if tx_type not in Config.VALID_TYPES:
        tx_type = "expense"

    # Validate amount
    raw_amount = raw.get("amount")
    amount = None
    if raw_amount is not None:
        try:
            parsed_amount = round(float(raw_amount), 2)
            if parsed_amount > 0:
                amount = parsed_amount
        except (TypeError, ValueError):
            amount = None

    # Enforce locked categories
    allowed_categories = (
        Config.EXPENSE_CATEGORIES if tx_type == "expense" else Config.INCOME_CATEGORIES
    )
    fallback_category = "Other Expense" if tx_type == "expense" else "Other Income"
    category = str(raw.get("category", "")).strip()
    if category not in allowed_categories:
        category = fallback_category

    # Validate confidence
    try:
        confidence = round(max(0.0, min(1.0, float(raw.get("confidence", 0.0)))), 2)
    except (TypeError, ValueError):
        confidence = 0.0

    description = str(raw.get("description", "")).strip() or transcript[:60]
    needs_review = (amount is None) or (confidence < Config.CONFIDENCE_THRESHOLD)

    return {
        "transcript": transcript,
        "type": tx_type,
        "amount": amount,
        "category": category,
        "description": description,
        "confidence": confidence,
        "needs_review": needs_review,
    }


def extract_transaction(transcript: str) -> dict:
    """Stage 2 (NLU): Extracts structured transaction JSON from a transcript."""
    if not transcript or not transcript.strip():
        raise ValueError("Transcript cannot be empty.")

    client = _get_groq_client()

    completion = client.chat.completions.create(
        model=Config.NLU_MODEL,
        temperature=0.0,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": _build_system_prompt()},
            {"role": "user", "content": transcript.strip()},
        ],
    )

    content = completion.choices[0].message.content or "{}"
    parsed = json.loads(content)
    return _normalize_result(parsed, transcript.strip())