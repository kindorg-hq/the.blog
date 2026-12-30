import asyncio

import pytest
from django.test import AsyncClient


@pytest.mark.django_db(transaction=True)
def test_post_page_over_asgi_without_proxy_headers(post):
    # Production is ASGI, and ASGIRequest has no `environ`; the sync Client can't see that
    response = asyncio.run(AsyncClient().get(f"/blog/{post.slug}/"))
    assert response.status_code == 200
