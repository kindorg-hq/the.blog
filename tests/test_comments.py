from comments.models import Comment


def create(client, post):
    return client.post("/comments/create/", {"post_slug": post.slug, "text": "hello"})


def test_anonymous_comment_is_forbidden(client, post):
    assert create(client, post).status_code == 403
    assert Comment.objects.count() == 0


def test_daily_comment_limit_is_enforced(authed_client, post, settings):
    settings.MAX_COMMENTS_PER_24H = 2
    assert [create(authed_client, post).status_code for _ in range(3)] == [200, 200, 400]
    assert Comment.objects.count() == 2
