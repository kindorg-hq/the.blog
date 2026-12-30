import re

import pytest

import posts.renderers


def canonical(client, url):
    return re.search(r'rel="canonical" href="([^"]+)"', client.get(url).content.decode()).group(1)


@pytest.mark.parametrize("url", ["/blog/hello-world/", "/blog/", "/all/", "/"])
def test_canonical_has_no_query_string(client, post, url):
    assert canonical(client, f"{url}?utm_source=x&page=1") == f"https://heynik.blog{url}"


def test_canonical_keeps_the_page_of_a_list(client, post, monkeypatch):
    monkeypatch.setattr(posts.renderers, "DEFAULT_LIST_ITEMS_PER_PAGE", 0.5)  # one post per page
    post.pk, post.slug = None, "second"
    post.save(force_insert=True)
    assert canonical(client, "/all/?utm_source=x&page=2") == "https://heynik.blog/all/?page=2"
