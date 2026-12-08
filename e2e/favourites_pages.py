"""Page helper and fixture for the favourites e2e tests.

Uses the fixed "Larkspur Vale Rovers" article from `seed_test_articles`, so the tests
never depend on live news. The heart button is found by its aria-label, which flips
between "Save ..." and "Remove ..." and so doubles as the saved/unsaved state.
All waiting is explicit; the only sleep is the demo-mode pause inside App.pause().
"""
from collections.abc import Iterator

import pytest
from selenium.webdriver.common.by import By

from .support import App

SEED_HEADLINE = "Larkspur Vale Rovers reach the county cup final"
SEARCH_PATH = "/?q=Larkspur%20Vale%20Rovers"

NO_FAVOURITES_XPATH = '//*[normalize-space()="No Favourites Yet"]'


def save_heart(headline: str = SEED_HEADLINE) -> str:
    """CSS selector for the heart of an article that is NOT yet a favourite."""
    return f'button.n37-heart[aria-label="Save “{headline}” to favourites"]'


def remove_heart(headline: str = SEED_HEADLINE) -> str:
    """CSS selector for the heart of an article that IS a favourite."""
    return f'button.n37-heart[aria-label="Remove “{headline}” from favourites"]'


def profile_card(headline: str = SEED_HEADLINE) -> str:
    """XPath for the article's headline link inside the profile favourites list."""
    return f'//*[@id="favourites-list"]//a[normalize-space()="{headline}"]'


class FavouritesPage:
    def __init__(self, app: App) -> None:
        self.app = app

    def open_seed_article_on_home(self) -> None:
        """Search for the seeded article, so it is on screen regardless of live news."""
        self.app.go(SEARCH_PATH)

    def add_from_home(self) -> None:
        self.open_seed_article_on_home()
        self.app.css_click(save_heart())
        self.app.css_visible(remove_heart())  # the heart now reads "Remove ..."

    def open_profile(self) -> None:
        """Open the profile page and wait until the favourites section has loaded."""
        self.app.go("/profile")
        self.app.visible("favourites-heading")
        self.app.wait.until(
            lambda d: d.find_elements(By.ID, "favourites-list")
            or d.find_elements(By.XPATH, NO_FAVOURITES_XPATH)
        )

    def clear_seed_favourite(self) -> None:
        """Make sure the seeded article is not a favourite (start and end of each test)."""
        self.open_profile()
        if self.app.css_all(remove_heart()):
            self.app.css_click(remove_heart())
            self.app.css_gone(remove_heart())


@pytest.fixture()
def fav(logged_in: App) -> Iterator[FavouritesPage]:
    """Logged-in user whose favourites contain no seeded article before or after the test."""
    page = FavouritesPage(logged_in)
    page.clear_seed_favourite()
    yield page
    page.clear_seed_favourite()
