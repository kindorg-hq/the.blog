import pytest

# what the app gets in Production: Cloudflare's header, and nginx's own "http"
TUNNEL = {"HTTP_CF_VISITOR": '{"scheme":"https"}', "HTTP_X_FORWARDED_PROTO": "http", "HTTP_HOST": "heynik.blog"}


@pytest.mark.parametrize("url", ["/sitemap.xml", "/rss/"])
def test_links_are_https_behind_the_tunnel(client, post, url):
    type(post).objects.update(is_visible_on_home_page=True)
    body = client.get(url, **TUNNEL).content.decode()
    assert f"https://heynik.blog/blog/{post.slug}/" in body
    assert "http://heynik.blog" not in body
