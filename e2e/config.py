import os


def _flag(name: str, default: str = "0") -> bool:
    return os.environ.get(name, default).strip().lower() in {"1", "true", "yes", "on"}


LIVE_URL = "https://news37-ec24656.apps.d1.comp-teach.qmul.ac.uk"
BASE_URL: str = os.environ.get("E2E_BASE_URL", LIVE_URL).rstrip("/")

HASH_ROUTING: bool = _flag("E2E_HASH_ROUTING")

DEMO_MODE: bool = _flag("E2E_DEMO")
DEMO_DELAY: float = float(os.environ.get("E2E_DEMO_DELAY", "0.5"))

HEADLESS: bool = _flag("E2E_HEADLESS", "0" if DEMO_MODE else "1")

TIMEOUT: float = float(os.environ.get("E2E_TIMEOUT", "10"))

TEST_USERNAME: str = os.environ.get("E2E_USERNAME", "testuser1")
TEST_PASSWORD: str = os.environ.get("E2E_PASSWORD", "News37-Test-Pass!")
