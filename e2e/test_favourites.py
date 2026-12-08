"""E2E tests for adding a favourite and for the logged-out case."""
from .favourites_pages import (  # noqa: F401  (fav is a pytest fixture)
    FavouritesPage,
    fav,
    profile_card,
    remove_heart,
    save_heart,
)


def test_add_favourite_shows_on_profile(fav: FavouritesPage) -> None:
    fav.add_from_home()
    fav.open_profile()
    fav.app.xpath_visible(profile_card())


def test_favourite_is_still_saved_after_reload(fav: FavouritesPage) -> None:
    fav.add_from_home()
    fav.app.driver.refresh()
    fav.app.css_visible(remove_heart())


def test_logged_out_heart_sends_user_to_login(app) -> None:  # type: ignore[no-untyped-def]
    page = FavouritesPage(app)
    page.open_seed_article_on_home()
    app.css_click(save_heart())
    app.wait_path("/login")
