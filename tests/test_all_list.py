def test_all_is_404_without_posts_like_other_lists(client, db):
    assert client.get("/all/").status_code == 404


def test_all_lists_posts(client, post):
    assert post.title.encode() in client.get("/all/").content
