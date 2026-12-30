from comments.models import Comment


def test_deleting_a_comment_lowers_the_counter(authed_client, user, post):
    for _ in range(2):
        authed_client.post("/comments/create/", {"post_slug": post.slug, "text": "hello"})
    user.is_superuser = True
    user.save()
    assert authed_client.post(f"/comments/{Comment.objects.first().id}/delete/").status_code == 200
    post.refresh_from_db()
    assert post.comment_count == 1
