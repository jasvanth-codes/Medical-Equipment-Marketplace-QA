import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    BASE_URL = os.getenv("BASE_URL", "https://medical-equipment-marketplace.netlify.app").rstrip("/")
    API_BASE_URL = os.getenv("API_BASE_URL", "https://medical-equipment-backend-9uie.onrender.com").rstrip("/")
    TEST_USER_EMAIL = os.getenv("TEST_USER_EMAIL", "")
    TEST_USER_PASSWORD = os.getenv("TEST_USER_PASSWORD", "")
    TEST_ADMIN_EMAIL = os.getenv("TEST_ADMIN_EMAIL", "")
    TEST_ADMIN_PASSWORD = os.getenv("TEST_ADMIN_PASSWORD", "")
    DEFAULT_TIMEOUT = 15000
    RENDER_WAKEUP_TIMEOUT = 60000
