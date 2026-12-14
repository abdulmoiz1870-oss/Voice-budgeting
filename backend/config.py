import os
from pathlib import Path
from dotenv import load_dotenv

# Always resolve .env inside backend/ even if launched from repo root
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def _parse_origins(raw_origins: str) -> list[str]:
    return [origin.strip() for origin in raw_origins.split(",") if origin.strip()]


class Config:
    # Server
    FLASK_ENV = os.getenv("FLASK_ENV", "development")
    DEBUG = os.getenv("FLASK_DEBUG", "true").lower() == "true"
    PORT = int(os.getenv("PORT", "5000"))

    # Max audio upload size: 16 MB
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024

    # CORS
    CORS_ORIGINS = _parse_origins(
        os.getenv(
            "CORS_ORIGINS",
            "http://127.0.0.1:5500,http://localhost:5500,http://localhost:3000",
        )
    )

    # Supabase
    SUPABASE_URL = os.getenv("SUPABASE_URL", "")
    SUPABASE_ANON_KEY = os.getenv("SUPABASE_ANON_KEY", "")
    SUPABASE_SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")

    # Groq AI (Option A: Two-Stage Pipeline)
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    ASR_MODEL = os.getenv("ASR_MODEL", "whisper-large-v3")
    ASR_LANGUAGE = os.getenv("ASR_LANGUAGE", "ur")
    NLU_MODEL = os.getenv("NLU_MODEL", "openai/gpt-oss-120b")
    CONFIDENCE_THRESHOLD = 0.75

    # Meta WhatsApp Cloud API
    WHATSAPP_VERIFY_TOKEN = os.getenv("WHATSAPP_VERIFY_TOKEN", "")
    WHATSAPP_ACCESS_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN", "")
    WHATSAPP_PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID", "")
    WHATSAPP_GRAPH_API_VERSION = "v21.0"

    # Locked Domain Constants
    EXPENSE_CATEGORIES = [
        "Food & Drinks",
        "Transport & Fuel",
        "Bills & Utilities",
        "Groceries",
        "Shopping",
        "Health",
        "Education",
        "Entertainment",
        "Other Expense",
    ]

    INCOME_CATEGORIES = [
        "Salary",
        "Freelance",
        "Allowance",
        "Business",
        "Other Income",
    ]

    VALID_TYPES = ["income", "expense"]
    VALID_SOURCES = ["mic", "upload", "whatsapp", "manual"]

    @classmethod
    def get_missing_env_vars(cls) -> list[str]:
        required = [
            "SUPABASE_URL",
            "SUPABASE_SERVICE_ROLE_KEY",
            "GROQ_API_KEY",
            "WHATSAPP_VERIFY_TOKEN",
            "WHATSAPP_ACCESS_TOKEN",
            "WHATSAPP_PHONE_NUMBER_ID",
        ]
        return [key for key in required if not getattr(cls, key)]