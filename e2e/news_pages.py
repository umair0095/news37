"""Page helper for the news home page (browse, search, category filter).

Built on the shared App helper in support.py. It uses the element ids that already
exist in the frontend (article-grid, search-input, category-<slug>, ...), so no
frontend files need to change. All waiting is explicit; the only sleep is the
optional demo-mode pause inside App.pause().
"""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from .support import App

GRID = (By.ID, "article-grid")
SUMMARY = (By.ID, "results-summary")
SEARCH_INPUT = (By.ID, "search-input")
SEARCH_SUBMIT = (By.ID, "search-submit")

# Reads every headline on the page in one go, so it can't hit a "stale element"
# error while Vue is re-rendering the list.
HEADLINES_JS = """
return Array.from(document.querySelectorAll('#article-grid .n37-card-title'))
    .map((el) => el.textContent.trim());
"""


class NewsPage:
    def __init__(self, app: App) -> None:
        self.app = app

    def open_home(self) -> None:
        """Open the home page and wait until the article grid is showing."""
        self.app.go("/")
        self.app.wait.until(EC.visibility_of_element_located(GRID))

    def headlines(self) -> list[str]:
        return self.app.driver.execute_script(HEADLINES_JS)

    def search(self, text: str) -> None:
        box = self.app.wait.until(EC.element_to_be_clickable(SEARCH_INPUT))
        box.clear()
        box.send_keys(text)
        self.app.pause()
        self.app.press_locator(SEARCH_SUBMIT)

    def choose_category(self, slug: str) -> None:
        chip = (By.ID, f"category-{slug}")
        self.app.press_locator(chip)

    def wait_for_summary(self, expected: str) -> None:
        """Wait until the results line (e.g. '9 articles found for ...') contains text.

        Case-insensitive, so the test does not break if the wording is restyled
        (for example 'Articles Found' in title case).
        """
        wanted = expected.lower()
        self.app.wait.until(lambda d: wanted in d.find_element(*SUMMARY).text.lower())