def test_first_view_counts_and_keeps_updated_at(client, post):
    updated_at = post.updated_at
    client.get(f"/blog/{post.slug}/")
    post.refresh_from_db()
    assert post.html_cache
    assert post.view_count == 1
    assert post.updated_at == updated_at
