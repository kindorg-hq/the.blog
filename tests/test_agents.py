from datetime import datetime

from common.markdown.source import standard_markdown


def test_robots_txt_has_content_signals_and_ai_crawlers(client):
    response = client.get("/robots.txt")
    assert b"Content-Signal: search=yes, ai-input=yes, ai-train=yes" in response.content
    assert b"User-agent: GPTBot" in response.content
    assert b"User-agent: ClaudeBot" in response.content


def test_show_post_returns_markdown_on_request(client, post):
    response = client.get(f"/blog/{post.slug}/", HTTP_ACCEPT="text/markdown")
    assert response.status_code == 200
    assert response["Content-Type"].startswith("text/markdown")
    assert response["Vary"] == "Accept"
    assert b"# Hello World" in response.content
    assert b"This is a **test** post." in response.content


def test_index_returns_markdown_on_request(client, post):
    response = client.get("/", HTTP_ACCEPT="text/markdown")
    assert response.status_code == 200
    assert response["Content-Type"].startswith("text/markdown")
    assert b"[Hello World](https://testserver/blog/hello-world/)" in response.content


def test_index_markdown_hides_members_only_posts(client, post):
    post.is_members_only = True
    post.save()
    response = client.get("/", HTTP_ACCEPT="text/markdown")
    assert b"Hello World" not in response.content


def test_show_post_returns_html_for_browsers(client, post):
    response = client.get(
        f"/blog/{post.slug}/",
        HTTP_ACCEPT="text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    )
    assert response["Content-Type"].startswith("text/html")


def test_members_only_post_is_not_leaked_as_markdown(client, post):
    post.is_members_only = True
    post.save()
    response = client.get(f"/blog/{post.slug}/", HTTP_ACCEPT="text/markdown")
    assert not response["Content-Type"].startswith("text/markdown")


def test_index_has_discovery_link_headers(client, post):
    for accept in ("text/html", "text/markdown"):
        response = client.get("/", HTTP_ACCEPT=accept)
        assert '</.well-known/api-catalog>; rel="api-catalog"' in response["Link"]


def test_api_catalog_is_a_linkset(client, db):
    response = client.get("/.well-known/api-catalog")
    assert response.status_code == 200
    assert response["Content-Type"].startswith("application/linkset+json")
    items = response.json()["linkset"][0]["item"]
    assert any(item["href"].endswith("/rss/") for item in items)


def test_markdown_names_author_date_and_source(client, post):
    type(post).objects.update(published_at=datetime(2026, 6, 20, 12))
    content = client.get(f"/blog/{post.slug}/", HTTP_ACCEPT="text/markdown").content.decode()
    assert "Author: Nik ILyushkin" in content
    assert "Published: 2026-06-20" in content
    assert "Source: https://heynik.blog/blog/hello-world/" in content


def test_markdown_has_no_custom_syntax():
    text = (
        "[[[  \n### Why\nBecause. ]]]\n[[[.wide\nWide\n]]]\n"
        "{{{ ![](https://example.com/a.png) }}}\n% A quote.\n\nSome [? hidden ?] text"
    )
    assert standard_markdown(text) == (
        "### Why\nBecause.\n\nWide\n\n![](https://example.com/a.png)\n\n> A quote.\n\nSome hidden text"
    )


def test_markdown_keeps_code_and_standard_syntax():
    text = "- [a](https://example.com)\n  - 50 % off\n\n```\n% ls\n    if [? x ?]\n```"
    assert standard_markdown(text) == text
