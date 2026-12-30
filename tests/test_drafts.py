import pytest


@pytest.fixture
def draft(post):
    type(post).objects.update(is_visible=False, is_visible_on_home_page=True)
    return post


@pytest.mark.parametrize("accept", ["text/html", "text/markdown"])
def test_draft_opens_by_preview_link_but_is_not_indexed(client, draft, accept):
    url = f"/blog/{draft.slug}/"
    assert client.get(url).status_code == 404
    response = client.get(url, {"preview": "1"}, HTTP_ACCEPT=accept)
    assert response.status_code == 200
    assert response["X-Robots-Tag"] == "noindex"


def test_published_post_is_indexable(client, post):
    assert "X-Robots-Tag" not in client.get(f"/blog/{post.slug}/")


@pytest.mark.parametrize("url", ["/", "/rss/", "/rss/public/", "/rss/private/", "/sitemap.xml"])
@pytest.mark.parametrize("accept", ["text/html", "text/markdown"])
def test_draft_is_not_listed(client, draft, url, accept):
    assert draft.slug.encode() not in client.get(url, HTTP_ACCEPT=accept).content
