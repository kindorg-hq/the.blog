import pytest
from django.conf import settings


@pytest.mark.parametrize("fields, expected", [
    ({"og_description": "About this post", "subtitle": "Sub"}, "About this post"),
    ({"subtitle": 'Say "hi"'}, "Say &quot;hi&quot;"),
    ({}, settings.DESCRIPTION),
])
def test_post_describes_itself(client, post, fields, expected):
    type(post).objects.update(**fields)
    html = client.get(f"/blog/{post.slug}/").content.decode()
    assert f'<meta name="description" content="{expected}">' in html
    assert html.count('name="description"') == 1


def test_home_page_keeps_the_site_description(client, post):
    assert f'<meta name="description" content="{settings.DESCRIPTION}">' in client.get("/").content.decode()
