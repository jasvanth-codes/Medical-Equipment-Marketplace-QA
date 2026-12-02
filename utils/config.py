import os
from dotenv import load_dotenv

load_dotenv()


def _clean_url(val: str, default: str) -> str:
    cleaned = (val or "").strip().rstrip("/")
    if not cleaned:
        return default
    if not cleaned.startswith(("http://", "https://")):
        cleaned = f"https://{cleaned}"
    return cleaned


BASE_URL = _clean_url(
    os.getenv("BASE_URL"),
    "https://medical-equipment-marketplace.netlify.app",
)
API_BASE_URL = _clean_url(
    os.getenv("API_BASE_URL"),
    "https://medical-equipment-backend-9uie.onrender.com",
)
QA_TEST_EMAIL = (os.getenv("QA_TEST_EMAIL") or "qa.tester@medicalmarket.com").strip()
QA_TEST_PASSWORD = (os.getenv("QA_TEST_PASSWORD") or "MedEquip_QA_Test_2026!").strip()
