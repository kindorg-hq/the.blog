import html

import pytest

from comments.models import Comment
from common.markdown.markdown import markdown_comment, markdown_text


def test_comment_image_title_is_escaped():
    out = markdown_comment('![a](https://example.com/a.jpg "<script>alert(1)</script>")')
    assert "<figcaption>&lt;script&gt;" in out
    assert "<script" not in out


def test_post_image_title_keeps_html():
    out = markdown_text('![a](https://example.com/a.jpg "by <b>me</b>")')
    assert "<figcaption>by <b>me</b></figcaption>" in out


@pytest.mark.parametrize("block", ["", "intro"])
def test_author_name_cannot_break_out_of_onclick(authed_client, user, post, block):
    user.username = "');alert(1);('"
    user.save()
    response = authed_client.post("/comments/create/", {
        "post_slug": post.slug, "text": "hello", "block": block,
    })
    assert Comment.objects.count() == 1
    # the browser decodes HTML entities before it runs the handler
    handler = html.unescape(response.content.decode()).split('onclick="return ')[1].split('">')[0]
    assert "alert(1)" in handler
    assert "');alert(1)" not in handler
