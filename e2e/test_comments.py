import re
import uuid

import pytest
from selenium.webdriver.support import expected_conditions as EC


def has_class(name: str) -> str:
    return f'contains(concat(" ", normalize-space(@class), " "), " {name} ")'


def body_of(text: str) -> str:
    return f'//*[@id="comment-list"]//*[{has_class("n37-comment-body")}][normalize-space()="{text}"]'


def comment_box(text: str) -> str:
    return (
        f'(//*[@id="comment-list"]//*[{has_class("n37-comment")}]'
        f'[.//*[{has_class("n37-comment-body")}][normalize-space()="{text}"]])[1]'
    )


TOP_FORM = '(//*[@id="comments"]//form)[1]'


def open_first_article(app) -> str:
    app.go("/")
    app.css_click("#article-grid .n37-card-title a")
    app.wait.until(EC.url_matches(r"/articles/\d+"))
    app.visible("article-headline")
    app.visible("comments")
    match = re.search(r"/articles/(\d+)", app.driver.current_url)
    assert match is not None, app.driver.current_url
    return match.group(1)


CLEANUP_JS = """
const [articleId, token, done] = arguments;
const csrf = decodeURIComponent((document.cookie.match(/(?:^|; )csrftoken=([^;]*)/) || [])[1] || '');
(async () => {
  const res = await fetch(`/api/articles/${articleId}/comments/`, {credentials: 'same-origin'});
  const data = await res.json();
  const mine = [];
  for (const thread of data.comments) {
    for (const reply of thread.replies) if (reply.body.includes(token)) mine.push(reply.id);
  }
  for (const thread of data.comments) if (thread.body.includes(token)) mine.push(thread.id);
  for (const id of mine) {
    await fetch(`/api/comments/${id}/`, {
      method: 'DELETE', credentials: 'same-origin',
      headers: {'X-CSRFToken': csrf, 'Accept': 'application/json'},
    });
  }
  done(mine.length);
})().catch(() => done(-1));
"""


def delete_my_test_comments(app, article_id: str, token: str) -> None:
    app.driver.set_script_timeout(15)
    app.driver.execute_async_script(CLEANUP_JS, article_id, token)


@pytest.fixture()
def ctx(logged_in):
    token = uuid.uuid4().hex[:8]
    article_id = open_first_article(logged_in)
    yield logged_in, token
    delete_my_test_comments(logged_in, article_id, token)


def post_top_level(app, text: str) -> None:
    app.xpath_type(f"{TOP_FORM}//textarea", text)
    app.xpath_click(f'{TOP_FORM}//button[@type="submit"]')
    app.xpath_visible(body_of(text))


def test_post_comment(ctx):
    app, token = ctx
    text = f"E2E comment {token}"

    post_top_level(app, text)

    app.driver.refresh()
    app.visible("comment-list")
    app.xpath_visible(body_of(text))


def test_reply_to_comment(ctx):
    app, token = ctx
    parent, reply = f"E2E parent {token}", f"E2E reply {token}"
    post_top_level(app, parent)

    app.xpath_click(
        f'{comment_box(parent)}//button[contains(translate(normalize-space(.), "REPLY", "reply"), "reply")][1]'
    )
    app.xpath_type(f"{comment_box(parent)}//form//textarea", reply)
    app.xpath_click(f'{comment_box(parent)}//form//button[@type="submit"]')

    nested = f'{comment_box(parent)}//*[{has_class("n37-replies")}]//*[{has_class("n37-comment-body")}][normalize-space()="{reply}"]'
    app.xpath_visible(nested)

    app.driver.refresh()
    app.xpath_visible(nested)


def test_comment_text_is_shown_as_text_not_html(ctx):
    app, token = ctx
    text = f"E2E <b>bold</b> <i>{token}</i>"

    post_top_level(app, text)

    assert not app.css_all("#comment-list .n37-comment-body b, #comment-list .n37-comment-body i")


def test_logged_out_user_is_asked_to_log_in(app):
    open_first_article(app)
    app.visible("comments-login")
    assert not app.css_all("#comments textarea")
