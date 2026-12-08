"""E2E tests for removing a favourite on the profile page and undoing the removal."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from .favourites_pages import (  # noqa: F401  (fav is a pytest fixture)
    FavouritesPage,
    fav,
    profile_card,
    remove_heart,
)


def _add_and_open_profile(fav: FavouritesPage) -> None:
    fav.add_from_home()
    fav.open_profile()
    fav.app.xpath_visible(profile_card())


def test_remove_favourite_from_profile(fav: FavouritesPage) -> None:
    _add_and_open_profile(fav)

    fav.app.css_click(remove_heart())
    fav.app.visible("favourite-undo-bar")
    fav.app.wait.until(EC.invisibility_of_element_located((By.XPATH, profile_card())))

    # Persisted server-side: reload and check it is really gone.
    fav.open_profile()
    assert not fav.app.driver.find_elements(By.XPATH, profile_card())


def test_undo_restores_removed_favourite(fav: FavouritesPage) -> None:
    _add_and_open_profile(fav)

    fav.app.css_click(remove_heart())
    fav.app.wait.until(EC.invisibility_of_element_located((By.XPATH, profile_card())))
    fav.app.click("favourite-undo")
    fav.app.xpath_visible(profile_card())

    # Persisted server-side: reload and check it is back.
    fav.open_profile()
    fav.app.xpath_visible(profile_card())
