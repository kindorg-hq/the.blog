from datetime import datetime

import pytest

from clickers.models import Clicker
from comments.models import Comment


@pytest.fixture
def comment(post, user):
    return Comment.objects.create(author=user, author_name="tester", post=post, text="hi", created_at=datetime.now())


def test_long_user_agent_is_truncated(client, post, comment):
    ua = "x" * 300
    assert client.post(f"/clickers/blocks/{post.slug}/like/", HTTP_USER_AGENT=ua).status_code == 200
    assert client.post(f"/clickers/comments/{comment.id}/", HTTP_USER_AGENT=ua).status_code == 200
    assert [len(c.useragent) for c in Clicker.objects.all()] == [256, 256]


def test_second_click_does_not_count_twice(client, comment):
    url = f"/clickers/comments/{comment.id}/"
    assert [client.post(url).content for _ in range(2)] == [b"1", b"1"]


def test_malformed_comment_id_is_404(client, db):
    assert client.post("/clickers/comments/nope/").status_code == 404
